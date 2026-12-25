(() => {
 const panel=el('section',undefined);panel.id='cloudPanel';
 el('h2','Private cloud tracker',panel);
 const info=el('p','Connecting to your private database…',panel);info.setAttribute('role','status');
 const bar=el('div',undefined,panel);bar.className='toolbar';
 const reload=el('button','Reload cloud tracker',bar),save=el('button','Save staged changes to cloud',bar);save.className='primary';
 const check=el('button','Check due notifications',bar);
 const details=el('details',undefined,panel);el('summary','Import snapshot / edit progress note',details);
 el('p','Paste a complete snapshot from your conversation and the latest career/profile note. Existing confirmed status and notification history cannot be overwritten. The cloud snapshot and event history take precedence over older notes.',details);
 const inp=el('textarea',undefined,details);inp.setAttribute('aria-label','Cloud snapshot JSON');
 const note=el('textarea',undefined,details);note.setAttribute('aria-label','Private progress note');
 const importBtn=el('button','Confirm cloud snapshot and note',details);importBtn.className='primary';
 const patchPanel=el('details',undefined,panel);el('summary','Import staged change patch from chat',patchPanel);
 el('p','Paste an exported JobSnob change patch from your private ChatGPT or Claude session. Review the exact changes below before committing. Only the current cloud revision is accepted.',patchPanel);
 const patchIn=el('textarea',undefined,patchPanel);patchIn.setAttribute('aria-label','Staged change patch JSON');
 const preview=el('pre','No patch reviewed.',patchPanel);
 const reviewBtn=el('button','Review imported patch',patchPanel),patchBtn=el('button','Confirm imported patch to cloud',patchPanel);patchBtn.disabled=true;
 let reviewed=null;
 patchIn.addEventListener('input',()=>{reviewed=null;patchBtn.disabled=true;preview.textContent='Review the edited patch before saving.'});
 const discoveryPanel=el('details',undefined,panel);el('summary','Import discovered jobs (review required)',discoveryPanel);
 el('p','Paste a private jobsnob.discovery.v1 batch from your assistant. This saves new job leads as pending and unranked; it does not submit applications or change existing job decisions. Review the destinations and duplicates before confirming.',discoveryPanel);
 const discoveryIn=el('textarea',undefined,discoveryPanel);discoveryIn.setAttribute('aria-label','Discovery batch JSON');
 const discoveryPreview=el('pre','No discovery batch reviewed.',discoveryPanel);
 const discoveryReview=el('button','Review discovered jobs',discoveryPanel),discoverySave=el('button','Save reviewed jobs to this tracker',discoveryPanel);discoverySave.disabled=true;discoverySave.className='primary';
 let discoveryReviewed=null;
 discoveryIn.addEventListener('input',()=>{discoveryReviewed=null;discoverySave.disabled=true;discoveryPreview.textContent='Review changed batch before saving.'});
 const exportPanel=el('details',undefined,panel);el('summary','Share current tracker with your assistant',exportPanel);
 el('p','Copy the current JSON and note into your private ChatGPT or Claude conversation when the assistant cannot directly operate this signed-in dashboard. No service tokens are needed.',exportPanel);
 const out=el('textarea',undefined,exportPanel);out.readOnly=true;out.setAttribute('aria-label','Current cloud snapshot JSON');
 const noteOut=el('textarea',undefined,exportPanel);noteOut.readOnly=true;noteOut.setAttribute('aria-label','Current private progress note');
 const eventOut=el('textarea',undefined,exportPanel);eventOut.readOnly=true;eventOut.setAttribute('aria-label','Current event history JSON');
 const sel=el('button','Select snapshot JSON to copy',exportPanel);sel.onclick=()=>{out.focus();out.select()};
 document.querySelector('header').after(panel);$('importPanel').classList.add('hidden');
 let current=null,busy=false;
 const say=t=>info.textContent=t;
 async function get(){const r=await fetch('/api/state',{cache:'no-store'});if(!r.ok)throw Error('Cloud read failed: '+r.status);return r.json()}
 function display(s){current=s;changes=[];selected=null;reviewed=null;discoveryReviewed=null;discoveryIn.value='';discoveryPreview.textContent='No discovery batch reviewed.';discoverySave.disabled=true;patchIn.value='';preview.textContent='No patch reviewed.';patchBtn.disabled=true;load(JSON.stringify(s.snapshot));inp.value=out.value=JSON.stringify(s.snapshot,null,2);note.value=noteOut.value=s.note||'';eventOut.value=JSON.stringify(s.events||[],null,2);say('Connected · JobSnob '+s.version+' · cloud revision '+s.revision+' · changes are saved only after confirmation.');}
 async function operation(fn){if(busy)return;busy=true;for(const b of [reload,save,check,importBtn,reviewBtn,patchBtn,discoveryReview,discoverySave])b.disabled=true;try{await fn()}catch(e){say(e.message+' No success assumed. Reload to reconcile before retrying.')}finally{busy=false;for(const b of [reload,save,check,importBtn,reviewBtn,discoveryReview])b.disabled=false;patchBtn.disabled=!reviewed;discoverySave.disabled=!discoveryReviewed;}}
 async function commit(body){if(!current)throw Error('Load cloud state first');const payload={...body,base_revision:current.revision,request_id:crypto.randomUUID()};const r=await fetch('/api/commit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});const res=await r.json();if(!r.ok)throw Error(res.error||'Cloud save failed');const fresh=await get();if(fresh.revision<res.revision)throw Error('Cloud readback did not confirm the saved revision');display(fresh);say('Saved and verified · cloud revision '+fresh.revision);}
 discoveryReview.onclick=()=>operation(async()=>{
  discoveryReviewed=null;if(changes.length)throw Error('Save or discard staged dashboard changes first');if(!current)throw Error('Load cloud state first');
  let p;try{p=JSON.parse(discoveryIn.value)}catch{throw Error('Paste valid discovery batch JSON')}
  if(p.format!=='jobsnob.discovery.v1'||!p.batch_id||!Array.isArray(p.openings)||!p.openings.length||p.openings.length>100)throw Error('Invalid discovery batch; expected jobsnob.discovery.v1 with 1–100 openings');
  for(const j of p.openings)if(!j.company||!j.title||!j.url||!/^https:\/\//.test(j.url))throw Error('Every opening needs company, title and HTTPS job URL');
  discoveryReviewed={raw:discoveryIn.value,packet:p,revision:current.revision};
  discoveryPreview.textContent=p.openings.map((j,i)=>String(i+1)+'. '+j.company+' — '+j.title+' | '+(j.location||'location unknown')+' | '+j.url).join('\n')+'\n\nAll new records will be pending and unranked. Existing records remain unchanged.';
  say('Reviewed '+p.openings.length+' discovery leads. Nothing saved yet.');
 });
 discoverySave.onclick=()=>operation(async()=>{
  if(!discoveryReviewed||discoveryReviewed.raw!==discoveryIn.value||discoveryReviewed.revision!==current?.revision||changes.length)throw Error('Discovery batch changed or tracker revision is stale; review again');
  if(!confirm('Import '+discoveryReviewed.packet.openings.length+' reviewed job leads into your private tracker? New jobs remain pending and unranked.'))return;
  const p=discoveryReviewed.packet;
  // An already committed batch must replay the exact original request, not a new base revision.
  const prior=(current.events||[]).find(e=>e.kind==='discovery_import'&&e.batch_id===p.batch_id);
  const payload={kind:'discovery',packet:p,base_revision:prior?prior.revision-1:current.revision,request_id:'discovery:'+p.batch_id};
  const r=await fetch('/api/commit',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  const res=await r.json();if(!r.ok)throw Error(res.error||'Discovery save failed');
  const fresh=await get();if(fresh.revision<res.revision)throw Error('No verified discovery readback');
  const event=res.delivery;
  if(!event||event.kind!=='discovery_import'||event.batch_id!==p.batch_id||event.revision!==res.revision||!Array.isArray(event.outcomes)||event.outcomes.length!==p.openings.length)throw Error('Missing or invalid discovery receipt');
  const savedEvent=(fresh.events||[]).find(e=>e.kind==='discovery_import'&&e.batch_id===p.batch_id&&e.revision===res.revision);
  if(!savedEvent||JSON.stringify(savedEvent)!==JSON.stringify(event))throw Error('Discovery receipt not confirmed in live history');
  const outcomes=event.outcomes;
  const added=outcomes.filter(o=>o.result==='added_pending').length;
  for(const item of outcomes.filter(o=>o.opening_id))if(!fresh.snapshot.openings.some(o=>o.id===item.opening_id))throw Error('Receipt opening not found on live readback');
  display(fresh);say((res.replayed?'Recovered original receipt; no new write · ':'Saved and verified ')+added+' pending job(s) · '+(outcomes.length-added)+' duplicate/existing · receipt revision '+res.revision+' · cloud revision '+fresh.revision);
 });
 reload.onclick=()=>operation(async()=>{if(changes.length&&!confirm('Discard unsaved dashboard changes and reload cloud records?'))return;display(await get())});
 save.onclick=()=>operation(async()=>{if(!changes.length){say('No staged changes to save.');return}if(demoMode||!current||data.revision!==String(current.revision))throw Error('Dashboard revision is not the cloud revision');if(!confirm('Save '+changes.length+' staged changes to this private cloud tracker?'))return;await commit({kind:'patch',patch:{format:'jobsnob-dashboard-patch-v1',base_revision:data.revision,changes}})});
 check.onclick=()=>operation(async()=>{if(changes.length)throw Error('Save staged changes before checking due alerts');if(!confirm('Check hold review dates in your private tracker?'))return;await commit({kind:'check_due'})});
 importBtn.onclick=()=>operation(async()=>{if(changes.length)throw Error('Save staged changes before importing a snapshot');let s;try{s=JSON.parse(inp.value)}catch{throw Error('Paste valid snapshot JSON')}if(!current)throw Error('Load cloud state first');if(s.revision!==String(current.revision))throw Error('Snapshot must have the current cloud revision '+current.revision+'. Reconcile with your assistant first.');if(!confirm('Save this complete snapshot and private note to your cloud tracker?'))return;await commit({kind:'snapshot',snapshot:s,note:note.value})});
 reviewBtn.onclick=()=>operation(async()=>{reviewed=null;if(changes.length)throw Error('Save or discard local staged changes before importing a patch');if(!current)throw Error('Load cloud state first');let p;try{p=JSON.parse(patchIn.value)}catch{throw Error('Paste valid patch JSON')}if(p.format!=='jobsnob-dashboard-patch-v1'||p.base_revision!==String(current.revision)||!Array.isArray(p.changes)||!p.changes.length||p.changes.length>100)throw Error('Invalid or stale patch; reload and reconcile');reviewed={raw:patchIn.value,patch:p};preview.textContent=JSON.stringify(p.changes,null,2);say('Review '+p.changes.length+' imported change(s) before confirming. No cloud changes made.');});
 patchBtn.onclick=()=>operation(async()=>{if(!reviewed||reviewed.raw!==patchIn.value||changes.length)throw Error('Review the exact patch before saving');if(!confirm('Save these '+reviewed.patch.changes.length+' reviewed imported changes to this private cloud tracker?'))return;await commit({kind:'patch',patch:reviewed.patch});});
 operation(async()=>display(await get()));
})();
