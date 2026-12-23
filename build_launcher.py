"""Prepare a self-contained React page and native icon for Cargo."""
import shutil
import sys
import subprocess
from pathlib import Path
from PIL import Image,ImageDraw
Path('dist').mkdir(exist_ok=True)
Path('icons').mkdir(exist_ok=True)
icon=Image.new('RGBA',(256,256),(16,57,50,255))
canvas=ImageDraw.Draw(icon)
for x,h in enumerate([46,95,160,105,66]):
    canvas.rounded_rectangle((50+34*x,128-h/2,66+34*x,128+h/2),8,fill=(197,251,137,255))
icon.save('icons/icon.png')
icon.save('icons/icon.ico')
shutil.copyfile('launcher.html','dist/index.html')
subprocess.run([shutil.which('npm'),'install','--no-save','react@19','react-dom@19','esbuild@0.25.12'],check=True)
subprocess.run([str(Path('node_modules/.bin/esbuild.cmd' if sys.platform=='win32' else 'node_modules/.bin/esbuild').resolve()),'launcher.jsx','--bundle','--minify','--outfile=dist/app.js'],check=True)
