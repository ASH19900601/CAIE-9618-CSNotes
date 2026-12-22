"""在本机用浏览器逐节保存 1800 像素宽 PNG。"""
from pathlib import Path
import os,sys,site
sys.path.append(site.getusersitepackages())
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent.parent.parent
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXE",r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),headless=True)
    tab=browser.new_page(viewport={'width':900,'height':1150},device_scale_factor=2)
    for ch in sys.argv[1:] or '4567':
        name=f'Unit{ch}_MS'
        dest=P/'PNG'/name
        dest.mkdir(exist_ok=True)
        tab.goto((P/(name+'.html')).as_uri())
        tab.evaluate("async()=>{document.body.classList.add('export');await document.fonts.ready}")
        for art in tab.locator('.art').all():
            uid=art.get_attribute('id')
            problems=art.evaluate("""el=>[el,...el.querySelectorAll('td,th,.box,.tablearea,figure,.digits')].filter(c=>c.scrollWidth>c.clientWidth+2).map(c=>c.innerText.slice(0,70))""")
            if problems:raise ValueError(uid,problems)
            art.screenshot(path=dest/(uid+'.png'),animations='disabled')
            print(uid,round(art.bounding_box()['height']),flush=True)
    browser.close()
