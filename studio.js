'use strict';
let analysisEpoch=0, controller=null, nextCheck=0, watching=false, checks=0, lastImage='', proposed=[];
const historyEnabled=document.documentElement.dataset.history==='on';
async function api(path,body,signal){
 if(!bridge)throw Error('Start orbit.py for this feature.');
 const r=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json','X-VaaniOrbit':'reviewed'},body:JSON.stringify(body),signal});
 if(!r.ok)throw Error(await r.text());
 return r.json()
}
async function saveActivity(kind){
 if(!historyEnabled)return;
 try{const rows=await api('/history',{kind});$('past').textContent=rows.map(([time,action])=>time+' UTC · '+action).join('\n')||'No activity yet.'}
 catch{$('historyInfo').textContent='Could not access local activity.'}
}
if(historyEnabled){
 $('erase').hidden=false;$('historyInfo').textContent='Recent action categories. No transcripts, screen content or application details.';
 $('erase').onclick=()=>saveActivity('clear');saveActivity('');
}
$('provider').onchange=stopAnalysis;
function hideMarker(){$('marker').querySelectorAll('rect').forEach(node=>node.remove());$('pin').hidden=true;$('arrow').removeAttribute('d')}
function markPoint(x,y){
 $('pin').hidden=false;$('pin').style.left=x/10+'%';$('pin').style.top=y/10+'%';
 const start=x>500?-110:110,offset=y>500?-90:90;
 $('arrow').setAttribute('d','M '+(x+start)+' '+(y+offset)+' L '+x+' '+y+' l '+(start*.32)+' '+(offset*.04)+' M '+x+' '+y+' l '+(start*.04)+' '+(offset*.4))
}
$('stage').onclick=e=>{const b=$('stage').getBoundingClientRect();markPoint(1000*(e.clientX-b.left)/b.width,1000*(e.clientY-b.top)/b.height)};
function stopAnalysis(){
 analysisEpoch++;clearTimeout(nextCheck);controller?.abort();controller=null;watching=false;
 proposed=[];lastImage='';checks=0;$('watch').textContent='Watch changes';$('state').textContent='Private · idle';
 $('accept').hidden=true;$('advice').textContent='';hideMarker();
}
function jpeg(){
 const v=$('screen');
 if(!capture||!v.videoWidth||!v.videoHeight)throw Error('Choose a screen first and wait for its video.');
 const canvas=document.createElement('canvas'),scale=Math.min(1,1024/Math.max(v.videoWidth,v.videoHeight));
 canvas.width=Math.round(v.videoWidth*scale);canvas.height=Math.round(v.videoHeight*scale);
 canvas.getContext('2d').drawImage(v,0,0,canvas.width,canvas.height);
 return canvas.toDataURL('image/jpeg',.72).split(',')[1]
}
async function analyze(withScreen){
 const ticket=analysisEpoch;
 try{
  const goal=$('goal').value.trim()||(withScreen?'Describe the visible interface and the next safe step.':'');
  if(!goal)throw Error('Enter a question or goal first.');
  const frame=withScreen?jpeg():'';
  checks++;
  if(!watching||frame!==lastImage){
   lastImage=frame;controller=new AbortController();$('state').textContent='Analyzing locally…';hideMarker();
   $('accept').hidden=true;proposed=[];
   const result=await api('/analyze',{goal,frame,provider:$('provider').value},controller.signal);
   if(ticket!==analysisEpoch)return;
   $('advice').textContent=result.summary;
   for(const [x,y,w,h] of result.boxes||[]){
     const rect=document.createElementNS('http://www.w3.org/2000/svg','rect');
     for(const [k,v] of Object.entries({x,y,width:w,height:h,stroke:'#ceff92','stroke-width':3,fill:'none'}))rect.setAttribute(k,v);
     $('marker').append(rect)
   }
   if(withScreen&&result.point.length===2)markPoint(...result.point);
   proposed=result.actions.map(action=>({action,value:'',predicted:true}));
   $('accept').hidden=!proposed.length||(!control&&proposed.some(s=>s.action==='observe'));
   saveActivity('analysis');
  }
  if(watching&&checks<30){$('state').textContent='Watching · '+checks+'/30';nextCheck=setTimeout(()=>analyze(true),8000)}
  else{watching=false;$('state').textContent='Analysis complete';$('watch').textContent='Watch changes';lastImage=''}
 }catch(e){if(ticket===analysisEpoch){stopAnalysis();$('advice').textContent=e.message}}
}
$('accept').onclick=()=>{
 if(!proposed.length)return;
 const next=proposed;stopAnalysis();clearPlan();steps=next;draw();status('AI proposal. Review the steps before running.');$('steps').scrollIntoView({block:'center'})
};
$('goal').oninput=stopAnalysis;
$('ask').onclick=()=>{stopAnalysis();analyze(false)};
$('frame').onclick=()=>{stopAnalysis();analyze(true)};
$('watch').onclick=()=>{const old=watching;stopAnalysis();if(old)return;watching=true;$('watch').textContent='Pause analysis';analyze(true)};
$('jobSearch').onclick=()=>{
 clearPlan();const value=$('query').value.trim();
 if(!value||value.length>240){status('Use 1–240 characters for search.');return}
 steps=[{action:'search',value}];draw();status('Review this Google search. Return with a listing to compare.');$('steps').scrollIntoView({block:'center'})
};
function clearDraft(){$('match').textContent='';$('draft').value='';$('draft').hidden=true}
for(const id of ['listing','salary','skills','jobTitle'])$(id).addEventListener('input',clearDraft);
$('sample').onclick=()=>{clearDraft();$('listing').value='Fictional example • Junior developer in Bengaluru. BCA 2027 graduates welcome. Python and SQL. Salary 5–6 LPA.'};
$('compare').onclick=()=>{
 clearDraft();try{
 const result=reviewJob($('listing').value,$('skills').value,$('salary').value);
 $('match').textContent=result.summary;
 $('draft').hidden=false;$('draft').value=prepareDraft('',$('jobTitle').value,result.matched);
 }catch(e){$('match').textContent=e.message}
};
$('resetJob').onclick=()=>{for(const id of ['listing','skills','jobTitle'])$(id).value='';clearDraft()};
