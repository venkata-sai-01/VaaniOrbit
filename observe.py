"""Observe one foreground window with bounded buffering and local timings."""
import os
import queue
import threading
import time
from collections import deque
from PIL import Image,ImageDraw
from flight import Halt,words


class FrameSource:
    def __init__(self,desktop):
        self.d=desktop
        self.method=os.getenv('VAANI_CAPTURE','pillow')
        self.camera=None
        if self.method=='mss':
            import mss
            self.camera=mss.mss()
        elif self.method=='dxcam':
            import dxcam
            self.camera=dxcam.create(output_color='RGB')
        elif self.method!='pillow':
            raise Halt('Select pillow, mss or dxcam.')

    def grab(self):
        self.d.check()
        if self.method=='mss':
            shot=self.camera.grab(self.d.box)
            image=Image.frombytes('RGB',shot.size,shot.rgb)
        elif self.method=='dxcam':
            arr=self.camera.grab(region=self.d.box)
            image=Image.fromarray(arr) if arr is not None else None
        else:
            image=self.d.frame()
        self.d.check()
        return image

    def close(self):
        if self.method=='mss':self.camera.close()
        if self.method=='dxcam':self.camera.release()


def annotate(image,labels):
    overlay=image.copy()
    draw=ImageDraw.Draw(overlay)
    for text,x,y in labels[:20]:
        w=min(110,max(25,len(text)*6))
        draw.rounded_rectangle((x-w,y-16,x+w,y+16),6,outline='#ff9618',width=4)
    overlay.thumbnail((350,148))
    return overlay


def controls(d):
    from pywinauto import Desktop
    root=Desktop(backend='uia').window(handle=d.window).wrapper_object()
    l,t,r,b=d.box
    items=[]
    for control in root.descendants(control_type='Button')[:100]:
        box=control.rectangle()
        if control.is_visible() and control.is_enabled() and l<=box.left<box.right<=r and t<=box.top<box.bottom<=b:
            items.append((control.window_text()[:50],(box.left+box.right)//2-l,(box.top+box.bottom)//2-t))
    d.check()
    return items


def watch(d,send,stop,source=FrameSource,scan=words,limit=300):
    """Only producer touches the desktop. Drop stale images while OCR runs."""
    latest=queue.Queue(maxsize=1)
    done=threading.Event()
    started=time.monotonic()
    fps=max(1,min(60,int(os.getenv('VAANI_FPS','30'))))
    def recognize():
        previous=None
        while not done.is_set() and not stop.is_set():
            try:image=latest.get(timeout=.1)
            except queue.Empty:continue
            fingerprint=image.convert('L').resize((120,80)).tobytes()
            if fingerprint==previous:continue
            try:
                t=time.monotonic()
                rows=scan(image)
                if done.is_set() or stop.is_set():return
                send('advice',f'OCR {(time.monotonic()-t)*1000:.0f} ms · '+(' '.join(x[0] for x in rows) or 'No words found'))
                send('image',annotate(image,rows))
                previous=fingerprint
            except Exception:
                if not done.is_set():send('advice','OCR unavailable. Retrying observation.')
    camera=source(d)
    threading.Thread(target=recognize,daemon=True).start()
    now=last=started
    frames=0
    preview_at=0
    try:
        while not stop.is_set() and now-started<limit:
            t=time.monotonic()
            image=camera.grab()
            if image is not None:
                frames+=1
                if t>=preview_at:
                    if latest.full():
                        try:latest.get_nowait()
                        except queue.Empty:pass
                    latest.put_nowait(image)
                    thumb=image.copy()
                    thumb.thumbnail((350,148))
                    send('image',thumb)
                    preview_at=t+.25
            now=time.monotonic()
            if now-last>=1:
                send('status',f'Watching · {frames/(now-last):.1f} captured fps · Stop to finish')
                frames=0
                last=now
            stop.wait(max(0,1/fps-(now-t)))
    finally:
        done.set()
        camera.close()
    if not stop.is_set():send('status','Watch ended. Select Watch OCR to restart.')
