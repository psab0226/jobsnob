// Real Playwright browser + actual Worker handler + disposable SQLite.
// Synthetic loopback identity is NOT ChatGPT Sites authentication.
const assert=require('node:assert/strict');
const {chromium}=require('playwright');
const {mkdirSync,writeFileSync}=require('node:fs');
const {join}=require('node:path');
const {pathToFileURL}=require('node:url');

(async()=>{
 const {createLocalQaSite}=await import(pathToFileURL(join(__dirname,'../cloud/qa/local-site.mjs')).href);
 const qa=await createLocalQaSite();
 const browser=await chromium.launch({headless:true,args:['--no-sandbox']});
 const report={mode:'isolated-local-http-playwright',real_chatgpt_sites_tested:false,
  data:'FICTIONAL ONLY',assertions:[],qa_site:'127.0.0.1 loopback',date:new Date().toISOString()};
 const mark=(name)=>{report.assertions.push(name);console.log('PASS QA '+name)};
 const api=async(owner,path,body)=>{
  const r=await fetch(qa.base+path,{method:body?'POST':'GET',headers:{
   Cookie:'qa_owner='+owner,...(body?{'Content-Type':'application/json',Origin:qa.base}:{})
  },...(body?{body:JSON.stringify(body)}:{})});
  return {status:r.status,data:await r.json()};
 };
 const get=async(owner)=> (await api(owner,'/api/state')).data;
 try{
  const anonymous=await browser.newContext();const anonPage=await anonymous.newPage();
  const noAuth=await anonPage.goto(qa.base+'/api/state');assert.equal(noAuth.status(),401);
  await anonymous.close();mark('anonymous access denied');

  const initial=await get('fictional-a');assert.equal(initial.revision,0);
  const seeded={...initial.snapshot,openings:[
   {id:'existing-applied',company:'Applied Co',role:'Deployment Strategist',state:'pending',eligibility:'unclear',
    req_id:'APP-1',source_url:'https://example.org/jobs/applied'},
   {id:'legacy-1',company:'Legacy Co',role:'AI Strategist',state:'pending',eligibility:'unclear'}
  ],attempts:[{id:'attempt-1',opening_id:'existing-applied',status:'rejected',submitted_date:'2026-12-01',status_date:'2026-12-10'}]};
  const seed=await api('fictional-a','/api/commit',
   {kind:'snapshot',base_revision:0,request_id:'qa-seed',snapshot:seeded,note:'FICTIONAL'});
  assert.equal(seed.status,201);assert.equal((await get('fictional-a')).revision,1);

  const a=await browser.newContext();const p=await a.newPage();
  p.on('dialog',d=>d.accept());
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.goto(qa.base+'/__qa/login?owner=fictional-a');
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'));
  await p.locator('#cloudPanel summary',{hasText:'Import discovered jobs'}).click();
  const packet={format:'jobsnob.discovery.v1',batch_id:'qa-e2e-first',created_at:'2026-12-25T12:00:00Z',openings:[
   {company:'New Robotics',title:'Forward Deployed PM',location:'Singapore',req_id:'ROBO-1',url:'https://example.org/jobs/robot'},
   {company:'New Robotics',title:'Forward Deployed PM',location:'Singapore',req_id:'ROBO-1',url:'https://example.org/jobs/robot?utm_source=duplicate'},
   {company:'Legacy Co',title:'AI Strategist',location:'Netherlands',req_id:'LEG-9',url:'https://example.org/jobs/legacy'},
   {company:'Applied Co',title:'Deployment Strategist',location:'London',req_id:'APP-1',url:'https://example.org/jobs/applied'},
   {company:'Fresh Labs',title:'Founding PM',location:'Amsterdam',url:'https://example.org/jobs/fresh'}
  ]};
  const input=p.getByLabel('Discovery batch JSON');
  await input.fill(JSON.stringify(packet));
  await p.getByRole('button',{name:'Review discovered jobs'}).click();
  assert.match(await p.locator('#cloudPanel pre').last().innerText(),/New Robotics/);
  await p.getByRole('button',{name:'Save reviewed jobs to this tracker'}).click();
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Saved and verified'));
  let state=await get('fictional-a');
  assert.equal(state.revision,2);assert.equal(state.snapshot.openings.length,4);
  assert.equal(state.snapshot.attempts.length,1);
  assert.equal(state.snapshot.attempts[0].status,'rejected');
  assert.equal(state.snapshot.openings.find(x=>x.company==='New Robotics').priority,null);
  assert.equal(state.snapshot.openings.find(x=>x.company==='New Robotics').state,'pending');
  const event=state.events.find(x=>x.kind==='discovery_import'&&x.batch_id===packet.batch_id);
  assert.deepEqual(event.outcomes.map(x=>x.result),['added_pending','duplicate_in_batch','possible_duplicate','existing','added_pending']);
  mark('browser discovery → scoped import → deduplication → revision/readback');

  // A full page reload must reflect actual DB records, not only local staged state.
  await p.reload();
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'));
  const displayed=JSON.parse(await p.getByLabel('Current cloud snapshot JSON').inputValue());
  assert.equal(displayed.openings.length,4);
  assert.ok(displayed.openings.some(x=>x.company==='Fresh Labs'));
  mark('browser dashboard displays persisted data after reload');

  const b=await browser.newContext(),pB=await b.newPage();
  await pB.goto(qa.base+'/__qa/login?owner=fictional-b');
  await pB.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'));
  assert.equal((await pB.evaluate(async()=>{const r=await fetch('/api/state',{headers:{'oai-authenticated-user-id':'fictional-a'}});return (await r.json()).revision})),0);
  assert.equal((await get('fictional-b')).snapshot.openings.length,0);
  mark('two browser identities isolated; spoofed owner header ignored');

  // Interrupted-response retry: the backend writes but browser sees a connection failure.
  const interrupted={format:'jobsnob.discovery.v1',batch_id:'qa-interrupted',created_at:'2026-12-25T12:02:00Z',
   openings:[{company:'Interrupted Labs',title:'AI Product Lead',location:'Singapore',url:'https://example.org/jobs/interrupted'}]};
  await p.locator('#cloudPanel summary',{hasText:'Import discovered jobs'}).click();
  await input.fill(JSON.stringify(interrupted));
  await p.getByRole('button',{name:'Review discovered jobs'}).click();
  let dropped=false;
  await p.route('**/api/commit',async route=>{
   if(!dropped){dropped=true;const forwarded=await route.fetch();assert.equal(forwarded.status(),201);await route.abort('failed')}
   else await route.continue();
  });
  await p.getByRole('button',{name:'Save reviewed jobs to this tracker'}).click();
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('No success assumed'));
  assert.equal((await get('fictional-a')).snapshot.openings.filter(x=>x.company==='Interrupted Labs').length,1);
  await p.unroute('**/api/commit');
  await p.getByRole('button',{name:'Reload cloud tracker'}).click();
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Connected'));
  await input.fill(JSON.stringify(interrupted));
  await p.getByRole('button',{name:'Review discovered jobs'}).click();
  await p.getByRole('button',{name:'Save reviewed jobs to this tracker'}).click();
  await p.waitForFunction(()=>document.querySelector('#cloudPanel [role=status]')?.textContent.includes('Recovered original receipt'));
  assert.equal((await get('fictional-a')).snapshot.openings.filter(x=>x.company==='Interrupted Labs').length,1);
  mark('lost response → same request replay → no duplicate write');

  const before=await get('fictional-a');
  const stale=await api('fictional-a','/api/commit',{kind:'discovery',base_revision:1,request_id:'qa-stale',
   packet:{...interrupted,batch_id:'qa-stale'}});
  assert.equal(stale.status,409);assert.equal((await get('fictional-a')).revision,before.revision);
  mark('stale revision rejected without mutation');

  // A real local timer dispatches a job using the authenticated QA fixture.
  const scheduled=await p.evaluate(async()=>{const r=await fetch('/__qa/schedule',{method:'POST'});return r.status});
  assert.equal(scheduled,202);
  let receipt;
  const deadline=Date.now()+10000;
  do{
   receipt=await (await fetch(qa.base+'/__qa/schedule-status',{cache:'no-store'})).json();
   if(receipt.state==='completed'||receipt.state==='failed')break;
   await new Promise(resolve=>setTimeout(resolve,50));
  }while(Date.now()<deadline);
  if(receipt.state!=='completed')throw Error('Local timed dispatch failed: '+JSON.stringify(receipt));
  console.log('QA scheduled dispatch state:',JSON.stringify(receipt));
  assert.equal(receipt.attempts,1);assert.equal(receipt.state,'completed');
  assert.ok(receipt.finished_at>receipt.started_at);
  const final=await get('fictional-a');
  assert.equal(final.revision,receipt.receipt.readback_revision);
  assert.ok(final.snapshot.openings.some(x=>x.id===receipt.receipt.opening_id));
  assert.equal((await get('fictional-b')).revision,0);
  assert.deepEqual(errors,[]);
  mark('local timed dispatch → authenticated fixture write → receipt → readback');

  report.result='PASS';report.final_revision=final.revision;report.owner_b_revision=0;
  mkdirSync(join(__dirname,'../qa-artifacts'),{recursive:true});
  writeFileSync(join(__dirname,'../qa-artifacts/discovery-local-e2e.json'),JSON.stringify(report,null,2)+'\n');
  console.log('PASS: isolated HTTP/Playwright discovery integration with '+report.assertions.length+' checkpoints');
  await b.close();await a.close();
 }finally{await browser.close();await qa.close()}
})().catch(e=>{console.error(e.stack||e);process.exitCode=1});
