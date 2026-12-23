"""Reconcile a user-authorized LinkedIn observation. No network or credential access."""
import argparse
import json
import re
from pathlib import Path
from datetime import datetime, timezone
import jobs as j
import policy
import manage
from jobsnob_home import cli_paths

need = j.require
ACTIONS = ('save', 'unsave', 'mark_applied')


def stamp(value):
    dt = datetime.fromisoformat(value)
    need(dt.tzinfo is not None, 'Use a timestamp with an offset')
    return dt


def plan(d, x):
    sid = x['source']
    source = policy.settings(d)['sources'].get(sid, {})
    need(source.get('enabled') and source.get('kind') == 'linkedin', 'LinkedIn source disabled')
    need(source.get('label') and source['label'] == x['account'], 'Verify account label')
    need(x['revision'] == j.rev(d), 'Reload tracker and compare again')
    when = stamp(x['observed'])
    need(0 <= (datetime.now(timezone.utc)-when).total_seconds() <= 900, 'Refresh observations')
    need(isinstance(x['items'],list) and (x['items'] or x.get('complete') is True), 'Supply observed listings')
    rows = {}
    for item in x['items']:
        post = item['posting_id']
        need(isinstance(post,str) and re.fullmatch('[0-9]+',post), 'Use the exact numeric posting ID')
        need(post not in rows, 'Duplicate posting in observation')
        need(all(type(item[k]) is bool for k in ('saved','applied')), 'Verify both states')
        rows[post] = decide(d, item, x.get('applied_checked') is True)
    coverage = None
    if x.get('complete') is True:
        saved = sorted(i['posting_id'] for i in x['items'] if i['saved'])
        need(type(x.get('saved_count')) is int and x['saved_count']==len(saved)
             and x.get('boundary_rechecked') is True, 'Incomplete Saved scan. Record partial observations only.')
        last = policy.pref(d,'linkedin.checkpoint.'+sid)
        if last:
            need(last['account']==x['account'] and stamp(last['observed'])<when,'Check account or scan order')
        previous = set(last['saved']) if last else set()
        coverage = dict(account=x['account'],observed=x['observed'],saved=saved,
                        newly_seen=sorted(set(saved)-previous),
                        missing_review=sorted(previous-set(saved)))
    return dict(coverage=coverage, revision=x['revision'], account=x['account'], source=sid, observed=x['observed'],
                digest=j.sha(j.enc(x)), items=rows)


def decide(d, item, checked):
    post = item['posting_id']
    def result(action, reason, job=None):
        return dict(action=action, reason=reason, job_id=job,
                    url='https://www.linkedin.com/jobs/view/'+post)
    if item['applied'] or j.one(d,'select 1 from linkedin_history where posting_id=?',(post,)):
        return result('protect','Applied history. Leave this listing alone.')
    matches = j.rows(d,'''select j.*,c.name,l.confidence from job_listings l
        join jobs j on j.id=l.job_id join companies c on c.id=j.company_id
        where l.provider='linkedin.com' and l.external_id=?''',(post,))
    if not matches:
        return result('review','Unlinked posting. Resolve employer, requisition and reposts before intake.')
    r = matches[0]
    job = r['id']
    names = {r['name'].casefold()} | {a[0].casefold() for a in d.execute(
        'select alias from aliases where company_id=?',(r['company_id'],))}
    if (not checked or r['confidence']!='verified' or item['company'].strip().casefold() not in names
            or item['title'].strip().casefold()!=r['title'].strip().casefold()
            or any(r[k] and str(r[k]).strip().casefold()!=str(item.get(k) or '').strip().casefold()
                   for k in ('req_id','location'))):
        return result('review','Incomplete Applied check or conflicting identity.',job)
    if j.one(d,'''select 1 from job_listings l join linkedin_history h on h.posting_id=l.external_id
                  where l.job_id=? and l.provider='linkedin.com' ''',(job,)):
        return result('protect','Applied on another linked listing.',job)
    if j.one(d,"select 1 from application_events where event_type='linkedin_applied' and application_id in (select id from applications where job_id=?)",(job,)):
        return result('protect','Applied stage already recorded.',job)
    attempts = j.rows(d,'select * from applications where job_id=?',(job,))
    if attempts:
        if r['state']!='Applied' or r['queue']!='history':
            return result('protect','Reconcile application history.',job)
        if (len(attempts)==1 and item['saved'] and item.get('application_id')==attempts[0]['id']
                and j.one(d,"select 1 from application_history where application_id=? and status in ('applied','received','interview','offer','accepted')",
                          (attempts[0]['id'],))
                and j.one(d,"select 1 from application_events where application_id=? and event_type in ('applied','received') and trim(evidence)!=''",
                          (attempts[0]['id'],))):
            return result('mark_applied','Check the linked submission receipt before changing stage.',job)
        return result('protect','Application on file. Check the exact attempt.',job)
    if (r['queue']=='history' or r['state'] in ('Applied','Held','Hold','Closed')
            or j.one(d,'select 1 from job_holds where job_id=?',(job,))
            or j.one(d,'select 1 from potential_duplicates where candidate=?',(job,))
            or any(a[0].casefold() in names for a in d.execute('select company from review_flags where resolved is null'))
            or any(a[0].casefold() in names and a[1].casefold()==r['title'].casefold()
                   for a in d.execute('select company,title from linkedin_history'))):
        return result('review','Protected opening or unresolved overlap.',job)
    if r['state']=='Rejected':
        if item['saved'] and item.get('pass_confirmed') is not True:
            return result('review','Confirm the applicant personally passed on this opening.',job)
        return result('unsave' if item['saved'] else 'unchanged','Passed opening, no Applied match.',job)
    if item['saved']:
        return result('unchanged','Already saved.',job)
    if r['state']=='Active' and r['queue'] in ('main','US','India') and item.get('screened') is True:
        return result('save','Screened and active.',job)
    return result('review','Complete screening first.',job)


def record(d, x, proof):
    proposal = plan(d,x)
    sid = proposal['source']
    need(policy.settings(d)['sources'][sid]['permission']=='stage','Read-only source')
    need(proof['digest']==proposal['digest'] and proof['account']==proposal['account'],'Wrong observation')
    post = proof['posting_id']
    row = proposal['items'][post]
    action = row['action']
    need(action in ACTIONS and action==proof['action'], 'Action changed or blocked')
    need(proof['permission'] is True and proof['approval_reference'].strip(), 'Record exact permission')
    need(stamp(x['observed']) <= stamp(proof['observed']) <= datetime.now(timezone.utc),'Check readback time')
    need(type(proof['saved']) is bool and type(proof['applied']) is bool,'Read back both states')
    verified = proof['applied'] if action=='mark_applied' else (
        not proof['applied'] and proof['saved']==(action=='save'))
    need(proof['evidence'].strip(), 'Supply readback evidence')
    receipt = dict(proposal=row, before=next(i for i in x['items'] if i['posting_id']==post),
                   after=proof, verified=verified, revision=x['revision'])
    name = 'public.history.linkedin.'+proposal['digest']+'.'+post
    ops = [manage.intake.insert('preferences',name=name,value=receipt)]
    if verified and action=='mark_applied':
        obs = receipt['before']
        ops.append(manage.intake.insert('application_events',application_id=obs['application_id'],
            event_type='linkedin_applied',occurred=proof['observed'],evidence=proof['evidence'],
            reference=row['url'],source_type='linkedin'))
        ops.append(manage.intake.insert('linkedin_history',company=obs['company'],title=obs['title'],
            location=obs.get('location'),url=row['url'],posting_id=post,notes=proof['evidence'],
            observed=proof['observed'],application_id=obs['application_id'],review='verified'))
    return manage.write(d,'LinkedIn readback '+action,ops,x['revision'])


def sync(d,x):
    proposal = plan(d,x)
    sid = proposal['source']
    need(policy.settings(d)['sources'][sid]['permission']=='stage','Read-only source')
    name = 'public.history.linkedin.scan.'+proposal['digest']
    # Keep observations separate from applications. Never infer removals from omissions.
    ops = [manage.intake.insert('preferences',name=name,value=dict(scan=x,plan=proposal))]
    if proposal['coverage']:
        ops.append(manage.up(d,'linkedin.checkpoint.'+sid,proposal['coverage']))
    return manage.write(d,'LinkedIn observations',ops,x['revision'])


if __name__=='__main__':
    cli_paths()
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scan',type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--sync',action='store_true')
    mode.add_argument('--record',type=Path)
    args=parser.parse_args()
    def load(path):
        need(path.resolve().is_relative_to(j.P.resolve()),'Use a private packet')
        return json.loads(path.read_text(encoding='utf8'))
    data=load(args.scan)
    db=j.open_db()
    try:
        print(j.enc(record(db,data,load(args.record)) if args.record else
                    sync(db,data) if args.sync else plan(db,data)))
    finally:
        db.close()
