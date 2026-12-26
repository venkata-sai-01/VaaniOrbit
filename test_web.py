"""Record a real Chromium session with a general desktop task."""
from playwright.sync_api import sync_playwright, expect
from pathlib import Path
import shutil

with sync_playwright() as p:
    browser=p.chromium.launch()
    url=Path('studio.html').resolve().as_uri()
    page=browser.new_page(viewport={'width':1440,'height':810},record_video_dir='capture',record_video_size={'width':1440,'height':810})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(url)
    page.add_style_tag(content='button:focus{outline:3px solid #4591ff;outline-offset:3px}')
    def show(selector,ms=1200):
        page.focus(selector)
        page.wait_for_timeout(ms)
        page.click(selector)
    page.wait_for_timeout(1600)
    assert 'Job match' not in page.inner_text('body')
    page.wait_for_timeout(1700)
    page.locator('#cmd').press_sequentially('Note Design review then make checklist',delay=75)
    show('#preview')
    page.wait_for_timeout(1600)
    show('#run')
    assert page.input_value('#note')==''
    show('#run')
    show('#pause',550)
    assert page.input_value('#note')=='Design review'
    page.wait_for_timeout(2000)
    show('#pause')
    expect(page.locator('#note')).to_have_value('- [ ] Design review')
    assert not page.locator('[data-tab=jobs]').count()
    page.wait_for_timeout(3000)
    show('[data-tab=recent]')
    assert page.locator('#log li').count()==2
    page.wait_for_timeout(2000)
    assert not errors,errors
    movie=page.video
    page.close()
    shutil.copyfile(movie.path(),'walkthrough.webm')
    page=browser.new_page(viewport={'width':375,'height':812})
    page.goto(url)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
    page.fill('#cmd','note first then note second')
    page.click('#preview')
    page.click('#run')
    assert page.input_value('#note')==''
    page.click('#run')
    page.keyboard.press('Escape')
    page.wait_for_timeout(2550)
    assert page.input_value('#note')=='first'
    page.click('#undo')
    assert page.input_value('#note')==''
    page.fill('#cmd','note Cancelled then note Stale')
    page.click('#preview')
    page.click('#run')
    page.fill('#note','Manual change')
    page.wait_for_timeout(2400)
    assert page.input_value('#note')=='Manual change'
    assert page.is_disabled('#undo')
    page.evaluate("transcript('గమనిక పరీక్ష')")
    expect(page.locator('#steps')).to_contain_text('పరీక్ష')
    page.evaluate("transcript('नोट नमस्ते')")
    expect(page.locator('#steps')).to_contain_text('नमस्ते')
    page.click('#clear')
    assert page.input_value('#note')==''
    print('Recording, checklist, pause, history, narrow layout, stop and language checks passed')
    browser.close()

# Two separate tabs exercise a real WebRTC channel with no remote execution.
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context()
    pc,phone=context.new_page(),context.new_page()
    for window in [pc,phone]:
        window.goto(url)
        window.click('#pair')
    pc.click('#offer')
    def transfer(a,b):
        a.wait_for_function("document.getElementById('outgoing').value.length>0",timeout=12000)
        b.fill('#incoming',a.input_value('#outgoing'))
    transfer(pc,phone)
    phone.click('#answer')
    transfer(phone,pc)
    pc.click('#connect')
    for window in [pc,phone]:
        expect(window.locator('#connection')).to_have_text('Connected',timeout=15000)
        window.click('#devices .close')
    phone.fill('#cmd','note Sent for review')
    phone.click('#relay')
    expect(pc.locator('#inspect')).to_be_visible()
    assert not pc.input_value('#note')
    pc.click('#inspect')
    assert not pc.input_value('#note')
    pc.click('#run')
    assert not pc.input_value('#note')
    pc.click('#run')
    expect(phone.locator('#remote')).to_contain_text('Completed')
    assert pc.input_value('#note')=='Sent for review'
    pc.click('#halt')
    expect(phone.locator('#relay')).to_be_hidden(timeout=12000)
    browser.close()
    print('WebRTC proposal, review, status and disconnection passed')

