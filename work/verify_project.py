import sys,site
sys.path.append(site.getusersitepackages())
from pathlib import Path
import csv, re, fitz
from lxml import html
from collections import Counter
from PIL import Image
from urllib.parse import urlsplit,unquote
P=Path('Paper1')
def read(path):return path.read_text(encoding="utf-8-sig")
def rows(name):return list(csv.reader(read(P/'Source'/name).splitlines(),delimiter='\t'))[1:]
focus=rows('分章小问.tsv')
record={r[-1]:r for r in focus}
assert len(focus)==len(record)==519
main=[r for r in rows('9618.tsv') if r[7][0] in '45678']
assert {r[0] for r in main}=={k for k,r in record.items() if r[5]=='9618'}
assert sum(int(r[8]) for r in focus if r[5]=='9618')==1339
assert len(main)==517 and len(set(x[0] for x in main))==487
for row in main:
    i,s,v,q,qp,ms,m,t,k,a,n=row
    f=record[i]
    assert s+'-'+v in f[6].split(' / ') and f[7]=='Q'+q and f[8]==m and f[10:14]==[a,n,'p.'+qp,'p.'+ms],row
counts=Counter()
for r in rows('9618.tsv'):counts[(r[1],r[2])]+=int(r[6])
assert len(counts)==33 and set(counts.values())=={75}
pages={}
for p in (P/'Originals').rglob('*.pdf'):
    with fitz.open(p) as pdf:pages[p]=len(pdf)
assert len(pages)==152
print('PDF originals',len(pages),'pages',sum(pages.values()),'33 papers checked at 75 each')
files=[P/(name+'.html') for name in ['index','Review','Papers','U4','U5','U6','U7','U8']]
dom={p:html.fromstring(read(p)) for p in files}
ids={p:set(x.xpath('//@id')) for p,x in dom.items()}
links=pdfs=cnt=0
seen=set()
for p,x in dom.items():
    assert len(ids[p])==len(x.xpath('//@id')),p
    for raw in x.xpath('//a/@href'):
        url=urlsplit(raw)
        if url.scheme:continue
        links+=1
        target=P/unquote(url.path) if url.path else p
        assert target.is_file(),(p,raw)
        if url.fragment and target.suffix=='.html':
            if target not in ids:ids[target]=set(html.fromstring(read(target)).xpath('//@id'))
            assert url.fragment in ids[target],(p,raw)
        if target.suffix=='.pdf':
            pdfs+=1
            if url.fragment:assert 1<=int(url.fragment.split('=')[1])<=pages[target],raw
    if p.stem.startswith('U'):
        ch=p.stem[1]
        cards=x.xpath('//div[@class="art"]')
        groups=x.xpath('//details[@class="family"]')
        numbers=x.xpath('//article/@id')
        print('Unit',ch,len(cards),'cards',len(groups),'groups',len(numbers),'questions',len(x.xpath('//div[@class="gray"]')),'gray blocks')
        assert {r[-1] for r in focus if r[0]==ch}=={n[1:] for n in numbers}
        assert {r[2] for r in focus if r[0]==ch}=={c.get('id') for c in cards}
        for q in x.xpath('//article'):
            qid=q.get('id')[1:]
            row=record[qid]
            assert q.xpath('.//a[contains(@class,"tocard")]/@href')==['#'+row[2]]
            for l in q.xpath('.//a[@class="page"]'):
                dst=urlsplit(l.get('href'))
                assert int(l.text.split()[-1].split('-')[-1])<=pages[P/dst.path],(qid,l.text)
        for c in cards:
            uid=c.get('id')
            with Image.open(P/'PNG'/p.stem/(uid+'.png')) as im:
                assert im.width==1800 and im.height>0,uid
                im.verify()
            for a in c.xpath('.//a[contains(@class,"s")]'):
                if a.get('href','').startswith('#q'):seen.add(a.get('href')[2:])
                if '9608' in a.text_content():assert 'o' in a.get('class').split(),(uid,a.text_content())
            for g in c.xpath('.//div[@class="gray"]'):assert len(g.xpath('.//a'))>0,uid
            assert not re.search(r'\*\*|\{\{|\[\[[\do ]+\]\]',c.text_content()),uid
            cnt+=1
        assert len(list((P/'PNG'/p.stem).glob('*.png')))==len(cards)
assert len(dom[P/'Review.html'].xpath('//article'))==519
assert len(dom[P/'Review.html'].xpath('//div[@class="trail"]'))==17
assert len(dom[P/'Review.html'].xpath('//div[@class="sql"]'))==56
print('local links',links,'including PDF links',pdfs,'images',cnt)
print('not individual targets of a tag on a note',sorted(set(record)-seen))
print('matching QP and MS page ranges and chapter groups OK')
