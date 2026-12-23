"""Exercises the real model on generated fixtures. No desktop is captured."""
from PIL import Image,ImageDraw
from io import BytesIO
from assistant_core import ask,base64
import time

for color in ('red','blue'):
    image=Image.new('RGB',(480,320),'white')
    ImageDraw.Draw(image).rectangle((100,40,380,280),fill=color)
    buf=BytesIO()
    image.save(buf,format='JPEG')
    start=time.monotonic()
    answer=ask('What color is the large rectangle? Answer with just the English color name in summary. Use empty arrays for point and actions.',base64.b64encode(buf.getvalue()).decode())
    print('Color check',color,answer,round(time.monotonic()-start,2),'seconds')
    assert color in answer['summary'].lower() and not answer['actions']
