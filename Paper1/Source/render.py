"""使用 Python 3 重新排版。编号和题目的对应关系见 9618.tsv 和 9608.txt。"""
import sys,html,re,csv,json
from collections import defaultdict
from pathlib import Path
S=Path(__file__).resolve().parent
P=S.parent
sys.stdout.reconfigure(encoding="utf-8")
def read(p):return (S/p).read_text(encoding='utf-8-sig')
def save(p,t):(P/p).write_text(t,encoding='utf-8')
e=html.escape
chapters=['','Information representation|信息表示','Communication|通信与网络','Hardware|硬件与逻辑电路','Processor fundamentals|处理器基础','System software|系统软件','Security, privacy and data integrity|安全、隐私与数据完整性','Ethics and ownership|职业伦理与所有权','Databases|数据库']
zh=lambda i:chapters[int(i)].split('|')[1]
eng=lambda i:chapters[int(i)].split('|')[0]
pg=[0,14,16,17,19,23,24,25,25]
topics=dict(l.split(' ',1) for l in '''1.1n 数制、单位与运算
1.1c 字符集
1.2g 位图与矢量图
1.2s 声音采样
1.3 压缩
2.1a 网络模型与拓扑
2.1b 云计算
2.1c 传输介质与接入方式
2.1d 网络设备与以太网
2.1e 比特流
2.1f 互联网与万维网
2.1g IP 地址与子网
2.1h URL 与 DNS
3.1a 设备选择与嵌入式系统
3.1b 打印、声音、触控与 VR
3.1c 二级存储
3.1d 内存与缓冲区
3.1e 监测与控制
3.2 逻辑门与电路
4.1a 架构、寄存器、总线与性能
4.1b 取指执行与中断
4.2 汇编和寻址
4.3 位操作
5.1a 操作系统
5.1b 实用软件与程序库
5.2a 翻译程序
5.2b 集成开发环境
6.1 数据安全
6.2 数据完整性
7.1a 职业伦理
7.1b 版权与软件许可
7.1c 人工智能
8.1a 关系数据库与实体关系
8.1b 规范化与设计
8.2 数据库管理系统
8.3 SQL 读写与改错'''.splitlines())
# Same paper under two variant numbers.
mirrors={'s15-11':'s15-12','s16-11':'s16-12','w15-11':'w15-13','w16-11':'w16-13','s17-11':'s17-13','w17-11':'w17-13'}
Q={}; originals=defaultdict(list)
for i,s,v,q,qp,ms,m,t,k,a,n in list(csv.reader(read('9618.tsv').splitlines(),delimiter='\t'))[1:]:
    row=[s+'-'+v,q,qp,ms,m,t,k,a,n]
    if i not in Q:Q[i]=row
    originals[i].append(row)
for row in read('9608.txt').splitlines():
    head,a,n=row.split('|')
    i,s,q,qp,ms,m,t,k=head.split()
    Q[i]=[s,q,qp,ms,m,t,k,a,n]
    originals[i].append(Q[i])
    if s in mirrors:originals[i].append([mirrors[s],*Q[i][1:]])
urls=json.loads(read('urls.json'))
queries=dict(s.split('\n',1) for s in re.split('(?m)^# ',read('SQL.txt').strip()) if s)
traces={}
for sec in re.split('(?m)^# ',read('追踪.txt').strip())[1:]:
    intro,*steps=sec.strip().splitlines()
    i,info=intro.split('|')
    rows=[]
    for step in steps:
        op,effect,why=step.split('|')
        rows.append(f'<li><code>{e(op)}</code><b>{e(effect)}</b><span>{e(why)}</span></li>')
    traces[i]=(f'<div class="trail"><b>逐步演算</b>　<small>按原题推演 · 非 MS 原文</small><p>{e(info)}</p>'
               '<div class="trControls"><button class="prev">上一步</button><output></output><button class="next">下一步</button><button class="all">看全过程</button></div>'
               f'<input type="range" aria-label="演算位置" min="1" max="{len(rows)}" value="1"><ol aria-live="polite">'+''.join(rows)+'</ol></div>')
def sql(i,withsource=True):
    label='逐行改正' if i in ('917','919') else 'SQL 示例'
    return f'<div class="sql"><em>{label}</em>'+e(queries[i].rstrip())+(refs(i) if withsource else '')+'</div>'
code=lambda i:'9608' if i.startswith('o') else '9618'
def label(i,s):return ('9608 ' if i.startswith('o') else '')+s.replace('-','·')
def tag(i,st,content,href,title='',cls='s'):
    cl=cls+(' o' if i.startswith('o') else '')
    return f'<a class="{cl}" title="{e(title)}" href="{href}">{content}</a>'
def loc(i,s,d,number):
    return f'Originals/{code(i)}/{s}-{d}.pdf#page={number.split("-")[0]}'
def pages(i,from_card=False):
    parts=[]
    if note_ids is not None:note_ids.add(i)
    for s,q,qp,ms,m,t,k,a,n in originals[i]:
        if from_card and note_ids is None:
            href=('#q'+i if i in active_ids else 'U'+t[0]+'.html#q'+i)
            ln=tag(i,s,label(i,s),href,'查看小问的评分提示')
        else:
            ln=tag(i,s,label(i,s),loc(i,s,'ms',ms),'打开 MS 原页')
        ln+=' '+e('Q'+q)
        for ty,pa in [('qp',qp),('ms',ms)]:
            ln+=f' <a class="page" target="_blank" rel="noopener" href="{loc(i,s,ty,pa)}">{ty.upper()} {pa}</a>'
        parts.append('<span class="pair">'+ln+'</span>')
    return ' '.join(parts)
note_ids=None
def refs(ids):
    if note_ids is not None:note_ids.update(ids.split())
    groups=defaultdict(list)
    for i in ids.split():
        for s,q,qp,ms,m,t,k,a,n in originals[i]:
            groups[(code(i),s)].append(i)
    out=[]
    for c,s in sorted(groups,key=lambda x:(x[0]=='9608',-int(x[1][1:3]),-ord(x[1][0]),x[1][4:])):
        ii=groups[c,s];i=ii[0]
        other='U'+Q[i][5][0]+'.html' if i in mapping else 'Practice.html'
        target=('' if i in active_ids else other)+'#q'+i
        if note_ids is not None:target=loc(i,s,'ms',Q[i][3])
        title=' · '.join('Q'+Q[j][1]+' '+Q[j][-2] for j in dict.fromkeys(ii))
        out.append(tag(i,s,label(i,s),target,title))
    return ''.join(out)
references={
    'NIST':('NIST · Digital Signature','https://csrc.nist.gov/glossary/term/digital_signature'),
    'WIPO':('WIPO · 软件版权','https://www.wipo.int/en/web/copyright/faq-copyright'),
    'OSI':('OSI · 开源定义','https://opensource.org/osd'),
    'IEA':('IEA · 服务器和冷却耗电','https://www.iea.org/reports/energy-and-ai/energy-demand-from-ai'),
    'SYL':('考纲 p.25','Originals/syllabus.pdf#page=25'),
}
def inline(t):
    h=e(t)
    h=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',h)
    h=re.sub(r'__(.+?)__',r'<u>\1</u>',h)
    h=re.sub(r'~~(.+?)~~',r'<u class="fk">\1</u>',h)
    h=re.sub(r'\[\[([o0-9 ]+)\]\]',lambda m:refs(m[1]),h)
    h=re.sub(r'⟨(.+?)⟩',r'<code>\1</code>',h)
    h=re.sub(r'\{\{([A-Z]+)\}\}',lambda m:' <a class="ext" href="'+references[m[1]][1]+'">'+references[m[1]][0]+' ↗</a>',h)
    return h.replace('↵','<br>')
def er(layout,edges,portrait=False):
    grid=[row.split() for row in layout.split('/')]
    cols=len(grid[0])
    nodes=sum(grid,[])
    shapes=[];labels=[]
    def centre(k):
        y,x=divmod(k-1,cols)
        if portrait:x,y=y,x
        return (x*276+131,y*100+34)
    for j,name in enumerate(nodes,1):
        if name=='.':continue
        x,y=centre(j)
        shapes.append(f'<rect x="{x-106}" y="{y-21}" width="212" height="42" rx="3"/><text x="{x}" y="{y+5}">{e(name)}</text>')
    for edge in edges.split():
        a,b=int(edge[0]),int(edge[2])
        va,vb=centre(a),centre(b)
        assert (va[0]==vb[0])!=(va[1]==vb[1]) and '.' not in (nodes[a-1],nodes[b-1])
        def end(u,v,fork):
            dx=(v[0]>u[0])-(v[0]<u[0])
            dy=(v[1]>u[1])-(v[1]<u[1])
            x,y=u[0]+dx*106,u[1]+dy*21
            if fork:shapes.append(f'<path class="fork" d="M{x+dy*10} {y+dx*10} L{x+dx*17} {y+dy*17} L{x-dy*10} {y-dx*10}"/>')
            return f'{x} {y}'
        m=edge[1]
        start=end(va,vb,m=='=')
        stop=end(vb,va,m!='-')
        shapes.append(f'<path d="M{start} L{stop}"/>')
        labels.append(nodes[a-1]+{'=':' M:M ','>':' 1:M ','-':' 1:1 '}[m]+nodes[b-1])
    w,h=(len(grid),cols) if portrait else (cols,len(grid))
    style='portrait' if portrait else ('landscape' if cols==3 else 'square')
    svg=f'<svg role="img" aria-label="{e(" / ".join(labels))}" class="erd {style}" viewBox="0 0 {w*276-14} {h*100-32}">'+''.join(shapes)+'</svg>'
    if portrait:return svg
    if cols==3:svg+=er(layout,edges,True)
    return '<div class="wrap">'+svg+'</div>'
def table(rows,cl=''):
    size=len(rows[0])
    def oneline(row,tag):
        assert len(row)==size,(row,rows[0])
        return '<tr>'+''.join(f'<{tag}>{a}</{tag}>' for a in row)+'</tr>'
    return f'<div class="wrap"><table class="{cl} n{size}"><thead>'+oneline(rows[0],'th')+'</thead><tbody>'+''.join(oneline(r,'td') for r in rows[1:])+'</tbody></table></div>'
block={'-':('line',''),'+':('exp',''),'~':('gray','MS 备选 · 可不背'),'!':('warn','给分提醒'),'>':('idea','思路 · 非 MS'),'&':('editor','补充 · 非 MS'),'=':('ex','例'),'$':('sql','示例'),'∆':('extra','由对面推出 · 非 MS')}
def content(lines):
    buf=[];rows=[];mode=''
    def close():
        if rows:buf.append(table(rows,mode));rows.clear()
    for line in lines:
        typ,raw=line.split(' ',1);parts=raw.split('|')
        if typ not in [':','^'] or (typ=='^' and mode!='margin'):close()
        if typ=='##':buf.append('<h3>'+inline(raw)+'</h3>');continue
        if typ=='?':
            i,ex=parts
            buf.append(f'<div class="qp"><div class="qhd"><div>{pages(i,True)} <b>{inline(ex)}</b></div><strong>[{Q[i][4]}]</strong></div><div class="ask"><em>题干为转述</em>{e(Q[i][-2])}</div></div>')
            continue
        if typ=='%':
            buf.append(read(parts[0]+'.html'));continue
        if typ=='*':
            buf.append(er(*parts));continue
        if typ=='SQL':
            buf.append(sql(raw));continue
        if typ=='^':
            i,txt=parts
            mode='margin'
            if not rows:rows.append(['QP','问法 · 题干为转述','分值','主记能写几点'])
            rows.append([refs(i)+' Q'+e(Q[i][1]),e(Q[i][-2]),Q[i][4],inline(txt)]);continue
        assert len(parts)<=3,line
        body,ids,badge=(parts+['',''])[:3]
        tail=refs(ids)+(f'<span class="pts">{e(badge)}</span>' if badge else '')
        if typ in ('@',':'):
            if typ=='@':mode='cmp'
            cells=[inline(v) for v in body.split('§')]
            cells[-1]+=tail
            rows.append(cells)
            continue
        cls,lb=block[typ]
        if typ=='+' and not body.startswith('…'):body='… '+body
        if lb:lb=f'<em>{lb}</em>'
        buf.append(f'<div class="{cls}">{lb}{inline(body)}{tail}</div>')
    close()
    return '\n'.join(buf)
def figure(ch,num,head,lines):
    topic,en,cn,mode=head.split('|')
    assert topic in topics and topic.startswith(str(ch)),head
    uid=f'U{ch}-{num:02d}'
    h=f'<div class="art" id="{uid}"><header><div class="kicker"><span>CAIE 9618 &nbsp; / &nbsp; PAPER 1 &nbsp; / &nbsp; {topic[:3]}</span><span>{uid}　{mode}</span></div><h2>{e(en)} <small>{e(cn)}</small></h2><div class="legend">按 QP 与 MS 归并 · 英文为得分意译　<b>9618</b> 蓝灰　<b class="orange">9608</b> 补充　<span>灰底为可不背的 MS 内容</span></div></header>'
    return topic,uid,cn,en,h+content(lines)+'</div>'
def load_ch(ch):
    bits=read(f'U{ch}.txt').strip().splitlines();ls=[]
    for line in bits:
        if not line.strip():continue
        if line.startswith('# '):
            ls.append((line[2:],[]))
        else:ls[-1][1].append(line.strip())
    return [figure(ch,num,a,b) for num,(a,b) in enumerate(ls,1)]
units=range(4,9)
focus=[i for i in Q if int(Q[i][5][0]) in units]
families=defaultdict(list)
mapping={}
for row in read('题组.txt').splitlines():
    card,name,members=row.split('|')
    uid='U'+card
    families[uid].append((name,members.split()))
    for i in members.split():
        assert i not in mapping,(i,name)
        mapping[i]=(uid,name)
assert set(mapping)==set(focus)
def question(i,t=None):
    s,q,qp,ms,m,tp,k,a,n=Q[i]
    major=tp.split(',')[0]
    ch=major[0]
    stems=' '.join(x[0] for x in originals[i])
    if t and major!=t:
        return f'<div class="cross"><span>关联题</span> {e(a)} <a href="U{ch}.html#q{i}">到 {topics[major]} 查看 →</a></div>'
    uid,name=mapping[i]
    cn,en=names[uid]
    other=''.join(f'<a class="xt" href="U{j[0]}.html#t{j}">{j[:3]} {topics[j]}</a>' for j in tp.split(',') if j!=t and int(j[0]) in units)
    prefix='' if t else f'U{ch}.html'
    note=f'<a class="xt tocard" href="{prefix}#{uid}">↖ {uid}　{cn}</a>'
    example=sql(i,False) if i in queries else traces.get(i,'')
    keywords=e(' '.join([code(i),tp,k,topics[major],name,cn,en]))
    return f'<article class="task" id="q{i}" data-tags="{keywords}" data-stems="{stems}" data-question="{q}" data-unit="{ch}" data-code="{code(i)}" data-kind="{k}"><div class="meta"><div>{pages(i)}</div><strong>{e(k)}　[{m}]</strong></div><details><summary>{e(a)}</summary><div class="answer">{e(n)}{example}</div></details>{note}{other}</article>'
def practice_for(uid,t):
    cn,en=names[uid]
    h=[f'<div class="topiclist" id="p{uid}"><h3><a href="#{uid}">{uid}　{cn} ↗</a></h3>']
    for name,ids in families[uid]:
        ranks=[int(Q[i][4]) for i in ids]
        badge=str(min(ranks)) if min(ranks)==max(ranks) else str(min(ranks))+'–'+str(max(ranks))
        h.append(f'<details class="family"><summary>{e(name)} <span>{len(ids)} 题　{badge} 分</span></summary>')
        for i in ids:
            assert Q[i][5].split(',')[0]==t,i
            h.append(question(i,t))
        h.append('</details>')
    return ''.join(h)+'</div>'
def page(file,title,body):
    style=read('style.css')
    script=read('reader.js')
    if file=='Unit4.html':
        style+='\n'+read('Unit4/style.css')
        script+='\n'+read('Unit4/read.js')
    save(file,f'<!doctype html><html lang="zh-Hans"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} · 9618 AS</title><style>{style}</style></head><body id="top">{body}<a href="#top" class="up" aria-label="回到顶部">↑</a><script>{script}</script></body></html>')
def nav(current=''):
    return '<nav><div><a class="brand" href="index.html">9618 <b>/</b> P1</a>'+''.join(f'<a class="{"here" if str(n)==current else ""}" href="U{n}.html" title="{zh(n)}">{n}</a>' for n in units)+'<a href="Review.html">查题</a><a href="Papers.html">原卷</a></div></nav>'
def search(full=False):
    h='<div class="tools"><input id="search" type="search" aria-label="筛选题目" placeholder="按卷号、题号、题意或答案筛选"><select id="codes" aria-label="考纲"><option value="">全部卷</option><option>9618</option><option>9608</option></select>'
    if full:h+='<select id="units" aria-label="章"><option value="">各章</option>'+''.join(f'<option value="{ch}">{ch} {zh(ch)}</option>' for ch in units)+'</select>'
    else:h+='<button id="families">展开题组</button>'
    return h+'<select id="kinds" aria-label="题型"><option value="">各题型</option>'+''.join(f'<option>{k}</option>' for k in sorted({Q[i][6] for i in active_ids}))+'</select><button id="answers">展开评分提示</button><button id="reset">重置</button><output id="nmatch"></output></div>'
def counts(ch):
    nums=[i for i in focus if Q[i][5][0]==str(ch)]
    a=[i for i in nums if not i.startswith('o')]
    return f'9618　{len(a)} 小问 · {sum(int(Q[j][4]) for j in a)} 分　/　9608 补充 {len(nums)-len(a)} 题'
allcards={}
names={}
for ch in units:
    active_ids={i for i in focus if Q[i][5].startswith(str(ch))}
    cards=load_ch(ch)
    allcards[ch]=cards
    names.update({uid:(title,en) for _,uid,title,en,_ in cards})
    nfamily=sum(len(families[uid]) for _,uid,*_ in cards)
    htmls=[nav(str(ch)),f'<main><div class="intro"><div class="kicker">AS COMPUTER SCIENCE　/　UNIT {ch:02d}<span>{len(cards)} 张笔记 · {nfamily} 组练习</span></div><h1>{zh(ch)} <small>{eng(ch)}</small></h1><p>{counts(ch)}　<a href="Originals/syllabus.pdf#page={pg[ch]}">考纲 p.{pg[ch]}</a></p>']
    notes_link=f'<a href="Unit{ch}_MS.html">本单元 MS 笔记 →</a>' if ch in (4,5,6,7) else ''
    htmls.append(f'<div class="navrow">{notes_link}<a href="#practice">按考法练习 ↓</a><a href="Source/U{ch}.txt">可编辑底稿</a><button id="grays">隐藏灰色备选</button></div></div>')
    for t,cn in topics.items():
        if not t.startswith(str(ch)):continue
        htmls.append(f'<div class="tocgroup"><a href="#t{t}">{t[:3]}　{cn}</a><div>'+''.join(f'<a href="#{uid}">{title}</a> ' for tt,uid,title,en,h in cards if tt==t)+'</div></div>')
    for t,uid,cn,en,h in cards:
        count=sum(len(ids) for name,ids in families[uid])
        htmls.append(f'<section class="sheet">{h}<footer><a href="PNG/U{ch}/{uid}.png">打开单张图片 ↗</a><a href="#p{uid}">本卡练习 · {count} 题 ↓</a><a href="#top">章目录 ↑</a></footer></section>')
    htmls.append('<div class="intro" id="practice"><h2>分考点练习</h2><p>点开题组，选择小问。题干为转述，点题意查看评分提示。QP 和 MS 右边是原卷页码。点题目下方的卡片编号回到对应笔记。</p></div>'+search())
    for t,cn in topics.items():
        if not t.startswith(str(ch)):continue
        extra=[i for i in focus if t in Q[i][5].split(',')[1:]]
        groups=''.join(practice_for(uid,t) for tt,uid,*_ in cards if tt==t)
        htmls.append(f'<section class="exercise" id="t{t}"><h2>{t[:3]}　{cn} <small><a href="#top">章目录 ↑</a></small></h2>'+groups+''.join(question(i,t) for i in extra)+'</section>')
    page(f'U{ch}.html',zh(ch),''.join(htmls)+'</main>')
    print(ch,len(cards),nfamily,counts(ch))
active_ids=set(focus)
assert set(names)==set(families)
assert set(queries)=={i for i in focus if Q[i][5].split(',')[0]=='8.3'}
assert set(traces)=={i for i in focus if Q[i][6]=='追踪'}
with (S/'分章小问.tsv').open('w',encoding='utf-8-sig',newline='') as fp:
    out=csv.writer(fp,delimiter='\t')
    out.writerow(['章节','节','笔记卡','卡名','题组','考纲号','场次与卷别','题号','分值','题型','题干转述','给分提示','QP页','MS页','小问编号'])
    for i,(uid,name) in mapping.items():
        s,q,qp,ms,m,tp,k,a,n=Q[i]
        out.writerow([tp[0],tp[:3],uid,names[uid][0],name,code(i),' / '.join(x[0] for x in originals[i]),'Q'+q,m,k,a,n,'p.'+qp,'p.'+ms,i])
def time_order(i):
    s=Q[i][0]
    return (code(i)=='9608',-int(s[1:3]),s[0]=='s',s[4:])
page('Review.html','第 4–8 章查题',nav()+'<main><div class="intro"><div class="kicker">QUESTION INDEX　/　AS PAPER 1</div><h1>按卷号与考点查题 <small>第 4–8 章</small></h1><p>输入 <b>s26-12 3(b)(ii)</b> 定位原题。也可搜 DLL、参照完整性或 GROUP BY。点题意查看给分和做法，点卡片编号读同类题的笔记。</p></div>'+search(True)+''.join(question(i) for i in sorted(focus,key=time_order))+'</main>')
h=[nav(),'<main><div class="intro"><div class="kicker">PAST PAPERS　/　QP + MS</div><h1>原卷与考纲</h1><p>选 QP 打开题卷，选 MS 打开评分标准。小题可从<a href="Review.html">第 4–8 章查题</a>直接跳页。年份前的 s 指 5–6 月，w 指 10–11 月。</p></div>']
for title,name in [('2027–2029 考纲','syllabus.pdf'),('考纲更新说明','update.pdf')]:
    h.append(f'<p><a href="Originals/{name}">{title}</a>　<a href="{urls[name]}">Cambridge International ↗</a></p>')
for co,years in [('9618',range(26,20,-1)),('9608',range(21,14,-1))]:
    rows=[['Series 场次','Paper 11','Paper 12','Paper 13']]
    for y in years:
        for sn in 'ws':
            if co=='9618' and y==26 and sn=='w':continue
            s=sn+str(y);r=[s+' · 20'+str(y)]
            for v in ('11','12','13'):
                links=''
                for d in ['qp','ms']:
                    f=f'{co}/{s}-{v}-{d}.pdf'
                    links+=f'<a class="page" href="Originals/{f}">{d.upper()}</a> <a class="ext" aria-label="{s}-{v} {d} 在线来源" href="{e(urls[f])}">↗</a> '
                r.append(links)
            rows.append(r)
    h.append('<h2>'+co+('　主卷' if co=='9618' else '　旧卷备查 · 仅选现行考点补充')+'</h2>'+table(rows,'papers'))
page('Papers.html','原卷与考纲',''.join(h)+'</main>')

mainids=[i for i in focus if code(i)=='9618']
raw=sum(len(originals[i]) for i in mainids)
marks=sum(int(Q[i][4]) for i in mainids)
h=[nav(),f'''<main class="home"><div class="intro"><div class="kicker">CAMBRIDGE INTERNATIONAL　/　AS COMPUTER SCIENCE　/　9618</div>
<h1>Paper 1 <small>第 4–8 章真题与笔记</small></h1>
<p>按 2027–2029 考纲整理 · 2021 年夏季至 2026 年夏季</p>
<div class="overview"><div><b>{len(names)}</b> 笔记卡</div><div><b>{sum(len(x) for x in families.values())}</b> 同类题组</div><div><b>{len(mainids)}</b> 主卷小问</div><div><b>{len(focus)-len(mainids)}</b> 旧题补充</div></div>
<div class="navrow"><a href="MS.html">第四至第七单元 MS 笔记与图片 →</a><a href="Unit4_MS.html">读第四单元</a><a href="Unit5_MS.html">读第五单元</a><a href="Unit6_MS.html">读第六单元</a><a href="Unit7_MS.html">读第七单元</a><a href="Review.html">按卷号或考点查题 ↗</a><a href="Papers.html">题卷与评分标准 ↗</a><a href="Source/分章小问.tsv" download>分章清单 TSV ↓</a></div></div><div class="grid">''']
for j,cards in allcards.items():
    desc=' · '.join(title for t,title in topics.items() if t.startswith(str(j)))
    h.append(f'<a class="unit" href="U{j}.html"><div class="kicker">UNIT {j:02d}<span>{len(cards)} 张笔记</span></div><h2>{zh(j)}</h2><div class="en">{eng(j)}</div><div class="chapdesc">{desc}</div><p>{counts(j)}</p></a>')
h.append('''<div class="unit quick"><div class="kicker">WORKED EXAMPLES　/　例题</div><h2>从题目练理解</h2>
<a href="U4.html#U4-20">改初值、方向和移位数 →</a>
<a href="U6.html#U6-16">在奇偶校验块中翻转一位 →</a>
<a href="U8.html#U8-16">图书馆借阅拆表与标键 →</a>
<a href="U8.html#U8-35">核对 SQL 错误行与改法 →</a></div>''')
h.append(f'''</div><div class="intro"><h2>用这份材料整理笔记</h2>
<p>点章名，再按目录选卡。点句末卷号可看小问，点 QP 或 MS 打开对应原页。卡片底部能打开 1800 像素宽的 PNG，也能跳到本卡的练习。</p>
<p><b>主记</b> 保留可复用的英文得分意思。<b>理解</b> 侧重过程与例题。<b>应用</b> 按具体情景配答案。题干为中文转述，英文经过归并和改写，原文见 MS。</p>
<p><span class="s">s25·12</span> 9618　<span class="s o">9608 w20·12</span> 旧卷补充　s 指 5–6 月，w 指 10–11 月，末两位为卷别。蓝色徽章说明合并行的计分。红框列出限制，灰框保留去重后未列入主记的 MS 备选。非 MS 补充另有标记。</p>
<h3>收录与去重</h3>
<p>9618 共 33 对题卷与评分标准。2021 年 s、w 两季各自的 11 与 13 卷题目相同，合并为 31 套不同试题。第 4–8 章由 {raw} 个原始小问合为 {len(mainids)} 个小问，共 {marks} 分。同考法按组归并，情景和给分限制逐卷保留。关联题只按主考点计分。</p>
<p>另选 2015–2021 年 9608 旧题 {len(focus)-len(mainids)} 道，单独计数。2026 年 10–11 月的配套试卷与 MS 未取得。优缺点表按原题上限与成对要求统计，固定答案或没有额外选点时按实列出。</p>
<p><a href="整理要求.md">项目要求</a>　<a href="Source/说明.md">编辑说明</a>　<a href="Source/题组.txt">题组底稿</a>　<a href="Source/SQL.txt">SQL 示例底稿</a>　<a href="Originals/syllabus.pdf#page=19">考纲正文</a></p></div></main>''')
page('index.html','Paper 1 第 4–8 章',''.join(h))
# Unit 4 study notes. These three earlier questions supplement the assembler table.
active_ids=set()
for row in read('Unit4/补题.txt').splitlines():
    head,a,n=row.split('|')
    i,s,q,qp,ms,m=head.split()
    Q[i]=[s,q,qp,ms,m,'4.2','填表',a,n]
    originals[i].append(Q[i])
parts={'4.1':('CPU architecture','处理器结构'),'4.2':('Assembly language','汇编语言'),'4.3':('Bit manipulation','位操作')}
note_toc=defaultdict(list)
sheets=[]
used=set()
for item in re.split('(?m)^# ',read('Unit4/笔记.txt'))[1:]:
    heading,*lines=item.strip().splitlines()
    uid,en,cn,how,cards=heading.split('|')
    key=uid[:3]
    note_toc[key].append(f'<a href="#{uid}"><b>{uid[-1]}</b> {e(cn)}</a>')
    note_ids=set()
    article=content([l.strip() for l in lines if l.strip()])
    source_ids=sorted(note_ids,key=lambda i:(time_order(i),int(i.lstrip('o'))))
    used.update(source_ids)
    note_ids=None
    refs_list=[]
    for i in source_ids:
        link=f'<a href="U{Q[i][5][0]}.html#q{i}">看解答 →</a>' if i in mapping else '<span>'+e(Q[i][-1])+'</span>'
        refs_list.append(f'<div class="srcitem" data-qid="{i}"><div>{pages(i)} <strong>[{Q[i][4]}]</strong></div><div>{e(Q[i][-2])}　{link}</div></div>')
    practice=[]
    for card in cards.split():
        target='U4-'+card
        practice.append(f'<a href="U4.html#p{target}">{names[target][0]} ↗</a>')
    sheets.append(f'''<section class="sheet"><div class="art" id="{uid}"><header>
<div class="kicker"><span>9618　/　AS PAPER 1　/　{parts[key][0].upper()}</span><span>{uid}　{how}</span></div>
<h2>{e(en)} <small>{e(cn)}</small></h2>
<div class="legend">按原卷给分意思归并 · 题干为转述　<b>9618</b> 蓝灰　<b class="orange">9608</b> 旧卷补充　灰框为可不背的 MS 备选</div>
</header>{article}</div>
<details class="sources"><summary>本页出处与原题　{len(source_ids)} 小问<span>题干为转述　·　QP / MS</span></summary>{''.join(refs_list)}</details>
<footer><a href="PNG/Unit4/{uid}.png">打开本页图片 ↗</a><span>练习　{'　'.join(practice)}</span><a href="#top">目录 ↑</a></footer></section>''')
unit_ids={i for i in focus if Q[i][5][0]=='4'}
assert unit_ids<=used,sorted(unit_ids-used)
main4=[i for i in used if code(i)=='9618' and i in unit_ids]
old4=[i for i in used if code(i)=='9608']
h=[f'''<nav><div><a class="brand" href="index.html">9618 <b>/</b> P1</a>
<a href="#4.1-A">4.1 结构</a><a href="#4.2-A">4.2 汇编</a><a href="#4.3-A">4.3 位操作</a><a href="U4.html#practice">练习</a></div></nav>
<main><div class="intro"><div class="kicker">AS COMPUTER SCIENCE　/　UNIT 04<span>2027–2029</span></div>
<h1>处理器基础 <small>Processor fundamentals</small></h1>
<p><b>主记</b> 看英文得分句。<b>应用</b> 看情景限制和配对给分。<b>理解</b> 先盖住答案自己演算。点卷号打开评分标准，在每页下方展开原题可对照题卷。</p>
<p>2021 年夏季至 2026 年夏季 · 9618 去重后 {len(main4)} 小问，共 {sum(int(Q[i][4]) for i in main4)} 分。另引 {len(old4)} 道 9608 旧题和 {len(used-unit_ids-set(old4))} 道跨章题。</p>
<div class="navrow"><a href="U4.html#practice">按题练习</a><button id="grays">隐藏灰色备选</button><button id="sources">隐藏卷号</button><a href="Source/Unit4/笔记.txt">可编辑底稿</a><a href="Originals/syllabus.pdf#page=19">考纲原页</a></div></div>''']
for key,(en,cn) in parts.items():
    h.append(f'<div class="tocgroup"><a href="#{key}-A">{key}　{cn}<small>{en}</small></a><div>{"".join(note_toc[key])}</div></div>')
page('Unit4.html','第四单元笔记 · 处理器基础',''.join(h+sheets)+'</main>')
print('Unit4 notes',len(sheets),'pages',len(main4),'9618',len(old4),'9608',len(used-unit_ids-set(old4)),'related')
