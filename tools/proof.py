"""Contact sheet of actual captures, labelled with filename outside the frame."""
from PIL import Image,ImageDraw,ImageFont
import sys,math
from pathlib import Path
folder=Path(sys.argv[1])
names=sys.argv[2:]
if not names:names=[p.stem for p in sorted(folder.glob("*.png")) if p.stem!='sheet']
w=550
h=round(w*9/16)
cols=2 if len(names)>1 else 1
out=Image.new('RGB',(cols*w,math.ceil(len(names)/cols)*(h+22)),(12,24,34))
draw=ImageDraw.Draw(out);font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',16)
for i,name in enumerate(names):
    x=i%cols*w;y=i//cols*(h+22)
    p=folder/(name+'.png')
    if p.exists():
        img=Image.open(p);img.thumbnail((w,h))
        out.paste(img,(x,y))
    draw.text((x+6,y+h+2),name,font=font)
out.save('work/proof.jpg',quality=91)

