from pathlib import Path
import sys,site,re,csv
from urllib.parse import urlsplit,unquote
sys.path.append(site.getusersitepackages())
from lxml import html
from PIL import Image
import fitz
from playwright.sync_api import sync_playwright
P=Path('Paper1').resolve()
D=P/'Source/MS'
V=Path('tmp/pdfs/U4align')
sys.path.insert(0,str(D))
import notes
def parse(f):
    return html.fromstring(f.read_text(encoding='utf-8-sig'))
idx={p:set(parse(p).xpath('//@id')) for p in P.glob('*.html')}
files=[P/(n+'.html') for n in ('Unit4_MS','Unit5_MS','Unit6_MS','Unit7_MS','MS','index','U4','U5','U6','U7')]
known={}
links=0
for file in files:
    d=parse(file)
    assert len(idx[file])==len(d.xpath('//@id'))
    for a in d.xpath('//a[@href]'):
        url=urlsplit(a.get('href'))
        if url.scheme:continue
        links+=1
        dest=P/unquote(url.path) if url.path else file
        assert dest.is_file(),(file,dest)
        if url.fragment and dest.suffix=='.html':
            assert url.fragment in idx[dest],(file,a.get('href'))
        if dest.suffix=='.pdf' and url.fragment:
            if dest not in known:
                with fitz.open(dest) as doc:known[dest]=len(doc)
            assert int(url.fragment[5:]) in range(1,known[dest]+1),(dest,url.fragment)
        if '9608/' in url.path and 's' in a.get('class','').split():assert 'o' in a.get('class').split()
    if not file.stem.endswith('_MS'):continue
    c=file.stem[4]
    expect={i for i in notes.practice if notes.source[i][4].startswith(c)}
    ids=set(d.xpath('//@data-id'))
    assert expect<=ids,expect-ids
    assert len(ids)=={'4':173,'5':93,'6':76,'7':50}[c]
    main=[i for i in ids if i.isdigit() and notes.source[i][4].startswith(c)]
    print(c,'primary',len(main),sum(int(notes.source[i][3]) for i in main),'supplements',len([i for i in ids if i[0]=='o']),'gray',len(d.xpath('//li[@class="opt"]')))
    for row in d.xpath('//div[@class="item"]'):
        i=row.get('data-id')
        assert row.xpath('./div/b/text()')==['['+notes.source[i][3]+']']
        for stem in notes.papers[i]:
            for mode in ('qp','ms'):
                href=notes.link(i,stem,mode)
                assert href in row.xpath('.//a/@href'),href
                pdf=P/urlsplit(href).path
                assert int(notes.source[i][1 if mode=='qp' else 2].split('-')[-1])<=known[pdf]
    all_arts=d.xpath('//div[contains(concat(" ",@class," ")," art ")]')
    pics=P/'PNG'/file.stem
    assert {p.stem for p in pics.glob('*.png')}=={c.get('id') for c in all_arts}
    assert len(all_arts)==(20 if c=='4' else 16)
    for art in all_arts:
        uid=art.get('id')
        assert not re.search(r'\*\*|⟨|⟩|§|\[\[[0-9o ]+\]\]|『|』|↵',art.text_content()),uid
        for g in art.xpath('.//li[@class="opt"]'):
            assert g.xpath('.//a|ancestor::div[@class="box"]/div[@class="hd"]/a'),uid
        with Image.open(pics/(uid+'.png')) as im:
            assert im.width==1800 and im.height>500
            im.verify()
        if c=='4' and uid.startswith('4.'):
            old=parse(P/'Unit4.html')
            oldids=set(old.xpath(f'//div[@id="{uid}"]/following-sibling::details[1]//@data-qid'))
            assert oldids==set(art.xpath('../details//@data-id')),uid
guide=parse(P/'MS.html')
assert len(guide.xpath('//a[contains(@href,".png")]'))==68
print('links',links,'referenced PDFs',len(known),'images',len(guide.xpath('//a[contains(@href,".png")]')))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',headless=True)
    tab=b.new_page(viewport={'width':1080,'height':940})
    tab.set_default_timeout(4500)
    errors=[]
    tab.on('pageerror',lambda err:errors.append(str(err)))
    def go(k):tab.goto((P/(k.split('#')[0]+'.html')).as_uri()+('#'+k.split('#')[1] if '#' in k else ''))
    def press(key):tab.locator(key).first.click()
    def shot(n):tab.screenshot(path=V/(n+'.png'))
    go('index')
    press('a[href="MS.html"]')
    shot('guide')
    press('a[href="Unit4_MS.html#4.3-D"]')
    assert tab.locator('#sBits').is_visible()
    tab.fill('#sBits','10010101'); tab.select_option('#sPlaces','4')
    def bits():return tab.locator('.digits').evaluate_all("els=>els.map(e=>e.textContent)")
    assert bits()[3]=='01011001'
    tab.fill('#sBits','00010010')
    assert bits()[4]==bits()[5]=='00000001'
    tab.fill('#sBits','x'); assert tab.locator('#bitsError').is_visible()
    press('#sReset');assert bits()[5]=='11111010'
    press('nav a[href="Unit5_MS.html"]')
    assert tab.locator('.art').count()==16
    n=tab.locator('.opt:visible').count()
    press('#grays')
    assert tab.locator('.opt:visible').count()==0
    press('#grays');assert tab.locator('.opt:visible').count()==n
    press('#tags')
    assert tab.locator('li .s:visible').count()==0 and tab.locator('.marks .s:visible').count()>10
    press('#tags')
    assert tab.locator('li .s:visible').count()>50
    press('a[href="#5.2-F"]')
    press('#stepNext')
    assert tab.locator('#countVal').inner_text()=='3' and tab.locator('#totalVal').inner_text()=='10'
    press('#stepNext');press('#stepNext')
    assert tab.locator('#displayVal').inner_text()=='13'
    press('#stepBack');assert tab.locator('#displayVal').inner_text()=='—'
    press('#stepReset');assert tab.locator('#countVal').inner_text()=='2'
    press('[id="5.2-F"] + details summary')
    press('[id="5.2-F"] + details [data-id="674"] a[href$="#q674"]')
    assert tab.url.endswith('U5.html#q674') and tab.locator('#q674 .answer').is_visible()
    go('Unit4_MS#4.2-F')
    press('[id="4.2-F"] + details summary')
    press('[id="4.2-F"] + details [data-id="498"] a[href$="#q498"]')
    assert tab.locator('#q498 .trail').is_visible()
    go('MS#unit6')
    press('a[href="Unit6_MS.html#6.2-F"]')
    assert tab.locator('.parCross').inner_text()=='0'
    assert tab.locator('.parCross').get_attribute('data-cell')=='12'
    press('#correctPar')
    assert '均满足' in tab.locator('#parMsg').inner_text()
    for n in [0,1,8,9]: press(f'button[data-cell="{n}"]')
    assert '均满足' in tab.locator('#parMsg').inner_text()
    press('#resetPar')
    assert '第 2 行、第 5 列' in tab.locator('#parMsg').inner_text()
    press('nav a[href="Unit7_MS.html"]')
    press('nav a[href="#7.1-E"]')
    assert tab.locator('[id="7.1-F"] .t').evaluate("el=>[...el.tBodies[0].rows].map(r=>[...r.cells].slice(1).map(c=>c.innerText).join(''))")==['✓✓——','———✓','✓✓✓—','——✓—']
    press('nav a[href="#7.1-J"]')
    press('nav a[href="Unit6_MS.html"]')
    press('[id="6.2-F"] + details summary')
    press('[id="6.2-F"] + details [data-id="735"] a[href$="#q735"]')
    assert tab.url.endswith('U6.html#q735') and tab.locator('#q735 .answer').is_visible()
    for unit in '67':
        go('U'+unit)
        press(f'a[href="Unit{unit}_MS.html"]')
        n=tab.locator('.opt:visible').count()
        assert n>0
        press('#grays')
        assert tab.locator('.opt:visible').count()==0
        press('#grays')
        assert tab.locator('.opt:visible').count()==n
        press('#tags')
        assert tab.locator('li .s:visible').count()==0
        press('#tags')
        assert tab.locator('li .s:visible').count()>10
    for c in ['MS','Unit4_MS','Unit5_MS','Unit6_MS','Unit7_MS']:
        go(c)
        for w in (350,390,680,768,1080):
            tab.set_viewport_size({'width':w,'height':880})
            values=tab.evaluate("""()=>[document.documentElement.scrollWidth,...[...document.querySelectorAll('nav,.art,td,th,.tablearea,figure,.hd,li,footer,.box,.entries,.item')].filter(x=>x.clientWidth&&x.scrollWidth>x.clientWidth+2).map(e=>[e.closest('.art')?.id, e.tagName,e.innerText.slice(0,30)])]""")
            assert values==[w],(w,values[:7])
            if w==390:
                if c=='MS':shot('guideMobile')
                if c=='Unit6_MS':
                    for key,what in [('6.1-C','table'),('6.2-F','.parityLab'),('6.2-G','.weights')]:
                        tab.locator(f'[id="{key}"] {what}').first.evaluate("el=>el.scrollIntoView({block:'center'})")
                        shot('mobile'+key)
                if c=='Unit7_MS':
                    for key,what in [('7.1-F','table'),('7.1-K','table'),('7.1-H','.marks')]:
                        tab.locator(f'[id="{key}"] {what}').first.evaluate("el=>el.scrollIntoView({block:'center'})")
                        shot('mobile'+key)
                if c=='Unit5_MS':
                    tab.locator('[id="5.1-I"] .marks').first.evaluate("el=>el.scrollIntoView({block:'center'})")
                    shot('marksFixed')
                    tab.locator('[id="5.2-B"] .cmp').first.evaluate("el=>el.scrollIntoView()")
                    shot('pairedMarks')
    assert not errors,errors
    b.close()
print('Passed. Original chapter references, all images, reading flow, navigation and interactive examples.')
