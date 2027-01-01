"""Read the actual Anvil palettes and evaluate spawn, walks, unsupported groups and border."""
import ctypes as ct,subprocess,struct,zlib,sys
from core import *
from show import STOPS,SAVE,VERSION
from export import WORK
def read(root=SAVE):
    base=root/'dimensions/minecraft/overworld'
    nc=ne=nb=0
    for file in (base/'region').glob('*.mca'):
        data=file.read_bytes()
        for index in range(1024):
            off=int.from_bytes(data[4*index:4*index+3],'big')*4096
            if not off:continue
            size,typ=struct.unpack_from('>IB',data,off);assert typ==2
            tag=loads(zlib.decompress(data[off+5:off+4+size]))
            assert tag['DataVersion']==VERSION and tag['status']=='minecraft:full' and tag['isLightOn']
            x=tag['xPos']*16+B;z=tag['zPos']*16+B
            assert len(tag['sections'])==24
            nc+=1;nb+=len(tag['block_entities'])
            for sec in tag['sections']:
                y=sec['Y']*16-Y0;s=sec['block_states']
                if s['palette']==['minecraft:air']:continue
                ids=[]
                for e in s['palette']:
                    if isinstance(e,dict) and '' in e:e=e['']
                    if isinstance(e,str):e={'id':e}
                    n=e['id'].split(':')[1];p=e.get('properties',{})
                    if p and p!=defs[n][2]:n+='['+','.join(f'{k}={v}' for k,v in p.items())+']'
                    ids.append(block(n))
                view=A[y:y+16,z:z+16,x:x+16]
                if len(ids)==1:view[:]=ids[0]
                else:
                    bits=max(4,(len(ids)-1).bit_length())
                    longs=np.array(s['data'],dtype='i8').view('u8')
                    ix=(longs[:,None]>>(np.arange(64//bits,dtype='u8')*bits)).ravel()[:4096]&((1<<bits)-1)
                    view[:]=np.array(ids,'u2')[ix].reshape(16,16,16)
    for file in (base/'entities').glob('*.mca'):
        data=file.read_bytes()
        for i in range(1024):
            off=int.from_bytes(data[4*i:4*i+3],'big')*4096
            if not off:continue
            size=struct.unpack_from('>I',data,off)[0]
            ne+=len(loads(zlib.decompress(data[off+5:off+4+size]))['Entities'])
    assert nc==9216
    variants=Path(__file__).with_name('variants.tsv')
    if variants.exists():
        known=set(variants.read_text().splitlines())
        invalid=[(n,p) for n,p in states if n+'\t'+','.join(k+'='+v for k,v in p.items()) not in known]
        print('Invalid block states',len(invalid),invalid[:10]);assert not invalid
    print('Chunks',nc,'NonAir',np.count_nonzero(A),'block entities',nb,'entities',ne,'states',len(states))
    return A
def pointers(*arrays):return [ct.c_void_p(v.ctypes.data) for v in arrays]

def verify():
    cpp=Path(__file__).with_name('walk.cpp')
    so=WORK/'walk.dll'
    if not so.exists() or so.stat().st_mtime<cpp.stat().st_mtime:subprocess.run(['g++','-O3','-static','-shared','src/walk.cpp','-o','work/walk.dll'],cwd=WORK.parent,check=True)
    dll=ct.CDLL(str(so))
    types=[]
    for n,p in states:
        open0=n in ('air','light','short_grass','fern','vine','stone_button','snow','poppy','red_tulip','firefly_bush','cave_vines','cave_vines_plant') or n.endswith(('_carpet','_shrub','petals'))
        types.append(5 if n=='ladder' else 1 if open0 else 0 if n=='water' or n.endswith(('_bars','_wall','_fence','_pane','_trapdoor','lantern')) else 2)
    mask=np.array(types,'u1');seen=np.zeros_like(A,'u1')
    def index(key):
        x,y,z,*_=STOPS[key];return int(y-Y0),math.floor(z)+B,math.floor(x)+B
    bad=[]
    for key in STOPS:
        y,z,x=index(key)
        a=A[y-1:y+2,z,x]
        ok=types[a[0]]==2 and all(types[k]&1 for k in a[1:])
        if not ok:bad.append(key)
        print(key,[states[k][0] for k in a],'OK' if ok else 'CHECK')
        if not ok:
            print('Nearby',[(k+Y0,states[A[k,z,x]][0]) for k in range(y-6,y+5)])
    for src,targets in [('dock',['hall','starsroad','sky']),('fang',['cloudway']),('cave',['glen'])]:
        seen.fill(0);start=int(np.ravel_multi_index(index(src),A.shape))
        dll.walk(*pointers(A,mask),start,*pointers(seen))
        for key in targets:
            ok=seen[index(key)];print('path',src,key,ok)
            if not ok:bad.append((src,key))
        for zz,xx,rad in ([(z,0,5) for z in range(-77,-366,-1)] if src=='dock' else [(z,round(-178-(185-z)*48/74),8) for z in range(185,102,-1)] if src=='fang' else [(z,-25,8) for z in range(636,585,-1)]):
            if not seen[:,zz+B,xx+B-rad:xx+B+rad+1].any():
                print('First gap',src,xx,zz)
                for j in range(zz+3,zz-3,-1):
                    nz=np.nonzero(seen[:,j+B,xx+B-15:xx+B+16])
                    col=A[116:,j+B,xx+B]
                    print(j,'seen',list(zip((nz[0]+Y0).tolist(),(nz[1]+xx-15).tolist()))[:12],[(int(i)+52,states[col[i]][0]) for i in np.nonzero(col)[0][-14:]])
                break
        if src=='dock':
            for z in range(203,-368,-1):
                if not seen[:,z+B,B].any():
                    print('centre break at Z',z);break
    for a in [A[:,:,0],A[:,:,-1],A[:,0,:],A[:,-1,:]]:
        assert not a[117:].any() and (a[29:117]==WATER).all() and (a[27:29]==block('gravel')).all()
    print('All edges match ocean generator. Exceptions',bad)
    return bad
if __name__=='__main__':
    read(Path(sys.argv[1]) if len(sys.argv)>1 else SAVE)
    bad=verify()
    if bad:sys.exit(1)


