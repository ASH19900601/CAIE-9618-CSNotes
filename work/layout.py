"""Read the paper body in page order. Reconcile both printed mark columns.
No subject categories are inferred here."""
import sys,site,re,json,itertools
from pathlib import Path
sys.path.append(site.getusersitepackages())
import pymupdf as fitz
sys.stdout.reconfigure(encoding='utf-8')
base=Path("Paper1/Originals")
out=Path("work/pairs")
out.mkdir(exist_ok=True)
def tidy(t):
    lines=[]
    for s in t.splitlines():
        s=re.sub(r'[.]{5,}',' ___ ',s)
        s=' '.join(s.split())
        if s.startswith(('Permission to reproduce items','To avoid the issue of disclosure')):break
        if s and not s.startswith('©') and s not in ('___',', ,','BLANK PAGE','Question Answer Marks','Question Answer Marks Guidance'):
            lines.append(s)
    return '\n'.join(lines)
def proc(code,stem):
    body=[];qmarks=[];ms=[];views=[];mviews=[];full=[]
    with fitz.open(base/code/(stem+'-qp.pdf')) as f:
        for i,p in enumerate(f,1):
            if i==1:continue
            t=tidy(p.get_text(clip=(24,52,p.rect.width-26,p.rect.height-35),sort=True))
            body.append('QP'+str(i)+'\n'+t)
            qmarks.extend((int(x),i) for x in re.findall(r'\[\s*(\d{1,2})\s*\]',t))
            if len(p.get_drawings())>=3 or p.get_images(): views.append(i)
    with fitz.open(base/code/(stem+'-ms.pdf')) as f:
        for i,p in enumerate(f,1):
            if i<3:continue
            horizontal=p.rect.width>700
            cut=122 if horizontal else 108
            words=p.get_text('words',sort=True)
            pos=[(w[4].replace('5(b(iii)','5(b)(iii)'),w[1]) for w in words if 38<w[0]<cut and 50<w[1]<p.rect.height-49 and re.fullmatch(r'\d{1,2}(?:\([a-z]+\)?)*',w[4])]
            col={'s26-11':619,'s26-12':553,'s26-13':598}.get(stem,535)
            if not pos:
                if i<5 and (stem[1:3] in ['25','26'] or (code=='9608' and stem[1:3] in ['15','16'])):continue
                print(stem,'NO IDS page',i)
            for j,(q,y) in enumerate(pos):
                top=y-3
                bottom=(pos[j+1][1]-3 if j+1<len(pos) else p.rect.height-48)
                marks=[w[4] for w in words if top<=w[1]<bottom and abs(w[0]-col)<17 and w[4].isdigit()]
                pts=int(marks[0]) if marks else 0
                if stem=='s25-12' and q=='7(b)(ii)':pts=1
                left=tidy(p.get_text(clip=(cut,top,col-29,bottom),sort=True))
                right=tidy(p.get_text(clip=(col+10,top,810,bottom),sort=True)) if horizontal else ''
                ms.append([q,i,pts,round(top),round(bottom),left+('\nGUIDE '+right if right else '')])
            if p.get_images() or len(p.get_drawings())>60:mviews.append(i)
            full.append('MS'+str(i)+'\n'+tidy(p.get_text(clip=(19,50,p.rect.width-23,p.rect.height-47),sort=True)))
    meta=[a[:3] for a in ms]
    mq=[n for n,_ in qmarks];mm=[a[2] for a in ms]
    if mq!=mm or sum(mm)!=75:
        print(stem,'QP',len(mq),sum(mq),mq,'MS',len(mm),sum(mm),mm)
        print('  ',[a[:3] for a in ms if a[2]==0])
    texts='\n'.join(body)
    (out/f'{code}-{stem}.txt').write_text(texts+'\n\n'+'\n'.join(f'{q} [{n}] M{i}: {t}' for q,i,n,y,b,t in ms)+'\n',encoding='utf8')
    (out/f'{code}-{stem}.raw').write_text(texts+'\n\n'+'\n'.join(full),encoding='utf8')
    return dict(qp=qmarks,ms=ms,pics=[views,mviews])
if __name__=='__main__':
    data={}
    for p in sorted((base/'9618').glob('*-qp.pdf')):
        s=p.stem[:6]
        data[s]=proc('9618',s)
    Path('work/layout.json').write_text(json.dumps(data,ensure_ascii=False),encoding='utf8')
    for a,b in itertools.combinations(data,2):
        if a[:3]!=b[:3]:continue
        ta,tb=[re.sub(r'\s+','',(out/f'9618-{m}.txt').read_text(encoding='utf8')) for m in (a,b)]
        if ta==tb:print('same text',a,b)
