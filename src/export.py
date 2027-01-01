from core import *
from show import SAVE,VERSION,metadata,show
import ctypes as ct,struct,zlib,time
from functools import cache
WORK=Path(__file__).resolve().parents[1]/'work'
WORK.mkdir(exist_ok=True)
@cache
def weights(bits):
    return 1<<(np.arange(64//bits,dtype='uint64')*bits)
def bitstorage(indices,bits):
    v=indices.ravel().astype(np.uint64)
    k=64//bits
    if v.size%k:v=np.pad(v,(0,-v.size%k))
    return la((v.reshape(-1,k)@weights(bits)).astype('>u8').tobytes())
def nibble(a):
    p=a.ravel()
    return ba((p[::2]+(p[1::2]<<4)).tobytes())
def state(n):
    name,p=states[n]
    return dict(id='minecraft:'+name,properties=p) if p else 'minecraft:'+name
@cache
def single(n):
    return {'palette':[state(n)]}
def blocks(a):
    if a.max()==a.min():return single(int(a[0,0,0]))
    vals,indices=np.unique(a,return_inverse=True)
    p=[state(i) for i in vals]
    if any(isinstance(k,dict) for k in p):
        p=[{'':k} if isinstance(k,str) else k for k in p]
    return dict(palette=p,data=bitstorage(indices,max(4,(len(p)-1).bit_length())))
def region(folder,items):
    folder.mkdir(parents=True,exist_ok=True)
    groups=defaultdict(list)
    for i,j in items:groups[i//32,j//32].append((i,j))
    for (u,v),positions in groups.items():
        file=folder/f'r.{u}.{v}.mca'
        with file.open('wb') as fp:
            hdr=bytearray(8192)
            fp.write(hdr)
            for x,z in sorted(positions):
                tag=items[(x,z)]()
                compressed=zlib.compress(dumps(tag),5)
                data=struct.pack('>IB',len(compressed)+1,2)+compressed
                address=fp.tell()//4096
                count=(len(data)+4095)//4096
                index=(x%32+32*(z%32))*4
                struct.pack_into('>I',hdr,index,address*256+count)
                struct.pack_into('>I',hdr,4096+index,int(time.time()))
                fp.write(data);fp.write(bytes((-len(data))%4096))
            fp.seek(0);fp.write(hdr)
        print(file.name,len(positions),file.stat().st_size,flush=True)


def emission(n,p):
    if n=='light':return int(p['level'])
    if n.endswith('candle'):return 3*int(p['candles']) if p['lit']=='true' else 0
    if n.endswith('copper_bulb') and p['lit']=='true':return 15
    return defs[n][0]
def illuminate():
    loss=[];em=[];masks=[]
    for n,p in states:
        loss.append(15 if n.endswith('_slab') and p['type']=='double' else defs[n][1])
        em.append(emission(n,p))
        solid=n not in ('air','light','end_rod','firefly_bush','short_grass','poppy','stone_button','ladder','lantern','water','iron_chain','waxed_copper_chain','flower_pot','vine','bamboo','fern') and not n.endswith(('_tulip','_candle','_carpet')) and not n.startswith('potted_')
        motion=solid or n=='water' or p.get('waterlogged')=='true'
        masks.append(int(n!='air')+2*solid+4*motion+8*(motion and not n.endswith('leaves')))
    sky=np.zeros(A.shape,'u1');lamp=np.zeros_like(sky);hm=np.zeros((4,2*B,2*B),'i2')
    arrays=[A,np.array(em,'u1'),np.array(loss,'u1'),sky,lamp,hm,np.array(masks,'u1')]
    bake=ct.CDLL(str(WORK/'optics.dll')).bake
    bake.restype=None;bake(*[ct.c_void_p(a.ctypes.data) for a in arrays])
    return sky,lamp,dict(zip(['WORLD_SURFACE','OCEAN_FLOOR','MOTION_BLOCKING','MOTION_BLOCKING_NO_LEAVES'],hm))
def export(root=SAVE):
    t=time.time()
    if (root/'players').exists() or (root/'playerdata').exists() or (root/'session.lock').exists():raise FileExistsError('Refusing to overwrite a played world')
    metadata(root);show(root)
    floor=np.full((16,16,16),block('stone'),dtype='u2');floor[0]=block('bedrock')
    floorbs=blocks(floor)
    sky,light,hm=illuminate()
    print('Lights',round(time.time()-t,2),'palette',len(states),flush=True)
    root=root/'dimensions/minecraft/overworld'
    entities=defaultdict(list)
    for x,y,z,n in BE:
        if n!='bed' and states[get(x,y,z)][0].endswith(n):entities[x//16,z//16].append(dict(id='minecraft:'+n,x=x,y=y,z=z,keepPacked=b(0)))
    def chunkdata(x,z):
        xs=slice(x*16+B,x*16+B+16);zs=slice(z*16+B,z*16+B+16)
        sections=[]
        biome='minecraft:cherry_grove' if x<-10 and z>17 else 'minecraft:snowy_slopes' if x>29 and abs(z)<10 else 'minecraft:warm_ocean' if z<12 and x>-29 else 'minecraft:lukewarm_ocean'
        last=(int(hm['WORLD_SURFACE'][zs,xs].max())-65)//16
        for y in range(-4,20):
            k=y*16-Y0
            sec=dict(Y=b(y),biomes=dict(palette=[biome]))
            if k<0:raise ValueError(k)
            elif y>last+1:
                sec['block_states']=single(air);sec['SkyLight']=ba(b'\xff'*2048)
            else:
                sl=slice(k,k+16)
                sec['block_states']=blocks(A[sl,zs,xs])
                l1=light[sl,zs,xs];l2=sky[sl,zs,xs]
                if l1.max():sec['BlockLight']=nibble(l1)
                if l2.max():sec['SkyLight']=nibble(l2)
            sections.append(sec)
        maps={name:bitstorage(v[zs,xs],9) for name,v in hm.items()}
        return dict(xPos=x,zPos=z,yPos=-4,DataVersion=VERSION,LastUpdate=l(0),InhabitedTime=l(0),
            status='minecraft:full',structures=dict(starts={},References={}),sections=sections,
            Heightmaps=maps,block_entities=entities[x,z],block_ticks=[],fluid_ticks=[],PostProcessing=[[] for i in range(24)],isLightOn=b(1))
    region(root/'region',{(x,z):lambda i=x,j=z:chunkdata(i,j) for x in range(-B//16,B//16) for z in range(-B//16,B//16)})
    region(root/'entities',{(x,z):lambda x=x,z=z:dict(Position=ia(x,z),DataVersion=VERSION,Entities=E[x,z]) for x,z in E})
    print('Export seconds',round(time.time()-t,2),'non-air',int(np.count_nonzero(A)),'entities',sum(map(len,E.values())),flush=True)
    return sky,light,hm



