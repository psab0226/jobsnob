"""Local JobSnob store. All writes, including imports, use a checked transaction."""
import os,sys,sqlite3,json,hashlib,datetime as dt,tempfile,uuid,re
from pathlib import Path
from checks import check,search
from dashboard import refresh
import notices,policy,application_gates as gates,preference_feedback as feedback
os.umask(0o077)
T=Path(__file__).resolve().parent
from jobsnob_home import private_dir
P=private_dir()
DB=P/'Jobs.sqlite'
def require(ok,why):
    if not ok: raise ValueError(why)
def now(): return dt.datetime.now().astimezone().isoformat(timespec='seconds')
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(s):return hashlib.sha256(s if isinstance(s,bytes) else s.encode()).hexdigest()
def rows(db,s,args=()):return [dict(r) for r in db.execute(s,args)]
def one(db,s,args=()):
    r=db.execute(s,args).fetchone()
    return dict(r) if r is not None else None
def rev(db):return db.execute('SELECT rev FROM live_state WHERE id=1').fetchone()[0]
def open_db():
    require(not P.is_symlink(),'Use your own private folder')
    require(DB.is_file() and not DB.is_symlink(),'Missing tracker. Recover a backup if this is a returning user.')
    d=sqlite3.connect(DB.resolve().as_uri()+'?mode=rw',uri=True,timeout=15,isolation_level=None)
    d.row_factory=sqlite3.Row
    d.execute('pragma foreign_keys=on')
    return d
def init():
    require(not P.is_symlink(),'Use a dedicated private folder.')
    if DB.exists():return 'existing'
    require(not P.exists() or not list(P.iterdir()),'Existing private data. Do not reset.')
    P.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    P.mkdir(mode=0o700,exist_ok=True)
    for n in ['Backups','Career','Packets','Applications','Changes']:(P/n).mkdir(mode=0o700)
    with DB.open('xb'):pass
    d=open_db()
    try:
        d.executescript((T/'schema.sql').read_text(encoding='utf-8'))
        d.execute("insert into live_state values(1,0,'live',?,2)",(now(),))
        check(d)
    finally:d.close()
    return 'created'
def backup(d):
    target=P/'Backups'/('r%08d.sqlite'%rev(d))
    if not target.exists():
        tmp=target.with_suffix('.'+uuid.uuid4().hex+'.tmp')
        source=open_db();copy=sqlite3.connect(tmp)
        try:
            source.backup(copy)
            check(copy)
            require(rev(copy)==rev(d),'Backup version conflict')
        finally:copy.close();source.close()
        os.replace(tmp,target)
    copy=sqlite3.connect(target.resolve().as_uri()+'?mode=ro',uri=True)
    try:
        check(copy)
        require(rev(copy)==rev(d),'Wrong backup revision')
        require(list(copy.iterdump())==list(d.iterdump()),'Backup content mismatch')
    finally:copy.close()
    return target.name
def document(v):
    f=(P/v['path']).resolve()
    require(f.is_relative_to(P.resolve()) and f.is_file() and f.relative_to(P.resolve()).parts[0] in ('Applications','Packets','Career'),'File outside private document folders')
    raw=f.read_bytes();h=sha(raw)
    return dict(id=v['id'],kind=v['kind'],filename=f.name,library_id=str(f.relative_to(P.resolve()).as_posix()),backing_id=h,version=v['version'],sha256=h,bytes=len(raw))
GATE_PREFIX='application_gate_v1.'
def gate_state(d,job):
    row=one(d,'select value from preferences where name=?',(GATE_PREFIX+str(job),))
    require(row,'Mandatory application gate missing')
    return json.loads(row['value'])
def gate_require(d,job,stage,run=None,live=True):
    state=gate_state(d,job)
    prior=gates.require(state,stage,job=job,run=run)
    if live and stage!='submission_confirmed':
        require(prior['screening']['preference_rules']==feedback.active(d),'Approved screening rules changed; repeat review')
        require(str(job) not in feedback.current_passes(d),'Applicant has passed on this opening')
        jd=one(d,"select sha256 from job_descriptions where job_id=? and kind='full' order by id desc limit 1",(job,))
        score=one(d,"select * from scores where job_id=? order by id desc limit 1",(job,))
        base=rows(d,"select doc.sha256 from bases b join documents doc on doc.id=b.doc_id where b.active=1")
        e=one(d,"select id,finding,evidence from eligibility where job_id=? order by id desc limit 1",(job,))
        review=json.loads(score['review']) if score and score['review'] else {}
        require(jd and jd['sha256']==prior['screening']['jd_sha256'] and any(x['sha256']==prior['screening']['base_sha256'] for x in base),'Screening inputs changed or missing')
        if 'eligibility_review' in prior:
            result=prior['eligibility_review']
            require(e and str(e['id'])==result['eligibility_ref'] and e['finding']=='eligible','Research eligibility record is missing or stale')
            try: stored=json.loads(e['evidence'])
            except (TypeError,ValueError): stored={}
            require(isinstance(stored,dict) and stored.get('research_sha256')==gates.digest(result),'Eligibility record does not bind the agent result')
        if stage not in ('screening','eligibility_review'):
            require(review.get('jd_sha256')==jd['sha256'] and review.get('eligibility_id')==e['id'] and review.get('decision')=='eligible' and review.get('policy')==policy.scope(policy.settings(d)) and review.get('bases')==policy.base_set(d),'Independent eligibility/score is stale or unverified')
            require(review.get('rules_sha256',feedback.packet_sha([]))==prior['jd_review']['rules_sha256'] and review.get('rule_findings',[])==prior['jd_review']['rule_findings'],'Score does not bind approved rule findings')
            require(review.get('jd_review_sha256')==gates.digest(prior['jd_review']) and any(family+' '+version==score['base'] and h==prior['screening']['base_sha256'] for family,version,h in policy.base_set(d)),'Score does not bind the exact independent JD review and base')
            require(one(d,"select id from jobs where id=? and state='Active' and queue in ('main','US','India')",(job,)),'Job is not currently active')
        else:
            require(one(d,"select id from jobs where id=? and state in ('Active','Pending')",(job,)),'Job is not available for review')
        require(not one(d,"select job_id from job_holds where job_id=?",(job,)),'Active hold')
        require(not one(d,"select candidate from potential_duplicates where candidate=?",(job,)),'Potential duplicate: reconcile first')
        if 'review' in prior:
            last=one(d,"select * from resume_agent_calls where run_id=? order by step desc limit 1",(state['run'],))
            require(last and last['call_id']==prior['review']['dispatch_ref'] and last['result']=='PASS','Latest review is not the approved PASS')
        require(not one(d,"select id from applications where job_id=?",(job,)),'Already applied; reconcile before retry')
    return prior
def gate_operation(d,o):
    job=o['job_id'];run=o['run_id'];key=GATE_PREFIX+str(job)
    require(one(d,'select id from jobs where id=?',(job,)),'Unknown gate job')
    row=one(d,'select value from preferences where name=?',(key,))
    if o['stage']=='start':
        state=gates.new(job,run)
        if row:
            old=json.loads(row['value'])
            require(old['run']!=run and o.get('reason'),'Restart requires fresh run and reason')
            require(not any(event.get('stage') in ('submission_approved','submission_started','submission_confirmed','recorded') for event in old['events']),'Approved submission may be uncertain; reconcile, do not restart')
            d.execute('insert into preferences values(?,?)',(key+'.archive.'+old['run'],enc(old)))
    else:
        require(row,'Start a gate run first')
        old=json.loads(row['value'])
        require(old['run']==run,'Wrong gate run')
        state=gates.advance(old,o['stage'],o['evidence'])
        ref=o['evidence'].get('dispatch_ref')
        if ref:
            for other in rows(d,"select name,value from preferences where name glob 'application_gate_v1.*' and name!=?",(key,)):
                prior_state=json.loads(other['value'])
                require(not any((event.get('evidence',{}).get('dispatch_ref') or '').strip()==ref.strip() for event in prior_state.get('events',[])),
                        'Dispatch reference already recorded in another gate run')
        if o['stage'] in ('draft','review'):
            p=o['evidence'];agent='writer' if o['stage']=='draft' else 'reviewer'
            call=one(d,'select * from resume_agent_calls where call_id=? and run_id=? and job_id=? and agent=?',(p['dispatch_ref'],run,job,agent))
            require(call and call['draft_sha256']==p['draft_sha256'] and call['size_pt']==p['size_pt'] and call['result'] in (('DRAFT','FIX') if agent=='writer' else ('PASS',)),'Missing matching measured agent call')
        if o['stage']=='pdf_verified':
            from application_gates import validate as validate_gate
            current=validate_gate(state)
            approvals=rows(d,"select * from approvals where job_id=? and action='content' and approved_at is not null",(job,))
            require(any(json.loads(a['payload']).get('gate_run')==run and a['user_evidence']==current['content_approved']['user_ref'] for a in approvals),'Missing exact content approval before PDF')
            source=(P/o['evidence']['verification_ref']).resolve()
            require(source.is_relative_to(P.resolve()) and source.is_file(),'Exact reviewed draft JSON required for PDF verification')
            data=json.loads(source.read_text(encoding='utf-8'))
            verified=False
            for h in o['evidence']['attachment_digests']:
                doc=one(d,'select * from documents where sha256=?',(h,))
                require(doc,'Missing registered checked attachment')
                f=(P/doc['library_id']).resolve()
                require(f.is_relative_to(P.resolve()) and f.is_file() and sha(f.read_bytes())==h,'Attachment bytes changed')
                if f.read_bytes().startswith(b'%PDF-'):
                    try:
                        if 'sections' in data:
                            from resume import process
                            process('verify',data,f,current['draft']['draft_sha256'],current['draft']['size_pt'])
                        else:
                            from Resume_Layout import handoff
                            handoff('--verify',source,f,current['draft']['draft_sha256'],current['draft']['size_pt'])
                        verified=True
                    except (ValueError, KeyError, RuntimeError):
                        if doc['kind']=='resume':raise
            require(verified or not current['form']['resume_required'],'Missing checked PDF matching exact reviewed draft')
        if o['stage']=='submission_presented':
            preview=o['evidence']['preview']
            require(preview.get('gate_run')==run,'Preview missing gate run')
            c=one(d,"select * from approvals where job_id=? and id=? and action='content' and approved_at is not null",(job,preview.get('content_approval_id')))
            require(c and json.loads(c['payload']).get('gate_run')==run,'Missing matching content approval')
            for attachment in preview['attachments']:
                require(one(d,'select id from documents where sha256=? and filename=? and cast(version as text)=?',(attachment['sha256'],attachment['name'],str(attachment['version']))),'Attachment name/version not registered')
        if o['stage']=='submission_started':
            prior=gates.validate(state)
            matches=[a for a in rows(d,"select * from approvals where job_id=? and action='submit' and approved_at is not null and used_at is null",(job,)) if json.loads(a['payload'])==prior['submission_presented']['preview']]
            require(len(matches)==1,'Exact unused submit approval required')
            for h in prior['pdf_verified']['attachment_digests']:
                doc=one(d,'select * from documents where sha256=?',(h,))
                require(doc and (P/doc['library_id']).is_file() and sha((P/doc['library_id']).read_bytes())==h,'Checked attachment changed')
        if o['stage']=='recorded':
            require(one(d,"select application_id from application_snapshots where application_id=? and job_id=? and origin='submission'",(o['evidence']['application_id'],job)),'Missing verified submission snapshot')
    d.execute('insert into preferences values(?,?) on conflict(name) do update set value=excluded.value',(key,enc(state)))
    if o['stage'] not in ('start','recorded'):
        gate_require(d,job,o['stage'],run)
def gate_approval(d,o,v):
    if o['op']=='insert':
        action=v['action'];job=v['job_id'];payload=v['payload']
    else:
        old=one(d,'select * from approvals where id=?',(o['key']['id'],))
        require(old,'Unknown approval')
        action=old['action'];job=old['job_id'];payload=json.loads(old['payload'])
    if action not in ('content','submit'):return
    if o['op']=='insert':
        require(not any(json.loads(x['payload']).get('gate_run')==payload.get('gate_run') for x in rows(d,'select payload from approvals where job_id=? and action=?',(job,action))),'Duplicate approval for gate run')
    stage=('content_approved' if action=='content' else 'submission_approved') if v.get('approved_at') or v.get('used_at') else ('content_presented' if action=='content' else 'submission_presented')
    require(payload.get('gate_run'),'Approval missing gate run')
    if action=='submit' and v.get('used_at'):stage='submission_confirmed'
    prior=gate_require(d,job,stage,payload['gate_run'])
    if action=='content':
        require(all(payload.get(k)==prior['draft'][k] for k in ('draft_sha256','size_pt')),'Content approval differs from reviewed draft')
    else:
        require(payload==prior['submission_presented']['preview'],'Submission approval differs from exact preview')
    if v.get('approved_at'):
        require(v.get('user_evidence')==prior[stage]['user_ref'],'Approval evidence differs from gate')
def snapshot(d,v):
    a=one(d,'SELECT * FROM applications WHERE id=?',(v['application_id'],))
    require(a,'Unknown application')
    job=a['job_id'];ap=a['id']
    obj={'application':a,'note':v.get('note','')}
    for table,k,key in [('job_descriptions','jd','jd_id'),('scores','score','score_id'),('eligibility','eligibility','eligibility_id'),('approvals','approval','approval_id'),('resume_agent_calls','review','review_call_id')]:
        col='call_id' if k=='review' else 'id'
        obj[k]=None
        if v.get(key)!=None:
            obj[k]=one(d,f'SELECT * FROM {table} WHERE {col}=? AND job_id=?',(v[key],job))
            require(obj[k],'Invalid record '+key)
    obj['answers']=rows(d,'select * from answers where application_id=? and confirmed=1',(ap,))
    obj['event_ids']=[r[0] for r in d.execute('select id from application_events where application_id=?',(ap,))]
    if v['origin']!='submission':
        gate=one(d,'select value from preferences where name=?',(GATE_PREFIX+str(job),))
        require(not gate or 'submission_approved' not in gates.validate(json.loads(gate['value'])),'Managed attempt must reconcile under submission origin')
    obj['documents']=rows(d,'select r.usage,f.* from application_documents r join documents f on f.id=r.doc_id where application_id=?',(ap,))
    if v['origin']=='submission':
        x=obj['approval']
        require(x and x['approved_at'] and x['user_evidence'] and x['used_at'] and x['action']=='submit','Missing submission approval')
        preview=json.loads(x['payload'])
        prior=gate_require(d,job,'submission_confirmed',preview.get('gate_run'),live=False)
        require(preview.get('gate_run') and preview==prior['submission_presented']['preview'],'Submission gate preview mismatch')
        require(obj['jd'] and obj['jd']['sha256']==prior['screening']['jd_sha256'] and obj['score'] and obj['eligibility'] and str(obj['eligibility']['id'])==prior['eligibility_review']['eligibility_ref'],'Current JD, score and eligibility snapshot required')
        require(obj['review'] and obj['review']['call_id']==prior['review']['dispatch_ref'],'Missing independent review snapshot')
        obj['application_gate']=gate_state(d,job)
        require(preview.get('destination') and preview['destination']==a['original_link'],'Destination mismatch')
        sent=sorted(f['sha256'] for f in obj['documents'] if f['usage']=='sent')
        require(sent==sorted(preview['attachment_digests']),'Attachment mismatch')
        require(sorted((f['sha256'],f['filename'],str(f['version'])) for f in obj['documents'] if f['usage']=='sent')==sorted((f['sha256'],f['name'],str(f['version'])) for f in preview['attachments']),'Attachment name/version mismatch')
        require(not prior['form']['resume_required'] or a['base_sent'],'Required resume version missing')
        require(obj['score']['id']==d.execute('select max(id) from scores where job_id=?',(job,)).fetchone()[0] and obj['eligibility']['id']==d.execute('select max(id) from eligibility where job_id=?',(job,)).fetchone()[0],'Stale snapshot refs')
        require(any(r['event_type']=='applied' and r['evidence']==prior['submission_confirmed']['receipt_ref'] for r in rows(d,'select * from application_events where application_id=?',(ap,))),'Missing exact submission receipt event')
        if a['base_sent']:
            require(a['base_sent']==obj['review']['family']+' '+obj['review']['base_version'],'Wrong resume base version')
            require(sent,'A sent résumé must have an attached file')
            c=one(d,"SELECT * FROM approvals WHERE job_id=? AND id=? AND action='content'",(job,preview.get('content_approval_id')))
            require(c and c['approved_at'] and c['user_evidence']==prior['content_approved']['user_ref'],'Content approval missing')
            content=json.loads(c['payload'])
            require(content.get('gate_run')==preview['gate_run'] and all(content.get(k)==preview.get(k) for k in ('draft_sha256','size_pt')),'Approved content differs')
            obj['content_approval']=c
            r=obj['review']
            require(r and r['step']==d.execute('SELECT max(step) FROM resume_agent_calls WHERE run_id=?',(r['run_id'],)).fetchone()[0],'No current review')
            require(r and r['agent']=='reviewer' and r['result']=='PASS' and preview['draft_sha256']==r['draft_sha256'] and preview['size_pt']==r['size_pt'],'Reviewed draft mismatch')
    d.execute('insert into application_snapshots values(?,?,?,?,?,?,?,?,?,?,?,?)',(ap,job,now(),rev(d)+1,v['origin'],v.get('jd_id'),v.get('score_id'),v.get('eligibility_id'),v.get('approval_id'),v.get('review_call_id'),(obj['review'] or {}).get('run_id'),enc(obj)))
MUTABLE={'preferences','companies','aliases','favorites','jobs','job_listings','bases','review_flags','linkedin_history','signals','achievements','approvals','profiles'}
APPEND={'sources','job_descriptions','eligibility','scores','documents','applications','application_events','application_documents','answers','resume_reviews','resume_changes','resume_agent_calls','reconciliation'}
def apply(d,o):
    t=o['table'];v=json.loads(enc(o['values']));action=o['op']
    if action=='capture' and t=='application_snapshots':snapshot(d,v);return
    require(t in MUTABLE|APPEND,'Unsupported table')
    info=rows(d,f'pragma table_info({t})')
    keys={c['name'] for c in info if c['pk']};cols={c['name'] for c in info}
    if t=='preferences' and str(v.get('name',o.get('key',{}).get('name',''))).startswith(('notice_v1.',GATE_PREFIX,feedback.KEY)):raise ValueError('Use the dedicated notice, feedback or application gate action')
    if t=='approvals':gate_approval(d,o,v)
    if t=='resume_agent_calls':
        stage='compensation' if v.get('agent')=='writer' else 'draft'
        prior=gate_require(d,v['job_id'],stage,v['run_id'])
        require('review' not in prior,'Reviewed draft frozen; restart with fresh run for revisions')
    if t=='jobs' and v.get('state')=='Applied':raise ValueError('Applied requires a recorded application')
    if t=='documents':v=document(v)
    if t=='resume_agent_calls' and v.get('agent')=='reviewer' and v.get('result')!='INTERRUPTED':
        used=d.execute("select count(*) from resume_agent_calls where run_id=? and agent='reviewer' and result!='INTERRUPTED'",(v['run_id'],)).fetchone()[0]
        require(used<policy.settings(d)['limits']['max_review_rounds'],'Review limit reached. Pause for owner decision.')
    if t=='scores':policy.prepare(d,v)
    if t=='jobs' and action=='update' and v.get('state') in ('Active','Pending'):
        prev=one(d,'select state from jobs where id=?',(o['key']['id'],))
        if prev and prev['state'] in ('Rejected','Closed','Applied'):
            require(o.get('reopen_evidence') and prev['state']!='Applied','Document an explicit reopening decision first')
    if t=='preferences':
        pk=v.get('name',o.get('key',{}).get('name',''))
        if pk==policy.NAME:
            require(o.get('confirmed') and isinstance(v['value'],dict),'Review settings before confirmation')
            policy.validate(v['value'])
        if pk.startswith('public.history.'):require(action=='insert','Settings history is append-only')
    if t=='scores' and isinstance(v['inputs'],list):v['inputs']=enc(v['inputs'])
    if t=='approvals' and action=='insert':
        require(isinstance(v['payload'],dict),'Use a structured preview')
        v['payload']=enc(v['payload']);v['payload_sha256']=sha(v['payload'])
    if t in ('sources','job_descriptions'):v['sha256']=sha(v['body' if t=='job_descriptions' else 'content'])
    if t=='preferences' and not isinstance(v['value'],str):v['value']=enc(v['value'])
    if t=='application_events':v.setdefault('recorded',now())
    require(v and set(v)<=cols,'Unexpected field for '+t)
    names=lambda z:','.join('"'+k+'"' for k in z)
    if action=='insert':
        d.execute(f'INSERT INTO {t} ({names(v)}) VALUES ({",".join("?" for _ in v)})',tuple(v.values()))
    else:
        key=o['key']
        require(action=='update' and t in MUTABLE and set(key)==keys and not keys.intersection(v),'Invalid update')
        where=' AND '.join('"'+k+'"=?' for k in key)
        sets=','.join('"'+k+'"=?' for k in v)
        require(d.execute(f'UPDATE {t} SET {sets} WHERE {where}',tuple(v.values())+tuple(key.values())).rowcount==1,'Missing row')
def validate(d):
    require(d.execute('PRAGMA user_version').fetchone()[0]==2,'Use upgrade.py on a new release copy before opening an older tracker.')
    policy.settings(d)
    feedback.replay(feedback.state(d))
    stats=check(d)
    for doc in rows(d,'SELECT * FROM documents WHERE id IN (SELECT doc_id FROM bases WHERE active=1 UNION SELECT doc_id FROM application_documents WHERE usage="sent")'):
        f=(P/doc['library_id']).resolve()
        require(f.is_relative_to(P.resolve()) and f.is_file() and sha(f.read_bytes())==doc['sha256'],'Missing or modified document '+doc['filename'])
    require(not one(d,'select a.id from applications a left join application_snapshots s on a.id=s.application_id where s.application_id is null'),'Missing application snapshot')
    require(not one(d,"select j.id from jobs j join job_holds h on h.job_id=j.id where j.queue!='deferred' or j.state!='Held'"),'A hold conflicts with an active job')
    require(not one(d,"select j.id from jobs j where j.state='Active' and (not exists (select 1 from job_descriptions jd where jd.kind='full' and jd.job_id=j.id) or not exists(select 1 from eligibility e where e.job_id=j.id))"),'Missing full job or eligibility')
    return stats
def feedback_operation(d,o):
    event=o['event'];kind=event['kind'];p=event['payload']
    old=feedback.state(d)
    new=feedback.advance(old,event)
    if kind=='pass':
        require(p['opening_id'].isdigit() and str(int(p['opening_id']))==p['opening_id'] and int(p['opening_id'])>0,'Use exact local opening ID')
        job=int(p['opening_id'])
        row=one(d,'select j.*,c.name company from jobs j join companies c on c.id=j.company_id where j.id=?',(job,))
        require(row and row['company']==p['company'] and row['title']==p['role'] and (row['req_id'] or '')==p['requisition'],'Pass opening identity mismatch')
        if p['url']:
            require(one(d,'select id from job_listings where job_id=? and (url=? or canonical=?)',(job,p['url'],p['url'])),'Pass listing mismatch')
        require(not one(d,'select id from applications where job_id=?',(job,)),'Employer outcome or applied role is not a candidate Pass')
        gate=one(d,'select value from preferences where name=?',(GATE_PREFIX+str(job),))
        require(not gate or not any(e.get('stage') in ('submission_approved','submission_started','submission_confirmed','recorded') for e in json.loads(gate['value'])['events']),'Reconcile approved or started submission first')
        d.execute("update jobs set state='Rejected',queue='deferred' where id=?",(job,))
    if kind=='reconsider':
        job=int(feedback.replay(old)['passes'][p['pass_id']]['opening_id'])
        require(not one(d,'select id from applications where job_id=?',(job,)),'Already applied; cannot reopen')
        d.execute("update jobs set state='Pending',queue='pending' where id=?",(job,))
    d.execute('insert into preferences values(?,?) on conflict(name) do update set value=excluded.value',(feedback.KEY,enc(new)))
def commit(d,b):
    req=str(uuid.UUID(b['request_id']));h=sha(enc(b))
    d.execute('begin immediate')
    try:
        prior=one(d,'select * from receipts where request_id=?',(req,))
        if prior:
            require(prior['digest']==h,'Request ID reused with different content')
            d.rollback();return json.loads(prior['receipt'])
        require(rev(d)==b['rev'],'Stale revision. Reload and reconcile.')
        require(1<=len(b['ops'])<=35 and b['reason'].strip(),'Invalid change batch')
        validate(d);backup(d)
        old=notices.before(d)
        for o in b['ops']:
            if o.get('op')=='notice':notices.respond(d,o,now())
            elif o.get('op')=='application_gate':gate_operation(d,o)
            elif o.get('op')=='feedback':feedback_operation(d,o)
            elif o.get('op')!='reconcile_notices':apply(d,o)
        for rule in rows(d,"select * from preferences where name glob 'hold_v1.*'"):
            x=json.loads(rule['value'])
            require(x['scope'] in ('company','role') and rule['name']==f"hold_v1.{x['scope']}.{x['target_id']}" and x['reason'] and x['review_trigger'] and type(x['active'])==bool,'Bad hold rule')
            if x.get('review_date'):dt.date.fromisoformat(x['review_date'])
        d.execute("update jobs set state='Held',queue='deferred' where id in (select job_id from job_holds)")
        policy.reroute(d)
        num=rev(d)+1;time=now()
        delta=notices.sync(d,old,num,time)
        receipt=dict(rev=num,request_id=req,changed=time,operations=len(b['ops']),notifications=delta)
        d.execute('update live_state set rev=?,updated=?',(num,time))
        d.execute('insert into commits values(?,?,?,?,?,?)',(num,req,time,'local',b['reason'],h))
        d.execute('insert into receipts values(?,?,?)',(req,h,enc(receipt)))
        validate(d);d.commit();return receipt
    except Exception:d.rollback();raise
def export_settings(d):
    path=P/'Settings.json'
    require(not path.is_symlink(),'Settings link refused')
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf8',dir=P,delete=False) as f:
        f.write(json.dumps(policy.settings(d),ensure_ascii=False,indent=2)+'\n')
    os.replace(f.name,path)
def dash(d):
    d.execute('begin immediate')
    try:refresh(d,P);export_settings(d)
    finally:d.rollback()
def command(args):
    action,*a=args
    if action=='init':init()
    d=open_db()
    try:
        if action in ('init','reconcile'):
            active={(n['job'],n['rule']) for n in notices.prefs(d).values() if n.get('rule') and not n.get('ended')}
            if set(notices.hold_states(d))!=active:
                commit(d,dict(request_id=str(uuid.uuid4()),rev=rev(d),reason='Reconcile active hold notifications',ops=[dict(op='reconcile_notices')]))
            if action=='reconcile':action='check'
        if action=='notice':
            alert,choice,revision,*finding=a
            result=commit(d,dict(request_id=str(uuid.uuid4()),rev=int(revision),reason='Inbox '+choice,ops=[dict(op='notice',alert=alert,action=choice,finding=' '.join(finding))]))
            dash(d);return result
        if action=='commit':
            f=Path(a[0]).resolve()
            require(f.is_relative_to((P/'Changes').resolve()),'Use Private/Changes')
            result=commit(d,json.loads(f.read_text(encoding='utf-8-sig')))
            require(one(d,'select receipt from receipts where request_id=?',(result['request_id'],))['receipt']==enc(result),'Receipt missing')
            dash(d);return result
        if action in ('init','check','dashboard','checkpoint'):
            d.execute('begin immediate')
            try:
                r=dict(rev=rev(d),counts=validate(d),notifications=notices.summary(d))
                if action=='checkpoint':r['backup']=backup(d)
                refresh(d,P);export_settings(d)
                return r
            finally:d.rollback()
        d.execute('begin')
        validate(d)
        if action=='gate':
            job,run,stage=a
            prior=gate_require(d,int(job),stage,run)
            if stage in ('content_approved','submission_approved'):
                action_name='content' if stage=='content_approved' else 'submit'
                matches=[x for x in rows(d,'select * from approvals where job_id=? and action=? and approved_at is not null and used_at is null',(int(job),action_name)) if json.loads(x['payload']).get('gate_run')==run]
                require(matches,'Exact DB approval missing or used')
            if stage=='submission_approved':
                require('submission_started' not in prior,'Submission already started; reconcile before retry')
                for h in prior['pdf_verified']['attachment_digests']:
                    doc=one(d,'select * from documents where sha256=?',(h,))
                    require(doc and (P/doc['library_id']).is_file() and sha((P/doc['library_id']).read_bytes())==h,'Checked attachment changed')
            return {'job_id':int(job),'run_id':run,'completed':list(prior)}
        if action=='feedback':
            v=feedback.replay(feedback.state(d));return {**v,'rules_sha256':feedback.packet_sha(v['rules']),'rev':rev(d)}
        if action=='notices':return dict(rev=rev(d),summary=notices.summary(d),items=notices.inbox(d))
        if action=='search':return list(search(d,' '.join(a)))
        if action=='next':return one(d,'select * from next_jobs where queue=? order by rank limit 1',((a or ['main'])[0],))
        if action=='holds':return dict(rules=rows(d,'select * from hold_rules'),jobs=rows(d,'select * from job_holds'))
        if action=='receipt':return one(d,'select * from receipts where request_id=?',(a[0],))
        if action=='read':
            d.execute('pragma query_only=on')
            require(a[0].strip().upper().startswith(('SELECT ','WITH ')),'Read-only SELECT required')
            return rows(d,a[0],a[1:])
        raise ValueError('Use init, check, dashboard, checkpoint, search, next, holds, receipt, read or commit')
    finally:d.close()
if __name__=='__main__':
    from jobsnob_home import cli_paths
    cli_paths()
    if sys.argv[1:]==['inbox']:
        import inbox
        inbox.run(command,open_db,validate)
    else:print(enc(command(sys.argv[1:])))
