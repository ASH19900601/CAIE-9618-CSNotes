import sys,site
sys.path.append(site.getusersitepackages())
from PIL import Image
from pathlib import Path
cards=['4-15','4-16','5-04','5-08','5-09','6-09','6-17','7-06','7-15','8-01','8-34','7-12']
images=[]
for key in cards:
    with Image.open(f'Paper1/PNG/U{key[0]}/U{key}.png') as im:
        images.append(im.convert('RGB').resize((404,round(im.height*404/im.width)),Image.Resampling.LANCZOS))
for k in (0,6):
    sheet=images[k:k+6]
    row1=max(x.height for x in sheet[:3])+6
    contact=Image.new('RGB',(3*410,row1+max(x.height for x in sheet[3:])),(194,206,223))
    for j,im in enumerate(sheet):contact.paste(im,((j%3)*410,(j//3)*row1))
    contact.save(f'work/visual/last{k}.png')
