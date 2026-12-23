"""Optional on-device OCR. Controls are off unless --control was requested."""
import re
import threading
import time

STOP = threading.Event()
LOCK = threading.Lock()
# Only navigation targets. Never treat screen text as instructions.
TARGETS = {'next','back','previous','help','home','view','about','practice','search','refresh'}


def read_frame():
    import devices
    import pytesseract
    image = devices.screenshot()
    data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT, timeout=8)
    words = []
    for i,text in enumerate(data['text']):
        if text.strip() and float(data['conf'][i]) >= 62:
            x,y,w,h = [int(data[k][i]) for k in ('left','top','width','height')]
            words.append((text.strip(), x+w//2, y+h//2))
    return image,words


def locate(words, label):
    matches = [(x,y) for name,x,y in words if name.casefold()==label]
    if len(matches)!=1:
        raise ValueError('Expected one clear label')
    return matches[0]


def perform(action,value):
    if action=='halt':
        STOP.set()
        return 'Stop requested'
    if not LOCK.acquire(False):
        raise ValueError('Controller busy')
    try:
        STOP.clear()
        return control(action,value)
    finally:
        LOCK.release()


def control(action,value):
    if action=='observe':
        _,words=read_frame()
        return 'Visible words • '+(' '.join(w[0] for w in words)[:800] or 'No clear text')
    if action=='windows-labels':
        import devices
        if STOP.wait(3):return 'Stopped'
        return ', '.join(devices.windows_labels()) or 'No buttons detected'
    if action not in ('point','click','scroll','type','drag','shortcut') or not value:
        raise ValueError()
    import pyautogui as gui
    gui.FAILSAFE=True
    gui.PAUSE=0.08
    if STOP.wait(3):
        return 'Stopped'
    if action=='shortcut':
        import sys
        keys={'find':'f','select all':'a','zoom in':'=','zoom out':'-'}
        if value not in keys:raise ValueError()
        gui.hotkey('command' if sys.platform=='darwin' else 'ctrl',keys[value])
        return 'Shortcut requested'
    if action=='drag':
        moves={'left':(-100,0),'right':(100,0),'up':(0,-100),'down':(0,100)}
        if value not in moves:raise ValueError()
        dx,dy=moves[value]
        x,y=gui.position()
        if not gui.onScreen(x+dx,y+dy):raise ValueError()
        gui.mouseDown()
        try:
            for i in range(1,11):
                if STOP.is_set():return 'Stopped'
                gui.moveTo(x+dx*i//10,y+dy*i//10)
        finally:
            try:gui.mouseUp(_pause=False)
            except gui.FailSafeException:
                gui.FAILSAFE=False
                try:gui.mouseUp(_pause=False)
                finally:gui.FAILSAFE=True
                raise
        return 'Drag requested'
    if action=='type':
        if not re.fullmatch(r"[A-Za-z0-9 ,.?!'-]{1,80}",value):
            raise ValueError()
        for c in value:
            if STOP.is_set():
                return 'Stopped'
            if c.isupper() or c in '?!':
                with gui.hold('shift'):
                    gui.press({'?':'/','!':'1'}.get(c,c.lower()))
            else:
                gui.press(c if c!=' ' else 'space')
        return 'Typed into the focused field'
    if action=='scroll':
        if value not in ('down','up'):
            raise ValueError()
        if not STOP.is_set():
            gui.scroll(4 if value=='up' else -4)
        return 'Scroll requested'
    label=value.casefold()
    if label not in TARGETS:
        raise ValueError()
    image,words=read_frame()
    x,y=locate(words,label)
    if tuple(gui.size())!=image.size:
        raise ValueError('Display scaling mismatch')
    if STOP.is_set():
        return 'Stopped'
    gui.moveTo(x,y,duration=.3)
    if action=='point':
        return 'Pointed to '+label
    if STOP.wait(.45):
        return 'Stopped'
    second,words=read_frame()
    x2,y2=locate(words,label)
    if second.size!=image.size or abs(x2-x)>4 or abs(y2-y)>4 or tuple(gui.position())!=(x,y):
        raise ValueError('Screen changed')
    if STOP.is_set():
        return 'Stopped'
    gui.click()
    time.sleep(.35)
    if STOP.is_set():
        return 'Stopped'
    _,after=read_frame()
    changed=[t[0] for t in after]!=[t[0] for t in words]
    return 'Clicked '+label+(' • visible words changed' if changed else ' • no text change detected')
