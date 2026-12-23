"""Read-only screen coaching across individual displays. No frames written to disk."""
import argparse
import base64
import io
import time
import assistant_core

def observe(index,goal,provider,count):
    import mss
    from PIL import Image,ImageChops
    previous=None
    with mss.mss() as session:
        monitors=session.monitors
        for n,m in enumerate(monitors[1:],1):
            print(n,m['width'],'x',m['height'],'at',m['left'],m['top'])
        if index is None:return
        if not 1<=index<len(monitors):raise ValueError('Unknown monitor')
        if input(f'Send up to {count} frames from monitor {index} to local {provider}? Type SHARE: ')!='SHARE':return
        for i in range(count):
            if i:time.sleep(4)
            shot=session.grab(monitors[index])
            frame=Image.frombytes('RGB',shot.size,shot.rgb)
            frame.thumbnail((1024,1024))
            sample=frame.resize((128,96)).convert('L')
            if previous is not None and not ImageChops.difference(previous,sample).getbbox():
                print('Unchanged')
                continue
            buffer=io.BytesIO()
            frame.save(buffer,format='JPEG',quality=82)
            try:
                result=assistant_core.ask(goal,base64.b64encode(buffer.getvalue()).decode(),provider)
                print(''.join(c for c in result['summary'] if c.isprintable() or c=='\n'))
                if result['point']:print('Marker in thousandths of the selected screen',result['point'])
                previous=sample
            except (OSError,ValueError,RuntimeError):
                print('Analysis unavailable. Check your model. The next sample will retry.')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--monitor',type=int)
    p.add_argument('--count',type=int,choices=range(1,31),default=1)
    p.add_argument('--model',choices=['qwen2.5vl:3b','gemma3:4b','ui-tars','paddle','florence'],default='qwen2.5vl:3b')
    p.add_argument('--goal',default='Explain the visible interface and suggest one next step.')
    a=p.parse_args()
    try:observe(a.monitor,a.goal,a.model,a.count)
    except KeyboardInterrupt:print('Stopped')
