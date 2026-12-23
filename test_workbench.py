from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch
from docx import Document
from openpyxl import load_workbook
from pptx import Presentation
from workbench import office,advise

with TemporaryDirectory() as tmp:
    dest=office('Notes\nPython and SQL\n=1+1',Path(tmp)/'demo')
    assert Document(dest/'Report.docx').paragraphs[1].text=='Python and SQL'
    assert len(Presentation(dest/'Briefing.pptx').slides)==3
    sheet=load_workbook(dest/'Sections.xlsx').active
    assert sheet['B3'].data_type=='s' and sheet['C2'].value==3 and len(sheet._charts)==1
    try:office('Test\nSecond',dest)
    except FileExistsError:pass
    else:raise AssertionError('Existing output overwritten')
with patch('http.client.HTTPConnection') as conn:
    response=conn.return_value.getresponse.return_value
    response.status=200
    response.read.return_value=b'{"choices":[{"message":{"content":"example"}}]}'
    assert advise('print(1)','llama.cpp')=='example'
    response.read.return_value=b'{"message":{"content":"example"}}'
    assert advise('print(1)','deepseek-r1:7b')=='example'
print('Office round trip and local API contracts passed.')
