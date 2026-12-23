"""Notification delta. Uses existing preferences and the enclosing write transaction."""
from datetime import datetime
from html import escape
from urllib.parse import urlsplit
import json
def prefs(d):
    return {k:json.loads(v) for k,v in d.execute("select name,value from preferences where name glob 'notice_v1.*'")}
def today(d):
    rec=d.execute("select value from preferences where name in ('public.settings','profile') order by name desc limit 1").fetchone()
    zone=None
    if rec:
        try:
            from zoneinfo import ZoneInfo
            cfg=json.loads(rec[0]);name=cfg.get('profile',cfg).get('timezone')
            if name:zone=ZoneInfo(name)
        except (ValueError,KeyError,AttributeError,TypeError):pass
    return datetime.now(zone).date().isoformat()
def inbox(d,day=None):
    day=day or today(d)
    result=[]
    for original in prefs(d).values():
        for due in [False,True]:
            if due and not (original.get('due') and original['due']<=day and not original.get('ended')):continue
            n=dict(original)
            n['alert']=n['id']+(':due' if due else '')
            n['variant']='due' if due else 'original'
            if due:
                n.update(label='Hold review due',read=n.get('dueRead',False),decision=n.get('dueDecision'),date=n['due'])
            n['requested']=not n.get('ended') and n.get('decision')=='review'
            n['unread']=not n.get('read') and not n.get('ended')
            result.append(n)
    return sorted(result,key=lambda n:(bool(n['requested']),n['variant']=='due' and not n.get('decision'),n['unread'],n.get('date',''),n.get('rev',0),n['id']),reverse=True)
def summary(d):
    ns=inbox(d)
    return dict(unread=sum(bool(n['unread']) for n in ns),requested=[n['alert'] for n in ns if n['requested']],due=[n['alert'] for n in ns if n['variant']=='due' and not n.get('decision')])
def write(d,n):
    d.execute('insert into preferences(name,value) values(?,?) on conflict(name) do update set value=excluded.value',(n['id'],json.dumps(n,ensure_ascii=False,separators=(',',':'))))
def respond(d,a,stamp):
    ident=a['alert'];kind=a['action']
    n=next((x for x in inbox(d) if x['alert']==ident),None)
    if not n or n.get('ended'):raise ValueError('Refresh the inbox before acting.')
    record=prefs(d)[n['id']]
    due=n['variant']=='due'
    r,k=('dueRead','dueDecision') if due else ('read','decision')
    if kind not in ('read','review','keep','resolve'):raise ValueError('Unknown notice action')
    if kind=='keep' and n['kind'] not in ('hold','repost'):raise ValueError('No active hold')
    if kind=='resolve':
        if record.get(k)!='review' or not str(a.get('finding') or '').strip():raise ValueError('Record a review finding first')
        record[k]='resolved'
    if kind in ('keep','review'):record[k]=kind
    if kind!='resolve':record[r]=True
    record.setdefault('history',[]).append(dict(at=stamp,action=kind,variant=n['variant'],finding=a.get('finding')))
    write(d,record)
def before(d):
    return ({r[0] for r in d.execute('select id from jobs')},{r[0] for r in d.execute('select id from application_events')},{r[0] for r in d.execute('select id from applications')})
def hold_states(d):
    result={}
    for h in d.execute("select * from job_holds order by job_id,scope"):
        job=h['job_id']
        row=d.execute('select p.*,j.company_id from pipeline p join jobs j on j.id=p.job_id where p.job_id=?',(job,)).fetchone()
        previous=None
        if h['reason']=='duplicate_review':
            previous=d.execute("""select coalesce(a.original_link,p.url) from potential_duplicates t join applications a on a.id=t.existing join pipeline p on p.job_id=a.job_id where t.candidate=? order by a.applied_date desc limit 1""",(job,)).fetchone()
            if not previous:
                previous=d.execute("select h.url from linkedin_history h join job_listings l on h.posting_id=l.external_id where l.job_id=? and l.provider='linkedin.com' limit 1",(job,)).fetchone()
        key=h['rule_id'] or ('auto.'+str(job))
        rule=d.execute('select value from preferences where name=?',(key,)).fetchone()
        detail=json.loads(rule[0]).get('detail') if rule else None
        result[(job,key)]=dict(material=detail,scope=h['scope'],code=h['reason'],reason=h['review_trigger'],due=h['review_date'],detail=detail or row['notes'],prior=previous[0] if previous else None)
    return result
def sync(d,old,rev,stamp):
    previous_jobs,previous_events,previous_apps=old
    notices=prefs(d);added=[];ended=[]
    day=today(d)
    def add(job,kind,label,reason,**extra):
        p=d.execute('select * from pipeline where job_id=?',(job,)).fetchone()
        name=f'notice_v1.{rev}.{kind}.{job}.{len(added)}'
        if name in notices:raise ValueError('Notification identity conflict')
        n=dict(id=name,job=job,company=p['company'],title=p['title'],location=p['location'],url=p['url'],kind=kind,label=label,date=day,read=False,rev=rev,reason=reason,history=[],**extra)
        write(d,n);added.append(name)
    active={(v['job'],v['rule']):v for v in notices.values() if v.get('rule') and not v.get('ended')}
    states=hold_states(d)
    for key,n in active.items():
        fields=states.get(key)
        if fields is None or any(n.get(k)!=fields[k] for k in ('code','scope','due','reason','prior','material')):
            n['ended']=stamp
            n.setdefault('history',[]).append(dict(at=stamp,action='superseded' if fields else 'ended'))
            write(d,n);ended.append(n['id'])
        else:
            job=d.execute('select url,title,company,location from pipeline where job_id=?',(key[0],)).fetchone()
            if any(n.get(k)!=job[k] for k in job.keys()) or n.get('detail')!=fields['detail']:
                n.update(dict(job));n['detail']=fields['detail'];write(d,n)
    for key,fields in states.items():
        if key in active and not active[key].get('ended'):continue
        duplicate=fields['code']=='duplicate_review'
        add(key[0],'repost' if duplicate else 'hold','Possible repost' if duplicate else 'On hold',rule=key[1],**fields)
    for j in d.execute("select j.id from jobs j join favorites f on j.company_id=f.company_id where j.queue!='history'"):
        if j[0] not in previous_jobs:add(j[0],'favorite','New job at a favorite company','Review the posting, fit and eligibility.')
    apps=set()
    for e in d.execute('select e.*,a.job_id from application_events e join applications a on a.id=e.application_id order by e.id'):
        if e['id'] in previous_events:continue
        k=e['event_type'];aid=e['application_id']
        if k not in ('applied','received','rejected'):continue
        if k=='applied':
            if aid in apps:continue
            apps.add(aid)
        label,reason={'applied':('Application submitted','Check the saved application.'),'received':('Receipt confirmed','The employer acknowledged the application.'),'rejected':('Application rejected','The original application is still in your history.')}[k]
        add(e['job_id'],k,label,reason,application=aid,event=e['id'])
    for a in d.execute('select id,job_id from applications'):
        if a[0] not in previous_apps and a[0] not in apps:add(a[1],'applied','Application recorded','Review the saved application.',application=a[0])
    saved=prefs(d)
    if not set(added)<=saved.keys() or set(states)!={(v['job'],v['rule']) for v in saved.values() if v.get('rule') and not v.get('ended')}:raise ValueError('Missing hold notice')
    return dict(new=added,ended=ended)
def render(d,session=None):
    ns=inbox(d);rev=d.execute('select rev from live_state').fetchone()[0]
    def esc(s):return escape(str(s or ''))
    def link(url,title):
        try:ok=url and urlsplit(url).scheme in ('https','http') and urlsplit(url).hostname
        except ValueError:ok=False
        return f'<a href="{esc(url)}" rel="noreferrer noopener" target="_blank">{title}</a> ' if ok else ''
    count=sum(bool(n['unread']) for n in ns)
    info='Choose an action below. Viewing a notice leaves it unread.' if session else 'Viewing leaves notices unread. Ask the assistant to open the interactive inbox, or tell the assistant which alert to mark read, keep on hold or review.'
    out=[f'<details open><summary>Notifications · {count} unread</summary><p>{info}</p>']
    if not ns:out.append('<p>No notifications yet.</p>')
    for n in ns:
        status='Archived' if n.get('ended') else 'Review requested' if n['requested'] else 'Unread' if n['unread'] else {'resolved':'Reviewed','keep':'Kept on hold'}.get(n.get('decision'),'Read')
        out.append(f'<article style="border-top:1px solid #ccdcd9;padding:12px 0"><strong>{status} · {esc(n["label"])}</strong> &nbsp; {esc(n["date"])}<br><b>{esc(n["company"])} · {esc(n["title"])}</b> &nbsp; #{n["job"]} {esc(n.get("location"))}<br>')
        if n.get('rule'):
            out.append(esc(n['scope'].title()+' · '+n['code'].replace('_',' '))+' · ')
        out.append(esc(n['reason']))
        if n.get('due'):out.append(' · Review '+esc(n['due']))
        if n.get('detail'):out.append('<br>'+esc(n['detail']))
        out.append('<br>'+link(n.get('url'),'Posting')+link(n.get('prior'),'Earlier posting')+'<code>'+esc(n['alert'])+'</code>')
        if session and not n.get('ended'):
            buttons=[]
            if n['unread']:buttons.append(('read','Mark read'))
            if n.get('rule') and n.get('decision')!='keep':buttons.append(('keep','Keep on hold'))
            if not n['requested']:buttons.append(('review','Request review'))
            out.append(f'<form method="post" action="/{session}/"><input type="hidden" name="rev" value="{rev}"><input type="hidden" name="alert" value="{esc(n["alert"])}">')
            for k,label in buttons:out.append(f'<button style="margin:8px 8px 0 0;padding:7px" name="action" value="{k}">{label}</button>')
            out.append('</form>')
        if n.get('history'):
            out.append('<details><summary>History</summary>'+''.join('<p>'+esc(x['at'])+' · '+esc(x['action'])+' '+esc(x.get('variant'))+' '+esc(x.get('finding'))+'</p>' for x in n['history'])+'</details>')
        out.append('</article>')
    out.append('</details>')
    return ''.join(out)
