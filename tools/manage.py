"""Commands for the assistant or a local operator. All mutations use jobs.commit."""
import sys,uuid,json,re,datetime as dt,importlib.util,sqlite3,platform,os
from pathlib import Path
import jobs as j,policy as p,intake
from policy import need
def up(d,name,v):
    if p.pref(d,name) is None:return intake.insert('preferences',name=name,value=v)
    return dict(op='update',table='preferences',key={'name':name},values={'value':v})
def write(d,reason,ops,rev):
    r=j.commit(d,dict(request_id=str(uuid.uuid4()),rev=int(rev),reason=reason,ops=ops))
    need(j.one(d,'select receipt from receipts where request_id=?',(r['request_id'],))['receipt']==j.enc(r),'Missing receipt')
    j.dash(d)
    return r
def versioned(d,name,value,rev):
    op=up(d,name,value);op['confirmed']=True
    return write(d,'Confirmed '+name,[op,intake.insert('preferences',name='public.history.'+str(rev)+'.'+name,value={'old':p.pref(d,name),'new':value})],rev)
def current_jobs(d):
    return j.rows(d,'select job_id,queue,rank,company,title,inputs,priority,url from next_jobs')
def health(d,s):
    sys.path.insert(0,str(p.ROOT))
    import platforms
    return dict(revision=j.rev(d),tracker=j.validate(d),dashboard=(j.P/'Dashboard.html').is_file(),
        setup=s['setup'],bases=len(p.base_set(d)),facts=d.execute('select count(*) from achievements').fetchone()[0],
        definitions=platforms.report(),agent_runtime='Test separately on each host. File checks alone do not establish availability.',
        pdf={k:bool(importlib.util.find_spec(k)) for k in ('reportlab','fitz','numpy')},
        sources={k:('manual' if k=='manual' else 'disabled' if not v['enabled'] else 'configured, verify access') for k,v in s['sources'].items()},
        schedules='Verify in host, including folder permissions',limits=s['limits'],notifications=j.notices.summary(d),
        software=[platform.python_version(),sqlite3.sqlite_version],stale_rules=due(d,s))
def due(d,s):
    return [r[0] for r in d.execute("select name from preferences where name glob 'guide.active.*'") if status(d,s,r[0][13:])['due']]
def status(d,s,key):
    need(re.fullmatch('[a-z0-9][a-z0-9_-]{1,75}',key),'Use a country-role-language key')
    rule=p.pref(d,'guide.active.'+key);proposed=p.pref(d,'guide.proposal.'+key)
    policy=s['resume'];date=dt.date.today()
    age=(date-dt.date.fromisoformat(rule['checked'])).days if rule else None
    pending=proposed if proposed and proposed!=rule else None
    return dict(market=key,active=rule,proposal=pending,age_days=age,mode=policy['guidance'],
       due=(not rule or age>=policy['refresh_days'] or policy['guidance']=='every_application'),
       instructions='Always check the employer posting. Use the research procedure in guide/Markets.md. Do not replace approved rules without consent.')
def checkrule(rule):
    need(all(rule.get(k) for k in ('market','checked','sources','guidance','changes','confidence')),'Incomplete guidance evidence')
    need(dt.date.fromisoformat(rule['checked'])<=dt.date.today(),'Future check date')
    need(isinstance(rule['sources'],list) and len(rule['sources'])>=1,'Cite the actual sources')
    for item in rule['sources']:
        intake.canonical(item['url'])
        need(item.get('publisher') and item.get('finding'),'Give source and finding')
    opts=rule.get('layout',{})
    need(isinstance(opts,dict) and opts.get('paper','A4') in ('A4','Letter') and opts.get('max_pages',2) in (1,2,3) and opts.get('template','clear') in ('clear','custom','classic','legacy'),'Unsupported market layout')
    return rule
def reserve(d,s,key,proposal,rev):
    need(re.fullmatch('[a-zA-Z0-9_-]{1,75}',key),'Use a stable run ID')
    name='public.run.'+key
    prior=p.pref(d,name,{})
    need(set(proposal)<=set(['jobs_per_run','web_checks','agent_calls','cost','currency','review_rounds']),'Unexpected resource')
    v={}
    for k in ('jobs_per_run','web_checks','agent_calls','review_rounds'):
        n=proposal.get(k,0);need(type(n)==int and n>=0,'Nonnegative increments only')
        v[k]=prior.get(k,0)+n
    if 'cost' in proposal:
        need(type(proposal['cost']) in (int,float) and proposal['cost']>=0,'Nonnegative cost required')
        v['cost']=prior.get('cost',0)+proposal['cost'];v['currency']=proposal.get('currency')
    a=p.budget(s,v)
    if a['allowed']:a['receipt']=write(d,'Reserve usage '+key,[up(d,name,v)],rev)
    a['projected']=v
    return a
def operate(d,args):
    cmd,*a=args
    j.validate(d);s=p.settings(d);rev=j.rev(d)
    if cmd=='health':return health(d,s)
    if cmd=='settings':return dict(rev=rev,settings=s)
    if cmd in ('preview','configure'):
        value=p.validate(p.read(a[0]));ranked=current_jobs(d);w=p.weights(value)
        for r in ranked:r.update(proposed=p.mark(json.loads(r.pop('inputs')),w)['priority'])
        if cmd=='preview':return dict(rev=rev,changes=[k for k in s if value[k]!=s[k]],requires_reassessment=p.scope(s)!=p.scope(value),comparison_only=sorted(ranked,key=lambda x:-x['proposed']))
        need(len(a)==3 and a[2]=='--confirmed','Confirm only after preview and owner approval')
        return versioned(d,p.NAME,value,a[1])
    if cmd=='reserve':return reserve(d,s,a[0],p.read(a[1]),a[2])
    if cmd=='explain':
        score=j.one(d,'select * from scores where job_id=? order by id desc limit 1',(int(a[0]),))
        need(score,'Unscored. Check posting, eligibility, history and evidence.')
        w=json.loads(score['weights']);v=json.loads(score['inputs'])
        return dict(job=int(a[0]),state=j.one(d,'select state,queue from jobs where id=?',(int(a[0]),)),score_id=score['id'],base=score['base'],inputs=dict(zip(p.NAMES,v)),weights=w,**p.mark(v,w),review=json.loads(score['review'] or '{}'),historical=not bool(score['review']))
    if cmd=='calibrate':
        rows=p.read(a[0])
        need(type(rows)==list and len(rows)==3,'Compare three openings')
        trial=p.weights(p.validate(p.read(a[1]))) if len(a)>1 else p.weights(s)
        out=[]
        for x in rows:
            need(x.get('eligibility') in ('eligible','unclear','unmet') and x.get('title'),'Supply title and screening decision')
            v=dict(title=x['title'],eligibility=x['eligibility'])
            if v['eligibility']=='eligible':
                v['current']=p.mark(x['inputs'],p.weights(s))['priority']
                v.update(p.mark(x['inputs'],trial))
            out.append(v)
        return sorted(out,key=lambda item:-item.get('priority',-1))
    if cmd=='compare':
        data=p.read(a[0]);return p.compare(data['initial'],data['independent'],p.weights(s)[:5])
    if cmd=='layout':
        r=status(d,s,a[0])
        active=r['active'] or {}
        style=s['resume']
        opts={k:style[k] for k in ('template','paper','max_pages')}
        local=active.get('layout',{})
        conflict=[k for k in style['locked_fields'] if k in local and local[k]!=style.get(k)]
        for k,v in local.items():
            if k not in conflict:opts[k]=v
        return dict(layout=opts,language=active.get('language',style['language']),writing=style['style'],
                    market=a[0],active_rule_hash=p.digest(active) if active else None,
                    guidance=active.get('guidance'),requires_verification=r['due'],unresolved_conflicts=conflict,
                    pending_change=bool(r['proposal']))
    if cmd=='guide':
        sub,key,*extra=a
        r=status(d,s,key)
        if sub=='check':return r
        if sub=='refresh':
            proposal=checkrule(p.read(extra[0]))
            current=r['active']
            need(current and proposal['market']==key and not r['proposal'],'Review the outstanding proposal first')
            need({k:v for k,v in current.items() if k!='checked'}=={k:v for k,v in proposal.items() if k!='checked'},'Material change. Stage a proposal.')
            need(proposal['checked']>current['checked'],'Already verified for this date')
            return write(d,'Verified unchanged guidance '+key,[up(d,'guide.active.'+key,proposal),up(d,'guide.proposal.'+key,proposal),intake.insert('preferences',name='public.history.'+str(extra[1])+'.guide.'+key,value=current)],extra[1])
        if sub=='propose':
            proposal=checkrule(p.read(extra[0]));need(proposal['market']==key,'Wrong market')
            return write(d,'Stage research for '+key,[up(d,'guide.proposal.'+key,proposal)],extra[1])
        need(sub=='approve' and extra[-1]=='--confirmed' and r['proposal'],'Confirm a pending proposal')
        return versioned(d,'guide.active.'+key,checkrule(r['proposal']),extra[0])
    if cmd=='intake':
        sid,path,*flags=a
        source=s['sources'][sid];records=intake.load(path,source)
        dry=not flags
        if not dry:
            need(flags[0]=='--stage' and len(flags)==2 and rev==int(flags[1]),'Recheck revision before staging')
            need(source['enabled'] and source['permission']=='stage','Source disabled or read-only')
        need(0<len(records)<=s['limits']['max_jobs_per_run'],'Empty input or job batch over limit. Check source or split the work.')
        norm=[intake.normalize(x,sid,source) for x in records];out=[]
        for z in norm:
            action,ops=intake.plan(d,z,sid)
            row=dict(company=z['company'],title=z['title'],action=action,full=z['full'])
            if ops and not dry:
                row['receipt']=write(d,'Intake from '+sid,ops,rev)
                rev=row['receipt']['rev']
            out.append(row)
        return dict(dry_run=dry,revision=rev,results=out)
    raise ValueError('See guide/Commands.md for supported operations')
def main():
    d=j.open_db()
    try:print(json.dumps(operate(d,sys.argv[1:]),ensure_ascii=False,indent=2))
    finally:d.close()
if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    main()
