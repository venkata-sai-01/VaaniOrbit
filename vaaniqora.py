"""Launch the packaged upstream desktop loop with explicit consent."""
from pathlib import Path
import sys
import re
import asyncio
import wave
import tempfile

DEFAULT = "ollama:qwen2.5vl:3b"

def profile(planner, checker, turns):
    if not re.fullmatch(r"(ollama|openai|anthropic|gemini|openrouter):[A-Za-z0-9][A-Za-z0-9._:/-]{0,120}",planner):
        raise ValueError("Use a supported provider:model identifier.")
    if checker!="local" and not re.fullmatch(r"structured:ollama:[A-Za-z0-9][A-Za-z0-9._:/-]{0,120}",checker):
        raise ValueError("Use local or structured:ollama:model for checks.")
    if not turns.isdecimal() or not 1<=int(turns)<=20:
        raise ValueError("Choose 1 to 20 turns.")
    return planner,checker,str(int(turns))

def speech(spec):
    if spec in ('whisper:small','whisper:turbo','deepseek:asr') or re.fullmatch(r'(openai|gemini):[a-zA-Z0-9_.-]{1,100}',spec):
        return spec
    raise ValueError('Choose a supported transcription model.')

def command(kind,task,live,config,runs,language="auto",planner=DEFAULT,checker="local",turns=None,recording=None,stt="whisper:small"):
    planner,checker,limit=profile(planner,checker,turns or ("10" if live else "6"))
    if kind not in ('voice','text') or (kind=='text' and not task.strip()):
        raise ValueError('Choose voice or supply a task.')
    args=['run','--config',config,'--provider',planner,
          '--decider',checker,'--max-turns',limit,'--runs-dir',runs,'--live' if live else '--dry-run']
    if recording is not None:
        if kind!='voice' or live:
            raise ValueError("Recordings are preview only.")
        with wave.open(str(recording),"rb") as wav:
            if wav.getparams()[:3]!=(1,2,16000) or not 0<wav.getnframes()<=960000:
                raise ValueError("Use a mono 16 kHz PCM16 WAV up to 60 seconds.")
        args+=['--voice-file='+str(Path(recording).resolve())]
    if kind=='voice':
        if language not in ('auto','en','hi','te'):
            raise ValueError('Unsupported language')
        return args+([] if recording is not None else ['--voice'])+['--stt',speech(stt),'--stt-language',language]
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
    choice=input('[1] Voice  [2] Type  [3] Install local Whisper  [4] Doctor  [5] Task queue  [6] Preview WAV  [7] Gemini Live coach  [8] Windows panel  [Enter] Exit > ').strip()
    if choice=='7':
        from live_coach import coach
        try:
            return asyncio.run(coach())
        except KeyboardInterrupt:
            return 0
        except Exception as exc:
            print('Coach stopped.',type(exc).__name__,'Check the key, model availability, microphone and network.')
            return 1
    if choice=='8' and sys.platform=='win32':
        from windows_panel import panel
        return panel(run)
    if choice=='3':
        return run(['speech-model','install','whisper:small'])
    if choice=='4':
        return run(['doctor','--stt','whisper:small'])
    if choice not in ('1','2','5','6'):
        return 0
    kind='voice' if choice in ('1','6') else 'text'
    language='auto'
    stt='whisper:small'
    interval='1.0'
    recording=input('WAV path > ').strip().strip(chr(34)) if choice=='6' else None
    task=''
    if kind=='voice':
        stt=speech(input('Speech model [whisper:small, whisper:turbo, deepseek:asr, openai:model or gemini:model] > ').strip() or stt)
        interval=input('Partial transcript interval in seconds [0.5, 1 or 2] > ').strip() or '1'
        if interval not in ('0.5','1','2'):
            raise ValueError('Invalid interval.')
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

    model=input("Vision planner [Enter for "+DEFAULT+"] > ").strip() or DEFAULT
    checker=input("Decision engine [Enter for local or structured:ollama:model] > ").strip() or "local"
    limit=input("Turns per task [1–20, Enter for default] > ").strip()
    profile(model,checker,limit or '6')
    if not model.startswith('ollama:') or not stt.startswith('whisper:') or 'cloud' in (model+checker).lower():
        print('Hosted planning may send screenshots and tasks. Hosted speech sends audio, including partial clips. Charges may apply.',model,stt,checker)
        if input("Type SHARE to continue > ").strip()!="SHARE":
            return 0
    mode='preview' if recording is not None else input('Preview or live control? Enter preview, live or press Enter to cancel > ').strip()
    if mode not in ('preview','live'):
        return 0
    print('Double Escape stops live control. Ctrl+C exits the loop.')
    with tempfile.TemporaryDirectory(prefix='vaaniqora-') as folder:
        config=Path(folder)/'local.toml'
        config.write_text(f'partial_every_s = {float(interval)}\n',encoding='utf8')
        return run(command(kind,task,mode=='live',str(config),folder,language,model,checker,limit,recording,stt))

if __name__=='__main__':
    try:
        raise SystemExit(main())
    except (ValueError,OSError,wave.Error,EOFError) as err:
        raise SystemExit(f'Session cancelled. {err}')
