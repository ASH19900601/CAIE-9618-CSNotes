from pathlib import Path
from collections import Counter,defaultdict
import json, re, sys, csv
sys.stdout.reconfigure(encoding='utf8')
P=Path('Paper1');S=P/'Source'; S.mkdir(exist_ok=True)
T=Path('work/bytopic'); T.mkdir(exist_ok=True)
topics='1.1n 1.1c 1.2g 1.2s 1.3 2.1a 2.1b 2.1c 2.1d 2.1e 2.1f 2.1g 2.1h 3.1a 3.1b 3.1c 3.1d 3.1e 3.2 4.1a 4.1b 4.2 4.3 5.1a 5.1b 5.2a 5.2b 6.1 6.2 7.1a 7.1b 7.1c 8.1a 8.1b 8.2 8.3'.split()
order=lambda s:(s[1:3],s[0],s[-2:])
l=json.loads(Path('work/layout.json').read_text(encoding='utf-8'))
allr=[]
for f in sorted(Path('work/index').glob('9618-*.psv'),key=lambda p:order(p.stem[-3:])):
    for line in f.read_text(encoding='utf-8-sig').splitlines():
        v,q,qp,ms,m,tp,kind,ask,note=line.split('|')
        s=f.stem[-3:]+'-'+v
        answer=next(i[-1] for i in l[s]['ms'] if i[0]==q)
        allr.append([s,q,qp,ms,m,tp,kind,ask,note,answer])
main=[r for r in allr if r[0] not in ('s21-13','w21-13')]
main.sort(key=lambda r:topics.index(r[5].split(',')[0]))
Q={};mapping={}
for i,row in enumerate(main,1):
    s,q,qp,ms,m,t,k,a,n,ans=row
    Q[str(i)]=row
    mapping[(s,q)]=str(i)
    if s in ('s21-11','w21-11'):mapping[(s[:4]+'13',q)]=str(i)
for t in topics:
    lst=[(i,ss,q,m,'+' if not tp.startswith(t) else '',k,ask,ans,n) for i,(ss,q,qp,ms,m,tp,k,ask,n,ans) in Q.items() if t in tp.split(',')]
    for suffix,form in [('txt',1),('ask',0),('tip',2)]:
        data='\n'.join(f'{pref}{i} {s} {q} [{m}] {k} {ask}'+('\n'+' '.join(ans.split()) if form==1 else ' | '+n if form==2 else '') for i,s,q,m,pref,k,ask,ans,n in lst)
        (T/(t+'.'+suffix)).write_text(data+'\n',encoding='utf8')
    print(t,lst[0][0],lst[-1][0],len(lst))
with (S/'9618.tsv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,delimiter='\t');w.writerow('编号 场次 卷别 题号 QP页 MS页 分值 考点 题型 题干转述 对答案与给分提示'.split())
    for s,q,qp,ms,m,tp,k,a,n,_ in allr:
        w.writerow([mapping[(s,q)],s[:3],s[-2:],q,qp,ms,m,tp,k,a,n])
print('primary',len(Q),'full',len(allr),'match',len(mapping))
Path('work/Q.json').write_text(json.dumps(Q,ensure_ascii=False),encoding='utf-8')
grp=defaultdict(list)
for i,(*_,ans) in Q.items():
    grp[''.join(ans.split())].append(i)
for a,b in grp.items():
    if len(b)>1:print(b,a[:100])
