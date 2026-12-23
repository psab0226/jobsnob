import json,hashlib,re,unicodedata
def norm(x):return re.findall(r'[^\W_]+',unicodedata.normalize('NFKD',str(x)).casefold())
def row(*v):
 return '| '+' | '.join(str(x if x is not None else '').replace('|','¦').replace('\n',' ') for x in v)+' |'
def check(db):
 q=db.execute
 def test(ok,msg):
  if not ok:raise ValueError(msg)
 test(q('pragma user_version').fetchone()[0] in (1,2),'Unsupported schema')
 test(q('pragma integrity_check').fetchone()[0]=='ok','Integrity failure')
 test(not q('pragma foreign_key_check').fetchall(),'Foreign key failure')
 for sql in [
 "select id from applications except select application_id from application_history",
 "select job_id from pipeline where queue!='history' and url is null",
 "select job_id from pipeline where queue in ('main','US','India') and state='Active' and (priority is null or base is null)",
 "select job_id from pipeline where queue='US' and us_group is null and state='Active'",
 "select job_id from pipeline where queue='history' except select job_id from applications",
 "select job_id from applications intersect select job_id from pipeline where queue!='history'",
 "select job_id from next_jobs where queue='India' and priority<=9",
 "select job_id from job_listings group by job_id having sum(is_primary)<>1",
 "select id from scores where exists(select 1 from json_each(inputs) where type not in ('real','integer') or value not between 0 and 10)",
 "select application_id from application_history where base_sent is not null except select application_id from application_documents where usage='sent'"]:
  bad=q(sql).fetchall()
  test(not bad,sql+' '+str([r[0] for r in bad[:5]]))
 for table,col in [('sources','content'),('job_descriptions','body')]:
  for h,s in q(f'select sha256,{col} from {table}'):test(hashlib.sha256(s.encode()).hexdigest()==h,table+' digest mismatch')
 for h,s in q('select payload_sha256,payload from approvals'):test(hashlib.sha256(s.encode()).hexdigest()==h,'Approval payload changed')
 for r in q('select application_id,job_id,evidence from application_snapshots'):
  app,job,raw=r
  obj=json.loads(raw)
  for key in ['jd','approval']:
   val=obj[key]
   if val is not None:
    text,digest=('body','sha256') if key=='jd' else ('payload','payload_sha256')
    test(hashlib.sha256(val[text].encode()).hexdigest()==val[digest],'Invalid frozen '+key+' for '+app)
  for key in ['approval','review','score','eligibility']:
   test(obj[key] is None or obj[key]['job_id']==job,'Cross-job '+key)
  test(all(x['application_id']==app and x['job_id']==job and x['confirmed']==1 for x in obj['answers']),'Wrong answer binding')
  test(all(q('select 1 from application_events where id=? and application_id=?',(eid,app)).fetchone() for eid in obj['event_ids']),'Wrong event binding')
 return {k:dict(q(f'select {col},count(*) from {table} group by {col}')) for k,col,table in [('queues','queue','pipeline'),('outcomes','status','application_history'),('documents','kind','documents')]}
def search(db,text):
 terms=set(norm(text))
 for r in db.execute('select * from search'):
  words=set(norm(' '.join(str(x) for x in r if x is not None)))
  if all(any(w.startswith(t) for w in words) for t in terms):yield dict(r)

