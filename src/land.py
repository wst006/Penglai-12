"""Terrain orchestration. The archipelago is a union of dissimilar rock fields."""
from core import *
from groves import tree
import ctypes as ct
from functools import cache
rr=random.Random(43217)
ROCK=['deepslate','tuff','cobblestone','stone','andesite','polished_andesite','light_gray_terracotta','amethyst_block','budding_amethyst']
ICE=['blue_ice','light_blue_terracotta','packed_ice','ice','snow_block','calcite','diorite','amethyst_block','blue_ice']
@cache
def native():
    dll=ct.CDLL(str(Path(__file__).resolve().parent.parent/'work/stone.dll'))
    dll.soil.restype=dll.rock.restype=None
    return dll
def buf(a):return ct.c_void_p(a.ctypes.data)
def rock(x,z,top,a,c=None,base=-38,ice=False,lean=(0,0),sharp=False):
    c=c or a
    assert -63<=base<top<310
    palette=np.array([block(n) for n in (ICE if ice else ROCK)],'u2')
    native().rock(buf(A),buf(palette),x,z,top,base,a,c,rr.randrange(100000),int(base>52),int(ice),*lean,int(sharp))
def soil():
    ids=np.zeros(65536,'u2')
    for n in ROCK:ids[block(n)]=1
    for n in ICE:ids[block(n)]=2
    p=np.array([block(n) for n in ['moss_block','mossy_cobblestone','grass_block','dirt','snow_block','calcite','short_grass','fern','azalea','flowering_azalea']],'u2')
    native().soil(buf(A),buf(p),buf(ids))
def ocean():
    A[0]=block('bedrock');A[1:27]=block('stone');A[27:29]=block('gravel');A[29:117]=WATER
    for g in range(230):
        x=rr.randrange(-693,694);z=rr.randrange(-699,699)
        if (x-509)**2+(z+523)**2<216**2:continue
        for i in range(rr.randrange(12,35)):
            xx=x+rr.randint(-21,21);zz=z+rr.randint(-22,22)
            size=rr.randint(1,5)
            n=rr.choice(['prismarine','tuff','mossy_cobblestone','sandstone','gravel'])
            for k in range(size+1):cyl(xx,-36+k,zz,max(1,size-k),n)
            put(xx,-35+size,zz,rr.choice(['sea_pickle[pickles=4]','seagrass','brain_coral','tube_coral','fire_coral']))
def oval(x,y,z,rx,ry,rz,n,empty=False):
    h,j,i=np.ogrid[-ry:ry+1,-rz:rz+1,-rx:rx+1]
    mask=(h/(ry+.4))**2+(j/(rz+.4))**2+(i/(rx+.4))**2<=1
    v=A[y-ry-Y0:y+ry+1-Y0,z-j.shape[1]//2+B:z+rz+1+B,x-rx+B:x+rx+1+B]
    if empty:mask&=(v==0)
    v[mask]=block(n)
def pinewood(x,z,a,c,count,kinds=('pine',),heights=(8,19),low=53,high=280,exclude=None):
    soilids=[block(n) for n in ['grass_block','moss_block','mossy_cobblestone','snow_block','dirt']]
    for k in range(count):
        i=x+rr.randint(-a,a);j=z+rr.randint(-c,c)
        if exclude and exclude(i,j):continue
        col=A[low-Y0:high+1-Y0,j+B,i+B]
        loc=np.nonzero(col)[0]
        if not loc.size:continue
        y=int(loc[-1])+low
        if get(i,y,j) not in soilids:y-=1
        if y>=low and get(i,y,j) in soilids:tree(i,y,j,rr.choice(kinds),rr.randint(*heights))
def altarbase(x,y,z,a,c,thick=8,material='stone'):
    box(x-a,y+1,z-c,x+a,min(319,y+40),z+c,'air')
    for k in range(thick):
        d0=max(0,k-2)//2
        fill(x,y-k,z,max(2,a-d0),max(2,c-d0),material)
def roots(x,z,r,base,top,count):
    for d0 in range(count):
        t=rr.random()*2*pi;i=x+round(r*rr.uniform(.38,1.15)*cos(t));j=z+round(r*rr.uniform(.36,1.04)*sin(t))
        col=A[base-Y0:top-Y0,j+B,i+B];loc=col.nonzero()[0]
        if not loc.size:continue
        y=int(loc[0])+base
        if y<56:continue
        n=rr.choice(['dark_oak_wood','spruce_wood','moss_block','oak_leaves','dark_oak_leaves','cave_vines_plant[berries=true]'])
        for k in range(1,rr.randint(6,26)):
            if y-k<53 or get(i,y-k,j):break
            put(i,y-k,j,n if k<7 or 'wood' not in n else 'azalea_leaves')
            if k%5==0:i+=rr.choice([-1,0,1])
def falls(x,y,z,w,end=53,foam=True):
    for i in range(-w,w+1):
        n=rr.choice([1,1,2,2,3])
        # Make an open lip and a stepped reservoir feeding the falling curtain.
        box(x+i,y-1,z-6,x+i,y,z+n,'water')
        box(x+i,y+1,z-4,x+i,y+3,z+n,'air')
        for j in range(n+1):
            post(x+i,end,z+j,y,'water[level=8]')
    if foam:
        for k in range(w*12):
            xx=x+rr.randrange(-w-3,w+4);zz=z+rr.randint(-2,6)
            oval(xx,end+rr.randint(0,2),zz,rr.randint(1,3),1,2,rr.choice(['white_stained_glass','light_blue_stained_glass','white_stained_glass_pane']),True)
def strip(x,z,X,Z,top,width=3,wood=False):
    for i,_,j in span(x,0,z,X,0,Z):
        fill(i,top-1,j,width,width,'dark_oak_planks' if wood else J)
        fill(i,top,j,width,width,S if wood else Q)
def ribbon(cx,y,cz,rx,rz,width,phase,angle=0):
    # Long brushstrokes, independent wisps of stained glass with calcite-white cores.
    cs=cos(angle);sn=sin(angle)
    for g in range(-rx,rx):
        t=g/rx
        d0=max(0,1-t*t)*(.78+.19*sin(4*pi*t+phase)+.13*sin(13*t-phase))
        center=rz*(.47*sin(t*4+phase)+t*.31)
        for j in range(-int(rz*d0),int(rz*d0)+1):
            h=round(y+width*.35*sin(4*t+phase)+sin(j*.17+3*t))
            x=round(cx+g*cs-(center+j)*sn);z=round(cz+g*sn+(center+j)*cs)
            q=d0-abs(j)/rz
            for yy in range(h-round(q*width),h+round(.62*q*width)+1):
                if not get(x,yy,z):
                    put(x,yy,z,'white_stained_glass' if q<.52 or width<2 or abs(yy-h)>1 else 'white_wool')
def mists():
    for x,y,z,a,c,w,rot in [(-57,132,39,65,11,2,.32),(70,155,15,69,9,1,-.5),(-112,94,53,46,7,1,.3),
      (27,200,-57,73,9,1,-.24),(-185,143,128,48,9,2,.1),(-268,183,8,108,13,2,.62),
      (-355,116,84,94,13,2,-.31),(-206,217,-57,67,7,1,-.5),(265,126,8,94,16,1,.3),
      (206,85,130,77,10,1,.26),(302,189,-210,110,12,2,-.35),(362,98,-162,142,21,2,.6),
      (223,131,-252,100,12,2,.6),(13,221,-321,154,26,3,.33),(-93,178,-389,83,9,2,-.12),
      (-580,117,72,138,16,2,1.2),(-623,168,-13,92,12,2,-1),(-538,141,-101,108,16,2,.41),
      (-342,141,-244,97,16,1,-.33),(-286,118,-473,111,14,2,.52),(493,106,395,112,14,1,.14),
      (621,131,24,110,18,1,-.76),(123,218,-483,116,15,2,.74),(-337,84,537,115,11,1,-.13)]:
        p=rr.random()*6
        ribbon(x,y,z,a,c,w,p,rot)
        ribbon(x-7,y+3,z+c+6,round(.69*a),max(3,c//2),1,p+.2,rot)


