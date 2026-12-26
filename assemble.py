"""Assemble the separate browser extension from its source map."""
from pathlib import Path
import json
import zipfile

if __name__ == '__main__':
    with zipfile.ZipFile('extension.zip','w',zipfile.ZIP_DEFLATED) as out:
        for name,target in json.loads(Path('source_layout.json').read_text()).items():
            if Path(name).name!=name or target!='extension/'+name:
                raise ValueError('Invalid extension path')
            out.write(name)
