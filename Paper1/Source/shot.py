"""Render the note panels with a Chromium browser and Playwright."""
from pathlib import Path
import sys,site,os
sys.path.append(site.getusersitepackages())
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent.parent
with sync_playwright() as pw:
    exe=os.environ.get('CHROMIUM_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
    b=pw.chromium.launch(executable_path=exe,headless=True)
    tab=b.new_page(viewport={'width':900,'height':900},device_scale_factor=2)
    for ch in (sys.argv[1:] or '45678'):
        name=ch if ch=='Unit4' else 'U'+ch
        d=P/'PNG'/name
        d.mkdir(parents=True,exist_ok=True)
        tab.goto((P/(name+'.html')).as_uri())
        tab.evaluate("async()=>{document.body.classList.add('export');await document.fonts.ready}")
        for fig in tab.locator('.art').all():
            uid=fig.get_attribute('id')
            overflow=fig.evaluate('el=>[el,...el.querySelectorAll(".wrap,td,th")].filter(a=>a.scrollWidth>a.clientWidth+2).map(e=>e.innerText.slice(0,55))')
            if overflow:raise ValueError((uid,overflow))
            fig.screenshot(path=d/(uid+'.png'),animations='disabled')
            print(uid,round(fig.bounding_box()['height']),flush=True)
    b.close()
