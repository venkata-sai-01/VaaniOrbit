"""Optional loopback-only studio with speech and document support."""
import asyncio
import io
import json
import socket
import sys
import threading
import webbrowser

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, PlainTextResponse, Response
import assistant_core
import career
import devices
import orbit

app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None)
app.state.authority = '127.0.0.1:8612'


def local(headers):
    return (headers.get('host') == app.state.authority and
            headers.get('origin') == 'http://' + app.state.authority)


@app.middleware('http')
async def protect(request, call_next):
    h = request.headers
    if h.get('host') != app.state.authority or (request.method != 'GET' and
        (not local(h) or h.get('x-vaaniorbit') != 'reviewed')):
        return PlainTextResponse('Local requests only', 403)
    if request.method == 'POST':
        size = h.get('content-length', '')
        if not size.isdigit() or len(size)>8 or not 0<int(size)<=5500000:
            return PlainTextResponse('Check request size', 413)
    r = await call_next(request)
    r.headers['Cache-Control'] = 'no-store'
    r.headers['Content-Security-Policy'] = ("default-src 'none'; style-src 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; connect-src 'self' ws://" + app.state.authority +
        "; media-src blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
    return r


@app.get('/')
def home():
    page = orbit.PAGE.read_text(encoding='utf8')
    for flag in ['bridge','advanced','control','history']:
        if flag in ('bridge','advanced') or '--'+flag in sys.argv:
            page = page.replace(f'data-{flag}="off"',f'data-{flag}="on"')
    return HTMLResponse(page)


@app.get('/{asset}')
def assets(asset: str):
    if asset not in ('jobs.js','model.js','studio.js','extra.js'):
        return Response(status_code=404)
    return Response(orbit.PAGE.with_name(asset).read_bytes(), media_type='application/javascript')


@app.post('/run')
def run(body: dict):
    try:
        return PlainTextResponse(orbit.execute(body['action'],body['value']))
    except Exception:
        return PlainTextResponse('Action stopped. Check focus and optional packages.',400)


@app.post('/analyze')
def analyze(body: dict):
    try:
        return assistant_core.ask(body['goal'],body.get('frame',''),body.get('provider',assistant_core.MODEL))
    except Exception:
        return PlainTextResponse('Check provider, model files and local server.',503)


@app.post('/history')
def history(body: dict):
    if '--history' not in sys.argv:
        return Response(status_code=403)
    return assistant_core.history(body.get('kind',''))


@app.post('/voice/{language}')
async def listen(language: str, request: Request):
    try:
        audio = await request.body()
        return {'text':await asyncio.to_thread(devices.transcribe,audio,language)}
    except Exception:
        return PlainTextResponse('Check faster-whisper and the selected model.',503)


@app.post('/speak')
def speak(body: dict):
    try:
        return Response(devices.speak(body['text']),media_type='audio/wav')
    except Exception:
        return PlainTextResponse('Check Piper, VAANI_PIPER and the note length.',503)


@app.post('/resume/{kind}')
async def resume(kind: str, request: Request):
    try:
        data = await request.body()
        if len(data)>5000000:
            raise ValueError()
        doc = await asyncio.to_thread(career.extract_document,io.BytesIO(data),kind)
        return {'skills':career.skills_in(doc)}
    except Exception:
        return PlainTextResponse('Choose a text-based PDF, DOCX or TXT under 5 MB.',400)


@app.websocket('/events')
async def events(ws: WebSocket):
    if not local(ws.headers):
        await ws.close(code=1008)
        return
    await ws.accept()
    try:
        while True:
            msg = await ws.receive_text()
            if len(msg)>70000:
                await ws.close(code=1009)
                return
            body = json.loads(msg)
            if body.get('type')=='ping':
                await ws.send_json({'type':'ready'})
                continue
            if body.get('type')!='compare':
                await ws.close(code=1008)
                return
            await ws.send_json({'type':'progress','text':'Matching local résumé keywords'})
            try:
                state = dict(listing=str(body['listing'])[:40000],resume=str(body['skills'])[:10000],
                             minimum=float(body['minimum']),location='Bengaluru')
                if not 0<=state['minimum']<1000:
                    raise ValueError()
                result = await asyncio.to_thread(lambda: career.workflow().invoke(state))
                await ws.send_json({'type':'result','matched':result['matched'],'reasons':result['reasons']})
            except Exception:
                await ws.send_json({'type':'error','text':'Check LangGraph and the salary field.'})
    except (WebSocketDisconnect,ValueError,AttributeError):
        pass


if __name__=='__main__':
    import uvicorn
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        app.state.authority = '127.0.0.1:'+str(s.getsockname()[1])
        url = 'http://'+app.state.authority
        print('Studio at',url,flush=True)
        threading.Timer(1.0,lambda:webbrowser.open(url)).start()
        config = uvicorn.Config(app,log_level='warning',access_log=False,ws_max_size=100000)
        uvicorn.Server(config).run(sockets=[s])
