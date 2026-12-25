// Test only local fictional fixtures, never a user's browser/account.
const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const root=path.resolve(__dirname,'..');
const file=(name)=>'file://'+path.join(root,name);
(async()=>{
 const launch={headless:true,args:['--no-sandbox']};
 if(process.env.JOBSNOB_TEST_CHROMIUM)launch.executablePath=process.env.JOBSNOB_TEST_CHROMIUM;

 const browser=await chromium.launch(launch);
 try{
  for(const width of [320,768,1440]){
   const p=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});
   const errors=[],network=[];
   p.on('pageerror',e=>errors.push(e.message));p.on('request',r=>{if(r.url().startsWith('http'))network.push(r.url())});p.on('dialog',d=>d.accept());
   const noOverflow=async()=>assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'page overflow '+width+' '+p.url());
   await p.goto(file('JobSnob_Overview.html'));
   assert.match(await p.locator('[role=note]').first().innerText(),/Standalone HTML.*open it directly/i);
   assert.match(await p.title(),/JobSnob/);
   await noOverflow();
   await p.goto(file('JobSnob_Onboarding.html'));
   assert.match(await p.locator('[role=note]').first().innerText(),/Offline standalone worksheet/i);
   await p.locator('#good').fill('Fictional user wants customer discovery');
   await p.getByRole('button',{name:'Continue'}).click();
   await p.getByRole('button',{name:'Back',exact:true}).click();
   assert.equal(await p.locator('#good').inputValue(),'Fictional user wants customer discovery');
   await p.getByRole('button',{name:/Job sources/}).click();
   await p.locator('#mode').selectOption('Periodic searches only');
   await p.locator('#linkedinChoice').selectOption('Yes, include LinkedIn read-only discovery');
   assert.match(await p.locator('#intro').innerText(),/alerts, recommendations and Saved/);
   await p.getByRole('button',{name:/Outcomes/}).click();
   await p.locator('#emailChoice').selectOption('Yes, check supported read-only email access');
   await p.getByRole('button',{name:/Review$/}).click();
   assert.match(await p.locator('#output').inputValue(),/Fictional user wants customer discovery/);
   assert.match(await p.locator('#output').inputValue(),/include LinkedIn read-only discovery/);
   assert.match(await p.locator('#output').inputValue(),/Yes, check supported read-only email access/);
   await noOverflow();
   const pending=p.waitForEvent('download');
   await p.getByRole('button',{name:'Download profile'}).click();
   assert.equal((await pending).suggestedFilename(),'My_Job_Search_Profile.md');
   await p.goto(file('guide/Browser_Dashboard.html'));
   assert.match(await p.locator('[role=note]').first().innerText(),/Offline standalone dashboard/i);
   assert.equal(await p.getByRole('link',{name:'Release notes'}).getAttribute('href'),'https://github.com/psab0226/jobsnob/releases/latest');
   const snap={format:'jobsnob-dashboard-v1',revision:'r1',as_of:'2026-12-23',coverage:'complete',openings:[{id:'J1',company:'Alpha <script>',role:'PM',state:'active',eligibility:'eligible',priority:9},{id:'J2',company:'Beta',role:'PM',state:'pending',eligibility:'unclear'}],attempts:[]};
   await p.locator('#incoming').fill(JSON.stringify(snap));await p.locator('#load').click();
   assert.equal(await p.locator('#total').innerText(),'2');
   await p.locator('#search').fill('Beta');assert.equal(await p.locator('#resultCount').innerText(),'0 result(s)');await p.locator('#search').clear();
   await p.getByRole('button',{name:'Alpha <script> · PM'}).click();
   await p.getByLabel('Change',{exact:true}).selectOption('record confirmed submission');
   await p.getByLabel('Actual event date').fill('2026-12-23');await p.getByLabel('Reason / confirmation source').fill('Fictional confirmed receipt');
   await p.getByLabel('Résumé version (if known)').fill('R1');
   await p.getByRole('button',{name:'Confirm and stage change'}).click();
   assert.equal(await p.locator('#applied').innerText(),'1');
   await p.getByRole('button',{name:'Applications',exact:true}).click();
   await p.getByRole('button',{name:'Alpha <script> · PM'}).click();
   await p.getByLabel('New status').selectOption('interview');
   await p.getByLabel('Actual event date').fill('2026-12-23');await p.getByLabel('Reason / confirmation source').fill('Fictional invitation');await p.getByRole('button',{name:'Confirm and stage change'}).click();
   await p.locator('#export').click();
   let patch=JSON.parse(await p.locator('#patch').inputValue());assert.equal(patch.base_revision,'r1');assert.equal(patch.changes.length,2);assert.equal(patch.changes[1].to,'interview');assert.equal(patch.changes[0].attempt_id,patch.changes[1].attempt_id);
   await p.getByRole('button',{name:'Pending / held'}).click();
   await p.getByRole('button',{name:'Beta · PM'}).click();
   await p.getByLabel('New status').selectOption('active');await p.getByLabel('Actual event date').fill('2026-12-23');await p.getByLabel('Reason / confirmation source').fill('Test');
   await p.getByRole('button',{name:'Confirm and stage change'}).click();
   assert.match(await p.locator('#detail [role=alert]').innerText(),/Unresolved eligibility/);
   assert.equal(JSON.parse(await p.locator('#patch').inputValue()).changes.length,2);
   await noOverflow();assert.deepEqual(errors,[]);assert.deepEqual(network,[]);
   console.log('PASS browser '+width+'px: overview, questionnaire, download, release notes, offline isolation, search, patch, eligibility, no horizontal page overflow');
   await p.close();
  }
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exit(1)});
