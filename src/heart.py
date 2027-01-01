from land import *
from palace import *
def ridges():
    for x,z,h,a,c,lx,lz in [
        (0,-42,238,95,106,0,57),(2,30,183,76,97,-8,38),(-4,91,128,62,69,5,28),(0,146,86,43,58,0,4),
        (-77,-64,220,54,58,-13,30),(-111,-25,185,28,37,11,4),(-95,18,164,32,39,-8,-15),
        (-39,7,200,42,45,-9,11),(-71,59,149,46,37,6,-6),(-81,81,111,24,28,7,-3),
        (-44,113,120,24,39,-14,-22),(50,-48,211,56,49,11,17),(86,-74,245,36,35,-12,9),
        (99,-35,178,25,32,4,1),(61,14,185,51,50,6,-2),(99,31,132,29,32,0,-1),
        (52,62,158,31,43,9,-4),(64,97,114,34,40,4,-5),(45,137,91,28,33,-11,-12),
        (6,-116,203,36,39,-7,19),(-49,-108,199,36,39,1,9),(-135,-87,168,24,36,-5,-8),
        (129,-112,207,22,36,-7,19),(-82,133,82,17,24,0,0),(88,151,72,26,27,0,0),
        (315,-235,239,64,59,0,0)]:
        rock(x,z,h,a,c,lean=(lx,lz))
    for s in (-1,1):
        x=s*(57 if s==1 else 63);z=221 if s==1 else 213
        rock(x,z,116 if s==1 else 132,27,24,lean=(s*3,-6))
        rock(x+s*14,z-14,93 if s==1 else 106,22,17)
        rock(x-s*10,z+4,91,13,17)
        rock(s*29,244-s*13,63,15,15)
        rock(s*15,265+s*5,56,7,8)
    for i in range(9):
        t=i*pi/4.5
        rock(round(315+24*cos(t)),round(-235+25*sin(t)),rr.randint(128,194),rr.randint(14,23),19)
    # A sea arch runs through the western spur.
    for z in range(-69,90):
        oval(-100+round(4*sin(z/16)),64,z,11,37+round(3*sin(z*.33)),1,'air')
def fleet():
    # The long hull is made of individually stepped strakes from the keel up.
    for z in range(292,345):
        u=(z-318)/26; a=round(2+7*(1-abs(u)**2.35))
        y=58+(min(4,max(0,305-z)) if z<306 else round(max(0,abs(u)-.76)**2*36))
        for k in range(48,y+1):
            w=max(0,round(a*min(1,((k-47)/9)**.59)))
            box(-w,k,z,w,k,z,D if k<=52 else M if k==55 else 'stripped_spruce_wood' if k<y else S)
        for s in [-1,1]:
            put(s*a,y,z,G if z%6==0 else D)
            put(s*a,y+1,z,link('dark_oak_fence',0,1))
            if z%7==0 and z>=300:
                post(s*a,y+1,z,y+2,M);put(s*a,y+3,z,'lantern')
        box(-1,y,z,1,y,z,BU)
    for a in [-1,1]:
        for i in range(3):
            post(a*(i+2),60,293-i,62+i,D);put(a*(i+2),63+i,293-i,G)
    hall(0,58,324,8,9,'peach','问 津','tea')
    for z,H0 in ((310,93),(338,84)):
        for s in [-1,1]:
            beam(0,H0-2,z,s*8,59,z+4,'spruce_fence')
            beam(0,H0-2,z,s*8,59,z-4,'spruce_fence')
        post(0,59,z,H0,'spruce_log')
        for k in range(5):
            yy=H0-4-k*4
            box(-9,yy,z,9,yy,z,D)
            for q0 in range(1,5):
                for i in range(-8,9):
                    put(i,yy-q0,z-1-int(q0 in (2,3)),M if abs(i)==8 or q0==4 else 'white_wool' if i%4 else 'smooth_sandstone')
        for k in range(17):
            i=1+round(sin(k*.5)*1.2)
            post(i,H0-1-k//7,z+k,H0+1-k//7,R)
    for s in [-1,1]:
        box(9*s,54,310,12*s,54,319,S)
        box(9*s,55,311,9*s,59,317,'air')
        for k in range(4):
            box(s*9,55+k,312+k,s*11,55+k,312+k,stair('spruce',0,1))
    fixedsign(0,61,310,'风定潮生',3.8,0,-1)
def causeway():
    for z in range(183,209):
        w=13 if z<195 else 7
        box(-w,55,z,w,55,z,D);box(-w,56,z,w,56,z,S if z>=195 else Q)
        if z%4==0:
            for s in (-1,1):post(s*w,47,z,57,'spruce_log');put(s*w,58,z,'lantern')
    for k in range(4):box(-3,56-k,208+k,3,56-k,208+k,stair('spruce',0,-1))
    steps=[]
    y=56
    for z in range(186,-33,-1):
        stage=any(abs(z-q)<=5 for q in [166,117,68,19])
        if not stage:y+=1
        steps.append((z,y,stage))
        width=11 if stage else 6
        # Leave head space below roofs and in the cut through the ridge.
        box(-width-1,y+1,z,width+1,282,z,'air')
        box(-width,y-3,z,width,y-1,z,J)
        box(-width,y,z,width,y,z,Q if stage else stair('smooth_quartz',0,-1))
        if z%9==0:
            for s in (-1,1):
                low=y-3
                while low>52 and not get(s*5,low-1,z):low-=1
                post(s*5,low,z,y-2,QP)
        for s in (-1,1):
            put(s*3,y,z,T if stage else stair(T,0,-1))
            put(s*6,y,z,HJ)
            if not stage:
                put(s*6,y+1,z,slab('quartz'))
                if z%7==0:
                    put(s*6,y+1,z,QP);put(s*6,y+2,z,SEA);put(s*6,y+3,z,slab('quartz'))
    for j,(z,h,n) in enumerate([(z,h,n) for z,h,n in steps if z in (166,117,68,19)]):
        gate(z,h,['沧海','闻泉','乘风','太清'][j],j)
    print('Stair landings',[(z,h) for z,h,n in steps if z in [166,117,68,19,-32]])
    # clear only the front approach. The summit terrace is flush with the top step.
    altarbase(0,y,-55,33,22,10)
    deck(0,y,-55,33,22)
    hall(0,y,-57,24,15,'jade','無  極  殿','altar',3)
    for s in (-1,1):
        for k in range(3):
            x=s*(20+5*k);z=-38
            post(x,y+1,z,y+8,HJ);post(x,y+3,z,y+7,C)
            put(x,y+9,z,L);put(x,y+10,z,stair(T,s,0))
    return y
def gate(z,y,name,num=0):
    for k in (-1,1):
        for s in [-1,1]:
            x=s*(5 if k==1 else 10)
            h=y+(14 if k==1 else 10)
            for j in [-2,2]:
                post(x,y+1,z+j,h,C if num<3 else QP)
                for m in [1,3,8]:put(x,y+m,z+j,G if m>1 else HJ)
                bracket(x,h-3,z+j,0,j//2,'jade')
            if k==-1:
                box(s*6,h-2,z-2,s*11,h,z+2,AQ)
                eaves(s*9,h+1,z,4,4,'jade')
    for k,mat in enumerate([AQ,G,T,C]):
        box(-7,y+11+k,z-2,7,y+11+k,z+2,mat)
    for s in [-1,1]:
        post(s*6,y+7,z+4,y+12,CH)
        put(s*6,y+6,z+4,L);put(s*6,y+5,z+4,'end_rod[facing=down]')
    plaque(0,y+12,z+3,name,4,0,1,7.1)
    eaves(0,y+15,z,10,5,'jade')
def heart():
    pinewood(0,16,147,178,2400,('pine','pine','pine','gold','pine','peach'),(7,19),exclude=lambda x,z:abs(x)<16)
    pinewood(315,-235,51,51,370,('pine','pine','red'),(6,15))
    for s in [-1,1]:
        pinewood(s*59,216,28,26,95,('pine',),(7,15))
        pinewood(s*29,244-s*13,12,12,14,('pine',),(6,11))
        x=s*54
        zz=235 if s==1 else 227
        box(x-4,77,zz-15,x+4,101,zz,'andesite')
        box(x-7,76,zz+1,x+7,103,zz+18,'air')
        box(x-3,78,zz,x+3,99,zz,'polished_tuff')
        for n0 in range(3):
            fixedsign(x,95-6*n0,zz,('雲外山' if s>0 else '海上月')[n0],19,0,1)
        for j in (-1,1):
            post(x+j*4,78,zz+1,100,'tuff_bricks')
            put(x+j*4,77,zz+1,AQL)
    for x,z,h,a,c,n,levels in [(-77,-63,218,13,10,'朝元',2),(-91,14,160,10,8,'流云',1),(-66,56,146,15,9,'飞泉阁',2),
        (-42,110,116,9,8,'瀛台',1),(60,14,182,17,11,'紫微宫',2),(51,64,155,10,9,'阆风',2),
        (56,100,110,11,7,'沧浪',1),(46,140,87,8,7,'停云',1),(84,-75,242,9,7,'含光',1),
        (-42,3,195,10,7,'松涛',1),(315,-235,238,9,7,'听雷',1)]:
        altarbase(x,h,z,a+2,c+2)
        deck(x,h,z,a+2,c+2)
        hall(x,h,z,a,c,'jade' if levels>1 else 'lotus',n,'study' if x<0 else 'music',levels)
    for x,y,z,w in [(-66,144,76,3),(-49,120,132,2),(74,156,39,3),(-98,155,37,2),(38,142,97,2)]:
        falls(x,y,z,w)
    # Enter through the curtain to find an abandoned still and a fragment of verse.
    oval(-66,93,65,11,9,11,'air')
    box(-69,90,64,-63,96,75,'air')
    fill(-66,89,66,8,9,'polished_andesite')
    for s in [-1,1]:
        post(-66+s*4,90,61,94,'bookshelf');put(-66+s*4,95,61,L)
    cyl(-66,90,61,2,T);cyl(-66,91,61,1,L);put(-66,92,61,'cauldron')
    label(-65.5,94,61.5,'泉从天际落   人自镜中来',3.2,0)
    causeway()
    fleet()



