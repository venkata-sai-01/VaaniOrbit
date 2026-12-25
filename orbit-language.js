// Local nearest-neighbour intent model. Approximate matching is read-only.
const samples={
 'scroll down':['scroll down','go down','move down','page down','కిందికి వెళ్ళు','కిందికి వెళ్లు','క్రిందికి వెళ్ళు','కిందకు వెళ్ళు','కిందికి స్క్రోల్ చేయి','కిందకు స్క్రోల్ చేయండి','नीचे जाओ','नीचे स्क्रॉल करो','नीचे चलो','नीचे जाएं'],
 'scroll up':['scroll up','go up','move up','page up','పైకి వెళ్ళు','పైకి వెళ్లు','పైకి స్క్రోల్ చేయి','పైకి స్క్రోల్ చేయండి','ऊपर जाओ','ऊपर स्क्रॉल करो','ऊपर चलो','ऊपर जाएं'],
 'read headings':['read headings','read the headings','show headings','show page titles','శీర్షికలు చదువు','శీర్షికలు చూపించు','హెడింగ్స్ చదువు','शीर्षक पढ़ो','शीर्षक दिखाओ','हेडिंग पढ़ो'],
 'list controls':['list controls','show buttons','show all buttons','list buttons','బటన్లు చూపించు','బటన్లు చూపు','बटन दिखाओ','सारे बटन दिखाओ'],
 'stop':['stop','cancel','ఆపు','ఆపండి','రద్దు చేయి','रुको','रुक जाओ','बंद करो'],
 'click next':['click next','తదుపరి నొక్కు','నెక్స్ట్ నొక్కు','अगला दबाओ','नेक्स्ट पर क्लिक करो']
};
const clean=s=>s.normalize('NFC').toLowerCase().replace(/[.,!?।]/g,' ').trim().replace(/\s+/g,' ');
const exact=new Map();
const vectors=[];
function grams(s){
 const parts=new Set();
 for(let i=0;i<s.length-1;i++)parts.add(s.slice(i,i+2));
 return parts;
}
for(const [intent,list] of Object.entries(samples)){
 for(const phrase of list){
  exact.set(clean(phrase),intent);
  if(!['stop','click next'].includes(intent))vectors.push([intent,grams(clean(phrase))]);
 }
}
function infer(text){
 const s=clean(text).replace(/^(please|కృపయా|దయచేసి|कृपया) /,'');
 if(exact.has(s))return exact.get(s);
 if(s.length<7||s.length>60||/\b(no|not|never|don't|click|submit|pay|delete)\b|मत |नहीं|వద్దు/.test(s))return null;
 const input=grams(s),scores={};
 for(const [intent,v] of vectors){
  let n=0;
  for(const x of v)if(input.has(x))n++;
  scores[intent]=Math.max(scores[intent]||0,2*n/(input.size+v.size));
 }
 const [[best,a],[,b]]=Object.entries(scores).sort((x,y)=>y[1]-x[1]);
 return a>=.83&&a-b>=.18?best:null;
}

const learned=new Map();
function phraseKey(text){
 return el('lang').value+'|'+clean(text);
}
function interpret(text){
 return learned.get(phraseKey(text))||infer(text);
}
