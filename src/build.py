import time,subprocess,argparse
from export import *
from heart import *
from show import STOPS
def build(stage):
    from groves import fusang
    from tides import crane
    from beasts import dragon,kun
    start=time.time()
    tasks=[ocean,ridges]
    if stage!='sample':
        from realms import highlands,outer,finish
        from groves import peach
        from tides import lotus,abyss
        tasks+=[highlands]
    tasks+=[soil,heart,fusang,dragon]
    if stage!='sample':tasks+=[peach,lotus,abyss,kun,outer]
    tasks.append(mists)
    for f0 in tasks:
        f0();print(f0.__name__,round(time.time()-start,2),flush=True)
    for args in [(73,128,136,59,1,'glide'),(97,136,124,76,.76,'rise'),(118,124,148,46,.69,'low'),(-35,112,116,-50,.65,'fly')]:
        crane(*args)
    if stage!='sample':finish()
    for name,(px,y,pz,*_) in STOPS.items():
        x=math.floor(px);z=math.floor(pz)
        print(name,*(states[get(x,y+dy,z)][0] for dy in [-2,-1,0,1]),flush=True)
    known=set(Path(__file__).with_name('variants.tsv').read_text().splitlines())
    invalid=[(n,p) for n,p in states if n+'\t'+','.join(k+'='+v for k,v in p.items()) not in known]
    assert not invalid,invalid
def compile_tools():
    here=Path(__file__).resolve().parent
    for name,names in [('optics',['light','trace']),('stone',['stone'])]:
        so=WORK/(name+'.dll')
        inputs=[here/(n+'.cpp') for n in names]
        if not so.exists() or any(t.stat().st_mtime>so.stat().st_mtime for t in inputs):
            subprocess.run(['g++','-O3','-std=c++17','-ffast-math','-static','-shared',*[str(t.relative_to(WORK.parent)) for t in inputs],'-o',str(so.relative_to(WORK.parent))],cwd=WORK.parent,check=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,default=SAVE)
    parser.add_argument('--sample',action='store_true')
    args=parser.parse_args()
    if args.out.exists():raise FileExistsError('Choose an unused --out path for each build')
    compile_tools();build('sample' if args.sample else 'full')
    if not args.sample:
        from audit import verify
        assert not verify()
    export(args.out)


