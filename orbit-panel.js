function parseCommand(text){
 const key=text.trim().toLowerCase().replace(/[.।!?]+$/,'').replace(/\s+/g,' ');
 const cmd=interpret(text)||key;
 if(['stop','read headings','list controls','scroll up','scroll down'].includes(cmd))return {cmd};
 if(/^highlight .{1,80}$/.test(cmd))return {cmd,label:cmd.slice(10)};
 const match=cmd.match(/^(?:click |find (.{1,50}?) using )(.+)$/);
 if(match){
  const labels=match[2].split(' or ');
  if(labels.every(s=>['next','previous','view','more','show more','details','expand'].includes(s)))
   return {cmd,goal:match[1],labels};
 }
 throw Error('Try a sample command or highlight followed by an exact control label.');
}

// Runs in the isolated extension world of one reviewed document.
async function operate(action,url){
 globalThis.orbitAbort?.abort();
 if(!action)return;
 const ctl=globalThis.orbitAbort=new AbortController();
 const {signal}=ctl;
 for(const event of ['keydown','pointerdown','wheel','visibilitychange','pagehide'])
  window.addEventListener(event,()=>ctl.abort(),{signal,capture:true});
 const safe=()=>!signal.aborted&&!document.hidden&&location.href===url;
 const norm=s=>(s||'').trim().replace(/\s+/g,' ').toLowerCase();
 const visible=e=>e.getClientRects().length&&getComputedStyle(e).visibility==='visible'&&e.checkVisibility({checkOpacity:true});
 const controls=()=>Array.from(document.querySelectorAll('button,a[href],[role=button]')).filter(visible);
 const label=e=>norm(e.getAttribute('aria-label')||e.innerText);
 const labelsForClick=!!action.labels;
 const mark=e=>{
  e.scrollIntoView({block:'center',behavior:'instant'});
  const a=e.animate([{outline:'4px solid #00af91'},{outline:'4px solid #00af91'}],1800);
  if(labelsForClick) signal.addEventListener("abort",()=>a.cancel(),{once:true});
 };
 const pause=ms=>new Promise(resolve=>setTimeout(resolve,ms));
 try{
  if(!safe())return 'Page changed. Preview again.';
  const {cmd,goal,labels}=action;
  if(cmd.startsWith('scroll ')){
   window.scrollBy({top:innerHeight*(cmd==='scroll up'?-.8:.8),behavior:'instant'});
   return 'Scroll position '+Math.round(scrollY)+' px';
  }
  if(cmd==='read headings'||cmd==='list controls'){
   const nodes=cmd==='list controls'?controls():Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6')).filter(visible);
   return nodes.map(e=>(e.getAttribute('aria-label')||e.innerText||'').trim()).filter(Boolean).slice(0,16).join(' • ').slice(0,800)||'No visible matches.';
  }
  const matches=()=>controls().filter(e=>(labels||[action.label]).includes(label(e)));
  const reached=()=>goal&&norm(document.body.innerText).includes(goal);
  for(let i=0;i<6;i++){
   if(!safe())return 'Stopped.';
   if(reached())return 'Found text after '+i+' clicks.';
   let list=matches();
   // Retry observation only. Never replay a click after an uncertain outcome.
   for(let retry=0;!list.length&&retry<12&&safe();retry++){
    await pause(150);
    list=matches();
   }
   if(!safe())return 'Stopped.';
   if(reached())return 'Found text after '+i+' clicks.';
   if(list.length!==1)return list.length?'More than one target. Choose manually.':'No matching control.';
   const e=list[0],name=label(e);
   mark(e);
   if(!labels)return 'Highlighted '+name;
   const blocked=()=>!(e instanceof HTMLButtonElement)||e.form||e.closest('form,a,dialog,[role=dialog],[inert],[aria-disabled=true]')||e.disabled||norm(e.innerText)!==name;
   if(blocked())return 'Form or restricted control. Continue manually.';
   const before=document.body.innerText;
   await pause(1100);
   const box=e.getBoundingClientRect(),again=matches();
   if(!safe()||blocked()||again.length!==1||again[0]!==e||label(e)!==name||before!==document.body.innerText||
    !e.contains(document.elementFromPoint(box.x+box.width/2,box.y+box.height/2)))return 'Stopped. Check the page again.';
   e.click();
   if(!goal)return 'Clicked '+name+'. Verify the result.';
   for(let j=0;j<15&&safe()&&before===document.body.innerText;j++)await pause(100);
   if(!safe()||before===document.body.innerText)return 'Stopped. No verified progress.';
  }
  return reached()?'Found text after 6 clicks.':'Stopped at six clicks.';
 }finally{ctl.abort()}
}
let generation=0, ready, running, speech, active;
const tell=s=>el('feedback').textContent=s;
const inject=(target,func,...args)=>chrome.scripting.executeScript({target,func,args});
function stop(){
 endWatch();
 generation++;
 if(speech){speech.abort();speech=null}
 if(running)inject(running,operate,null,null).catch(()=>{});
 ready=running=null;
 el('proposal').hidden=true;
 el('talk').textContent='● Speak';
 clear();
 tell('Stopped. Completed actions remain in place.');
}
function changed(){
 resetTrial();
 stop();
 for(const id of ['name','phone','email','role','skills','draft','command'])el(id).value='';
 el('report').textContent='';
 tell('Page changed. Click VaaniOrbit on the new page.');
}
chrome.tabs.query({active:true,currentWindow:true}).then(([t])=>active=t?.id);
chrome.tabs.onActivated.addListener(({tabId})=>{active=tabId;changed()});
chrome.tabs.onUpdated.addListener((id,info,tab)=>{
 if((id===active||tab.active)&&(info.status==='loading'||info.url))changed();
});
el('stop').onclick=stop;
document.addEventListener('keydown',e=>{if(e.key==='Escape')stop()});
el('command').oninput=()=>{stop();tell('Preview when ready.')};
el('command').onkeydown=e=>{if(e.key==='Enter')preview()};
async function preview(){
 stop();
 const g=generation;
 try{
  const action=parseCommand(value('command'));
  if(action.cmd==='stop')return;
  const tab=await tabNow();
  const [doc]=await inject({tabId:tab.id},()=>location.href);
  if(g!==generation)return;
  if(!doc.documentId||doc.result!==tab.url)throw Error();
  ready={action,target:{tabId:tab.id,documentIds:[doc.documentId]},url:tab.url};
  el('plan').textContent=new URL(tab.url).host+' • '+action.cmd+(action.goal?' • up to six clicks':'');
  el('proposal').hidden=false;
  tell('Review this command before running.');
 }catch(e){if(g===generation)tell(e.message.startsWith('Try')?e.message:'Click the VaaniOrbit icon on a regular HTTPS tab first.')}
}
el('preview').onclick=preview;
el('examples').onclick=e=>{
 if(e.target.tagName==='BUTTON'){el('command').value=e.target.textContent;preview()}
};
el('execute').onclick=async()=>{
 if(!ready)return;
 const {target,action,url}=ready,g=generation;
 ready=null;el('proposal').hidden=true;
 tell('Working… Press Stop to cancel.');
 try{
  const tab=await tabNow();
  if(g!==generation)return;
  if(tab.id!==target.tabId||tab.url!==url)throw Error();
  running=target;
  const [res]=await inject(target,operate,action,url);
  if(g===generation)tell(res.result||'Check the page and preview again.');
 }catch{if(g===generation)tell('Page unavailable. Preview again.')}
 finally{if(g===generation)running=null}
};
el('talk').onclick=()=>{
 stop();
 const g=generation;
 try{
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  speech=new SR();
  speech.maxAlternatives=4;
  speech.lang=el('lang').value;
  speech.onresult=e=>{
   if(g!==generation)return;
   const choices=Array.from(e.results[0],x=>x.transcript);
   const first=choices[0];
   // Alternate transcripts may only suggest a read or scroll command.
   const candidate=choices.find(t=>['scroll down','scroll up','read headings','list controls'].includes(interpret(t)));
   el('command').value=interpret(first)||/^(click|highlight|find) /i.test(first)?first:(candidate||first);
   preview();
  };
  speech.onerror=()=>{if(g===generation)tell('Check microphone access and connectivity, or type instead.')};
  speech.onend=()=>{if(g===generation){speech=null;el('talk').textContent='● Speak';if(el('feedback').textContent==='Listening…')tell('No speech detected.')}};
  speech.start();tell('Listening…');el('talk').textContent='Listening';
 }catch{tell('Voice unavailable. Type a command.')}
};
el('learn').onclick=()=>{
 const phrase=value('command');
 stop();
 if(clean(phrase).length<3||phrase.length>70||infer(phrase)||/^(click|highlight|find) /i.test(phrase)){
  tell('Use a short, unrecognized phrase. Built-in commands stay unchanged.');
  return;
 }
 const intent=el('meaning').value;
 if(!['read headings','list controls','scroll up','scroll down'].includes(intent))return;
 learned.set(phraseKey(phrase),intent);
 tell('Remembered for this language. Preview before running.');
};
el('forget').onclick=()=>{
 stop();learned.clear();tell('Forgot all taught phrases.');
};
