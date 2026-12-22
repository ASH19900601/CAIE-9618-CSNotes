from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,site,json,re,threading
sys.path.append(site.getusersitepackages())
import requests,pymupdf as fitz
path = Path("Paper1/Originals")
links = Path("work/urls.json")
found = json.loads(links.read_text(encoding="utf-8")) if links.exists() else {}
parse=threading.Lock()
def get(key,urls):
    file = path/key
    file.parent.mkdir(exist_ok=True, parents=True)
    errors = []
    if not file.exists() or key not in found:
        for url in urls:
            try:
                r = requests.get(url,timeout=22)
                if not r.content[:1024].lstrip().startswith(b"%PDF"):
                    errors.append((r.status_code,len(r.content)))
                    continue
                with parse,fitz.open(stream=r.content,filetype="pdf") as f:
                    pages=len(f)
                file.write_bytes(r.content)
                found[key]=r.url
                break
            except (requests.RequestException,fitz.FileDataError,RuntimeError) as e:
                errors.append(str(e))
        else:
            print('MISS',key,errors,flush=True);return
    with parse,fitz.open(file) as f:
        body = [page.get_text(sort=True).strip() for page in f]
        dest = Path('work/text')/key.replace('.pdf','.txt')
        dest.parent.mkdir(exist_ok=True, parents=True)
        dest.write_text('\n\n'.join(f'===== p.{i} =====\n{t}' for i,t in enumerate(body,1)),encoding='utf-8')
        print(key, len(f),sum(map(len,body)),re.sub(r'\s+',' ',body[0])[:105],flush=True)
def urls(code,season,v,k):
    year='20'+season[1:]
    month='June' if season[0]=='s' else 'November'
    t=k.upper()
    pp=f'https://pastpapers.papacambridge.com/directories/CAIE/CAIE-pastpapers/upload/{code}_{season}_{k}_1{v}.pdf'
    pmt='https://pmt.physicsandmathstutor.com/download/Computer-Science/A-level/Past-Papers/CAIE/'
    if code=='9618':
        if season=='s26':
            typ='Question Paper' if k=='qp' else 'Mark Scheme'
            alt=f'https://pastpapers.co/cie/A-Level/Computer Science (for first examination in 2021) (9618)/2026-May-June/9618 Computer Science June 2026 {typ}  1{v}.pdf'
            return [alt,pp]
        return [pp,pmt+f'Spec-2021/Paper-1/{t}/{month} {year} (v{v}) {t}.pdf']
    short='Jun' if month=='June' else 'Nov'
    return [pp,pmt+f'Paper-1/{t}/{month} {year} (v{v}) {t} - Paper 1 CAIE Computer Science A-level.pdf',f'https://pastpapers.co/cie/A-Level/Computer-Science-9608/{year}/{year} {short}/9608_{season}_{k}_1{v}.pdf']
def gather(code, years):
    for year in years:
        for s in 'sw':
            if s=='w' and year==26: continue
            season=s+str(year)
            for variant in range(1,4):
                for k in ['qp','ms']:
                    yield (f'{code}/{season}-{10+variant}-{k}.pdf',urls(code,season,variant,k))
if __name__=='__main__':
    tasks = [('syllabus.pdf',['https://www.cambridgeinternational.org/Images/721397-2027-2029-syllabus.pdf']),('update.pdf',['https://www.cambridgeinternational.org/Images/747147-2027-2029-syllabus-update.pdf'])]
    tasks.extend(gather('9618',range(21,27)))
    tasks.extend(gather('9608',range(15,22)))
    with ThreadPoolExecutor(5) as pool:
        for _ in pool.map(lambda p:get(*p),[t for t in tasks if t[0] not in found]):
            links.write_text(json.dumps(dict(sorted(found.items())),indent=2),encoding='utf-8')
