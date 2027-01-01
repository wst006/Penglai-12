"""Collect reviewed F2 frames. Originals copied unchanged, thumbnails separate."""
from pathlib import Path
import sys,json,shutil
from PIL import Image
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base/'src'))
from show import TIMES,DEST,EXTRA,SPAWN
out=base/'previews'
def load(path):return json.loads(path.read_text(encoding='utf8'))
def icon(world,source):
    assert not (world/'session.lock').exists() and not (world/'icon.png').exists()
    im=Image.open(source)
    im.crop((150,55,1140,1045)).resize((64,64),Image.Resampling.LANCZOS).save(world/'icon.png')
if __name__=='__main__':
    tools=base/'tools'
    if '--icon' in sys.argv:
        icon(base/'Penglai_12',base/'work/photos/05.png')
        sys.exit()
    titles=load(tools/'titles.json')
    shots=load(base/'work/photos/cameras.json')
    other=load(tools/'selection.json') if (tools/'selection.json').exists() else {}
    (out/'thumb').mkdir(exist_ok=True,parents=True)
    chosen=[]
    time='dawn'
    for item in shots:
        n=item['name'];folder=base/'work/photos'
        if n in other:
            folder=base/other[n][0]
            item=next(j for j in load(folder/'cameras.json') if j['name']==other[n][1])
        if 'commands' in item:
            time=item['commands'][0].split(':')[1]
        source=folder/(item['name']+'.png')
        if not source.is_file():source=out/(n+'.png')
        picture=Image.open(source)
        assert picture.size==(1920,1080);picture.load()
        target=out/(n+'.png')
        if not target.exists():shutil.copyfile(source,target)
        assert source.read_bytes()==target.read_bytes()
        picture.thumbnail((390,220));picture.convert('RGB').save(out/'thumb'/(n+'.jpg'),quality=88)
        chosen.append(dict(name=n,title=titles[n],sky=TIMES[time][0],pos=item.get('pos',SPAWN),fov=item['fov']))
    menu={'guide':'十二洲','next':'下一站','home':'回到仙舟','boat':'放舟',**DEST,**EXTRA,**{k:v[0] for k,v in TIMES.items()}}
    html=(tools/'album.template.html').read_text(encoding='utf8').replace('ALBUM_DATA',json.dumps(chosen,ensure_ascii=False)).replace('MENU_DATA',json.dumps(menu,ensure_ascii=False))
    (base/'海上十二洲·实机图卷.html').write_text(html,encoding='utf8')
    (base/'reports/frames.json').write_text(json.dumps(chosen,indent=1,ensure_ascii=False),encoding='utf8')
    print(len(chosen),'HD frames verified')


