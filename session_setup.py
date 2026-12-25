"""Bootstrap from source or use the platform artifact containing the compiled client."""
import hashlib
import tempfile
import zipfile
import os
from pathlib import Path
import shutil
import subprocess
import sys
import venv

root=Path(__file__).resolve().parent
os.chdir(root)
win=sys.platform=='win32'
full='--full' in sys.argv
if not win and not sys.platform.startswith('linux') and not (full and sys.platform=='darwin'):
    raise SystemExit('Use the classic desktop on this OS.')
name='freefall-windows' if win else 'freefall-linux'
binary=name+('.exe' if win else '')
python=root/'.session-env'/('Scripts/python.exe' if win else 'bin/python')
if not python.exists():
    venv.create(root/'.session-env',with_pip=True)
with tempfile.TemporaryDirectory(prefix='orbit-') as tmp:
    source=root
    archive=root/'VaaniOrbit-Sessions.zip'
    if archive.is_file():
        digest=hashlib.sha256(archive.read_bytes()).hexdigest()
        if digest+'  '+archive.name not in (root/'SHA256SUMS.txt').read_text().splitlines():
            raise SystemExit('Sessions archive checksum mismatch. Download a fresh copy.')
        source=Path(tmp)
        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(source)
    if not (source/'clients/Cargo.toml').is_file():
        raise SystemExit('Extract the complete VaaniOrbit Sessions package before setup.')
    if full:
        subprocess.run([python,'-m','pip','install','.[voice,local-stt]'],cwd=source,check=True)
        subprocess.run([python,'-c','from freefall.cli import main; from freefall.audio import local_speech; assert local_speech.runtime_available()'],check=True)
        raise SystemExit(0)
    if not Path(binary).exists():
        if not shutil.which('cargo'):
            raise SystemExit('Install Rust stable and system build tools, or use the matching Sessions artifact.')
        subprocess.run(['cargo','build','--locked','--release','--manifest-path','clients/Cargo.toml','-p',name,'--bin',name,'--target-dir','clients/target'],cwd=source,check=True)
        shutil.copy2(source/'clients'/'target'/'release'/binary,binary)
    if not win:Path(binary).chmod(0o755)
    subprocess.run([python,'-m','pip','install','.', 'sounddevice>=0.5,<1','faster-whisper>=1.1,<2'],cwd=source,check=True)
subprocess.run([python,'orbit_session.py','--demo'],check=True)
print('Ready. Start Sessions with',python,'orbit_session.py')
