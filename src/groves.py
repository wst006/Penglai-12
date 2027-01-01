"""The eastern sun tree and the orchards of Yingzhou. Coordinates are block centres."""
from core import *

_garden={
    'pine':('spruce_wood','spruce_leaves','spruce_leaves','dark_oak_leaves'),
    'peach':('cherry_wood','cherry_leaves','cherry_leaves','pink_wool'),
    'gold':('oak_wood','yellow_poplar_leaves','yellow_poplar_leaves','orange_poplar_leaves'),
    'moon':('pale_oak_wood','pale_oak_leaves','white_stained_glass','pearlescent_froglight'),
    'plum':('dark_oak_wood','cherry_leaves','white_wool','pearlescent_froglight'),
    'red':('cherry_wood','red_poplar_leaves','orange_poplar_leaves','cherry_leaves'),
}

@lru_cache(None)
def _bud(r,d,form):
    r=float(r); d=float(d)
    rng=random.Random(form)
    n,j=int(r),int(d)
    return tuple((i,k,l,rng.random()) for k in range(-j,j+1) for l in range(-n,n+1) for i in range(-n,n+1)
                 if (i*i+l*l)/(r+.16)**2+((k-.18)/(d+.18))**2 < rng.uniform(.73,1.3))

def tree(x,y,z,kind='pine',h=12):
    """Grow from the ground block y, with a coordinate seed independent of build order."""
    x,y,z=map(int,(x,y,z)); h=min(max(5,int(h)),316-y)
    if h<4 or not (-B+h<=x<B-h and -B+h<=z<B-h):return
    rr=random.Random(((x*3803+z)*32647+y)*103+h)
    rand,coin,choose=rr.uniform,rr.random,rr.choice
    wood,main,shade,tip=map(block,_garden[kind])
    pine=kind=='pine'
    phase=rand(0,2*pi); drift=rand(.06,.38) if pine else rand(.04,.22)
    vx,vz=cos(phase),sin(phase)
    centres=[]
    for g in range(h):
        t=g/h
        along=h*drift*(t+.15*sin(7*t))
        side=h*.061*(sin(t*7+phase)-vz)
        centres.append((round(x+vx*along-vz*side),y+1+g,round(z+vz*along+vx*side)))
    def rod(a,b,w):
        for i,k,j in span(*a,*b):
            if k<320 and (not (u:=int(A[k-Y0,j+B,i+B])) or states[u][0].endswith(('leaves','bush','grass','petals','fern'))):
                A[k-Y0,j+B,i+B]=w
    tkn=h//14
    for g in range(1,h):
        a,b=centres[g-1:g+1];rod(a,b,wood)
        if tkn and g<h*.55:
            i,k,j=b; rod((i+1,k,j),(i+1,k,j),wood)
            if tkn>1 or g<h*.26:rod((i,k,j+1),(i+1,k,j+1),wood)
    for i,j in dirs:
        if coin()<.5 and h>=12 and get(x+i,y,z+j):
            rod((x,y+min(4,tkn+2),z),(x+i,y+1,z+j),wood)
    # Each branch turns back up at the extremity. Pine needles sit on ledges.
    leaves=[]
    n=min(14,4+h//3)
    for m in range(n):
        u=m/n
        j=min(h-1,max(1,round(h*(.32+.53*u+rand(-.06,.06)))))
        a,k,c=centres[j];angle=phase+2.4*m+rand(-.36,.36)
        arm=h*rand(.26,.48)*(1-u*(.55 if pine else .38))
        dx,dz=cos(angle)*arm,sin(angle)*arm
        rise=h*(rand(.045,.13) if pine else rand(.15,.31))*(1-.47*u)
        knee=(round(a+dx*.65),k+round(rise*rand(-.55,.48)),round(c+dz*.65))
        end=(round(a+dx),min(y+h,k+round(rise)),round(c+dz))
        rod((a,k,c),knee,wood);rod(knee,end,wood)
        r=round(max(1.35,rand(.155,.23)*h),1)
        r=round(r*2)/2
        leaves.append((end,r))
        if h>10 or coin()<.55:
            fork=(round(knee[0]-.43*dz),knee[1]+round(rise*.55),round(knee[2]+.43*dx))
            rod(knee,fork,wood);leaves.append((fork,max(1.5,round(r*1.4)/2)))
    leaves.append((centres[-1],max(1.5,round(h*.37)/2)))
    for (i,k,j),r in leaves:
        d=max(1,round(r*(.78 if pine else 1.36))/2)
        for a,b,c,t in _bud(r,d,rr.randrange(5)):
            xx,yy,zz=i+a+B,k+b-Y0,j+c+B
            if yy<H and not A[yy,zz,xx]:
                A[yy,zz,xx]=tip if t<.055 else shade if t<.185 else main
        if kind in ('moon','peach','plum') and coin()<.17 and k>y+d+4:
            v=k-int(d)-1
            if not get(i,v,j) and get(i,v+1,j):
                put(i,v,j,'end_rod[facing=down]' if kind=='moon' else 'hanging_roots')

def _stroke(points):
    """Catmull–Rom sweep with node radii and close spacing at small diameters."""
    p=[points[0],*points,points[-1]]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        n=max(1,math.ceil(math.dist(b[:3],c[:3])/max(.78,min(b[3],c[3])*.44)))
        for j in range(n):
            u=j/n;v=u*u;w=v*u
            yield tuple(.5*((-u+2*v-w)*i+(2-5*v+3*w)*j+(u+4*v-3*w)*k+(w-v)*l)
                        for i,j,k,l in zip(a,b,c,d))
    yield points[-1]

@lru_cache(None)
def _ball(r):
    n=int(r)
    return tuple((dx,dy,dz) for dy in range(-n,n+1) for dz in range(-n,n+1) for dx in range(-n,n+1)
                 if dx*dx+dy*dy+dz*dz<=r*r)

class _Grove:
    def __init__(self,seed,peach=False):
        self.rng=random.Random(seed)
        self.noise=np.random.default_rng(seed)
        self.flower=peach
        self.bark=list(map(block,('cherry_wood','mangrove_wood','stripped_cherry_wood','dark_oak_wood') if peach
                             else ('spruce_wood','dark_oak_wood','oak_wood','stripped_dark_oak_wood')))
        self.leaves=[]
        self.hangers=[]
        self.bounds=(-595,-176,290,626,270) if peach else (135,417,-50,258,300)
    def limb(self,*points,n=None):
        # Wood grain follows long, sinuous flutes. Striations persist across joints.
        base=self.bark[0] if n is None else block(n)
        xmin,xmax,zmin,zmax,ceiling=self.bounds
        for x,y,z,r in _stroke(points):
            if r<3.3:
                for i,j,k in _ball(round(r*3)/3):
                    xx,yy,zz=round(x)+i,round(y)+j,round(z)+k
                    if xmin<=xx<=xmax and zmin<=zz<=zmax and -49<yy<ceiling:
                        A[yy-Y0,zz+B,xx+B]=base
                continue
            rad=math.ceil(r*1.075)
            i,I=max(xmin,round(x)-rad),min(xmax,round(x)+rad)
            j,U=max(-47,round(y)-rad),min(ceiling,round(y)+rad)
            k,K=min(zmax+1,max(zmin,round(z)-rad)),min(zmax,round(z)+rad)
            if i>I or j>U or k>K:continue
            ay,az,ax=np.ogrid[j:U+1,k:K+1,i:I+1]
            arr=A[j-Y0:U+1-Y0,k+B:K+1+B,i+B:I+1+B]
            dist=(ay-y)**2+(az-z)**2+(ax-x)**2
            if n is not None:arr[dist<r*r]=base;continue
            flute=np.sin(ax*.87+np.sin(ay*.102)+np.sin(az*1.73))+np.cos(az*1.13+np.cos(ax*.36+ay*.07))
            mask=dist<r*r+flute*min(r*1.51,r*r*.093)
            arr[mask]=base
            arr[mask & (flute<-1.08)]=self.bark[1]
            arr[mask & (flute>1.12)]=self.bark[2]
            arr[mask & (flute>1.75)]=self.bark[3]
    def bend(self,x,y,z):
        if self.flower:return x,y,z
        # Windward tips bend back into the silhouette, the highest sprays spread out.
        if x<168:x=168+13*math.tanh((x-168)/13)
        if y>276:y=276+10*math.tanh((y-276)/10)
        return x,y,z
    def twig(self,p,q,r,scale):
        """Fork a crooked bough into outward and rising terminal sprays."""
        rng=self.rng; u=rng.uniform
        x,y,z=p; dx,dy,dz=[b-a for a,b in zip(p,q)]
        for m in range(4):
            v=m*.19+.29
            az=math.atan2(dz,dx)+(1 if m%2 else -1)*u(.61,1.72)
            size=u(13,30)*scale
            pivot=(x+dx*v,y+dy*v,z+dz*v)
            i,j,k=pivot; w=size*cos(az); l=size*sin(az)
            joint=self.bend(i+w*.48,j+u(-2,7)*scale,k+l*.48)
            tip=self.bend(i+w,j+u(8,23)*scale,k+l)
            self.limb((*pivot,r*(1.0-.44*v)),(*joint,r*.51),(*tip,.93))
            self.leaves.append((tip,u(8,15)*scale))
            for sign in (-1,1):
                t,ty,v=joint
                end=self.bend(t+w*.38+sign*l*.46,ty+u(5,16)*scale,v+l*.38-sign*w*.46)
                self.limb((*joint,r*.41),((end[0]+t)/2,ty+1,(end[2]+v)/2,r*.31),(*end,.54))
                self.leaves.append((end,u(6,10)*scale))
        self.leaves.append((self.bend(*q),u(11,18)*scale))
    def tuft(self,x,y,z,r,base,tip,brightness):
        xmin,xmax,zmin,zmax,ceiling=self.bounds
        x,y,z=map(round,self.bend(x,y,z))
        a,c,h=r*self.rng.uniform(.79,1.19),r*self.rng.uniform(.74,1.17),r*self.rng.uniform(.36,.64)
        n=math.ceil(max(a,c,h)*1.17)
        i,I=max(xmin,x-n),min(xmax,x+n)
        j,U=y-math.ceil(h*1.17),min(ceiling,y+math.ceil(h*1.17))
        k,K=max(zmin,z-n),min(zmax,z+n)
        if i>I or k>K or j>U:return
        ay,az,ax=np.ogrid[j-y:U+1-y,k-z:K+1-z,i-x:I+1-x]
        arr=A[j-Y0:U+1-Y0,k+B:K+1+B,i+B:I+1+B]
        noise=self.noise.random(arr.shape,dtype='f4')
        power=(ay/h)**2+(ax/a)**2+(az/c)**2+.14*np.sin(ax*1.51+np.sin(az*.85)+ay*.69)
        mask=(arr==0)&(power<.70+.52*noise)
        arr[mask]=base
        arr[mask&(noise<.19+.10*ay/h)]=tip
        if brightness:arr[mask&(noise<.006)]=brightness
        if i<=x<=I and k<=z<=K and y<=ceiling:
            self.hangers.append((x,y,z,math.ceil(h)))
    def crown(self):
        rng=self.rng
        gold=block('yellow_poplar_leaves');orange=block('orange_poplar_leaves')
        emerald=block('azalea_leaves');jade=block('jungle_leaves')
        pink=block('cherry_leaves'); white=block('white_wool'); blush=block('pink_wool')
        for (x,y,z),r in self.leaves:
            if self.flower:
                base,tip,shine=pink,(white if rng.random()<.45 else blush),block('pearlescent_froglight')
            elif rng.random() < .27+.42*(y-150)/143:
                base,tip,shine=gold,(orange if rng.random()<.46 else emerald),block(L)
            else:
                base,tip,shine=emerald,(jade if rng.random()<.62 else gold),0
            self.tuft(x,y,z,r,base,tip,shine)
            for _ in range(7):
                az=rng.uniform(0,2*pi)
                d=r*rng.uniform(.67,1.16)
                self.tuft(x+d*cos(az),y+r*rng.uniform(-.31,.24),z+d*sin(az),r*rng.uniform(.22,.55),base,tip,shine)
        # Pendant vines find the real underside after all the sprays have merged.
        for x,y,z,h in self.hangers:
            if rng.random()>.19:continue
            while y>65 and get(x,y,z):y-=1
            if not get(x,y+1,z):continue
            n=rng.randint(3,15) if self.flower else rng.randint(4,30)
            s=0
            while s<n and not get(x,y-s,z):s+=1
            if s<3:continue
            for j in range(s):
                name='cave_vines' if j==s-1 else 'cave_vines_plant'
                put(x,y-j,z,name)
            if s>=9 and rng.random()<.58:
                # A few larger luminous drops among the vines.
                put(x,y-s+1,z,block('pearlescent_froglight') if self.flower else block(L))
                put(x,y-s+2,z,CH)
                put(x,y-s+3,z,'cave_vines')
    def fruit(self,x,y,z,r=3):
        for i,j,k in _ball(r+.22):
            put(x+i,y+j,z+k,L if j<0 else SH if j<2 else G)
        post(x,y+r+1,z,y+r+3,CH)

def _great_tree(g):
    rng=g.rng; u=rng.uniform
    # Forty metres of living heartwood bend around the empty heart.
    spine=[(233,-25,97,24),(236,36,89,36),(228,68,93,32),
           (241,105,94,25),(234,134,88,21),(246,160,91,18),
           (243,187,110,15),(226,210,97,12),(238,243,89,10),
           (263,267,102,5),(287,278,103,1.8)]
    g.limb(*spine)
    for m in range(12):
        phase=2*pi*m/12
        g.limb(*[(x+cos(phase+j*.54)*r*.86,y,z+sin(phase+j*.54)*r*.86,r*u(.18,.38))
                 for j,(x,y,z,r) in enumerate(spine[1:9])])
    for m in range(17):
        phase=2*pi*m/17+u(-.1,.1)
        d=u(63,98) if cos(phase)<0 else u(79,128)
        def pt(phi,w,y,r):return (232+cos(phi)*d*w,y,94+sin(phi)*d*w,r)
        knee=pt(phase+.14,.6,u(39,67),u(6,13))
        heel=pt(phase,.84,u(-4,41),u(5,9))
        g.limb(pt(phase+.72,.13,u(86,134),u(8,16)),pt(phase+.18,.37,u(65,87),u(9,16)),
               knee,heel,pt(phase-.22,.94,-40,3.5))
        for n in (-1,1):
            g.limb(knee,pt(phase+n*.17,.72,knee[1]-u(3,23),4.4),
                   pt(phase+n*.33,.88,13,2.7),pt(phase+n*.36,1,-43,1.4))
    # Rising limbs on three levels hold the halls. Lower fruiting arms sweep out beyond them.
    arms=[
      [(238,104,94,14),(211,112,133,13),(177,135,144,12),(163,142,172,8),(156,168,193,2)],
      [(243,128,93,14),(264,151,129,12),(302,168,155,12),(338,175,160,8),(363,202,184,2)],
      [(242,169,97,13),(227,191,66,12),(202,213,33,11),(200,218,1,6),(161,231,-11,2)],
      [(233,121,105,13),(263,137,118,11),(297,149,121,8),(345,160,129,5),(360,186,126,1.5)],
      [(236,130,96,14),(285,140,97,12),(318,153,80,8),(357,154,89,6),(390,170,93,1.5)],
      [(242,155,96,13),(194,153,76,9),(170,166,55,7),(161,182,34,4),(159,205,45,2)],
      [(234,111,87,13),(250,120,51,11),(282,147,28,8),(315,153,13,7),(328,181,-7,2)],
      [(242,156,86,12),(251,186,47,9),(281,200,11,7),(262,217,-14,4),(256,233,-16,1.8)],
      [(241,186,106,12),(270,191,89,10),(298,213,64,8),(335,218,56,6),(380,241,51,2)],
      [(231,212,97,10),(245,224,118,9),(271,247,144,7),(305,251,154,5),(329,268,181,2)],
      [(227,193,95,13),(199,201,97,10),(176,220,127,6),(155,222,128,4),(152,238,146,2)],
      [(231,211,98,11),(209,231,87,8),(206,251,70,5),(188,257,52,4),(168,270,43,2)],
      [(240,245,88,9),(265,251,77,8),(292,268,57,6),(311,271,47,4),(325,278,31,2)],
      [(242,246,89,9),(232,260,97,7),(223,266,124,5),(205,274,149,4),(188,277,148,2)]]
    for arm in arms:
        g.limb(*arm)
        g.twig(arm[-3][:3],arm[-1][:3],5,u(.94,1.34))
        if arm[0][1]>150:
            g.twig(arm[1][:3],arm[-2][:3],5,.83)
    g.twig(spine[-3][:3],spine[-1][:3],5,1)
    # Slender aerial roots curve into the wind below each major branch.
    for arm in arms:
        for node in arm[1:4]:
            x,y,z,r=node
            for m in range(rng.randint(1,3)):
                dx,dz=u(-r*.8,r*.8),u(-r*.8,r*.8)
                n=u(18,49)
                g.limb((x+dx,y,z+dz,u(1.3,3.2)),(x+dx-2,y-n*.51,z+dz+3,1.1),
                       (x+dx-1,y-n*.76,z+dz,1),(x+dx-6,y-n,z+dz+1,.57))
    # Arched buttresses leave slits of daylight between the roots.
    for i in range(8):
        t=(i+.27)*pi/4
        def arm(t,d,y,r):return 234+d*cos(t),y,94+d*sin(t),r
        d=83 if cos(t)<0 else 119
        g.limb(arm(t+.5,20,89,8),arm(t+.21,40,71,7),arm(t+.12,d*.77,73,5),arm(t,d,54,3),arm(t-.28,d*.95,-35,1.8))
        g.limb(arm(t+.15,d*.67,70,4),arm(t+.38,d*.81,65,3),arm(t+.47,d*.9,36,2.1),arm(t+.36,d*.95,-38,.95))
    g.crown()
def _suns(g):
    # Nine smaller suns under the boughs, including the crow perch.
    for x,y,z in [(170,140,75),(323,134,83),(354,168,173),(244,177,163),(277,130,28),
                  (284,228,145),(181,207,122),(212,212,79),(296,193,66)]:
        j=y+3
        while j<285 and not get(x,j,z):j+=1
        if j>y+33 or not get(x,j,z):continue
        post(x,y+4,z,j-1,CH)
        g.fruit(x,y,z)

def _roost(g):
    """The tenth sun. A black-and-gold three-legged crow faces the morning."""
    x,y,z=250,211,186
    g.limb((243,182,104,11),(258,191,135,9),(244,199,158,6),(x,y-6,z,6),(277,216,198,1.4))
    def draw(n,*points):
        g.limb(*[(x+i,y+j,z+k,r) for i,j,k,r in points],n=n)
    obs='black_concrete'; ink='blackstone'; fire='orange_concrete'; sun='yellow_concrete'
    # Iridescent trailing feathers lengthen the counterweight of the head.
    for m in range(7):
        w=m-3
        path=[(3,8,-1,2),(13,5+w,-5+w,2),(22,-4+w*2,-3+w,2),(29,-12+3*w,4+w,1),(34-abs(w),-12+4*w,6+w,.55)]
        draw((G,fire,obs,GS,ink,fire,G)[m],*path)
    for sign in (-1,1):
        for m in range(12):
            w=m/11
            dx=sign*(17+17*w)
            dy=13+31*w*w
            dz=-10+3*w+(1 if sign==1 else 0)
            p=[(3*sign,11,-1,2),(sign*(10+7*w),10+11*w,-5,2.3),
               (dx*.89,dy*.67+4,dz+1,1.9),(dx,dy,dz,.58)]
            draw((ink,obs,ink)[m%3],*p)
            draw(G if m%3 else SH,(dx*.93,dy*.76+3,dz+1,.92),(dx,dy,dz,.53))
            draw(G if m%2 else fire,(sign*(7+4*w),12+8*w,-2,1.6),
                 (dx*.63,dy*.59+5,dz+5,1.3),(dx*.83,dy*.78,dz+4,.56))
        draw(sun,(sign*2,14,1,2.6),(sign*11,23,-4,1.8),(sign*21,28,-7,1.1),(sign*32,44,-10,.73))
        draw(GS,(sign*2,12,1,2.4),(sign*11,20,-3,2),(sign*18,23,-6,1.4),(sign*26,31,-7,.66))
    # Head, beak, crest, three claws resting on the tree.
    draw(obs,(5,7,-3,4.5),(0,8,0,6.3),(-3,12,1,4.7),(-5,16,2,4.3),(-8,18,3,3.4))
    draw(G,(-10,18,4,1.9),(-14,17,5,1.2),(-15,15,5,.52))
    draw(obs,(-10,17,6,.6),(-13,16,6,.5))
    draw(G,(-8,19,6,1.2),(-5,20,6,.85),(-2,23,5,.55))
    put(x-8,y+19,z+7,L)
    put(x-8,y+19,z+8,obs)
    put(x-9,y+19,z+7,SH)
    for i in range(3):
        draw((SH,G,fire)[i],(-7,21,3,1.31),(i*2-5,23,2,1.1),(i*3-4,29-i*2,2,.5))
    for i in (-1,0,1):
        q=4*i
        draw(G,(q,5,1,1),(q+1,1,2,1),(q-1,-1,3,.85))
        for k in (-1,1):
            draw(G,(q-1,-1,3,.92),(q-1+k,-2,5,.73),(q-1+k,-4,5,.44))
    for i in range(7):
        draw(G if i%2 else fire,(-5+i,14,5,1),(-4+i,10+abs(3-i),6,.65))
    # Thin aureole in the negative space between the wings.
    for k in range(230):
        a=k*pi/115
        i=round(17*cos(a));j=round(17*sin(a))
        put(x+i,y+17+j,z-13,G if k%4 else L)

def _bridge(points):
    """Rope-supported arbor walk. The rise of adjacent steps never exceeds a block."""
    line=[]
    for x,y,z,r in _stroke([(*p,1) for p in points]):
        q=round(x),round(y),round(z)
        if line and q[::2]==line[-1][::2]:line[-1]=q
        else:line.append(q)
    path={};beacons={}
    for m,(x,y,z) in enumerate(line):
        for i in range(-2,3):
            for k in range(-2,3):
                w=i*i+k*k
                p=(x+i,z+k)
                if w<=5 and (p not in path or w<path[p][0]):path[p]=w,y
        if m%10==0 and 6<m<len(line)-6:beacons[x,z]=y
    for (x,z),(w,y) in path.items():
        post(x,y+1,z,y+5,'air')
        put(x,y,z,BU if w==0 else S if w<4 else D)
        if w>=4:put(x,y-1,z,slab('dark_oak',True))
        if w>=4 and all(abs(x-u)+abs(z-v)>4 for u,_,v in (line[0],line[-1])) and any((x+i,z+j) not in path for i,j in dirs):
            if any((x+i,z+j) in beacons for i in range(-2,3) for j in range(-2,3)):
                put(x,y+1,z,C);put(x,y+2,z,'lantern')
                post(x,y-2,z,y-1,CH);put(x,y-3,z,HC)
            else:put(x,y+1,z,F)
        if w==0 and (x,z) in beacons:put(x,y,z,L)

def _tree_shrines(g):
    from palace import deck,hall
    for x,y,z,a,c,style,name,use,levels in [
        (177,147,144,11,8,'jade','听潮台','music',1),
        (304,180,156,16,11,'fire','浴日宫','shrine',2),
        (204,223,33,12,9,'jade','青冥书阁','study',1)]:
        w=a+6; d=c+6
        box(x-w,y+1,z-d,x+w,y+32,z+d,'air')
        for sign in (-1,1):
            for q in (-1,1):
                g.limb((x,y-12,z,5),(x+sign*w*.7,y-8,z+q*d*.7,3.5),(x+sign*(w-3),y-2,z+q*(d-3),2))
            for i in range(4,w,5):
                box(x+i*sign,y-2,z-d,x+i*sign,y-2,z+d,C)
                for q in (-1,1):
                    zz=z+d*q
                    put(x+i*sign,y-3,zz,G);put(x+i*sign,y-4,zz,HC)
            for j in range(-d+2,d-1,5):
                xx=x+w*sign
                box(x,y-2,z+j,xx,y-2,z+j,C)
                put(xx,y-3,z+j,G);put(xx,y-4,z+j,HC)
        deck(x,y,z,w,d,True)
        hall(x,y,z,a,c,style,name,use,levels)
    # Airy room inside the trunk. Ten lamps of the ancient calendar ring the pool.
    x,y,z=241,96,94
    g.limb((x,y+4,z,15),(x,y+8,z,11),(x+1,y+17,z-1,6),n='air')
    cyl(x,y-1,z,15,D)
    for i in range(-15,16):
        for j in range(-15,16):
            r=math.hypot(i,j)
            if r<=15:
                put(x+i,y,z+j,BU if 6.5<r<7.5 else D if 11.5<r else S)
            if r<4.7:
                put(x+i,y-1,z+j,L if r<3 else 'warped_planks')
                put(x+i,y,z+j,'water' if r<4 else G)
    for k in range(10):
        t=2*pi*k/10; i=x+round(10*cos(t));j=z+round(10*sin(t))
        post(i,y+1,j,y+2,D);put(i,y+3,j,SH);put(i,y+4,j,slab('dark_oak'))
        v=y+6
        while v<y+26 and not get(i,v,j):v+=1
        post(i,y+10,j,v-1,CH);put(i,y+9,j,HC)
    for i in (-5,5):
        box(x+i-2,y+1,z-11,x+i+2,y+5,z-11,'bookshelf')
        put(x+i,y+6,z-11,'potted_bamboo')
    plaque(x,y+6,z-12,'十日所浴',5,0,1,6)
    post(x,y+6,z,y+21,CH)
    g.fruit(x,y+4,z,2)
    for j in range(10,40):
        w=3+int(1.7*cos(j*.36))
        box(x-w,y+1,z+j,x+w,y+7,z+j,'air')
        box(x-w,y,z+j,x+w,y,z+j,S)
        if j%6==0:
            for s in (-1,1):
                put(x+s*w,y+1,z+j,'lantern')
    _bridge([(241,96,130),(242,99,145),(230,113,161),(210,126,156),(200,137,135),(186,145,125),(177,147,130)])
    _bridge([(177,147,158),(177,147,167),(199,148,184),(225,151,195),(267,161,201),(294,174,190),(304,180,173)])
    _bridge([(304,180,139),(307,182,126),(321,191,99),(315,199,62),(287,210,34),(249,217,38),(214,222,58),(204,223,48)])

def fusang():
    g=_Grove(9719)
    _great_tree(g)
    _roost(g)
    _suns(g)
    _tree_shrines(g)


# The contours, road and river spring from one map. Coordinates here are local
# to the island, so the orchard may be moved without re-drawing individual paths.
_X,_Z=-372,445
_COURTS=[(-53,59,31,11,8,'见山茶寮','tea'),(63,60,40,13,9,'桃花酿','bar'),
         (-68,69,-31,12,9,'枕溪书屋','study'),(89,72,-30,8,7,'竹里','tea')]
_TRAILS=[
 [(-27,55,134),(-26,55,115),(-35,58,95),(-29,57,80),(-28,57,68)],
 [(-28,57,68),(-42,58,54),(-53,59,48),(-53,59,31),(-53,59,14),(-63,64,1),(-68,69,-13),(-68,69,-31)],
 [(-28,57,68),(-21,56,68),(-20,56,68)],
 [(17,56,68),(29,57,64),(47,58,63),(63,60,56),(63,60,40),(63,60,22),(73,63,8),(89,72,-13),(89,72,-30)],
 [(-68,69,-13),(-50,64,-10),(-37,59,-16),(-22,57,-27),(-17,56,-29)],
 [(16,56,-29),(30,59,-28),(46,61,-12),(61,62,9),(63,60,22)],
 [(89,72,-30),(89,72,-42),(69,78,-62),(56,85,-80),(39,91,-82),(24,97,-71),(9,105,-75),(-10,112,-80),(-24,116,-81)],
 [(-53,59,48),(-40,57,44),(-32,55,32)],
 [(29,57,64),(24,55,53),(29,55,40)]]

def _terrain(g):
    rng=g.rng; noise=g.noise
    mz,mx=-151,-209
    Z,X=np.mgrid[mz:181,mx:194]
    def field(w):
        h,j=X.shape
        a=noise.normal(size=(h//w+3,j//w+3))
        t,v=np.divmod(Z-mz,w);s,u=np.divmod(X-mx,w)
        u=u/w;v=v/w;u=u*u*(3-2*u);v=v*v*(3-2*v)
        return (1-u)*((1-v)*a[t,s]+v*a[t+1,s])+u*((1-v)*a[t,s+1]+v*a[t+1,s+1])
    def blur(t):
        r=np.clip(t,0.,1.)
        return r*r*(3-2*r)
    def hill(x,z,a,c):
        return np.exp(-((X-x)/a)**2-((Z-z)/c)**2)
    mask=np.hypot((X+8)/168,(Z-6)/130)+.055*field(46)+.031*field(20)+.009*field(7)
    edge=np.maximum(np.abs((X+8)/198),np.abs((Z-13)/159))
    coast=blur((mask-.87)/.32)+blur((edge-.79)/.19)
    valley=7+2*field(34)+1.25*field(18)+.8*field(6)+.37*field(3)
    rock=hill(-97,-47,58,45)+hill(104,-32,49,62)+.68*hill(122,80,34,43)+.79*hill(-99,65,42,45)
    ridge=rock*(20+8*field(20)+3*field(7)+1.4*field(4))
    hilltop=hill(-24,-90,55,35)
    H0=52+valley+ridge+(36+4*field(15)+2*field(5))*hilltop+25*blur((hilltop-.17)/.35)-86*coast
    H0-=70*blur((edge-.88)/.12)
    H0+=(116-H0)*blur((43-np.hypot(X+24,Z+94))/22)
    # Quieter water at the edges of the lake, a deep green boat channel down its centre.
    arc=2+8*np.sin(Z*.055)+4*np.sin(Z*.15+1)
    bank=np.maximum(abs(X-arc)-(7+2.1*field(17)+1.2*field(6)), -Z-57)
    pond=np.hypot(X-4,(Z-12)*.95)-30+1.15*field(7)
    stream=np.minimum(bank,pond)
    water=np.maximum(44.,50+1.15*stream+.43*field(4))
    H0=np.minimum(H0,water+(blur((stream-2)/8)*np.maximum(H0-49,0)))
    H0=np.maximum(-41,H0)
    dist=np.full(X.shape,1000.)
    target=np.zeros_like(dist)
    # The nearest point of the path supplies the road bed. This also adjusts
    # the banks of an adjoining path instead of piling independent terraces.
    lights=[]
    for path in _TRAILS:
        length=0
        for x,y,z,_ in _stroke([(*pt,1) for pt in path]):
            i,j=round(x)-mx,round(z)-mz
            sl=(slice(j-11,j+12),slice(i-11,i+12))
            d=np.hypot(X[sl]-x,Z[sl]-z)
            m=d<dist[sl];dist[sl][m]=d[m];target[sl][m]=y
            if length%24==14:lights.append((i,j))
            length+=1
    H0+=(target-H0)*blur((10-dist)/7)
    courts=np.full(X.shape,999.)
    for x,y,z,a,c,*_ in _COURTS:
        d=np.maximum(abs(X-x)-a,abs(Z-z)-c)
        H0+=(y-H0)*blur((14-d)/9)
        courts=np.minimum(courts,d)
    for x,z in [(-20,68),(17,68),(-17,-29),(16,-29)]:
        d=np.hypot(X-x,Z-z)
        H0+=(56-H0)*blur((7-d)/4)
        dist=np.minimum(dist,d)
    chess=np.hypot(X+45,Z-91)
    H0+=(58-H0)*blur((13-chess)/5)
    dist=np.minimum(dist,np.maximum(chess-6,0))
    H0=np.rint(H0).astype(int)
    # Alluvium at depth, exposed stone ribs on the slopes and thin moss soils.
    ids=np.zeros(X.shape,dtype='u2')
    ids[:]=block('grass_block')
    meadow=field(6)
    ids[meadow>.68]=block('moss_block')
    shore=(H0<=53)&(H0>=-35)
    ids[shore]=block('sand');ids[shore&(meadow>.38)]=block('gravel')
    ids[(H0<48)&(meadow<-.36)]=block('clay')
    slope=np.maximum(*[abs(a) for a in np.gradient(H0.astype(float))])
    ids[(slope>1.3)&(H0>53)]=block('mossy_cobblestone')
    ids[(slope>2.4)&(H0>53)]=block('andesite')
    road=(dist<=1.87+.31*field(3))&(H0>53)
    cobbles=list(map(block,['stone','stone','stone','andesite','polished_andesite','tuff','mossy_cobblestone']))
    ids[road]=noise.choice(cobbles,size=road.sum())
    beds=list(map(block,['stone','andesite','tuff','mossy_cobblestone','stone','andesite']))
    layers=field(7)*.67+field(14)
    soil=block('dirt')
    sl=(slice(mz+_Z+B,_Z+B+181),slice(mx+_X+B,_X+B+194))
    for y in range(-37,int(H0.max())+1):
        arr=A[y-Y0][sl]
        mat=beds[(y//4)%len(beds)]
        arr[H0>y]=mat
        if y>52:
            m=(H0>y)&(slope>.65)
            arr[m]=np.take(np.asarray(beds,dtype='u2'),np.floor((y+layers[m]*3.2)/4.6).astype(int)%len(beds))
        else:arr[(H0>y)&(layers>0)]=beds[(y//7+2)%len(beds)]
        arr[(H0>y)&(H0<=y+2)&(slope<1.3)]=soil
        arr[H0==y]=ids[H0==y]
    # Orchard patches vary in colour and density. Reserve the view across the lake.
    bloom=field(22)
    regions=noise.random(X.shape)
    orchard=(H0>=53)&(slope<1.4)&(dist>4.6)&(courts>8)&(np.hypot(X+24,Z+94)>20)
    orchard&=~((abs(Z-68)<8)&(abs(X)<24)|((abs(Z+29)<8)&(abs(X)<19)))
    orchard&=~((X>-40)&(X<36)&(Z>26)&(Z<44))
    orchard&=~((abs(X+4)<20)&(Z>31)&(Z<74))
    trees=np.argwhere(orchard&(regions<.033+.008*np.clip(bloom,-1,1)))
    for j,i in trees:
        if not orchard[j,i]:continue
        x,y,z=int(X[j,i]),int(H0[j,i]),int(Z[j,i])
        if abs(x-89)<26 and abs(z+30)<22:continue
        r=rng.randint(8,16)
        if bloom[j,i]>.9:r+=rng.randint(2,6)
        kind='pine' if y>78 and rng.random()<.29 else 'plum' if bloom[j,i]<-1 else 'red' if bloom[j,i]>1.5 else 'peach'
        tree(x+_X,y,z+_Z,kind,r)
        w=rng.randint(4,7)
        orchard[j-w:j+w+1,i-w:i+w+1]=False
    # A bank of slender bamboo surrounds the hermit's house.
    for _ in range(245):
        x=rng.randint(61,116);z=rng.randint(-54,-6)
        j,i=z-mz,x-mx
        if courts[j,i]<6 or dist[j,i]<3 or slope[j,i]>1:continue
        x+=_X;z+=_Z;y=int(H0[j,i])
        if y<53 or get(x,y+1,z):continue
        n=rng.randint(5,15)
        for k in range(1,n+1):
            put(x,y+k,z,'bamboo[age=1,leaves='+('large' if k>=n-1 else 'small' if k>=n-3 else 'none')+']')
    # Stone lamps, petals and delicate ground cover.
    for i,j in lights:
        for a,b in [(3,0),(0,-3),(-3,0),(0,3)]:
            u,v=i+a,j+b
            x,y,z=int(X[v,u])+_X,int(H0[v,u]),int(Z[v,u])+_Z
            if dist[v,u]<2.5 or y<53 or courts[v,u]<4 or get(x,y+1,z):continue
            put(x,y+1,z,'mossy_cobblestone_wall')
            put(x,y+2,z,'lantern')
            break
    flowers=['pink_petals[flower_amount='+str(n)+',facing='+s+']' for n in (1,2,3,4) for s in ('south','north','east','west')]
    seeds=np.argwhere((noise.random(X.shape)<.16+.14*field(6))&(H0>=53)&(slope<1.2)&(dist>2.3)&(courts>2))
    for j,i in seeds:
        x,y,z=int(X[j,i])+_X,int(H0[j,i])+1,int(Z[j,i])+_Z
        if get(x,y,z) or ids[j,i] not in (block('grass_block'),block('moss_block')):continue
        n=rng.choice(flowers if rng.random()<.62 else ['fern','short_grass','short_grass','azalea','lily_of_the_valley',
                         'white_tulip','pink_tulip','flowering_azalea','firefly_bush'])
        put(x,y,z,n)
    for j,i in np.argwhere(road):
        x,y,z=int(X[j,i])+_X,int(H0[j,i]),int(Z[j,i])+_Z
        post(x,y+1,z,y+3,'air')
    return H0

def _mother_tree(g):
    x,y,z=_X-24,116,_Z-94
    rng=g.rng;u=rng.uniform
    g.limb((x,y-4,z,10),(x+3,y+10,z-2,8),(x-3,y+23,z+3,7),
           (x-2,y+36,z+2,5),(x+6,y+51,z-5,3),(x+10,y+59,z-6,1))
    for k in range(12):
        a=k*pi/6
        g.limb((x+2,y+u(7,14),z-1,3.3),(x+9*cos(a),y+2,z+9*sin(a),2.6),
               (x+17*cos(a-.23),y-2,z+17*sin(a-.23),1.3))
    for k in range(13):
        a=k*2.4;v=k/12;h=y+u(13,20)+v*29
        d0=u(36,54)*(1-.62*v)
        def at(w,b,n):return x+cos(a+b)*w*d0,h+n,z+sin(a+b)*w*d0
        p=at(.58,-.2,4);q=at(1,0,u(7,18))
        g.limb((x-1,h,z,4.5),(*at(.27,.2,5),4),(*p,3),(*at(.82,.1,8),2.2),(*q,1))
        g.twig(p,q,2.7,.62)
    g.crown()
    # Cream-coloured base, rosy tip and a narrow stem. Each fruit hangs
    # underneath an existing spray, so no fruit is buried in the canopy.
    taken=[]
    for i,j,k,h in g.hangers:
        if abs(k-z)>53 or abs(i-x)>63 or rng.random()>.24:continue
        while j>135 and get(i,j,k):j-=1
        if j<=135 or not get(i,j+1,k):continue
        if any((i-a)**2+(k-b)**2<112 for a,b in taken):continue
        if any(get(i+a,j-t,k+b) for a,b in ((0,0),(2,0),(-2,0),(0,2),(0,-2)) for t in range(2,12)):continue
        taken.append((i,k))
        post(i,j,k,j-3,'dark_oak_fence');v=j-6
        for a,b,c in _ball(2.29):
            put(i+a,v+b,k+c,'pink_wool' if b>0 else 'white_terracotta' if b>=0 else 'pearlescent_froglight')
        put(i,v+3,k,'pink_concrete')
        for a in (-1,1):put(i+a,v+3,k,'azalea_leaves')
        if len(taken)>=25:break

def _stone_bridge(left,right,z):
    middle=(left+right)/2;w=(right-left)/2
    z+=_Z
    for u in range(left,right+1):
        x=u+_X
        d=abs(u-middle)/w
        y=56+round(4*(1-d*d))
        box(x,y+1,z-3,x,y+6,z+3,'air')
        bottom=round(45+12.8*math.sqrt(max(0,1-(d*1.1)**2)))
        for j in range(-3,4):
            post(x,bottom,z+j,y-1,'stone_bricks')
            put(x,bottom,z+j,'mossy_stone_bricks' if (j+u)%3 else 'tuff_bricks')
            put(x,y,z+j,'smooth_stone' if abs(j)<2 else 'polished_andesite')
            if abs(j)==3:
                if ((u-left)%7==0 and d>.33) or u==right:
                    put(x,y+1,z+j,'chiseled_stone_bricks')
                    put(x,y+2,z+j,'lantern')
                else:put(x,y+1,z+j,link('spruce_fence',1,0))

def _village(g):
    from palace import hall,deck,tea
    for x,y,z,a,c,title,use in _COURTS:
        x+=_X;z+=_Z
        box(x-a-5,y+1,z-c-5,x+a+5,y+30,z+c+5,'air')
        fill(x,y-1,z,a+3,c+3,'stone_bricks')
        fill(x,y,z,a+3,c+3,'spruce_planks')
        hall(x,y,z,a,c,'peach',title,use)
        for s in (-1,1):
            box(x+a*s,y+1,z+c+4,x+4*s,y+1,z+c+4,link('bamboo_fence',1,0))
            post(x+3*s,y+1,z+c+4,y+4,'stripped_spruce_log')
            put(x+3*s,y+3,z+c+5,'lantern[hanging=true]')
            put(x+3*s,y+4,z+c+5,'spruce_slab')
            put(x+(a+1)*s,y+1,z+c+2,'potted_flowering_azalea_bush')
        box(x-4,y+4,z+c+4,x+4,y+4,z+c+4,D)
        box(x-4,y+5,z+c+3,x+4,y+5,z+c+5,'deepslate_tile_slab')
    for l,r,z in [(-20,17,68),(-17,16,-29)]:_stone_bridge(l,r,z)
    x,y,z=_X+13,55,_Z+12
    box(x-15,y+1,z-14,x+15,y+28,z+14,'air')
    deck(x,y,z,14,12,True)
    hall(x,y,z,9,7,'peach','落英琴台','music')
    for i in (-13,-8,0,8,13):
        for j in (-11,-6,6,11):post(x+i,42,z+j,y-2,'spruce_log')
    # The timber walkway turns twice on the way out into the lake.
    for a,b,c,d in [(-32,32,29,32),(13,24,13,32),(29,32,29,40)]:
        for i,_,k in span(a+_X,y,b+_Z,c+_X,y,d+_Z):
            box(i-2,y+1,k-2,i+2,y+5,k+2,'air')
            fill(i,y-1,k,2,2,D);fill(i,y,k,2,2,S)
    for a in range(-29,31,7):
        for b in (30,34):
            if 9<a<17 or a>26:continue
            i,k=a+_X,b+_Z
            post(i,41,k,56,'spruce_log')
            put(i,57,k,'lantern')
    # Shore pavilion and an unfinished game under a tree.
    x,y,z=_X-45,58,_Z+91
    fill(x,y,z,5,4,'polished_andesite')
    box(x-5,y+1,z-4,x+5,y+5,z+4,'air')
    tree(x-6,y,z-1,'peach',17)
    tea(x,y,z,'peach','chess')
    for a in (-4,4):
        put(x+a,y+1,z+3,'stone_brick_wall')
        put(x+a,y+2,z+3,'lantern')
    # Arrival dock.
    x,z=_X-27,_Z+134
    box(x-3,54,z-1,x+3,54,z+19,D)
    box(x-3,55,z-1,x+3,55,z+19,S)
    box(x-3,56,z-1,x+3,60,z+19,'air')
    for k in (2,10,18):
        for a in (-3,3):
            post(x+a,-35,z+k,56,'spruce_log')
            put(x+a,57,z+k,'lantern')
    for s in (-1,1):post(x+s*3,55,z+1,62,'stripped_dark_oak_log')
    box(x-5,62,z+1,x+5,62,z+1,D)
    box(x-6,63,z,x+6,63,z+2,'deepslate_tile_slab')
    plaque(x,61,z+2,'桃源津',4,0,1,4.5)

def _spring(g):
    # The spring is cut into the actual rock lip. Its channel empties
    # into a deep pool before turning south towards the sea.
    rng=g.rng
    x,y,z=_X,103,_Z-61
    for a in range(-8,9):
        h=round(1.7*cos(a*.46))
        for j in range(-9+h,2+h):
            box(x+a,y,z+j,x+a,y+18,z+j,'air')
            put(x+a,y-1,z+j,'mossy_cobblestone')
            if abs(a)<6 and j>=-7+h:put(x+a,y,z+j,'water')
        end=81+round(2*cos(a*.42)) if a<0 else 72+round(2*sin(a*.64))
        length=8 if a<0 else 10
        for j in range(-8+h,length+h):
            post(x+a,end-14,z+j,end-1,'mossy_cobblestone' if a%3 else 'tuff')
            if j<1+h:post(x+a,end-1,z+j,y-1,'andesite')
            if abs(a)<6 and j>h:put(x+a,end,z+j,'water')
            if abs(a)>=6 and j>h:put(x+a,end,z+j,'moss_block')
        if abs(a)>5:continue
        for j in range(h+1,h+3):
            post(x+a,end,z+j,y,'water[level=8]')
        for j in range(h+length-1,h+length+1):
            post(x+a,52,z+j,end,'water[level=8]')
        for j in range(h+length+1,h+length+6):
            post(x+a,53,z+j,end-3,'air')
            if rng.random()<.48:put(x+a,53,z+j,'white_stained_glass')
    for _ in range(150):
        i=rng.randrange(-22,33)+_X;k=rng.randrange(-12,39)+_Z
        if get(i,52,k)!=WATER or get(i,53,k) or (abs(i-_X)<8 and k>_Z+25):continue
        if not get(i,54,k):put(i,53,k,'lily_pad')
    for u,w in [(-15,17),(-10,7),(-15,24),(-4,18),(26,-4),(31,20)]:
        i,k=u+_X,w+_Z
        for j,h in dirs:
            put(i+j,53,k+h,'pink_wool_slab')
            put(i+2*j,53,k+2*h,'lily_pad')
        put(i,53,k,'pearlescent_froglight')

def peach():
    g=_Grove(11,True)
    _terrain(g)
    _mother_tree(g)
    _cliff(g)
    _spring(g)
    _village(g)
    _gallery(g)

def _cliff(g):
    rng=random.Random(772)
    # Weathered buttresses, ankle-deep moss, and pines clinging to the outer ledges.
    for i,y,j,r,h in [(-45,80,-50,7,21),(-31,97,-54,8,33),(-20,73,-40,5,14),(-14,83,-53,5,24),
                      (-11,99,-60,5,27),(-8,76,-50,4,19),(13,97,-63,6,37),(21,84,-59,8,27),
                      (30,71,-56,9,19),(9,68,-45,5,17),(33,90,-67,5,23),(-39,87,-51,4,12)]:
        x,z=i+_X,j+_Z
        g.limb((x+1,y-h,z-5,r+1),(x,y-h*.5,z-2,r+.7),(x-2,y-r,z,r),n='tuff')
        g.limb((x+1,y-h,z,r-1),(x+1,y-r,z+1,r-1),(x-2,y-3,z+2,3.2),n='mossy_cobblestone')
        terrain=[]
        for xx in range(x-r-3,x+r+3):
            for zz in range(z-3,z+r+4):
                for k in range(y+3,y-9,-1):
                    if states[get(xx,k,zz)][0] not in ('andesite','tuff','mossy_cobblestone','stone'):continue
                    if get(xx,k+1,zz):break
                    put(xx,k,zz,'moss_block')
                    terrain.append((xx,k,zz))
                    if rng.random()<.25:put(xx,k+1,zz,rng.choice(['azalea','flowering_azalea','fern']))
                    if rng.random()<.24 and not get(xx,k,zz+1):
                        b=rng.choice(['azalea_leaves','flowering_azalea_leaves','jungle_leaves'])
                        for d0 in range(rng.randrange(3,10)):
                            if get(xx,k-d0,zz+1):break
                            put(xx,k-d0,zz+1,b)
                    break
        if terrain:
            xx,k,zz=max(terrain,key=lambda pt:pt[1]+.22*pt[2])
            tree(xx,k,zz,rng.choice(['pine','plum','pine']),rng.randint(7,13))

def _gallery(g):
    from palace import eaves
    rng=random.Random(8315)
    # A low colonnade frames the orchard without hiding the waterfall.
    x,z=_X-21,_Z+32
    box(x-13,59,z-4,x+13,69,z+4,'air')
    for s in (-1,1):
        for a in (-10,-5,0,5,10):
            xx,zz=x+a,z+2*s
            post(xx,43,zz,61,'stripped_spruce_log')
            put(xx,55,zz,D);put(xx,56,zz,'stone_bricks')
            put(xx,60,zz,'waxed_exposed_cut_copper')
            box(xx-1,61,zz+s,xx+1,61,zz+s,S)
            put(xx,59,zz+s,HC)
        box(x-11,61,z+2*s,x+11,61,z+2*s,D)
    eaves(x,62,z,12,4,'peach')
    # Small promontories and waterside thickets soften the cut of the river.
    for q in range(54):
        t=rng.uniform(0,pi*2)
        a,b=round(4+31*cos(t)),round(12+33*sin(t))
        if abs(a)<12 or abs(b-32)<6 or abs(a-13)<16 and b>=-5:continue
        xx,zz=a+_X,b+_Z
        hgt=rng.randint(52,55);r=rng.randint(1,3)
        for dx,dy,dz in _ball(r+.28):
            i,j,k=xx+dx,hgt+dy,zz+dz
            if get(i,j,k) in (0,WATER):
                put(i,j,k,'moss_block' if dy>0 else rng.choice(['tuff','stone','mossy_cobblestone']))
        post(xx,45,zz,hgt,'tuff')
        if not get(xx,hgt+r+1,zz) and get(xx,hgt+r,zz)==block('moss_block'):
            put(xx,hgt+r+1,zz,rng.choice(['firefly_bush','flowering_azalea','fern']))
