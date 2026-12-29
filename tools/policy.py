"""Portable user settings, review provenance, score explanations and resource checks."""
import json, hashlib, math, datetime as dt, re
import preference_feedback as feedback
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
NAME='public.settings'
NAMES=['Responsibilities','Technical and domain knowledge','Outcomes and scale','Ownership','Mandatory qualifications','Preferred work','Scope','Learning','Industry and growth','Location and lifestyle','Feasibility','Compensation','Urgency']
def need(ok,msg):
    if not ok:raise ValueError(msg)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def encode(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))
def digest(x):return hashlib.sha256(encode(x).encode()).hexdigest()
def pref(d,key,default=None):
    row=d.execute('select value from preferences where name=?',(key,)).fetchone()
    return json.loads(row[0]) if row else default
def settings(d):
    return validate(pref(d,NAME,read(ROOT/'Templates/Settings.json')))
def weights(s):return [n for k in ('fit','career','priority') for n in s['ranking'][k]]
def valid_numbers(a,n,upper=10):
    return type(a)==list and len(a)==n and all(type(v) in (int,float) and 0<=v<=upper for v in a)
def validate(s):
    default=read(ROOT/'Templates/Settings.json')
    need(set(s)==set(default) and s['format']==1,'Unsupported settings format')
    for k in ['profile','resume','ranking','limits','setup','notifications']:
        need(set(s[k])==set(default[k]),'Check keys under '+k)
    for k in ('fit','career','priority'):
        a=s['ranking'][k]
        need(valid_numbers(a,5,100) and abs(sum(a)-100)<1e-8,'Use five nonnegative percentages totaling 100 for '+k)
    need(set(s['ranking']['regions'])<={'US','India'},'Use main or an optional supported regional preset')
    for k,t in s['profile'].items():need(type(t)==type(default['profile'][k]),'Profile field type '+k)
    need(all(type(x)==bool for x in s['setup'].values()),'Use boolean confirmations')
    need(s['sources'].get('manual')==default['sources']['manual'],'Keep manual intake available')
    for sid,c in s['sources'].items():
        need(re.fullmatch('[a-z][a-z0-9_-]{0,47}',sid) and c['kind'] in ('manual','website','email','file','greenhouse','lever','linkedin'),'Unknown source format or ID')
        need(type(c['enabled'])==bool and c['permission'] in ('read','stage') and isinstance(c['schedule'],str),'Confirm source access and cadence')
        need(set(c)<={'kind','permission','enabled','schedule','label','url','fields','tested_on','task_ref'},'Unexpected source field')
        if c.get('url'):need(c['url'].startswith('https://') and '@' not in c['url'] and '?' not in c['url'],'Enter public HTTPS source URL without credentials or query')
        if c['enabled'] and sid!='manual':
            need(bool(c.get('tested_on')),'Run a read-only test first and record tested_on')
            dt.date.fromisoformat(c['tested_on'])
        if not c['enabled']:need(c['schedule']=='off','Disable old source schedule first')
    m=s['resume']
    need(m['paper'] in ('A4','Letter') and m['max_pages'] in (1,2,3) and m['guidance'] in ('when_due','every_application','locked') and 1<=m['refresh_days']<=365,'Invalid resume policy')
    need(m['template'] in ('clear','classic','custom','legacy') and type(m['style'])==type(m['locked_fields'])==list,'Invalid template or style')
    lim=s['limits']
    need(lim['mode'] in ('lean','balanced','deep'),'Unknown mode')
    for k in ('max_jobs_per_run','max_web_checks','max_review_rounds','max_agent_calls'):
        need(type(lim[k])==int and 0<=lim[k]<=1000,'Invalid limit '+k)
    need(lim['max_cost'] is None or (type(lim['max_cost']) in (int,float) and lim['max_cost']>=0 and lim['currency']),'Set cost ceiling and currency')
    need(s['notifications']['delivery']=='inbox','Only private inbox delivery is supported')
    encode(s)
    return s
def dot(v,w):return round(sum(a*b for a,b in zip(v,w))/100,10)
def mark(a,w):
    need(valid_numbers(a,13),'Supply 13 ratings between 0 and 10')
    fit=dot(a[:5],w[:5]);career=dot(a[5:10],w[5:10])
    pieces=[fit,career]+a[10:]
    return dict(fit=fit,career=career,priority=round(dot(pieces,w[10:]),8),contributions={k:round(v*z/100,6) for k,v,z in zip(['Fit','Goals','Feasibility','Pay','Urgency'],pieces,w[10:])})
def scope(s):
    return digest([s['ranking'],{k:v for k,v in s['profile'].items() if k not in ('timezone','previous_applications_checked')}])
def base_set(d):
    return [list(r) for r in d.execute('select family,b.version,d.sha256 from bases b join documents d on d.id=b.doc_id where b.active=1 order by family')]
def compare(a,b,w):
    need(valid_numbers(a,5) and valid_numbers(b,5),'Five initial and independent factors required')
    signed=round(dot(a,w)-dot(b,w),10)
    gaps=[round(abs(x-y),8) for x,y in zip(a,b)]
    return dict(initial_fit=dot(a,w),reviewer_fit=dot(b,w),signed_gap=signed,absolute_gap=abs(signed),gaps=gaps,
                large_factors=[NAMES[i] for i,v in enumerate(gaps) if v>=2],
                level='deep' if abs(signed)>1 else 'reconcile' if abs(signed)>.5 else 'standard')
def prepare(d,v):
    s=settings(d);w=weights(s);raw=v.get('inputs')
    vec=json.loads(raw) if isinstance(raw,str) else raw
    mark(vec,w)
    audit=v.get('review')
    need(isinstance(audit,dict),'Missing independent review. Keep this job pending.')
    job=v['job_id']
    jd=d.execute('select sha256 from job_descriptions where job_id=? and kind="full" order by id desc limit 1',(job,)).fetchone()
    e=d.execute('select id from eligibility where job_id=? order by id desc limit 1',(job,)).fetchone()
    need(jd and jd[0]==audit.get('jd_sha256') and e and e[0]==audit.get('eligibility_id'),'Check full JD digest and latest eligibility ID')
    bases=base_set(d)
    need(v.get('base') in [a+' '+b for a,b,_ in bases],'Register and verify the approved original first')
    need(audit.get('decision') in ('eligible','unclear','unmet'),'Record screening decision')
    for key in ['evidence','inventory','problem','gap','match','reason','reconciliation','reviewer_findings']:
        need(isinstance(audit.get(key),str) and audit[key].strip(),'Missing '+key)
    need(audit['match'] in ('Direct','Transferable','Stretch','Missing','Unknown'),'Check work match')
    flags=[]
    need(isinstance(audit.get('mandatory'),list) and audit['mandatory'],'Supply both mandatory maps or document no strict minimum')
    for c in audit['mandatory']:
        need(c.get('clause') and c.get('evidence'),'Missing clause evidence')
        for k in ('initial','independent','final'):
            need(c.get(k) in ('verified','transferable','unclear','unmet','none'),'Missing qualification status')
        if c['initial']!=c['independent'] or c.get('routes_differ'):flags.append(c['clause'])
        if c['final'] in ('unclear','unmet'):need(audit['decision']!='eligible','Unresolved or unmet mandatory criterion')
    stats=compare(audit['initial'],audit['independent'],w[:5])
    if flags or stats['large_factors'] or stats['level']!='standard' or audit['initial']!=vec[:5]:
        need(audit.get('resolution_detail'),'Document each triggered check and correction')
    if audit['decision']=='eligible':need(audit['match'] in ('Direct','Transferable'),'Resolve the central work match before ranking')
    rules=feedback.active(d)
    current_sha=feedback.packet_sha(rules)
    blocked=feedback.check_review(rules,audit.get('rules_sha256',current_sha if not rules else None),audit.get('rule_findings',[]))
    audit.update(stats,conflicts=flags,policy=scope(s),bases=bases,final=vec[:5],scoring=mark(vec,w),rules_sha256=current_sha,preference_blocked=blocked,rule_findings=audit.get('rule_findings',[]))
    v['weights']=encode(w);v['review']=encode(audit)
    v['rationale']='JDReviewPermanent1\nJDCalibration1\n'+v['review']+'\nJDReviewV1='+encode(audit['independent'])
    return v
def reroute(d):
    s=settings(d);bases=base_set(d);rules=feedback.active(d);passed=feedback.current_passes(d)
    for r in d.execute("select p.job_id,p.queue,p.priority,s.review,(select sha256 from job_descriptions where job_id=p.job_id order by id desc limit 1),(select max(id) from eligibility where job_id=p.job_id) from pipeline p left join scores s on s.id=(select max(id) from scores where job_id=p.job_id) where p.state='Active'").fetchall():
        i,q,pr,raw,jd,e=r
        a=json.loads(raw or '{}')
        if str(i) in passed:
            d.execute("update jobs set state='Rejected',queue='deferred' where id=?",(i,));continue
        try: blocked=feedback.check_review(rules,a.get('rules_sha256',feedback.packet_sha([])),a.get('rule_findings',[]))
        except ValueError: blocked=['missing_or_stale']
        if blocked or (a.get('policy')!=scope(s) or a.get('bases')!=bases or a.get('jd_sha256')!=jd or a.get('eligibility_id')!=e or a.get('decision')!='eligible'):
            d.execute("update jobs set state='Pending' where id=?",(i,));continue
        need(q=='main' or q in s['ranking']['regions'],'Confirm regional preset or choose main')
        if q=='India' and pr<=9:
            d.execute("update jobs set state=?,queue=? where id=?",('Rejected' if pr<9 else 'Pending','deferred' if pr<9 else 'India',i))
def budget(s,usage):
    lim=s['limits'];why=[]
    for k in ('jobs_per_run','web_checks','review_rounds','agent_calls'):
        v=usage.get(k,0)
        need(type(v)==int and v>=0,'Bad usage count')
        if v>lim['max_'+k]:why.append(k)
    if lim['max_cost'] is not None:
        if usage.get('currency')!=lim['currency'] or type(usage.get('cost')) not in (int,float) or not 0<=usage['cost']<=lim['max_cost']:why.append('cost unknown or over cap')
    return dict(allowed=not why,limits=lim,blocked=why)
