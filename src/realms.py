"""Smaller kingdoms and the roads between them, in painting order."""
from heart import *
from tides import crane
rgen=random.Random(927303)
isles=[
 (-178,137,185,34,52),(-226,163,111,41,74),(-276,188,17,44,71),(-257,228,-68,32,61),
 (-145,183,64,21,46),(-307,142,154,43,69),(-369,168,57,29,51),(-366,205,-54,31,65),
 (-395,111,211,17,41),(-381,226,123,21,44),(-290,252,91,24,54),(-182,210,-30,26,61),
 (-211,112,228,14,27),(-158,226,150,12,33),(-331,98,221,16,39),(-233,201,208,15,43)]
for i in range(27):
    x,z=rgen.randint(-423,-127),rgen.randint(-113,243)
    h=rgen.randint(99,253)
    if all(abs(x-a)+abs(h-b)+abs(z-c)>62 for a,b,c,*_ in isles):isles.append((x,h,z,rgen.randint(6,17),rgen.randint(18,44)))
crags=[(-605,31,201,34),(-647,102,159,34),(-554,146,172,28),(-493,150,165,24),(-665,-62,189,30),
 (-578,-82,221,35),(-505,1,137,38),(-597,209,179,30),(-660,252,113,35),(-690,4,105,20)]
swordpeaks=[(-459,-219,178,48),(-337,-237,155,49),(-389,-317,209,39),(-416,-151,111,28),
 (-535,-258,225,33),(-453,-344,184,28),(-529,-174,163,24),(-279,-332,199,40),(-256,-201,137,38)]
def highlands():
    for i,(x,y,z,r,depth) in enumerate(isles):
        rock(x,z,y,r,round(.93*r),base=max(59,y-depth),lean=(rgen.randint(-9,9),rgen.randint(-8,8)))
        for k in range(3 if r>20 else 1):
            t=rgen.random()*2*pi;rx=x+round(r*.59*cos(t));rz=z+round(r*.59*sin(t))
            rock(rx,rz,y-rgen.randrange(3,9),max(5,r//2),max(5,r//3),base=max(54,y-round(depth*rgen.uniform(.7,1.31))))
    for x,z,y,r in crags:
        rock(x,z,y,r,r+7,lean=(rgen.randrange(-11,9),rgen.randrange(-10,13)))
        for k in range(3):
            rock(x+rgen.randint(-r,r),z+rgen.randint(-r,r),y-rgen.randint(17,66),r//2,round(r*.6))
    for x,z,y,r in swordpeaks:
        rock(x,z,y,r,round(1.21*r),sharp=True,lean=(rgen.randint(-17,16),rgen.randint(-21,15)))
        for k in range(3):
            rock(x+rgen.randint(-r,r),z+rgen.randint(-r,r),y-rgen.randint(14,53),r//2,r//2,sharp=True)
    # fracture: twin summits separated by a fissure in the sword's plane
    for s in [-1,1]:
        rock(-401+s*31,-238,159+s*14,42,49,lean=(-s*14,-6))
    for y in range(54,183):
        x=-406+(y-68)//5
        box(x-6,y,-280,x+6,y,-195,'air')
    rock(602,5,135,123,122,base=67,ice=True)
    for k in range(13):
        t=k*2*pi/13;x=round(601+108*cos(t));z=round(5+99*sin(t))
        if z>50 and abs(x-602)<80:continue
        rock(x,z,rgen.randint(164,240),rgen.randint(19,34),28,ice=True,sharp=True)
    # The grotto's inner roof will be carved after all its outer ridges have merged.
    rock(-25,559,181,143,145,lean=(6,23))
    for t in range(11):
        x=round(-25+74*cos(t*2*pi/11));z=round(558+71*sin(t*2*pi/11))
        rock(x,z,rgen.randint(125,202),52,56)
    for x,z,h,r in [(0,-365,264,75),(-69,-380,275,43),(69,-380,275,43),(0,-433,271,55),
       (-16,-183,190,28),(-63,-260,218,19),(93,-293,215,33),(143,-414,228,27),(-118,-342,240,23),
       (-62,-476,253,20),(52,-494,221,32),(99,-548,204,15),(-5,-529,226,14)]:
        rock(x,z,h,r,round(r*.98),base=h-int(r*1.25)-15,lean=(9,7))
    print('Fangzhang islands',len(isles))
def bridge(p,q,mode='jade',w=2,sag=3):
    x,y,z=p;X,Y,Z=q
    count=max(abs(X-x),abs(Z-z));u,v=(1,0) if abs(Z-z)>=abs(X-x) else (0,1)
    wood=mode=='wood'
    for n0 in range(count+1):
        t=n0/count;xx=round(x+(X-x)*t);zz=round(z+(Z-z)*t)
        yy=round(y+(Y-y)*t-sag*sin(t*pi))
        for k in range(-w,w+1):
            i=xx+u*k;j=zz+v*k
            post(i,yy+1,j,yy+4,'air')
            put(i,yy-1,j,D if wood else T if abs(k)==w else J)
            put(i,yy,j,S if wood else SEA if not n0%10 and not k else HJ if abs(k)==w else Q)
            if abs(k)==w:
                if n0%7==0:
                    post(i,yy+1,j,yy+2,M if wood else QP);put(i,yy+3,j,'lantern' if wood else L)
                    put(i,yy-2,j,CH);put(i,yy-3,j,HC)
                else:put(i,yy+1,j,link('spruce_fence' if wood else 'pale_oak_fence',v,u))
def waterfall_realm():
    for i,(x,y,z,r,d0) in enumerate(isles):
        roots(x,z,r,max(53,y-d0-20),y,r*2)
        pinewood(x,z,r,r,r*2,('gold','pine','pine','peach'),(6,15),max(53,y-11),y+1)
        if i in (1,2,4,6,7,8,9,11,12,15) or (r<13 and i%3==1):
            falls(x-round(r*.28),y-4,z+round(.79*r),max(1,r//9))
        if i in (0,1,2,3,5,7,10):
            a=12 if i==1 else 9
            altarbase(x,y,z,a+3,10)
            deck(x,y,z,a+3,10,i%2==0)
            hall(x,y,z,a,7,['jade','sky','jade','lotus','jade','peach','jade','ink','lotus','jade','fire'][i],
                 {0:'浮槎',1:'方 丈',2:'问瀑',3:'九天',5:'牧云',7:'悬圃',10:'霞举'}[i],
                 'gate' if i<4 else 'music',2 if i in (1,3) else 1)
    for k in range(3):
        x,y,z,*_=isles[k];X,Y,Z,*_=isles[k+1]
        bridge((x,y,z-10),(X,Y,Z+10),'wood' if k==1 else 'jade')
    bridge((-238,163,117),(-298,142,151),'wood',2,6)
    # A river of glass and water flows high across the bay, turns and spills.
    for k in range(212):
        x=-394+k;z=round(5+20*sin(k*.027)+k*.16)
        y=172
        w=round(5+2*sin(k*.12))
        for j in range(-w-1,w+2):
            p=abs(j)
            put(x,y-2,z+j,'cyan_stained_glass' if p%3 else 'light_blue_stained_glass')
            if p<=w:
                box(x,y-1,z+j,x,y,z+j,'water')
            else:
                post(x,y-1,z+j,y,rgen.choice(['calcite','moss_block',BQ,'prismarine']))
                if not k%16:put(x,y+1,z+j,SEA)
    for x in [-389,-192]:
        falls(x,172,round(5+20*sin((x+394)*.027)+(x+394)*.16),5)
    # Hollow one underside into a hanging, crystal-lined grotto.
    oval(-307,117,163,14,10,20,'air')
    fill(-307,109,164,8,10,'polished_tuff')
    for k in range(36):
        x=rgen.randint(-318,-296);z=rgen.randint(154,172)
        h=126-rgen.randint(0,4)
        post(x,h,z,127,'amethyst_block');put(x,h-1,z,SIL)
    tea(-307,109,164,use='chess')
def cloudhome():
    pinewood(-598,61,118,182,2400,('pine',),(9,23))
    altarbase(-605,200,31,10,9);deck(-605,200,31,10,9,True)
    hall(-605,200,31,7,6,'ink','忘机','chess')
    for x,z,y,r in crags[1:]:
        for k in range(2):
            h=y+rgen.randint(4,27)
            crane(x+15*(-1)**k,h,z+28*k,rgen.randint(0,360),rgen.uniform(.72,1.4),rgen.choice(['rise','fly','glide','low']))
    for args in [(-620,197,78,-91,1.22,'glide'),(-581,209,76,-110,.95,'rise'),(-556,190,93,-67,.76,'low'),
                 (-631,164,60,56,1.22,'fly'),(-534,122,-27,34,1.3,'rise')]:crane(*args)
    for x,z,y,r in (crags[1],crags[5],crags[7]):
        altarbase(x,y,z,5,5,7,'moss_block');crane(x,y+1,z,35,1.1,'preen' if z<0 else 'stand')
    # Two mountain roots hold a nineteen-line goban. Recessed inlays and round stones.
    x,z,y=-524,151,164
    box(x-30,y+1,z-30,x+30,y+14,z+30,'air')
    fill(x,y-2,z,30,30,D);fill(x,y-1,z,29,29,BU)
    for a in range(-30,31):
        for c in range(-30,31):
            put(x+a,y,z+c,G if max(abs(a),abs(c))==30 else D if a%3==0 or c%3==0 else 'stripped_birch_wood')
    for i in range(-9,10):
        for j in range(-9,10):
            u=rgen.random()
            if u<.46 and (abs(i)>3 or abs(j)>3) and abs(i)<9 and abs(j)<9:
                cyl(x+3*i,y+1,z+3*j,1,K if sin(i*.9+j*.54)+rgen.uniform(-1,1)>0 else Q)
    for s in [-1,1]:
        for t in [-1,1]:
            post(x+30*s,y-5,z+t*30,y-1,CH);put(x+30*s,y-6,z+t*30,L)
def moonworld():
    x=602;z=5
    for i in range(-90,91):
        for j in range(-86,87):
            r=math.hypot(i,j)
            if r>80+4*sin(i/11)+3*cos(j/7):continue
            post(x+i,129,z+j,132,'packed_ice')
            post(x+i,133,z+j,135,'water' if r<72 else 'blue_ice')
            post(x+i,136,z+j,183,'air')
            if (i*i+j*j)%367==0:put(x+i,132,z+j,SEA)
    for s in [-1,1]:
        for i in range(1,16):
            xx=602+s*rgen.randint(73,98);zz=rgen.randint(-72,85)
            h0=rgen.randint(9,21)
            bed=np.nonzero(A[150:277,zz+B,xx+B])[0]
            if bed.size:tree(xx,int(bed[-1])+86,zz,'moon',h0)
    altarbase(x,139,z-29,29,21,10,'packed_ice')
    deck(x,139,z-29,29,21);hall(x,139,z-29,21,14,'moon','广 寒 宫','altar',2)
    bridge((x,139,84),(x,139,-3),'jade',3,0)
    for a,b1 in [(554,7),(546,-4),(558,21)]:
        oval(a,135,b1,10,4,10,'calcite')
        tree(a,138,b1,'moon',32)
    # The osmanthus rises from an old forked silver trunk.
    for k in range(59):
        i=round(553+6*sin(k*.083));j=round(9+4*sin(k*.15))
        r=max(2,7-k//10);cyl(i,137+k,j,r,'pale_oak_wood')
        if k>=29 and k%3==1:
            t=k*2.14;xx=i+round(cos(t)*(68-k));zz=j+round(sin(t)*(68-k))
            for u,v,w in span(i,137+k,j,xx,143+k,zz):cyl(u,v,w,2,'pale_oak_wood',1)
            tree(xx,143+k,zz,'moon',20)
            for i0 in range(25):put(xx+rgen.randint(-6,6),152+k+rgen.randint(-3,4),zz+rgen.randint(-5,5),rgen.choice(['yellow_poplar_leaves',SIL]))
    # Crescent cut by an offset circle. Place it to the right of the roofline.
    for i in range(-39,40):
        for k in range(-39,40):
            d0=math.hypot(i,k)
            if d0<39 and math.hypot(i-13,k-9)>34:
                post0=round(2+2*sin(d0/39*pi))
                box(645+i,221+k,-41-post0,645+i,221+k,-41+post0,SIL if d0>37 else Q)
    for s in [-1,1]:
        falls(x+s*63,151,-57,3,136)
    # Jade hare seated above the lake, with forepaws resting on the mortar.
    xx=635;zz=36
    cyl(xx,135,zz,14,'calcite',2)
    for u,h,j,a,b1,c in [(0,146,0,7,10,8),(-2,157,3,6,6,6),(4,141,0,5,4,7), (6,145,-6,3,3,3)]:
        oval(xx+u,h,zz+j,a,b1,c,'snow_block')
    for s in [-1,1]:
        oval(xx-2+3*s,166,zz+2,2,9,2,Q);oval(xx-2+3*s,167,zz+4,1,6,1,'pink_wool')
        oval(xx-2+3*s,158,zz+8,1,1,1,'red_nether_bricks');put(xx-2+3*s,159,zz+9,SIL)
        oval(xx-2+4*s,146,zz+7,2,4,4,Q)
    put(xx-2,156,zz+10,'pink_concrete')
    for k in range(7):cyl(xx-2,138+k,zz+12,3+k//4,'polished_diorite')
    cyl(xx-2,144,zz+12,2,SIL)
    for j in range(16):
        t=pi*j/15
        u=round(602+67*cos(t));w=round(36+67*sin(t))
        cyl(u,136,w,3,Q);put(u,137,w,SEA)


def blade(x,y,z,h,lean):
    # A broad bronze jian seen edge-on from the passes, with double cutting
    # edges, a line of light in the median ridge and seal-script inlays.
    a=max(1,round(h*.052))
    scale=h/215
    for k in range(h):
        t=k/h;xx=x+round(lean*t)
        if t<.75:
            w=max(1,round(a*min(1,t*5)*(.97+.08*sin(4*t))))
            for i in range(-w,w+1):
                r=abs(i)
                depth=round(w*.32*(1-r/(w+1)))
                mat=Q if r==w else 'iron_block' if r>w*.75 else AQL if r>=w*.59 else 'waxed_weathered_copper' if r>=w*.29 else T
                box(xx+i,y+k,z-depth,xx+i,y+k,z+depth,mat)
                if a>4:
                    m=k%16
                    if r==0 or r==6 or (r==abs(6-m) and m<12) or (r==3 and 6<m<14):
                        for s in (-1,1):put(xx+i,y+k,z+s*depth,SEA if r==0 and m in (0,8) else G)
        elif t<.81:
            w=round(a*(1.34+1.08*sin((t-.75)*pi/.06)))
            fill(xx,y+k,z,max(2,w),max(1,a//2),G if k%4==1 else DK)
        else:
            w=max(1,round(a*(.43 if t<.97 else .78)))
            cyl(xx,y+k,z,w,'waxed_cut_copper' if k%5 in (0,1) or t>.97 else DK)
    if h>100:
        xx=x+round(lean*.78);yy=y+round(h*.78)
        for s in [-1,1]:
            for k in range(20):
                u=xx+s*(16+k)
                v=yy-4+round(.04*(k-5)**2)
                oval(u,v,z,3,6-k//4,3,T)
                put(u,v+6-k//4,z,G)
                put(u,v-6+k//4,z,G)
            oval(xx,yy,z+s*6,7,7,3,G)
            oval(xx,yy,z+s*8,5,5,2,T)
            oval(xx,yy,z+s*10,3,3,1,SEA)
        oval(x+lean,y+h,z,6,6,6,G);oval(x+lean,y+h,z+4,4,4,4,SEA)
        for s in [-1,1]:
            for k in range(55):
                u=x+lean+round(1.7*k);v=y+h-2-round(.51*k+6*sin(k*.19))
                box(u,v,z+3*s,u+1,v+max(1,5-k//14),z+3*s+1,M if s==1 else R)
def kunlun():
    from tides import _chain
    pinewood(-416,-245,165,122,1580,('pine','red','pine'),(7,15))
    for i,(x,z,y,r) in enumerate(swordpeaks):
        if i in (0,2,3,6,7):
            altarbase(x,y,z,16,13,11)
            deck(x,y,z,16,13)
            if i!=3:hall(x,y,z,12,9,'ink' if i!=7 else 'fire',{0:'藏剑阁',2:'昆 仑',6:'炼锋',7:'论剑峰'}[i],'study' if not i else 'altar',2 if i in (0,2) else 1)
        else:blade(x,y-12,z,39+i*2,i*2-4)
        for _ in range(6):
            xx=x+rgen.randint(-r,r);zz=z+rgen.randint(-r,r)
            if abs(xx-x)<19 and abs(zz-z)<15:continue
            col=A[117:255-Y0,zz+B,xx+B].nonzero()[0]
            elev=52 if not col.size else 53+int(col[-1])
            blade(xx,elev-4,zz,rgen.randint(12,39),rgen.randint(-8,8))
    for k in range(34):
        t=pi*k/17
        blade(-394+round(120*cos(t)),rgen.randrange(35,86),-246+round(107*sin(t)),rgen.randint(14,41),round(cos(t)*9))
    for s in [-1,1]:
        for k in range(-5,6):
            blade(-416+k*2,111,-151+s*9,9,0)
        cyl(-416+s*12,112,-151,2,'polished_blackstone_bricks',1)
        cyl(-416+s*12,114,-151,1,SH);put(-416+s*12,115,-151,'waxed_copper_grate')
    bridge((-427,111,-159),(-524,163,-165),'wood',2,5)
    for end in [(-459,180,-204),(-337,151,-237),(-389,208,-302),(-535,216,-260),(-275,196,-319)]:
        _chain((-367,239,-235),end,28)
    blade(-406,61,-235,222,47)
def cavern():
    x=-25;z=559
    pinewood(x,z,126,125,1300,('pine','pine','gold'),(6,16))
    # Noncircular chambers and a narrow winding passage in the south.
    oval(x,94,z,91,47,81,'air')
    oval(x-31,104,z-9,52,48,56,'air')
    oval(x+56,84,z+6,37,27,44,'air')
    for k in range(151,66,-1):
        i=x+round(4*sin(k*.1))
        box(i-1,64,z+k,i+1,68,z+k,'air')
        box(i-2,63,z+k,i+2,63,z+k,'mossy_stone_bricks')
        if k%8==0:put(i+1,64,z+k,'lantern')
        if k>119:box(i-1,49,z+k,i+1,62,z+k,'tuff')
    # Close the floor of the ellipsoid, then cut a meandering bed into it.
    for i in range(-95,96):
        for j in range(-83,84):
            r=math.hypot(i/91,j/82)
            if r>1.02:continue
            w=abs(i-17*sin(j*.069)-11)
            y=63+round(1.5*sin(i/5)*sin(j/9)+6*r*r)
            if w<10:y=58
            if j>55 and abs(i)<9:y=63
            xx=x+i;zz=z+j
            post(xx,43,zz,y-1,'tuff')
            put(xx,y,zz,'moss_block' if w>=10 else 'prismarine')
            if y==58:post(xx,59,zz,62,'water')
            if abs(i)<9 and j>55:post(xx,64,zz,71,'air')
            if w>11 and r<.88 and not get(xx,y+1,zz):
                f0=rgen.random()
                if abs(i)<14 and 10<j<64:continue
                if f0<.004:
                    h=rgen.randint(4,14);t='shroomlight' if i%2 else SIL
                    post(xx,y+1,zz,y+h,'mushroom_stem')
                    rad=max(2,h//2)
                    for k in range(3):
                        cyl(xx,y+h+k,zz,rad-k,t if k==0 else 'red_mushroom_block' if i%2 else 'warped_wart_block')
                elif f0<.0085:tree(xx,y,zz,'moon' if i%3 else 'pine',rgen.randint(7,16))
                elif f0<.105:put(xx,y+1,zz,rgen.choice(['azalea','flowering_azalea','fern','firefly_bush']))
    for a,b1,y,name,use in [(-43,-36,69,'藏真','study'),(48,7,68,'丹室','altar'),(-38,31,68,'灵泉','tea')]:
        altarbase(x+a,y,z+b1,13,10,11,'mossy_cobblestone')
        hall(x+a,y,z+b1,11,8,'ink',name,use)
    for k in range(330):
        i=rgen.randint(-76,80);j=rgen.randint(-65,64)
        col=A[111-Y0:192-Y0,z+j+B,x+i+B]
        nz=np.flatnonzero(col)
        if not nz.size:continue
        y=111+int(nz[0])
        n=rgen.randint(6,33)
        if k%5==0:
            for u in range(n):
                cyl(x+i,y-u,z+j,round(3*(1-u/n)),'amethyst_block' if u<n-3 else SIL)
        else:
            post(x+i,y-n,z+j,y-1,'cave_vines_plant[berries=true]')
            put(x+i,y-n,z+j,'cave_vines[berries=true]')
    for y in range(103,226):
        cyl(x-11+round(4*sin(y/15)),y,z-4,13+round(3*sin(y*.11)),'air')
    for s in [-1,1]:
        falls(x+s*14,136,z-22,2,63)
    cyl(x-11,63,z-4,9,'moss_block',2)
    tree(x-11,65,z-4,'gold',31)
    bridge((x,63,z+68),(x,67,z+31),'wood',2,1)
    bridge((x-38,67,z+31),(x+48,67,z+25),'jade',2,-3)
    bridge((x-38,67,z+31),(x-38,69,z-25),'wood',2,1)
    for i in range(-2,3):box(x+i,64,z+69,x+i,67,z+82,'air')
    label(x+.5,67,z+81,'别 有 天',4,0)
def firmament():
    # White stair spans the gap from the rear terrace to the sidereal court.
    x=0
    for z in range(-78,-324,-1):
        t=(-78-z)/246
        h=round(231+33*t-49*sin(pi*t))
        w=4 if t<.91 else 7
        box(-w,h-1,z,w,h,z,J);box(-w,h,z,w,h,z,Q)
        box(-w,h+1,z,w,h+10,z,'air')
        for s in [-1,1]:
            put(s*w,h,z,SEA if z%7==0 else BQ)
            if z%37==0:
                post(s*(w+2),h-9,z,h+16,QP)
                for k in (-10,-5,8,17):fill(s*(w+2),h+k,z,1,1,G if k%2 else T)
                post(s*(w+2),h+18,z,h+22,SEA)
            if z%6==0:
                xx=s*rgen.randint(w+4,w+17)
                oval(xx,h+rgen.randint(-8,8),z,1,1,1,rgen.choice([Q,SIL,SEA]))
    for s in [-1,1]:
        altarbase(69*s,275,-380,29,19,11,'calcite')
        deck(69*s,275,-380,29,19)
        hall(69*s,275,-380,22,14,'sky','玉 衡' if s>0 else '天 枢','altar',2)
        bridge((s*27,264,-352),(s*69,275,-361),'jade',3,-2)
    # Sunken black-and-white taiji inlay and eight trigrams.
    cyl(0,265,-365,42,'air',51);cyl(0,258,-365,42,'calcite',5);cyl(0,264,-365,42,Q)
    for i in range(-42,43):
        for j in range(-42,43):
            r=math.hypot(i,j);a=math.atan2(j,i)
            if r>=42:continue
            n=Q
            if r<21:
                black=i<0
                for s in [-1,1]:
                    if math.hypot(i,j+s*10.5)<10.5:black=s>0
                    if math.hypot(i,j+s*10.5)<2.7:black=s<0
                n=DK if black else Q
            elif int(r) in [21,23,35,40,41]:n=G if int(r)%2 else AQL
            elif r<35:
                d0=round(a*4/pi)
                side=r*sin(a-d0*pi/4)
                v=r*cos(a-d0*pi/4)-25
                line=int(v//3)
                if abs(side)<7 and 0<=line<=2 and v%3<1.8 and ((d0%8)&(1<<line) or abs(side)>1.4):n=T
            put(i,264,j-365,n)
    box(-12,262,-334,12,264,-324,J)
    gate(-329,264,'太 虚',4)
    # Axis lies oblique to the horizon. Two celestial paths cross on the rim.
    for i in range(6):
        base0=38 if i<2 else 31-i*3
        for k in range(602):
            t=k*pi/300
            r=base0
            u,v=r*cos(t),r*sin(t)
            if i<2:xx,yy,zz=u,v,i*5
            else:
                b1=i*.93;xx,yy,zz=u*cos(b1)-v*.42*sin(b1),v*.91,u*sin(b1)+v*.42*cos(b1)
            xx=round(xx);yy=round(278+yy);zz=round(-427+zz)
            n=[Q,G,'waxed_weathered_copper',G,T,SEA][i]
            if i==0:oval(xx,yy,zz,2,1,2,Q)
            else:put(xx,yy,zz,n)
            if i in (0,2) and k%25==0:oval(xx,yy,zz,2,2,2,SEA if k%50 else G)
    for r,n in [(10,'yellow_stained_glass'),(8,L),(6,G)]:oval(0,278,-427,r,r,r,n)
    cyl(0,263,-426,18,J,5)
    bridge((0,264,-403),(0,268,-411),'jade',3,0)
    for s in (-1,1):
        for k in range(14):
            x=s*rgen.randrange(80,164);z=rgen.randrange(-478,-307);y=rgen.randint(240,304)
            n=rgen.randint(1,4)
            oval(x,y,z,n,n,n,rgen.choice([SIL,Q,SEA]))
            post(x,y-n-4,z,y+n+4,SEA);box(x-n-3,y,z,x+n+3,y,z,SEA)
def whale():
    hall(-224,228,-518,15,10,'jade','逍 遥 游','music',2)
    for i,(x,y,z) in enumerate([(-271,227,-517),(-266,227,-527),(-266,225,-508),(-260,226,-533),(-257,227,-502),
        (-249,225,-496),(-245,227,-538),(-233,228,-541),(-211,224,-542),(-196,225,-539),(-189,227,-504),
        (-185,224,-531),(-178,227,-520),(-180,225,-511),(-203,228,-499)]):
        tree(x,y,z,['pine','red','peach','gold','pine'][i%5],rgen.randint(12,24))
    for k in range(89):
        xx=-224+rgen.randint(-27,27);zz=-518+rgen.randint(-14,14)
        if abs(xx+224)>18 and not get(xx,229,zz):put(xx,229,zz,'flowering_azalea' if k%3 else 'azalea')
def outer():
    for fn in [waterfall_realm,cloudhome,moonworld,kunlun,cavern,firmament,whale]:
        fn();print(fn.__name__,flush=True)



def finish():
    # Sweep dedicated walking envelopes AFTER glass mist, branches and terracing.
    # Preserve rails on the outside of the diagonal spans.
    for k in range(3):
        x,y,z,*_=isles[k];X,Y,Z,*_=isles[k+1]
        bridge((x,y,z-10),(X,Y,Z+10),'wood' if k==1 else 'jade',3,3)
        for xx,yy,zz in [(x,y,z),(X,Y,Z)]:
            box(xx-2,yy+1,zz-10,xx+2,yy+6,zz+10,'air')
            box(xx-2,yy,zz-10,xx+2,yy,zz+10,Q)
    for zz in range(-78,-324,-1):
        t=(-78-zz)/246;h=round(231+33*t-49*sin(pi*t))
        for i in range(-4,5):
            post(i,h+1,zz,h+12,'air')
            post(i,h-1,zz,h,J)
            put(i,h,zz,Q if abs(i)<4 else SEA if zz%9==0 else BQ)
    # Match landings of two crossing bridges inside the mountain.
    for zz in range(637,589,-1):
        xx=-25;h=63+round((637-zz)*7/47)
        box(xx-2,h-1,zz,xx+2,h,zz,S)
        box(xx-2,h+1,zz,xx+2,h+5,zz,'air')
        if zz%6==1:
            for s in (-1,1):put(xx+2*s,h+1,zz,'lantern')
    for xx in range(-60,-21):
        h=67+round((xx+60)*3/35)
        box(xx,h-1,588,xx,h,591,J)
        box(xx,h+1,588,xx,h+5,591,'air')
    # Grotto entrance: level the margins of the winding tunnel continuously.
    for k in range(150,78,-1):
        x=-25+round(4*sin(k*.1));z=559+k
        box(x-1,63,z,x+1,63,z,'mossy_stone_bricks')
        box(x-1,64,z,x+1,67,z,'air')
        if k%7==0:put(x+1,65,z,'light[level=13]')
    # A small overlook to see the dragon rather than its back.
    rock(367,-75,228,18,15,base=196,lean=(4,-3))
    deck(367,228,-75,9,8)
    box(358,229,-83,374,231,-83,'air')
    tree(375,228,-71,'pine',13)
    tea(367,228,-72,'jade','chess')
    roots(367,-75,12,192,227,21)
    # Incense stands and bronze flower carving on the landings.
    for z,y in [(166,71),(117,109),(68,147),(19,185)]:
        for s in (-1,1):
            for k in [-4,4]:
                x=s*8
                put(x,y+1,z+k,HJ);put(x,y+2,z+k,T)
                put(x,y+3,z+k,L);put(x,y+4,z+k,'waxed_oxidized_copper_grate')
        box(-2,y+1,z-5,2,y+5,z+5,'air')
    # Small amount of visual punctuation for the final steps.
    for zz in range(-324,-341,-1):
        box(-3,264,zz,3,264,zz,Q);box(-3,265,zz,3,271,zz,'air')
    box(-9,264,-323,9,264,-321,Q)
    for k in range(10):
        zz=-321+k;y=264-k
        box(-4,y-1,zz,4,y,zz,J);box(-4,y+1,zz,4,y+4,zz,'air')
    # Remove spills from the top and bottom of the dock access ladder.
    box(-3,57,208,3,62,210,'air')



    # Break the regularity of the inner wall with rushes, limestone folds and
    # small offset pools, reserving a clear cone from the narrow entrance.
    for k in range(34):
        a=k*pi/17
        if abs(cos(a))<.32 and sin(a)>0:continue
        xx=-25+round(86*cos(a));zz=559+round(74*sin(a))
        for j in range(6):
            u=xx+round(3*sin(j*.57+k));v=zz+round(3*cos(j*.62-k))
            oval(u,68+j*8,v,5+k%4,9,6+j%3,['tuff','andesite','stone','tuff'][k%4])
        if k%3==1:
            u=xx-round(11*cos(a));v=zz-round(11*sin(a))
            for j in range(17+k%11):
                cyl(u+j//5,65+j,v,max(0,4-j//5),'amethyst_block' if j%5 else SIL)
    for zz in range(638,663):
        u=-25+round(4*sin((zz-559)*.1))
        for s in (-1,1):
            if zz%5==0:
                post(u+s*2,64,zz,67,'mossy_cobblestone')
                put(u+s*2,66,zz,SEA)
        if zz>641:
            box(u-2,68,zz,u+2,69,zz,'tuff')
    for y in range(63,118):
        for u in [-1,1]:
            x=-25+u*30+round(4*sin(y*.17))
            z=550+round(8*cos(y*.1))
            if y%5==0:glow(x,y,z,13)
    # Pairs of fishing lanterns in the grotto and a stepped lip on the water.
    for dz in range(7,49,8):
        x=-25+round(17*sin(dz*.069))+11
        if 29<=dz<=33:continue
        for s in [-1,1]:
            i=x+s*6
            if not get(i,64,559+dz):
                put(i,63,559+dz,slab('spruce',True))
                put(i,64,559+dz,'lantern')
    # Fragments of light along the sunken roadway and the stairhead.
    for k in range(16):
        xx=-50+round(10*sin(k*.47));zz=52+k*5
        glow(xx,60+k%5,zz,14)
    # Small hanging lamps at the bow, lower than the player's sight line.
    for s in (-1,1):
        post(s*4,61,292,63,'dark_oak_fence')
        put(s*4,64,292,'lantern')
    # Cut the central forward sight line out of the little mountain.
    box(356,229,-91,368,240,-79,'air')
    for s in (-1,1):
        post(367+s*7,229,-82,230,HJ)
        put(367+s*7,231,-82,'lantern')
    # Roof entry and a walk around the altar. The main axis terminates at
    # the altar, with the two side aisles rejoining behind the north wall.
    for x in (-9,9):
        box(x-1,232,-77,x+1,235,-43,'air')
        box(x-1,231,-76,x+1,231,-43,Q)
    for z in (-70,-72):
        box(-10,232,z,10,235,z,'air')
    for k in range(2):
        x=367-5*k
        fixedsign(x,228,-83,'观 澜' if k==0 else '望 龙',2.6,0,-1)

