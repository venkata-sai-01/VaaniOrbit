import {mkdir,copyFile} from 'node:fs/promises';
await mkdir('public',{recursive:true});
for(const file of ['knot.svg','studio.html','studio.css','web.js','jobs.js','model.js','walkthrough.mp4','laptop.mp4']){
  await copyFile(file,'public/'+(file==='studio.html'?'index.html':file))
}

