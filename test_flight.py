"""Deterministic feedback, cancellation and approval tests."""
import threading
import unittest
from unittest.mock import Mock,patch
from flight import Runner,Halt,parse,suggest


class Tests(unittest.TestCase):
    def setUp(self):
        self.desktop=Mock()
        self.desktop.position.return_value=(20,20)
        self.desktop.move.return_value=(20,20)
        self.event=threading.Event()
        self.event.wait=lambda s:self.event.is_set()
        self.read=Mock()
        self.runner=Runner(self.desktop,Mock(),self.event,self.read)
        self.target=[('Practice',10,10)]

    def test_invalid(self):
        for cmd in ['click submit','type a\nb','click next then type hello','run calc','click delete']:
            self.assertRaises(ValueError,parse,cmd)

    def test_success(self):
        self.read.side_effect=[[],self.target,self.target,[],[('Complete',10,10)]]
        self.runner.run(parse('click practice then wait for complete'))
        self.desktop.click.assert_called_once()

    def test_no_repeat(self):
        self.read.return_value=self.target
        self.assertRaises(Halt,self.runner.run,parse('click practice'))
        self.desktop.click.assert_called_once()

    def test_unstable(self):
        for other in [self.target*2,[('Practice',95,95)]]:
            self.read.side_effect=[self.target,other]
            self.assertRaises(Halt,self.runner.run,parse('click practice'))
        self.desktop.click.assert_not_called()

    def test_transient_ocr(self):
        self.read.side_effect=[self.target,self.target+[('caret',1,1)],self.target,[('Complete',10,10)]]
        self.runner.run(parse('click practice'))
        self.desktop.click.assert_called_once()

    def test_persistent_change(self):
        self.read.side_effect=[self.target]+[self.target+[('changed',1,1)]]*4
        self.assertRaises(Halt,self.runner.run,parse('click practice'))
        self.desktop.click.assert_not_called()

    def test_stop(self):
        self.read.side_effect=lambda image:self.event.set() or self.target
        self.assertRaises(Halt,self.runner.run,parse('click practice'))
        self.desktop.move.assert_not_called()

    def test_takeover(self):
        self.desktop.position.side_effect=[(20,20),(45,50)]
        self.assertRaises(Halt,self.runner.run,parse('type hello'))
        self.desktop.write.assert_not_called()

    def test_model(self):
        import json
        with patch('http.client.HTTPConnection') as conn:
            r=conn.return_value.getresponse.return_value
            r.status=200
            for command in ['click next','type password','click pay']:
                r.read.return_value=json.dumps(dict(message=dict(content=json.dumps(dict(command=command)))))
                if command=='click next':
                    self.assertEqual(suggest('next',None,'qwen3:4b'),parse(command))
                else:self.assertRaises(ValueError,suggest,'next',None,'qwen3:4b')


class PreviewTests(unittest.TestCase):
    def test_offline(self):
        from intent import preview
        for text in ['please locate the next button','can you highlight next for me?', 'show me the next label now', 'kindly find next']:
            self.assertEqual(preview(text),parse('point next'))
        for text in ['can you describe my window?', 'please read this screen', 'inspect the window now', 'kindly scan my screen']:
            self.assertEqual(preview(text),parse('read screen'))
        for text in ['do not locate next','show next and help','delete next','read next','highlight screen','send next','find next click','show me help then delete']:
            self.assertRaises(ValueError,preview,text)


if __name__=='__main__':unittest.main()
