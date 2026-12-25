"""Install local model files and check inference. No microphone or desktop access."""
import argparse
import http.client
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

TEXT='qwen3:1.7b'
VISION='qwen2.5vl:3b'


def request(path,payload=None,timeout=10):
    c=http.client.HTTPConnection('127.0.0.1',11434,timeout=timeout)
    try:
        c.request('GET' if payload is None else 'POST',path,None if payload is None else json.dumps(payload),
                  {'Content-Type':'application/json'})
        response=c.getresponse()
        if response.status!=200:raise RuntimeError('Ollama HTTP '+str(response.status))
        return json.loads(response.read(2000000))
    finally:c.close()


def available():
    return {item['name'] for item in request('/api/tags')['models']}


def connect():
    try:return available()
    except OSError:pass
    exe=shutil.which('ollama')
    if not exe and sys.platform=='win32':
        candidate=Path(os.environ['LOCALAPPDATA'])/'Programs'/'Ollama'/'ollama.exe'
        if candidate.is_file():exe=str(candidate)
    if not exe:raise RuntimeError('Open Ollama first or install it from https://ollama.com/download/windows')
    env=dict(os.environ,OLLAMA_HOST='127.0.0.1:11434')
    process=subprocess.Popen([exe,'serve'],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    for _ in range(60):
        time.sleep(.5)
        try:return available()
        except OSError:pass
    if process.poll() is None:process.terminate()
    raise RuntimeError('Ollama did not start. Open it and retry.')


def pull(model):
    if model in connect():
        print(model,'already present')
        return
    c=http.client.HTTPConnection('127.0.0.1',11434,timeout=300)
    try:
        c.request('POST','/api/pull',json.dumps({'model':model,'stream':True}),{'Content-Type':'application/json'})
        r=c.getresponse()
        if r.status!=200:raise RuntimeError('Download failed for '+model)
        last=''
        while line:=r.readline(100000):
            event=json.loads(line)
            if 'error' in event:raise RuntimeError(event['error'])
            progress=int(100*event.get('completed',0)/(event.get('total') or 1))
            status=event.get('status','')+' '+str(progress)+'%'
            if status!=last:print(model,status,flush=True)
            last=status
    finally:c.close()
    if model not in available():raise RuntimeError('Model missing after pull')


def check_whisper(fixture=None):
    import devices
    import numpy as np
    engine=devices.whisper()
    if fixture:
        text=devices.transcribe(Path(fixture).read_bytes(),'en')
        print('Whisper test transcript',text)
        if not all(word in text.lower() for word in ('country','ask')):
            raise RuntimeError('Spoken fixture was not recognized')
    else:
        list(engine.transcribe(np.zeros(16000,dtype=np.float32),language='en',beam_size=1)[0])
    print('Whisper inference passed',os.getenv('VAANI_WHISPER','tiny'))


def check_planner():
    from flight import suggest
    result=suggest('Move the mouse to the Help label without clicking it. Return point help.',None,TEXT)
    if [str(x) for x in result]!=['point help']:raise RuntimeError('Unexpected proposed plan '+str(result))
    print('Qwen planning passed',result)


def check_vision():
    import assistant_core,base64,io
    from PIL import Image,ImageDraw
    image=Image.new('RGB',(480,320),'white')
    ImageDraw.Draw(image).rectangle((100,40,380,280),fill='red')
    buf=io.BytesIO()
    image.save(buf,'JPEG')
    result=assistant_core.ask('What color is the rectangle? Answer with the color in English and no actions.',
                               base64.b64encode(buf.getvalue()).decode(),VISION)
    print('Qwen vision result',result)
    if 'red' not in result['summary'].lower() or result['actions']:raise RuntimeError('Unexpected vision response')


def main():
    p=argparse.ArgumentParser()
    p.add_argument('--only',choices=['speech','text','vision','all'],default='all')
    p.add_argument('--fixture')
    args=p.parse_args()
    errors=[]
    for name,model,test in [('speech',None,lambda:check_whisper(args.fixture)),('text',TEXT,check_planner),('vision',VISION,check_vision)]:
        if args.only not in (name,'all'):continue
        try:
            print('Preparing',name,flush=True)
            if model:pull(model)
            test()
        except Exception as exc:
            print(name,'failed:',exc,flush=True)
            errors.append(name)
    if errors:raise SystemExit('Incomplete checks: '+', '.join(errors))
    if args.only=='speech' and os.getenv('GITHUB_EVENT_NAME')=='push':
        event=json.loads(Path(os.environ['GITHUB_EVENT_PATH']).read_text(encoding='utf8'))
        if '[voice-data]' in (event.get('head_commit') or {}).get('message',''):
            import train_audio
            train_audio.main()
    print('Requested model checks passed.')


if __name__=='__main__':main()

