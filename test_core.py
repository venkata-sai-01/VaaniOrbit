import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import assistant_core as core

class Core(unittest.TestCase):
    def test_guard(self):
        good=dict(summary="Open files",actions=["files"],point=[10,200])
        self.assertEqual(core.validate(good),good)
        for change in [dict(actions=['submit']),dict(actions=['click']),dict(point=[-1,0]),
                       dict(point=[0,True]),dict(actions=['files']*6),dict(script="x"),dict(summary='')]:
            self.assertRaises(ValueError,core.validate,dict(good,**change))
        self.assertRaises(ValueError,core.ask,'read','YWJj')
    def test_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'db'
            core.history('note',path)
            core.history('private text',path)
            self.assertEqual([x[1] for x in core.history(location=path)],['note'])
            self.assertEqual(core.history('clear',path),[])
    def test_api(self):
        with patch('assistant_core.http.client.HTTPConnection') as connection:
            r=connection.return_value.getresponse.return_value
            r.status=200
            r.read.return_value=core.json.dumps({'message':{'content':core.json.dumps(dict(summary='Hello',actions=[],point=[]))}})
            self.assertEqual(core.ask('hello')['summary'],'Hello')
            connection.assert_called_once_with('127.0.0.1',11434,timeout=115)

if __name__=='__main__':
    unittest.main()
