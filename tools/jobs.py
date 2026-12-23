"""Local JobSnob store. All writes, including imports, use a checked transaction."""
import os,sys,sqlite3,json,hashlib,datetime as dt,tempfile,uuid,re
from pathlib import Path
from checks import check,search
from dashboard import refresh
import notices,policy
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
    obj['documents']=rows(d,'select r.usage,f.* from application_documents r join documents f on f.id=r.doc_id where application_id=?',(ap,))
    if v['origin']=='submission':
        x=obj['approval']
        require(x and x['approved_at'] and x['user_evidence'] and x['used_at'] and x['action']=='submit','Missing submission approval')
        preview=json.loads(x['payload'])
        require(preview.get('destination') and preview['destination']==a['original_link'],'Destination mismatch')
        sent=sorted(f['sha256'] for f in obj['documents'] if f['usage']=='sent')
        require(sent==sorted(preview['attachment_digests']),'Attachment mismatch')
        if a['base_sent']:
            require(sent,'A sent résumé must have an attached file')
            c=one(d,"SELECT * FROM approvals WHERE job_id=? AND id=? AND action='content'",(job,preview.get('content_approval_id')))
            require(c and c['approved_at'] and c['user_evidence'],'Content approval missing')
            content=json.loads(c['payload'])
            require(all(content.get(k)==preview.get(k) for k in ('draft_sha256','size_pt')),'Approved content differs')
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
    if t=='preferences' and str(v.get('name',o.get('key',{}).get('name',''))).startswith('notice_v1.'):raise ValueError('Use the notice action')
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
    stats=check(d)
    for doc in rows(d,'SELECT * FROM documents WHERE id IN (SELECT doc_id FROM bases WHERE active=1 UNION SELECT doc_id FROM application_documents WHERE usage="sent")'):
        f=(P/doc['library_id']).resolve()
        require(f.is_relative_to(P.resolve()) and f.is_file() and sha(f.read_bytes())==doc['sha256'],'Missing or modified document '+doc['filename'])
    require(not one(d,'select a.id from applications a left join application_snapshots s on a.id=s.application_id where s.application_id is null'),'Missing application snapshot')
    require(not one(d,"select j.id from jobs j join job_holds h on h.job_id=j.id where j.queue!='deferred' or j.state!='Held'"),'A hold conflicts with an active job')
    require(not one(d,"select j.id from jobs j where j.state='Active' and (not exists (select 1 from job_descriptions jd where jd.kind='full' and jd.job_id=j.id) or not exists(select 1 from eligibility e where e.job_id=j.id))"),'Missing full job or eligibility')
    return stats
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
