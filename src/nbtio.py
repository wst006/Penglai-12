"""Small big-endian NBT reader and writer for our map builder."""
import gzip, io, struct, zlib
from pathlib import Path
from collections import namedtuple

T=namedtuple("T","id val")
def b(n): return T(1,int(n))
def h(n): return T(2,n)
def l(n): return T(4,int(n))
def f(n): return T(5,n)
def d(n): return T(6,n)
def ia(*v): return T(11,v)
def ba(a): return T(7,a)
def la(a): return T(12,a)
def kind(v):
    if isinstance(v,T): return v.id
    if isinstance(v,str): return 8
    if isinstance(v,dict): return 10
    if isinstance(v,list): return 9
    if isinstance(v,int): return 3
    if isinstance(v,float): return 6
    raise TypeError(repr(v))
def utf(s):
    raw=s.encode('utf8').replace(b'\0',b'\xc0\x80')
    return struct.pack('>H',len(raw))+raw
fmt='x b h i q f d'.split()
def pack(v,t=None):
    if t is None: t=kind(v)
    if isinstance(v,T): v=v.val
    if t==10: return b''.join(bytes([kind(a)])+utf(k)+pack(a) for k,a in v.items())+b'\x00'
    if t==8: return utf(v)
    if t==9:
        nt=kind(v[0]) if v else 0
        return struct.pack('>bi',nt,len(v))+b''.join(pack(a,nt) for a in v)
    if t in (7,11,12):
        if isinstance(v,bytes): return struct.pack('>i',len(v)//{7:1,11:4,12:8}[t])+v
        return struct.pack('>i',len(v))+struct.pack('>'+str(len(v))+{7:'b',11:'i',12:'q'}[t],*v)
    return struct.pack('>'+fmt[t],v)
def dumps(v): return b'\x0a\x00\x00'+pack(v)
def save(path,v):
    path=Path(path)
    path.parent.mkdir(exist_ok=True,parents=True)
    path.write_bytes(gzip.compress(dumps(v),mtime=0))
def loads(raw,typed=False):
    read=io.BytesIO(raw).read
    def num(t): return struct.unpack('>'+t,read(struct.calcsize('>'+t)))[0]
    def string(): return read(num('H')).replace(b'\xc0\x80',b'\0').decode('utf8','replace')
    def val(t):
        if t==10:
            data={}
            while (n:=num('b')):
                k=string()
                data[k]=val(n)
            return data
        if t==9:
            typ=num('b')
            return [val(typ) for _ in range(num('i'))]
        if t==8: return string()
        if t in (7,11,12):
            n=num('i')
            v=read(n*{7:1,11:4,12:8}[t])
            if not typed and t!=7: return struct.unpack('>'+str(n)+{11:'i',12:'q'}[t],v)
        else: v=num(fmt[t])
        return T(t,v) if typed and t!=3 else v
    root=num('b')
    string()
    return val(root)
def load(path,typed=False):return loads(gzip.decompress(Path(path).read_bytes()),typed)
def chunk(path,x,z):
    with open(path,'rb') as stream:
        stream.seek(4*(x%32+32*(z%32)))
        sector=int.from_bytes(stream.read(3),'big')
        if not sector:return None
        stream.seek(sector*4096)
        n,flag=struct.unpack('>IB',stream.read(5))
        return loads({1:gzip.decompress,2:zlib.decompress,3:lambda v:v}[flag](stream.read(n-1)))

