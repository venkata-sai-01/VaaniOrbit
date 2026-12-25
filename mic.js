document.querySelector('button').onclick=async()=>{
 const out=document.querySelector('[role=status]');
 try{
  const stream=await navigator.mediaDevices.getUserMedia({audio:true});
  stream.getTracks().forEach(t=>t.stop());
  out.textContent='Ready. Return to your page and click VaaniOrbit.';
 }catch{out.textContent='Check microphone permissions or use typed commands.'}
};
