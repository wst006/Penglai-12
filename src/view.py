from core import *
from export import WORK,emission,illuminate
from PIL import Image
import ctypes as ct
swatches=[('yellow_poplar','e7b535'),('orange_poplar','d47334'),('blue_ice','86bce6'),('ice','afd6f0'),('moss','63834c'),('snow','f8faff'),('calcite','ece5db'),('andesite','9399a2'),('diorite','dad5d9'),('verdant','d7ff93'),('light_blue','61c3ed'),('sea_lantern','c0f7ea'),('azalea','498048'),('cinnabar','ba4332'),
 ('gold_block','ffcf43'),('gilded','52382b'),('black_concrete','1c1822'),('blackstone','43374a'),
 ('quartz','f5ead9'),('mangrove','9d3324'),('spruce_leaves','315344'),('cherry_leaves','ffb4d2'),('poplar_leaves','c6332d'),
 ('leaves','4b7745'),('cherry','ae6a66'),('spruce','905a33'),('dark_oak','583722'),('bamboo','dba043'),('birch','f6dba7'),
 ('shroomlight','ff9626'),('ochre','ffc755'),('lantern','ffb02b'),('pearlescent','ffdaed'),('end_rod','fff5d6'),
 ('red_nether','8e211d'),('red_sandstone','e77732'),('red_glazed','f34b27'),('red_','d32020'),('orange','f79523'),
 ('dark_prismarine','226365'),('prismarine','5fb6a1'),('oxidized','37a993'),('copper','c56d3e'),('deepslate','3b3d51'),
 ('warped','297372'),('blue_glazed','2e59a8'),('yellow_glazed','ffaf39'),('white','fff2df'),('bone','e6dec9'),
 ('grass','527740'),('polished_diorite','d2cfcd'),('stone','9b99a1'),('tuff','747b76'),('flower','a84442'),
 ('cyan','1889a8'),('yellow','ffbf25'),('magenta','ca4aad'),('pink','ff8bb5'),('water','115689'),('chain','66464b')]
def colors():
    lines=[]
    for i,(n,p) in enumerate(states):
        color=next((c for s,c in swatches if s in n),'966a52')
        g=1;em=defs[n][0];a,b,c,d,e,f=0,0,0,1,1,1
        em=emission(n,p)
        if n in ('air','light'):g=0
        elif n=='water':g=3
        elif 'glass' in n:g=4
        elif n.endswith('_slab'):
            if p['type']=='bottom':e=.5
            else:b=.5
        elif 'carpet' in n:e=.07
        elif 'rod' in n or 'chain' in n or 'candle' in n:
            a=c=.395;d=f=.605
            if p.get('axis')=='x':a,d,b,e=0,1,.435,.565
            if p.get('axis')=='z':c,f,b,e=0,1,.435,.565
        elif 'lantern' in n:
            a=c=.267;d=f=.733;b=.14 if p.get('hanging')=='true' else 0;e=b+.755
        elif n.endswith(('_fence','_bars')):
            if p['east']=='true':c=.36;f=.64
            else:a=.36;d=.64
        elif 'trapdoor' in n and p['open']=='true':
            a,b,c,d,e,f={'east':(0,0,0,.14,1,1),'west':(.86,0,0,1,1,1),'north':(0,0,.86,1,1,1),'south':(0,0,0,1,1,.14)}[p['facing']]
        elif 'potted' in n or 'tulip' in n or n in ('poppy','short_grass'):a=c=.28;d=f=.72;e=.68
        elif 'stairs' in n:
            if p['half']=='bottom':e=.75
            else:b=.25
        if (a,b,c,d,e,f)!=(0,0,0,1,1,1):g=2
        lines.append(' '.join(map(str,[i,*bytes.fromhex(color),g,em,a,b,c,d,e,f])))
    WORK.joinpath('colors.txt').write_text('\n'.join(lines))


def render(cams,lighting=None,width=1000,ss=1,folder=WORK,aspect=16/9):
    import os
    sky,lamp,_=lighting or illuminate()
    colors()
    folder.mkdir(parents=True,exist_ok=True)
    trace=ct.CDLL(str(WORK/'optics.dll')).trace
    trace.restype=None
    for name,cam in cams.items():
        w=width;h=round(w/aspect);im=np.empty((h*ss,w*ss,3),'f4')
        args=np.array(cam,'f4')
        trace(*[ct.c_void_p(a.ctypes.data) for a in [A,sky,lamp,im]],ct.c_int(w*ss),ct.c_int(h*ss),ct.c_void_p(args.ctypes.data),os.fsencode(os.path.relpath(WORK/'colors.txt')))
        if ss>1:im=im.reshape(h,ss,w,ss,3).mean((1,3))
        Image.fromarray(im.clip(0,255).astype('u1')).save(folder/(name+'.png'))
        print(name,flush=True)

