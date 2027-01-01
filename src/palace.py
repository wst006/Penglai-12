"""Interlocking bracket sets, raised hip ridges, and furnished shrines."""
from core import *
SEA='sea_lantern'
AQG='waxed_oxidized_copper_grate'
SIL='pearlescent_froglight'
# tiles, ribs and hip trim, posts, beams, screens, base, night light
styles={
 'jade':(T,AQL,G,C,AQ,AQG,Q,L),
 'peach':(DE,P,'waxed_cut_copper',S,D,'cherry_trapdoor',S,SH),
 'lotus':('prismarine_brick',AQL,G,QP,T,'birch_trapdoor',Q,SIL),
 'ruin':('polished_blackstone_brick',TU,'waxed_weathered_copper','polished_basalt',DK,'waxed_weathered_copper_grate','tuff_bricks',SEA),
 'moon':('quartz','blue_ice','amethyst_block',QP,'purpur_block','pale_oak_trapdoor',Q,SIL),
 'sky':('quartz',BQ,G,QP,'warped_planks',AQG,J,SEA),
 'fire':('red_nether_brick',M,G,C,D,'bamboo_trapdoor',BU,SH),
 'ink':('deepslate_tile',P,'waxed_exposed_copper','dark_oak_log',DK,'spruce_trapdoor','polished_andesite',L)}
tiles={'deepslate_tiles':'deepslate_tile','polished_blackstone_bricks':'polished_blackstone_brick'}
def railing(x,y,z,X,Z,interval=6,wood=False):
    assert x==X or z==Z
    for k,(i,_,j) in enumerate(span(x,y,z,X,y,Z)):
        if k%interval==0 or (i,j)==(X,Z):
            put(i,y+1,j,S if wood else HJ)
            put(i,y+2,j,'lantern' if not k%(2*interval) else slab('spruce' if wood else 'quartz'))
        else:
            put(i,y+1,j,link('spruce_fence' if wood else 'pale_oak_fence',X-x,Z-z))
def deck(x,y,z,a,c,wood=False):
    fill(x,y-1,z,a,c,D if wood else J)
    fill(x,y,z,a,c,S if wood else Q)
    for s in [-1,1]:
        railing(x+a*s,y,z-c,x+a*s,z+c,6,wood)
        for u in [-1,1]:railing(x+u*4,y,z+s*c,x+u*(a-1),z+s*c,6,wood)
def eaves(x,y,z,a,c,style,top=True,crest=1):
    tile,rib,edge,pillar,bm,screen,fl,lt=styles[style]
    tile=tiles.get(tile,tile)
    base=tile+'s' if tile.endswith(('brick','tile')) else 'quartz_block' if tile=='quartz' else tile
    length=min(a,c); lift=3.8 if length>=14 else 2.9 if length>=9 else 2
    rise=max(4,length*.62)
    fall=length if top else min(6,length-1)
    # Each band is laid in half-height increments. At the hips the eave line
    # sweeps up independently from the cross section of the barrel.
    for i in range(-a,a+1):
        for j in range(-c,c+1):
            u=a-abs(i);v=c-abs(j);d0=min(u,v)
            if d0>fall:continue
            hip=abs(u-v)
            sweep=lift*max(0,1-max(u,v)/max(6,length*.76))**2.15
            curve=rise*(d0/length)**1.65
            if top and d0==length:curve+=.55
            ridge=hip==0 or (top and d0==length)
            k=round(2*(curve+sweep+(.95 if ridge else 0)))
            yy=y+k//2; xx=x+i;zz=z+j
            side=u<=v
            line=abs(j if side else i)
            if ridge:
                post(xx,yy-2,zz,yy-1,rib)
                put(xx,yy,zz,edge if d0<2 or d0==length or d0%6==0 else rib)
            else:
                put(xx,yy-1,zz,(bm if d0==0 else rib if line%4==0 else base))
                put(xx,yy,zz,base if k%2 else slab(tile))
                if line%4==0 and d0>0:put(xx,yy,zz,rib)
                if not d0:put(xx,yy-2,zz,stair('dark_oak' if style in ('peach','ink','fire') else 'warped',-int(side)*int(math.copysign(1,i)),-int(not side)*int(math.copysign(1,j)),True))
    for s in (-1,1):
        for t in (-1,1):
            i=x+s*a;j=z+t*c;h=y+round(lift+.95)
            put(i,h+1,j,edge);put(i+s,h+1,j+t,edge)
            put(i+s,h+2,j+t,'end_rod')
            post(i,h-3,j,h-1,CH)
            put(i,h-4,j,lt);put(i,h-5,j,'end_rod[facing=down]')
    h=y+round(rise+1.5)
    if top:
        for s in (-1,1):
            i=x+s*(a-length);j=z+s*(c-length)
            for k in range(3):
                put(i+s*k,h+k,j,edge)
                put(i+s*k,h-1+k,j,rib)
            put(i+s*2,h+3,j,'end_rod')
        put(x,h+1,z,lt);put(x,h+2,z,edge);put(x,h+3,z,'end_rod')
    return h+3
def bracket(x,y,z,i,j,style):
    tile,rib,edge,pillar,bm,screen,fl,lt=styles[style]
    for k in range(3):
        r=k+1
        for v in range(-r,r+1):
            put(x+i*k+j*v,y+k,z+j*k+i*v,edge if abs(v)==r else bm if k!=1 else rib)
        put(x+i*r,y+k,z+j*r,rib if k!=1 else lt)
    put(x,y-1,z,edge)
def tea(x,y,z,style='jade',use='tea'):
    if use=='chess':
        fill(x,y+1,z,1,1,'stripped_birch_wood')
        for a,c in ((0,0),(1,0),(-1,1),(0,-1)):
            put(x+a,y+2,z+c,'polished_blackstone_button[face=floor]' if a else 'birch_button[face=floor]')
        for s in (-1,1):put(x+s*3,y+1,z,slab('stone'))
        return
    for i in range(-2,3):
        put(x+i,y+1,z,slab('dark_oak',True) if abs(i)<2 else stair('dark_oak',1 if i>0 else -1,0,True))
    put(x-2,y+2,z,'candle[candles=3,lit=true]')
    if use=='music':
        box(x-1,y+2,z,x+2,y+2,z,'dark_oak_pressure_plate')
    else:
        put(x+1,y+2,z,'potted_bamboo');put(x,y+2,z,'flower_pot')
    for s in (-1,1):put(x+s,y+1,z+2,slab('spruce'))
def furnishings(x,y,z,a,c,H0,style,use):
    tile,rib,edge,pillar,bm,scr,fl,lt=styles[style]
    if use in ('gate','open'):return
    if use=='chess':tea(x,y,z,style,use);return
    if use in ('tea','study','music','bar'):
        tea(x,y,z-2,style,use)
        for s in (-1,1):
            xx=x+s*(a-3)
            box(xx,y+1,z-c+2,xx,y+1,z+c-2,bm)
            for j in range(-c+3,c-2):
                if use=='study' or j<0:post(xx,y+2,z+j,y+4,'bookshelf' if use!='bar' else 'stripped_bamboo_block')
                elif j%3==0:put(xx,y+2,z+j,'potted_flowering_azalea_bush' if j%2 else 'lantern')
        return
    # A lit lotus seat, carved screen, twin standards and censers.
    rear=z-c+4
    fill(x,y+1,rear,4,2,HJ)
    for i in range(-3,4):
        for k in range(1,H0-3):
            put(x+i,y+1+k,rear-1,edge if abs(i)==3 or k in (1,H0-4) else rib if k%3 else bm)
        put(x+i,y+2,rear+1,stair('quartz',0,-1))
    for s in [-1,1]:
        put(x+2*s,y+3,rear,edge)
        post(x+s*5,y+2,rear,y+H0-3,QP)
        for j in [-1,1]:
            xx=x+s*max(4,a//2);zz=z+j*(c//2)
            post(xx,y+1,zz,y+2,HJ);put(xx,y+3,zz,lt)
            put(xx,y+4,zz,'waxed_oxidized_copper_grate')
            put(xx,y+5,zz,'end_rod')
    for r in (3.2,2.3):
        for k in range(48):
            t=k*pi/24
            put(x+round(r*cos(t)),y+6+round(r*sin(t)),rear,edge if r>3 else lt)
    put(x,y+6,rear,SEA)
    cyl(x,y+2,rear+1,1,G)
    put(x,y+3,rear+1,lt)
    for j in range(2,c-1,3):
        for s in (-1,1):box(x+3*s,y+1,z+j,x+5*s,y+1,z+j,slab('bamboo_mosaic'))
def hall(x,y,z,a,c,style='jade',name='',use='tea',levels=1):
    assert style in styles and min(a,c)>=5
    tile,rib,edge,pillar,bm,screen,fl,lt=styles[style]
    H0=max(9,min(17,6+min(a,c)//2+(2 if levels>1 else 0)))
    fill(x,y-1,z,a+1,c+1,bm);fill(x,y,z,a+1,c+1,fl)
    box(x-a,y+1,z-c,x+a,y+H0,z+c,'air')
    for d0 in range(1,4):
        ring(x,y,z,a-d0,c-d0,(rib,bm,fl)[d0-1])
    ring(x,y,z,a+1,c+1,HJ if fl in (Q,J) else bm)
    for j in range(1-c,c):
        for i in range(-min(3,a-2),min(3,a-2)+1):
            put(x+i,y,z+j,edge if abs(i)==2 and j%5==0 else rib if abs(i)==2 else bm if abs(i)==3 else fl)
    for u,v in dirs:
        r=a if u else c;length=c if u else a
        bays=2*max(1,round(length/7))+1 if length>=8 else 2
        posts=[round((2*k/bays-1)*length) for k in range(bays+1)]
        if bays==2:posts=[-length,length]
        for q0 in range(-length,length+1):
            xx=x+u*r+v*q0;zz=z+v*r+u*q0
            if q0 in posts:
                post(xx,y+1,zz,y+H0,pillar);put(xx,y+1,zz,HJ);put(xx,y+2,zz,edge)
                bracket(xx,y+H0-3,zz,u,v,style)
            elif (abs(q0)>3 or u) and use not in ('gate','open','chess'):
                put(xx,y+1,zz,bm)
                if q0%3==1 or abs(q0)>=length-2:post(xx,y+2,zz,y+H0-4,pillar)
                elif u or v<0 or style=='peach':
                    post(xx,y+2,zz,y+H0-4,screen+('[facing='+face(u,v)+',open=true]' if 'trapdoor' in screen else ''))
                elif abs(q0)%4==0:
                    post(xx,y+H0-6,zz,y+H0-4,'white_stained_glass' if style!='jade' else 'cyan_stained_glass')
            for k,mat in enumerate([bm,rib,bm,edge]):
                put(xx,y+H0-3+k,zz,lt if k==1 and q0%4==0 else mat)
            if q0 not in posts and q0%6==0 and abs(q0)>2:
                xx+=u*2;zz+=v*2
                post(xx,y+H0-4,zz,y+H0-1,CH)
                put(xx,y+H0-5,zz,lt);put(xx,y+H0-6,zz,'end_rod[facing=down]')
    for i in range(-a,a+1):
        for j in range(-c,c+1):
            r=max(abs(i),abs(j));s=abs(i)+abs(j)
            m=lt if (s==4 or (i%6==0 and j%6==0)) else edge if r in (2,6) else rib if r<=5 else bm if i%6==0 or j%6==0 else D
            put(x+i,y+H0,z+j,m)
            if m==bm or r==6:put(x+i,y+H0-1,z+j,m)
    if a>=14 and use=='altar':
        # Tall carved interior colonnade, lanterns, and a suspended coffer.
        for s in (-1,1):
            for t in (-1,1):
                xx=x+s*(a-6);zz=z+t*(c-5)
                fill(xx,y+1,zz,1,1,HJ)
                post(xx,y+2,zz,y+H0-1,pillar)
                for h in (2,3,H0-5):put(xx,y+h,zz,edge)
                for i,j in dirs:bracket(xx,y+H0-4,zz,i,j,style)
                for off in range(1,4):
                    post(xx+s*off,y+H0-7+off,zz,y+H0-2,'cyan_stained_glass' if style=='jade' else 'white_stained_glass')
                post(xx,y+H0-6,zz+2, y+H0-2,CH)
                put(xx,y+H0-7,zz+2,lt);put(xx,y+H0-8,zz+2,'end_rod[facing=down]')
        for i in range(4):
            size=6-i
            ring(x,y+H0-1-i,z,size,size,[rib,edge,bm,rib][i])
            for s in (-1,1):
                for t in (-1,1):
                    put(x+size*s,y+H0-1-i,z+size*t,lt)
        post(x,y+H0-5,z,y+H0-1,CH)
        put(x,y+H0-6,z,lt);put(x,y+H0-7,z,'end_rod[facing=down]')
    if name:
        plaque(x,y+H0-3,z+c+1,name,min(6,max(4,a-3)),0,1,6.2 if a>=12 else 4.8)
    furnishings(x,y,z,a,c,H0,style,use)
    yy=y+H0+2
    for k in range(levels):
        aa=a+4-3*k;cc=c+4-3*k
        if k:
            fill(x,yy-1,z,aa-4,cc-4,bm)
            for hh in range(yy-7,yy-1):
                ring(x,hh,z,aa-4,cc-4,rib if hh==yy-2 else bm)
            for s in [-1,1]:
                for i in range(5-aa,aa-4):
                    post(x+i,yy-5,z+s*(cc-4),yy-3,lt if i%4==2 else pillar if i%2 else edge)
        high=eaves(x,yy,z,aa,cc,style,k==levels-1)
        yy+=7
    return high


