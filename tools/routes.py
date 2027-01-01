"""Read the generated 26.4 region files and verify the two islands' public foot routes."""
from functools import cache
from pathlib import Path
import sys,math
from nbtio import chunk
root=Path(sys.argv[1])/'dimensions/minecraft/overworld/region'
@cache
def sections(u,v):
    name='r.%d.%d.mca'%(u//32,v//32)
    c=chunk(root/name,u,v)
    assert c['DataVersion']==5136 and c['status']=='minecraft:full'
    return {q['Y']:q['block_states'] for q in c['sections']}
def get(x,y,z):
    data=sections(x//16,z//16)[y//16]
    palette=data['palette']
    if len(palette)>1:
        bits=max(4,(len(palette)-1).bit_length())
        i=(y%16)*256+(z%16)*16+(x%16)
        j,k=divmod(i,64//bits)
        v=(data['data'][j]>>(k*bits))&((1<<bits)-1)
    else:v=0
    n=palette[v]
    if isinstance(n,dict):n=n.get('id',n.get(''))
    return n[10:]
def walk(x,y,z):
    foot=get(x,y-1,z)
    assert foot not in ('water','air','ladder'),(x,y,z,foot)
    for h in (y,y+1):
        assert get(x,h,z) in ('light','air','ladder','warped_door'),(x,h,z,get(x,h,z))
for a in ((509,66,-420),(376,143,529),(376,122,445),(454,-49,-545),(509,-20,-512),(376,161,452),(476,143,508)):
    walk(*a)
for j in range(0,123):
    y=max(142,160-max(0,j-28)//2)
    walk(376,y+1,435+j)
for i in range(5,57):walk(376+i,143,540)
for j in range(80,106):walk(432,143,435+j)
for i in range(56,100):walk(376+i,143,515)
for j in range(19,81):walk(476,143,435+j)
for h in range(122,161):assert get(398,h,435)=='ladder'
for i in range(10,22):walk(376+i,122,435)
for j in range(-545,-538):walk(453,-49,j)
print('South stair, covered gallery, seedpod ladder, east passage and south door checked.')
