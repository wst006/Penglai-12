"""Run a silent, offline, private 26.4 Java client to save a batch of F2 captures."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

HERE = Path(__file__).resolve().parent
MC = Path(os.environ["APPDATA"]) / ".minecraft"


def installation():
    meta = json.loads((MC / "versions/26.4/26.4.json").read_text(encoding="utf-8-sig"))
    client = meta["downloads"]["client"]
    jar = next(p for p in (MC / "versions").glob("*26.4/*.jar")
               if p.stat().st_size == client["size"] and hashlib.sha1(p.read_bytes()).hexdigest() == client["sha1"])
    libs = [MC / "libraries" / entry["downloads"]["artifact"]["path"]
            for entry in meta["libraries"] if "artifact" in entry["downloads"]]
    return meta["assetIndex"]["id"], os.pathsep.join(
        str(p) for p in [jar, *libs] if p.is_file() and "-arm64" not in p.name)


def build(cp, dest):
    subprocess.run(["javac","-proc:none","-encoding","UTF-8","-cp",cp,"-d",".",
                    "../Offscreen.java","../Capture.java"],check=True,cwd=dest)


def validate(cameras):
    expected = []
    if not cameras:
        raise ValueError("empty camera list")
    for shot in cameras:
        name = shot["name"]
        if not re.fullmatch(r"[\w-]{1,80}",name):
            raise ValueError(name)
        if "pos" in shot:
            x,y,z,yaw,pitch=shot["pos"]
            assert all(math.isfinite(n) for n in (x,y,z,yaw,pitch)) and abs(pitch)<=90
        assert 30 <= shot.get("fov",70) <= 110
        assert 0 <= shot.get("wait",3) <= 60 and 0 <= shot.get("after",0) <= 120
        count = shot.get("burst",1)
        assert 1 <= count <= 50 and .05 <= shot.get("interval",.5) <= 60
        for command in shot.get("commands",[]):
            if not re.fullmatch(r"(?:function [a-z0-9_]+:[a-z0-9_/]+|scoreboard players set [#\w-]+ [\w.-]+ -?\d+)",command):
                raise ValueError(command)
        expected.extend([name+".png"] if count==1 else [f"{name}_{i+1:02d}.png" for i in range(count)])
    if len(set(map(str.casefold,expected))) != len(expected): raise ValueError("duplicate filename")
    return expected


def publish_ready(pending, source, out):
    """Publish completed F2 PNGs while later camera positions are still loading."""
    for name in list(pending):
        path = source / name
        if not path.is_file() or path.stat().st_size < 12:
            continue
        try:
            with path.open("rb") as png:
                png.seek(-12,2)
                if png.read() != b"\x00\x00\x00\x00IEND\xaeB\x60\x82":
                    continue
                png.seek(0)
                with (out / name).open("xb") as dest:
                    shutil.copyfileobj(png,dest)
            pending.remove(name)
        except PermissionError:
            continue


def main():
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("world",type=Path)
    ap.add_argument("cameras",type=Path)
    ap.add_argument("out",type=Path)
    ap.add_argument("--width",type=int,default=1600)
    ap.add_argument("--height",type=int,default=900)
    ap.add_argument("--distance",type=int,choices=range(4,33),default=18)
    ap.add_argument("--simulation",type=int,choices=range(5,33),default=8)
    ap.add_argument("--gamma",type=float,default=.75)
    ap.add_argument("--entities",type=float,default=1.0)
    ap.add_argument("--reopen",action="store_true")
    ap.add_argument("--build-only",action="store_true")
    ap.add_argument('--fabric',action='store_true')
    args=ap.parse_args()
    assert 0 <= args.gamma <= 1 and .5 <= args.entities <= 5
    assert 640 <= args.width <= 3840 and 360 <= args.height <= 2160
    world=args.world.resolve(strict=True)
    assert (world/"level.dat").is_file() and not any(p.is_symlink() or p.is_junction() for p in world.rglob("*"))
    shots=json.loads(args.cameras.read_text(encoding="utf-8-sig"))
    expected=validate(shots)
    out=args.out.resolve()
    if not out.is_relative_to(HERE.parent) or out.is_relative_to(world):
        raise ValueError("choose an output directory in this project, outside the save")
    asset_index,cp=installation()
    with tempfile.TemporaryDirectory(prefix="private-", dir=HERE) as tmp, tempfile.TemporaryDirectory(prefix="penglai-runtime-") as java_tmp:
        dest = Path(tmp)
        assert dest.resolve().parent == HERE
        build(cp,dest)
        if args.fabric:
            from loader import loader
            cp,entry=loader(MC,cp,dest)
        else:
            cp,entry='.'+os.pathsep+cp,'Capture'
        if args.build_only: return
        out.mkdir(parents=True,exist_ok=True)
        reserved=["client.log","client.csv","cameras.json"]
        if args.reopen:
            if "reopened.png" in map(str.casefold,expected): raise ValueError("reserved name reopened")
            reserved.extend(["reopen.log","reopen.csv","reopened.png"])
        if any(p.exists() or p.is_symlink() for p in (out/n for n in [*expected,*reserved])):
            raise FileExistsError("use a new output folder")
        shutil.copytree(world,dest/"saves"/"Tour",ignore=shutil.ignore_patterns("session.lock"))
        (dest/"cameras.json").write_text(json.dumps(shots,ensure_ascii=False,indent=2),encoding="utf-8")
        shutil.copyfile(dest/"cameras.json",out/"cameras.json")
        (dest/"options.txt").write_text(f"""version:5136
onboardAccessibility:false
pauseOnLostFocus:false
enableVsync:false
maxFps:60
tutorialStep:none
graphicsPreset:"custom"
renderClouds:"false"
fovEffectScale:0.0
particles:0
renderDistance:{args.distance}
simulationDistance:{args.simulation}
entityDistanceScaling:{args.entities}
gamma:{args.gamma}
soundCategory_master:0.0
soundCategory_music:0.0
lang:zh_cn
realmsNotifications:false
showAutosaveIndicator:false
""",encoding="utf-8")
        natives=Path(java_tmp).resolve()
        assert natives.parent == Path(tempfile.gettempdir()).resolve()
        agent = natives / "hidden.jar"
        with zipfile.ZipFile(agent,"w") as archive:
            archive.writestr("META-INF/MANIFEST.MF","Manifest-Version: 1.0\nPremain-Class: Offscreen\n\n")
            archive.write(dest/"Offscreen.class","Offscreen.class")
        cmd=["java","-Xmx4096m","-XX:ActiveProcessorCount=10","-XX:StackShadowPages=32",
             "--enable-native-access=ALL-UNNAMED","--add-exports","java.base/jdk.internal.misc=ALL-UNNAMED",
             "-Dtour.distance="+str(args.distance),"-Dtour.simulation="+str(args.simulation),"-Dtour.entities="+str(args.entities),"-Dfile.encoding=UTF-8","-Dstdout.encoding=UTF-8","-Dstderr.encoding=UTF-8",
             "-Djna.tmpdir="+str(natives/"jna"),"-Dorg.lwjgl.system.SharedLibraryExtractPath="+str(natives/"lwjgl"),
             "-Dio.netty.native.workdir="+str(natives/"netty"),"-Djava.io.tmpdir="+str(natives),
             "-javaagent:"+str(agent),"-cp",cp,entry,"--offlineDeveloperMode",
             "--disableMultiplayer","--username","TourCamera","--accessToken","0","--version","26.4",
             "--gameDir",".","--assetsDir",str(MC/"assets"),"--assetIndex",str(asset_index),
             "--quickPlaySingleplayer","Tour","--width",str(args.width),"--height",str(args.height)]
        def launch(stem,plan,files):
            log=out/(stem+".log")
            limit=140+sum(45+s.get("wait",3)+s.get("after",0)+s.get("burst",1)*s.get("interval",.5) for s in plan)
            start=time.time()
            print("Client test",log,flush=True)
            pending=set(files)
            with log.open("xb") as stream, subprocess.Popen(
                    cmd,cwd=dest,stdout=stream,stderr=subprocess.STDOUT,
                    env={**os.environ,"ALSOFT_DRIVERS":"null"}) as result:
                try:
                    while result.poll() is None:
                        if time.time() - start > limit:
                            raise TimeoutError(f"Client timeout. Inspect {log}")
                        publish_ready(pending,dest/"screenshots",out)
                        time.sleep(.5)
                finally:
                    if result.poll() is None:
                        result.kill()
                        result.wait()
                    publish_ready(pending,dest/"screenshots",out)
                    if (dest/"metrics.csv").is_file():
                        shutil.copyfile(dest/"metrics.csv",out/(stem+".csv"))
            lines=log.read_text(encoding="utf-8",errors="replace").splitlines()
            print("\n".join(s for s in lines if "CAM:" in s or "ERROR" in s),flush=True)
            print(f"{time.time()-start:.1f} s",flush=True)
            if result.returncode or pending or not any("CAM: DONE" in s for s in lines):
                print("\n".join(lines[-18:]))
                raise RuntimeError(f"Capture failed. Inspect {log}")
        launch("client",shots,expected)
        if args.reopen:
            replay=[{"name":"reopened","wait":4}]
            (dest/"cameras.json").write_text(json.dumps(replay),encoding="utf-8")
            launch("reopen",replay,["reopened.png"])

if __name__=="__main__":
    main()







