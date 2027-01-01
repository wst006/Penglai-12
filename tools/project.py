"""A portable source tree. The untouched world is included once as its own ZIP."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED,ZIP_STORED
import json,hashlib,re
base=Path(__file__).resolve().parents[1]
target=base/'蓬莱·海上十二洲_完整工程与图卷.zip'
def collect():
    for file in sorted(base.iterdir()):
        if file.is_file() and (file.suffix in ('.md','.html','.png','.txt') or file.name.endswith('_Fabric.zip')):yield file
    for folder in ('src','tools','clientlab','reports','previews','work/groves','work/beasts','work/tides'):
        for file in sorted((base/folder).rglob('*')):
            if '__pycache__' in file.parts or 'logs' in file.parts:continue
            if file.is_file() and file.suffix.lower() in ('.py','.cpp','.java','.tsv','.png','.jpg','.md','.json','.txt','.sha256','.csv','.log','.html'):
                if file.name not in ('project.sha256','colors.txt'):yield file
    for folder in ('photos','verify','last'):yield base/'work'/folder/'cameras.json'
    for path in ('pilotframes/home.png','f01/whale.png','f01/zenith.png','fabric02/whale.png','verify/reopened.png','verify/dinghy.png'):
        yield base/'work'/path
def check():
    index=(base/'海上十二洲·实机图卷.html').read_text(encoding='utf8')
    shots=json.loads((base/'reports/frames.json').read_text(encoding='utf8'))
    assert len(shots)==len(set(o['name'] for o in shots))==40
    for o in shots:
        assert o['title'] in index
        for folder,ext in (('previews','.png'),('previews/thumb','.jpg')):
            assert (base/folder/(o['name']+ext)).is_file()
    for file in base.glob('*.md'):
        for url in re.findall(r'\]\(([^)]+)\)',file.read_text(encoding='utf8')):
            if not url.startswith('https:'):assert (base/url).exists(),url
    for key in re.findall(r'"(\w+)": "',index.split('links=')[1].split(', $=')[0]):
        assert (base/'Penglai_12/datapacks/Penglai/data/pl/function'/(key+'.mcfunction')).is_file(),key
if __name__=='__main__':
    check()
    files=list(collect())
    with ZipFile(target,'x') as out:
        for f in files:
            out.write(f,'Penglai_Project/'+f.relative_to(base).as_posix(),ZIP_STORED if f.suffix in ('.zip','.jpg','.png') else ZIP_DEFLATED)
    with ZipFile(target) as z:
        assert z.testzip() is None
        assert len(z.infolist())==len(files)
    (base/'reports/project.sha256').write_text(hashlib.sha256(target.read_bytes()).hexdigest()+'  '+target.name+'\n',encoding='utf8')
    print('Zip test OK',len(files),'files',target.stat().st_size,'bytes')

