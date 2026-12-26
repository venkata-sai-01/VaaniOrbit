"""Compact Windows launcher. The engine retains control of all approval prompts."""
import tempfile
from pathlib import Path
from vaaniqora import command, DEFAULT


def panel(run):
    import tkinter as tk
    from tkinter import ttk, messagebox
    from freefall.config import load_config
    root=tk.Tk()
    root.title('Vaaniqora  •  Windows')
    root.attributes('-topmost',True)
    root.configure(bg='#16171d',padx=22,pady=18)
    root.columnconfigure(0,weight=1)
    def label(text,size=10,color='#dddde6'):
        tk.Label(root,text=text,bg='#16171d',fg=color,font=('Segoe UI',size),justify='left').grid(sticky='w',pady=4)
    label('Vaaniqora',19,'#ffae78')
    label('Type one task per line, or choose microphone.')
    box=tk.Text(root,height=4,width=44,font=('Segoe UI',11),bg='#282932',fg='white',insertbackground='white',wrap='word')
    box.grid(sticky='ew',pady=6)
    box.focus_set()
    def choose(title,items):
        label(title)
        widget=ttk.Combobox(root,values=items,state='readonly')
        widget.current(0)
        widget.grid(sticky='ew',pady=3)
        return widget
    kind=choose('Input',['Typed tasks','Microphone'])
    lang=choose('Speech language',['auto','te','hi','en'])
    decision=choose('Decision engine',['local','structured:ollama:qwen3:4b'])
    label('Local Qwen vision  •  Full primary display',10,'#ffae78')
    label('Close sensitive windows. Review in the console.\nPress Escape twice during live input to stop.')
    actions=tk.Frame(root,bg='#16171d')
    actions.grid(sticky='ew',pady=10)
    selected=[]
    with tempfile.TemporaryDirectory(prefix='vaaniqora-') as directory:
        config=Path(directory)/'session.toml'
        config.write_text('partial_every_s = 0.75\n')
        if load_config(str(config)).base_url('ollama') not in ('http://localhost:11434/v1','http://127.0.0.1:11434/v1'):
            root.destroy()
            raise ValueError('Use the default local Ollama endpoint for the panel.')
        def begin(live):
            try:
                args=command('voice' if kind.current() else 'text',box.get('1.0','end').strip(),live,
                             str(config),directory,lang.get(),DEFAULT,decision.get())
            except ValueError as exc:
                messagebox.showerror('Check your task',str(exc),parent=root)
                return
            if live and not messagebox.askyesno('Allow desktop input?', 'The engine may click and type across apps. Continue to console review?',parent=root):
                return
            selected.extend(args)
            root.destroy()
        for title,handler in [('Preview',lambda:begin(False)),('Live control…',lambda:begin(True)),('Cancel',root.destroy)]:
            ttk.Button(actions,text=title,command=handler).pack(side='left',padx=4)
        root.mainloop()
        return run(selected) if selected else 0
