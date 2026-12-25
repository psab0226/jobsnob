// Optional LIVE ChatGPT Sites QA runner; never use a production tracker.
// Run only on a trusted, owner-controlled host with two pre-authenticated QA-only
// browser profiles. Never store the profiles, cookies, or credentials in GitHub.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {chromium}=require('playwright');
const {randomUUID}=require('node:crypto');

const root=path.resolve(__dirname,'..');
const externalProfile=value=>{
 if(!value||!fs.existsSync(value))throw Error('QA-only browser profile unavailable');
 const p=path.resolve(value),relative=path.relative(root,p);
 if(!relative.startsWith('..')&&relative!=='' || p===root)throw Error('QA profile must be outside repository');
 return p;
};
const site=process.env.JOBSNOB_QA_SITE_URL;
if(!site)throw Error('JOBSNOB_QA_SITE_URL required; live acceptance BLOCKED');
const url=new URL(site);
if(url.protocol!=='https:'||!url.hostname.endsWith('.chatgpt.site')||
 !url.hostname.includes('qa')||url.pathname!=='/' ||url.search)
 throw Error('Refusing URL: use a dedicated qa.* chatgpt.site tracker, never production');
const ownerProfile=externalProfile(process.env.JOBSNOB_QA_OWNER_PROFILE);
const outsiderProfile=externalProfile(process.env.JOBSNOB_QA_OUTSIDER_PROFILE);
if(ownerProfile===outsiderProfile)throw Error('QA owner and outsider must have separate profiles');
const schedulePrefix=process.env.JOBSNOB_QA_SCHEDULE_BATCH_PREFIX;
if(!schedulePrefix||!schedulePrefix.startsWith('qa-'))throw Error('QA-only timed delivery prefix missing; live schedule gate BLOCKED');

(async()=>{
 const owner=await chromium.launchPersistentContext(ownerProfile,{headless:true,args:['--no-sandbox']});
 let outsider;
 const started=Date.now(),checks=[];
 const pass=s=>{checks.push(s);console.log('PASS LIVE QA '+s)};
 try{
  const page=owner.pages()[0]||await owner.newPage();
  page.on('dialog',d=>d.accept());
  await page.goto(site,{waitUntil:'domcontentloaded',timeout:30000});
  await page.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'),null,{timeout:20000});
  const state=async()=>await page.evaluate(async()=>{const r=await fetch('/api/state',{cache:'no-store'});if(!r.ok)throw Error('Signed-in Site read failed: '+r.status);return r.json()});
  const before=await state();
  if(before.snapshot.attempts.length||before.snapshot.openings.some(j=>!j.company.startsWith('QA ')))
   throw Error('QA database is not fictional-only; stop before writes');
  pass('authenticated owner, fictional-only Site database verified');
  outsider=await chromium.launchPersistentContext(outsiderProfile,{headless:true,args:['--no-sandbox']});
  const outsiderPage=outsider.pages()[0]||await outsider.newPage();
  const outsiderResult=await outsiderPage.goto(site+'api/state',{waitUntil:'domcontentloaded',timeout:30000});
  if(outsiderResult.status()===200){
   const type=outsiderResult.headers()['content-type']||'';
   if(type.includes('json')||outsiderPage.url().startsWith(site))
    throw Error('QA outsider got a potentially accessible Site state response');
   // A redirect to the provider login page returning HTML 200 is an access denial.
  }
  pass('different signed-in identity cannot access owner-only Site');

  const id=randomUUID();
  const batch={format:'jobsnob.discovery.v1',batch_id:'qa-live-'+id,
   created_at:new Date().toISOString(),openings:[
     {company:'QA Fictional '+id,title:'Deployment Strategist',location:'Singapore',req_id:'QA-'+id,url:'https://example.org/jobs/'+id},
     {company:'QA Fictional '+id,title:'Deployment Strategist',location:'Singapore',req_id:'QA-'+id,url:'https://example.org/jobs/'+id+'?utm_source=qa'}
  ]};
  await page.locator('#cloudPanel summary',{hasText:'Import discovered jobs'}).click();
  const input=page.getByLabel('Discovery batch JSON');
  await input.fill(JSON.stringify(batch));
  await page.getByRole('button',{name:'Review discovered jobs'}).click();
  await page.getByRole('button',{name:'Save reviewed jobs to this tracker'}).click();
  await page.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Saved and verified'),null,{timeout:20000});
  const after=await state();
  if(after.revision!==before.revision+1)throw Error('Unexpected revision after import');
  const evt=after.events.find(e=>e.kind==='discovery_import'&&e.batch_id===batch.batch_id);
  assert.deepEqual(evt.outcomes.map(x=>x.result),['added_pending','duplicate_in_batch']);
  assert.equal(after.snapshot.openings.filter(x=>x.req_id==='QA-'+id).length,1);
  await page.reload();await page.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'));
  const visual=JSON.parse(await page.getByLabel('Current cloud snapshot JSON').inputValue());
  assert.ok(visual.openings.some(x=>x.req_id==='QA-'+id));
  pass('live Site browser import, deduplication, commit receipt, D1 readback, reload display');

  // Do not simulate scheduled delivery in this live test. Wait for a separate
  // actual host-scheduled QA intake and verify its arrival after this run began.
  const deadline=Date.now()+6*60*1000;let scheduled;
  while(Date.now()<deadline){
   const s=await state();
   scheduled=s.events.find(e=>e.kind==='discovery_import'&&e.batch_id.startsWith(schedulePrefix)&&Date.parse(e.at||'')>=started);
   if(scheduled){assert.ok(scheduled.outcomes.some(o=>o.result==='added_pending'||o.result==='existing'));break}
   await new Promise(r=>setTimeout(r,5000));
  }
  if(!scheduled)throw Error('No actual host-scheduled discovery delivery observed; FAIL CLOSED');
  const final=await state();assert.ok(final.revision>after.revision);
  for(const o of scheduled.outcomes.filter(x=>x.opening_id))
   assert.ok(final.snapshot.openings.some(x=>x.id===o.opening_id));
  pass('actual external scheduled delivery and live D1 readback');
  console.log(JSON.stringify({result:'PASS',candidate:process.env.GITHUB_SHA||null,qa_host:url.hostname,
   checks,final_revision:final.revision,fictional_only:true}));
 }finally{if(outsider)await outsider.close();await owner.close()}
})().catch(e=>{console.error('LIVE QA BLOCKED/FAILED: '+e.message);process.exitCode=1});
