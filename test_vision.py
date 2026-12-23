"""Run only in a dedicated virtual session, with no private data."""
import tkinter as tk
import threading
import vision
import sys
if '--isolated' not in sys.argv:
    raise SystemExit('Use --isolated in a disposable display')
root=tk.Tk()
root.geometry('700x500+20+20')
root.configure(bg='white')
field=tk.Entry(root,font=('Sans',24))
field.pack(pady=50)
button=tk.Button(root,text='Practice',font=('Sans',30),command=lambda:button.configure(text='Complete'))
button.pack(pady=40)
root.update()
field.focus_force()
results=[]
def worker():
    results.append(vision.perform('type','orbit'))
    results.append(vision.perform('click','practice'))
    results.append(vision.perform('observe',''))
    root.after(0,root.quit)
root.after(400,lambda:threading.Thread(target=worker,daemon=True).start())
root.after(45000,root.quit)
root.mainloop()
assert field.get()=='orbit' and button['text']=='Complete' and 'Complete' in results[-1],results
print('Real virtual-display typing, OCR click and feedback passed')
root.destroy()

# Run a second task through the same pinned-window adapter used by Live.
from flight import Runner,parse
from target import Desktop
root=tk.Tk()
root.title('VaaniOrbit test window')
root.geometry('680x460+30+40')
root.configure(bg='white')
field=tk.Entry(root,font=('Sans',30),width=20)
field.pack(pady=50)
button=tk.Button(root,text='Practice',font=('Sans',32),command=lambda:button.configure(text='Complete'))
button.pack(pady=40)
root.update()
field.focus_force()
events=[]
def exercise():
    try:
        desktop=Desktop()
        runner=Runner(desktop,lambda msg,pt:events.append(msg),threading.Event())
        runner.run(parse('type hello then click practice then wait for complete'))
    finally:root.after(0,root.quit)
root.after(500,lambda:threading.Thread(target=exercise,daemon=True).start())
root.after(40000,root.quit)
root.mainloop()
assert field.get()=='hello' and button['text']=='Complete' and 'Verified · complete' in events,events
print('Pinned-window automation passed',events)
root.destroy()
