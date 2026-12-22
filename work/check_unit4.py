import sys,site
sys.path.append(site.getusersitepackages())
from pathlib import Path
from lxml import html
from urllib.parse import urlsplit,unquote
import fitz,csv,re
from PIL import Image
from playwright.sync_api import sync_playwright
P=Path('Paper1').resolve()
file=P/'Unit4.html'
V=Path('work/visual')
def tree(p):return html.fromstring(p.read_text(encoding='utf-8-sig'))
doc=tree(file)
ids={}
lengths={}
for p in P.glob('*.html'):
    names=tree(p).xpath('//@id')
    assert len(names)==len(set(names)),p
    ids[p]=set(names)
for a in doc.xpath('//a[@href]'):
    url=urlsplit(a.get('href'))
    if url.scheme:continue
    p=P/unquote(url.path) if url.path else file
    assert p.is_file(),a.get('href')
    if p.suffix=='.html' and url.fragment: assert url.fragment in ids[p],url
    if p.suffix=='.pdf':
        if p not in lengths:
            with fitz.open(p) as pdf:lengths[p]=len(pdf)
        assert int(url.fragment.split('=')[1])<=lengths[p],url
    if '9608 ' in a.text_content():assert 'o' in a.get('class','').split(),a.get('href')
imgs=doc.xpath('//div[@class="art"]')
print(len(imgs),'notes,',len(doc.xpath('//a')),'links,',len(lengths),'originals,',len(doc.xpath('//div[@class="gray"]')),'gray items')
assert len(imgs)==len(list((P/'PNG'/'Unit4').glob('*.png')))==19
for a in imgs:
    uid=a.get('id')
    assert not re.search(r'\*\*|\[\[[\do ]+\]\]|⟨|⟩',a.text_content()),uid
    for g in a.xpath('.//div[@class="gray"]'):assert g.xpath('.//a'),uid
    with Image.open(P/'PNG'/'Unit4'/(uid+'.png')) as im:
        assert im.width==1800
        im.verify()
qs={t.get('data-qid') for t in doc.xpath('//div[@data-qid]')}
with (P/'Source'/'9618.tsv').open(encoding='utf-8-sig') as fp:
    data=list(csv.reader(fp,delimiter='\t'))[1:]
req={r[0]:int(r[6]) for r in data if r[7].startswith('4.')}
assert not (req.keys()-qs)
print(len(req),sum(req.values()),'old',len([v for v in qs if v.startswith("o")]),'related',sorted(v for v in qs if v.isdigit() and v not in req))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    page=b.new_page(viewport={'width':1120,'height':950})
    page.set_default_timeout(3800)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    def snap(name):page.screenshot(path=V/(name+'.png'))
    def go(key):page.goto(file.as_uri()+'#'+key)
    def touch(selector):page.locator(selector).first.click()
    page.goto((P/'index.html').as_uri())
    touch('a[href="Unit4.html"]')
    assert page.url.endswith('Unit4.html')
    snap('u4desk')
    touch('#grays')
    assert page.locator('.gray:visible').count()==0
    touch('#grays')
    assert page.locator('.gray:visible').count()==len(doc.xpath('//div[@class="gray"]'))
    touch('#sources')
    assert page.locator('.art .s:visible').count()==0
    touch('#sources')
    touch('[id="4.2-F"] + details summary')
    touch('[id="4.2-F"] + details [data-qid="498"] a[href$="#q498"]')
    assert page.url.endswith('U4.html#q498') and page.locator('#q498 .trail').is_visible()
    touch('#q498 .trail .next')
    assert page.locator('#q498 .trail output').inner_text().startswith('2 /')
    go('4.3-D')
    def bits():return page.locator('.digits').evaluate_all("aa=>aa.map(e=>e.textContent)")
    print('initial',bits())
    assert bits()==['11101001','10100100','10100100','10100111','00111010','11111010','01111010']
    page.fill('#sBits','01100010')
    assert bits()[4]=='00011000'
    page.fill('#sBits','10010101')
    page.select_option('#sPlaces','4')
    assert bits()[3]=='01011001'
    page.fill('#sBits','102')
    assert page.locator('#bitsError').is_visible() and page.locator('.bitread').is_hidden()
    touch('#sReset')
    assert bits()[5]=='11111010' and page.locator('#bitsError').is_hidden()
    for width in (820,390,350):
        page.set_viewport_size(dict(width=width,height=844))
        go('top')
        result=page.evaluate("""()=>[document.documentElement.scrollWidth,...[...document.querySelectorAll('.art,.art figure,td,th,.pair,nav,footer,.tocgroup,.scmd')].filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2).map(e=>[e.closest('.art')?.id,e.tagName,e.innerText.slice(0,32),e.scrollWidth-e.clientWidth])]""")
        print('width',width,'document',result)
        assert result[0]==width
        if width==390:
            snap('u4mhome')
            for key in ('4.1-A','4.2-C','4.2-F','4.3-D'):
                go(key)
                snap('u4m'+key)
            page.locator('.register-bus').evaluate("el=>el.scrollIntoView({block:'center'})")
            snap('u4mbus')
    assert not errors,errors
    b.close()
    print('Browser OK')
