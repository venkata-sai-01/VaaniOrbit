"""Desktop I/O restricted to a pinned, foreground window on one display."""
import sys
from flight import Halt


class Desktop:
    def __init__(self):
        import pyautogui as gui
        self.gui=gui
        gui.FAILSAFE=True
        gui.PAUSE=.04
        if sys.platform=='win32':
            import win32gui,win32api
            self.win=win32gui
            self.api=win32api
            self.x=None
        elif sys.platform=='linux':
            from Xlib import display
            self.x=display.Display()
        else:
            raise Halt('Use Windows or Linux X11 for Live mode.')
        self.window,self.box,self.name=self.active()
        l,t,r,b=self.box
        w,h=gui.size()
        if l<0 or t<0 or r>w or b>h or r-l<100 or b-t<80:
            raise Halt('Keep a single restored window fully on the main display.')
        self.check()

    def active(self):
        if self.x is None:
            win=self.win
            handle=win.GetForegroundWindow()
            if not handle or win.IsIconic(handle):raise Halt('No active window.')
            a=win.ClientToScreen(handle,(0,0))
            b=win.ClientToScreen(handle,win.GetClientRect(handle)[2:])
            return handle,a+b,win.GetWindowText(handle)
        root=self.x.screen().root
        w=self.x.get_input_focus().focus
        if not hasattr(w,'query_tree'):raise Halt('Focus the target window.')
        while True:
            parent=w.query_tree().parent
            if not parent or parent.id==root.id:break
            w=parent
        p=root.translate_coords(w,0,0)
        size=w.get_geometry()
        return w.id,(p.x,p.y,p.x+size.width,p.y+size.height),w.get_wm_name() or 'X11 window'

    def focus(self):
        if self.x is not None:return self.x.get_input_focus().focus.id
        import ctypes
        from ctypes import wintypes as wt
        class Info(ctypes.Structure):
            _fields_=[('cbSize',wt.DWORD),('flags',wt.DWORD)]+[(s,wt.HWND) for s in
                    ('active','focus','capture','menu','move','caret')]+[('rect',wt.RECT)]
        data=Info()
        data.cbSize=ctypes.sizeof(data)
        if not ctypes.windll.user32.GetGUIThreadInfo(0,ctypes.byref(data)) or not data.focus:
            raise Halt('No focused field.')
        return data.focus

    def check(self):
        if self.active()[:2]!=(self.window,self.box):raise Halt('Window moved or focus changed.')
        if self.x is None and any(self.api.GetAsyncKeyState(k)&0x8000 for k in (27,17,18,91,92)):
            raise Halt('Keyboard takeover.')

    def frame(self):
        from PIL import ImageGrab
        self.check()
        image=ImageGrab.grab(bbox=self.box)
        self.check()
        return image

    def position(self):return tuple(self.gui.position())

    def move(self,point):
        x,y=self.box[0]+point[0],self.box[1]+point[1]
        self.check()
        self.gui.moveTo(x,y)
        return x,y

    def click(self,point):
        self.check()
        x,y=self.position()
        if (x,y)!=(self.box[0]+point[0],self.box[1]+point[1]):raise Halt('Pointer changed.')
        if self.x is None:
            hwnd=self.win.WindowFromPoint((x,y))
            if hwnd!=self.window and not self.win.IsChild(self.window,hwnd):
                raise Halt('Another window covers the target.')
        self.gui.click()

    def write(self,char):
        if char.isupper():
            with self.gui.hold('shift'):self.gui.press(char.lower())
        else:self.gui.press('space' if char==' ' else char)
