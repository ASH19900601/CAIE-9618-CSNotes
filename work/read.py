"""Local reading aid. Only remove the blank answer leaders in text mode."""
import sys,site,re
from pathlib import Path
sys.path.append(site.getusersitepackages())
import pymupdf as fitz
sys.stdout.reconfigure(encoding="utf-8")
def paper(code,stem):
    return Path("Paper1/Originals")/code/(stem+".pdf")
def read(code,stem,pages='',mode='text'):
    with fitz.open(paper(code,stem)) as f:
        if not pages: pages=f'1-{len(f)}'
        items=[]
        for part in pages.split(','):
            ends=part.split('-')
            items.extend(range(int(ends[0]),int(ends[-1])+1))
        for i in items:
            p=f[i-1]
            if mode.startswith('img'):
                out=Path('work/visual')/f'{code}-{stem}-{i}.png'
                out.parent.mkdir(parents=True,exist_ok=True)
                p.get_pixmap(dpi=int(mode[3:] or 120)).save(out)
                print(out.absolute())
            else:
                print(f'===== {code} {stem} p.{i} =====')
                for line in p.get_text(sort=True).splitlines():
                    line=re.sub(r'\.{5,}',' ___ ',line).strip()
                    line=re.sub(r'\s{3,}','  ',line)
                    if line and line!='___':print(line)
if __name__=='__main__':
    read(*sys.argv[1:])
