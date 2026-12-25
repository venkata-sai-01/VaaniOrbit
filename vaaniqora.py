"""Launch the packaged upstream desktop loop with explicit consent."""
from pathlib import Path
import sys
import tempfile

def command(kind,task,live,config,runs):
    if kind not in ('voice','text') or (kind=='text' and not task.strip()):
        raise ValueError('Choose voice or supply a task.')
    args=['run','--config',config,'--provider','ollama:qwen2.5vl:3b',
          '--decider','local','--runs-dir',runs,'--live' if live else '--dry-run']
    return args+(['--voice','--stt','whisper:small'] if kind=='voice' else ['--text',task])

def main():
    if sys.platform not in ('win32','darwin'):
        raise SystemExit('Use orbit_session.py on Linux.')
    from freefall.cli import main as run
    print('Vaaniqora / Full desktop · Freefall engine')
    print('Close sensitive windows. This mode observes the whole desktop. Use a clean local configuration.')
    choice=input('[1] Voice  [2] Type  [3] Install local Whisper  [4] Doctor  [Enter] Exit > ').strip()
    if choice=='3':
        return run(['speech-model','install','whisper:small'])
    if choice=='4':
        return run(['doctor','--stt','whisper:small'])
    if choice not in ('1','2'):
        return 0
    kind='voice' if choice=='1' else 'text'
    task=input('Instruction > ') if kind=='text' else ''
    mode=input('Preview or live control? Enter preview, live or press Enter to cancel > ').strip()
    if mode not in ('preview','live'):
        return 0
    print('Double Escape stops live control. Ctrl+C exits the loop.')
    with tempfile.TemporaryDirectory(prefix='vaaniqora-') as folder:
        config=Path(folder)/'local.toml'
        config.write_text('',encoding='utf8')
        return run(command(kind,task,mode=='live',str(config),folder))

if __name__=='__main__':
    raise SystemExit(main())
