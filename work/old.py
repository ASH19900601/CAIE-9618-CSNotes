import re,itertools,sys
from pathlib import Path
sys.stdout.reconfigure(encoding='utf8')
D=Path("work/text/9608")
text={}
for pq in D.glob('*-qp.txt'):
    stem=pq.stem[:6]
    out=[]
    for pref in ('qp','ms'):
        raw=(D/(stem+'-'+pref+'.txt')).read_text(encoding='utf-8')
        for i,data in enumerate(re.split(r'===== p\.\d+ =====',raw)[2:],2):
            lines=[]
            for l in data.splitlines():
                l=re.sub(r'[.·]{4,}|…{2,}',' ___ ',l)
                l=' '.join(l.split())
                if not l or l in ('___','BLANK PAGE','Question Answer Marks','PUBLISHED','[Turn over',str(i) if not lines and pref=='qp' else ''):continue
                if l.startswith(('Permission to reproduce','To avoid the issue','Cambridge Assessment International Education is part','Cambridge International Examinations is part')):break
                if l.startswith(('©','9608/1','Page '+str(i)+' ','Cambridge International AS/A Level – ')):continue
                lines.append(l)
            if lines:out.append(pref.upper()[0]+str(i)+'\n'+'\n'.join(lines))
    t='\n'.join(out)
    (Path("work/pairs")/('9608-'+stem+'.txt')).write_text(t,encoding='utf-8')
    text[stem]=re.sub(r'\s+','',t)
    print(stem,len(t),t.split('M2\n')[-1][:55])
for a,b in itertools.combinations(text,2):
    if a[:3]==b[:3]:
        from difflib import SequenceMatcher
        if text[a]==text[b]:print(a,b,'EQUAL')
        elif SequenceMatcher(None,text[a],text[b]).ratio()>.8:print(a,b,'SIMILAR')
