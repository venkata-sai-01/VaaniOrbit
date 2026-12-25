// Poll the approved document only while the panel is open. Keep no history.
let watchId=0;
function endWatch(message=''){
 watchId++;
 el('watch').textContent='Watch page';
 el('live').textContent=message;
}
function snapshot(url){
 if(document.hidden||location.href!==url)return null;
 const visible=e=>e.checkVisibility({checkOpacity:true})&&e.getClientRects().length;
 const headings=Array.from(document.querySelectorAll('h1,h2,h3')).filter(visible).slice(0,4).map(e=>e.innerText.slice(0,64));
 const buttons=Array.from(document.querySelectorAll('button,[role=button]')).filter(visible);
 const next=buttons.filter(e=>!e.disabled&&!e.closest('form')&&/^(next|view|details|more)$/i.test(e.innerText.trim()));
 const status=Array.from(document.querySelectorAll('[role=alert],[role=status]')).find(visible);
 return [headings.join(' / ')||document.title.slice(0,80),buttons.length+' buttons',
  status?'Page notice • '+status.innerText.slice(0,120):next.length===1?'Available • '+next[0].innerText:'Choose a control manually'].join(' · ');
}
el('watch').onclick=async()=>{
 if(el('watch').textContent!=='Watch page'){endWatch();return}
 stop();
 const id=++watchId;
 el('watch').textContent='End watch';
 try{
  const tab=await tabNow();
  const [doc]=await inject({tabId:tab.id},()=>location.href);
  if(!doc.documentId||doc.result!==tab.url)throw Error();
  const target={tabId:tab.id,documentIds:[doc.documentId]};
  while(id===watchId){
   const [r]=await inject(target,snapshot,tab.url);
   if(id!==watchId)return;
   if(!r?.result)throw Error();
   if(el('live').textContent!==r.result)el('live').textContent=r.result;
   await new Promise(resolve=>setTimeout(resolve,900));
  }
 }catch{if(id===watchId)endWatch('Watch ended. Click the toolbar icon on the page again.')}
};

// A separate, action-free path for testing the top speech transcript on real hardware.
let trial=0,hits=0;
const prompts={
 'te-IN':['కిందికి వెళ్లు','పైకి వెళ్లు','శీర్షికలు చదువు','బటన్లు చూపించు','ఆపు'],
 'hi-IN':['नीचे जाओ','ऊपर जाओ','शीर्षक पढ़ो','बटन दिखाओ','रुको'],
 'en-IN':['scroll down','scroll up','read headings','list controls','stop']
};
function resetTrial(){
 trial=hits=0;
 el('score').textContent='Say “'+prompts[el('lang').value][0]+'”';
}
el('lang').onchange=()=>{stop();resetTrial()};
resetTrial();
el('trial').onclick=()=>{
 stop();
 const g=generation,phrases=prompts[el('lang').value];
 if(trial===phrases.length){resetTrial();return}
 const target=phrases[trial];
 try{
  const SR=window.SpeechRecognition||window.webkitSpeechRecognition;
  speech=new SR();
  speech.lang=el('lang').value;
  el('score').textContent='Listening for “'+target+'”';
  speech.onresult=e=>{
   if(g!==generation)return;
   const heard=e.results[0][0].transcript;
   if(interpret(heard)===infer(target))hits++;
   trial++;
   el('score').textContent='Heard “'+heard+'” · '+hits+'/'+trial+' intents matched. '+
    (phrases[trial]?'Next say “'+phrases[trial]+'”':'Finished. Press again to reset.');
  };
  speech.onerror=()=>{if(g===generation)el('score').textContent='Check mic and retry “'+target+'”'};
  speech.onend=()=>{if(g===generation)speech=null};
  speech.start();
  tell('Practice only. No page actions.');
 }catch{el('score').textContent='Voice unavailable.'}
};
