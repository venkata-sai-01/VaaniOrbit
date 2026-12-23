import threading
from unittest.mock import patch
from playwright.sync_api import sync_playwright
import orbit as vp


with vp.server() as srv, sync_playwright() as p, patch('orbit.execute',return_value='Simulated launch') as run:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    browser=p.chromium.launch()
    page=browser.new_page(viewport={'width':1240,'height':900})
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto("http://"+srv.authority)
    page.locator('.chips button').first.click()
    assert page.locator('#steps li').count()==2
    assert not page.locator('#note').input_value()
    page.screenshot(path='preview.png',full_page=True)
    page.click('#run')
    assert page.input_value('#note')=='Buy coffee'
    page.keyboard.press('Escape')
    assert page.is_disabled('#run')
    page.get_by_role('button',name='Open calculator').click()
    run.assert_not_called()
    page.click('#run')
    page.locator('#status').get_by_text('Simulated launch').wait_for(timeout=3000)
    run.assert_called_once_with('calculator','')
    for cmd in ['note good then unknown','note a then note b then note c then note d then note e then note f','constructor']:
        page.fill('#command',cmd)
        page.click('#plan')
        assert page.is_disabled('#run')
    for cmd in ['నోట్ చదువు','नोट पढ़ो','Open files','Open editor','Preview screen']:
        page.fill('#command',cmd)
        page.click('#plan')
        assert not page.is_disabled('#run')
    page.set_viewport_size({'width':360,'height':780})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.fill('#command','show my folders')
    page.click('#plan')
    assert 'AI suggestion' in page.inner_text('#steps')
    page.fill('#command','note One then note Two')
    page.click('#plan')
    page.click('#auto')
    page.wait_for_function("document.getElementById('note').value.endsWith('Two')",timeout=8000)
    page.fill('#command','note No')
    page.click('#plan')
    page.click('#auto')
    page.click('#stop')
    page.wait_for_timeout(2300)
    assert page.input_value('#note').endswith('Two')
    page.goto(vp.PAGE.as_uri())
    page.fill('#command','open files')
    page.click('#plan')
    assert page.is_disabled('#run')
    assert not errors, errors
    browser.close()
    srv.shutdown()
    print('Browser checks passed')
