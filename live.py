"""VaaniOrbit Live. Run locally on Windows or a Linux X11 session."""
import base64
import io
import os
import queue
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk
import wave

from PIL import Image,ImageDraw,ImageTk,ImageGrab
from flight import Navigator,Navigation,navigation,Runner,Halt,suggest,words
from target import Desktop
from action_lab import STOP, normalize
from observe import watch,controls,annotate

DARK='#12283a'
TEAL='#14746a'
ICE='#e9f1f5'


def record(stop,lang,emit,interrupt=lambda:None):
    import sounddevice as sd
    import devices
    devices.whisper()
    if stop.is_set():return
    blocks=queue.Queue(maxsize=225)
    overflow=threading.Event()

    def collect(data,frames,timing,status):
        if stop.is_set():raise sd.CallbackStop
        if status.input_overflow:overflow.set()
        try:blocks.put_nowait(bytes(data))
        except queue.Full:overflow.set()

    with sd.RawInputStream(samplerate=16000,channels=1,dtype='int16',blocksize=640,callback=collect):
        from collections import deque
        lead=deque(maxlen=7)
        clip=[]
        quiet=0
        while not stop.is_set():
            if overflow.is_set():raise RuntimeError('Audio exceeded buffer')
            try:block=blocks.get(timeout=.2)
            except queue.Empty:continue
            samples=memoryview(block).cast('h')
            voiced=sum(abs(v) for v in samples)>180*len(samples)
            if not clip and not voiced:
                lead.append(block)
                continue
            if not clip:
                interrupt()
                clip.extend(lead)
                lead.clear()
            clip.append(block)
            quiet=0 if voiced else quiet+1
            if quiet<10 and len(clip)<200:continue
            audio=io.BytesIO()
            with wave.open(audio,'wb') as f:
                f.setparams((1,2,16000,0,'NONE',''))
                f.writeframes(b''.join(clip))
            clip.clear()
            line=devices.transcribe(audio.getvalue(),lang).strip(' .!?।')
            if not stop.is_set() and not overflow.is_set() and line:emit(line)


class Panel:
    def __init__(self,root):
        self.root=root
        self.mode=None
        self.interrupted=threading.Event()
        self.events=queue.Queue()
        self.busy=False
        self.cancel=threading.Event()
        self.mic_stop=threading.Event()
        self.mic_stop.set()
        self.pin=None
        self.plan=()
        self.command=tk.StringVar(value='type hello then click practice then wait for complete')
        self.status=tk.StringVar(value='Open Practice or choose a visible test window.')
        self.window=tk.StringVar(value='No window selected')
        self.model=tk.StringVar(value='qwen3:1.7b')
        self.language=tk.StringVar(value='en')
        self.advice=tk.StringVar(value='Check the preview before running. Stop releases capture.')
        self.listening=tk.StringVar(value='Mic off')
        root.title('VaaniOrbit Live')
        root.configure(bg=ICE)
        root.attributes('-topmost',True)
        root.geometry(f'390x702+{max(0,root.winfo_screenwidth()-410)}+12')
        root.minsize(350,640)
        root.option_add('*Font',('Arial',10))
        def row():
            w=tk.Frame(root,bg=ICE)
            w.pack(fill='x',padx=12,pady=3)
            return w
        def button(parent,text,fn,color=DARK):
            w=tk.Button(parent,text=text,command=fn,bg=color,fg='white',relief='flat',padx=6,pady=6)
            w.pack(side='left',expand=True,fill='x',padx=2)
            return w
        def label(var):
            tk.Label(root,textvariable=var,bg=ICE,fg=DARK,anchor='w',justify='left',
                     wraplength=343).pack(fill='x',padx=15,pady=3)
        bar=row()
        tk.Label(bar,text='VaaniOrbit  /  LIVE',font=('Arial',13,'bold'),fg=DARK,bg=ICE).pack(side='left')
        button(bar,'■ Stop  •  Esc',self.stop,'#af2c3b')
        label(self.window)
        self.view=tk.Label(root,bg=DARK,fg='white',text='Window preview')
        self.view.pack(fill='x',padx=14)
        self.display(Image.new('RGB',(350,148),DARK))
        bar=row()
        button(bar,'Practice',self.practice)
        button(bar,'Route',self.route)
        button(bar,'Pin in 4s',lambda:self.begin('pin'),TEAL)
        button(bar,'Watch OCR',lambda:self.begin('watch'))
        self.entry=tk.Entry(root,textvariable=self.command,relief='flat',font=('Arial',11))
        self.entry.pack(fill='x',padx=14,ipady=7,pady=5)
        self.entry.bind('<Return>',lambda e:self.preview())
        self.command.trace_add('write',self.edited)
        bar=row()
        button(bar,'Preview steps',self.preview)
        button(bar,'Run approved plan',lambda:self.begin('run'),TEAL)
        self.steps=tk.Listbox(root,height=6,relief='flat',fg=DARK)
        self.steps.pack(fill='x',padx=14,pady=4)
        bar=row()
        ttk.Combobox(bar,textvariable=self.model,state='readonly',width=15,
                     values=('qwen3:1.7b','qwen2.5vl:3b','qwen3:4b','llama.cpp','ui-tars','icons','paddle','florence')).pack(side='left')
        button(bar,'AI plan',lambda:self.begin('plan'))
        button(bar,'Guide',lambda:self.begin('guide'))
        bar=row()
        ttk.Combobox(bar,textvariable=self.language,state='readonly',width=4,
                     values=('en','te','hi')).pack(side='left')
        button(bar,'Whisper on/off',self.voice)
        tk.Label(bar,textvariable=self.listening,bg=ICE,fg=TEAL).pack(side='left')
        bar=row()
        button(bar,'Controls',lambda:self.begin('controls'))
        button(bar,'Read advice',self.speak)
        button(bar,'Open app',self.open_app)
        label(self.status)
        label(self.advice)
        root.bind_all('<Escape>',lambda e:self.stop())
        root.protocol('WM_DELETE_WINDOW',self.close)
        root.after(25,self.poll)

    def speak(self):
        if not self.mic_stop.is_set():
            self.status.set('Turn off the microphone before playback.')
            return
        message=self.advice.get()
        if not message:return
        token=self.cancel
        def play():
            try:
                import devices, winsound
                data=devices.speak(message)
                if not token.is_set():winsound.PlaySound(data,winsound.SND_MEMORY)
            except Exception:self.events.put((token,'status','Set up VAANI_PIPER and a local voice on Windows.'))
        threading.Thread(target=play,daemon=True).start()

    def open_app(self):
        if self.busy:return
        from tkinter import messagebox
        import subprocess
        apps={'open notepad':'notepad.exe','open calculator':'calc.exe',
              'నోట్‌ప్యాడ్ తెరువు':'notepad.exe','నోట్ ప్యాడ్ తెరువు':'notepad.exe',
              'క్యాలిక్యులేటర్ తెరువు':'calc.exe','नोटपैड खोलो':'notepad.exe','कैलकुलेटर खोलो':'calc.exe'}
        exe=apps.get(self.command.get().strip().casefold())
        if not exe or sys.platform!='win32':
            self.status.set('Windows only · say open notepad or open calculator.')
            return
        if messagebox.askyesno('Open app',f'Open {exe} and release the current window?'):
            self.stop()
            try:subprocess.Popen([os.path.join(os.environ['SystemRoot'],'System32',exe)])
            except OSError:self.status.set('Could not open that application.')
            else:self.status.set('Select Pin in 4s to work in the new window.')

    def route(self):
        if self.busy:return
        w=tk.Toplevel(self.root)
        w.title('VaaniOrbit navigation practice')
        w.geometry('510x340+12+60')
        w.configure(bg='white')
        label=tk.Label(w,text='Welcome',font=('Arial',30),fg=DARK,bg='white')
        label.pack(pady=38)
        def finish():
            label.configure(text='Complete')
            control.destroy()
        def advance():
            label.configure(text='Overview')
            control.configure(text='View',command=finish)
        control=tk.Button(w,text='Next',font=('Arial',28),command=advance,
                          relief='flat',borderwidth=0,highlightthickness=0,
                          fg='#10151f',bg='#daf5ea',activebackground='#daf5ea',
                          activeforeground='#10151f',padx=42,pady=18)
        control.pack(pady=20)
        self.command.set('find complete using next or view')
        self.status.set('Pin this practice window, preview the goal and approve.')
        w.focus_force()

    def practice(self):
        if self.busy:return
        w=tk.Toplevel(self.root)
        w.title('Practice - VaaniOrbit')
        width=max(390,min(640,self.root.winfo_screenwidth()-450))
        w.geometry(f'{width}x400+12+60')
        w.configure(bg='white')
        f=tk.Entry(w,font=('Arial',27),width=15,insertbackground='#e8e8e8',highlightthickness=2,highlightcolor=TEAL)
        f.pack(pady=48)
        b=tk.Button(w,text='Practice',font=('Arial',26),command=lambda:b.configure(text='Complete'))
        b.pack(pady=35)
        self.command.set('type hello then click practice then wait for complete')
        self.status.set('Click Pin in 4s and focus the blank field in Practice.')
        f.focus_force()

    def edited(self,*unused):
        self.plan=()
        self.steps.delete(0,'end')
        if self.busy:self.cancel.set()

    def show_plan(self,steps):
        self.plan=steps
        self.steps.delete(0,'end')
        for i,s in enumerate(steps,1):self.steps.insert('end',f'{i}   {s}')
        self.status.set('Review all steps. Run only on a trusted, non-sensitive window.')

    def preview(self):
        if self.busy:return
        from intent import preview
        self.plan=()
        self.steps.delete(0,'end')
        try:
            text=self.command.get().strip()
            if text.lower().startswith('find ') and any(t in text.lower() for t in (' using ',' via ')):
                scope=navigation(text)
                self.show_plan((scope,))
                for detail in ('Goal: '+scope.goal,'Priority: '+' > '.join(scope.allowed),'Stop after six clicks or 90 seconds','Check the pinned window before approval.'):
                    self.steps.insert('end',detail)
                self.status.set('Auto navigation · each listed control may be clicked more than once.')
            else:self.show_plan(preview(normalize(text)))
        except ValueError as e:self.status.set(str(e))

    def display(self,img):
        small=img.copy()
        small.thumbnail((350,148))
        blank=Image.new('RGB',(350,148),DARK)
        blank.paste(small,((350-small.width)//2,(148-small.height)//2))
        self.photo=ImageTk.PhotoImage(blank)
        self.view.configure(image=self.photo)

    def stop(self):
        self.cancel.set()
        self.mic_stop.set()
        self.pin=None
        self.plan=()
        self.steps.delete(0,'end')
        self.window.set('No window selected')
        self.display(Image.new('RGB',(350,148),DARK))
        self.status.set('Stopped. Pin the target again to continue.')
        self.advice.set('')
        self.listening.set('Mic off')

    def close(self):
        self.stop()
        self.root.destroy()

    def voice(self):
        if not self.mic_stop.is_set():
            self.mic_stop.set()
            self.listening.set('Mic off')
            return
        token=self.mic_stop=threading.Event()
        lang=self.language.get()
        self.listening.set('Mic on · local')
        def hear(line):
            if token.is_set():return
            self.events.put((token,'speech',line))
        def interrupt():
            if not token.is_set() and self.mode in ('run','plan','guide','watch','controls') and self.busy:
                self.cancel.set()
                self.interrupted.set()
        def work():
            try:record(token,lang,hear,interrupt)
            except Exception:self.events.put((token,'micerror',None))
        threading.Thread(target=work,daemon=True).start()

    def poll(self):
        if sys.platform=='win32' and (self.busy or self.pin or not self.mic_stop.is_set()):
            import ctypes
            if ctypes.windll.user32.GetAsyncKeyState(27)&0x8000:self.stop()
        if self.interrupted.is_set():
            self.interrupted.clear()
            self.plan=()
            self.steps.delete(0,'end')
            self.advice.set('Audio interrupted the routine. Check the window and preview again.')
        while not self.events.empty():
            token,kind,data=self.events.get()
            if kind=='done' and token is self.cancel:
                self.busy=False
                if token.is_set():self.status.set('Stopped. Review before starting again.')
                continue
            if token.is_set():continue
            if kind=='pin':
                self.pin=data
                self.window.set('Pinned · '+data[2][:42])
            elif kind=='status':self.status.set(data[:120])
            elif kind=='advice':self.advice.set(data[:155])
            elif kind=='image':self.display(data)
            elif kind=='plan':self.show_plan(data)
            elif kind=='micerror':
                token.set()
                self.listening.set('Mic off')
                self.status.set('Check microphone, sounddevice and faster-whisper.')
            elif kind=='speech':
                if data.strip().casefold() in STOP:self.stop()
                else:
                    self.command.set(data)
                    if not self.busy:self.preview()
                    else:self.advice.set('Command changed. Review the new text before preview.')
        self.root.after(25,self.poll)

    def begin(self,mode):
        if self.busy:return
        if mode!='pin' and not self.pin:
            self.status.set('Pin a trusted target first.')
            return
        if mode=='run' and not self.plan:
            self.status.set('Preview and review the plan first.')
            return
        if mode=='pin':
            self.plan=()
            self.pin=None
            self.steps.delete(0,'end')
            self.window.set('Selecting a new target')
        plan,pin,goal,model=self.plan,self.pin,self.command.get(),self.model.get()
        if mode in ('run','plan'):
            self.plan=()
            if mode=='plan':self.steps.delete(0,'end')
        token=self.cancel=threading.Event()
        self.mode=mode
        self.busy=True
        self.advice.set('Keep this panel outside the target. Move the pointer during execution to stop.')
        def send(k,v):self.events.put((token,k,v))
        def work():
            try:
                for n in range(4,0,-1):
                    send('status',f'Focus the target field now · {n}s')
                    if token.wait(1):return
                d=Desktop()
                if d.name=='VaaniOrbit Live':raise Halt('Choose another window.')
                if mode=='pin':
                    send('pin',(d.window,d.box,d.name))
                    send('image',d.frame())
                    send('status','Pinned. Preview the plan before running.')
                    return
                if (d.window,d.box,d.name)!=pin:raise Halt('Selected window changed. Pin it again.')
                if mode=='run':
                    if sys.platform=='win32':
                        from flight import native_ocr
                        import shutil
                        if not shutil.which('tesseract'):
                            send('status','Loading on-device OCR…')
                            native_ocr()
                    self.execute(d,plan,send,token)
                elif mode=='watch':
                    watch(d,send,token)
                elif mode=='controls':
                    if sys.platform!='win32':raise Halt('Controls needs Windows UI Automation.')
                    rows=controls(d)
                    send('image',annotate(d.frame(),rows))
                    send('advice',' · '.join(i[0] for i in rows) or 'No visible buttons')
                    send('status','Visible Windows buttons · guidance only')
                else:
                    image=d.frame()
                    send('image',image)
                    send('status','Waiting for local inference…')
                    if mode=='plan':
                        start=time.monotonic()
                        send('plan',suggest(goal,image,model))
                        send('advice',f'Plan took {time.monotonic()-start:.2f} seconds. Review before running.')
                    else:
                        import assistant_core
                        image.thumbnail((1024,1024))
                        buf=io.BytesIO()
                        image.save(buf,'JPEG',quality=80)
                        result=assistant_core.ask(goal,base64.b64encode(buf.getvalue()).decode(),'qwen2.5vl:3b' if model.startswith('qwen3:') or model=='llama.cpp' else model)
                        draw=ImageDraw.Draw(image)
                        for x,y,w,h in result.get('boxes',[]):
                            draw.rectangle((x*image.width/1000,y*image.height/1000,(x+w)*image.width/1000,(y+h)*image.height/1000),outline='yellow',width=3)
                        if result['point']:
                            a,b=result['point']
                            x,y=a*image.width/1000,b*image.height/1000
                            draw.ellipse((x-24,y-24,x+24,y+24),outline='yellow',width=6)
                        send('image',image)
                        send('advice',result['summary'])
                        send('status','Guidance only · no input sent.')
            except (Halt,ValueError) as e:send('status',str(e))
            except Exception as e:send('status',type(e).__name__+' · Check dependencies, model and screen permissions.')
            finally:send('done',None)
        threading.Thread(target=work,daemon=True).start()

    def execute(self,d,plan,send,token):
        finished=threading.Event()
        marker=[None]
        def report(message,point):
            marker[0]=point
            send('advice' if len(message)>85 else 'status',message)
        def video():
            # Give the preview its own connection. X11 requests from two
            # workers must never interleave on the controller's connection.
            try:
                observer=Desktop()
                if (observer.window,observer.box)!=(d.window,d.box):
                    raise Halt('Preview target changed')
            except Exception:
                token.set()
                return
            while not finished.is_set() and not token.is_set():
                try:
                    frame=observer.frame()
                    p=marker[0]
                    if p:
                        x,y=p
                        draw=ImageDraw.Draw(frame)
                        draw.ellipse((x-30,y-30,x+30,y+30),outline='#ff9b00',width=6)
                    frame.thumbnail((350,148))
                    send('image',frame)
                except Exception:
                    token.set()
                    break
                finished.wait(.10)
        threading.Thread(target=video,daemon=True).start()
        try:
            if len(plan)==1 and isinstance(plan[0],Navigation):
                Navigator(d,report,token).navigate(plan[0])
            else:Runner(d,report,token).run(plan)
        finally:finished.set()


if __name__=='__main__':
    if sys.platform=='win32':
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    app=tk.Tk()
    Panel(app)
    app.mainloop()
