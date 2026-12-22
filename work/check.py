from pathlib import Path
from collections import Counter
import sys,re
sys.stdout.reconfigure(encoding='utf-8')
topics=set('1.1n 1.1c 1.2g 1.2s 1.3 2.1a 2.1b 2.1c 2.1d 2.1e 2.1f 2.1g 2.1h 3.1a 3.1b 3.1c 3.1d 3.1e 3.2 4.1a 4.1b 4.2 4.3 5.1a 5.1b 5.2a 5.2b 6.1 6.2 7.1a 7.1b 7.1c 8.1a 8.1b 8.2 8.3 0'.split())
def check(file):
    code,s=file.stem.split('-')
    marks=Counter()
    keys=set()
    problems=[]
    for i,line in enumerate(file.read_text(encoding='utf-8-sig').splitlines(),1):
        fields=line.split('|')
        if len(fields)!=9 or any(not v.strip() or v!=v.strip() for v in fields):problems.append((i,'fields',fields));continue
        v,q,qp,ms,score,t,kind,prompt,note=fields
        if (v,q) in keys:problems.append((i,'duplicate',v,q))
        keys.add((v,q))
        if not re.fullmatch(r'\d+(?:\([a-z0-9]+\))*',q):problems.append((i,'id',q))
        if not t or set(t.split(','))-topics or (code=='9618' and '0' in t.split(',')):problems.append((i,'topic',t))
        if not score.isdigit() or not int(score):problems.append((i,'score',score))
        else:marks[v]+=int(score)
        for doc,pp in [('qp',qp),('ms',ms)]:
            src=Path(f'work/text/{code}/{s}-{v}-{doc}.txt')
            if not src.exists():problems.append((i,str(src)));continue
            n=src.read_text(encoding='utf-8').count('===== p.')
            if not re.fullmatch(r'\d+(?:-\d+)?',pp) or not (1<=int(pp.split('-')[0])<=int(pp.split('-')[-1])<=n):problems.append((i,'page',doc,pp))
    if marks!=Counter({'11':75,'12':75,'13':75}):problems.append('Check paper totals, expected 75 per paper')
    print(file.stem,len(keys),dict(marks),problems or 'OK')
    return not problems
if __name__=='__main__':
    good=[check(Path(name)) for name in (sys.argv[1:] or sorted(Path('work/index').glob('*.psv')))]
    sys.exit(0 if all(good) else 1)
