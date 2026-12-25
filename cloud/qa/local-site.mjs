// ISOLATED TEST FIXTURE ONLY. This is never bundled into cloud/dist or deployed.
// A private loopback HTTP server provides synthetic identities to the real Worker handler.
import http from 'node:http';
import {DatabaseSync} from 'node:sqlite';
import {readFileSync,mkdtempSync,rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {handle} from '../worker/api.mjs';

const root=new URL('../',import.meta.url);
const read=path=>readFileSync(new URL(path,root),'utf8');
const html=read('../guide/Browser_Dashboard.html')
  .replace("connect-src 'none'","connect-src 'self'")
  .replace('</body>','<script>'+read('worker/cloud-ui.js').replaceAll('</script','<\\/script')+'</script></body>');
const schema=read('drizzle/0000_tracker.sql');
const cookieOwner=cookie=>{
 const m=/(?:^|;\s*)qa_owner=([^;]+)/.exec(cookie||'');
 return m&&['fictional-a','fictional-b'].includes(m[1])?m[1]:null;
};

export async function createLocalQaSite(){
 const dir=mkdtempSync(join(tmpdir(),'jobsnob-qa-site-'));
 const db=new DatabaseSync(join(dir,'tracker.sqlite'));
 db.exec(schema);
 const env={DB:{prepare(sql){return {bind(...args){return {
   async first(){return db.prepare(sql).get(...args)},
   async run(){return {meta:{changes:db.prepare(sql).run(...args).changes}}}
 }}}}}};
 const schedule={state:'idle',attempts:0,receipt:null,error:null,started_at:null,finished_at:null};
 let server,base;
 async function dispatch(){
  schedule.state='running';schedule.attempts++;schedule.started_at=new Date().toISOString();
  try{
   const user='fictional-a';
   const status=await handle(new Request(base+'/api/state',{headers:{'oai-authenticated-user-id':user}}),env,html);
   if(!status.ok)throw new Error('Scheduled read failed');
   const s=await status.json();
   const packet={format:'jobsnob.discovery.v1',batch_id:'fictional-scheduled-delivery',created_at:new Date().toISOString(),
    openings:[{company:'Scheduled Fictional AI',title:'Deployment Strategist',location:'Singapore',req_id:'SCHED-1',url:'https://example.org/jobs/scheduled'}]};
   const body={kind:'discovery',packet,base_revision:s.revision,request_id:'qa-schedule:'+packet.batch_id};
   const result=await handle(new Request(base+'/api/commit',{method:'POST',headers:{
    'oai-authenticated-user-id':user,'Origin':base,'Content-Type':'application/json'
   },body:JSON.stringify(body)}),env,html);
   const receipt=await result.json();
   if(!result.ok||!receipt.ok)throw new Error('Scheduled commit not acknowledged: '+result.status);
   const after=await handle(new Request(base+'/api/state',{headers:{'oai-authenticated-user-id':user}}),env,html);
   const saved=await after.json();
   const lead=receipt.delivery?.outcomes?.find(x=>x.result==='added_pending');
   if(!lead||!saved.snapshot.openings.some(x=>x.id===lead.opening_id))throw new Error('Scheduled readback mismatch');
   schedule.receipt={revision:receipt.revision,batch_id:packet.batch_id,opening_id:lead.opening_id,readback_revision:saved.revision};
   schedule.state='completed';schedule.finished_at=new Date().toISOString();
  }catch(e){schedule.state='failed';schedule.error=String(e);schedule.finished_at=new Date().toISOString()}
 }
 server=http.createServer(async(req,res)=>{
  try{
   const target=new URL(req.url,base);
   if(target.pathname==='/__qa/login'){
    const owner=target.searchParams.get('owner');
    if(!['fictional-a','fictional-b'].includes(owner)){res.writeHead(400).end('Unknown fictional identity');return}
    res.writeHead(303,{'Location':'/','Set-Cookie':'qa_owner='+owner+'; HttpOnly; SameSite=Strict; Path=/'}).end();return;
   }
   if(target.pathname==='/__qa/schedule'&&req.method==='POST'){
    if(cookieOwner(req.headers.cookie)!=='fictional-a'){res.writeHead(403).end();return}
    if(schedule.state!=='idle'){res.writeHead(409).end();return}
    schedule.state='queued';setTimeout(()=>void dispatch(),100);
    res.writeHead(202,{'Content-Type':'application/json'}).end(JSON.stringify({state:'queued'}));return;
   }
   if(target.pathname==='/__qa/schedule-status'){
    res.writeHead(200,{'Content-Type':'application/json'}).end(JSON.stringify(schedule));return;
   }
   // Explicitly discard all user-supplied identity headers. Only the local test
   // cookie chosen by the synthetic QA login decides the Worker owner.
   const headers=new Headers();
   for(const [k,v] of Object.entries(req.headers))if(k!=='oai-authenticated-user-id'&&k!=='host')headers.set(k,Array.isArray(v)?v.join(','):v);
   const owner=cookieOwner(req.headers.cookie);
   if(owner)headers.set('oai-authenticated-user-id',owner);
   const chunks=[];for await(const chunk of req)chunks.push(chunk);
   const body=Buffer.concat(chunks);
   const response=await handle(new Request(target.href,{method:req.method,headers,...(!['GET','HEAD'].includes(req.method)?{body}:{} )}),env,html);
   res.writeHead(response.status,Object.fromEntries(response.headers));
   res.end(Buffer.from(await response.arrayBuffer()));
  }catch(e){res.writeHead(500,{'Content-Type':'text/plain'}).end('Test fixture failed')}
 });
 await new Promise((resolve,reject)=>server.listen(0,'127.0.0.1',e=>e?reject(e):resolve()));
 base='http://127.0.0.1:'+server.address().port;
 return {base,db_path:join(dir,'tracker.sqlite'),async close(){await new Promise(r=>server.close(r));db.close();rmSync(dir,{recursive:true,force:true})}};
}
