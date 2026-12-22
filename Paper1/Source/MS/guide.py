"""根据正文的顺序生成第四至第七单元的图片目录。"""
from pathlib import Path
from html import escape as e
S=Path(__file__).resolve().parent
P=S.parent.parent
def read(file):return (S/file).read_text(encoding='utf-8-sig')
css=read('paper.css')+"""
#guide{padding:27px 34px;background:#fff;color:#111}
#guide p{line-height:1.75;margin:8px 0}
#guide a{color:#2f4f86}
#guide h1{margin-top:12px}
#guide .links{display:flex;align-items:center;gap:5px 21px;flex-wrap:wrap;font-size:15px;margin:8px 0 13px}
#guide .links a{font-weight:bold;line-height:1.7}
#guide .entries{display:grid;grid-template-columns:1fr 1fr;gap:0 28px}
#guide .item{display:flex;gap:9px;align-items:baseline;padding:9px 0}
#guide .item b{font-size:14px;white-space:nowrap;margin-right:6px}
#guide .item a:first-child{flex:1;color:#151515}
#guide .item a:first-child b{color:#2f4f86}
#guide .item a:last-child{font-size:13px;border:1px solid #aab6cf;border-radius:4px;padding:0 5px;color:#2f4f86;background:#f3f6fb}
#guide .item small{display:block;font-size:13px;color:#666}
#guide article{margin:28px 0;border-top:1px solid #ddd;padding-top:10px}
#guide .cmp td:first-child{color:#2f4f86;background:#fafafa;font-weight:bold}
#guide .cmp th:first-child{width:25%}
#guide .cmp td{line-height:1.65}
#guide .cmp a{text-decoration:underline;text-underline-offset:2px}
#guide h2 .zh{display:inline-block}
@media(max-width:540px){#guide h2 .zh{display:block;margin:5px 0 0;font-size:14px}}
@media(max-width:680px){#guide{padding:16px}#guide .entries{display:block}#guide .links{font-size:14px}#guide .cmp th:first-child{width:30%}#guide .cmp td{font-size:14px}#guide h1{font-size:22px}}
"""
h=[f'''<!doctype html><html lang="zh-Hans"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>第四至第七单元 · MS 笔记与图片</title><style>{css}</style></head><body id="top">
<nav><div><a href="index.html">9618 / P1</a><a href="#unit4">第四单元</a><a href="#unit5">第五单元</a><a href="#unit6">第六单元</a><a href="#unit7">第七单元</a><a href="#check">核对说明</a></div></nav>
<main id="guide"><h1>CAIE 9618 AS · Paper 1</h1>
<div class="legend"><b>第四至第七单元 MS 笔记</b>　点主题读笔记，点右边的 PNG 打开 1800 像素宽原图。按编号顺序即可逐张摘录。题号打开 QP，卷号打开 MS。每节末尾可展开全部对应小问。</div>
<div class="links"><a href="output/pdf/9618_P1_Units4-7_MS.pdf">第 4–7 单元合订 PDF ↗</a><span>A4 · 69 页 · 含可点击目录和书签</span></div>''']
for ch,name,info in [('4','Processor Fundamentals','157 个主卷小问 · 382 分 · 13 道旧题'),('5','System Software','84 个主卷小问 · 235 分 · 9 道旧题'),
                    ('6','Security, Privacy and Data Integrity','68 个主卷小问 · 176 分 · 3 道旧题'),('7','Ethics and Ownership','43 个主卷小问 · 121 分 · 7 道旧题')]:
    unit=f'Unit{ch}_MS'
    h.append(f'''<h2 id="unit{ch}">Unit {ch} {name}<span class="zh">{info}</span></h2>
<div class="links"><a href="{unit}.html">阅读整章 →</a><a href="output/pdf/9618_P1_Unit{ch}_MS.pdf">单元 PDF ↗</a><a href="PNG/{unit}/U{ch}-00.png">封面目录 PNG</a><a href="Source/MS/Unit{ch}.txt">可编辑底稿</a><a href="U{ch}.html#practice">分类练习</a></div>
<div class="entries">''')
    for line in read('Unit'+ch+'.txt').splitlines():
        if line.startswith('# '):
            uid,en,cn,kind,_=line[2:].split('|')
            h.append(f'<div class="item"><a href="{unit}.html#{uid}"><b>{uid}</b>{e(en)}<small>{kind}　{e(cn)}</small></a><a href="PNG/{unit}/{uid}.png" aria-label="{uid} {e(cn)}原图">PNG</a></div>')
    h.append('</div>')
h.append(read('目录说明.html')+'</main></body></html>')
(P/'MS.html').write_text(''.join(h),encoding='utf-8')
