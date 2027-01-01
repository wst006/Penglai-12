"""The chart and optional aerial view are reconstructed from the written Anvil files."""
from audit import *
from view import swatches,render
from show import DEST
from PIL import Image,ImageFont,ImageDraw
def diagram(target):
    H0=np.zeros((B*2,B*2),'i2')-64;mat=np.zeros_like(H0)
    sel=np.array([n not in ['air','light','white_stained_glass','white_stained_glass_pane'] for n,p in states])
    for k in range(H-1,-1,-1):
        sl=A[k]
        mask=(H0==-64)&sel[sl]
        if mask.any():
            H0[mask]=k+Y0;mat[mask]=sl[mask]
        if H0.min()>-64:break
    lut=[('water','287784'),('moss','4e855b'),('yellow_poplar','e3ab45'),('orange_poplar','c69247'),('cherry_leaves','f8b4ba'),
         ('blue_ice','97caee'),('packed_ice','92b6d9'),('ice','acded8'),('tuff','616f6e'),('deepslate','444960'),
         ('amethyst','aa93d3'),('purple','997a9f'),('sea_lantern','fffacf'),('pale_oak','dadce6')]+swatches
    colors=np.array([list(bytes.fromhex(next((v for s,v in lut if s in n),'887663'))) for n,p in states],'f4')
    col=colors[mat];h=H0.astype('f4')
    light=np.zeros_like(h)
    for j in [1,4,11]:
        light+=np.clip((h-np.roll(h,(j,j),(0,1)))/(2*j),-1,1)
    col*=np.clip(.93+light[:,:,None]*.16,.52,1.25)
    mask=(H0==52)&(mat==WATER)
    yy,xx=np.ogrid[:2*B,:2*B]
    wave=np.sin(.02*xx-.014*yy)+np.sin(.008*xx+.016*yy)
    coast=np.zeros_like(h)
    for scale in [3,8,20,47]:
        for i,j in dirs:
            coast+=np.roll(~mask,(i*scale,j*scale),(0,1))*(.98/scale**.4)
    sea=np.array([22,66,77])+wave[:,:,None]*[2,5,6]+coast[:,:,None]*[7,24,19]
    col[mask]=sea[mask]
    im=Image.new('RGB',(2340,1730),'#0f2932')
    im.paste(Image.fromarray(col.clip(0,255).astype('uint8')),(95,105))
    dr=ImageDraw.Draw(im,'RGBA')
    gold='#efd39a';white='#fff7e6';slate='#91b9b7'
    def txt(x,y,t,size,face='msyh',color=white,anchor='mm',shadow=0):
        files={'msyh':'msyh.ttc','xing':'STXINGKA.TTF','kai':'simkai.ttf','mono':'consola.ttf','b':'msyhbd.ttc'}
        font=ImageFont.truetype('C:/Windows/Fonts/'+files[face],size)
        dr.text((x,y),t,fill=color,font=font,anchor=anchor,stroke_width=shadow,stroke_fill='#102b36')
    for v in range(-640,641,128):
        i=v+B
        for x,z,X,Z in [(95+i,105,95+i,1641),(95,105+i,1631,105+i)]:
            dr.line((x,z,X,Z),(255,255,255,52 if v==0 else 19),1)
        txt(95+i,76,str(v),20,'mono',slate)
        txt(53,105+i,str(v),20,'mono',slate)
    dr.rectangle((93,103,1633,1643),outline=gold,width=2)
    txt(95,47,'X  →  东',22,'msyh',gold,'lm');txt(1630,47,'北  ↑   −Z',22,'msyh',gold,'rm')
    txt(95,1688,'主世界实测地表    /    每小格 128 × 128    /    忽略透明白玻璃及隐形光源',23,'msyh',slate,'lm')
    txt(1630,1688,'1536 × 1536',24,'mono',gold,'rm')
    txt(1711,152,'蓬莱',110,'xing',gold,'lm');txt(1955,174,'海 上 十 二 洲',41,'kai',white,'lm')
    txt(1710,254,'东海舆图    ·    JAVA 26.4    /    观景点 X  Y  Z',25,'msyh',slate,'lm')
    def badge(x,y,n):
        dr.ellipse((x-21,y-21,x+21,y+21),fill='#8f402c',outline=gold,width=2)
        txt(x,y,f'{n:02}',21,'mono')
    for i,(key,name) in enumerate(DEST.items(),1):
        yy=246+i*95; k=STOPS[key]
        dr.line((1710,yy-47,2260,yy-47),'#34535b')
        x,y,z=[math.floor(v) for v in k[:3]]
        badge(1733,yy,i)
        txt(1781,yy-10,name,32,'b',white,'lm')
        txt(1783,yy+23,'pl:'+key,21,'mono',slate,'lm')
        txt(2260,yy,f'{x:4d} {y:3d} {z:4d}',30,'mono',gold,'rm')
        u=95+B+x;v=105+B+z;badge(u,v,i)
        txt(u,v+42,name,29,'kai',white,'mm',3)
    for k,t in [('home','起 · 问津舟'),('whale','鲲背'),('board','弈天'),('hall','无极殿')]:
        a,_,b1,*_=STOPS[k];x=95+B+a;y=105+B+b1
        dr.polygon([(x-8,y),(x,y-8),(x+8,y),(x,y+8)],fill=gold)
        txt(x,y+24,t,24,'kai',gold,'mm',2)
    dr.line((1710,1441,2260,1441),gold)
    txt(1710,1492,'船头启程，循白玉天阶北上。',29,'kai',white,'lm')
    txt(1710,1553,'/function pl:guide',31,'mono',gold,'lm')
    txt(1710,1614,'点击地名访仙，或以 next 逐站游览。',24,'msyh',slate,'lm')
    im.save(target)
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf8')
    root=Path(sys.argv[1]) if len(sys.argv)>1 else SAVE
    read(root);diagram(root.parent/'十二洲舆图.png')
    if '--aerial' in sys.argv:
        from build import compile_tools
        compile_tools()
        render({'十二洲鸟瞰_离线':(0,1650,822,-90,-64,55)},width=2600,folder=root.parent,aspect=1.25)


