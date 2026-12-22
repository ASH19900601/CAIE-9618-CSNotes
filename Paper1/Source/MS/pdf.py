"""将第 4–7 单元的 MS 阅读页排成带原卷链接的 A4 合订本和分册。"""
import sys,site,os
from pathlib import Path
from urllib.parse import urlsplit,unquote
sys.path.append(site.getusersitepackages())
from playwright.sync_api import sync_playwright
import fitz
S=Path(__file__).resolve().parent
P=S.parent.parent
OUT=P/'output/pdf'
OUT.mkdir(parents=True,exist_ok=True)
CH='4567'
units={'4':('Processor Fundamentals','处理器基础',157,382),
       '5':('System Software','系统软件',84,235),
       '6':('Security, Privacy and Data Integrity','安全、隐私与数据完整性',68,176),
       '7':('Ethics and Ownership','伦理与所有权',43,121)}
groups={'4':[('4.1-A','CPU Architecture'),('4.2-A','Assembly Language'),('4.3-A','Bit Manipulation')],
        '5':[('5.1-A','Operating Systems'),('5.2-A','Language Translators')],
        '6':[('6.1-A','Data Security'),('6.2-A','Data Integrity')],
        '7':[('7.1-A','Professional Ethics'),('7.1-E','Copyright and Licences'),('7.1-J','Artificial Intelligence')]}
data={c:[r[2:].split('|')[:3] for r in (S/f'Unit{c}.txt').read_text(encoding='utf-8-sig').splitlines() if r.startswith('# ')] for c in CH}
style="""
@page{size:A4;margin:0}
html,body,body.export,body.export main{margin:0!important;padding:0!important;width:952px;max-width:952px;background:white}
body.export .sheet{width:952px;height:1346px;box-sizing:border-box;position:relative;overflow:hidden;break-inside:avoid;break-after:page;margin:0;padding:0;box-shadow:none}
body.export .sheet:last-child{break-after:auto}
body.export .sheet>.art{position:absolute;left:46px;top:39px;padding:0;max-width:none;width:860px;transform-origin:top left}
body.export .sheet>.art.cover{top:56px}
.art h1{margin-bottom:10px}
.art>.legend{margin-bottom:12px}
.art h2{margin:17px 0 7px}
.art .box{margin-bottom:11px}
.art .box .hd,.art .box .qp{padding:6px 11px}
.art .bd{padding:7px 13px 9px}
.art .cmp td{padding:7px 9px}
.art .cmp th{padding:7px}
.art .cmp.t td,.art .cmp.t th,.art .cmp.marks td,.art .cmp.marks th{padding:5px 7px}
.art ul.ms li{line-height:1.43;margin:4.5px 0}
.art .note{line-height:1.55}
.art .warn,.art .an{line-height:1.53}
.art .s{font-size:12.5px}
.art ul.ms li.opt,.art ul.ms li.opt b{color:#747474}
.art .nm,.art .note{color:#626262}
.art h2 .zh{font-size:16px}
.art .sub{margin:7px 0 3px}
.art .s,.art .k2,.art .pts{break-inside:avoid}
.art.tight h2{margin:12px 0 5px}
.art.tight .box,.art.tight .legend{margin-bottom:8px}
.art.tight .legend{padding:6px 10px;line-height:1.58}
.art.tight .bd{padding:5px 11px 6px}
.art.tight .box .hd,.art.tight .box .qp,.art.tight .an,.art.tight .warn{padding:5px 10px;line-height:1.41}
.art.tight .sub{margin:5px 0 2px}
.art.tight .tablearea{margin-bottom:7px}
.art.tight .cmp td,.art.tight .cmp th{padding:5px 8px;line-height:1.35}
.art.tight .cmp.t td,.art.tight .cmp.t th,.art.tight .cmp.marks td,.art.tight .cmp.marks th{padding:4px 7px}
.art.tight ul.ms li{margin:3px 0;line-height:1.35}
.art.tight .note{margin:4px 0;line-height:1.45}
.art.tight figure{margin:6px 0}
.art.tight .bd>.ms:last-child>li:last-child{margin-bottom:1px}
.art.roomy .cmp td{padding:9px 10px}
.art.roomy h2{margin:22px 0 9px}
.art.roomy ul.ms li{margin:6px 0;line-height:1.5}
.art.roomy .box .bd{padding:10px 14px 12px}
.art.roomy .box{margin-bottom:15px}
.art.roomy .legend{margin-bottom:16px}
.art.roomy .note{margin:7px 0;line-height:1.6}
.folio{border-top:1px solid #b7c7dc;padding:12px 0 0;position:absolute;top:1284px;left:46px;width:860px;display:flex;align-items:baseline;gap:20px;color:#53657f;font:14px/1.3 Arial,'Microsoft YaHei',sans-serif}
.folio b{font-weight:600;color:#2f4f86}
.folio .current{font-size:15px;color:#394b68;font-variant-numeric:tabular-nums;text-align:right;min-width:65px}
.folio .grow{flex-grow:1}
.strap{display:flex;justify-content:space-between;align-items:center;font-size:15px;font-weight:bold;color:#3c5f8d;letter-spacing:1.1px;padding-bottom:14px;margin-bottom:24px;border-bottom:3px solid #2f4f86}
.art.cover h1{font-size:32px;margin:0 0 10px}
.art.cover .subtitle{font-size:18px;line-height:1.5;color:#47556b;margin-bottom:18px}
.art.cover .legend{font-size:15px;line-height:1.78;padding:12px 16px;margin:22px 0 0}
.art.cover .legend .s{margin-left:0}
.art.cover .legend .pts{margin-left:0}
.art.cover p{margin-top:14px;color:#454d5a;font-size:15px;line-height:1.6}
.art.cover .toc{columns:auto;display:block;margin:0 0 0}
.art.cover .toc a,.tocHd{display:grid;align-items:center;grid-template-columns:74px 394px 1fr 45px;gap:5px;font-size:16.5px;line-height:1.32;color:#171b24;padding:11px 10px;border-bottom:1px solid #d3d9e4}
.art.cover .toc a small{color:#4f5763;font-size:15px}
.art.cover .toc a b{font-size:16px;font-weight:bold}
.art.cover .toc a i,.tocHd span:last-child{text-align:right;color:#2f4f86;font-style:normal;font-weight:bold;font-variant-numeric:tabular-nums}
.art.cover.long .toc a{padding:7px 10px}
.art.cover .tocHd{font-size:15px;padding:8px 10px;background:#f2f5fa;color:#2f4f86;font-weight:bold;border-bottom:2px solid #abbad2}
.art.cover .toc a.group{border-top:1px solid #9fb3cd}
.art.cover .toc a:first-child{border-top:none}
.art.cover.start h1{font-size:42px;margin-top:37px}
.art.start .subtitle{font-size:23px;margin:9px 0 38px}
.unitline{border-top:2px solid #a4b7d4;padding:20px 0 21px}
.unitline .unitname{display:grid;grid-template-columns:94px auto 40px;align-items:baseline;gap:8px;font-size:24px;color:#2f4f86;font-weight:bold}
.unitline .unitname strong{font-size:20px}
.unitline .unitname b{text-align:right;font-size:22px}
.unitline .intro{font-size:17px;color:#4d5767;margin:8px 0 14px 102px}
.unitline .intro span{font-size:15px;color:#56657b}
.unitline .parts{margin-left:102px;display:flex;align-items:center;gap:21px}
.unitline .parts a{color:#1f304c;font-size:16px;border-bottom:1px solid #aab8cf;padding-bottom:3px}
.unitline .parts b{color:#365c91;font-size:14px;padding-right:4px}
.art.start .legend{line-height:1.9;margin-top:24px}
"""
prepare=r"""async ({c,items,en,cn,first,count,front})=>{
 document.body.classList.add('export');
 const $=(s,x=document)=>x.querySelector(s);
 const all=(s,x=document)=>[...x.querySelectorAll(s)];
 all("nav,footer,details").forEach(el=>el.remove());
 const cover=$('.cover'), toc=$('.toc',cover), legend=$('.legend',cover);
 const key='U'+c+'-00';
 const top='<div class="strap"><span>CAMBRIDGE AS &nbsp; / &nbsp; COMPUTER SCIENCE 9618</span><span>PAPER 1 &nbsp; · &nbsp; UNIT '+c+'</span></div>';
 legend.innerHTML=legend.innerHTML.replace(/<b>怎么用<\/b>.*?<br>/,'<b>阅读说明</b>　点击目录中的专题可跳转到对应页。卷号对应 MS，题号对应 QP。<br>');
 const scope=$('p',cover);
 if(items.length>16)cover.classList.add("long");
 cover.innerHTML=top+'<h1>Unit '+c+'　'+en+'</h1><div class="subtitle">'+cn+'　·　MS 背诵笔记</div>'+
 '<div class="tocHd"><span>编号</span><span>Topic</span><span>考点</span><span>页码</span></div>';
 cover.append(toc,legend,scope);
 toc.innerHTML=items.map(([id,name,z],i)=>'<a href="#'+id+'" class="'+(id.endsWith('-A')?'group':'')+'"><b>'+id+'</b><span>'+name+'</span><small>'+z+'</small><i>'+(first+1+i)+'</i></a>').join('');
 if(front) $('main').innerHTML='<section class="sheet"><div class="art cover start" id="all">'+front+'</div></section>';
 const pages=all('.sheet');
 pages.forEach((sheet,i)=>{
    const art=$('.art',sheet);
    const num=front?1:first+i;
    const nav=front?'':(count>30?'<a href="#all">总目录</a>':'')+(i?'<a href="#'+key+'">单元目录</a>':'');
    const title=front?'Units 4–7':('Unit '+c+'　'+en);
    sheet.insertAdjacentHTML("beforeend",'<div class="folio"><b>9618 &nbsp; / &nbsp; Paper 1</b><span class="grow">'+title+'</span>'+nav+'<span class="current">'+num+' / '+count+'</span></div>');
 });
 await document.fonts.ready;
 return pages.map((sheet,i)=>{
    const art=$('.art',sheet), id=art.id;
    const cap=(art.classList.contains('cover')?1202:1222);
    if(!art.classList.contains('cover')){
        if(art.offsetHeight<1160){
           art.classList.add('roomy');
           if(art.offsetHeight>cap)art.classList.remove('roomy');
        }
        if(art.offsetHeight>cap)art.classList.add('tight');
    }
    if(art.offsetHeight>cap){
       let lo=860,hi=1200;
       while(hi-lo>1){
          const w=(lo+hi)>>1;art.style.width=w+'px';
          if(art.offsetHeight*860/w<=cap)hi=w;else lo=w;
       }
       for(let w=hi;w<=1200;w+=5){
          const ratio=860/w;
          art.style.width=w+'px';
          art.style.zoom=ratio;
          art.style.left=(46/ratio)+'px';
          art.style.top=(39/ratio)+'px';
          if(art.getBoundingClientRect().height<=cap) break;
       }
    }
    const dests=all('a[href]',sheet).map((a,j)=>{
        const go=a.getAttribute('href');
        a.href='https://nav.invalid/'+j;
        return go;
    });
    const defects=all('.box,.tablearea,td,th,.digits,.parGrid,.vars,.toc,a,.unitline',art).filter(t=>t.clientWidth>0&&t.scrollWidth>t.clientWidth+2).map(t=>t.innerText.slice(0,50));
    return {id,dests,defects,bottom:Math.round(art.getBoundingClientRect().bottom-sheet.getBoundingClientRect().top),width:art.offsetWidth,kind:art.className,txt:art.innerText};
 });
}"""
def overview(starts):
    h="""<div class="strap"><span>CAMBRIDGE AS &nbsp; / &nbsp; COMPUTER SCIENCE 9618</span><span>PAPER 1 &nbsp; · &nbsp; UNITS 4–7</span></div>
    <h1>Computer Science　<span style="font-size:33px">MS 背诵笔记</span></h1>
    <div class="subtitle">第 4–7 单元　·　64 个专题　·　2027–2029 考纲</div>"""
    for c in CH:
        en,cn,n,m=units[c]
        h+=f'<div class="unitline"><a class="unitname" href="#U{c}-00"><strong>Unit {c}</strong><span>{en}</span><b>{starts[c]}</b></a><div class="intro">{cn}　<span>{len(data[c])} 个专题　·　{n} 个主考小问　·　{m} 分</span></div><div class="parts">'
        for uid,topic in groups[c]:
            no=uid[:3] if c!='7' else uid
            h+=f'<a href="#{uid}"><b>{no}</b> {topic}</a>'
        h+='</div></div>'
    h+="""
    <div class="legend"><b>目录使用</b>　点击单元标题进入分目录，点击下方英文考点直达正文。页脚可返回目录。<br>
    <b>题卷与评分标准</b>　<span class="s">s25·12</span> 9618 主卷　<span class="s o">9608 w17·11</span> 旧卷补充　<span class="pts">2 分</span> 同一小问合写的得分点<br>
    <b>笔记标记</b>　<span class="k2 x">可不背</span> 灰字保留 MS 备选。<span class="nm">灰色斜体</span>与橙色思路框用于非 MS 补充。</div>
    <p><b>收录范围</b>　2021 年夏季至 2026 年夏季，共 33 套 9618 Paper 1 题卷与评分标准。同题卷合并统计，跨单元小问只计入主考单元。题干为转述，英文作答句按给分意思归并。</p>"""
    return h

def pages(tab,c,first,total,front=''):
    tab.goto((P/f'Unit{c}_MS.html').as_uri())
    tab.add_style_tag(content=style)
    en,cn,_,_=units[c]
    info=tab.evaluate(prepare,dict(c=c,items=data[c],en=en,cn=cn,first=first,count=total,front=front))
    for row in info:
        assert not row['defects'] and row['bottom']<1270,(row['id'],row['defects'],row['bottom'])
    print('sheet',c,first,total,[(r['id'],r['width'],r['bottom']) for r in info] if first==1 else len(info),flush=True)
    raw=tab.pdf(format='A4',print_background=True,scale=0.83,prefer_css_page_size=True,display_header_footer=False)
    doc=fitz.open(stream=raw,filetype='pdf')
    if len(doc)!=len(info):print([(f.number,f.get_text()[:28],f.get_text()[-30:]) for f in doc])
    assert len(doc)==len(info),(len(doc),len(info))
    for f,row in zip(doc,info):
        urls=row['dests']
        anchors=f.get_links()
        row['links']=[(urls[int(link['uri'].rsplit('/',1)[1])],link['from']) for link in anchors]
        assert set(urls)==set(x for x,_ in row['links']),(row['id'],set(urls)-set(x for x,_ in row['links']))
    return doc,info
def save(book,rows,chapters,name):
    from collections import Counter
    from unicodedata import normalize
    ids={r['id']:i for i,r in enumerate(rows)}
    assert len(ids)==len(book)
    toc=[]
    if 'all' in ids:toc.append([1,'9618 AS · Paper 1　总目录',1])
    for c in chapters:
        toc.append([1,f'Unit {c}　{units[c][1]}　{units[c][0]}',ids['U'+c+'-00']+1])
        toc.extend([2,f'{uid}　{en}　{cn}',ids[uid]+1] for uid,en,cn in data[c])
    book.set_toc(toc,collapse=1)
    book.set_metadata({'title':'CAIE 9618 AS · Paper 1　'+('Units 4–7' if len(chapters)>1 else 'Unit '+chapters+' '+units[chapters][0])+' · MS 背诵笔记','subject':'Computer Science AS · 2027–2029'})
    for f,row in zip(book,rows):
        for url,rect in row['links']:
            if url.startswith('#'):
                link=dict(kind=fitz.LINK_GOTO,page=ids[url[1:]],to=fitz.Point(0,0))
            elif url.startswith('https://'):
                link=dict(kind=fitz.LINK_URI,uri=url)
            else:
                u=urlsplit(url)
                dest=P/unquote(u.path)
                assert dest.is_file() and dest.suffix=='.pdf',url
                link=dict(kind=fitz.LINK_GOTOR,file=os.path.relpath(dest,OUT).replace('\\','/'),page=int(u.fragment[5:])-1,to=fitz.Point(0,1000))
            link['from']=rect
            f.insert_link(link)
    path=OUT/(name+'.pdf')
    book.save(path,deflate=True,garbage=4,use_objstms=1)
    def counts(t):
        return Counter(a for a in normalize('NFKC',t).lower() if a.isalnum())
    with fitz.open(path) as rd:
        assert len(rd)==len(rows) and rd.get_toc()==toc
        for i,(f,row) in enumerate(zip(rd,rows)):
            links=f.get_links()
            assert len(links)==len(row['links']),(i,len(links),len(row['links']))
            assert not any('nav.invalid' in l.get('uri','') for l in links)
            assert {ids[url[1:]] for url,_ in row['links'] if url.startswith('#')}=={l['page'] for l in links if l['kind']==fitz.LINK_GOTO}
            txt=f.get_text()
            assert f'{i+1} / {len(rd)}' in txt,(row['id'],txt[-100:])
            missing=counts(row["txt"])-counts(f.get_text(clip=fitz.Rect(0,0,595,799)))
            if missing: print("Check text",row['id'],missing.most_common(20),flush=True)
            if any(b[3]>795 and b[1]<803 for b in f.get_text('blocks')):print('Bottom margin',row['id'])
    print(path,len(rows),'pages',sum(len(r['links']) for r in rows),'links',flush=True)

def write_volumes(tab):
    starts={}
    total=1
    for c in CH:
        starts[c]=total+1
        total+=len(data[c])+1
    allpages=fitz.open()
    cover,rows=pages(tab,'4',1,total,overview(starts))
    allpages.insert_pdf(cover,links=False)
    for c in CH:
        d,info=pages(tab,c,starts[c],total)
        allpages.insert_pdf(d,links=False)
        rows.extend(info)
    save(allpages,rows,CH,'9618_P1_Units4-7_MS')
    for c in CH:
        d,info=pages(tab,c,1,len(data[c])+1)
        single=fitz.open()
        single.insert_pdf(d,links=False)
        save(single,info,c,f'9618_P1_Unit{c}_MS')

if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXE',r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),headless=True)
        tab=browser.new_page(viewport={'width':952,'height':1346})
        tab.emulate_media(media='screen')
        write_volumes(tab)
        browser.close()
