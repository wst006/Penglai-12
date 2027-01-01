"""瑶池圣境 · 归墟深渊 · 丹顶仙鹤。海面 52，所有高度按实心方块计。"""
from core import *

pearl='pearlescent_froglight'
jade='sea_lantern'
lime='verdant_froglight'
snow='snow_block'
silk='white_wool'
ink='black_concrete'
rose='pink_wool'
mist='white_stained_glass'
glint='light_blue_stained_glass'
teal='waxed_oxidized_copper'
bronze='waxed_weathered_cut_copper'
copper='waxed_exposed_cut_copper'
aged='waxed_weathered_chiseled_copper'

def _points(x,y,z,n):
    u,v,w=np.broadcast_arrays(x,y,z)
    A[np.rint(v).astype('i4')-Y0,np.rint(w).astype('i4')+B,np.rint(u).astype('i4')+B]=block(n) if isinstance(n,(str,int)) else n

def _ell(x,y,z,rx,ry,rz,n,angle=0):
    a,b=cos(angle),sin(angle)
    r=math.ceil(max(rx,rz))
    dy,dz,dx=np.ogrid[math.floor(y-ry):math.ceil(y+ry)+1,round(z)-r:round(z)+r+1,round(x)-r:round(x)+r+1]
    mask=(((dx-x)*a+(dz-z)*b)/rx)**2+(((dz-z)*a-(dx-x)*b)/rz)**2+((dy-y)/ry)**2<=1
    sub=A[math.floor(y-ry)-Y0:math.ceil(y+ry)+1-Y0,round(z)+B-r:round(z)+B+r+1,round(x)+B-r:round(x)+B+r+1]
    sub[mask]=block(n)

def _sweep(points,n):
    # Spheres swept along a skeleton with per-joint radii.
    for (x,y,z,r),(xx,yy,zz,rr) in zip(points,points[1:]):
        k=max(1,math.ceil(math.dist((x,y,z),(xx,yy,zz))*1.6))
        for i in range(k+1):
            t=i/k
            s=r*(1-t)+rr*t
            u,v,w=x+(xx-x)*t,y+(yy-y)*t,z+(zz-z)*t
            if s<.83:put(round(u),round(v),round(w),n)
            else:_ell(u,v,w,s,s,s,n)

def crane(x,y,z,yaw=0,size=1,pose='fly'):
    """yaw 0 指南，90 指西。stand / preen 以足为原点，其他姿态以胸为原点。"""
    k=size; a=yaw*pi/180
    co,si=cos(a)*k,sin(a)*k
    def tr(u,v,w):return x+u*co-w*si,y+v*k,z+w*co+u*si
    def line(nodes,n):
        _sweep([(*tr(u,v,w),r*k) for u,v,w,r in nodes],n)
    def oval(u,v,w,rx,ry,rz,n):
        _ell(*tr(u,v,w),rx*k,ry*k,rz*k,n,a)
    def dot(u,v,w,n):
        put(*[round(q) for q in tr(u,v,w)],n)
    standing=pose in ('stand','preen')
    h=8 if standing else 0
    if standing:
        for s in (-1,1):
            w=.6*s-.5
            line([(s*.85,7,0,.65),(s*.85,3.8,w-.65,.4),(s*.85,0,w,.4)],ink)
            line([(s*.85,0,w-.6,.4),(s,0,w+1.6,.4)],K)
    else:
        for s in (-1,1):
            line([(s*.62,-.65,-1,.48),(s*.72,-1,-5,.5),(s*.87,-.75,-10.7,.45),(s*1.23,-1.05,-12,.3)],ink)
    oval(0,h,-.4,1.93,1.63,4.1,W)
    oval(0,h+.4,0,1.75,1.4,3.7,snow)
    if standing:
        for s in (-1,1):
            oval(s*1.35,h+.3,-1,1,1.68,3.3,silk)
            for i in range(3):
                line([(s*1.4,h+.7-i*.7,-2,1),(s*1.6,h-i,-4,.86),(s*(1.35-.2*i),h-i-1.25,-5.7+i*.3,.35)],ink)
            oval(s*1.4,h+.9,-.6,.95,1.1,2.6,snow)
        if pose=='preen':
            line([(0,8.4,2,.97),(0,10,3,.94),(1,12.6,3,.8),(1,14,1,.82),(1,13,0,.94)],ink)
            line([(0,9,1.7,.85),(0,11.1,2.4,.5),(.3,12.55,2.55,.52)],snow)
            head=(1,13.2,0); dw=-1; dy=-2.9
        else:
            line([(0,8.4,2,.97),(0,10.8,3.5,1.04),(0,13,2.25,.85),(0,15.8,2.7,.75),(0,16.6,3.6,.95)],ink)
            line([(0,9.45,2,.86),(0,10.8,2.56,.52),(0,13,1.55,.52),(0,15.8,2,.5),(0,16.9,3,.64)],snow)
            head=(0,16.75,3.6);dw=1;dy=-.25
    else:
        # Fan of primaries beyond the carpal joint, with dark secondaries.
        dy=1.0 if pose=='rise' else .35
        elev={'low':-4.5,'rise':9,'glide':0}.get(pose,5.5)
        t,v=np.mgrid[0:1:90j,0:1:35j]
        for s in (-1,1):
            u=1+12.2*t
            w0=2+1.9*np.sin(pi*t)-2.35*t*t
            w=w0-(6.4-3*t**3)*v
            q=elev*t+1.55*np.sin(pi*t)-1.85*v**2+.55*np.sin(pi*v)
            _points(*tr(s*u,q,w),np.where(v>.78,block(ink),block(snow)))
            _points(*tr(s*u,q-.64,w),np.where(v>.74,block(K),block(W)))
            for i in range(10):
                r=i/9; u0=3.3+8.1*r
                v0=(u0-1)/12.2
                y0=elev*v0+1.55*sin(pi*v0); w0=2+1.9*sin(pi*v0)-2.35*v0*v0
                ue=3.45+i*1.33+1.7*r*r
                alt=elev*min(ue/13,1)-1.85+1.4*r*r
                tip=-5.5-1.6*sin(pi*r)+4*r**4
                line([(s*u0,y0-.5,w0-2,.87),(s*(ue-.75),alt+.5,tip+1.5,.91),(s*ue,alt,tip,.43)],ink)
                line([(s*u0,y0,w0-1,.93),(s*(u0+.7+r),y0-.38,w0-3.8,.72)],silk)
        line([(0,.1,2,1.1),(0,.6,5,.97),(0,.4,7.7,.83),(0,1.1,10,.85)],ink)
        line([(0,.9,2,1),(0,1.56,5,.51),(0,1.25,7.7,.52),(0,1.88,9.7,.52)],snow)
        head=(0,1.4,10);dw=1
    u,v,w=head
    oval(u,v,w,1.42,1.45,1.68,ink)
    for s in (-1,1):dot(u+s*max(1.15,.95/k),v,w+.22*dw,L)
    line([(u,v,w+.88*dw,.7),(u,v+dy,w+4.6*dw,.26)],'yellow_terracotta')
    line([(u,v+1.31,w-.72*dw,.81),(u,v+1.31,w+.72*dw,.81)],R)


def _field(size,seed):
    """Smooth value noise at independent wavelengths for relief and rock seams."""
    r=np.random.default_rng(seed)
    nz,nx=size
    def noise(k):
        vals=r.uniform(-1,1,(nz//k+2,nx//k+2)).astype('f')
        i,j=np.arange(nx)//k,np.arange(nz)//k
        u,v=np.arange(nx,dtype='f')/k%1,np.arange(nz,dtype='f')[:,None]/k%1
        u,v=u*u*(3-2*u),v*v*(3-2*v)
        m=vals[:,i]*(1-u)+vals[:,i+1]*u
        return m[j,:]*(1-v)+m[j+1,:]*v
    return noise

def _caldera(cx,cz,rng):
    """The lake rests in a broken, suspended syncline. Heights of the apron,
    the lake bed and the overhanging underside are independent."""
    from groves import tree
    w,d=194,151
    z,x=np.mgrid[-d:d+1,-w:w+1].astype('f')
    field=_field(x.shape,10239)
    nl,nm,ns,nf=field(32),field(12),field(6),field(3)
    wave=nl*9+nm*5+ns*2.3+nf*.94
    rad=np.hypot(x*.824,z)
    shore=rad+wave*.64-107
    thick=field(25)*18+field(8)*6+field(3)*3
    plate=field(39)*7+field(15)*2.4+field(4)
    out=rad+wave+np.clip((rad-136)*.7,0,10)
    bottom=np.clip(77+rad*.21+thick+np.maximum(0,out-130)*1.5,54,150)
    floor=np.clip(112+np.maximum(shore+33,0)*.76+plate,106,139)
    high=141+np.clip(2.7*nm+1.2*ns+nf,-1,5)+np.maximum(shore-8,0)*.32
    # Cliffs are built from clustered, lobed roots with displaced centres.
    dx=x+4.5*field(21)+1.9*field(7)+1*field(3)
    dz=z+4.5*field(17)+1.7*field(5)+.7*field(3)
    peaks=[(-133,-6,25,24,56),(-114,-64,25,26,65),(-87,-92,27,22,95),
           (-50,-112,25,20,55),(-25,-119,20,20,37),(22,-111,18,18,21),
           (68,-108,16,24,70),(102,-87,17,21,90),(120,-63,17,16,52),
           (135,-25,25,25,63),(146,4,19,20,29),(132,55,17,26,37),
           (107,88,18,19,27),(93,100,20,17,34),(-95,94,22,18,24),
           (-121,64,22,21,45),(-149,24,24,22,33)]
    relief=np.zeros_like(x)
    for a,b,r,s,h0 in peaks:
        for k in range(4):
            if k:
                a1=a+r*rng.uniform(-1.1,1.1); b1=b+s*rng.uniform(-.96,.96)
                r1,s1,h1=r*.46,s*.54,h0*rng.uniform(.52,.87)
            else:a1,b1,r1,s1,h1=a,b,r,s,h0
            dis=np.maximum(0,1-((dx-a1)/r1)**2-((dz-b1)/s1)**2)
            relief=np.maximum(relief,h1*dis**.53)
    high+=np.maximum(0,relief+3*nl+ns*3)
    high=np.where(shore<0,np.maximum(floor,high-(9-1.7*shore)),high)
    high-=np.maximum(0,out-147)*3
    high=np.where(shore<-7,np.maximum(floor,high),high)
    high=np.minimum(242,high).astype('i')
    low=bottom.astype('i')
    stone,tuff,da,bas,pr,calc,moss,grass,snd,sl=map(block,['stone','tuff','andesite','deepslate','prismarine','calcite','moss_block','grass_block','sandstone',jade])
    strata=.49*dx-.21*dz+1.9*plate
    s1=nl+ns*.48+nf*.3
    slope=np.maximum.reduce([high-np.roll(high,(i,j),(0,1)) for i,j in dirs])
    src=A[:,B+cz-d:B+cz+d+1,B+cx-w:B+cx+w+1]
    for y in range(54,243):
        page=src[y-Y0]
        m=(high>=y)&(low<=y)
        if y<=139:
            page[(shore<4)&(high<y)]=WATER
        if not np.any(m):continue
        page[m]=stone if y>99 else bas
        # Traces of ancient sea beds run across the lifted cliff face.
        band=np.mod(strata+y*3,39)
        page[m&((s1<-.23)|(band<7))]=tuff
        page[m&((s1>.4)|(band>34))]=da
        page[m&(band>14)&(band<16)&(nl>.4)]=calc
        if y<117:
            page[m&(y<low+3)&(s1<-.52)]=pr
            page[m&(y==low)&(s1<-.82)&(band<6)]=sl
    p,q=np.where((high>=low)&(high<139))
    src[high[p,q]-Y0,p,q]=np.select([s1[p,q]<-.73,s1[p,q]>.52],[calc,pr],default=snd)
    p,q=np.where((high>=low)&(high>=139)&((slope<5)|(s1<-.72)))
    src[high[p,q]-Y0,p,q]=np.where(s1[p,q]>.26,grass,moss)
    # Moss curtains underneath the suspended shelf.
    for i in range(1150):
        a,b=rng.randrange(-w+1,w),rng.randrange(-d+1,d)
        j,l=d+b,w+a
        if high[j,l]<low[j,l] or rad[j,l]<92:continue
        y=int(low[j,l])
        n=min(y-53,rng.randint(2,13))
        if n<2:continue
        post(cx+a,y-1,cz+b,y-n+1,'cave_vines_plant')
        put(cx+a,y-n,cz+b,'cave_vines[berries=true]' if i%4==0 else 'cave_vines')
    # Cedar stands sorted by wind exposure. Leave room for the baths and side shrine.
    spaces=[]
    for i in range(1650):
        a,b=rng.randrange(-w+8,w-7),rng.randrange(-d+8,d-7)
        j,l=d+b,w+a
        y=int(high[j,l])
        if not 140<=y<236 or high[j,l]<low[j,l] or slope[j,l]>5:continue
        if abs(a)<39 and b>75 or abs(a-106)<28 and abs(b-17)<28:continue
        if abs(b+83)<14 and (abs(a+90)<21 or abs(a-67)<19):continue
        if i%2==0 and any((a-u)**2+(b-v)**2<70 for u,v in spaces):continue
        if y>215 or (i<350 and len(spaces)<155):
            if get(cx+a,y+1,cz+b):continue
            spaces.append((a,b))
            tree(cx+a,y,cz+b,'pine' if y>175 or rng.random()<.68 else rng.choice(['peach','moon']),rng.randint(7,16))
        elif not get(cx+a,y+1,cz+b):
            put(cx+a,y+1,cz+b,rng.choice(['azalea','flowering_azalea','fern','azure_bluet','allium','white_tulip','oxeye_daisy']))
    # Two clefts in the far ridge deliver hanging falls. A wider outlet drops into the sea.
    for a,b,top,span0 in [(-84,-69,192,11),(69,-81,180,8)]:
        for u in range(-span0,span0+1):
            xx=cx+a+u; zz=cz+b+round(sin(u*.38)*1.5)
            h=top-round((u/span0)**2*4)
            # Basin and its eroded, dark throat.
            box(xx,138,zz-15,xx,h-1,zz-3,'tuff')
            # Carve the vaulted spring behind the lip. A streaked source
            # replaces the straight, rectangular break in the rock.
            vault=max(0,round(6*(1-(u/span0)**2)))
            box(xx,h,zz-13,xx,h+vault,zz+5,'air')
            put(xx,h+1,zz-14,jade if abs(u)%4==0 else T)
            for y in range(140,h+3):
                zfront=zz+round(2*(1-(y-140)/(h-140))**2)
                box(xx,y,zfront-2,xx,y,zfront+5,'air')
                if y>h:continue
                if abs(u)<span0-1 and (u+span0)%8:
                    box(xx,y,zfront-2,xx,y,zfront,'water[level=8]')
                    if u%7==0 and y<h-5:
                        put(xx,y,zfront-1,jade if y%11==0 else 'packed_ice')
                if y==h:
                    box(xx,y,zz-13,xx,y,zfront,WATER)
                if y==140:
                    for v in range(1,rng.randrange(2,7)):
                        put(xx,139,zfront+v,rng.choice([WATER,mist,glint,pearl]))
    # The spring pouring over the southern cliff is visible from the ocean.
    for u in range(-11,12):
        xx=cx+59+u
        endpoint=cz+144+round(2*sin(u*.41))
        box(xx,137,cz+79,xx,167,endpoint+2,'air')
        box(xx,136,cz+79,xx,136,endpoint-3,'prismarine')
        box(xx,137,cz+79,xx,139,endpoint-2,WATER)
        if abs(u)>9 or u in (-5,7):
            post(xx,135,endpoint-2,140,'tuff')
            continue
        box(xx,53,endpoint-2,xx,139,endpoint,'water[level=8]')
        for v in range(-2,rng.randint(2,8)):
            if rng.random()<.54:put(xx,52,endpoint+v,rng.choice([mist,glint,jade]))
    # A shelf and a wind-swept cedar at the mouth of each gorge.
    for xx,yy,zz in ((cx-95,194,cz-67),(cx+76,181,cz-80)):
        _ell(xx,yy-2,zz-5,6,5,10,'tuff')
        _ell(xx,yy+2,zz-3,5,1.8,7,'moss_block')
        tree(xx,yy+3,zz+2,'pine',13)
    return high

def _lotus_flower(cx,cz,rng):
    # Three nested corollas. At the front the petals part to receive the stair.
    for level,(n,r0,length,width,h0,rise) in enumerate([(12,9,67,13.8,140,16),(11,13,48,12.6,143,27),(9,16,30,11.4,148,35)]):
        for i in range(n):
            a=2*pi*(i+.5+.42*(level==1))/n+rng.uniform(-.035,.035)
            if cos(a)>.966:continue
            # The two foreground lobes bow outwards to frame the hall.
            if level==2 and cos(a)>.87:a+=.244*math.copysign(1,sin(a))
            sn,cs=sin(a),cos(a)
            ln=length+rng.uniform(-2,2); tail=rng.uniform(-.22,.22)
            xx,zz=np.meshgrid(np.arange(-80,81),np.arange(-80,81))
            t=((xx*sn+zz*cs)-r0)/ln
            inside=(t>=0)&(t<=1)
            t=np.clip(t,0,1)
            width_t=1+width*np.sin(pi*t**1.16)**.7
            v=(xx*cs-zz*sn)/width_t-tail
            keep=inside&(np.abs(v)<1)&((np.abs(xx)>6)|(zz<0))
            t,v,xx,zz=t[keep],v[keep],xx[keep],zz[keep]
            # Curling rim, a faint midrib and arced venation.
            curl=(2.7+level*.9)*np.sin(pi*t)**.6*v**2
            vein=np.abs(v+.034*np.sin(t*8))
            h=h0+(rise+2-4*cs-9*max(0,cs)**8+rng.uniform(-2,2))*(.53*t+.47*t**2.65)
            h+=curl+np.maximum(0,1-5*vein)*.65+tail*v*6+np.sin(pi*t*2+.6)*.38
            y=np.rint(h).astype(int)
            depth=np.ceil(1.1+np.sin(t*pi)*(2.5-1.42*abs(v))+level*t**3).astype(int)
            # Narrow dark edges keep adjacent white petals readable in sun.
            edge=np.abs(v)+.035*np.cos(t*13)
            tips=t+.048*np.cos(v*10)+.075*edge
            mid=(vein<.058)&(t>.2)&(t<.9)
            shade=np.select([tips>.981,tips>.89,edge>.91,mid,(vein>.67)&(level==0)],
                [block(rose),block('stripped_cherry_wood'),block('cherry_planks'),block(pearl),block('calcite')],default=block(W))
            top=np.select([tips>.98,tips>.9,edge>.905,mid,
                           (vein>.36)&(vein<.435)&(t>.27)&(t<.87),vein>.66,t<.17],
                           [block(rose),block('cherry_planks'),block('stripped_cherry_wood'),block(pearl),
                            block(Q),block('polished_calcite'),block('smooth_sandstone')],default=block(snow))
            for k in range(depth.max(),0,-1):
                m=depth>=k
                _points(cx+xx[m],y[m]-k,cz+zz[m],shade[m])
            _points(cx+xx,y,cz+zz,top)
            # A thin washed-out fringe of transparent pink.
            m=(edge>.88)&(t>.69)
            _points(cx+xx[m],y[m]+1,cz+zz[m],'pink_stained_glass')
    for k in range(22):
        r=round(12+15*(k/21)**.68)
        cyl(cx,139+k,cz,r,jade if k in (4,11) else G if k in (16,20) else 'smooth_sandstone' if k<15 else HJ)
    for r,n in [(26,G),(25,J),(23,BQ),(22,Q)]:
        cyl(cx,160,cz,r,n)
    for i in range(36):
        a=i*pi/18
        if cos(a)>0 and abs(sin(a))<.28:continue
        h=rng.randint(5,11)
        s,c=sin(a),cos(a)
        x,z=cx+round(25*s),cz+round(25*c)
        put(x,160,z,L)
        put(x,161,z,HJ)
        beam(x,161,z,x+round(2*s),161+h,z+round(2*c),G)
        xx,zz=x+round(2*s),z+round(2*c)
        _ell(xx,161+h,zz,1.2,1.55,1.2,L)
        put(xx,163+h,zz,'end_rod')

def _waterlily(cx,y,cz,r,rot,bloom):
    # A cupped, split leaf. Its stem descends to the lake bed.
    for zz in range(-r,r+1):
        for xx in range(-r,r+1):
            a=math.atan2(zz,xx)-rot
            t=math.hypot(xx,zz)/r
            if t>1+.06*sin(5*a) or (cos(a)>.955 and t>.15):continue
            w=round(.13*r*t*t*(.7+sin(a*3)*.32))
            put(cx+xx,y+w,cz+zz,'azalea_leaves' if t>.82 else 'moss_block' if cos(a*9)<.87 else 'green_concrete')
    for j in range(1,35):
        if get(cx,y-j,cz)!=WATER:break
        put(cx,y-j,cz,'warped_stem')
    if bloom:
        for k in range(2):
            for i in range(7):
                a=2*pi*(i+.5*k)/7+rot
                t,s=np.mgrid[0:1:16j,-1:1:12j]
                d=(r*.68+1.2-k)*t; span0=(.2+r*.16)*np.sin(pi*t)**.7*s
                h=1+t**1.55*(r*.24+k*r*.32)+t+.45*s*s
                _points(cx+cos(a)*d+sin(a)*span0,y+h,cz+sin(a)*d-cos(a)*span0,
                        np.where(t>.82,block(rose if bloom==1 else pearl),block('cherry_planks' if bloom==1 else snow)))
        post(cx,y+1,cz,y+2,L)
        put(cx,y+3,cz,'end_rod')

def _vault(cx,cz):
    # The underside of the seedpod is a submerged, hollow lantern.
    for y in range(114,140):
        t=(y-114)/25
        r=round(8+10*sin(pi*t)**.61)
        cyl(cx,y,cz,r+1,glint if y not in (114,115,121,132,138,139) else BQ)
        cyl(cx,y,cz,r,'air')
    for r,n in [(18,Q),(15,BQ),(14,jade),(13,Q),(9,HJ),(8,Q),(4,jade),(3,G)]:
        cyl(cx,121,cz,r,n)
    for i in range(12):
        a=i*pi/6
        x,z=cx+round(13*sin(a)),cz+round(13*cos(a))
        post(x,122,z,134,QP)
        put(x,122,z,G)
        put(x,131,z,AQL)
        put(x,132,z,jade)
        if i%3:
            post(x,123,z,130,'blue_stained_glass')
        for k in range(4):
            xx,zz=cx+round((12-2*k)*sin(a)),cz+round((12-2*k)*cos(a))
            fill(xx,134+k,zz,1,1,BQ if k<3 else jade)
    cyl(cx,122,cz,3,BQ)
    cyl(cx,123,cz,2,Q)
    _ell(cx,126,cz,2.5,2.5,2.5,'cyan_stained_glass')
    _ell(cx,126,cz,1.25,1.25,1.25,lime)
    # A sealed glass shaft above the east edge stays dry.
    x=cx+21
    box(cx+15,121,cz-2,x+2,127,cz+2,glint)
    box(cx+13,122,cz-1,x,126,cz+1,'air')
    box(cx+14,121,cz-2,x+2,121,cz+2,J)
    box(x-2,122,cz-2,x+2,160,cz+2,glint)
    box(x-1,122,cz-1,x+1,160,cz+1,'air')
    box(x-2,122,cz-1,x-2,126,cz+1,'air')
    for k in range(122,161):
        put(x+2,k,cz,jade if k%7==0 else Q)
        put(x+1,k,cz,'ladder[facing=west]')
    fixedsign(x+2,158,cz,'水晶宫',2.2,-1,0)
    for j in (-2,2):
        post(x+2,160,cz+j,162,QP)
        put(x+2,163,cz+j,lime)
        box(x-1,161,cz+j,x+1,161,cz+j,link('pale_oak_fence',1,0))
    box(x+2,161,cz-1,x+2,161,cz+1,link('pale_oak_fence',0,1))
    return x

def _bridge(cx,cz):
    from palace import railing
    for j in range(21,120):
        y=max(142,160-max(0,j-28)//2)
        z=cz+j
        box(cx-4,y+1,z,cx+4,y+14,z,'air')
        box(cx-4,y-2,z,cx+4,y-1,z,J if j%8 else BQ)
        box(cx-3,y,z,cx+3,y,z,stair('smooth_quartz',0,-1) if 28<j<64 and j%2==1 else Q)
        if j>=64 and j%6==0:put(cx,y,z,jade)
        for s in (-1,1):
            x=cx+s*4
            put(x,y,z,HJ)
            if j>=103:continue
            if j%5==3:
                post(x,y+1,z,y+2,QP)
                put(x,y+3,z,pearl if j%10==3 else slab('quartz'))
                if j%10==3:put(x,y+4,z,'end_rod')
            else:put(x,y+1,z,link('pale_oak_fence',0,1))
            if j%10==3 and j>=53:
                post(x,118,z,y-2,QP)
                put(x,139,z,BQ)
                put(x,y-2,z,jade)
    # The transverse gallery leads away to the eastern listening room.
    for i in range(5,101):
        x=cx+i
        z=cz+105 if i<56 else cz+80
        if i==56:
            for zz in range(cz+80,cz+106):
                box(x-2,141,zz,x+2,142,zz,J)
                box(x-2,143,zz,x+2,151,zz,'air')
        box(x,141,z-2,x,142,z+2,Q)
        box(x,143,z-2,x,151,z+2,'air')
        if i%8==4:
            for s in (-1,1):
                post(x,116,z+s*2,143,QP)
                put(x,144,z+s*2,pearl)
    box(cx+98,141,cz+19,cx+102,142,cz+80,Q)
    box(cx+98,143,cz+19,cx+102,151,cz+80,'air')
    for s in (-1,1):
        x=cx+100+s*3
        for j in range(30,81):
            z=cz+j
            put(x,142,z,HJ)
            if j%8==5:
                post(x,117,z,149,QP)
                put(x,148,z,G)
                put(x,147,z,pearl)
                box(x,149,z,cx+100,149,z,T)
            elif s>0 or j<78:
                put(x,143,z,link('pale_oak_fence',0,1))
            for u in range(6):
                yy=152-u//2
                put(cx+100+s*u,yy,z,BQ if u else G)
                put(cx+100+s*u,yy-1,z,AQL if u<5 else T)
        railing(cx+100+s*14,142,cz+5,cx+100+s*14,cz+29)
        for j in (-1,1):
            railing(cx+100+s*4,142,cz+17+j*12,cx+100+s*13,cz+17+j*12)
            post(cx+100+s*11,110,cz+17+j*11,141,QP)
    fill(cx+100,141,cz+17,14,12,J)
    fill(cx+100,142,cz+17,14,12,Q)

def _springs(cx,cz):
    from groves import tree
    from palace import railing
    for i in range(-38,39):
        for j in range(-18,19):
            r=math.hypot(i*.47,j)+1.5*cos(i*.42+j*.13)
            if r>16:continue
            x,z=cx+i,cz+j
            post(x,124,z,142,'moss_block' if r>11 else 'grass_block')
            post(x,143,z,165,'air')
            if abs(i)<3:put(x,142,z,'polished_calcite')
    for s in (-1,1):
        for i,j in ((-2,10),(10,-6),(11,6)):
            tree(cx+(16+i)*s,142,cz+j,'peach' if j<=6 else 'pine',11)
        x=cx+15*s
        cyl(x,142,cz,8,'polished_calcite')
        cyl(x,142,cz,6,WATER,-1)
        cyl(x,140,cz,6,BQ)
        for i in range(8):
            a=i*pi/4
            xx=x+round(6*cos(a));zz=cz+round(6*sin(a))
            put(xx,140,zz,lime)
            put(xx,141,zz,'sea_pickle[pickles=3]')
        for i in (-1,1):
            put(x+4*i,143,cz+6,HJ)
            put(x+4*i,144,cz+6,'lantern')
        box(cx+3*s,142,cz,cx+8*s,142,cz,Q)
        railing(cx+3*s,142,cz+10,cx+10*s,cz+10)

def lotus():
    from palace import hall
    rng=random.Random(774115)
    cx,cz=376,435
    _caldera(cx,cz,rng)
    circles=[]
    for i in range(240):
        x,z=rng.randint(-123,123),rng.randint(-98,98)
        r=rng.randint(3,9)
        if math.hypot(x,z)<61+r or math.hypot(x*.82,z)>99-r:continue
        if z>0 and abs(x)<r+8 or x>86 and z>0 or x>42 and z>69:continue
        if z<-64 and abs(x)>50:continue
        if any(math.hypot(x-a,z-b)<r+rr+1 for a,b,rr in circles):continue
        circles.append((x,z,r))
        _waterlily(cx+x,140,cz+z,r,rng.random()*2*pi,rng.choice((0,0,1,1,2)))
    _lotus_flower(cx,cz,rng)
    _springs(cx,cz+122)
    _bridge(cx,cz)
    hall(cx,160,cz,17,12,style='lotus',name='九品莲台',use='altar',levels=2)
    hall(cx+100,142,cz+17,9,7,style='lotus',name='听澜',use='music')
    _vault(cx,cz)
    crane(cx-65,198,cz+15,51,1.28)
    crane(cx-72,201,cz-41,45,.87,'rise')
    crane(cx+81,220,cz-11,-35,.96,'low')
    _ell(cx-48,134,cz+73,10,5.8,5,'andesite')
    _ell(cx-48,139,cz+73,7,0.9,4,'moss_block')
    crane(cx-44,140,cz+74,-51,.79,'stand')
    crane(cx-51,140,cz+72,18,.78,'preen')

def _funnel(cx,cz,rng):
    """A dry void in a circulating curtain. Use falling water on the sheared
    edge, still water in the basin and sea. There are no scheduled fluid ticks."""
    w,d=152,139
    dz,dx=np.mgrid[-d:d+1,-w:w+1].astype('f')
    noise=_field(dx.shape,9179)
    drift,ripple,grain=noise(17),noise(5),noise(2)
    radius=np.hypot(dx,dz*1.13)
    angle=np.arctan2(dz*1.13,dx)
    coast=123+3*np.cos(5*angle+.7)+np.sin(7*angle)*3+2*np.sin(11*angle)+1.6*drift+1.4*ripple+.7*grain
    sheet=radius-coast
    src=A[:,B+cz-d:B+cz+d+1,B+cx-w:B+cx+w+1]
    slate,tu,sc,rock,under,foam,shine,glass,sea,stream,deep=map(block,['deepslate','tuff','sculk','basalt',T,mist,jade,glint,'prismarine','water[level=8]','blue_stained_glass'])
    bed=np.maximum(-59,-55+drift*7+ripple*2+grain+np.maximum(sheet+25,0)*.45)
    for y in range(-60,53):
        q=src[y-Y0]
        t=(52-y)/83
        # The lip narrows into the descent, then flares into tendrils.
        edge=sheet+8*t**2+1.6*np.sin(13*angle+4*t)+2*np.cos(29*angle+t*2)+1.25*np.sin(57*angle-7*t)
        if y<-31:
            q[(sheet<16)&(y>bed)]=WATER
            q[(sheet<16)&(y<=bed)]=slate
            sea_floor=(sheet<16)&(np.abs(y-bed)<1)&(y<=bed)
            q[sea_floor]=np.where(ripple[sea_floor]>.22,sc,tu)
            continue
        if y>-31:q[edge<0]=air
        else:q[edge<0]=WATER
        q[(edge>=0)&(edge<7)]=stream
        q[(edge>=7)&(sheet<14)]=WATER
        if y<38:
            # Basalt rifts and luminous seams behind the water.
            q[(edge>3.5+2*ripple)&(edge<8)&(drift>.22)]=rock
            q[(edge>2.5)&(edge<4)&(np.sin(angle*24+t*8)>.96)&(ripple>.37)]=shine
        plume=np.sin(angle*34+t*3.5+.26*ripple)
        if 0<t<1:
            # Thin white-water ribbons peel away where the lip curves.
            m=(edge>-.96)&(edge<.3)&(plume>.91+.06*sin(t*17))&(drift>-.28)
            q[m]=np.where(plume[m]>.99,foam,glass)
            q[(edge>.44)&(edge<1.8)&(plume>.95)&(drift>-.28)]=block('packed_ice')
            q[(edge>.62)&(edge<1.4)&(plume>.96)&(drift>-.28)&(y%13==0)]=shine
        if y in (51,52):
            phase=np.sin(angle*17-sheet*.32+.45*drift)
            m=(sheet>0)&(sheet<22)&(phase>.64+.012*sheet+.26*grain)
            if y==51:
                q[m]=np.where((ripple[m]>.54)&(drift[m]>.19),shine,block('packed_ice'))
            else:
                q[m]=np.where((phase[m]>.91)&(grain[m]>.2),foam,glass)
                q[(edge>0)&(edge<1.4)&(ripple>.02)]=foam
        if y in (-31,52):
            phase=angle*7+radius*.24+drift
            surf=np.sin(phase)
            if y==52:
                m=(edge>.25)&(edge<19)&(surf>.895)&(grain>.14)
                q[m]=np.where(ripple[m]<-.1,glass,foam)
                q[(edge>0)&(edge<1.2)&(drift>.1)]=glass
            else:
                q[(edge>-9)&(edge<1)&(grain>.04)]=glass
                q[(edge>-5)&(edge<1)&(ripple>.02)]=foam
                q[(edge>-4.5)&(edge<1)&(ripple>.21)&(grain>0)]=block('packed_ice')
                q[(edge>-3.5)&(edge<1)&(ripple>.65)&(grain>.3)]=shine
                # Foam curls and radiating specular flecks in the basin.
                m=(edge<-7)&(radius>27)&(surf>.932)&(grain>-.2)
                q[m]=np.where(drift[m]>.02,foam,glass)
                src[y-Y0-1][m&(grain>.6)]=shine
    for i in range(230):
        a=rng.random()*pi*2
        r=rng.uniform(106,113)
        x,z=cx+round(r*cos(a)),cz+round(r*sin(a)/1.13)
        if get(x,-30,z):continue
        h=rng.randint(0,3)
        post(x,-30,z,-30+h,'white_stained_glass' if i%3==0 else glint)
    return bed

def _rock(x,y,z,r,height,seed,levitating=False):
    """Tilted crag with multiple planes of fracture."""
    rng=random.Random(seed)
    w=int(r*1.55)
    dz,dx=np.mgrid[-w:w+1,-w:w+1].astype('f')
    noise=_field(dx.shape,seed)
    f1,f2,f3=noise(7),noise(4),noise(2)
    bend=rng.uniform(-.23,.23)
    drift=rng.uniform(-.24,.24)
    hard,soft,tu,sc,vein,sea,sh=map(block,['basalt','deepslate','tuff','sculk','dark_prismarine','prismarine',jade])
    for k in range(-height,1):
        t=-k/height
        dis=np.hypot(dx-bend*r*t,(dz-drift*r*t)*1.18)+f1*r*.23+f2*1.42+f3*.7
        b=r*(.67+sin(pi*t)*.32)
        if levitating:b*=1-.55*t*t
        mask=(dis<b)&((dis-r*.61)*.83+f2*3<-k)&((dis-r*.32)*.88+f1*4<k+height)
        q=A[y+k-Y0,z-w+B:z+w+B+1,x-w+B:x+w+B+1]
        q[mask]=hard
        q[mask&(f2<.23)]=soft
        q[mask&((f3>.32)|((dx*.4+k+f1*2)%7<1.72))]=tu
        q[mask&(f1>.4)]=vein
        q[mask&(f2>.45)&(f1<0)]=sc
        q[mask&(f1>.49)&(f2>.58)&(k%9==0)]=sh

def _obelisk(x,y,z,h,r,lean,seed,broken=False):
    rng=random.Random(seed)
    for j in range(h):
        xx=x+round(lean[0]*j/h)
        zz=z+round(lean[1]*j/h)
        raw=r+1 if j<4 or j==h-3 else r
        band=j in (1,5,6,h-8,h-5,h-4,h-2)
        fill(xx,y+j,zz,raw,raw,DK if not band else aged)
        for u,v in dirs:
            # Strands of turquoise in a field of dark stone.
            for a in range(-raw+1,raw):
                col=aged if abs(a)==raw-1 else 'polished_basalt'
                if not a:col=jade if j%11 in (6,7) else teal
                elif abs(a)==1 and j%11 in (5,8):col=bronze
                elif abs(a)==2 and j%11 in (4,9):col=copper
                if band:col=copper if j in (1,6,h-5) else bronze
                put(xx+u*raw+v*a,y+j,zz+v*raw+u*a,col)
            if j in (3,4,h-7,h-6):
                put(xx+u*(raw+1),y+j,zz+v*(raw+1),jade if j in (3,h-7) else aged)
        if broken and j>h-10:
            for i in range(-raw,raw+1):
                for k in range(-raw,raw+1):
                    if j>h-5+i*.78+k*.54+rng.uniform(-.6,.7):
                        put(xx+i,y+j,zz+k,'air')
    if not broken:
        for j in range(r+1):
            fill(xx,y+h+j,zz,r-j,r-j,bronze if j==0 else P)
        put(xx,y+h+r+1,zz,jade)
        put(xx,y+h+r+2,zz,'end_rod')
    return xx,y+h-8,zz

def _chain(start,end,sag):
    p=np.array(start,dtype=float); q=np.array(end,dtype=float)
    chord=q-p; n=max(1,round(np.linalg.norm(chord)/6.6))
    side=np.array([chord[2],0,-chord[0]])
    side/=max(.001,np.linalg.norm(side))
    # Alternating, interpenetrating elliptical bronze links on a catenary.
    a=np.linspace(0,pi*2,46)
    for i in range(n):
        t=(i+.5)/n
        ctr=p+t*chord-[0,sag*4*t*(1-t),0]
        tangent=chord-[0,sag*4*(1-2*t),0]
        axial=tangent/n
        radial=side if i%2 else np.cross(tangent,side)/np.linalg.norm(tangent)
        nodes=ctr+np.outer(np.cos(a)*.666,axial)+np.outer(np.sin(a)*2.2,radial)
        for j in (0,.42,-.42):
            _points(*(nodes+j*np.cross(tangent,radial)/np.linalg.norm(tangent)).T,bronze if i%4 else copper)

def _gate(cx,cz):
    """The broken tide dial. A terraced arch, interrupted concentric braces,
    twenty-eight lunar mansions and a pearl held at the centre."""
    y=16
    for j in range(9):
        fill(cx,-30+j,cz,44-j,14-j//2,'tuff_bricks' if j not in (3,7) else bronze)
    for s in (-1,1):
        x=cx+33*s
        _obelisk(x,-27,cz,39,4,(s*2,1),182+s)
    for rad,th,offset in [(40,2,0),(35,4,1),(29,1,-1)]:
        for i in range(-rad-th,rad+th+1):
            for j in range(-rad-th,rad+th+1):
                r=math.hypot(i,j)-rad
                if abs(r)>=th+.25:continue
                a=math.atan2(j,i)
                if .66-.053*r<a<1.19+.045*r or (rad==40 and 1.98<a<2.63) or (rad==29 and -2.8<a<-2.53):continue
                x,z=cx+i,cz+offset
                mat=P if th>1 else AQL
                if abs(r)>th-1.1:mat=bronze if rad>=35 else teal
                if abs(r)<.72:mat=jade if rad==29 else copper
                box(x,y+j,z-th,x,y+j,z+th,mat)
                if abs(r)<th-.6 and math.cos(a*28)>.78:
                    put(x,y+j,z+th+1,aged if abs(r)>1 else jade)
    for i in range(28):
        a=i*pi/14
        if .61<a<1.22 or 1.94<a<2.67:continue
        s,c=sin(a),cos(a)
        beam(cx+round(c*29),y+round(s*29),cz,cx+round(c*42),y+round(s*42),cz,aged)
        if i%7:continue
        x,yy=cx+round(c*43),y+round(s*43)
        _ell(x,yy,cz,3,3,3,bronze)
        _ell(x,yy,cz+2,2.2,2.2,2.2,jade)
        for k in range(1,8):
            _ell(x+round(c*k),yy+round(s*k),cz,max(.6,2-k*.22),max(.6,2-k*.22),1,copper)
    for r,n in [(5.8,'cyan_stained_glass'),(4,glint),(2.8,jade)]:
        _ell(cx,y,cz,r,r,r,n)
    for u in (-1,1):
        t=np.linspace(0,2*pi,211)
        _points(cx+u*9*np.cos(t),y+12*np.sin(t),cz+4*u*np.sin(t),teal if u>0 else bronze)
    for i in range(31):
        u=1 if i%2 else -1
        a=.94+.02*i
        r=42+i*.71
        _ell(cx+cos(a)*r+u*4,y+sin(a)*r,cz+sin(i*11)*7,1+i%2,1.1+i%3,1.3,aged if i%3 else P)

def _altar(cx,cz):
    # The bronze drum and its four helical inlays.
    for level in range(11):
        r=31-level//2
        cyl(cx,-31+level,cz,r,bronze if level in (3,7) else 'deepslate_bricks')
    for u in range(-25,26):
        for w in range(-25,26):
            r=math.hypot(u,w)
            if r>25:continue
            a=math.atan2(w,u)
            band=int(r)
            mat=TU
            if band in (7,13,19,24):mat=aged
            elif sin(4*a+r*.35)>.86:mat=bronze if r>9 else jade
            if band in (20,21) and math.cos(a*32)>.3:mat=jade if band==20 else copper
            put(cx+u,-21,cz+w,mat)
    for y,r,n in [(-20,8,P),(-19,6,aged),(-18,5,DK),(-17,4,teal),(-16,3,jade)]:
        cyl(cx,y,cz,r,n)
    for i in range(8):
        if i in (0,4):continue
        x,z=cx+round(23*sin(i*pi/4)),cz+round(23*cos(i*pi/4))
        fill(x,-20,z,1,1,bronze)
        post(x,-19,z,-16,TD)
        put(x,-15,z,jade)
        put(x,-14,z,'waxed_oxidized_copper_grate')
    for j in range(17,49):
        y=-21-(j-17)//20
        if j>23:
            box(cx-4,y-2,cz-j,cx+4,y,cz-j,'tuff_bricks')
            if j%6==0:
                for s in (-1,1):post(cx+4*s,-47,cz-j,y+2,bronze)
        if j%3==0:put(cx,y,cz-j,jade)

def _bones(cx,cz):
    """A long-necked marine beast, curved around the drowned altar."""
    bone='bone_block'
    def p(a,t=0,h=0):
        return (cx+sin(a)*(77+t),-32+4*sin(a*3)+6*sin(a*.8)+h,cz+cos(a)*(69+t))
    spine=[(*p(a),1.1+1.5*(a+2.1)/3.2) for a in np.linspace(-2.1,1.1,131)]
    _sweep(spine,bone)
    for i in range(32):
        a=1.08-.096*i
        x,y,z=p(a)
        r=3.3-i*.064
        _ell(x,y,z,r,r-.4,r,'calcite')
        _sweep([(*p(a,0,r-1),1.6),(*p(a-.04,0,1.4*r),.84)],bone)
        if i>=22:continue
        for s in (-1,1):
            w=(14-abs(8-i)*.76)*(1+.06*sin(i))
            path=[(*p(a-.013*t,s*w*sin(t),w*(.62*cos(t)-.15)-1),1.62-.39*t) for t in np.linspace(0,2.59,13)]
            _sweep(path,bone)
    a=1.12
    def face_pos(d,t,h):
        x,y,z=p(a,t,h)
        return (x+d*cos(a),y,z-d*sin(a))
    x,y,z=face_pos(6,0,0)
    _ell(x,y,z,10,7.8,9,'calcite',a-pi/2)
    for s in (-1,1):
        _sweep([(*face_pos(2,s*5,4),2.7),(*face_pos(-4,s*10,12),2),(*face_pos(-16,s*10,17),.7)],bone)
        _sweep([(*face_pos(2,s*7,2),3.4),(*face_pos(17,s*5,2),2.6),(*face_pos(30,s*1.5,1),1.5)],bone)
        _sweep([(*face_pos(2,s*7,-3),2.4),(*face_pos(13,s*6,-6),2),(*face_pos(30,s*1.2,-5),1)],'calcite')
        _ell(*face_pos(8,s*7.5,2),3.2,3.2,3.2,'air')
        _ell(*face_pos(7,s*5,2),1.4,1.4,1.4,'sculk')
        for i in range(5):
            x,y,z=face_pos(13+i*3,s*(6-i*.9),1)
            _sweep([(x,y,z,1),(x,y-3.4-(i%2),z,.58)],Q)

def _corals(cx,cz,bed,rng):
    for i in range(440):
        a=rng.uniform(0,pi*2)
        r=rng.uniform(36,100)
        u,v=round(r*cos(a)),round(r*sin(a)*.88)
        x,z=cx+u,cz+v
        y=math.floor(bed[139+v,152+u])
        if y>-40 or (abs(u+55)<25 and abs(v+32)<23):continue
        kind=rng.choice(['tube','bubble','brain','fire'])
        n=kind+'_coral_block'
        h=min(-34-y,rng.randint(3,10))
        post(x,y,z,y+h,n)
        for j in range(4):
            dx,dz=rng.choice(dirs)
            xx,zz=x+dx*rng.randint(1,4),z+dz*rng.randint(1,4)
            k=y+h-rng.randrange(1,h)
            beam(x,k,z,xx,k+1,zz,n)
            yy=min(-34,k+rng.randint(2,6))
            post(xx,k+1,zz,yy,n)
            put(xx,yy+1,zz,'sea_pickle[pickles=4]' if j==0 else kind+'_coral_fan')
        put(x,y+h+1,z,'sea_pickle[pickles=4]')
    for i in range(15):
        a=i*pi/7.5
        x,z=cx+round(92*cos(a)),cz+round(77*sin(a))
        y=math.floor(bed[139+z-cz,152+x-cx])
        _obelisk(x,y,z,rng.randint(10,23),2,(rng.randint(-3,3),rng.randint(-3,3)),344+i,True)

def _dome(x,z):
    # The ribs of a submerged bell. The glass wall meets each rib at its
    # full height and has a solid join at every step in the roof.
    for i in range(-18,19):
        for j in range(-16,17):
            r=math.hypot(i/18,j/16)
            a=math.atan2(j/16,i/18)
            h=-29+round(14*max(0,1-r*r)**.68)
            xx,zz=x+i,z+j
            if abs(i)<18 and abs(j)<16:
                post(xx,-29,zz,h,'air')
            band=math.cos(a*12)>.89
            m=aged if band else glint
            if r>1:m=DK if r<1.12 else bronze
            if .80<r<.88 or .49<r<.55:m=jade if band else teal
            post(xx,max(-29,h-2),zz,h,m)
            if band and r<=1:put(xx,h+1,zz,bronze)
    for h,r,n in [(-15,5,T),(-14,4,aged),(-13,3,teal),(-12,2,jade),(-11,2,bronze)]:
        cyl(x,h,z,r,n)
    post(x,-10,z,-7,aged)
    put(x,-6,z,jade)
    put(x,-5,z,'end_rod')
    # The two doors lead to a waterlogged stair on the outer shell.
    for j in range(16,28):
        k=-50+(j-16)
        box(x-2,k-2,z+j,x+2,k,z+j,T)
        for i in (-1,0,1):
            if j>16:
                put(x+i,k,z+j,'dark_prismarine_stairs[facing=south,waterlogged=true]')
                for h in range(1,4):put(x+i,k+h,z+j,WATER)
        for s in (-1,1):
            put(x+2*s,k,z+j,bronze if j%3 else jade)
    for i in (-1,0):
        for h in range(2):
            put(x+i,-49+h,z+16,'warped_door[facing=north,half='+('upper' if h else 'lower')+',hinge='+('right' if i else 'left')+']')

def abyss():
    from palace import hall
    rng=random.Random(514067)
    cx,cz=509,-523
    bed=_funnel(cx,cz,rng)
    _corals(cx,cz,bed,rng)
    _bones(cx,cz)
    _altar(cx,cz)
    _gate(cx,cz-55)
    # A sealed inner court peeks through the turquoise windows below sea level.
    x,z=cx-55,cz-32
    box(x-19,-59,z-17,x+19,-52,z+17,T)
    box(x-18,-51,z-16,x+18,-29,z+16,glint)
    box(x-17,-50,z-15,x+17,-30,z+15,'air')
    for j in (-1,1):
        for i in range(-16,17,4):
            post(x+i,-50,z+16*j,-29,bronze)
            put(x+i,-44,z+16*j,jade)
        for i in range(-16,17,4):
            post(x+18*j,-50,z+i,-29,bronze)
            put(x+18*j,-44,z+i,jade)
    _dome(x,z)
    fill(x,-50,z,17,15,'tuff_bricks')
    hall(x,-50,z,10,7,style='ruin',name='沉璧宫',use='altar')
    for j in (-1,0,1):
        for i in ([-16,-4,4,16] if j else [-16,16]):
            xx,zz=x+i,z+j*14
            post(xx,-49,zz,-44,TD)
            put(xx,-43,zz,jade)
    # Broken sentries alternating with unsupported shards.
    anchors=[]
    for i,(u,v,y,h,tilt) in enumerate([(-112,67,72,41,-4),(-126,-20,73,66,5),(-61,-100,67,26,-4),(49,-102,74,51,3),(132,-8,80,44,-3),(106,65,74,33,5)]):
        x,z=cx+u,cz+v
        _rock(x,y,z,17,40,7334+i)
        anchors.append(_obelisk(x,y-5,z,h,4,(tilt,2),801+i,i in (0,2,4)))
    for i in (0,1,3,4):
        _chain(anchors[i],anchors[i+1],18 if i%2 else 14)
    for i in range(34):
        a=rng.uniform(0,2*pi)
        if abs(sin(a))<.4 and cos(a)>0:continue
        r=rng.randint(108,145)
        x,z=cx+round(r*sin(a)),cz+round(r*cos(a)*.85)
        y=rng.randint(72,134);w=rng.randint(3,9)
        _rock(x,y,z,w,rng.randint(9,21),30387+i,True)
    # Southern observation pier with votive lamps.
    x,z=cx,cz+113
    _rock(x,65,z+7,22,36,187)
    for j in range(3):
        cyl(x,63+j,z,12-j,bronze if j==1 else 'tuff_bricks')
    for k in range(16):
        a=k*pi/8
        xx,zz=x+round(10*cos(a)),z+round(10*sin(a))
        put(xx,65,zz,aged)
        if k not in (4,12):
            put(xx,66,zz,TD);put(xx,67,zz,jade if k%2==0 else slab('deepslate_tile'))
    for s in (-1,1):
        _obelisk(x+s*7,65,z+6,12,1,(0,0),4)
    for i in range(-3,4):
        for j in range(-5,7):
            if abs(i)==3 or j in (-5,6):put(x+i,65,z+j,bronze)
    label(x+.5,67,z+5.1,'百 川 之 归',4.5,180,'#95F9E8')
