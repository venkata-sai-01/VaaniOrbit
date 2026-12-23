"""Record a real Chromium session with a fictional job listing."""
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
    show('#sample')
    page.wait_for_timeout(1700)
    page.locator('#cmd').press_sequentially('Compare this job then draft application',delay=75)
    show('#preview')
    page.wait_for_timeout(1600)
    show('#run')
    show('#pause',550)
    expect(page.locator('#result')).to_contain_text('Potential match')
    page.wait_for_timeout(2000)
    show('#pause')
    expect(page.locator('#note')).to_have_value(__import__('re').compile('.*Python, SQL.*',__import__('re').S))
    assert 'Rust' not in page.input_value('#note')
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
    page.keyboard.press('Escape')
    page.wait_for_timeout(2550)
    assert page.input_value('#note')=='first'
    page.evaluate("transcript('గమనిక పరీక్ష')")
    expect(page.locator('#steps')).to_contain_text('పరీక్ష')
    page.evaluate("transcript('नोट नमस्ते')")
    expect(page.locator('#steps')).to_contain_text('नमस्ते')
    page.click('#clear')
    assert page.input_value('#note')==''
    print('Recording, job match, pause, history, narrow layout, stop and language checks passed')
    browser.close()
