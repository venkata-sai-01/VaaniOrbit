"""VaaniOrbit desktop. Start with Python 3.10+ and stop with Ctrl+C."""
import json
import platform
import sys
import vision
import assistant_core
import shutil
import subprocess
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import quote_plus

PAGE = Path(__file__).with_name("index.html")
APPS = {
    "Windows": {"calculator": ["calc.exe"], "editor": ["notepad.exe"], "files": ["explorer.exe"]},
    "Darwin": {"calculator": ["open", "-a", "Calculator"], "editor": ["open", "-a", "TextEdit"], "files": ["open", str(Path.home())]},
    "Linux": {"calculator": ["gnome-calculator", "kcalc", "mate-calc", "xcalc"],
              "editor": ["gnome-text-editor", "gedit", "kate", "mousepad", "xed"],
              "files": ["xdg-open", str(Path.home())]}
}


def launch_args(action, system):
    args = APPS.get(system, {}).get(action)
    if not args:
        raise ValueError("Unsupported action")
    if system == "Linux" and action != "files":
        for app in args:
            if shutil.which(app):
                return [app]
        raise OSError("No matching installed application")
    return args


def execute(action, value):
    if not isinstance(value, str) or len(value) > 240:
        raise ValueError("Invalid input")
    if action in ("observe", "click", "point", "type", "scroll", "halt","drag","shortcut","windows-labels"):
        if "--control" not in sys.argv:
            raise ValueError()
        return vision.perform(action,value)
    if action == "search" and value.strip():
        if not webbrowser.open_new_tab("https://www.google.com/search?q=" + quote_plus(value)):
            raise OSError("Browser unavailable")
        return "Sent search to the default browser"
    if value or not isinstance(action, str):
        raise ValueError("Unsupported input")
    subprocess.Popen(launch_args(action, platform.system()), shell=False)
    return "Launch requested for " + action


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_data(self, status, data, mime="text/plain"):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'unsafe-inline'; script-src 'self' 'unsafe-inline'; connect-src 'self'; media-src blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(data.encode())

    def do_GET(self):
        if self.headers.get("Host")==self.server.authority and self.path in ("/model.js","/studio.js","/jobs.js","/extra.js"):
            return self.send_data(200,PAGE.with_name(self.path[1:]).read_text(encoding="utf-8"),"application/javascript")
        if self.headers.get("Host") != self.server.authority or self.path != "/":
            return self.send_data(404, "Unavailable")
        self.send_data(200, PAGE.read_text(encoding="utf-8").replace('data-history="off"', 'data-history="on"' if "--history" in sys.argv else 'data-history="off"').replace('data-control="off"', 'data-control="on"' if "--control" in sys.argv else 'data-control="off"').replace('data-bridge="off"', 'data-bridge="on"'), "text/html")

    def do_POST(self):
        host = self.server.authority
        if (self.path not in ("/run","/analyze","/history") or self.headers.get("Host") != host or
                self.headers.get("Origin") != "http://" + host or
                self.headers.get("Content-Type") != "application/json" or
                self.headers.get("X-VaaniOrbit") != "reviewed"):
            # Windows can reset the socket on close if the small POST body
            # is still unread. Discard it without interpreting untrusted JSON.
            self.close_connection = True
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if 0 < length <= 4096:
                    self.connection.settimeout(0.5)
                    self.rfile.read(length)
            except (ValueError, OSError):
                pass
            return self.send_data(403, "Request declined")
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= (1650000 if self.path=="/analyze" else 4096):
                raise ValueError()
            body = json.loads(self.rfile.read(size))
            if self.path=="/analyze":
                try:
                    answer=assistant_core.ask(body["goal"],body.get("frame",""),body.get("provider",assistant_core.MODEL))
                    return self.send_data(200,json.dumps(answer),"application/json")
                except Exception:
                    return self.send_data(503,"Local AI unavailable or response invalid. Check Ollama and qwen2.5vl:3b, wait for any pending request, then retry.")
            if self.path=="/history":
                if "--history" not in sys.argv:
                    return self.send_data(403,"Restart with --history to opt in.")
                return self.send_data(200,json.dumps(assistant_core.history(body.get("kind",""))),"application/json")
            result = execute(body["action"], body["value"])
        except Exception:
            return self.send_data(400, "Stopped. Check the app, display permissions, OCR label uniqueness and dependencies.")
        self.send_data(200, result)


def server():
    instance = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    instance.authority = "127.0.0.1:" + str(instance.server_port)
    return instance


if __name__ == "__main__":
    with server() as http:
        url = "http://" + http.authority
        print("VaaniOrbit • Open", url, "• Ctrl+C to stop", flush=True)
        webbrowser.open(url)
        try:
            http.serve_forever()
        except KeyboardInterrupt:
            pass

