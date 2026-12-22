from pathlib import Path
import json,sys,re
sys.stdout.reconfigure(encoding='utf-8')
stem=sys.argv[1]
data=json.loads(Path('work/layout.json').read_text(encoding='utf-8'))[stem]
file=Path(f'work/index/9618-{stem[:3]}.psv')
def short(s):return s.replace('(','').replace(')','')
current=[s for s in file.read_text(encoding='utf-8-sig').splitlines() if s and not s.startswith(stem[-2:]+'|')] if file.exists() else []
lines=sys.stdin.read().strip().splitlines()
assert len(lines)==len(data['ms']),(len(lines),len(data['ms']))
for line,(q,mp,m,*rest),(n,pg) in zip(lines,data['ms'],data['qp']):
    head,asked,detail=line.split('|')
    num,c,kind=head.split()
    tag,_,start=num.partition('@')
    assert tag==short(q) and n==m and c and asked and detail, (q,line,n,m)
    pages=f'{start}-{pg}' if start and int(start)<pg else str(pg)
    current.append('|'.join([stem[-2:],q,pages,str(mp),str(m),c,kind,asked,detail]))
file.write_text('\n'.join(sorted(current,key=lambda x:x[:2]))+'\n',encoding='utf-8')
print(stem,len(lines),sum(v[0] for v in data['qp']))
