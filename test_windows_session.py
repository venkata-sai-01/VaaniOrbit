import asyncio
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import unittest

from live_coach import stream
from vaaniqora import command, speech
from freefall.cli import build_parser, _config_from_args


class Routes(unittest.TestCase):
    def test_speech_models(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'local.toml'
            path.write_text('partial_every_s = 0.75\n')
            for spec in ('whisper:small','whisper:turbo','deepseek:asr','gemini:example','openai:example'):
                args=build_parser().parse_args(command('voice','',False,str(path),td,'te',stt=spec))
                cfg=_config_from_args(args)
                self.assertEqual((cfg.partial_every_s,cfg.stt,cfg.stt_language),(.75,spec,'te'))
                self.assertFalse(args.live or args.no_confirm or args.yes_live)
        for spec in ('','off','--live','gemini:bad value','http://example.org'):
            with self.assertRaises(ValueError):speech(spec)

    def test_gui(self):
        import windows_panel
        import tkinter as tk
        with patch.object(tk.Tk,'mainloop',lambda self:self.destroy()):
            self.assertEqual(windows_panel.panel(lambda _:self.fail('Unexpected start')),0)


class Conversation(unittest.IsolatedAsyncioTestCase):
    async def test_duplex(self):
        class Session:
            async def send_audio(self,data,sample_rate):
                seen.append((data,sample_rate))
            async def send_audio_end(self):seen.append('end')
            async def recv_message(self):
                await asyncio.Event().wait()
        async def samples():
            yield b'00',16000
        seen=[]
        with patch('live_coach.snapshot',side_effect=AssertionError('Unexpected capture')):
            await asyncio.wait_for(stream(Session(),samples()),2)
        self.assertEqual(seen,[(b'00',16000),'end'])

    async def test_screen_and_stop(self):
        got=asyncio.Event()
        async def samples():
            await asyncio.Event().wait()
            yield b'',16000
        class Session:
            async def send_frame(self,frame):
                got.set()
                return True
            async def recv_message(self):await asyncio.Event().wait()
        with patch('live_coach.snapshot',return_value=SimpleNamespace(jpeg=b'frame')):
            task=asyncio.create_task(stream(Session(),samples(),True))
            await asyncio.wait_for(got.wait(),3)
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):await task

if __name__=='__main__':unittest.main()
