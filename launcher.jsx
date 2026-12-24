import React,{useState} from 'react';
import {createRoot} from 'react-dom/client';
const {invoke}=window.__TAURI__.core;
function Launcher(){
 const [opts,set]=useState({control:false,history:false,advanced:false});
 const [msg,status]=useState('Ready • Basic mode needs Python 3.10 or later.');
 const [delay,timing]=useState('');
 const choices={advanced:'FastAPI and WebSocket studio',control:'Allow reviewed mouse, keyboard and OCR actions',history:'Keep action categories and timestamps on this device'};
 return <><header><b>VAANIORBIT / 09</b><h1>Choose your session</h1>Keep this window open while you work.</header><section>
 {Object.entries(choices).map(([key,label])=><label key={key}><input type="checkbox" checked={opts[key]} onChange={e=>set({...opts,[key]:e.target.checked})}/> {label}</label>)}
 <small>Install optional packages first. Stop ends the local process. Close the browser to end microphone and screen sharing.</small>
 <button onClick={()=>invoke('launch',{...opts,live:false}).then(status).catch(e=>status(String(e)))}>Start studio</button>
 <button onClick={()=>invoke('launch',{control:false,history:false,advanced:false,live:true}).then(status).catch(e=>status(String(e)))}>Open Live panel</button>
 <button onClick={()=>invoke('stop').then(()=>status('Local server stopped.'))}>Stop server</button>
 <output role="status">{msg}</output>
 <hr/><label>Last inference time in seconds <input type="number" min="0" max="3600" onChange={e=>invoke('delay',{ms:Math.round(Math.min(3600,Math.max(0,Number(e.target.value)))*1000)}).then(n=>timing(n/1000))}/></label>
 <small>{delay?'Suggested interval between samples • '+delay+' seconds':'Estimate a sampling interval from a measured model response.'}</small>
 </section></>
}
createRoot(document.querySelector('#root')).render(<Launcher/>)
