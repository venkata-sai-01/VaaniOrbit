"""Exercise the same scripts shipped in the extension, on a fictional local vacancy."""
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

with ZipFile('VaaniOrbit-Chrome-1.2.zip') as archive, sync_playwright() as pw:
    assert archive.read('jobs.js').decode('utf-8').replace('\r\n','\n')==Path('jobs.js').read_text(encoding='utf-8')
    browser=pw.chromium.launch()
    page=browser.new_page()
    page.set_content('''<main>BCA 2027 • Junior developer in Bengaluru. Salary 5-6 LPA. Python and SQL.
    <form onsubmit="window.sent=true;return false">
      <label>Full name<input id="name"></label>
      <label>Email<input type="email" id="mail"></label>
      <label>Mobile<input id="tel" value="keep this"></label>
      <input type="password" id="secret"><input type="hidden" id="hidden">
      <input type="checkbox" id="terms"><button>Submit</button>
    </form></main>''')
    page.add_script_tag(content=archive.read('jobs.js').decode())
    result=page.evaluate("""() => reviewJob(document.body.innerText,'Python, SQL, Rust',4.5)""")
    assert result['candidate'] and result['matched']==['Python','SQL']
    fields={'name':'Example Applicant','email':'example@example.org','phone':'123'}
    assert page.evaluate('(fields)=>fillReviewed(fields)',fields)==['name','email']
    assert page.input_value('#name')==fields['name'] and page.input_value('#mail')==fields['email']
    assert page.input_value('#tel')=='keep this' and not page.input_value('#secret')
    assert not page.is_checked('#terms') and not page.evaluate('Boolean(window.sent)')
    page.set_content('<label>Name<input></label><label>Name<input></label>')
    assert page.evaluate('(fields)=>fillReviewed(fields)',fields)==[]
    import career
    page.set_content('<a href="https://example.org/apply">Apply now</a><label>Email<input type="email"></label>')
    assert career.visible_links(page)==['https://example.org/apply']
    assert career.inspect_form(page,fields)==['email']
    page.route('https://example.org/apply',lambda r:r.fulfill(content_type='text/html',body='<label>Resume<input type=file></label>'))
    page.goto('https://example.org/apply')
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as folder:
        fixture=Path(folder)/'fiction.txt'
        fixture.write_text('Synthetic example')
        assert not career.offer_resume(page,page.url,fixture,lambda _: 'SKIP')
        assert not career.offer_resume(page,'https://example.org/other',fixture,lambda _: 'UPLOAD')
        assert career.offer_resume(page,page.url,fixture,lambda _: 'UPLOAD')
        assert page.locator('input').evaluate('el=>el.files[0].name')=='fiction.txt'
    browser.close()
    print('Fictional listing and form passed. No submission.')

import sys,json
from playwright.sync_api import expect
if sys.platform=='linux':
 with TemporaryDirectory() as tmp,sync_playwright() as pw:
    folder=Path(tmp)/'extension'
    with ZipFile('VaaniOrbit-Chrome-1.2.zip') as archive:archive.extractall(folder)
    manifest=json.loads((folder/'manifest.json').read_text(encoding='utf8'))
    assert 'host_permissions' not in manifest
    for test in [False,True]:
        if test:
            manifest['host_permissions']=['https://example.org/*']
            (folder/'manifest.json').write_text(json.dumps(manifest),encoding='utf8')
        ctx=pw.chromium.launch_persistent_context(str(Path(tmp)/str(test)),channel='chromium',headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream',f'--disable-extensions-except={folder}',f'--load-extension={folder}'])
        worker=ctx.service_workers[0] if ctx.service_workers else ctx.wait_for_event('serviceworker',timeout=20000)
        origin=worker.url.rsplit('/',1)[0]
        panel=ctx.new_page()
        errors=[]
        panel.on('pageerror',lambda err:errors.append(str(err)))
        panel.goto(origin+'/popup.html')
        expect(panel.locator('#talk')).to_be_visible()
        assert panel.evaluate('typeof chrome.sidePanel.open')=='function'
        assert not errors,errors
        if not test:
            panel.goto(origin+'/mic.html')
            panel.evaluate('''() => {
              const original=navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
              navigator.mediaDevices.getUserMedia=async c=>{
                const stream=await original(c);
                window.track=stream.getAudioTracks()[0];
                return stream;
              }
            }''')
            panel.locator('#begin').click()
            expect(panel.locator('#result')).to_contain_text('Speak now')
            panel.locator('#stop').click()
            expect(panel.locator('#result')).to_have_text('Cancelled')
            assert panel.evaluate('track.readyState')=='ended'
            panel.locator('#begin').click()
            expect(panel.locator('#metrics')).to_contain_text('dBFS',timeout=16000)
            assert panel.evaluate('track.readyState')=='ended'
            assert not errors,errors
            print('Simulated mic calibration and cancellation passed')
            print('Shipped extension loaded in Chromium with side panel API')
            ctx.close()
            continue
        site=ctx.pages[0]
        site.route('https://example.org/**',lambda r:r.fulfill(content_type='text/html',body='''<h1>Welcome</h1><button onclick="this.textContent='View';document.querySelector('h1').textContent='Overview';this.onclick=()=>{document.querySelector('h1').textContent='Complete';this.remove()}">Next</button>'''))
        site.goto('https://example.org/practice')
        site.bring_to_front()
        panel.wait_for_timeout(500)
        def run(command):
            panel.evaluate('(cmd)=>{document.querySelector("#command").value=cmd;document.querySelector("#preview").click()}',command)
            expect(panel.locator('#proposal')).to_be_visible(timeout=5000)
            panel.evaluate('document.querySelector("#execute").click()')
        def check(text):expect(panel.locator('#feedback')).to_contain_text(text,timeout=9000)
        panel.evaluate('''() => {
          document.querySelector("#command").value="my special phrase";
          document.querySelector("#learn").click();
        }''')
        check('Remembered')
        run('my special phrase');check('Welcome')
        panel.evaluate('document.querySelector("#forget").click()')
        check('Forgot all')
        run('Read headings');check('Welcome')
        run('శీర్షికలు చదువు');check('Welcome')
        run('शीर्षक पढ़ो');check('Welcome')
        panel.evaluate('document.querySelector("#watch").click()')
        expect(panel.locator('#live')).to_contain_text('Welcome')
        site.locator('h1').evaluate("e=>e.innerText='Updated'")
        expect(panel.locator('#live')).to_contain_text('Updated')
        panel.evaluate('document.querySelector("#stop").click()')
        expect(panel.locator('#live')).to_have_text('')
        site.locator('h1').evaluate("e=>e.innerText='Welcome'")
        run('Click next');panel.wait_for_timeout(250);panel.evaluate('document.querySelector("#stop").click()');panel.wait_for_timeout(1300)
        expect(site.locator('h1')).to_have_text('Welcome')
        run('Find complete using Next or View');check('2 clicks')
        expect(site.locator('h1')).to_have_text('Complete')
        site.set_content('<main></main>')
        run('click next')
        site.evaluate('''setTimeout(()=>document.querySelector("main").innerHTML="<button onclick='this.remove()'>Next</button>",450)''')
        check('Clicked next')
        expect(site.locator('button')).to_have_count(0)
        site.set_content('<button>Next</button><button>Next</button>');run('click next');check('More than one')
        site.set_content('<form><button>Next</button></form>');run('click next');check('Form')
        panel.evaluate('document.querySelector("#name").value="Sample"')
        ctx.new_page().bring_to_front()
        expect(panel.locator('#name')).to_have_value('')
        assert not errors,errors
        print('Panel checks passed')
        ctx.close()
