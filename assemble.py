"""Recreate the Android and browser source trees from the browsable source files."""
from pathlib import Path
import json
import zipfile
import shutil

def assemble(destination):
    root=Path(destination).resolve()
    table=json.loads(Path('source_layout.json').read_text())
    for source,target in table.items():
        out=(root/target).resolve()
        if out.is_relative_to(root) and Path(source).name==source and target.startswith(('VaaniOrbit/','extension/')):
            out.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,out)
        else:raise ValueError('Invalid source layout')
    for folder,name in [('VaaniOrbit','VaaniOrbit.zip'),('extension','VaaniOrbit-Browser-0.5.zip')]:
        with zipfile.ZipFile(root/name,'w',zipfile.ZIP_DEFLATED) as z:
            for p in sorted((root/folder).rglob('*')):
                if p.is_file():z.write(p,p.relative_to(root if folder=='VaaniOrbit' else root/folder))
if __name__=='__main__':assemble('assembled')
