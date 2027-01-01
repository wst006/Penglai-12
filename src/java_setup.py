"""Resolve an installed unmodified Minecraft 26.4 distribution. Offline, no account needed."""
import os,json,hashlib,subprocess,sys
from pathlib import Path
mc=Path(os.getenv('APPDATA'))/'.minecraft'
meta=json.loads((mc/'versions/26.4/26.4.json').read_text(encoding='utf-8-sig'))
client=meta['downloads']['client']
jar=next(p for p in (mc/'versions').glob('*26.4/*.jar') if p.stat().st_size==client['size'] and hashlib.sha1(p.read_bytes()).hexdigest()==client['sha1'])
libs=[mc/'libraries'/item['downloads']['artifact']['path'] for item in meta['libraries'] if 'artifact' in item['downloads']]
cp=';'.join(map(str,[Path('.'),jar]+[p for p in libs if p.is_file()]))
if __name__=='__main__':
    name=sys.argv[1]
    subprocess.run(['javac','-encoding','UTF-8','-proc:none','-cp',cp,name+'.java'],check=True)
    sys.exit(subprocess.run(['java','-Xmx2600m','-XX:ActiveProcessorCount=6','--enable-native-access=ALL-UNNAMED','-Djava.awt.headless=true','-Dfile.encoding=UTF-8','-cp',cp,name,*sys.argv[2:]]).returncode)

