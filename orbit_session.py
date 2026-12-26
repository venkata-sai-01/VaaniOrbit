"""Vaaniqora Sessions · local controller for the bundled MIT Freefall runtime."""
import asyncio
import json
import os
from pathlib import Path
import queue
import re
import secrets
import sys
import tempfile
import threading
import urllib.request

ROOT = Path(__file__).resolve().parent
WINDOWS = sys.platform == 'win32'
CLIENT = 'freefall-windows.exe' if WINDOWS else 'freefall-linux'
PLANNER = 'qwen2.5vl:3b'
CHECKER = 'qwen3:1.7b'


def arguments(mode, target, request):
    if mode == 'demo':
        return ['--fake','--mode','dry-run','--text','show me a dry run','--seconds','30']
    if mode not in {'guide','background','dry-run'}:
        raise ValueError('Choose a supported mode.')
    if not re.fullmatch(r'[\w][\w .-]{0,63}', target) or target.lower() in {'applicationframehost','windowsterminal'}:
        raise ValueError('Enter one application name, for example notepad.')
    if not request.strip() or len(request)>700 or not request.isprintable():
        raise ValueError('Enter one short instruction.')
    return ['--mode',mode,'--private',target,'--text',request,'--seconds','180']


def models():
    local=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with local.open('http://127.0.0.1:11434/api/tags',timeout=4) as resp:
        names={item['name'] for item in json.load(resp)['models']}
    for name in (PLANNER,CHECKER):
        if name not in names:
            raise RuntimeError('Missing model. Run ollama pull '+name)


async def session(mode,target,request,cancel,emit):
    from freefall.config import Config
    from freefall.server import Hub
    from websockets.asyncio.server import serve
    args=arguments(mode,target,request)
    demo=mode=='demo'
    if not demo:
        emit('Checking local Ollama models…')
        await asyncio.to_thread(models)
    if cancel.is_set():
        return
    with tempfile.TemporaryDirectory(prefix='vaani-') as temp:
        cfg=Config(provider='fake:demo' if demo else 'ollama:'+PLANNER,
                   decider='fake' if demo else 'ollama:'+CHECKER,
                   stt='fake:search' if demo else 'whisper-local', grounder='',
                   max_turns=10, max_seconds=180, confirmations=True, data_dir=temp)
        cfg.base_urls['ollama']='http://127.0.0.1:11434/v1'
        if cfg.base_url('ollama') != 'http://127.0.0.1:11434/v1':
            raise RuntimeError('Remove the custom Freefall Ollama endpoint before using Sessions.')
        owner=secrets.token_hex(32)
        hub=Hub(cfg,owner_token=owner)
        async with serve(hub.websocket,'127.0.0.1',0,max_size=8<<20,origins=[None]) as server:
            address=f'ws://127.0.0.1:{server.sockets[0].getsockname()[1]}/v1/session'
            if cancel.is_set():
                return
            process=await asyncio.create_subprocess_exec(str(ROOT/CLIENT),'--brain',address,*args,
                env=dict(os.environ,FREEFALL_OWNER_TOKEN=owner,FREEFALL_OWNER_BRAIN=address),
                stdin=asyncio.subprocess.DEVNULL,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.STDOUT)
            async def listen():
                async for line in process.stdout:
                    emit(line.decode(errors='replace').strip()[:500])
            reader=asyncio.create_task(listen())
            try:
                deadline=asyncio.get_running_loop().time()+190
                while process.returncode is None:
                    if cancel.is_set():
                        emit('Session stopped')
                        return
                    if asyncio.get_running_loop().time()>deadline:
                        raise TimeoutError('Session time limit reached')
                    await asyncio.sleep(.05)
                await reader
                if process.returncode:
                    raise RuntimeError(f'Client ended with code {process.returncode}. Review the log.')
                emit('Session ended. Check the result in the app.')
            finally:
                if process.returncode is None:
                    try: process.kill()
                    except ProcessLookupError: pass
                await process.wait()
                await asyncio.gather(reader,return_exceptions=True)


def interface():
    import tkinter as tk
    from tkinter import ttk,messagebox
    root=tk.Tk()
    root.title('Vaaniqora • Sessions')
    root.attributes('-topmost',True)
    root.configure(bg='#1e1f25')
    look=ttk.Style(root)
    look.theme_use('clam')
    look.configure('.',background='#1e1f25',foreground='#f7f7fc',font=('Arial',10))
    look.configure('TButton',padding=7,background='#303139',borderwidth=0)
    look.map('TButton',background=[('active','#464854')])
    look.configure('TEntry',fieldbackground='#15161b',foreground='white',padding=9,insertcolor='white')
    look.configure('TCombobox',foreground='#15161b',padding=5)
    look.map('TCombobox',fieldbackground=[('readonly','#fafafa')],foreground=[('readonly','#15161b')])
    frame=ttk.Frame(root,padding=16)
    frame.pack(fill='both',expand=True,padx=4,pady=4)
    header=ttk.Frame(frame)
    header.pack(fill='x')
    status=tk.StringVar(value='● Waiting for you')
    ttk.Label(header,text='◈  Vaaniqora',font=('Arial',14,'bold')).pack(side='left')
    ttk.Label(header,textvariable=status,foreground='#ffa16d').pack(side='right')
    ttk.Label(frame,text='One app  ·  Local planning  ·  Esc to stop here').pack(anchor='w',pady=6)
    target=tk.StringVar(value='notepad' if WINDOWS else 'gedit')
    task=tk.StringVar(value='Show me where to find the File menu')
    mode=tk.StringVar(value='guide')
    lang=tk.StringVar(value='en')
    for title,var in [('Application name',target),('Instruction',task)]:
        ttk.Label(frame,text=title).pack(anchor='w',pady=(8,2))
        ttk.Entry(frame,textvariable=var,width=46).pack(fill='x')
    modes=ttk.Frame(frame)
    modes.pack(fill='x',pady=(12,0))
    for val,label in [('dry-run','Dry-run'),('background','Background'),('guide','Guide')]:
        tk.Radiobutton(modes,text=label,value=val,variable=mode,indicatoron=False,
            background='#14151b',selectcolor='#813519',foreground='white',activebackground='#444652',
            activeforeground='white',borderwidth=0,pady=7).pack(side='left',expand=True,fill='x')
    bar=ttk.Frame(frame)
    bar.pack(fill='x',pady=10)
    for var,values in [(lang,['en','te','hi'])]:
        ttk.Combobox(bar,textvariable=var,values=values,state='readonly',width=12).pack(side='left')
    ttk.Label(frame,text='Now',foreground='#bbbcc8').pack(anchor='w',pady=5)
    history=tk.Text(frame,height=9,width=46,wrap='word',bg='#15161b',relief='flat',fg='#f5f6fb',padx=10,pady=10,state='disabled')
    history.pack(fill='both',expand=True)
    events=queue.Queue()
    busy=False
    cancel=threading.Event()
    def log(text):
        if text=='Speak now':status.set('● Listening')
        history.configure(state='normal')
        history.insert('end',text+'\n')
        history.see('end')
        history.configure(state='disabled')
    def stop(*_):
        if busy:
            cancel.set()
            log('Stopping…')
    def start(kind):
        nonlocal busy
        if busy:return
        app=target.get().strip()
        goal=task.get().strip()
        language=lang.get()
        if kind not in ['demo','voice']:
            try: arguments(kind,app,goal)
            except ValueError as e:
                log(str(e))
                return
            detail='May click and type in this app.' if kind=='background' else 'No input will be sent.'
            if not messagebox.askokcancel('Review session',f'{kind} · {app}\n{goal}\n\nShare this app with local Ollama? {detail} Avoid sensitive windows.'):
                return
        status.set('● '+kind.title())
        busy=True
        cancel.clear()
        log('Starting '+kind)
        def send(text):events.put(('log',text))
        def work():
            try:
                if kind=='voice':
                    import sounddevice as sd
                    from faster_whisper import WhisperModel
                    send('Loading Whisper small. First use downloads weights.')
                    model=WhisperModel('small',device='cpu',compute_type='int8')
                    if cancel.is_set():return
                    send('Speak now · 5 seconds')
                    audio=sd.rec(80000,samplerate=16000,channels=1,dtype='float32')
                    if cancel.wait(5):
                        sd.stop()
                        return
                    sd.wait()
                    parts,_=model.transcribe(audio[:,0],language=language,vad_filter=True)
                    events.put(('voice',' '.join(s.text.strip() for s in parts)))
                else:asyncio.run(session(kind,app,goal,cancel,send))
            except Exception as exc:send(str(exc))
            finally:events.put(('done',''))
        threading.Thread(target=work,daemon=True).start()
    def poll():
        nonlocal busy
        while not events.empty():
            event,text=events.get()
            if event=='done':
                busy=False
                status.set('● Waiting for you')
            elif event=='voice':
                if not cancel.is_set():
                    task.set(text)
                    log('Review the transcript before starting.' if text else 'No speech detected.')
            else:log(text)
        root.after(60,poll)
    def close():
        if not cancel.is_set():stop()
        if busy:root.after(250,close)
        else:root.destroy()
    ttk.Button(bar,text='Dictate',command=lambda:start('voice')).pack(side='right')
    foot=ttk.Frame(frame)
    foot.pack(fill='x',pady=(12,0))
    ttk.Button(foot,text='Practice demo',command=lambda:start('demo')).pack(side='left')
    ttk.Button(foot,text='Review & start',command=lambda:start(mode.get())).pack(side='left')
    tk.Button(foot,text='■ Stop',command=stop,bg='#ad2842',fg='white').pack(side='right')
    root.bind('<Control-space>',lambda _:start('voice'))
    root.bind('<Escape>',stop)
    root.protocol('WM_DELETE_WINDOW',close)
    log('Try Practice demo first. It uses simulated input and a scripted model.')
    poll()
    root.mainloop()


if __name__=='__main__':
    if sys.argv[1:]==['--demo']:
        asyncio.run(session('demo','','',threading.Event(),print))
    else:interface()
