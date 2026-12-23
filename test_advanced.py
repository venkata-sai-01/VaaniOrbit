"""Exercise the advanced browser UI against a real loopback server with fictional data."""
import socket,threading,time
import uvicorn
from gateway import app
from playwright.sync_api import sync_playwright,expect
from memory_sync import counts

assert counts([('time','note'),('time','private text')])=={'note':1}
with socket.socket() as sock, sync_playwright() as pw:
    sock.bind(('127.0.0.1',0))
    app.state.authority='127.0.0.1:'+str(sock.getsockname()[1])
    server=uvicorn.Server(uvicorn.Config(app,log_level='error'))
    thread=threading.Thread(target=server.run,kwargs={'sockets':[sock]},daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started:break
            time.sleep(.05)
        browser=pw.chromium.launch()
        page=browser.new_page()
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://'+app.state.authority)
        page.set_input_files('#cv',{'name':'demo.txt','mimeType':'text/plain','buffer':b'Python SQL JavaScript'})
        expect(page.locator('#skills')).to_have_value('Python, JavaScript, SQL')
        page.fill('#listing','BCA 2027 Bengaluru. Python. 5 LPA.')
        page.click('#graph')
        expect(page.locator('#progress')).to_contain_text('Potential match',timeout=20000)
        page.fill('#salary','6')
        page.click('#graph')
        expect(page.locator('#progress')).to_contain_text('Below pay threshold')
        page.click('#resetJob')
        assert not page.input_value('#cv') and not errors,errors
        browser.close()
    finally:
        server.should_exit=True
        thread.join(5)
