import unittest,threading,time
from unittest.mock import patch,Mock
from types import SimpleNamespace
from PIL import Image
from observe import watch
from live import record


class Streams(unittest.TestCase):
    def test_capture(self):
        d=Mock()
        d.grab.return_value=Image.new('RGB',(320,240),'white')
        reports=[]
        def emit(k,v):reports.append(k)
        watch(None,emit,threading.Event(),lambda _:d,lambda _: [('Next',80,55)],.65)
        d.close.assert_called_once()
        self.assertGreater(d.grab.call_count,3)
        self.assertIn('advice',reports)
        self.assertIn('image',reports)

    def test_cancel(self):
        d=Mock()
        stop=threading.Event()
        stop.set()
        watch(None,Mock(),stop,lambda _:d)
        d.grab.assert_not_called()
        d.close.assert_called_once()

    def test_interruption(self):
        stop=threading.Event()
        received=[]
        class Stream:
            def __init__(self,callback,**kw):self.callback=callback
            def __enter__(self):
                for v in [0]*5+[450]*7+[0]*11:
                    self.callback(v.to_bytes(2,'little')*640,640,None,SimpleNamespace(input_overflow=False))
            def __exit__(self,*args):pass
        def transcribe(*args):
            self.assertEqual(received,['paused'])
            stop.set()
            return 'point practice'
        with patch.dict('sys.modules',sounddevice=SimpleNamespace(RawInputStream=Stream)),patch('devices.whisper'),patch('devices.transcribe',side_effect=transcribe):
            record(stop,'en',received.append,lambda:received.append('paused'))
        self.assertEqual(received,['paused'])


if __name__=='__main__':unittest.main()
