import http.client
import json
import threading
import unittest
from unittest.mock import patch
import orbit as vp


class TestPilot(unittest.TestCase):
    def test_platforms(self):
        with patch("shutil.which", return_value="/bin/app"):
            for os in vp.APPS:
                for app in ("files", "calculator", "editor"):
                    self.assertTrue(vp.launch_args(app, os))
        with patch("shutil.which", return_value=None):
            self.assertRaises(OSError, vp.launch_args, "editor", "Linux")

    def test_control(self):
        self.assertRaises(ValueError, vp.execute, "click", "practice")
        self.assertRaises(ValueError, vp.vision.locate, [], "test")
        self.assertRaises(ValueError, vp.vision.locate, [("Test",1,2),("test",3,4)], "test")
        self.assertEqual(vp.vision.locate([("Next",2,5)], "next"),(2,5))

    def test_requests(self):
        with vp.server() as srv, patch("subprocess.Popen") as launch, patch("webbrowser.open_new_tab",return_value=True) as browse:
            threading.Thread(target=srv.serve_forever, daemon=True).start()

            def send(action, value="", origin=None):
                conn = http.client.HTTPConnection(srv.authority, timeout=4)
                conn.request("POST", "/run", json.dumps(dict(action=action,value=value)),
                             {"Content-Type":"application/json","X-VaaniOrbit":"reviewed",
                              "Origin":origin or "http://"+srv.authority})
                with conn.getresponse() as response:
                    response.read()
                    conn.close()
                    return response.status
            for _ in range(10):
                self.assertEqual(send("files",origin="https://example.org"),403)
            self.assertEqual(send("open anything"),400)
            self.assertEqual(send("editor","hello"),400)
            self.assertEqual(send("search","x"*241),400)
            launch.assert_not_called()
            self.assertEqual(send("files"),200)
            launch.assert_called_once_with(vp.launch_args("files",vp.platform.system()),shell=False)
            self.assertEqual(send("search","one & two"),200)
            browse.assert_called_once_with("https://www.google.com/search?q=one+%26+two")
            srv.shutdown()


if __name__ == "__main__":
    unittest.main()

