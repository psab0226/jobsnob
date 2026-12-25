const VERSION='1.2.0';
const OPEN=['active','pending','held','declined','closed'];
const ELIG=['eligible','unclear','unmet'];
const APP=['submitted','interview','offer','rejected','withdrawn','accepted','unknown'];
const KIND=['hold','repost','favorite','applied','received','rejected','interview','offer','reminder','other'];
const DEC=[null,'review','keep','resolved'];
const STR=(x,n=12000)=>typeof x==='string'&&x.length<=n;
const ID=x=>STR(x,250)&&x.trim().length>0;
const DAY=x=>typeof x==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(x)&&!Number.isNaN(Date.parse(x))&&new Date(x).toISOString().slice(0,10)===x;
const STAMP=x=>STR(x,100)&&/^\d{4}-\d{2}-\d{2}T/.test(x)&&!Number.isNaN(Date.parse(x));
const SCORE=x=>x===undefined||x===null||Number.isFinite(x)&&x>=0&&x<=10;
const requireThat=(ok,msg)=>{if(!ok)throw new Error(msg)};
const find=(a,id)=>a.find(x=>x.id===id);
const clone=x=>JSON.parse(JSON.stringify(x));
const canonical=x=>Array.isArray(x)?x.map(canonical):x&&typeof x==='object'?Object.fromEntries(Object.keys(x).sort().map(k=>[k,canonical(x[k])])):x;
const equal=(a,b)=>JSON.stringify(canonical(a))===JSON.stringify(canonical(b));
const unique=(a,field='id')=>{requireThat(Array.isArray(a)&&a.length<=10000,'Invalid collection');const s=new Set();for(const x of a){requireThat(x&&ID(x[field])&&!s.has(x[field]),'Duplicate or missing ID');s.add(x[field])}return s};
function validateSnapshot(s){
 requireThat(s&&s.format==='jobsnob-dashboard-v1'&&ID(s.revision)&&['complete','partial'].includes(s.coverage),'Invalid dashboard snapshot');
 requireThat(s.coverage==='complete','Cloud import requires complete records, not a partial snapshot.');
 const js=unique(s.openings),as=unique(s.attempts);
 for(const j of s.openings){requireThat(OPEN.includes(j.state)&&ELIG.includes(j.eligibility)&&ID(j.company)&&ID(j.role)&&[j.fit,j.career,j.priority].every(SCORE),'Invalid opening '+j.id);requireThat(j.state!=='active'||j.eligibility==='eligible','Active opening needs resolved eligibility');for(const k of ['location','reason','next_action','updated','review_date'])requireThat(j[k]===undefined||STR(j[k]),'Invalid opening field');if(j.review_date)requireThat(DAY(j.review_date),'Invalid review date')}
 for(const a of s.attempts){requireThat(js.has(a.opening_id)&&APP.includes(a.status)&&DAY(a.submitted_date)&&(!a.status_date||DAY(a.status_date)&&a.status_date>=a.submitted_date)&&(!a.resume_version||STR(a.resume_version,250)),'Invalid attempt '+a.id)}
 if(s.notices===undefined)s.notices=[];unique(s.notices);
 for(const n of s.notices){requireThat(js.has(n.opening_id)&&KIND.includes(n.kind)&&ID(n.label)&&DAY(n.date)&&typeof n.read==='boolean'&&typeof n.ended==='boolean'&&DEC.includes(n.decision)&&(!n.due||DAY(n.due))&&(!n.reason||STR(n.reason)),'Invalid notice '+n.id)}
 if(s.favorites===undefined)s.favorites=[];requireThat(Array.isArray(s.favorites)&&s.favorites.length<=1000&&s.favorites.every(x=>ID(x)),'Invalid favorites');
 if(s.timezone!==undefined){requireThat(STR(s.timezone,100),'Invalid timezone');try{new Intl.DateTimeFormat('en-US',{timeZone:s.timezone}).format()}catch{throw new Error('Invalid timezone')}}
 return s;
}

const httpsUrl=x=>{try{const u=new URL(x);return u.protocol==='https:'&&!u.username&&!u.password&&u.hostname.length>3&&!/^(localhost|127\.|10\.|192\.168\.)/.test(u.hostname)}catch{return false}};
const canonicalUrl=x=>{const u=new URL(x);u.hash='';for(const k of [...u.searchParams.keys()])if(/^(utm_|fbclid|gclid)/i.test(k))u.searchParams.delete(k);return u.href.replace(/\/$/,'')};
const norm=x=>x.trim().toLowerCase().replace(/\s+/g,' ');
const leadId=x=>{let h=2166136261;for(let i=0;i<x.length;i++){h^=x.charCodeAt(i);h=Math.imul(h,16777619)}return 'lead:'+((h>>>0).toString(36))};
function validateDiscovery(p){
 requireThat(p&&p.format==='jobsnob.discovery.v1'&&ID(p.batch_id)&&STAMP(p.created_at)&&Array.isArray(p.openings)&&p.openings.length>0&&p.openings.length<=100,'Invalid discovery packet');
 for(const j of p.openings){
  requireThat(j&&ID(j.company)&&ID(j.title)&&STR(j.location||'',250)&&httpsUrl(j.url),'Invalid discovery opening');
  requireThat(j.req_id===undefined||j.req_id===null||STR(j.req_id,250),'Invalid requisition');
  requireThat(j.description_summary===undefined||j.description_summary===null||STR(j.description_summary,6000),'Description too long');
  requireThat(j.assessment_state===undefined||['unreviewed','provisional','independently_reviewed'].includes(j.assessment_state),'Invalid assessment state');
 }
 return p;
}
function importDiscovery(s,p,events,at){
 validateDiscovery(p);
 const outcomes=[],seen=new Set();
 for(const j of p.openings){
  const company=norm(j.company),req=(j.req_id||'').trim(),url=canonicalUrl(j.url);
  const key=company+'|'+(req?'req:'+norm(req):'url:'+url);
  if(seen.has(key)){outcomes.push({url:j.url,result:'duplicate_in_batch'});continue}
  seen.add(key);
  const same=s.openings.find(o=>norm(o.company)===company&&(
    (req&&o.req_id&&norm(o.req_id)===norm(req))||
    (o.source_url&&canonicalUrl(o.source_url)===url)
  ));
  if(same){outcomes.push({url:j.url,result:'existing',opening_id:same.id});continue}
  const uncertain=s.openings.find(o=>norm(o.company)===company&&norm(o.role)===norm(j.title)&&!o.req_id&&!o.source_url);
  if(uncertain){outcomes.push({url:j.url,result:'possible_duplicate',opening_id:uncertain.id});continue}
  const id=leadId(key);
  requireThat(!s.openings.some(o=>o.id===id),'Lead ID collision; manual reconciliation required');
  const opening={id,company:j.company,role:j.title,location:j.location||'',state:'pending',eligibility:'unclear',fit:null,career:null,priority:null,reason:'Discovery lead; eligibility and independent review pending',next_action:'Review full posting and verify requirements',updated:p.created_at.slice(0,10),source_url:url,req_id:req||null,description_summary:j.description_summary||'',discovery_batch:p.batch_id};
  s.openings.push(opening);outcomes.push({url:j.url,result:'added_pending',opening_id:id});
 }
 events.push({kind:'discovery_import',batch_id:p.batch_id,at,outcomes});
}

function day(s,now=new Date()){let p=new Intl.DateTimeFormat('en-CA',{timeZone:s.timezone||'UTC',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now);const get=t=>p.find(x=>x.type===t).value;return get('year')+'-'+get('month')+'-'+get('day')}
function empty(){return {snapshot:{format:'jobsnob-dashboard-v1',revision:'0',as_of:'',coverage:'complete',openings:[],attempts:[],notices:[],favorites:[],timezone:'UTC'},note:'',events:[]}}
function notice(s,id,j,kind,label,reason,date,due){if(!find(s.notices,id))s.notices.push({id,opening_id:j.id,kind,label,reason:reason||'',date,read:false,decision:null,ended:false,...(due?{due}:{})})}
function refreshNotices(s,prior,rev,at){
 let dt=day(s,new Date(at));
 for(const j of s.openings){
  let old=find(prior.openings,j.id);
  if(!old&&s.favorites.some(x=>x.toLowerCase()===j.company.toLowerCase()))notice(s,'favorite:'+j.id,j,'favorite','New job at favorite employer','Review the posting and eligibility',dt);
  if(j.state==='held'&&(!old||old.state!=='held'||old.reason!==j.reason||old.review_date!==j.review_date)){
   for(const n of s.notices)if(n.opening_id===j.id&&['hold','reminder'].includes(n.kind)&&n.id.startsWith('hold:'))n.ended=true;
   notice(s,'hold:'+j.id+':'+rev,j,'hold','On hold',j.reason||'Review hold',dt,j.review_date);
  }
  if(j.state!=='held'&&old?.state==='held')for(const n of s.notices)if(n.opening_id===j.id&&n.id.startsWith('hold:'))n.ended=true;
 }
 for(const a of s.attempts){const old=find(prior.attempts,a.id),j=find(s.openings,a.opening_id);if(!old)notice(s,'submission:'+a.id,j,'applied','Application recorded','Confirmed submission',a.submitted_date);if(['rejected','interview','offer'].includes(a.status)&&old?.status!==a.status)notice(s,'outcome:'+a.id+':'+rev,j,a.status,'Application '+a.status,'Confirmed application outcome',a.status_date||a.submitted_date)}
 for(const n of [...s.notices])if(n.kind==='hold'&&!n.ended&&n.due&&n.due<=dt){const j=find(s.openings,n.opening_id);notice(s,n.id+':due',j,'reminder','Hold review due',n.reason,n.due)}
}
function refreshDue(s,at){const dt=day(s,new Date(at));for(const n of [...s.notices])if(n.kind==='hold'&&!n.ended&&n.due&&n.due<=dt){const j=find(s.openings,n.opening_id);notice(s,n.id+':due',j,'reminder','Hold review due',n.reason,n.due)}}
function transition(cur,body,rev,at){
 const next=clone(cur),s=next.snapshot,old=clone(s);let events=[];
 if(body.kind==='snapshot'){
  const incoming=validateSnapshot(clone(body.snapshot));requireThat(incoming.revision===String(rev),'Snapshot revision mismatch');
  requireThat(STR(body.note,400000),'Progress note too large or invalid');
  for(const j of s.openings){let n=find(incoming.openings,j.id);requireThat(n&&n.state===j.state,'Existing opening status must be preserved; use status changes.');requireThat(n.company===j.company&&n.role===j.role,'Existing opening identity changed; reconcile manually.')}
  for(const a of s.attempts){let n=find(incoming.attempts,a.id);requireThat(n&&equal(n,a),'Existing attempts must be preserved; use status changes.')}
  for(const n of s.notices){let p=find(incoming.notices,n.id);requireThat(p&&equal(p,n),'Existing notices must be preserved; use notification actions.')}
  next.snapshot=incoming;next.note=body.note;events.push({kind:'snapshot_import',at});
 }else if(body.kind==='discovery'){
  importDiscovery(s,body.packet,events,at);
 }else if(body.kind==='patch'){
  const p=body.patch;requireThat(p&&p.format==='jobsnob-dashboard-patch-v1'&&p.base_revision===String(rev)&&Array.isArray(p.changes)&&p.changes.length>0&&p.changes.length<=100,'Invalid or stale change patch');
  for(const e of p.changes){const j=find(s.openings,e.opening_id);requireThat(j,'Unknown opening');
   if(e.kind==='opening_status'){requireThat(j.state===e.from&&OPEN.includes(e.to)&&e.from!==e.to&&DAY(e.date)&&ID(e.source)&&(!DAY(j.updated)||e.date>=j.updated),'Invalid opening status');requireThat(e.to!=='active'||j.eligibility==='eligible','Eligibility unresolved');j.state=e.to;j.updated=e.date;j.reason=e.source}
   else if(e.kind==='record_submission'){requireThat(ID(e.attempt_id)&&!find(s.attempts,e.attempt_id)&&DAY(e.date)&&ID(e.source)&&(!e.resume_version||STR(e.resume_version,250)),'Invalid or duplicate submission');s.attempts.push({id:e.attempt_id,opening_id:j.id,status:'submitted',submitted_date:e.date,status_date:e.date,resume_version:e.resume_version||''})}
   else if(e.kind==='application_status'){const a=find(s.attempts,e.attempt_id);requireThat(a&&a.opening_id===j.id&&a.status===e.from&&APP.includes(e.to)&&e.to!=='submitted'&&e.from!==e.to&&DAY(e.date)&&e.date>=(a.status_date||a.submitted_date)&&ID(e.source),'Invalid or stale application outcome');a.status=e.to;a.status_date=e.date}
   else if(e.kind==='notice_action'){const n=find(s.notices,e.notice_id);requireThat(n&&!n.ended&&n.opening_id===j.id&&n.read===e.prior_read&&n.decision===e.prior_decision&&STAMP(e.at),'Invalid or stale notice');requireThat(['read','review','keep','resolve'].includes(e.action),'Invalid notice action');if(e.action==='read')requireThat(!n.read,'Already read');if(e.action==='keep')requireThat(['hold','repost'].includes(n.kind)&&!['keep','resolved'].includes(n.decision),'Invalid hold acknowledgment');if(e.action==='review')requireThat(!['review','resolved'].includes(n.decision),'Already reviewed');if(e.action==='resolve')requireThat(n.decision==='review'&&ID(e.finding),'Review finding required');n.read=true;if(e.action!=='read')n.decision=e.action==='resolve'?'resolved':e.action}
   else throw Error('Unsupported patch operation');events.push(clone(e));
  }
 }else if(body.kind==='check_due'){refreshDue(s,at);events.push({kind:'check_due',at})}
 else throw Error('Unsupported write');
 refreshNotices(next.snapshot,old,rev+1,at);next.snapshot.revision=String(rev+1);next.snapshot.as_of=day(next.snapshot,new Date(at));validateSnapshot(next.snapshot);next.events=[...next.events,...events.map(e=>({...e,revision:rev+1}))];requireThat(new TextEncoder().encode(JSON.stringify(next)).length<=1000000,'Tracker exceeds this version’s 1 MB limit. Export and archive before continuing.');return next
}
function json(x,code=200){return new Response(JSON.stringify(x),{status:code,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'}})}
async function digest(s){const arr=new Uint8Array(await crypto.subtle.digest('SHA-256',new TextEncoder().encode(s)));return [...arr].map(x=>x.toString(16).padStart(2,'0')).join('')}
async function handle(request,env,html){
 const url=new URL(request.url),owner=request.headers.get('oai-authenticated-user-id');
 // Private Sites dispatch authenticates the visitor. Never accept a client-supplied owner field or a URL token.
 if(!owner)return json({error:'Sign in to your private JobSnob Site.'},401);
 if(url.pathname==='/'&&request.method==='GET')return new Response(html,{headers:{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','Content-Security-Policy':"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'self'; form-action 'none'; base-uri 'none'; frame-ancestors 'none'",'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff'}});
 if(!url.pathname.startsWith('/api/'))return json({error:'Not found'},404);
 if(!env.DB)return json({error:'Database binding unavailable'},503);
 const latest=()=>env.DB.prepare('SELECT revision,body FROM tracker_versions WHERE owner=? ORDER BY revision DESC LIMIT 1').bind(owner).first();
 try{
  if(url.pathname==='/api/state'&&request.method==='GET'){const row=await latest();return json({version:VERSION,revision:row?.revision||0,...(row?JSON.parse(row.body):empty())})}
  if(url.pathname!=='/api/commit'||request.method!=='POST')return json({error:'Not found'},404);
  // Browser writes must be same-origin; no CORS, credential exposure, or anonymous POST.
  if(request.headers.get('Origin')!==url.origin||!request.headers.get('Content-Type')?.startsWith('application/json'))return json({error:'Same-origin JSON requests only'},403);
  const raw=await request.text();if(new TextEncoder().encode(raw).length>1100000)return json({error:'Request too large'},413);
  let body;try{body=JSON.parse(raw)}catch{return json({error:'Invalid JSON'},400)}
  if(!body||!Number.isInteger(body.base_revision)||body.base_revision<0||!ID(body.request_id))return json({error:'Base revision and request ID required'},400);
  const hash=await digest(raw);
  const findRequest=()=>env.DB.prepare('SELECT revision,request_hash,body FROM tracker_versions WHERE owner=? AND request_id=?').bind(owner,body.request_id).first();
  function replay(saved){
   if(saved.request_hash!==hash)return json({error:'Request ID already used for different data'},409);
   const receipt={ok:true,revision:saved.revision,replayed:true};
   if(body.kind==='discovery'){
    const event=JSON.parse(saved.body).events.find(e=>e.kind==='discovery_import'&&e.batch_id===body.packet?.batch_id&&e.revision===saved.revision);
    if(!event||!Array.isArray(event.outcomes))return json({error:'Discovery receipt unavailable; reconcile with live history'},500);
    receipt.delivery=event;
   }
   return json(receipt);
  }
  const oldRequest=await findRequest();
  if(oldRequest)return replay(oldRequest);
  const row=await latest();const rev=row?.revision||0;if(body.base_revision!==rev){const raced=await findRequest();if(raced)return replay(raced);return json({error:'Stale revision',revision:rev},409)}
  let next;try{next=transition(row?JSON.parse(row.body):empty(),body,rev,new Date().toISOString())}catch(e){return json({error:e.message},400)}
  const sql='INSERT OR IGNORE INTO tracker_versions(owner,revision,request_id,request_hash,body,created_at) SELECT ?,?,?,?,?,? WHERE COALESCE((SELECT MAX(revision) FROM tracker_versions WHERE owner=?),0)=?';
  const result=await env.DB.prepare(sql).bind(owner,rev+1,body.request_id,hash,JSON.stringify(next),new Date().toISOString(),owner,rev).run();
  if(result.meta?.changes!==1){const raced=await findRequest();if(raced)return replay(raced);const rr=await latest();return json({error:'Concurrent change; reload and reconcile',revision:rr?.revision||0},409)}
  return json({ok:true,revision:rev+1,...(body.kind==='discovery'?{delivery:next.events[next.events.length-1]}:{})},201);
 }catch(e){return json({error:'Database operation failed; reload before retrying.'},500)}
}
export {validateSnapshot,transition,empty,handle};
