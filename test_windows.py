"""Windows import and offline optical recognition smoke test on generated pixels."""
from PIL import Image,ImageDraw,ImageFont
import sys
if sys.platform!='win32':raise SystemExit('Run on Windows')
import win32api,win32gui,pyautogui,live
from flight import rapid_words
image=Image.new('RGB',(600,240),'white')
draw=ImageDraw.Draw(image)
draw.text((120,90),'Practice',font=ImageFont.truetype('arial.ttf',44),fill='black')
labels=rapid_words(image)
assert any(word.casefold()=='practice' for word,x,y in labels),labels
print('Windows native dependencies and offline OCR passed',labels)

# Never drive a user's own display. Only run on an ephemeral GitHub-hosted VM.
import os
if os.getenv('GITHUB_ACTIONS')=='true' and os.getenv('RUNNER_ENVIRONMENT')=='github-hosted':
    import tkinter as tk
    import threading
    from flight import Runner,parse
    from target import Desktop
    root=tk.Tk()
    root.title('VaaniOrbit isolated window')
    root.geometry('600x410+25+35')
    root.configure(bg='white')
    root.attributes('-topmost',True)
    field=tk.Entry(root,font=('Arial',28),width=18,insertbackground='#e8e8e8',highlightthickness=2,highlightcolor='#14746a')
    field.pack(pady=45)
    button=tk.Button(root,text='Practice',font=('Arial',26),command=lambda:button.configure(text='Complete'))
    button.pack(pady=35)
    root.update()
    field.focus_force()
    root.update()
    hwnd=win32gui.GetParent(root.winfo_id())
    results=[]
    def exercise():
        try:
            d=Desktop()
            assert d.window==hwnd and d.name=='VaaniOrbit isolated window','The practice window is not active.'
            def scan(image):
                items=rapid_words(image)
                print('Practice OCR',items,'cursor',d.position(),flush=True)
                return items
            print('Window rectangle',d.box,'pointer',d.position(),flush=True)
            run=Runner(d,lambda message,pt:results.append(message),threading.Event(),scan=scan)
            run.run(parse('type hello then click practice then wait for complete'))
        except Exception:
            import traceback
            traceback.print_exc()
        finally:
            root.after(0,root.quit)
    root.after(650,lambda:threading.Thread(target=exercise,daemon=True).start())
    root.after(55000,root.quit)
    root.mainloop()
    print('Windows practice events',results)
    assert field.get()=='hello' and button['text']=='Complete' and 'Verified · complete' in results
    root.destroy()
