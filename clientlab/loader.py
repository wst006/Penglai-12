"""Optional client-side camera, restricted to a new temporary Fabric instance."""
import os,json,subprocess,zipfile
def loader(mc,cp,dest):
    v='fabric-loader-0.20.1-26.4'
    info=json.loads((mc/'versions'/v/(v+'.json')).read_text(encoding='utf-8-sig'))
    assert info['inheritsFrom']=='26.4' and info['mainClass']=='net.fabricmc.loader.impl.launch.knot.KnotClient'
    jars=[]
    for item in info['libraries']:
        a,b,c=item['name'].split(':')
        file=mc/'libraries'/a.replace('.','/')/b/c/(b+'-'+c+'.jar')
        assert file.exists(),file
        jars.append(str(file))
    cp=os.pathsep.join(jars+[cp])
    source=(dest.parent/'Capture.java').read_text(encoding='utf-8')
    (dest/'Capture.java').write_text('package islands.photo;\n'+source,encoding='utf-8')
    subprocess.run(['javac','-proc:none','-encoding','UTF-8','-cp',cp,'-d','photo','Capture.java','../FabricTour.java'],check=True,cwd=dest)
    (dest/'mods').mkdir()
    with zipfile.ZipFile(dest/'mods/islands-camera.jar','w') as out:
        out.writestr('fabric.mod.json',json.dumps(dict(schemaVersion=1,id='islands_camera',version='1.0.0',environment='client',entrypoints=dict(client=['islands.photo.FabricTour']))))
        for f in (dest/'photo').rglob('*.class'):out.write(f,f.relative_to(dest/'photo').as_posix())
    return cp,info['mainClass']

