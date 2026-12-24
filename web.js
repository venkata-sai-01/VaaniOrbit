'use strict';
const $=id=>document.getElementById(id), all=s=>document.querySelectorAll(s);
let steps=[],cursor=0,timer,paused=false,running=false,rec=null,stream,tick,reminder,last='',level=0;
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d');
function orb(t){
  ctx.clearRect(0,0,580,580);
  ctx.save();ctx.translate(290,290);
  const R=207+8*Math.sin(t/670)+level*18;
  ctx.beginPath();ctx.arc(0,0,R,0,Math.PI*2);ctx.clip();
  const sky=ctx.createLinearGradient(0,-210,30,220);
  ['#f9feff','#b7ecff','#5bb6ff','#164dee','#0b1742'].forEach((c,i)=>sky.addColorStop(i/4,c));
  ctx.fillStyle=sky;ctx.fillRect(-250,-250,500,500);
  for(let j=0;j<60;j++){
    ctx.beginPath();
    for(let x=-225;x<=225;x+=5){
      let y=-64+j*3+Math.sin(x/84+t/1350+j/30)*50+Math.sin(x/53-j/26-t/1200)*31;
      ctx.lineTo(x,y)
    }
    ctx.strokeStyle='rgba(255,255,255,'+(.13+.22*Math.sin(j/8)**2)+')';ctx.lineWidth=2;ctx.stroke()
  }
  const glow=ctx.createRadialGradient(-48,-130,4,-30,-50,268);
  glow.addColorStop(0,'#ffffffb0');glow.addColorStop(.63,'#ffffff00');glow.addColorStop(1,'#000a45aa');
  ctx.fillStyle=glow;ctx.fillRect(-250,-250,500,500);ctx.restore();
  level*=.94;
  if(!matchMedia('(prefers-reduced-motion: reduce)').matches)requestAnimationFrame(orb)
}
orb(0);
function tell(msg){$('state').textContent=msg}
function speak(text){
  if(!window.speechSynthesis)return tell('Speech output unavailable.');
  speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang=$('language').value;speechSynthesis.speak(u)
}
function tab(id){
  all('aside section').forEach(x=>x.hidden=x.id!==id);
  all('[data-tab]').forEach(b=>b.classList.toggle('active',b.dataset.tab===id))
}
all('[data-tab]').forEach(b=>b.onclick=()=>tab(b.dataset.tab));
function endScreen(){
  clearInterval(tick);stream?.getTracks().forEach(t=>t.stop());stream=null;
  $('stream').srcObject=null;$('mark').hidden=true;$('share').textContent='Choose a screen or window'
}
function cancel(){
  tracking=false;
  clearTimeout(timer);running=paused=false;steps=[];cursor=0;$('plan').hidden=true;
  $('pause').disabled=true;$('pause').textContent='Ⅱ Pause';$('run').disabled=false;
  $('title').textContent='What’s on your mind?'
}
let stopId=0;
function stop(){
  unpair();stopId++;cancel();endScreen();clearTimeout(reminder);window.speechSynthesis?.cancel();
  const old=rec;rec=null;old?.abort();$('mic').classList.remove('live');tell('Stopped. Pending actions and reminders cleared.')
}
$('halt').onclick=stop;
addEventListener('keydown',e=>{if(e.key==='Escape')stop()});
addEventListener('pagehide',stop);
$('clear').onclick=()=>{
  stop();last='';$('log').replaceChildren();
  for(const id of ['cmd','listing','skills','note','resume','at'])$(id).value='';
  $('result').textContent='';$('minimum').value='4.5';tab('jobs');tell('Workspace cleared.')
};
function record(label){
  const li=document.createElement('li');li.textContent=new Date().toLocaleTimeString()+' · '+label;
  $('log').prepend(li);if($('log').children.length>30)$('log').lastChild.remove()
}
function sample(){
  $('listing').value='Fictional listing · Junior developer in Bengaluru. BCA 2027 graduates welcome. Python and SQL. Salary 5–6 LPA.';
  $('skills').value='Python, SQL, Rust';$('minimum').value='4.5';$('result').textContent='';tab('jobs')
}
$('sample').onclick=()=>{cancel();sample();tell('Example loaded. Review the fictional listing and skills.')};
for(const id of ['listing','skills','minimum','cmd'])$(id).oninput=()=>{
  cancel();if(id!=='cmd')$('result').textContent='';tell('Preview your changes to continue.')
};
$('resume').onchange=async()=>{
  const file=$('resume').files[0];if(!file)return;
  cancel();$('skills').value='';$('result').textContent='';
  if(file.size>500000||!file.name.toLowerCase().endsWith('.txt'))return tell('Choose a TXT file under 500 KB.');
  const text=await file.text();if(!text.trim())return tell('The text file is empty.');if(file!==$('resume').files[0])return;
  $('skills').value=reviewJob(text||' ','Python, SQL, Java, JavaScript, React, Git, HTML, CSS, C++, AWS, MySQL, Excel, Rust, Django, Flask, Kotlin',0).matched.join(', ');
  tell('Verify the extracted keywords before drafting.')
};
function parse(raw){
  if(!raw.trim()||raw.length>400)throw Error('Enter a shorter task or pick an example.');
  const parts=raw.trim().split(/\s+(?:then|తర్వాత|फिर)\s+/i);
  if(parts.length>5)throw Error('Use up to five steps.');
  return parts.map(s=>{
    const key=s.trim().toLowerCase();
    if(/^(compare( this)? job|check job|compare|ఉద్యోగం పోల్చు|नौकरी की तुलना करो)$/.test(key))return ['Compare listing'];
    if(/^(draft application|draft|prepare my application|దరఖాస్తు తయారు చేయి|आवेदन तैयार करो)$/.test(key))return ['Draft application'];
    if(/^(read note|read aloud|చదువు|पढ़ो)$/.test(key))return ['Read document'];
    const note=s.match(/^(?:note|గమనిక|नोट)\s+(.+)/i);
    if(note)return ['Add note',note[1]];
    const find=s.match(/^(?:open (?:chrome|edge)[, ]*(?:and )?)?(?:search(?: for)?|find|వెతుకు|खोजो)\s+(.+)/i);
    if(find)return ['Web search',find[1].replace(/[, ]+(?:compare|and prepare).*$/i,'')];
    if(infer(key)==='read')return ['Read document'];
    throw Error('Try “note Call tomorrow” or “compare this job”. Install desktop for app control.')
  })
}
function draw(){
  $('steps').replaceChildren();
  steps.forEach(([action,arg],i)=>{
    const li=document.createElement('li');li.textContent=(i<cursor?'✓ ':'')+action+(arg?' · '+arg:'');$('steps').append(li)
  });
  $('plan').hidden=false
}
function preview(raw){
  cancel();$('cmd').value=raw;
  try{
    steps=parse(raw);
    if(steps.some(([a])=>a==='Web search')&&steps.length>1)throw Error('Review searches one at a time.');
    if(steps.some(([a])=>a.includes('listing')||a.includes('application')))tab('jobs');
    draw();$('title').textContent='Review your plan';tell('Check the steps before running.');$('run').textContent='Run plan';
    if(innerWidth<=900)$('plan').scrollIntoView({block:'center'})
  }catch(e){cancel();tell(e.message)}
}
$('dock').onsubmit=e=>{e.preventDefault();preview($('cmd').value.trim())};
all('[data-cmd]').forEach(b=>b.onclick=()=>preview(b.dataset.cmd));
$('compare').onclick=()=>preview('Compare this job then draft application');
function next(){
  if(!running||paused)return;
  const [action,arg]=steps[cursor];
  try{
    if(action==='Web search'){
      window.open('https://www.google.com/search?q='+encodeURIComponent(arg),'_blank','noopener,noreferrer')
    }else if(action==='Add note'){
      tab('notes');$('note').value+=($('note').value?'\n':'')+arg
    }else if(action==='Read document'){
      tab('notes');if(!$('note').value)throw Error('Add a note before reading.');speak($('note').value)
    }else{
      tab('jobs');
      if(!$('minimum').value||!$('minimum').checkValidity())throw Error('Check your salary threshold.');
      const info=reviewJob($('listing').value,$('skills').value,$('minimum').value);
      $('result').textContent=info.summary;
      if(action==='Draft application'){
        if(!info.candidate)throw Error('Review the listing. No new draft was created.');
        if($('note').value.trim())throw Error('Save and clear your current document before drafting.');
        $('note').value=prepareDraft('','the advertised position',info.matched);tab('notes')
      }
    }
    cursor++;draw();record(action);notifyPeer(cursor===steps.length?"Completed":"In progress");level=1;
    if(cursor<steps.length){
      tell('Step '+cursor+' of '+steps.length+' complete.');timer=setTimeout(next,2300)
    }else{
      last=$('cmd').value;running=false;$('pause').disabled=true;$('run').disabled=true;
      $('title').textContent='Ready for review';
      const msg=action==='Draft application'?'Draft prepared. Nothing has been submitted.':action==='Web search'?'Search requested. Check the new tab.':'Plan completed.';
      tell(msg);if($('feedback').checked&&action!=='Read document')speak(msg)
    }
  }catch(e){cancel();tell(e.message)}
}
$('run').onclick=()=>{
  if(!steps.length||running)return;
  running=true;$('run').disabled=true;$('pause').disabled=false;$('title').textContent='Working on it…';next()
};
$('pause').onclick=()=>{
  if(!running)return;
  paused=!paused;notifyPeer(paused?"Paused":"In progress");clearTimeout(timer);$('pause').textContent=paused?'▶ Resume':'Ⅱ Pause';
  if(paused)tell('Paused before the next step.');else next()
};
$('repeat').onclick=()=>last?preview(last):tell('Run a plan first.');
$('remind').onclick=()=>{
  if(!$('at').value||!$('cmd').value)return tell('Enter a time and command first.');
  const when=new Date();when.setHours(...$('at').value.split(':').map(Number),0,0);
  if(when<=new Date())when.setDate(when.getDate()+1);
  const raw=$('cmd').value;clearTimeout(reminder);
  reminder=setTimeout(()=>{tell('Reminder · '+raw);if($('feedback').checked)speak('Reminder '+raw)},when-Date.now());
  tell('Reminder set for '+when.toLocaleString()+'. Keep this tab open.')
};
$('save').onclick=()=>{
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([$('note').value],{type:'text/plain'}));
  a.download='VaaniOrbit-note.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)
};
$('read').onclick=()=>speak($('note').value);
$('share').onclick=async()=>{
  if(stream)return endScreen();
  const ticket=++stopId;
  try{
    const s=await navigator.mediaDevices.getDisplayMedia({video:true,audio:false});
    if(ticket!==stopId){s.getTracks().forEach(t=>t.stop());return}
    stream=s;$('stream').srcObject=s;s.getVideoTracks()[0].onended=endScreen;$('share').textContent='End sharing';
    const probe=document.createElement('canvas');probe.width=32;probe.height=18;
    const g=probe.getContext('2d',{willReadFrequently:true});let prev='';
    tick=setInterval(()=>{
      if($('stream').readyState<2)return;
      g.drawImage($('stream'),0,0,32,18);
      const now=probe.toDataURL();$('frames').textContent=(now===prev?'Steady':'Screen changed')+' · Tap to mark a detail.';prev=now
    },1000)
  }catch{tell('Screen sharing cancelled or unsupported. Try a desktop browser.')}
};
$('stream').onclick=e=>{
  if(!stream)return;
  $('mark').hidden=false;$('mark').style.left=e.offsetX+'px';$('mark').style.top=e.offsetY+'px'
};
function transcript(text){
  let line=text.trim().replace(/[.।!?]$/,'');
  if(/^(stop|cancel|ఆపు|ఆపండి|రద్దు|रुको|रुकिए|रोकें|बंद करो)$/i.test(line))return stop();
  const wake=$('wake').value.trim().toLowerCase();
  if(wake&&!line.toLowerCase().startsWith(wake+' ')&&!line.toLowerCase().startsWith(wake+','))return;
  if(wake)line=line.slice(wake.length).replace(/^[ ,]+/,'');
  preview(line)
}
$('mic').onclick=()=>{
  if(rec){rec.stop();return}
  const API=window.SpeechRecognition||window.webkitSpeechRecognition;
  if(!API)return tell('Speech unavailable. Use the keyboard or device dictation.');
  const r=rec=new API();r.lang=$('language').value;r.continuous=$('continuous').checked;r.interimResults=true;
  r.onresult=e=>{
    if(rec!==r)return;level=1;
    for(let i=e.resultIndex;i<e.results.length;i++){
      const part=e.results[i];const spoken=part[0].transcript.trim();
      if(/^(stop|cancel|ఆపు|ఆపండి|రద్దు|रुको|रुकिए|रोकें|बंद करो)[.!?।]?$/i.test(spoken)){stop();return}
      if(part.isFinal)transcript(spoken);else tell(spoken)
    }
  };
  r.onerror=()=>{if(rec===r)tell('Check microphone permission or type instead.')};
  r.onend=()=>{if(rec===r){rec=null;$('mic').classList.remove('live');if($('state').textContent==='Listening…')tell('Microphone off.')}};
  try{r.start();$('mic').classList.add('live');tell('Listening…')}catch{rec=null;tell('Microphone unavailable.')}
};
$('options').onclick=()=>$('settings').showModal();
$('movie').onclick=()=>{$('demo').showModal();$('film').play().catch(()=>tell('Use the video controls to play the demo.'))};
$('demo').onclose=()=>$('film').pause();
all('.close').forEach(b=>b.onclick=()=>b.closest('dialog').close());
const prefs=['wake','language','feedback','continuous'];
function storePrefs(){
  try{
    if(!$('remember').checked)return localStorage.removeItem('orbit-prefs');
    localStorage.setItem('orbit-prefs',JSON.stringify(prefs.map(id=>$(id).type==='checkbox'?$(id).checked:$(id).value)))
  }catch{tell('Browser storage unavailable.')}
}
try{
  const saved=JSON.parse(localStorage.getItem('orbit-prefs'));
  if(Array.isArray(saved)){$('remember').checked=true;prefs.forEach((id,i)=>$(id)[$(id).type==='checkbox'?'checked':'value']=saved[i])}
}catch{}
$('settings').onclose=storePrefs;$('language').onchange=storePrefs;

// Pairing transports suggestions and coarse status only. Never run a received command.
let peer,channel,side,pending='',tracking=false;
$('pair').onclick=()=>$('devices').showModal();
function unpair(){
  const old=peer;peer=null;channel=null;side=null;pending='';tracking=false;
  old?.close();
  $('relay').hidden=$('inspect').hidden=true;
  $('pair').textContent='Pair';$('remote').textContent='';
  $('outgoing').value=$('incoming').value='';$('connection').textContent='Disconnected'
}
function notifyPeer(status){
  if(side==='pc'&&tracking&&channel?.readyState==='open')channel.send(status);
  if(status==='Completed')tracking=false
}
function bindChannel(c,p){
  if(peer!==p||c.label!=='orbit'||channel){c.close();return}
  channel=c;
  c.onopen=()=>{
    if(p!==peer)return;
    $('connection').textContent='Connected';$('pair').textContent='Linked';
    $('incoming').value=$('outgoing').value='';
    $('relay').hidden=side!=='phone';$('remote').textContent='Device connected'
  };
  c.onclose=()=>{if(p===peer)unpair()};
  c.onmessage=e=>{
    if(peer!==p||typeof e.data!=='string'||e.data.length>400)return;
    if(side==='phone'){
      if(['In progress','Completed','Paused','Under review'].includes(e.data))$('remote').textContent='PC · '+e.data
    }else if(!pending&&e.data.trim()){
      pending=e.data.trim();$('remote').textContent='From phone · '+pending;$('inspect').hidden=false
    }
  }
}
$('inspect').onclick=()=>{
  if(!pending||running)return tell('Finish or stop the current plan first.');
  preview(pending);pending='';$('inspect').hidden=true;
  tracking=steps.length>0;notifyPeer('Under review');$('remote').textContent='Review the proposed steps here.'
};
$('relay').onclick=()=>{
  const text=$('cmd').value.trim();
  if(side==='phone'&&channel?.readyState==='open'&&text&&text.length<=400){
    channel.send(text);$('remote').textContent='Sent for review. No action authorized.'
  }
};
function startPeer(role){
  unpair();side=role;
  const p=peer=new RTCPeerConnection({iceServers:[]});
  p.onconnectionstatechange=()=>{if(p===peer&&['failed','closed','disconnected'].includes(p.connectionState))unpair()};
  p.onicegatheringstatechange=()=>{
    if(p===peer&&p.iceGatheringState==='complete'){
      $('outgoing').value=btoa(JSON.stringify(p.localDescription));
      $('connection').textContent='Code ready. Share only with your own device.'
    }
  };
  $('connection').textContent='Preparing code…';
  if(role==='pc')bindChannel(p.createDataChannel('orbit'),p);
  else p.ondatachannel=e=>bindChannel(e.channel,p);
  return p
}
async function pairStep(step){
  try{
    if(step==='offer'){
      const p=startPeer('pc');await p.setLocalDescription(await p.createOffer());return
    }
    const data=JSON.parse(atob($('incoming').value.trim()));
    if(data.type!==(step==='answer'?'offer':'answer')||typeof data.sdp!=='string'||/^m=(audio|video)/m.test(data.sdp))throw Error();
    if(step==='answer'){
      const p=startPeer('phone');await p.setRemoteDescription(data);await p.setLocalDescription(await p.createAnswer())
    }else{
      if(side!=='pc'||!peer)throw Error();
      await peer.setRemoteDescription(data)
    }
  }catch{unpair();$('connection').textContent='Could not pair. Check the codes and start again on the PC.'}
}
for(const id of ['offer','answer','connect'])$(id).onclick=()=>pairStep(id);
$('copyCode').onclick=async()=>{
  try{await navigator.clipboard.writeText($('outgoing').value);$('connection').textContent='Code copied.'}
  catch{$('outgoing').select();$('connection').textContent='Copy the selected code.'}
};
$('disconnect').onclick=unpair;

$('laptop').onclick=()=>{
  $('laptopGuide').showModal();
  $('desktopMovie').play().catch(()=>tell('Press play to view the desktop recording.'))
};
$('laptopGuide').onclose=()=>$('desktopMovie').pause();

const phrases=['Point help then click next','సహాయం చూపించు తర్వాత తదుపరి క్లిక్ చేయి','मदद दिखाओ फिर अगला पर क्लिक करो'];
const languages=all('#phrases button');
function exampleAt(index){
  languages.forEach((button,i)=>button.setAttribute('aria-pressed',String(i===index)));
  $('example').textContent=phrases[index];
}
languages.forEach((button,i)=>button.onclick=()=>exampleAt(i));
exampleAt(0);
