from pathlib import Path
import sys,site
sys.path.append(site.getusersitepackages())
from playwright.sync_api import sync_playwright
P=Path('Paper1').absolute()
V=Path('tmp/pdfs/U4align')
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    tab=browser.new_page(viewport={'width':390,'height':900})
    tab.set_default_timeout(4500)
    for c in '45':
        tab.goto((P/f'Unit{c}_MS.html').as_uri())
        for w in [350,390,680,768,1120]:
            tab.set_viewport_size({'width':w,'height':880})
            report=tab.evaluate("""()=>[document.body.scrollWidth,...[...document.querySelectorAll('.art,.tablearea,td,th,li,nav,footer,.box,figure,.hd,.digits,.art .legend')].filter(el=>el.clientWidth && el.scrollWidth>el.clientWidth+1).map(el=>[el.closest('.art')?.id,el.tagName,el.scrollWidth-el.clientWidth,el.innerText.slice(0,42)])]""")
            print(c,w,len(report)-1,report[:6])
            if w==390:
                for key in (['4.1-A','4.2-F','4.2-E','4.3-D'] if c=='4' else ['5.1-G','5.2-B','5.2-F','5.1-I']):
                    tab.locator('[id="'+key+'"]').evaluate("el=>el.scrollIntoView()")
                    tab.screenshot(path=V/f'm{key}.png')
                for j,sel in enumerate((['.loop', '[id="4.1-C"] .tablearea','[id="4.2-E"] table'] if c=='4' else ['.watch', '.disk', '[id="5.1-I"] .marks'])):
                    tab.locator(sel).first.evaluate("el=>el.scrollIntoView({block:'center'})")
                    tab.screenshot(path=V/f'c{c}{j}.png')
    browser.close()
