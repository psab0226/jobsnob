import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
class E {
  constructor(){this.children=[];this.value='';this.textContent='';this.dataset={};this.attrs={};this.classList={toggle(){},add(){},remove(){}};this.handlers={};}
  append(...es){for(const e of es){this.children.push(e);e.parentElement=this}}
  prepend(e){this.children.unshift(e);e.parentElement=this}
  replaceChildren(){this.children=[]}
  add(e){this.append(e);if(this.children.length===1)this.value=e.value}
  addEventListener(n,f){this.handlers[n]=f}
  setAttribute(k,v){this.attrs[k]=v}
  querySelector(s){return this.children.find(e=>e.attrs['aria-current'])||new E()}
  querySelectorAll(){return []}
  focus(){} scrollIntoView(){} select(){} click(){this.clicked=true} remove(){}
}
function fixture(name){
  const nodes=new Map(), get=id=>{if(!nodes.has(id))nodes.set(id,new E());return nodes.get(id)};
  const context={document:{getElementById:get,createElement:()=>new E(),body:new E()},window:{confirm:()=>true,scrollTo(){}},console,Option:class{constructor(label,value){this.label=label;this.value=value}},URL:{createObjectURL:()=> 'blob:test',revokeObjectURL(){}},Blob,setTimeout:()=>0};
  vm.createContext(context);
  const html=fs.readFileSync(new URL(name,import.meta.url),'utf8');
  vm.runInContext(html.match(/<script>([\s\S]*?)<\/script>/)[1],context);
  return {get,context};
}
{
 const {get,context}=fixture('../JobSnob_Onboarding.html');
 assert.match(get('title').textContent,/What work/);
 assert.equal(get('back').disabled,true);
 get('fields').children[0].children[1].value='Fictional goal';
 get('fields').children[0].children[1].oninput();
 get('controls').children[0].onclick();get('back').onclick();
 assert.equal(get('fields').children[0].children[1].value,'Fictional goal');
 const idx=vm.runInContext("steps.findIndex(s=>s[0]==='Job sources')",context);
 get('nav').children[idx].onclick();
 assert.match(get('intro').textContent,/recommendations/);
 const source=get('fields').children[0].children[1];source.value='Include LinkedIn (optional)';source.oninput();
 get('nav').children.at(-1).onclick();
 const output=get('fields').children[0].value;
 assert.match(output,/Fictional goal/);assert.match(output,/Include LinkedIn/);
 assert.match(output,/never change my settings/i);assert.match(output,/does not install software|separate permissions/i);
 get('controls').children[1].onclick();
 assert.match(get('status').textContent,/Keep this file private/);
 console.log('PASS questionnaire navigation, retained input, source selection, private export contract');
}
{
 const {get,context}=fixture('../guide/Browser_Dashboard.html');
 context.raw=JSON.stringify({format:'jobsnob-dashboard-v1',revision:'r1',coverage:'complete',openings:[{id:'J1',company:'Alpha',role:'PM',state:'active',eligibility:'eligible',priority:9},{id:'J2',company:'Beta',role:'PM',state:'pending',eligibility:'unclear'}],attempts:[]});
 vm.runInContext('load(raw);selected={opening:"J1",attempt:null};showDetail()',context);
 assert.equal(get('total').textContent,2);assert.equal(get('attention').textContent,1);
 const find=(e,t)=>e.children.flatMap(x=>[x,...find(x,t)]).filter(x=>x.textContent===t);
 const field=label=>find(get('detail'),label)[0].parentElement.children[1];
 const stage=()=>find(get('detail'),'Confirm and stage change')[0].handlers.click();
 field('Change').value='record confirmed submission';field('Change').handlers.change();
 field('Actual event date').value='2026-12-23';field('Reason / confirmation source').value='Confirmed receipt';
 field('Résumé version (if known)').value='R1';stage();
 assert.equal(get('applied').textContent,1);
 field('New status').value='interview';field('Actual event date').value='2026-12-23';field('Reason / confirmation source').value='Invitation';stage();
 const patch=JSON.parse(get('patch').value);assert.equal(patch.base_revision,'r1');
 assert.equal(patch.changes[1].to,'interview');assert.equal(patch.changes[0].attempt_id,patch.changes[1].attempt_id);
 vm.runInContext('selected={opening:"J2",attempt:null};showDetail()',context);
 field('New status').value='active';field('Actual event date').value='2026-12-23';field('Reason / confirmation source').value='Test';stage();
 assert.equal(JSON.parse(get('patch').value).changes.length,2);
 field('New status').value='held';stage();assert.equal(JSON.parse(get('patch').value).changes[2].to,'held');
 assert.throws(()=>vm.runInContext('parse(JSON.stringify({...JSON.parse(raw),openings:[...JSON.parse(raw).openings,JSON.parse(raw).openings[0]]}))',context),/duplicate/);
 console.log('PASS dashboard duplicate, revision, stage, submission/outcome and eligibility regression (stub DOM)');
}

{
 const {get,context}=fixture('../guide/Browser_Dashboard.html');
 const original=JSON.parse(fs.readFileSync(new URL('../Examples/Applicant_Progress.json',import.meta.url),'utf8'));
 original.application_gates={J1:{format:1,job:"J1",run:"fictional-run",events:[]}}; original.preference_feedback={format:1,events:[]};
 context.raw=JSON.stringify(original);
 vm.runInContext('load(raw);selected={opening:"J1",attempt:null};showDetail()',context);
 const find=(e,t)=>e.children.flatMap(x=>[x,...find(x,t)]).filter(x=>x.textContent===t);
 assert.equal(find(get('detail'),'Open original posting')[0].href,original.openings[0].url);
 const why=find(get('detail'),'Decision reason (required for Pass)')[0].parentElement.children[1];
 find(get('detail'),'Pass')[0].handlers.click();
 assert.equal(vm.runInContext('changes.length',context),0);
 why.value='Fictional reason';find(get('detail'),'Pass')[0].handlers.click();
 const progress=JSON.parse(vm.runInContext('JSON.stringify(progress())',context));
 assert.equal(progress.snapshot.openings[0].state,'declined');
 assert.equal(progress.snapshot.openings[0].reason,'Fictional reason');
 assert.deepEqual(progress.snapshot.achievements,original.achievements);
 assert.deepEqual(progress.snapshot.application_gates,original.application_gates); assert.deepEqual(progress.snapshot.preference_feedback,original.preference_feedback);
 assert.deepEqual(progress.snapshot.attempts[0].events,original.attempts[0].events);
 context.progressRaw=JSON.stringify(progress);
 vm.runInContext('load(progressRaw)',context);
 assert.equal(vm.runInContext('changes.length',context),1);
 assert.equal(vm.runInContext('data.openings[0].state',context),'declined');
 context.bad=JSON.stringify({...progress,base_revision:'wrong'});
 vm.runInContext('load(bad)',context);assert.match(get('importError').textContent,/Invalid progress journal/);
 context.badUrl=JSON.stringify({...original,openings:[{...original.openings[0],url:'javascript:alert(1)'},...original.openings.slice(1)]});
 vm.runInContext('load(badUrl);selected={opening:"J1",attempt:null};showDetail()',context);
 assert.equal(find(get('detail'),'Open original posting').length,0);
 console.log('PASS one-file progress roundtrip, preserved evidence and attempt events, quick Pass reason, unsafe URL refusal and revision consistency');
}
