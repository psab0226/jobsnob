"""Normalize local job files. Never log in, scrape, save externally or send."""
from urllib.parse import urlsplit,urlunsplit,parse_qsl,urlencode
from html.parser import HTMLParser
from html import unescape
import csv,io,json,re,datetime as dt
from pathlib import Path
import policy as p,jobs as j
class Text(HTMLParser):
    def __init__(self):super().__init__();self.parts=[]
    def handle_data(self,x):self.parts.append(x.strip())
def plain(s):
    h=Text();h.feed(unescape(s));return '\n'.join(filter(None,h.parts))
def canonical(url):
    u=urlsplit(url)
    p.need(u.scheme=='https' and u.hostname and not u.username and not u.password and not re.search(r'\s',url),'Use a clean public HTTPS posting link')
    pairs=parse_qsl(u.query,keep_blank_values=True)
    p.need(not any(re.search('token|password|signature|session|secret|auth|api.key',k,re.I) for k,v in pairs),'Remove private URL parameters')
    pairs=[(k,v) for k,v in pairs if not k.lower().startswith(('utm_','trk','referrer','fbclid','gclid'))]
    return urlunsplit(('https',u.netloc.lower(),u.path.rstrip('/'),urlencode(sorted(pairs)),u.fragment if '/' in u.fragment else ''))
def load(path,src):
    data=Path(path).read_text(encoding='utf-8-sig')
    if str(path).lower().endswith('.csv'): return list(csv.DictReader(io.StringIO(data)))
    a=json.loads(data)
    if isinstance(a,dict):a=a.get('jobs',[a])
    p.need(type(a)==list,'Supply a JSON list or CSV rows')
    return a
def normalize(x,sid,c):
    p.need(type(x)==dict,'Expected one listing per record')
    y=dict(x)
    for key,field in c.get('fields',{}).items():y[key]=x.get(field)
    kind=c['kind']
    if kind=='greenhouse':
        y.update(url=x.get('absolute_url'),external_id=x.get('id'),req_id=x.get('requisition_id'),location=(x.get('location') or {}).get('name'),description=plain(x.get('content') or ''))
    if kind=='lever':
        y.update(title=x.get('text'),url=x.get('hostedUrl'),external_id=x.get('id'),location=(x.get('categories') or {}).get('location'),description='\n'.join(filter(None,[x.get('descriptionPlain') or plain(x.get('description') or ''),*[str(b.get('text',''))+' '+plain(b.get('content','')) for b in x.get('lists',[])],x.get('additionalPlain') or plain(x.get('additional',''))])))
    z={k:str(y.get(k) or '').strip() for k in ('company','title','location','req_id','external_id','url','description')}
    p.need(z['company'] and z['title'],'Supply employer and title')
    if not z['url']:
        p.need(kind in ('manual','file','email') and z['description'],'Supply a link or paste the description manually')
        z['url']='local:posting/'+p.digest([z['company'],z['title'],z['location'],z['req_id'],z['description']])
    z['canonical']=z['url'] if z['url'].startswith('local:posting/') and not y.get('url') else canonical(z['url'])
    host=urlsplit(z['url']).hostname
    z['provider']=host or sid
    if host in ('www.linkedin.com','linkedin.com'):
        z['provider']='linkedin.com'
        m=re.search(r'/jobs/view/(?:[^/?]*-)?(\d+)',z['url'])
        if m:z['external_id']=m[1];z['canonical']='https://www.linkedin.com/jobs/view/'+m[1]
    z['full']=bool(z['description'] and str(y.get('full','')).lower() in ('yes','true','1'))
    return z
def insert(table,**v):return dict(op='insert',table=table,values=v)
def nextid(d,t):return d.execute('select coalesce(max(id),0)+1 from '+t).fetchone()[0]
def plan(d,z,sid,matched_ids=None):
    name=z['company'];req=z['req_id'] or None
    cs=list(d.execute('select id from companies where name=? collate nocase union select company_id from aliases where alias=? collate nocase',(name,name)))
    if len(cs)>1:return 'ambiguous employer',[]
    cid=cs[0][0] if cs else nextid(d,'companies')
    ids={r[0] for r in d.execute('select job_id from job_listings where canonical=? or (provider=? and external_id=?)',(z['canonical'],z['provider'],z['external_id'] or None))}
    if req:ids.update(r[0] for r in d.execute('select id from jobs where company_id=? and req_id=?',(cid,req)))
    if matched_ids is not None:matched_ids.update(ids)
    if len(ids)>1:return 'conflicting identity',[]
    ops=[];today=dt.date.today().isoformat()
    if ids:
        i=ids.pop()
        c,r,state,title=d.execute('select company_id,req_id,state,title from jobs where id=?',(i,)).fetchone()
        if c!=cid or (req and r and req.casefold()!=r.casefold()) or (not(req and r) and title.casefold()!=z['title'].casefold()):return 'identity needs review',[]
        if state in ('Applied','Rejected','Held','Closed','Deferred'):return 'protected '+state+' #'+str(i),[]
        if not d.execute('select 1 from job_listings where canonical=? or (provider=? and external_id=?)',(z['canonical'],z['provider'],z['external_id'] or None)).fetchone():
            ops.append(insert('job_listings',job_id=i,is_primary=0,**{k:z[k] or None for k in ('url','canonical','provider','external_id')}))
    else:
        if d.execute("select 1 from jobs where company_id=? and title=? collate nocase and (req_id is null or ? is null)",(cid,z['title'],req)).fetchone():return 'possible duplicate, compare manually',[]
        i=nextid(d,'jobs')
        if not cs:ops.append(insert('companies',id=cid,name=name))
        ops.extend([insert('jobs',id=i,company_id=cid,title=z['title'],location=z['location'],req_id=req,state='Pending',queue='pending',source=sid,notes='Awaiting full posting, eligibility and independent review.'),insert('job_listings',job_id=i,is_primary=1,**{k:z[k] or None for k in ('url','canonical','provider','external_id')})])
    if z['full']:
        prev=d.execute('select sha256 from job_descriptions where job_id=? order by id desc limit 1',(i,)).fetchone()
        h=j.sha(z['description'])
        if not prev or prev[0]!=h:
            if d.execute('select 1 from job_descriptions where job_id=? and sha256=?',(i,h)).fetchone():return 'older posting version detected, reconcile',[]
            ops.append(insert('job_descriptions',job_id=i,url=z['url'],as_of=today,kind='full',body=z['description']))
            if prev:ops.append(dict(op='update',table='jobs',key={'id':i},values={'state':'Pending','notes':d.execute('select notes from jobs where id=?',(i,)).fetchone()[0]+' · Posting changed. Check new requirements.'}))
    return ('stage' if ops else 'unchanged')+' #'+str(i),ops
