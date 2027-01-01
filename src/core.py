"""Foundation for Penglai. East is +X. Y is block, not eye level."""
import numpy as np,math,random,uuid,json,sys
from math import sin,cos,sqrt,pi
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from nbtio import *

B=768
Y0=-64
H=384
A=np.zeros((H,2*B,2*B),dtype=np.uint16)
defs={}
for line in Path(__file__).with_name('blocks.tsv').read_text().splitlines():
    name,em,dam,props=line.split('\t')
    defs[name]=(int(em),int(dam),dict(x.split('=') for x in props.split(',') if x))
states=[]
@lru_cache(None)
def block(name):
    if isinstance(name,(int,np.integer)):return int(name)
    n,_,pr=name.partition('[')
    props=defs[n][2].copy()
    for entry in pr.rstrip(']').split(','):
        if entry:
            k,v=entry.split('=')
            if k not in props:raise KeyError(name)
            props[k]=v
    if n.endswith('_leaves'):props['persistent']='true'
    states.append((n,props))
    return len(states)-1
air=block('air')
assert not air
WATER=block('water')
def put(x,y,z,name):
    A[y-Y0,z+B,x+B]=block(name)
def get(x,y,z):return int(A[y-Y0,z+B,x+B])
def box(x,y,z,xx,yy,zz,name):
    A[min(y,yy)-Y0:max(y,yy)-Y0+1,min(z,zz)+B:max(z,zz)+B+1,min(x,xx)+B:max(x,xx)+B+1]=block(name)
def fill(x,y,z,dx,dz,n):box(x-dx,y,z-dz,x+dx,y,z+dz,n)
def ring(x,y,z,a,c,n):
    for s in (-1,1):
        box(x+s*a,y,z-c,x+s*a,y,z+c,n)
        box(x-a,y,z+s*c,x+a,y,z+s*c,n)
def cyl(x,y,z,r,n,vertical=0):
    for j in range(-r,r+1):
        w=int(sqrt((r+.38)**2-j*j))
        box(x-w,y,z+j,x+w,y+vertical,z+j,n)
def span(x,y,z,X,Y,Z):
    count=max(abs(X-x),abs(Y-y),abs(Z-z),1)
    for j in range(count+1):
        u=j/count
        yield round(x+(X-x)*u),round(y+(Y-y)*u),round(z+(Z-z)*u)
def beam(x,y,z,X,Y,Z,n):
    for i,j,k in span(x,y,z,X,Y,Z):put(i,j,k,n)
def face(i,j):return ('east' if i>0 else 'west') if i else ('south' if j>0 else 'north')
def stair(n,dx,dz,top=False):return n+'_stairs[facing='+face(dx,dz)+',half='+('top' if top else 'bottom')+']'
def slab(n,top=False):return n+'_slab'+('[type=top]' if top else '')
def link(n,dx,dz):return n+('[north=true,south=true]' if dz else '[east=true,west=true]')
def post(x,y,z,Y,n):box(x,y,z,x,Y,z,n)

rng=random.Random(2780)
R='red_concrete'; V='red_nether_bricks'; M='mangrove_planks'; D='dark_oak_planks'; S='spruce_planks'; C='stripped_mangrove_log'
G='gold_block'; Y='yellow_glazed_terracotta'; K='blackstone'; DK='polished_blackstone_bricks'; SH='shroomlight'; L='ochre_froglight'; Q='smooth_quartz'; J='quartz_bricks'; QP='quartz_pillar'; W='white_concrete'
T='dark_prismarine'; BQ='prismarine_bricks'; AQL='waxed_oxidized_cut_copper'; P='polished_deepslate'; DE='deepslate_tiles'; AQ='warped_planks'
BG='blue_glazed_terracotta'; GS='gilded_blackstone'; TD='chiseled_deepslate'; TU='polished_tuff'; HJ='chiseled_quartz_block'
orange='chiseled_red_sandstone'; CO='waxed_cut_copper'; BU='bamboo_mosaic'
CH='waxed_copper_chain'; HC='lantern[hanging=true]'; F='dark_oak_fence'
E=defaultdict(list)
def label(x,y,z,msg,scale=2.5,yaw=90,color='#ffdf72',shadow=True):
    # Coordinates are physical, at the lower centre of the line.
    iid=uuid.uuid5(uuid.NAMESPACE_DNS,'penglai.shores.'+str((x,y,z,msg)))
    entry={'id':'minecraft:text_display','UUID':Tnb(11,iid.bytes),'Pos':[d(x),d(y),d(z)],
        'Rotation':[f(yaw),f(0)],'billboard':'fixed','line_width':400,'alignment':'center','shadow':b(shadow),
        'text':{'text':msg,'color':color,'bold':b(0)},'background':0,'text_opacity':b(-1),'view_range':f(2.8),
        'brightness':dict(block=15,sky=15),'transformation':{'left_rotation':[f(0),f(0),f(0),f(1)],'right_rotation':[f(0),f(0),f(0),f(1)],'scale':[f(scale)]*3,'translation':[f(0)]*3}}
    E[(math.floor(x/16),math.floor(z/16))].append(entry)
from nbtio import T as Tnb
def fixedsign(x,y,z,txt,scale=3,dx=-1,dz=0,color='#ffdf72'):
    yaw={(-1,0):90,(1,0):-90,(0,-1):180,(0,1):0}[(dx,dz)]
    label(x+.5+dx*.535,y+.5-scale*.127,z+.5+dz*.535,txt,scale,yaw,color)
def plaque(x,y,z,msg,w=5,dx=-1,dz=0,sc=5):
    for a in range(-w,w+1):
        for h in range(-1,2):
            put(x+a*dz,y+h,z+a*dx,G if abs(a)==w and h!=0 else (GS if abs(a)==w or h!=0 else 'black_concrete'))
    fixedsign(x,y,z,msg,sc,dx,dz)
def glow(x,y,z,r=14):
    if not get(x,y,z):put(x,y,z,'light[level='+str(r)+']')
def pendant(x,y,z,size=1,tone=0):
    # y = top cap. Openings between crimson ribs reveal amber light.
    if size==0:
        put(x,y,z,HC);return
    paper=['red_stained_glass','orange_stained_glass','pink_stained_glass','yellow_stained_glass'][tone]
    paint=[R,'orange_concrete','pink_concrete','yellow_concrete'][tone]
    put(x,y,z,G if size>1 else 'dark_oak_slab[type=top]')
    if size==1:
        put(x,y-1,z,SH if tone in (0,1) else L)
        put(x,y-2,z,paint)
        put(x,y-3,z,'end_rod[facing=down]')
        return
    for k in range(1,4):
        fill(x,y-k,z,1,1,paint if k!=2 else paper)
        for i,j in dirs:put(x+i,y-k,z+j,paper if k==2 else 'red_wool' if tone==0 else paint)
        put(x,y-k,z,SH)
    for i in (-1,1):
        for j in (-1,1):
            put(x+i,y-2,z+j,paint)
            for k in (1,3):put(x+i,y-k,z+j,'air')
    put(x,y-4,z,G);put(x,y-5,z,CH);put(x,y-6,z,'end_rod[facing=down]')
    if tone==0:
        for i,j in dirs:fixedsign(x+i,y-2,z+j,'福',2.45,i,j)
dirs=[(-1,0),(1,0),(0,-1),(0,1)]
def hang(x,cap,z,top,sz=1,tone=0):
    if cap<top:post(x,top,z,cap+1,CH)
    pendant(x,cap,z,sz,tone)
BE=[]

