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

import intake
import jobs
from policy import need, read, settings
from shortlist_math import norm, overall_score

GROUPS = ['Review first', 'Consider later', 'Check details', 'Outside limits',
          'Already tracked', 'Repeat', 'Invalid row']


def words(value):
    return ' '.join(unicodedata.normalize('NFC', value).casefold().split())


def validate(profile):
    need(isinstance(profile, dict) and set(profile) == {'roles', 'goals', 'evidence', 'must'},
         'Use the four fields in Templates/Shortlist.json')
    for name in ('roles', 'goals'):
        need(isinstance(profile[name], list) and profile[name], 'Supply '+name)
    for name in ('evidence', 'must'):
        need(isinstance(profile[name], dict), 'Expected an object for '+name)
    need(profile['evidence'], 'Link at least one skill to an inventory ID')
    items = [*profile['roles'], *profile['goals'], *profile['evidence'],
             *profile['evidence'].values(), *profile['must'], *profile['must'].values()]
    need(all(isinstance(i, str) and i.strip() for i in items), 'Use nonempty text')
    for name in profile:
        need(len(set(map(words, profile[name]))) == len(profile[name]), 'Duplicate profile term')


def matches(terms, text):
    text = words(text)
    return [s for s in terms if re.search(r'(?<![\w+#])'+re.escape(words(s))+r'(?![\w+#])', text)]


def evaluate(raw, z, profile, priority):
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

    text = z['title']+' '+z['description']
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


def screen(db, records, profile, top=5):
    validate(profile)
    db.row_factory = sqlite3.Row
    need(1 <= top <= 100 and 1 <= len(records) <= 1000, 'Use 1–100 picks and 1–1000 rows')
    cfg = settings(db)
    priority = cfg['ranking']['priority'][:2]
    need(sum(priority) > 0, 'Set a nonzero fit or career weight')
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
        group, reason, fields = evaluate(raw,z,profile,priority)
        r.update(group=group, reason=reason, **fields)

    candidates = sorted((r for r in results if r['group']=='Consider later'),
                        key=lambda r: (-r['points'],r['row']))
    for r in candidates[:top]:
        r['group']='Review first'
    results.sort(key=lambda r:(GROUPS.index(r['group']),-r.get('points',0),r['row']))
    return dict(revision=jobs.rev(db), limits=profile['must'], weights=priority, maximum=sum(priority),
                batch_limit=cfg['limits']['max_jobs_per_run'],
                counts=dict(Counter(r['group'] for r in results)), rows=results)


def preview(records, profile, top=5):
    need(jobs.DB.is_file() and not jobs.DB.is_symlink() and not jobs.P.is_symlink(),
         'Run setup first or recover your existing tracker')
    with closing(sqlite3.connect(':memory:')) as db:
        with closing(sqlite3.connect(jobs.DB.resolve().as_uri()+'?mode=ro',uri=True)) as src:
            src.backup(db)
        return screen(db, records, profile, top)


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
                f"<p>Tracker revision {report['revision']}. Phrase matches only. Up to {a} points for "
                f"experience and {b} for direction. Verify requirements before applying. "
                "Only mapped limits are checked. Confidence measures phrase coverage.</p>")
    limits = ', '.join(f'{k} = {v}' for k,v in report['limits'].items()) or 'none'
    html.append(f'<p><b>Limits checked</b> · {escape(limits)}</p>')
    picks = [r for r in report['rows'] if r['group']=='Review first']
    later = [r for r in report['rows'] if r['group']=='Consider later']
    for group in GROUPS:
        if group=='Consider later' and picks:
            cutoff = picks[-1]['points']
            ties = sum(r['points']==cutoff for r in later)
            html.append(f'<h2>At the cutoff</h2><p>Last pick · {cutoff} points. '
                        f'{ties} more at the same score. Input order breaks ties.</p>')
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
            points = f" · {r['points']}/{report['maximum']} · {r['confidence']} confidence" if 'points' in r else ''
            html.append(f"<article><small>Row {r['row']}{points}</small><b>{escape(r['title'])} · "
                        f"{escape(r['company'])}</b><br>{escape(r['reason'])}</article>")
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
    parser.add_argument('--demo',action='store_true')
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
    report=preview(records,read(args.profile),args.top)
    folder=save_report(records,report)
    print(json.dumps(dict(report=str(folder/'index.html'), counts=report['counts'],
                          picks=[row for row in report['rows'] if row['group']=='Review first']),
                     ensure_ascii=False,indent=2))


if __name__=='__main__':
    try:
        main()
    except (ValueError, OSError, sqlite3.Error) as exc:
        raise SystemExit(str(exc))
