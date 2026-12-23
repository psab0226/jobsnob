const assert = require('node:assert/strict');
const { readFileSync, mkdtempSync, writeFileSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join, resolve } = require('node:path');
const { pathToFileURL } = require('node:url');
const { execFileSync } = require('node:child_process');
const date = new Date().toISOString().slice(0,10);
const observed = {source:"fictional approved source",read_approved:true,tested_on:date,read_test_passed:true};
const verified = {recurring:true,schedule_approved:true,task_id:"fictional-task",run_tested_on:date,run_passed:true,delivery_verified:true};
const base={user:"new",owner_id:"qa-fictional",confirmed_no_existing_tracker:true,profile:{owner_id:"qa-fictional",verified:true,confirmed_fields:["goals","limits","markets","sources","evidence"]},tracker:{owner_id:"qa-fictional",owner_verified:true,exists:true,live:true,revision:0,provisioned_this_onboarding:true,initial_empty_verified:true},storage:{mode:"cloud",confirmed:true},linkedin:{opt_in:false}};
const temp=mkdtempSync(join(tmpdir(),'jobsnob-discovery-qa-'));
let passed=0;
function run(extra){const p=join(temp,"input.json");writeFileSync(p,JSON.stringify({...base,...extra}));return JSON.parse(execFileSync(process.env.JOBSNOB_TEST_PYTHON||"python3",["-B","tools/startup.py","startup",p],{encoding:"utf8"}))}
function check(name,fn){fn();passed++;console.log("PASS",name)}
function extract(brief,label){let key="**"+label+"**\n\n> ";let i=brief.indexOf(key);assert(i>=0,label);return brief.slice(i+key.length).split("\n")[0]}
const modes=[
 ["Paste jobs manually",{mode:"manual"},"manual_ready"],
 ["Reuse an existing agent, export or feed",{mode:"existing",...observed,sample_verified:true},"read_ready"],
 ["Set up provider alerts",{mode:"alerts",...observed,alerts_configured:true},"read_ready"],
 ["Periodic searches only",{mode:"search",...observed},"read_ready"],
 ["Alerts and periodic searches",{mode:"hybrid",...observed,alerts_configured:true},"read_ready"],
 ["Use several sources together",{strategies:[{mode:"existing",...observed,sample_verified:true},{mode:"search",...observed}]},"read_ready"],
 ["Replace an existing source",{mode:"existing",...observed,sample_verified:true},"read_ready"],
];
(async()=>{
 const stub=process.env.JOBSNOB_STUB_DOM==='1'; const chromiumPath=process.env.JOBSNOB_TEST_CHROMIUM||process.env.CHROMIUM_PATH; const browser=stub?null:await require('playwright').chromium.launch({headless:true,...(chromiumPath?{executablePath:chromiumPath}:{})});
 try{
  if(stub){
   const vm=require('node:vm');
   const html=readFileSync('JobSnob_Onboarding.html','utf8');
   const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
   assert(html.includes("connect-src 'none'"));
   function questionnaire(choice,mailChoice,liChoice='Not now'){
    const elements=new Map(),downloads=[];
    let anchorBlob;
    class Element{
     constructor(tag){this.tag=tag;this.children=[];this.value='';this.attrs={}}
     set id(x){this._id=x;elements.set(x,this)} get id(){return this._id}
     append(...x){this.children.push(...x)} prepend(x){this.children.unshift(x)}
     replaceChildren(){this.children=[]} setAttribute(k,v){this.attrs[k]=v}
     add(o){this.children.push(o);if(this.children.length===1)this.value=o.value}
     focus(){} select(){} scrollIntoView(){} remove(){}
     querySelector(){return this.children.find(x=>x.attrs['aria-current'])}
     click(){if(this.tag==='a'){downloads.push({name:this.download,blob:anchorBlob})}else this.onclick?.()}
    }
    for(const id of ['title','intro','hint','step','fields','nav','meter','controls','status','back'])new Element('div').id=id;
    const context=vm.createContext({document:{getElementById:id=>elements.get(id),createElement:t=>new Element(t),body:new Element('body')},Option:class {constructor(text,value){this.text=text;this.value=value}},window:{scrollTo(){}},Blob,URL:{createObjectURL:b=>{anchorBlob=b;return 'blob:fixture'},revokeObjectURL(){}},setTimeout:fn=>fn()});
    vm.runInContext(code,context);
    const go=step=>vm.runInContext('page=steps.findIndex(s=>s[0]==='+JSON.stringify(step)+');render(false)',context);
    const input=(id,value)=>{const el=elements.get(id);el.value=value;el.oninput()};
    go('Job sources');input('mode',choice);input('source','Fictional source');input('cadence','On demand');input('linkedinChoice',liChoice);
    go('Outcomes');input('emailChoice',mailChoice);input('emailSource','Fictional mailbox via connector or signed-in browser');
    go('Job sources');assert.equal(elements.get('mode').value,choice);
    go('Review');const brief=elements.get('output').value;
    elements.get('controls').children.find(b=>b.textContent==='Download profile').click();
    return {brief,downloads};
   }
   for(const [choice,observation,expected] of modes){
    const mailChoice=choice==="Paste jobs manually"?"Yes, check supported read-only email access":"Not now";
    const {brief,downloads}=questionnaire(choice,mailChoice);
    assert.equal(extract(brief,"How do you want to start?"),choice);
    assert.equal(extract(brief,"Track application outcomes from email?"),mailChoice);
    assert.equal(downloads[0].name,"My_Job_Search_Profile.md");assert.equal(await downloads[0].blob.text(),brief);
    let result=run({discovery:observation,email:{opt_in:mailChoice.startsWith("Yes")}});
    check("stub DOM export → startup "+choice,()=>{assert.equal(result.route,"resume");assert.equal(result.may_create_tracker,false);assert.equal(result.discovery.state,expected);assert.equal(result.may_stage,false);assert.equal(result.may_submit,false);assert.equal(result.linkedin.state,"off");if(mailChoice.startsWith("Yes"))assert.equal(result.email.state,"read_permission_required")});
   }
   const {brief}=questionnaire("Alerts and periodic searches","Yes, check supported read-only email access","Yes, include LinkedIn read-only discovery");
   check("independent LinkedIn and browser email choice in stub export",()=>{assert.equal(extract(brief,"Would you also like the existing LinkedIn integration?"),"Yes, include LinkedIn read-only discovery");assert(brief.includes("signed-in browser"));assert(brief.includes("connector"))});
  }else{
  for(const [choice,observation,expected] of modes){
   const page=await browser.newPage({viewport:{width:390,height:844},acceptDownloads:true});
   let network=0;page.on("request",r=>{if(/^https?:/.test(r.url()))network++});const errors=[];page.on("pageerror",e=>errors.push(String(e)));
   await page.goto(pathToFileURL(resolve("JobSnob_Onboarding.html")).href);
   await page.getByRole("button",{name:/Job sources/}).click();
   await page.locator("#mode").selectOption(choice);
   await page.locator("#source").fill("Fictional source: "+choice);
   await page.locator("#cadence").fill("On demand");
   await page.getByRole("button",{name:/Outcomes/}).click();
   const mailChoice=choice==="Paste jobs manually"?"Yes, check supported read-only email access":"Not now";
   await page.locator("#emailChoice").selectOption(mailChoice);
   await page.locator("#emailSource").fill("Fictional mailbox via connector");
   await page.getByRole("button",{name:/Job sources/}).click();
   assert.equal(await page.locator("#mode").inputValue(),choice);
   await page.getByRole("button",{name:/Review/}).click();
   const brief=await page.locator("#output").inputValue();
   assert.equal(extract(brief,"How do you want to start?"),choice);
   assert.equal(extract(brief,"Track application outcomes from email?"),mailChoice);
   const dl=page.waitForEvent('download');await page.getByRole("button",{name:"Download profile"}).click();const file=await dl;const target=join(temp,"profile.md");await file.saveAs(target);
   assert.equal(readFileSync(target,'utf8'),brief);
   assert.equal(network,0);assert.deepEqual(errors,[]);
   const result=run({discovery:observation,email:{opt_in:mailChoice.startsWith("Yes")}});
   check("browser export → startup "+choice,()=>{assert.equal(result.route,"resume");assert.equal(result.may_create_tracker,false);assert.equal(result.discovery.state,expected);assert.equal(result.may_stage,false);assert.equal(result.may_submit,false);assert.equal(result.linkedin.state,"off");if(mailChoice.startsWith("Yes"))assert.equal(result.email.state,"read_permission_required")});
   await page.close();
  }
  const page=await browser.newPage({viewport:{width:1366,height:900}});
  await page.goto(pathToFileURL(resolve("JobSnob_Onboarding.html")).href);
  await page.getByRole("button",{name:/Job sources/}).click();
  await page.locator("#mode").selectOption("Alerts and periodic searches");
  await page.locator("#linkedinChoice").selectOption("Yes, include LinkedIn read-only discovery");
  await page.getByRole("button",{name:/Outcomes/}).click();await page.locator("#emailChoice").selectOption("Yes, check supported read-only email access");
  await page.locator("#emailSource").fill("Fictional mailbox, signed-in browser");
  await page.getByRole("button",{name:/Review/}).click();
  const brief=await page.locator("#output").inputValue();
  check("independent LinkedIn and browser email choice in desktop export",()=>{assert.equal(extract(brief,"Would you also like the existing LinkedIn integration?"),"Yes, include LinkedIn read-only discovery");assert(brief.includes("signed-in browser"));assert(brief.includes("connector"))});
  await page.close();
  for(const width of [320,768,1440]){
   const p=await browser.newPage({viewport:{width,height:900}});
   await p.goto(pathToFileURL(resolve("JobSnob_Onboarding.html")).href);
   await p.getByRole("button",{name:/Job sources/}).click();
   assert(await p.locator("#mode").isVisible());assert(await p.locator("#linkedinChoice").isVisible());
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
   await p.getByRole("button",{name:/Outcomes/}).click();assert(await p.locator("#emailChoice").isVisible());
   assert(await p.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
   await p.close();passed++;console.log("PASS responsive source and outcome controls "+width+"px");
  }
  }
  const li={opt_in:true,owner_id:"qa-fictional",account_label:"fictional",account_verified:true,alerts:[],tested_on:date,read_test_passed:true};
  check("LinkedIn missing alerts",()=>assert.equal(run({linkedin:li}).linkedin.state,"user_setup_alerts"));
  check("LinkedIn missing sign-in",()=>assert.equal(run({linkedin:{opt_in:true}}).linkedin.state,"login_required"));
  check("LinkedIn existing alerts",()=>assert.equal(run({linkedin:{...li,alerts:["fictional alert"]}}).linkedin.state,"ready"));
  check("existing agent missing sample",()=>assert.equal(run({discovery:{mode:"existing",...observed}}).discovery.state,"sample_required"));
  check("existing agent intake only, verified schedule",()=>{let d=run({discovery:{mode:"existing",...observed,...verified,sample_verified:true}}).discovery;assert.equal(d.may_start_discovery,false);assert.equal(d.may_intake_existing,true);assert.equal(d.schedule,"verified")});
  for(const source of ["existing agent JSON output","existing CSV export","authorized recurring feed"]){
   check("reuse "+source,()=>{const r=run({discovery:{mode:"existing",...observed,source,sample_verified:true}}).discovery;assert.equal(r.state,"read_ready");assert.equal(r.may_intake_existing,true);assert.equal(r.may_start_discovery,false);assert.equal(r.schedule,"off")});
  }
  check("alerts missing",()=>assert.equal(run({discovery:{mode:"alerts",...observed}}).discovery.state,"user_setup_alerts"));
  check("hybrid missing alerts",()=>assert.equal(run({discovery:{mode:"hybrid",...observed}}).discovery.state,"user_setup_alerts"));
  check("search only does not require alerts",()=>assert.equal(run({discovery:{mode:"search",...observed}}).discovery.needs_alerts,false));
  check("no read approval",()=>assert.equal(run({discovery:{mode:"search",source:"example"}}).discovery.state,"read_permission_required"));
  check("no schedule approval",()=>assert.equal(run({discovery:{mode:"search",...observed,recurring:true}}).discovery.schedule,"approval_required"));
  check("untested delivery",()=>assert.equal(run({discovery:{mode:"search",...observed,...verified,delivery_verified:false}}).discovery.schedule,"run_verification_required"));
  check("verified search schedule",()=>assert.equal(run({discovery:{mode:"search",...observed,...verified}}).discovery.schedule,"verified"));
  check("multiple sources partial",()=>assert.equal(run({discovery:{strategies:[{mode:"search",...observed},{mode:"alerts",...observed}]}}).discovery.state,"partial"));
  check("email opt-in separate from manual discovery",()=>{const r=run({discovery:{mode:"manual"},email:{opt_in:true,access_method:"connector",read_approved:true,mailbox_verified:true,tested_on:date,read_test_passed:true}});assert.equal(r.discovery.state,"manual_ready");assert.equal(r.email.state,"read_ready");assert.equal(r.email.may_write,false)});
  check("email disabled by default",()=>assert.equal(run({email:{}}).email.state,"off"));
  for(const method of ["connector","browser"]){
   const email={opt_in:true,access_method:method,read_approved:true,mailbox_verified:true,tested_on:date,read_test_passed:true};
   check("email "+method+" read ready, no write permission",()=>{let e=run({email}).email;assert.equal(e.state,"read_ready");assert.equal(e.may_write,false);assert.equal(e.schedule,"off")});
   check("email "+method+" recurring observed",()=>assert.equal(run({email:{...email,...verified}}).email.schedule,"verified"));
   check("email "+method+" failed delivery",()=>assert.equal(run({email:{...email,...verified,delivery_verified:false}}).email.schedule,"run_verification_required"));
  }
  check("email selected but no verified mailbox",()=>assert.equal(run({email:{opt_in:true,access_method:"browser",read_approved:true}}).email.state,"verify_mailbox"));
  check("returning applicant skips onboarding",()=>{let r=run({user:"returning",discovery:{mode:"manual"}});assert.equal(r.route,"resume");assert.equal(r.may_create_tracker,false)});
  check("existing tracker unreachable fails closed",()=>{let r=run({user:"returning",tracker:{...base.tracker,live:false}});assert.equal(r.route,"reconcile_existing_tracker");assert.equal(r.may_rank,false)});
  check("portable fallback remains nonlive",()=>{let r=run({tracker:{exists:false},storage:{mode:"portable",owner_id:"qa-fictional",confirmed:true,snapshot_confirmed:true,coverage:"complete",revision:"0"}});assert.equal(r.route,"resume");assert.equal(r.tracker_live,false);assert.equal(r.may_create_tracker,false)});
  check("no storage confirmation cannot create",()=>{let r=run({tracker:{exists:false},storage:{mode:"cloud",confirmed:false}});assert.equal(r.route,"choose_storage");assert.equal(r.may_create_tracker,false)});
  console.log("TOTAL PASS",passed);
 }finally{if(browser)await browser.close();rmSync(temp,{recursive:true,force:true})}
})().catch(e=>{console.error(e);process.exitCode=1});
