"""Offline review queue. No model calls or changes to the live tracker."""
import argparse
from collections import Counter
from contextlib import closing
from html import escape
import json
from pathlib import Path
import re
import sqlite3
import tempfile
import unicodedata

import personal
import intake
import jobs
from policy import need, read, settings
from shortlist_math import norm, overall_score

GROUPS = ['Review first', 'Consider later', 'Check details', 'Outside limits',
          'Already tracked', 'Repeat', 'Invalid row']


def words(value):
    return ' '.join(unicodedata.normalize('NFC', value).casefold().split())


def validate(profile):
    need(isinstance(profile, dict) and set(profile) - {'criteria'} == {'roles', 'goals', 'evidence', 'must'},
         'Use the four fields in Templates/Shortlist.json')
    for name in ('roles', 'goals'):
        need(isinstance(profile[name], list) and profile[name], 'Supply '+name)
    for name in ('evidence', 'must'):
        need(isinstance(profile[name], dict), 'Expected an object for '+name)
    need(profile['evidence'], 'Link at least one skill to an inventory ID')
    items = [*profile['roles'], *profile['goals'], *profile['evidence'],
             *profile['evidence'].values(), *profile['must'], *profile['must'].values()]
    need(all(isinstance(i, str) and i.strip() for i in items), 'Use nonempty text')
    for name in ('roles','goals','evidence','must'):
        need(len(set(map(words, profile[name]))) == len(profile[name]), 'Duplicate profile term')


def matches(terms, text):
    text = words(text)
    return [s for s in terms if re.search(r'(?<![\w+#])'+re.escape(words(s))+r'(?![\w+#])', text)]


def evaluate(raw, z, profile, priority, assessment, cfg):
    bad, missing = [], []
    for key, expected in profile['must'].items():
        value = str(raw.get(key) or '').strip()
        if words(value) in ('', 'unknown', 'n/a', 'unspecified', 'tbd'):
            missing.append(key)
        elif words(value) != words(expected):
            bad.append(f'{key} = {value} (wanted {expected})')
    if bad:
        return 'Outside limits', ', '.join(bad), {}
    if not z['full']:
        missing.append('complete description marked full')
    if missing:
        return 'Check details', 'Verify '+', '.join(missing), {}

    if assessment is not None:
        return personal.assess(assessment, profile, cfg)
    text = z['title']+' '+z['description']
    for clause in re.split(r'[.!?;\n]', text):
        if re.search(r"\b(no|not|never|without|cannot|won’t|won't|doesn't|doesn’t)\b", words(clause)):
            if matches([*profile['goals'], *profile['evidence']], clause):
                return 'Check details', 'Possible negative match · '+clause.strip(), {}
    goals = matches(profile['goals'], text)
    roles = matches(profile['roles'], z['title'])
    skills = matches(profile['evidence'], text)
    proof = [s+' ['+profile['evidence'][s]+']' for s in skills]
    why = ' · '.join(label+(', '.join(items) or 'no match') for label, items in
                     [('Title — ', roles), ('Goals — ', goals), ('Evidence — ', proof)])
    if not (roles or goals or skills):
        return 'Check details', why, {}
    # Treat roles as alternatives. Cap hits to avoid rewarding long descriptions.
    goal_score = 40 * bool(roles) + 60 * min(len(goals), 2) / min(len(profile['goals']), 2)
    fit_score = 100 * min(len(skills), 2) / min(len(profile['evidence']), 2)
    score = overall_score(dict(fit=fit_score, direction=goal_score),
                          dict(fit=priority[0], direction=priority[1]))
    if not score:
        return 'Check details', why, {}
    confidence = 'medium' if skills and goals and roles else 'low'
    return 'Consider later', why, dict(points=score, confidence=confidence, evidence=proof)


def screen(db, records, profile, top=5, sheet=None, prepare=False):
    validate(profile)
    db.row_factory = sqlite3.Row
    need(1 <= top <= 100 and 1 <= len(records) <= 1000, 'Use 1–100 picks and 1–1000 rows')
    cfg = settings(db)
    need('criteria' not in profile or prepare or sheet is not None,
         'Personal profile detected. Use --prepare or --assessments.')
    if prepare or sheet is not None:
        expected = personal.prepare(records, profile, cfg)
        if prepare:
            return expected
        assessments = personal.validate(sheet, expected)
    priority = cfg['ranking']['priority'][:2]
    need(sheet is not None or sum(priority) > 0, 'Set a nonzero fit or career weight')
    need(cfg['limits']['max_jobs_per_run'] > 0, 'Job processing disabled')
    results, seen, pairs = [], {}, {}
    for company, title in db.execute('select c.name,j.title from jobs j join companies c on j.company_id=c.id'):
        pairs.setdefault((norm(company), norm(title)), 'your tracker')
    for n, raw in enumerate(records, 1):
        r = dict(row=n, company='', title='', group='Invalid row')
        results.append(r)
        try:
            z = intake.normalize(raw, 'manual', cfg['sources']['manual'])
        except (ValueError, TypeError, AttributeError) as exc:
            r['reason'] = str(exc)
            continue
        r.update(company=z['company'], title=z['title'])
        identities = set()
        action, ops = intake.plan(db, z, 'manual', identities)
        if 'identity' in action:
            for key in identities.intersection(seen):
                prior = seen[key][0]
                prior.update(group='Check details', reason=f'Identity conflict with row {n}')
                prior.pop('points', None)
        if not action.startswith(('stage #', 'unchanged #')):
            r.update(group='Already tracked' if action.startswith('protected ') else 'Check details',
                     reason=action)
            continue
        job = int(action.split('#')[1])
        if job in seen:
            prior, old = seen[job]
            differing = (old['description'] != z['description'] or old['full'] != z['full']
                         or old['location'] != z['location'] or old['title'] != z['title']
                         or any(raw.get(k) != records[prior['row']-1].get(k) for k in profile['must']))
            if differing:
                prior.update(group='Check details', reason=f"Conflicting copies at rows {prior['row']} and {n}")
                prior.pop('points', None)
                r.update(group='Check details', reason=prior['reason'])
            else:
                r.update(group='Repeat', reason=f"Same opening as row {prior['row']}")
            continue
        seen[job] = (r,z)
        existing = db.execute('select state,queue from jobs where id=?',(job,)).fetchone()
        if existing:
            r['tracker_id'] = job
            if tuple(existing) != ('Pending','pending') or db.execute(
                    'select 1 from applications where job_id=?',(job,)).fetchone():
                r.update(group='Already tracked', reason=f'Tracker #{job} — {existing[0]}')
                continue
            if ops and any(o['table']=='job_descriptions' for o in ops) and db.execute(
                    'select 1 from job_descriptions where job_id=?',(job,)).fetchone():
                r.update(group='Check details',reason='Posting changed since intake')
                continue
        # Only the disposable in-memory copy sees proposed inserts.
        for op in ops:
            jobs.apply(db,op)
        if db.execute('select 1 from job_holds where job_id=?',(job,)).fetchone():
            r.update(group='Already tracked',reason='On hold')
            continue
        pair = norm(z['company']), norm(z['title'])
        if pair in pairs and not existing and not z['req_id']:
            r.update(group='Check details', reason='Similar title in '+pairs[pair])
            continue
        pairs.setdefault(pair, f'row {n}')
        group, reason, fields = evaluate(raw, z, profile, priority,
            assessments[n-1] if sheet is not None else None, cfg)
        if sheet is not None and 'points' in fields:
            fields['canonical'] = z['canonical']
        r.update(group=group, reason=reason, **fields)

    def order(r):
        scores = r.get('scores', {})
        return (-r.get('points',0), -scores.get('fit',0), -scores.get('career',0),
                r.get('canonical',''), r['row'])

    candidates = sorted((r for r in results if r['group']=='Consider later'),
                        key=order)
    for r in candidates[:top]:
        r['group']='Review first'
    results.sort(key=lambda r:(GROUPS.index(r['group']),order(r)))
    return dict(revision=jobs.rev(db), limits=profile['must'], weights=priority, maximum=10 if sheet is not None else sum(priority),
                personal=sheet is not None, ranking=cfg['ranking'], criteria=profile.get('criteria',{}),
                batch_limit=cfg['limits']['max_jobs_per_run'],
                counts=dict(Counter(r['group'] for r in results)), rows=results)


def preview(records, profile, top=5, sheet=None, prepare=False):
    need(jobs.DB.is_file() and not jobs.DB.is_symlink() and not jobs.P.is_symlink(),
         'Run setup first or recover your existing tracker')
    with closing(sqlite3.connect(':memory:')) as db:
        with closing(sqlite3.connect(jobs.DB.resolve().as_uri()+'?mode=ro',uri=True)) as src:
            src.backup(db)
        return screen(db, records, profile, top, sheet, prepare)


def render(report):
    html = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none';style-src 'unsafe-inline'">
<title>JobSnob | Review queue</title><style>
body{margin:4% auto;max-width:850px;padding:0 5%;font:16px/1.55 system-ui;color:#39233e}
h1{font:36px Georgia} h2{font:26px Georgia;color:#993c27}
article{border-top:1px solid #decfc8;padding:14px 0;overflow-wrap:anywhere}
small{display:block;color:#634f62} summary{cursor:pointer;font-weight:bold;padding:12px 0}
</style><main><strong>JobSnob &nbsp; / &nbsp; Private preview</strong>''']
    if report.get("demo"):
        html.append("<p>Fictional demo · Targeting remote product roles with roadmap ownership and customer interviews. E01 = payments, E02 = product launch.</p>")
    a,b = report['weights']
    html.append(f"<h1>{len(report['rows'])} rows · {report['counts'].get('Review first',0)} to review first</h1>"
                f"<p>Tracker revision {report['revision']}.</p>")
    if report['personal']:
        html.append("<p>Personal assessment · provisional. Priority weights for fit, career, feasibility, pay and urgency are "
                    + escape(str(report['ranking']['priority'])) + "%. Verify eligibility before full review.</p>")
    else:
        html.append(f"<p>Phrase scan only. Up to {a} points for experience and {b} for direction. "
                    "Only mapped limits are checked. Confidence measures phrase coverage.</p>")
    limits = ', '.join(f'{k} = {v}' for k,v in report['limits'].items()) or 'none'
    html.append(f'<p><b>Mapped limits</b> · {escape(limits)}</p>')
    picks = [r for r in report['rows'] if r['group']=='Review first']
    later = [r for r in report['rows'] if r['group']=='Consider later']
    for group in GROUPS:
        if group=='Consider later' and picks:
            cutoff = picks[-1]['points']
            ties = sum(r['points']==cutoff for r in later)
            rule = 'Fit, career then URL break ties.' if report['personal'] else 'Input order breaks ties.'
            if report['personal']:
                cutoff = personal.display(cutoff)
            html.append(f'<h2>At the cutoff</h2><p>Last pick · {cutoff} points. '
                        f'{ties} more at the same score. {rule}</p>')
            challenger = next((r for r in later if r['confidence']=='medium' and
                               any(p['confidence']=='low' for p in picks)), None)
            if challenger:
                html.append(f"<p>Worth a second look · {escape(challenger['title'])} at "
                            f"{escape(challenger['company'])} ({challenger['points']} points) "
                            "matched all three categories. Compare with a low-confidence pick.<br>"
                            f"{escape(challenger['reason'])}</p>")
        if group not in report['counts']:
            continue
        if group!='Review first':
            html.append(f"<details><summary>{group} ({report['counts'][group]})</summary>")
        for r in report['rows']:
            if r['group']!=group:
                continue
            value = personal.display(r['points']) if 'points' in r and report['personal'] else r.get('points')
            points = f" · {value}/{report['maximum']} · {r['confidence']} confidence" if 'points' in r else ''
            html.append(f"<article><small>Row {r['row']}{points}</small><b>{escape(r['title'])} · "
                        f"{escape(r['company'])}</b><br>{escape(r['reason'])}</article>")
            if 'scores' in r and 'points' in r:
                html.append('<details><summary>Why this score?</summary>')
                for key in personal.FACTORS:
                    label = report['criteria'].get(key, key)
                    rating = r['ratings'][key]
                    detail = 'Unknown, neutral 5' if rating is None else f"{rating}/10 · {r['support'][key]}"
                    html.append('<p>'+escape(label+' — '+detail)+'</p>')
                html.append('</details>')
        if group!='Review first':
            html.append('</details>')
    html.append('<hr><small>Scoring and name normalization adapted from AI Job Search by '
                'Mads Lorentzen and contributors (MIT). Workflow ideas from Career Ops and Job Agent. '
                'See guide/THIRD_PARTY.md for sources.</small>')
    return ''.join(html)+'</main></html>'


def save_report(records, report):
    base = jobs.P/'Packets'
    need(base.is_dir() and not base.is_symlink(), 'Check Private/Packets')
    folder = Path(tempfile.mkdtemp(prefix='shortlist-', dir=base))
    (folder/'index.html').write_text(render(report), encoding='utf8')
    (folder/'report.json').write_text(jobs.enc(report), encoding='utf8')
    # Handoff carries no preliminary scores, order or reviewer instructions.
    selected = sorted(r['row'] for r in report['rows'] if r['group']=='Review first')
    limit = report['batch_limit']
    for start in range(0,len(selected),limit):
        batch = [records[i-1] for i in selected[start:start+limit]]
        (folder/f'intake-{start//limit+1}.json').write_text(jobs.enc(batch),encoding='utf8')
    return folder


def demo():
    """100 fictional rows. Each group exercises a different decision."""
    records = []
    for i in range(90):
        title = 'Product Manager' if i<12 else 'Operations Lead'
        detail = 'Maintain monthly reports for payments.' if i>=12 else 'Plan a payments product launch.'
        if i<5:
            title = ['Payments Product Lead','Platform Product Manager','Product Manager, Checkout',
                     'Product Manager, Billing','Product Lead, Merchant Tools'][i]
            detail += [' Own the roadmap and run customer interviews.', ' Set the roadmap.',
                       ' Run customer interviews.', ' Set the roadmap and lead customer interviews.',
                       ' Set the roadmap.'][i]
            if i==3:
                detail = 'Own payments, set the roadmap and lead customer interviews.'
        records.append(dict(company=f'Example {i+1:02}', title=title,
                            url=f'https://example.org/jobs/{i}',req_id=str(i+1),
                            work_mode='onsite' if i>=70 else 'remote',
                            description=detail, full=i<60 or i>=70))
    rows = records + [dict(r,url=r['url']+'?utm_source=alert') for r in records[:10]]
    return sorted(rows, key=lambda row: jobs.sha(row["url"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, nargs='?')
    parser.add_argument('--profile', type=Path, default=jobs.P/'Career/Shortlist.json')
    parser.add_argument('--top',type=int,default=5)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--assessments', type=Path)
    mode.add_argument('--demo',action='store_true')
    args = parser.parse_args()
    if args.demo:
        need(not args.file, 'Demo uses fictional inputs only')
        with closing(sqlite3.connect(':memory:')) as db:
            db.executescript((jobs.T/'schema.sql').read_text(encoding='utf8'))
            db.execute("insert into live_state values(1,0,'live',?,2)",(jobs.now(),))
            report=screen(db,demo(),read(jobs.T.parent/'Templates/Shortlist.json'),args.top)
            report['demo']=True
            print(render(report))
        return
    need(args.file, 'Supply a CSV or JSON path, or --demo')
    records=intake.load(args.file,{})
    sheet = read(args.assessments) if args.assessments else None
    need(not args.assessments or isinstance(sheet,dict), 'Expected assessment worksheet')
    report=preview(records,read(args.profile),args.top,sheet,args.prepare)
    if args.prepare:
        base = jobs.P/'Packets'
        need(base.is_dir() and not base.is_symlink(), 'Check Private/Packets')
        path = Path(tempfile.mkdtemp(prefix='assessment-',dir=base))/'ratings.json'
        path.write_text(jobs.enc(report),encoding='utf8')
        print(path)
        return
    folder=save_report(records,report)
    print(json.dumps(dict(report=str(folder/'index.html'), counts=report['counts'],
                          picks=[row for row in report['rows'] if row['group']=='Review first']),
                     ensure_ascii=False,indent=2))


if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as exc:
        raise SystemExit(str(exc))
