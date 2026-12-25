// Coefficients from train_audio.py. Model estimates degradation, never authorizes actions.
const weights=[0.5439138098189832,3.294445258510685,2.7276171912145,-72.23264726839922];
function assess(samples){
 const levels=[];
 let clipped=0;
 if(samples.length<16000)throw Error('Insufficient samples');
 for(let i=0;i+512<=samples.length;i+=512){
  let total=0;
  for(let j=i;j<i+512;j++)total+=samples[j]*samples[j];
  levels.push(Math.sqrt(total/512));
 }
 for(const x of samples)if(Math.abs(x)>=.99)clipped++;
 levels.sort((a,b)=>a-b);
 function percentile(p){
  const pos=(levels.length-1)*p, a=Math.floor(pos);
  return levels[a]+(levels[a+1]-levels[a])*(pos-a);
 }
 const high=Math.log10(percentile(.9)+1e-6);
 const range=high-Math.log10(percentile(.1)+1e-6);
 const fraction=clipped/samples.length;
 const score=weights[0]+weights[1]*high+weights[2]*range+weights[3]*Math.sqrt(fraction);
 const message=high < -3?'Almost silent. Check mute and the selected input.':
  fraction>.001?'Clipping detected. Lower the input level or move back.':
  high < -1.85?'Low input. Speak closer to the microphone.':
  score<=0?'Possible background noise or distortion. Try a quieter room and pause between words.':
  'Signal looks usable. Check commands with Test my voice.';
 return {message,summary:'Speech level '+Math.round(20*high)+' dBFS · Level range '+Math.round(20*range)+' dB · Clipped '+(fraction*100).toFixed(2)+'%'};
}
