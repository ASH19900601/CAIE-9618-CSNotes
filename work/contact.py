from pathlib import Path
import sys,site
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageDraw
chapter=sys.argv[1];w=int(sys.argv[2]) if len(sys.argv)>2 else 356
p=Path('Paper1/PNG/U'+chapter)
imgs=[]
for file in sorted(p.glob('*.png')):
    with Image.open(file) as im:
        assert im.width==1800
        imgs.append(im.convert('RGB').resize((w,int(w*im.height/im.width)),Image.Resampling.LANCZOS))
for start in range(0,len(imgs),9):
    sub=imgs[start:start+9]
    Y=[max(im.height for im in sub[i:i+3])+6 for i in range(0,len(sub),3)]
    page=Image.new('RGB',(3*(w+5),sum(Y)),(195,201,213))
    for j,im in enumerate(sub):
        page.paste(im,((j%3)*(w+5),sum(Y[:j//3])))
    q=Path(f'work/visual/sheet{chapter}_{start}.png').absolute()
    page.save(q)
    print(q)
