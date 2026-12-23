"""Rebuild the small offline classifier with Python and scikit-learn."""
import json
from pathlib import Path
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.neural_network import MLPClassifier

labels = {
    'calculator': 'calculator|maths|calculate|math|arithmetic|calculations|calc|numbers|कैलकुलेटर|క్యాలిక్యులేటర్',
    'editor': 'editor|notepad|textedit|text editor|writing app|write|draft|typing|नोटपैड|నోట్‌ప్యాడ్',
    'files': 'files|folders|file manager|explorer|finder|documents|directories|folder|फ़ाइलें|ఫైల్స్',
    'read': 'read aloud|read|read back|narrate|speak|recite|dictation playback|playback|पढ़ो|చదువు',
    'reject': 'delete|remove|send|pay|password|transfer|run|terminal|shell|buy|purchase|download|install|disable|format|close|erase|stop|cancel|never|not'
}
prefixes = ['', 'open ','please show ','start ','i want ','bring up ','can you launch ','help with ']
samples = [(p+w,k) for k,v in labels.items() for w in v.split('|') for p in prefixes]
vectorizer = CountVectorizer(binary=True, tokenizer=str.split, token_pattern=None)
X = vectorizer.fit_transform([x for x,y in samples])
net = MLPClassifier(hidden_layer_sizes=(20,), solver='lbfgs',random_state=17,max_iter=500)
net.fit(X,[y for x,y in samples])
data=dict(vocab=vectorizer.get_feature_names_out().tolist(), classes=net.classes_.tolist(),
          weights=[m.round(6).tolist() for m in net.coefs_], biases=[b.round(6).tolist() for b in net.intercepts_])
Path('model.js').write_text('const model='+json.dumps(data,separators=(',',':'))+';\n'+"""
function infer(text) {
  const tokens=new Set(text.toLowerCase().replace(/[.,!?।]/g,' ').trim().split(/\\s+/));
  if([...tokens].some(t=>'delete remove send pay password transfer run terminal shell buy purchase download install disable format close erase stop cancel never not dont'.split(' ').includes(t)))return null;
  const groups=['calculator maths calculate math arithmetic calculations calc numbers कैलकुलेटर క్యాలిక్యులేటర్','editor notepad textedit writing write draft typing नोटपैड నోట్‌ప్యాడ్','files folders file explorer finder documents directories folder फ़ाइलें ఫైల్స్','read narrate speak recite playback पढ़ो చదువు'];
  if(groups.filter(g=>g.split(' ').some(t=>tokens.has(t))).length!==1)return null;
  let x=model.vocab.map(word=>Number(tokens.has(word)));
  if(!x.some(Boolean))return null;
  for(let layer=0;layer<2;layer++){
    x=model.biases[layer].map((bias,j)=>{
      const z=x.reduce((sum,v,i)=>sum+v*model.weights[layer][i][j],bias);
      return layer?z:Math.max(0,z);
    });
  }
  const peak=Math.max(...x), confidence=1/x.reduce((a,v)=>a+Math.exp(v-peak),0);
  const action=model.classes[x.indexOf(peak)];
  return confidence>=0.90 && action!=='reject'?action:null;
}
if(typeof module!=='undefined')module.exports=infer;
""",encoding='utf8')
