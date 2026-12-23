'use strict';
if(document.documentElement.dataset.advanced==='on'){
  $('audioPanel').hidden=$('extras').hidden=false;
  let micStream,recorder,clock,sound,socket,peers=[],epoch=0,docEpoch=0;
  const headers={'X-VaaniOrbit':'reviewed'};
  async function send(path,body,json=false){
    const r=await fetch(path,{method:'POST',headers:json?{...headers,'Content-Type':'application/json'}:headers,body});
    if(!r.ok)throw Error(await r.text());
    return r
  }
  function release(){
    clearTimeout(clock);
    if(recorder?.state==='recording')recorder.stop();
    micStream?.getTracks().forEach(t=>t.stop());
    recorder=micStream=null;
    $('localMic').textContent='Whisper · 15s'
  }
  $('localMic').onclick=async()=>{
    if(recorder){release();return}
    const current=++epoch,lang=$('lang').value.split('-')[0];
    abortMic();clearPlan();
    try{
      const stream=await navigator.mediaDevices.getUserMedia({audio:true});
      if(current!==epoch){stream.getTracks().forEach(t=>t.stop());return}
      micStream=stream;
      const rec=recorder=new MediaRecorder(stream),chunks=[];
      rec.ondataavailable=e=>chunks.push(e.data);
      rec.onstop=async()=>{
        if(current!==epoch)return;
        release();status('Transcribing locally…');
        try{
          const {text}=await (await send('/voice/'+lang,new Blob(chunks))).json();
          if(current!==epoch)return;
          if(!text)return status('No voice detected.');
          $('command').value=text;preview()
        }catch(e){if(current===epoch)status(e.message)}
      };
      rec.start();clock=setTimeout(release,15000);
      $('localMic').textContent='Finish recording';status('Recording up to 15 seconds. Escape discards audio.')
    }catch(e){if(current===epoch){release();status(e.message)}}
  };
  function silence(){
    if(sound){sound.pause();URL.revokeObjectURL(sound.src);sound=null}
  }
  $('say').onclick=async()=>{
    if(recorder)return status('Finish recording first.');
    const current=++epoch;
    silence();
    try{
      const wav=await (await send('/speak',JSON.stringify({text:$('note').value}),true)).blob();
      if(current!==epoch)return;
      sound=new Audio(URL.createObjectURL(wav));sound.onended=silence;await sound.play()
    }catch(e){if(current===epoch)status(e.message)}
  };
  function resetMatch(){
    socket?.close();socket=null;$('progress').textContent=''
  }
  for(const id of ['skills','listing','salary'])$(id).addEventListener('input',resetMatch);
  $('cv').onchange=async()=>{
    const file=$('cv').files[0],ticket=++docEpoch;
    resetMatch();
    if(!file)return;
    $('skills').value='';
    try{
      if(file.size>5000000)throw Error('Choose a file under 5 MB.');
      const suffix=file.name.split('.').pop().toLowerCase();
      if(!['pdf','docx','txt'].includes(suffix))throw Error('Use PDF, DOCX or TXT.');
      const data=await (await send('/resume/'+suffix,file)).json();
      if(ticket!==docEpoch)return;
      $('skills').value=data.skills.join(', ');
      $('progress').textContent='Check the extracted skills before drafting.'
    }catch(e){if(ticket===docEpoch)$('progress').textContent=e.message}
  };
  $('graph').onclick=()=>{
    resetMatch();
    const ws=socket=new WebSocket('ws://'+location.host+'/events');
    ws.onopen=()=>{if(ws===socket)ws.send(JSON.stringify({type:'compare',skills:$('skills').value,
      listing:$('listing').value,minimum:$('salary').value}))};
    ws.onmessage=e=>{
      if(ws!==socket)return;
      const data=JSON.parse(e.data);
      $('progress').textContent=data.text||[data.reasons.join(' · ')||'Potential match. Verify eligibility.',
        'Matched skills • '+(data.matched.join(', ')||'none')].join('\n');
      if(data.type!=='progress')ws.close()
    };
    ws.onerror=()=>{if(ws===socket)$('progress').textContent='Connection failed. Retry the check.'}
  };
  window.endMirror=()=>{
    peers.forEach(p=>p.close());peers=[];
    $('monitor').srcObject=null;$('monitor').hidden=true;$('mirror').textContent='WebRTC monitor'
  };
  $('mirror').onclick=async()=>{
    if(peers.length)return window.endMirror();
    if(!capture)return status('Choose a screen first.');
    try{
      const [a,b]=peers=[new RTCPeerConnection({iceServers:[]}),new RTCPeerConnection({iceServers:[]})];
      for(const [from,to] of [[a,b],[b,a]]){
        const queue=[];
        from.onicecandidate=e=>{
          if(!e.candidate)return;
          if(to.remoteDescription)to.addIceCandidate(e.candidate).catch(()=>{});
          else queue.push(e.candidate)
        };
        to.addEventListener('signalingstatechange',()=>{
          if(to.remoteDescription)queue.splice(0).forEach(c=>to.addIceCandidate(c).catch(()=>{}))
        })
      }
      b.ontrack=e=>{if(peers.includes(b)){$('monitor').srcObject=e.streams[0];$('monitor').hidden=false}};
      a.addTrack(capture.getVideoTracks()[0],capture);
      await a.setLocalDescription(await a.createOffer());await b.setRemoteDescription(a.localDescription);
      await b.setLocalDescription(await b.createAnswer());await a.setRemoteDescription(b.localDescription);
      if(peers.includes(a))$('mirror').textContent='End monitor'
    }catch{window.endMirror();status('Local WebRTC unavailable.')}
  };
  $('resetJob').addEventListener('click',()=>{docEpoch++;$('cv').value='';resetMatch()});
  $('stop').addEventListener('click',()=>{epoch++;docEpoch++;release();silence();resetMatch()});
  for(const id of ['command','speak'])$(id).addEventListener(id==='command'?'input':'click',()=>{epoch++;release();silence()})
}
