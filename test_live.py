"""Exercise the actual floating UI in an isolated X11 test session only."""
import sys
if '--isolated' not in sys.argv:raise SystemExit('Use a disposable virtual display.')
import tkinter as tk
from PIL import ImageGrab
from live import Panel
import time
root=tk.Tk()
app=Panel(root)
root.update()
app.practice()
root.update()
window=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel))
field=next(w for w in window.winfo_children() if isinstance(w,tk.Entry))
frames=[]
start=time.monotonic()
finished=False
def capture():
    frames.append(ImageGrab.grab().resize((960,768)).quantize(colors=128))
    if time.monotonic()-start<45:root.after(240,capture)
def pin():
    field.focus_force()
    app.begin('pin')
    root.after(4600,review)
def review():
    print('Pin',app.pin,app.status.get(),flush=True)
    if not app.pin:
        root.quit()
        return
    app.preview()
    root.after(1200,run)
def run():
    app.begin('run')
    field.focus_force()
    root.after(500,verify)
def verify():
    global finished
    if app.busy:root.after(250,verify);return
    print('Final state',app.status.get(),flush=True)
    finished=app.status.get().startswith('Routine ended') and field.get()=='hello'
    root.after(1200,root.quit)
root.after(100,capture)
root.after(600,pin)
root.after(48000,root.quit)
import faulthandler
faulthandler.dump_traceback_later(35)
root.mainloop()
faulthandler.cancel_dump_traceback_later()
frames[0].save('laptop.gif',save_all=True,append_images=frames[1:],duration=250,loop=0,optimize=False)
root.destroy()
assert finished
