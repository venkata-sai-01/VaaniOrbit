const el=id=>document.getElementById(id),value=id=>el(id).value.trim();
let pending=null;
function clear(){pending=null;el('fill').hidden=true;el('status').textContent=''}
document.addEventListener('input',clear);
async function tabNow(){
 const [tab]=await chrome.tabs.query({active:true,currentWindow:true});
 if(!tab||!tab.url?.startsWith('https://'))throw Error();
 return tab;
}
el('review').onclick=async()=>{
 clear();el('draft').value='';el('report').textContent='';
 try{
  const tab=await tabNow();
  const [data]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:()=>document.body.innerText.slice(0,40000)});
  const report=reviewJob(data.result,value('skills'),value('salary'));
  el('report').textContent=report.summary;
  el('draft').value=prepareDraft(value('name'),value('role'),report.matched)
 }catch{el('status').textContent='Open an HTTPS job listing with visible text and try again.'}
};
el('inspect').onclick=async()=>{
 clear();
 try{
  const tab=await tabNow(),values={name:value('name'),email:value('email'),phone:value('phone')};
  if(!el('email').checkValidity()||!Object.values(values).some(Boolean))throw Error();
  const [doc]=await chrome.scripting.executeScript({target:{tabId:tab.id},func:()=>location.href});
  if(!doc.documentId||doc.result!==tab.url)throw Error();
  pending={id:tab.id,url:tab.url,doc:doc.documentId,values};
  el('status').textContent='Share with '+new URL(tab.url).host+' • '+Object.values(values).filter(Boolean).join(' · ');
  el('fill').hidden=false;
 }catch{el('status').textContent='Check your details and use an HTTPS application form.'}
};
el('fill').onclick=async()=>{
 const info=pending;clear();
 try{
  const tab=await tabNow();
  if(!info||tab.id!==info.id||tab.url!==info.url)throw Error();
  const [result]=await chrome.scripting.executeScript({target:{tabId:info.id,documentIds:[info.doc]},func:fillReviewed,args:[info.values]});
  el('status').textContent='Filled '+(result.result.join(', ')||'no unique empty fields')+'. Review on the page. No submission requested.'
 }catch{el('status').textContent='Page changed or unavailable. Review again.'}
};
