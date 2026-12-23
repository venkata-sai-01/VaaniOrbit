import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from gateway import app
from importlib.util import find_spec

class GatewayTests(unittest.TestCase):
    def setUp(self):
        url='http://'+app.state.authority
        self.headers={'Origin':url,'X-VaaniOrbit':'reviewed'}
        self.client=TestClient(app,base_url=url)

    def test_boundaries(self):
        self.assertEqual(self.client.post('/run',json={'action':'files'}).status_code,403)
        self.assertEqual(self.client.get('/gateway.py').status_code,404)
        self.assertIn('data-advanced="on"',self.client.get('/').text)
        self.assertEqual(self.client.post('/history',json={},headers=self.headers).status_code,403)
        self.assertEqual(self.client.post('/run',json={'action':'drag','value':'right'},headers=self.headers).status_code,400)

    def test_speech_contract(self):
        with patch('devices.transcribe',return_value='hello'):
            self.assertEqual(self.client.post('/voice/en',content=b'audio',headers=self.headers).json()['text'],'hello')

    def test_resume(self):
        result=self.client.post('/resume/txt',content=b'Candidate Python and SQL',headers=self.headers)
        self.assertEqual(result.json(),{'skills':['Python','SQL']})

    def test_websocket(self):
        with self.client.websocket_connect('ws://'+app.state.authority+'/events',headers=self.headers) as ws:
            ws.send_json({'type':'ping'})
            self.assertEqual(ws.receive_json()['type'],'ready')
            if find_spec('langgraph'):
                ws.send_json(dict(type='compare',listing='BCA 2027 Bengaluru Python 5 LPA',minimum=4.5,skills='Python SQL'))
                self.assertEqual(ws.receive_json()['type'],'progress')
                self.assertEqual(ws.receive_json()['matched'],['Python'])
if __name__=='__main__':unittest.main()
