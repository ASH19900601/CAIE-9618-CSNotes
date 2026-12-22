"""排版 MS 笔记。运行 python -I -X utf8 notes.py 4 5 6 7 生成阅读页。"""
from pathlib import Path
from collections import defaultdict
import csv,html,re,sys

S=Path(__file__).resolve().parent
P=S.parent.parent
def read(p):return (S/p).read_text(encoding="utf-8-sig")
e=html.escape
papers=defaultdict(list)
source={}
for i,session,variant,q,qp,ms,m,t,k,a,n in list(csv.reader(read('../9618.tsv').splitlines(),delimiter='\t'))[1:]:
    source[i]=(q,qp,ms,m,t,a,n)
    papers[i].append(session+'-'+variant)
for row in read('../9608.txt').splitlines():
    info,a,n=row.split('|')
    i,p,q,qp,ms,m,t,k=info.split()
    source[i]=(q,qp,ms,m,t,a,n)
    papers[i].append(p)
    if p=='w17-11':papers[i].append('w17-13')
for path in ['../Unit4/补题.txt','补题5.txt']:
    for row in read(path).splitlines():
        info,a,n=row.split('|')
        i,p,q,qp,ms,m=info.split()
        unit='4.2' if i.startswith('o4') else ('5.2' if i=='o503' else '5.1')
        source[i]=(q,qp,ms,m,unit,a,n)
        papers[i].append(p)
        if p=='w17-11':papers[i].append('w17-13')
names={}
for x in '4567':
    for j,r in enumerate([r for r in read('../U'+x+'.txt').splitlines() if r.startswith('# ')],1):
        names[x,f'{j:02d}']=r.split('|')[2]
practice={i for l in read('../题组.txt').splitlines() for i in l.split('|')[2].split()}
headings={'4':['Processor Fundamentals','4.1 CPU Architecture　4.2 Assembly Language　4.3 Bit Manipulation',19],
          '5':['System Software','5.1 Operating Systems　5.2 Language Translators',23],
          '6':['Security, Privacy and Data Integrity','6.1 Data Security　6.2 Data Integrity',24],
          '7':['Ethics and Ownership','7.1 Professional Ethics, Software Licences and AI',25]}
def old(i):return i.startswith('o')
def link(i,p,d):
    num=source[i][1 if d=='qp' else 2].split('-')[0]
    return f'Originals/{"9608" if old(i) else "9618"}/{p}-{d}.pdf#page={num}'
def paper_tag(i,p,title='',short=False):
    c='s o' if old(i) else 's'
    text=('9608 ' if old(i) and not short else '')+p.replace('-','·')
    return f'<a class="{c}" title="{e(title)}" href="{link(i,p,"ms")}" target="_blank">{text}</a>'
def qref(i):
    p=papers[i][0]
    return paper_tag(i,p,'查看评分标准')+f' <a class="qno" title="打开题卷" href="{link(i,p,"qp")}" target="_blank">Q{source[i][0]}</a>'
def ref(ids):
    if not ids:return ''
    groups={}
    for i in ids.split():
        used.add(i)
        if i==current and len(ids.split())==1:continue
        for p in papers[i]:groups.setdefault((old(i),p),[]).append(i)
    ans=[]
    seen_old=False
    for o,p in sorted(groups,key=lambda z:(z[0],-int(z[1][1:3]),z[1][0]=='s',z[1][-2:])):
        nums=groups[o,p]
        tooltip=' · '.join('Q'+source[j][0]+' '+source[j][5] for j in dict.fromkeys(nums))
        ans.append(paper_tag(nums[0],p,tooltip,seen_old))
        if o:seen_old=True
    return ''.join(ans)
links={
    'NIST':('NIST · Digital Signature Standard','https://csrc.nist.gov/pubs/fips/186-5/final'),
    'OSI':('OSI · Open Source Definition','https://opensource.org/osd'),
    'GNU':('GNU · Free Software Definition','https://www.gnu.org/philosophy/fsfs/rms-essays.pdf#page=49'),
    'WIPO':('WIPO · Copyright','https://www.wipo.int/en/web/copyright'),
    'IEA1':('IEA · Energy demand from AI','https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai'),
    'IEA2':('IEA · AI and climate change','https://www.iea.org/reports/energy-and-ai/ai-and-climate-change'),
    'S6':('9618 考纲 p.24','Originals/syllabus.pdf#page=24'),
    'S7':('9618 考纲 p.25','Originals/syllabus.pdf#page=25')
}
def bookref(m):
    label,url=links[m[1]]
    return f'<a class="s kb" target="_blank" href="{url}">{label}</a>'
def inline(t):
    h=re.sub(r'{{(\w+)}}',bookref,e(t))
    h=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',h)
    h=re.sub(r'\[\[([o0-9 ]+)\]\]',lambda m:ref(m[1]),h)
    h=re.sub(r'⟨(.+?)⟩',r'<code>\1</code>',h)
    h=re.sub(r'__([^_]+)__',r'<u>\1</u>',h)
    for key,c in [('优','p'),('缺','m'),('情景例子·可省略','x'),('由对面推出','r'),('可不背','x')]:
        h=h.replace('『'+key+'』',f'<span class="k2 {c}">{key}</span>')
    return h.replace('↵','<br>')
def bilingual(txt):
    a,_,b=txt.partition(' · ')
    return inline(a)+(f'<span class="zh">{inline(b)}</span>' if b else '')
def rowtxt(raw):
    text,ids,score=(raw.split('|')+['',''])[:3]
    return inline(text)+ref(ids)+(f'<span class="pts">{e(score)}</span>' if score else '')
def matrix(spec,rows):
    widths,head=spec.split('|')
    wid=widths.split()
    h=head.split('§')
    kind=wid.pop(0) if not wid[0].isdigit() else 'c'
    assert len(wid)==len(h) and sum(map(int,wid))==100,(spec,wid)
    cols=''.join(f'<col style="width:{w}%">' for w in wid)
    th=''.join('<th>'+inline(v)+'</th>' for v in h)
    body=[]
    for row in rows:
        cells=row.split('§')
        assert len(cells)==len(h),(head,row)
        cells=[rowtxt(s) for s in cells]
        if kind=='c' and '<br>' in cells[0] and '<code>' not in cells[0]:
            left,cn=cells[0].split('<br>',1)
            cells[0]=left+'<span class="zh">'+cn+'</span>'
        tds=[]
        for n,value in enumerate(cells):
            cl='na' if value=='—' else 'k' if kind=='c' and n==0 else ''
            if '<br>• ' in value:
                first,*rest=value.split('<br>• ')
                value=first+''.join(f'<span class="indent">• {r}</span>' for r in rest)
            tds.append(f'<td class="{cl}" data-name="{e(h[n])}">{value}</td>')
        body.append('<tr>'+''.join(tds)+'</tr>')
    return f'<div class="tablearea"><table class="cmp {kind} n{len(h)}"><colgroup>{cols}</colgroup><thead><tr>{th}</tr></thead><tbody>{"".join(body)}</tbody></table></div>'
def origin_list(ids):
    result=[]
    for i in sorted(ids,key=lambda i:(old(i),int(i.lstrip('o')))):
        q,qp,ms,m,t,a,n=source[i]
        pairs=[]
        for p in papers[i]:
            pages=' '.join(f'<a target="_blank" href="{link(i,p,d)}">{d.upper()} {num}</a>' for d,num in [('qp',qp),('ms',ms)])
            pairs.append(f'<span class="pair">{paper_tag(i,p)} Q{q}　{pages}</span>')
        answer=f'<a href="U{t[0]}.html#q{i}">看解答 →</a>' if i in practice else e(n)
        result.append(f'<div class="item" data-id="{i}"><div>{"　".join(pairs)}　<b>[{m}]</b></div>{e(a)}　{answer}</div>')
    return f'<details class="sources"><summary>本节原题和评分标准　{len(ids)} 小问<span>题干为转述</span></summary>{"".join(result)}</details>'
def article(lines):
    global used,current
    current=None
    used=set()
    tokens=[l.split(' ',1) for l in lines if l.strip()]
    out=[]
    opened=listing=False
    def start():
        nonlocal opened
        if not opened:
            out.append('<div class="box"><div class="bd">')
            opened=True
    def endlist():
        nonlocal listing
        if listing:out.append('</ul>')
        listing=False
    def end(extra=''):
        nonlocal opened
        global current
        endlist()
        if opened:out.append('</div>'+extra+'</div>')
        elif extra:out.append(extra)
        opened=False
        current=None
    j=sec=0
    while j<len(tokens):
        typ,t=tokens[j]
        j+=1
        if typ not in ('-','+','B','~'):endlist()
        if typ in ('##','L','?','M','!','&','n','^'):end()
        if typ=='L':
            ids,txt=t.split('|')
            used.update(ids.split())
            out.append('<div class="legend">合并自 '+'、'.join(qref(i) for i in ids.split())+'。'+inline(txt)+'</div>')
        elif typ=='##':
            sec+=1
            out.append(f'<h2>{chr(9311+sec)} {bilingual(t)}</h2>')
        elif typ in ('?','M'):
            parts=t.split('|')
            i,score=parts[:2]
            current=i
            used.add(i)
            title=qref(i)
            if len(papers[i])>1:title+='　同卷 '+paper_tag(i,papers[i][1])
            title+='　'+inline(score)
            hd=f'<div class="hd"><span class="mk">[{source[i][3]}]</span>{title}</div>'
            ask=''
            if typ=='?':
                question=parts[2] if len(parts)>2 else source[i][5]
                ask='<div class="qp"><span class="lb">题干为转述</span>'+inline(question)+'</div>'
            out.append('<div class="box">'+hd+ask+'<div class="bd">')
            opened=True
        elif typ=='@':
            rows=[]
            while j<len(tokens) and tokens[j][0]==':':
                rows.append(tokens[j][1])
                j+=1
            if opened and current is None:end()
            out.append(matrix(t,rows))
        elif typ=='^':
            rows=[]
            while True:
                i,choice=t.split('|')
                used.add(i)
                q,_,_,m,_,a,_=source[i]
                rows.append(f'[[{i}]] Q{q}§{a}§{m}§{choice}')
                if j==len(tokens) or tokens[j][0]!='^':break
                t=tokens[j][1]
                j+=1
            out.append(matrix('marks 21 34 8 37|QP§问法（题干为转述）§分值§主记可写',rows))
        elif typ=='%':
            out.append(read('../'+t+'.html'))
        elif typ in ('-','+','B','~'):
            start()
            if not listing:out.append('<ul class="ms">')
            listing=True
            cls={'-':'','+':'ex','B':'use','~':'opt'}[typ]
            prefix={'+':'… ','~':'<span class="k2 x">可不背</span>'}.get(typ,'')
            out.append(f'<li class="{cls}">{prefix}{rowtxt(t)}</li>')
        elif typ=='S':
            start()
            out.append('<div class="sub">'+bilingual(t)+'</div>')
        elif typ=='=':
            start()
            out.append('<p class="example">'+rowtxt(t)+'</p>')
        elif typ=='>':
            end('<div class="an"><span class="lb">思路（非 MS）</span>'+rowtxt(t)+'</div>')
        elif typ=='!':
            out.append('<div class="warn">⚠ '+rowtxt(t)+'</div>')
        elif typ=='&':
            out.append('<div class="note nm">'+rowtxt(t)+'（补充笔记，非 MS）</div>')
        elif typ=='n':
            out.append('<div class="note">'+rowtxt(t)+'</div>')
        else:raise ValueError((typ,t))
    end()
    return ''.join(out),used
def cover(ch,contents,sourceids):
    unit,subs,pg=headings[ch]
    totalmarks=sum(int(source[i][3]) for i in sourceids if not old(i) and source[i][4][0]==ch)
    main=sum(not old(i) and source[i][4][0]==ch for i in sourceids)
    supplement=sum(old(i) for i in sourceids)
    linked=len(sourceids)-supplement-main
    extra=f'。另有 {linked} 道跨章关联题，单独标出' if linked else ''
    toc=''.join(f'<a href="#{uid}"><b>{uid}</b> {e(en)}</a>' for uid,en in contents)
    return f'''<section class="sheet"><div class="art cover" id="U{ch}-00"><h1>CAIE 9618 AS · Unit {ch} {unit}</h1>
<div class="subtitle">{subs} — MS 背诵笔记（合并去重版）</div>
<div class="legend"><b>怎么用</b>　每个得分意思单列，同义项合并。点卷号查 MS，点题号查 QP。每节末尾可展开全部对应小问。<br>
<span class="s">s25·12</span> 9618　s = May/June，w = Oct/Nov，末两位为卷别。<br>
<span class="s o">9608 w17·11</span> 旧卷补充，同一组的后续旧卷省去 9608。<br>
<span class="pts">2 分</span> 同一小问分点合写。<b>粗体</b> 标出填空用词、术语或要展开的理由。<br>
<span class="k2 x">可不背</span> 灰字保留 MS 备选。<span class="nm">灰色斜体为非 MS 补充</span>。题干为转述，作答句按评分意思整理。</div>
<p><b>检索范围</b>　9618 Paper 1，2021 May/June 至 2026 May/June 共 33 套 QP 和 MS。同题卷合并后，本单元 {main} 个主考小问，共 {totalmarks} 分。引用 9608 旧题 {supplement} 道{extra}。<a href="Originals/syllabus.pdf#page={pg}" target="_blank">2027–2029 考纲 p.{pg}</a></p>
<div class="toc">{toc}</div></div>
<footer><a href="MS.html#unit{ch}">图片总目录</a><a href="PNG/Unit{ch}_MS/U{ch}-00.png">目录图片</a><a href="Source/MS/Unit{ch}.txt">可编辑底稿</a><a href="U{ch}.html#practice">按考法练习 ↗</a></footer></section>'''
def render(ch):
    sheets=[]
    toc=[]
    allids=set()
    for item in re.split('(?m)^# ',read('Unit'+ch+'.txt'))[1:]:
        title,*ls=item.strip().splitlines()
        uid,en,cn,mode,cards=title.split('|')
        toc.append((uid,en))
        inner,seen=article(ls)
        allids.update(seen)
        practice_links='　'.join(f'<a href="U{ch}.html#pU{ch}-{j}">{names[ch,j]} ↗</a>' for j in cards.split())
        sheets.append(f'''<section class="sheet"><div class="art" id="{uid}"><h1><span class="num">{uid}</span>{e(en)}</h1>{inner}</div>
{origin_list(seen)}
<footer><a href="PNG/Unit{ch}_MS/{uid}.png">本节图片 ↗</a><span>练习　{practice_links}</span><a href="#top">目录 ↑</a></footer></section>''')
    required={i for i in practice if source[i][4][0]==ch}
    assert not required-allids,required-allids
    parts=dict.fromkeys(uid[:3] for uid,en in toc)
    nav=''.join(f'<a href="#{k}-A">{k}</a>' for k in parts)
    if ch=='7':
        nav='<a href="#7.1-A">伦理</a><a href="#7.1-E">许可</a><a href="#7.1-J">AI</a>'
    other={'4':'5','5':'4','6':'7','7':'6'}[ch]
    other_link=f'<a href="Unit{other}_MS.html">Unit {other}</a>' if (S/f'Unit{other}.txt').exists() else ''
    nav=f'''<nav><div><a href="MS.html">9618 / P1</a><a href="#top">目录</a>{nav}<button id="grays">隐藏备选</button><button id="tags">精简标签</button>{other_link}</div></nav>'''
    style=read('paper.css')
    js=read('paper.js')
    if ch=='4':
        style+=read('figures.css')
        js+=read('shifts.js')
    elif ch=='5':
        style+=read('diagrams.css')
        js+=read('debug.js')
    title=f'Unit {ch} {headings[ch][0]} · 9618 AS'
    h=f'''<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{style}</style></head><body id="top">{nav}<main>{cover(ch,toc,allids)}{''.join(sheets)}</main><script>{js}</script></body></html>'''
    (P/f'Unit{ch}_MS.html').write_text(h,encoding='utf-8')
    print('Unit',ch,len(sheets),'topics',len(allids),'questions')
if __name__=='__main__':
    for ch in sys.argv[1:] or '4567':render(ch)
