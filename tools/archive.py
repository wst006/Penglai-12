"""Create an exclusive world ZIP, then verify its bytes against the save."""
import sys,zipfile,hashlib,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
world=base/'Penglai_12'
file=base/'蓬莱·海上十二洲_Java26.4_Fabric.zip'
def digest(data):return hashlib.sha256(data).hexdigest()
def tree(folder):
    return {p.relative_to(folder).as_posix():digest(p.read_bytes()) for p in sorted(folder.rglob('*')) if p.is_file()}
if __name__=='__main__':
    assert (world/'level.dat').is_file() and (world/'icon.png').is_file()
    assert not any((world/n).exists() for n in ('session.lock','players','playerdata'))
    src=tree(world)
    notices = ('LICENSE', 'COPYRIGHT.md', 'LICENSES/MIT.txt', 'LICENSES/CC-BY-NC-SA-4.0.txt')
    extra = {n: (base/n).read_bytes() for n in notices}
    if src.keys() & extra.keys():
        raise ValueError('Use a clean world without embedded license files')
    with zipfile.ZipFile(file,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=8) as out:
        for n in src:out.write(world/n,world.name+'/'+n)
        for n, data in extra.items():
            out.writestr(world.name+'/'+n, data)
    with zipfile.ZipFile(file) as saved:
        for n, data in extra.items():
            assert saved.read(world.name+'/'+n) == data
        assert len(src)+len(extra)==len(saved.infolist())
        for n,h in src.items():assert digest(saved.read(world.name+'/'+n))==h
    (base/'reports/world_hashes.json').write_text(json.dumps(src,indent=1))
    (base/'reports/archive.sha256').write_text(digest(file.read_bytes())+'  '+file.name+'\n',encoding='utf8',newline='\n')
    print('Verified',len(src),'game files and',len(extra),'notices',file.stat().st_size,'bytes')

