"""Run the complete navigation path only on a disposable display."""
import sys
if '--isolated' not in sys.argv:raise SystemExit('Requires isolated desktop.')
import tkinter as tk
from live import Panel
import flight
from PIL import ImageGrab
import pytesseract
import time
root=tk.Tk()
app=Panel(root)
app.route()
root.update()
window=next(w for w in root.winfo_children() if isinstance(w,tk.Toplevel))
label=next(w for w in window.winfo_children() if isinstance(w,tk.Label))
passed=False
def pin():
    app.begin('pin')
    window.focus_force()
    root.after(200,review)
def review():
    if app.busy:return root.after(200,review)
    if not app.pin:
        print(app.status.get())
        root.quit()
        return
    app.preview()
    app.begin('run')
    window.focus_force()
    root.after(200,verify)
def verify():
    global passed
    if app.busy:return root.after(200,verify)
    print('Route check',label['text'],app.status.get(),round(time.monotonic()-start,2),flush=True)
    passed=label['text']=='Complete' and app.status.get()=='Found "complete" after 2 clicks'
    if not passed:
        x,y=window.winfo_rootx(),window.winfo_rooty()
        frame=ImageGrab.grab((x,y,x+window.winfo_width(),y+window.winfo_height()))
        print('Practice OCR',flight.words(frame),pytesseract.image_to_string(frame,config='--psm 6'))
    root.quit()
start=time.monotonic()
root.after(400,pin)
root.after(60000,root.quit)
root.mainloop()
root.destroy()
assert passed
