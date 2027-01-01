"""海上十二洲 · 苍龙与北冥鲲
Spline skeletons, variable-section lofts and hand-shaped relief. All dimensions
are in blocks. Neither model needs display entities or a texture pack.
"""
import math
from math import sin,cos,pi
import numpy as np
from core import A,B,Y0,block,put,get,G,T,BQ,Q,SH,L,DK,V

# Mineral pigments. Copper is sealed, even when the player resumes block ticks.
JADE='waxed_oxidized_copper'
TEAL='warped_wart_block'
INK='sculk'
PEARL='sea_lantern'
IVORY='smooth_sandstone'
BRASS='yellow_terracotta'
BLACK='black_concrete'
GLINT='diamond_block'
RUST='orange_terracotta'
FOAM='calcite'
AZURE='cyan_concrete'
SKY='cyan_wool'

def _spline(points,step=.72):
    p=np.array(points,float)
    p=np.vstack((p[0]*2-p[1],p,p[-1]*2-p[-2]))
    out=[]
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        n=max(2,math.ceil(np.linalg.norm((c-b)[:3])/step))
        t=np.arange(n)[:,None]/n
        out.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+t*(-a+3*b-3*c+d))))
    return np.vstack((*out,p[-2]))

def _unit(v):
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))

def _grid(lo,hi):
    x,y,z=np.floor(lo).astype(int)
    X,Y,Z=np.ceil(hi).astype(int)
    return np.mgrid[x:X+1,y:Y+1,z:Z+1].reshape(3,-1).T

def _paint(p,material):
    x,y,z=p.T
    A[y-Y0,z+B,x+B]=block(material) if isinstance(material,str) else material

def _dot(p,r,mat):
    # Smallest guaranteed connected mark at a sub-voxel position.
    r=max(.953,r)
    v=_grid(p-r,p+r)
    _paint(v[np.sum((v-p)**2,axis=1)<=r*r],mat)

class _Brush:
    """Pose an ellipsoid or tapered sweep in a local anatomical frame."""
    def __init__(self,p,forward=(0,0,1),bank=0,mirror=1):
        self.p=np.array(p,float)
        f=_unit(np.array(forward,float))
        h=_unit(np.array([f[2],0,-f[0]]))
        u=np.cross(f,h)
        self.mat=np.array([mirror*(h*cos(bank)+u*sin(bank)),u*cos(bank)-h*sin(bank),f])

    def pos(self,*pt):return self.p+pt@self.mat

    def curve(self,color,*pts):
        q=np.array(pts,float)
        q[:,:3]=q[:,:3]@self.mat+self.p
        line=_spline(q,.73 if q[:,3].max()<2.5 else .95)
        for p in line:_dot(p[:3],p[3],color)

    def egg(self,color,x,y,z,a,b,c,sweep=0,slope=0):
        center=self.pos(x,y,z)
        radii=np.array([a,b,c])
        mat=self.mat.copy()
        ca,sa=cos(sweep),sin(sweep)
        mat[[0,2]]=np.array([[ca,sa],[-sa,ca]])@mat[[0,2]]
        ca,sa=cos(slope),sin(slope)
        mat[[0,1]]=np.array([[ca,sa],[-sa,ca]])@mat[[0,1]]
        m=np.linalg.norm(mat*radii[:,None],axis=0)
        v=_grid(center-m,center+m)
        _paint(v[np.sum((((v-center)@mat.T)/radii)**2,axis=1)<=1],color)

# Dragon travels from submerged tail to crown. Each point includes a radius
# and a roll angle, so the ventral plates remain coherent through a bank.
_SPINE=[
    (447,10,-295,1.6,.1),(399,1,-277,3.2,1.15),(367,20,-302,4.7,1.15),
    (385,59,-335,6.8,.55),(392,106,-359,8.2,.47),(353,132,-363,9.8,.31),
    (283,139,-339,10.6,-.28),(224,93,-303,11.6,-.63),(200,83,-243,12.4,-.31),
    (215,118,-184,12.7,.12),(271,134,-136,12.1,.35),(330,114,-126,11.8,.2),
    (409,111,-164,12.4,-.16),(435,162,-235,13.5,-.68),(398,210,-298,14.1,-.49),
    (331,216,-323,13.6,.22),(267,194,-302,12.5,.48),(212,206,-265,14,.25),
    (210,234,-222,14.7,-.25),(249,239,-188,13.4,-.27),(275,239,-167,13.1,-.12)
]

def _scales(s,theta,rad):
    # Alternating columns of overlapping ogives. The recessed seam cuts into
    # the next row; a single light edge faces the tail.
    v=np.abs(theta)*6/pi
    row=np.floor(v+.5)
    d=v-row
    u=(s/8.3-.5*row)
    w=(u-.515*(1-np.sqrt(np.maximum(0,1-4*d*d))))%1
    edge=w<.13
    light=(w>.13)&(w<.33)
    under=np.cos(theta)
    alt=np.sin(row*13.7+np.floor(u-w+.01)*1.76)
    color=np.where(under>.3,block(TEAL),block(JADE))
    color=np.where(alt<-.84,block('warped_planks'),color)
    color=np.where(edge,block(T),color)
    color=np.where(light,np.where(under>.64,block(JADE),block(BQ)),color)
    color=np.where((np.abs(d)<.103)&(alt>.94)&light,block(PEARL),color)
    # The reverse-scale stripe follows the lateral line.
    stripe=np.abs(under+.51+.06*np.cos(2*pi*s/22))
    color=np.where(stripe<.075,block(G),color)
    color=np.where((stripe>=.075)&(stripe<.15),block(T),color)
    plates=(s/5.8+.49*under)%1
    color=np.where(under<-.66,np.where(plates<.21,block(BRASS),
                   np.where(plates<.39,block('bone_block'),block(IVORY))),color)
    color=np.where(under>.975,block(T),color)
    delta=np.where(under<-.66,.75*(1-plates),1.50*(1-w)-1.30*d*d)
    delta*=np.minimum(1,rad/8)
    return color,delta

def _trunk():
    line=_spline(_SPINE,3.45)
    center=line[:,:3]
    f=_unit(np.gradient(center,axis=0))
    arc=np.r_[0,np.linalg.norm(np.diff(center,axis=0),axis=1).cumsum()]
    for i,(a,b) in enumerate(zip(center,center[1:])):
        m=2+max(line[i,3],line[i+1,3])
        v=_grid(np.minimum(a,b)-m,np.maximum(a,b)+m)
        start=(v-a)@f[i]
        end=(v-b)@f[i+1]
        mask=(start>=0)&(end<0)
        t=start[mask]/(start[mask]-end[mask])
        v=v[mask]
        h=_unit(np.array([b[2]-a[2],0,a[0]-b[0]]))
        up=np.cross(_unit(b-a),h)
        local=v-a
        along=arc[i]+t*(arc[i+1]-arc[i])
        radius=line[i,3]+t*(line[i+1,3]-line[i,3])
        bank=line[i,4]+t*(line[i+1,4]-line[i,4])
        x,y=local@h,local@up
        theta=np.arctan2(x,y)+bank
        r=np.hypot(x,y)
        near=r<=radius+1.52
        col,relief=_scales(along[near],theta[near],radius[near])
        take=r[near]<=radius[near]+relief
        _paint(v[near][take],col[take])
    # Crest-blades and tapering brushstrokes along the flanks.
    for j,s in enumerate(np.arange(52,arc[-1]-8,9.7)):
        i=np.argmin(abs(arc-s))
        p=line[i]
        r=p[3]
        brush=_Brush(p[:3],f[i],p[4])
        m=(.58+.14*sin(.62*j)+.16*cos(.23*j))*r
        if arc[-1]-s<86:m*=1.18
        brush.curve(BRASS,(0,r-1,2,3.2),(0,r+4,-3,2.3),(0,r+m,-10,1.3),(.6,r+m+2,-14,.6))
        brush.curve(T,(0,r-1,1,3.5),(0,r+2,-3,2.75),(0,r+.6*m,-9,1.6))
        brush.curve(G,(0,r+1,4,1.4),(0,r+5,-2,1.45),(0,r+m+1,-10,1.05),(.5,r+m+2.5,-14,.7))
        if j%3==2:
            for k in (-1,1):
                brush.curve(T,(k*r*.62,r*.68,2,2.2),(k*(r*.7+3),r*.8,-5,2),(k*(r*.7+6),r*1.1,-13,.75))
                brush.curve(BQ,(k*r*.65,r*.80,1,1.35),(k*(r*.7+3),r*.9,-5,1.18),(k*(r*.7+6),r*1.1,-13,.65))
    # Flaring tail membrane. The last curve lies below sea level.
    for k in (-1,1):
        brush=_Brush(_SPINE[0][:3],(-1,0,.42),mirror=k)
        for j in range(7):
            brush.curve([T,TEAL,JADE,BQ,TEAL,JADE,G][j],(0,0,8,2.5),(4+j*2,1,-5,2.3),
                        (5+j*3,7-j*1.6,-16,2),(2+j*3,16-j*4,-25+.7*j,.65))

def _limb(pos,fwd,sign,reach,tilt):
    # Bent shoulder, elbow cocked rearward, then a forward-reaching palm.
    b=_Brush(pos,fwd,tilt,mirror=sign)
    curve=b.curve
    palm=reach
    curve(T,(8,0,1,8),(15,-7,-2,7.8),(20,-12,-13,6.3),(25,-19,-9,5.2),(27,-24,palm-7,4.3),(29,-26,palm,5))
    curve(JADE,(11,3,1,6.2),(18,-4,-2,6.3),(22,-10,-13,5.5),(27,-17,-9,4.4),(29,-22,palm-7,3.4),(30,-25,palm,4.6))
    curve(BQ,(13,4,1,3.3),(19,-1,-2,3),(23,-8,-13,2.8),(28,-15,-9,2.2),(31,-22,palm-6,1.3))
    curve(IVORY,(11,-4,3,4),(15,-10,-3,4),(17,-14,-10,3.7),(21,-20,-8,3.2),(23,-24,palm-6,2.2))
    # Tuft at elbow and wrist bracelet.
    for j in range(4):
        curve([T,JADE,BQ,G][j],(21,-11,-14,3),(24+j,-14+2*j,-23,2.7),(26,-8+2*j,-28-j,.6))
    curve(G,(26,-23,palm-5,2),(31,-23,palm-6,2),(32,-26,palm-5,2),(28,-29,palm-5,2),(25,-26,palm-6,2))
    b.egg(T,29,-27,palm+1,6.9,4.8,6.2)
    b.egg(JADE,29,-25.5,palm+1,6.9,3.7,6.3)
    for j in range(-1,2):
        x=29+8*j
        y=-25+j
        z=palm+13-2*abs(j)
        curve(JADE,(29+4*j,-26,palm+2,3.5),(x,y+1,z-4,2.7),(x+j,y-1,z,2.15))
        curve(IVORY,(x+j,y-1,z,2.35),(x+1.1*j,y-4,z+3,1.85),(x,y-9,z+4,.9))
        curve(Q,(x+j,y,z+1,1.55),(x+j,y-4,z+4,1.15),(x,y-9,z+4,.75),(x-j,y-11,z+3,.64))
    curve(JADE,(25,-27,palm,3.4),(19,-30,palm-2,3.1),(15,-34,palm,2.5))
    curve(IVORY,(15,-34,palm,2.65),(15,-38,palm+3,1.85),(18,-40,palm+5,.7))

def _antler(b):
    # Deer-like branches emerge from an ochre core into polished gold.
    b.curve(BRASS,(9,11,-5,4.9),(12,20,-11,4.15),(19,28,-18,3.2),(27,38,-29,2.6),(29,54,-37,.7))
    b.curve(G,(9,13,-3,3.4),(11,21,-9,3),(18,30,-18,2.45),(25,39,-29,1.85),(29,54,-37,.9))
    for a,m,t in [((14,23,-12),(13,35,-16),(8,45,-11)),
                  ((20,29,-20),(31,39,-18),(39,46,-17)),
                  ((24,35,-27),(21,46,-30),(15,57,-35)),
                  ((27,39,-29),(37,39,-38),(42,49,-47))]:
        b.curve(BRASS,(*a,2.67),(*m,1.89),(*t,.63))
        b.curve(G,(a[0],a[1]+1,a[2]+1,2.3),(m[0],m[1]+1,m[2]+1,1.6),(*t,.76))
    b.egg(G,10,16,-8,5,2.3,5.5)

def _mane(b):
    # Free outlines deliberately vary in length and bend, like hair in a wind.
    for j in range(12):
        a=.07+j*.228
        u,v=sin(a),cos(a)
        s=sin(1.51*j)
        k=cos(1.57*j)
        length=42+s*10
        pts=[(13*u,14*v,-1,6.1),(22*u,22*v+2,-13,5.1),
             ((32+4*k)*u,26*v+6+k*4,-25,3.45),
             ((32+6*k)*u,26*v+7+6*s,-length,1.8),
             ((40+4*k)*u,24*v+13+6*s,-length-9,.6)]
        b.curve([T,TEAL,T][j%3],*pts)
        b.curve([JADE,BQ,JADE][j%3],*[(x+u*r*.61,y+v*r*.61,z+r*.43,r*.66) for x,y,z,r in pts])
        if j%2:
            b.curve(G if j%4==1 else IVORY,*[(x+u*r*.91,y+v*r*.91,z+r*.79,r*.26) for x,y,z,r in pts])
    # Pointed ear with folded cream-colored pinna.
    b.curve(T,(11,5,-3,5.8),(20,10,-7,5.2),(27,16,-14,3.6),(33,27,-19,.75))
    b.curve(IVORY,(14,7,-.6,3.75),(21,10,-4.3,3.6),(28,16,-12,2.45),(33,27,-19,.63))

def _eye(b):
    # Angled toward the muzzle, not stuck to either Cartesian side.
    face=.935
    b.egg(INK,12.3,5,10.8,3.69,5.42,9.1,face)
    b.egg(G,13.8,4.8,12.5,2.8,4.4,7.2,face)
    b.egg(L,14.25,4.6,13.5,2.76,3.6,5.78,face)
    b.egg(BLACK,15.5,4.4,14.88,1.85,3.67,2.48,face)
    b.egg(PEARL,17.1,6.1,15.8,1.08,1.11,1.13,face)
    b.curve(INK,(6,5,17,2.3),(11,7.3,16.7,1.97),(17,9,11,1.98),(21,10,1,.7))
    b.curve(BRASS,(5,7,15,2.2),(10,10,14,2.63),(16,13,8,3.4),(20,15,0,2.5),(19,21,-9,.74))
    b.curve(G,(5,8,16,1.62),(10,11,15,2.05),(17,14,9,2.57),(21,16,1,1.8),(19,21,-9,.72))
    b.curve(G,(15,13,9,1.56),(21,15,7,1.4),(26,20,3,.7))
    b.curve(BQ,(9,.7,14,1.8),(14,.15,11,1.85),(19,2,5,1.26),(23,4,1,.74))

def _face():
    pos=(275,239,-167)
    forward=(.63,.15,.76)
    pose=-.12
    b=_Brush(pos,forward,pose)
    for s in (-1,1):
        side=_Brush(pos,forward,pose,s)
        _mane(side)
        _antler(side)
    b.egg(T,0,1,-2,18.4,17.3,19.2)
    b.egg(JADE,0,3,2,17.25,15.6,17.9)
    b.egg(V,0,-6,5,14.7,8.8,14.1)
    b.egg(V,0,-11,20,8.5,4,14)
    b.egg(IVORY,0,-14.5,19,9.4,4.8,16.4)
    b.curve(IVORY,(0,-8,-2,10),(0,-13,12,7.7),(0,-16,26,5),(0,-15,32,4))
    b.curve('red_terracotta',(0,-8,9,5.7),(0,-11,18,4.4),(0,-11.5,25,3.6),(0,-9.8,30,2.45))
    b.egg(TEAL,0,.85,20,9.4,6.8,15.4)
    b.egg(BQ,0,.68,31,9.7,6.5,7.1)
    b.egg(T,0,2.1,33,9.6,5.6,5.85)
    b.curve(BQ,(0,12,7,4.1),(0,8,16,3.8),(0,5,23,3.3),(0,7,30,2.8))
    b.curve(G,(0,14,9,2.35),(0,9,15,1.54),(0,7,22,1.18),(0,8,29,.74))
    b.egg(G,0,15.4,10,3.9,3.8,2)
    b.egg(PEARL,0,16.8,11,2.7,2.8,2)
    for s in (-1,1):
        w=_Brush(pos,forward,pose,s)
        c=w.curve
        w.egg(JADE,13,-3,3,5,6.1,9.8)
        w.egg(TEAL,5,3.8,34,4.55,4.2,5.25)
        w.egg(INK,5.2,5.9,36.3,2.4,2.15,3.22)
        c(IVORY,(0,-1,37,2),(7,-1.2,34,2.15),(9,-1.9,25,1.9),(10,-2.6,16,1.75),(16,-4,8,1.9),(20,-5,3,.8))
        c(IVORY,(12,-10,4,4.4),(10,-13,13,3.9),(8,-15,25,3),(5,-14.5,33,2.8),(0,-14,34,2.5))
        c(Q,(7,-2.6,31,2.4),(7.6,-6,30,1.95),(8,-10,28,.71))
        c(Q,(7.5,-14,24,1.84),(9,-11,24,1.55),(9.8,-7,22,.7))
        c(Q,(5,-13,33,1.93),(6,-10.5,33,1.6),(6,-8,32,.78))
        for j in range(3):
            z=15+j*4
            c(Q,(9,-3,z,1.52),(9,-5,z-.55,1.17),(9,-6.5,z-1,.6))
        # Five throat tassels feed a flowing layered beard.
        for j in range(5):
            x=1.5+2.5*j
            z=31-4*j
            c([Q,IVORY,FOAM,IVORY,Q][j],
                (x,-14,z,3.1),(x+2,-21,z-3,3.42),(x+4,-25-j,z-13,2.1),
                (x+3,-32+2*sin(j),z-22-j,1.5),(x+7,-34+j,z-29-j,.64))
        c(G,(3,-17,32,1.45),(5,-22,29,1.3),(9,-28,18,1.19),(8,-34,8,.9),(13,-36,-1,.65))
        _eye(w)
        # Long double S whiskers with a return curl at each tip.
        path=[(8,.1,31,2.56),(15,2,34,2.07),(23,-1,32,1.82),(32,-5-3*s,26,1.45),
              (43,-4,20,1.36),(51,6+5*s,12,1.27),(53,12+5*s,1,1.1),(50,11+5*s,-5,.84),(47,8+5*s,-4,.73)]
        c(G,*path)
        c(IVORY,*[(x,y+r*.77,z+r*.47,r*.66) for x,y,z,r in path[:-3]])
        c(BQ,(10,-2,29,1.74),(20,-8,23,1.53),(30,-10,17,1.45),(38,-7,6,1.34),(39,-8,-5,.72))
    # A pearl and the two split halves of its orbit.
    orb=(17,-37,59)
    b.egg('light_blue_stained_glass',*orb,8.5,8.5,8.5)
    b.egg(GLINT,*orb,7.83,7.83,7.83)
    b.egg(PEARL,*orb,7.37,7.37,7.37)
    b.egg(PEARL,20,-34,64,2.4,2.4,2.4)
    for k in (-1,1):
        b.curve(G,*[(17+k*12*cos(a),-37+k*7*sin(a),59+k*8*sin(a),1.09) for a in np.linspace(.13,2.71,19)])
        b.curve(L,(17+k*12,-36,60,1.51),(17+k*13,-33,61,1),(17+k*12,-29,62,.58))

def dragon():
    _trunk()
    _limb((429,140,-208),(.33,.57,-.81),1,5,-.22)
    _limb((429,140,-208),(.33,.57,-.81),-1,17,-.22)
    _limb((205,228,-233),(.3,.45,.8),1,15,-.1)
    _limb((205,228,-233),(.3,.45,.8),-1,4,-.1)
    _face()


# The Kun carries an island. Increasing X goes from tail to rostrum.
# x, vertical centre, lateral axis, height radius, width radius
_WHALE=[
    (-390,216,-535,4,10),(-378,215,-532,7,12),(-359,201,-524,11,13),
    (-333,181,-513,15.3,16.5),(-311,177,-510,20.5,21.5),(-278,181,-514,29,32),
    (-242,187,-518,36.3,42.1),(-209,187.8,-518,37.1,44.5),(-181,187,-516,35.3,42),
    (-148,184,-508,28.8,34),(-126,181,-502,19.7,23.6),(-116,180,-499,11.5,15.8),
    (-110,180,-497,5.5,7.8),(-108,180,-496,.9,1)
]

def _profile():
    s=_spline(_WHALE,1.5)
    return np.stack([np.interp(np.arange(-390,-107),s[:,0],v) for v in s.T],axis=1)

def _whale_body(profile):
    # The entire hide is drawn in surface coordinates. The jaw seam, belly
    # pleats, pleural waves and points of starlight thus follow the midline.
    for x,y,z,a,b in profile:
        x=int(x)
        q=np.mgrid[math.floor(y-a-1):math.ceil(y+a+1)+1,
                     math.floor(z-b-1):math.ceil(z+b+1)+1].reshape(2,-1)
        dy,dz=q[0]-y,q[1]-z
        h,w=dy/a,dz/b
        r=np.hypot(h,w)
        theta=np.arctan2(w,-h)
        # Longitudinal throat striae converge at the nose.
        chord=np.abs(theta)
        pleat=(chord*12+.82*sin(x/17))%(pi)
        depth=.5+np.sin(pleat)*.76
        if x<-300:depth=depth*(max(0,(x+355)/55))
        seam=.119*sin((x+223)/26)-.285
        if x>-187:seam=-.166-.143*sin((x+187)*.067)+.22*((x+187)/79)**2
        underside=h<seam
        ridge=np.abs(h-seam)*a
        inside=r*min(a,b)<=min(a,b)+depth*underside+np.where(ridge<2.35,.5,0)
        # A ribbon of copper over an obsidian blue coat, with a softer
        # transition to pearl at the lip and the underside of the flukes.
        base=h+.045*np.cos(chord*13.4+x*.105)+.065*np.cos(chord*9-x*.05)
        col=np.where(base>.47,block('cyan_terracotta'),block(T))
        col=np.where(base<.18,block(AZURE),col)
        col=np.where(base<-.03,block(SKY),col)
        col=np.where((base>.24)&(base<.31),block(INK),col)
        col=np.where((base>.38)&(base<.41),block(JADE),col)
        col=np.where(underside,np.where(pleat<.61,block('light_gray_wool'),
                 np.where(pleat<1.1,block('bone_block'),block(FOAM))),col)
        col=np.where(underside&(ridge<2.4),block(Q),col)
        if x>-179:
            col=np.where(ridge<1.14,block(INK),col)
        else:
            col=np.where((ridge<.86)&~underside,block(GLINT),col)
        if x<-179:
            # Sparse stars along the flanks and underside, clustered by
            # latitude to preserve large expanses of quiet color.
            stars=np.sin(chord*47+.53*x)*np.sin(chord*13-.39*x)
            col=np.where((stars>.956)&(h>-.21),block(PEARL),col)
        yy,zz=q[:,inside]
        A[yy-Y0,zz+B,x+B]=col[inside]

def _flank(profile,side):
    def edge(x,degrees,out=0):
        _,y,z,a,b=profile[round(x)+390]
        theta=degrees*(pi/180)
        return np.array([x,y+(a+out)*sin(theta),z+side*(b+out)*cos(theta)])
    def stroke(material,*pts,out=.48):
        points=_spline(pts,1.08)
        for x,t,r in points:_dot(edge(x,t,out),r,material)
    # Head and lateral glint, tapering into a curl.
    stroke(INK,(-118,15,1),(-140,12,2.4),(-163,2,4.1),(-181,4,3.7),(-201,18,2.7),(-227,36,1))
    stroke(FOAM,(-152,12,1.25),(-168,13,3.15),(-182,11,3),(-208,28,2),(-226,41,.63),out=1.05)
    stroke(BQ,(-132,26,.8),(-149,28,1.6),(-164,26,1.5),(-186,33,1),(-202,43,.65))
    stroke(G,(-149,21,.62),(-164,19,1.24),(-178,20,1.35),(-188,26,1.02),(-192,34,.62))
    stroke(G,(-188,14,1.16),(-213,29,1.42),(-240,39,1),(-249,33,1.06),(-246,24,.98),(-236,22,.76),(-234,28,.76))
    stroke(BQ,(-160,-4,.64),(-179,-5,1.29),(-198,3,1.28),(-224,21,.6))
    # Cloud-scroll ornament with a nested spiral anchoring the pectoral.
    for offset,amp in [(0,1),(-57,.81)]:
        def scroll(c,pts):
            stroke(c,*[(offset+x,ang,r*amp) for x,ang,r in pts])
        scroll(FOAM,[(-213,3,.9),(-229,11,2.1),(-248,9,1.85),(-261,-2,1.7),
                   (-277,4,1.55),(-284,21,1.18),(-277,36,1.34),(-267,32,1.2),
                   (-265,18,1.31),(-273,14,.93),(-275,20,.7)])
        scroll(G,[(-227,3,.68),(-243,3,1.03),(-261,-8,1.09),(-279,-4,1.12),
                 (-288,8,1.18),(-296,33,.65)])
        scroll(BQ,[(-239,15,.76),(-253,23,1.52),(-257,38,1.5),(-249,54,1.15),(-231,57,.61)])
    stroke(G,(-320,-2,.78),(-338,18,.92),(-352,34,.87),(-372,26,.68))
    # Eye: deeply set in the dark stripe behind a hooded brow.
    eye=edge(-164,3,2.15)
    b=_Brush(eye,(.33,0,side*.94))
    b.egg(INK,0,0,0,8.8,5.6,3.3)
    b.egg(BRASS,0,0,1.8,6.8,4.25,2.1)
    b.egg(L,0,-.2,2.73,5,3.5,1.73)
    b.egg(BLACK,0,.19,3.42,3.3,3.25,1.56)
    b.egg(PEARL,side*1.74,1.46,4.81,1.24,1.21,1.21)
    b.curve(T,(-9,2,.5,2),(-5,4,2,1.2),(1,4,2.1,1.37),(7,2,1,1.44),(11,2,.4,.8))
    # A pair of long loose barbels, visible looking up from sea level.
    b=_Brush((-138,174,-504),mirror=side)
    def plume(color,*pts):
        b.curve(color,*[(side*x,y,side*z,r) for x,y,z,r in pts])
    plume(BQ,(12,2,15,2.8),(1,-2,32,2.8),(-20,-11,47,2.21),(-48,-11,55,1.85),
          (-78,-5,59,1.53),(-98,-7,66,1.34),(-115,-14,72,.65))
    plume(G,(12,4,15,1.55),(1,0,32,1.34),(-20,-9,47,1.31),(-48,-9,55,1.13),
           (-78,-3,59,1.1),(-98,-6,66,1.01),(-115,-13,72,.63))
    plume(Q,(1,-2,30,1.92),(-9,-11,35,1.85),(-32,-26,45,1.3),(-60,-33,42,.95),(-84,-28,45,.7))

def _fan(origin,side,sections,tail=False):
    # Loft through longitudinal ribs. Coordinates are span, x, y, half-chord,
    # thickness radius and twist. Narrow opal rays follow the bending surface.
    line=_spline(sections,.85)
    a,z=line[0,0],line[-1,0]
    spans=np.arange(math.ceil(a),math.floor(z)+1)
    for span,x,y,chord,r,twist in np.stack([np.interp(spans,line[:,0],v) for v in line.T],axis=1):
        t=(span-a)/(z-a)
        dz=origin[2]+side*int(span)
        yy,xx=np.mgrid[-32:33,-38:39].reshape(2,-1)
        xx=xx+round(origin[0]+x)
        yy=yy+round(origin[1]+y)
        u=(xx-origin[0]-x)/chord
        h=yy-origin[1]-y-twist*u-.13*r*(1-u*u)
        ripple=np.cos(u*13.6+t*3.4)
        width=np.maximum(0,1-u*u)**.50
        mask=(abs(u)<1)&(abs(h)<.5+r*width+.32*ripple)
        color=np.where(u>.63,block(T),block(AZURE))
        color=np.where(h<0,block(BQ),color)
        color=np.where((h<0)&(u<.53),block(FOAM),color)
        color=np.where((u<-.73)|(u>.8),block(INK),color)
        color=np.where((u<-.88)|(u>.905),block(Q),color)
        color=np.where(((u>.59)&(u<.665))|((u<-.55)&(u>-.61)),block(G),color)
        color=np.where((ripple>.882)&(abs(u)<.55),block(GLINT if tail else BQ),color)
        color=np.where((ripple>.975)&(abs(u)<.55)&(t>.59),block(PEARL),color)
        if t>.946:color[:]=block(FOAM if t<.98 else G)
        A[yy[mask]-Y0,dz+B,xx[mask]+B]=color[mask]

def _terrace():
    # An irregular basalt shelf draped in moss. The central court has explicit
    # ground guarantees for attaching the pavilion after the creature is built.
    for i in range(-68,62):
        for k in range(-38,39):
            x=-224+i
            z=-518+k
            d=math.hypot((i+2)/59,k/32)
            d+=.036*sin(i*.4+k*.16)+.032*cos(i*.17-k*.49)+.042*sin(k*.29)
            if abs(i)<=30 and abs(k)<=17:d=min(d,.64)
            if d>1:continue
            y=228-round(max(0,d-.68)*23)+round(1.5*(d>.76)*sin(i*.37-k*.51))
            under=y
            while not get(x,under-1,z) and under>187:under-=1
            A[under-Y0:y-1-Y0,z+B,x+B]=block(T)
            A[y-2-Y0:y-Y0,z+B,x+B]=block('moss_block')
            put(x,y,z,'grass_block' if d<.73 or sin(.74*x-z*.47)<.32 else 'moss_block')

def kun():
    profile=_profile()
    _whale_body(profile)
    for side in (-1,1):
        _flank(profile,side)
        _fan((-214,175,-518),side,[(27,7,1,15,6,2),(40,4,1,21,6.1,4.7),
                (55,-5,0,21,5.8,5.4),(71,-19,-2,18,4,4.2),
                (88,-41,-11-side*5,13,3.6,2),(103,-64,-17-side*7,8,2.3,-1),
                (113,-87,-14-side*8,1,1,0)])
        _fan((-380,214,-534),side,[(0,-3,0,8,5,0),(11,-5,2,13,5.7,-1.9),
                (28,-12,5-side*4,16,4.4,-1.7),(50,-17,14-side*8,12,3,-1),
                (65,-28,18-side*15,8,2,1),(76,-42,25-side*18,1,1,0)],True)
    _terrace()
