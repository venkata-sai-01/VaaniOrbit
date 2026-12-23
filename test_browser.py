"""Exercise the same scripts shipped in the extension, on a fictional local vacancy."""
from pathlib import Path
from zipfile import ZipFile
from playwright.sync_api import sync_playwright

with ZipFile('VaaniOrbit-Browser-0.5.zip') as archive, sync_playwright() as pw:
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
