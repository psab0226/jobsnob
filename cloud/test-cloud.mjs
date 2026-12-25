import {DatabaseSync} from 'node:sqlite';
import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {handle} from './worker/api.mjs';
const db=new DatabaseSync(':memory:');db.exec(readFileSync(new URL('./drizzle/0000_tracker.sql',import.meta.url),'utf8'));
const env={DB:{prepare(sql){return {bind(...args){return {async first(){return db.prepare(sql).get(...args)},async run(){return {meta:{changes:db.prepare(sql).run(...args).changes}}}}}}}}};
const request=async(path,body,owner='qa-a',origin='https://qa.example')=>handle(new Request('https://qa.example'+path,{method:body?'POST':'GET',headers:{...(owner?{'oai-authenticated-user-id':owner}:{}),...(body?{'Content-Type':'application/json','Origin':origin}:{})},...(body?{body:JSON.stringify(body)}:{})}),env,'<h1>QA</h1>');
const state=async(owner)=>await (await request('/api/state',undefined,owner)).json();
let s=await state();assert.equal(s.revision,0);assert.equal(s.version,JSON.parse(readFileSync(new URL('./package.json',import.meta.url),'utf8')).version);
assert.equal((await request('/api/state',undefined,null)).status,401);
let snap=s.snapshot;snap.openings=[{id:'J1',company:'Example',role:'PM',state:'active',eligibility:'eligible',priority:8},{id:'J2',company:'Other',role:'PM',state:'held',eligibility:'unclear',reason:'Visa check',review_date:'2020-01-01'}];snap.favorites=['Example'];
let body={kind:'snapshot',base_revision:0,request_id:'r1',snapshot:snap,note:'Fictional test profile'};
assert.equal((await request('/api/commit',body,'qa-a','https://bad.example')).status,403);
assert.equal((await request('/api/commit',body)).status,201);assert.equal((await (await request('/api/commit',body)).json()).replayed,true);
assert.equal((await request('/api/commit',{...body,note:'different'})).status,409);
s=await state();assert.equal(s.revision,1);assert.equal(s.snapshot.notices.length,3);assert.equal((await state('qa-b')).revision,0);
let p={kind:'patch',base_revision:1,request_id:'r2',patch:{format:'jobsnob-dashboard-patch-v1',base_revision:'1',changes:[{kind:'record_submission',opening_id:'J1',attempt_id:'A1',date:'2026-12-23',source:'Fictional receipt',resume_version:'R1'},{kind:'application_status',opening_id:'J1',attempt_id:'A1',from:'submitted',to:'interview',date:'2026-12-23',source:'Fictional invitation'}]}};
assert.equal((await request('/api/commit',p)).status,201);
s=await state();assert.equal(s.snapshot.attempts.length,1);assert.equal(s.snapshot.attempts[0].status,'interview');assert.ok(s.snapshot.notices.some(n=>n.kind==='interview'));assert.equal((await request('/api/commit',{...p,request_id:'stale'})).status,409);
const notice=s.snapshot.notices.find(n=>n.kind==='hold');const bad={kind:'patch',base_revision:2,request_id:'invalid',patch:{format:'jobsnob-dashboard-patch-v1',base_revision:'2',changes:[{kind:'opening_status',opening_id:'J2',from:'held',to:'active',date:'2026-12-23',source:'Wrong'}]}};
assert.equal((await request('/api/commit',bad)).status,400);assert.equal((await state()).revision,2);
const good={kind:'patch',base_revision:2,request_id:'notice',patch:{format:'jobsnob-dashboard-patch-v1',base_revision:'2',changes:[{kind:'notice_action',notice_id:notice.id,opening_id:'J2',action:'review',prior_read:false,prior_decision:null,at:new Date().toISOString()}]}};
assert.equal((await request('/api/commit',good)).status,201);s=await state();assert.equal(s.snapshot.notices.find(n=>n.id===notice.id).decision,'review');assert.equal(s.snapshot.openings.find(x=>x.id==='J2').state,'held');assert.equal(s.note,'Fictional test profile');
assert.equal(db.prepare('SELECT COUNT(*) AS n FROM tracker_versions').get().n,3);console.log('PASS: owner isolation, auth, origin checks, DB persistence, idempotency, revision conflict, due alerts, submission/outcome, eligibility guard, notice action, history');


const freshBefore=await state('qa-a');
const beforeHistory=freshBefore.snapshot.attempts.length;
const discovery={format:'jobsnob.discovery.v1',batch_id:'fictional-first',created_at:'2026-12-25T11:00:00Z',openings:[
 {company:'Example',title:'PM',location:'Europe',url:'https://example.org/jobs/pm'},
 {company:'New Robotics',title:'Forward Deployed PM',location:'Singapore',req_id:'R-1',url:'https://robotics.example.org/jobs/r1'},
 {company:'New Robotics',title:'Forward Deployed PM',location:'Singapore',req_id:'R-1',url:'https://robotics.example.org/jobs/r1?utm_source=test'}]};
const discoveryReq={kind:'discovery',base_revision:freshBefore.revision,request_id:'discovery:fictional-first',packet:discovery};
const imported=await request('/api/commit',discoveryReq);assert.equal(imported.status,201);
const delivery=(await imported.json()).delivery;assert.ok(!Number.isNaN(Date.parse(delivery.at)),'Discovery event needs server commit timestamp');assert.equal(delivery.outcomes.filter(x=>x.result==='added_pending').length,1);assert.equal(delivery.outcomes.filter(x=>x.result==='possible_duplicate').length,1);
assert.equal(delivery.outcomes.filter(x=>x.result==='duplicate_in_batch').length,1);
let withLeads=await state('qa-a');assert.equal(withLeads.snapshot.attempts.length,beforeHistory);
assert.equal(withLeads.snapshot.openings.find(j=>j.company==='New Robotics').state,'pending');
assert.equal(withLeads.snapshot.openings.find(j=>j.company==='New Robotics').priority,null);
const replayResponse=await request('/api/commit',discoveryReq);assert.equal(replayResponse.status,200);
const replayReceipt=await replayResponse.json();assert.equal(replayReceipt.replayed,true);
assert.equal(replayReceipt.revision,withLeads.revision);assert.deepEqual(replayReceipt.delivery,delivery);
assert.deepEqual(await state('qa-a'),withLeads);
assert.equal((await request('/api/commit',{...discoveryReq,base_revision:withLeads.revision})).status,409);
assert.equal((await request('/api/commit',{...discoveryReq,packet:{...discovery,openings:[{...discovery.openings[0],title:'Edited'}]}})).status,409);
assert.equal((await state('qa-b')).revision,0);
const nextPacket={...discovery,batch_id:'fictional-repeat',openings:[discovery.openings[1]]};
const repeat=await request('/api/commit',{kind:'discovery',base_revision:withLeads.revision,request_id:'discovery:fictional-repeat',packet:nextPacket});
assert.equal(repeat.status,201);assert.equal((await repeat.json()).delivery.outcomes[0].result,'existing');
const nowState=await state('qa-a');assert.equal(nowState.snapshot.openings.length,withLeads.snapshot.openings.length);
assert.equal((await request('/api/commit',{kind:'discovery',base_revision:withLeads.revision,request_id:'old',packet:discovery})).status,409);
assert.equal((await request('/api/commit',{kind:'discovery',base_revision:nowState.revision,request_id:'invalid-lead',packet:{...discovery,openings:[{company:'X',title:'PM',url:'http://example.org'}]}})).status,400);
assert.equal((await state('qa-a')).snapshot.attempts.length,beforeHistory);
console.log('PASS: discovery import readback, pending/unranked, duplicate batch, owner separation, idempotency, stale revision, bad URLs, and preserved applications');

// A delayed exact retry recovers the original receipt after unrelated commits.
const delayed=await request('/api/commit',discoveryReq);
assert.equal(delayed.status,200);assert.deepEqual((await delayed.json()).delivery,delivery);
assert.deepEqual(await state('qa-a'),nowState);
// Two identical in-flight requests get a single committed revision and the same receipt.
const racePacket={...discovery,batch_id:'fictional-race',openings:[{company:'Race',title:'PM',url:'https://example.org/race'}]};
const raceBody={kind:'discovery',base_revision:nowState.revision,request_id:'discovery:fictional-race',packet:racePacket};
const race=await Promise.all([request('/api/commit',raceBody),request('/api/commit',raceBody)]);
assert.deepEqual(race.map(r=>r.status).sort(),[200,201]);
const receipts=await Promise.all(race.map(r=>r.json()));assert.deepEqual(receipts[0].delivery,receipts[1].delivery);
assert.equal((await state('qa-a')).revision,nowState.revision+1);
assert.equal((await state('qa-a')).snapshot.openings.filter(j=>j.company==='Race').length,1);
console.log('PASS: full discovery replay receipt, delayed retry, changed-payload conflict, concurrent identical retry');

// Simulate another identical transaction committing between receipt lookup and latest-state read.
const lateBase=(await state('qa-a')).revision;
const latePacket={...discovery,batch_id:'fictional-late-race',openings:[{company:'Late Race',title:'PM',url:'https://example.org/late-race'}]};
const lateBody={kind:'discovery',base_revision:lateBase,request_id:'discovery:fictional-late-race',packet:latePacket};
const normalPrepare=env.DB.prepare.bind(env.DB);let injected=false,winning;
env.DB.prepare=(sql)=>{const query=normalPrepare(sql);
 if(!injected&&sql.startsWith('SELECT revision,body FROM tracker_versions'))return {bind(...args){return {async first(){injected=true;winning=await request('/api/commit',lateBody);return query.bind(...args).first()}}}};
 return query;};
const lateRetry=await request('/api/commit',lateBody);
env.DB.prepare=normalPrepare;
assert.equal(winning.status,201);assert.equal(lateRetry.status,200);
assert.deepEqual((await winning.json()).delivery,(await lateRetry.json()).delivery);
assert.equal((await state('qa-a')).revision,lateBase+1);
console.log('PASS: replay recovery when an identical concurrent commit advances the revision before the read');


// Atomicity: a valid lead followed by an invalid one must not save the valid lead.
const atomicBefore=await state('qa-a');
const atomicPacket={format:'jobsnob.discovery.v1',batch_id:'fictional-atomic',created_at:'2026-12-25T11:30:00Z',
 openings:[{company:'Atomic Fiction',title:'PM',url:'https://example.org/jobs/atomic-good'},
           {company:'Atomic Fiction',title:'PM',url:'http://example.org/jobs/atomic-invalid'}]};
const atomicResponse=await request('/api/commit',{kind:'discovery',base_revision:atomicBefore.revision,request_id:'qa-atomic',
 packet:atomicPacket});
assert.equal(atomicResponse.status,400);
const atomicAfter=await state('qa-a');
assert.deepEqual(atomicAfter,atomicBefore);
assert.equal(atomicAfter.snapshot.openings.some(x=>x.company==='Atomic Fiction'),false);
console.log('PASS: invalid mixed batch is atomic; no partial job write, event or revision bump');
