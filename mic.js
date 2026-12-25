const byId=id=>document.getElementById(id);
const result=byId('result'), meter=document.querySelector('progress');
let current;
function finish(session){
 clearInterval(session.clock);
 clearTimeout(session.timer);
 session.stream?.getTracks().forEach(track=>track.stop());
 if(current===session){
  current=null;
  byId('begin').disabled=false;
  byId('stop').disabled=true;
 }
}
function cancel(){
 if(!current)return;
 result.textContent='Cancelled';
 meter.value=0;
 finish(current);
}
byId('stop').onclick=cancel;
window.addEventListener('pagehide',cancel);
document.addEventListener('visibilitychange',()=>{if(document.hidden)cancel()});
byId('begin').onclick=async()=>{
 if(current)return;
 const session=current={};
 byId('begin').disabled=true;
 byId('stop').disabled=false;
 byId('metrics').textContent='';
 result.textContent='Allow microphone access to begin.';
 meter.value=0;
 try{
  session.stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1}});
  if(session!==current)return;
  const recorder=new MediaRecorder(session.stream);
  const data=await new Promise((resolve,reject)=>{
   recorder.ondataavailable=e=>resolve(e.data);
   recorder.onerror=reject;
   recorder.start();
   const start=performance.now();
   result.textContent='Speak now…';
   session.clock=setInterval(()=>meter.value=(performance.now()-start)/1000,100);
   session.timer=setTimeout(()=>{if(recorder.state==='recording')recorder.stop()},6000);
  });
  if(session!==current)return;
  session.stream.getTracks().forEach(track=>track.stop());
  const audio=await new OfflineAudioContext(1,16000,16000).decodeAudioData(await data.arrayBuffer());
  if(session!==current)return;
  const report=assess(audio.getChannelData(0));
  meter.value=6;
  result.textContent=report.message;
  byId('metrics').textContent=report.summary;
 }catch(err){
  if(session===current)result.textContent=err.name==='NotAllowedError'?'Microphone blocked. Check site permissions.':'Could not measure audio. Check your microphone and retry.';
 }finally{finish(session)}
};
