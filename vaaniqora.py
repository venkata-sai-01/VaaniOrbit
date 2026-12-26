"""Launch the packaged upstream desktop loop with explicit consent."""
from pathlib import Path
import sys
import tempfile

def command(kind,task,live,config,runs,language="auto"):
    if kind not in ('voice','text') or (kind=='text' and not task.strip()):
        raise ValueError('Choose voice or supply a task.')
    args=['run','--config',config,'--provider','ollama:qwen2.5vl:3b',
          '--decider','local','--runs-dir',runs,'--live' if live else '--dry-run']
    if kind=='voice':
        if language not in ('auto','en','hi','te'):
            raise ValueError('Unsupported language')
        return args+['--voice','--stt','whisper:small','--stt-language',language]
    tasks=[line.strip() for line in task.splitlines() if line.strip()]
    if not 1<=len(tasks)<=5:
        raise ValueError('Enter up to five tasks.')
    return args+['--text='+line for line in tasks]

def main():
    if sys.platform not in ('win32','darwin'):
        raise SystemExit('Use orbit_session.py on Linux.')
    from freefall.cli import main as run
    print('Vaaniqora / Full desktop · Freefall engine')
    print('Close sensitive windows. This mode observes the whole desktop. Use a clean local configuration.')
    choice=input('[1] Voice  [2] Type  [3] Install local Whisper  [4] Doctor  [5] Task queue  [Enter] Exit > ').strip()
    if choice=='3':
        return run(['speech-model','install','whisper:small'])
    if choice=='4':
        return run(['doctor','--stt','whisper:small'])
    if choice not in ('1','2','5'):
        return 0
    kind='voice' if choice=='1' else 'text'
    language='auto'
    task=''
    if kind=='voice':
        language=input('Language en / te / hi or Enter for auto > ').strip().lower() or 'auto'
        if language not in ('en','te','hi','auto'):
            print('Unsupported language. Cancelled.')
            return 2
    else:
        tasks=[]
        for i in range(5 if choice=='5' else 1):
            line=input(f'Task {i+1} (blank to finish) > ').strip()
            if not line:break
            tasks.append(line)
        if not tasks:return 0
        task='\n'.join(tasks)
        print('Review the tasks in order:')
        for i,line in enumerate(tasks,1):print(i,line)

    mode=input('Preview or live control? Enter preview, live or press Enter to cancel > ').strip()
    if mode not in ('preview','live'):
        return 0
    print('Double Escape stops live control. Ctrl+C exits the loop.')
    with tempfile.TemporaryDirectory(prefix='vaaniqora-') as folder:
        config=Path(folder)/'local.toml'
        config.write_text('',encoding='utf8')
        return run(command(kind,task,mode=='live',str(config),folder,language))

if __name__=='__main__':
    raise SystemExit(main())
