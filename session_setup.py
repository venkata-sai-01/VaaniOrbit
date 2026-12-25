"""Bootstrap from source or use the platform artifact containing the compiled client."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

root=Path(__file__).resolve().parent
os.chdir(root)
win=sys.platform=='win32'
if not win and not sys.platform.startswith('linux'):
    raise SystemExit('Use the classic desktop on this OS.')
name='freefall-windows' if win else 'freefall-linux'
binary=name+('.exe' if win else '')
python=root/'.session-env'/('Scripts/python.exe' if win else 'bin/python')
if not python.exists():
    venv.create(root/'.session-env',with_pip=True)
if not Path(binary).exists():
    if not shutil.which('cargo'):
        raise SystemExit('Install Rust stable and system build tools, or use the matching Sessions artifact.')
    subprocess.run(['cargo','build','--locked','--release','--manifest-path','clients/Cargo.toml','-p',name,'--bin',name,'--target-dir','clients/target'],check=True)
    shutil.copy2(root/'clients'/'target'/'release'/binary,binary)
if not win:Path(binary).chmod(0o755)
subprocess.run([python,'-m','pip','install','.', 'sounddevice>=0.5,<1','faster-whisper>=1.1,<2'],check=True)
subprocess.run([python,'orbit_session.py','--demo'],check=True)
print('Ready. Start Sessions with',python,'orbit_session.py')
