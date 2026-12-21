"""Assemble intact exercise poses. Python 3.9+, FFmpeg with libx264, ffprobe."""
import argparse, json, shutil, subprocess, sys
from pathlib import Path

def check(ok, msg):
    if not ok:
        raise ValueError(msg)

def ff(*args):
    subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-n",*map(str,args)],check=True)

def probe(path):
    cmd=["ffprobe","-v","error","-count_frames","-select_streams","v:0",
         "-show_entries","stream=width,height,duration,nb_read_frames","-of","json",str(path)]
    return json.loads(subprocess.check_output(cmd))["streams"][0]

def run():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("sheet",type=Path)
    p.add_argument("layout",type=Path)
    p.add_argument("output",type=Path,help="New directory")
    p.add_argument("--preview",action="store_true",help="Stop after aligned contact sheet")
    a=p.parse_args()
    for tool in ["ffmpeg","ffprobe"]:
        check(shutil.which(tool),f"Missing {tool}")
    grid=a.sheet.resolve(strict=True)
    cfg=json.loads(a.layout.read_text(encoding="utf-8"))
    info=probe(grid)
    W,H=info["width"],info["height"]
    check([W,H]==cfg["size"] and info["nb_read_frames"]=="1","Expected one still matching layout size")
    w,h=cfg["width"],cfg["canvas"]
    xs,ys,hs=cfg["centers"],cfg["tops"],cfg["heights"]
    holds=cfg["holds"]
    check((len(xs),len(ys),len(hs),len(holds))==(4,3,3,12),"Need 4 columns, 3 rows and 12 holds")
    check(all(type(v)==int for v in [w,h,*xs,*ys,*hs,*holds]),"Use integer pixels and holds")
    check(0<w<=W and 0<h<=2*H and w%2==0,"Invalid crop width or canvas")
    check(all(b-a>=w for a,b in zip(xs,xs[1:])) and all(y+r<=b for y,r,b in zip(ys,hs,ys[1:])),"Overlapping or unordered cells")
    boxes=[(x-w//2,y,r) for y,r in zip(ys,hs) for x in xs]
    check(all(0<=x<=W-w and 0<r<=h and 0<=y<=H-r for x,y,r in boxes),"Crop outside sheet or canvas")
    order=list(range(12))+list(range(10,0,-1))
    check(min(holds)>0 and sum(holds[i] for i in order)==90,"Expected exactly 90 frames per rep")
    lock=cfg.get("freeze_from")
    check(lock is None or (type(lock)==int and 0<lock<793),"Invalid lower-body lock")
    out=a.output.resolve()
    out.mkdir(parents=True,exist_ok=False)
    poses=[]
    for i,(x,y,r) in enumerate(boxes):
        raw=out/f"raw-{i+1:02}.png"
        vf=(f"crop={w}:{r}:{x}:{y}:exact=1,pad={w}:{h}:0:{h-r}:white,"
            "colorlevels=rimax=0.986:gimax=0.986:bimax=0.986,"
            "scale=624:808:flags=lanczos:force_original_aspect_ratio=decrease,"
            "pad=624:808:(ow-iw)/2:(oh-ih)/2:white,setsar=1")
        ff("-i",grid,"-vf",vf,"-frames:v",1,raw)
        dest=out/f"pose-{i+1:02}.png"
        if lock is None or i==0:
            shutil.copyfile(raw,dest)
        else:
            vf=("[0:v]format=gbrp[a];[1:v]format=gbrp[b];"
                f"[a][b]blend=all_expr='A+(B-A)*clip((Y-{lock})/15,0,1)'")
            ff("-i",raw,"-i",poses[0],"-filter_complex",vf,"-frames:v",1,dest)
        poses.append(dest)
    ff("-start_number",1,"-i",out/"pose-%02d.png","-vf","scale=312:404,tile=4x3",
       "-frames:v",1,out/"review.png")
    if a.preview:
        print(out/"review.png")
        return
    seq=[i for i in order for _ in range(holds[i])]
    # Use a local concat list of generated names. Each entry is one frame.
    manifest=out/"sequence.txt"
    manifest.write_text("".join(f"file '{poses[i].name}'\n" for i in seq),encoding="ascii")
    src=["-f","concat","-safe","1","-i",manifest]
    ff(*src,"-filter_complex","settb=1/30,setpts=N,scale=390:505:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4",
       "-r",30,"-loop",0,out/"loop.gif")
    ff(*src,"-vf","loop=loop=2:size=90:start=0,settb=1/30,setpts=N,scale=1080:1398:flags=lanczos,pad=1080:1920:0:261:white,setsar=1,format=yuv420p",
       "-r",30,"-c:v","libx264","-threads",6,"-preset","fast","-crf",15,"-movflags","+faststart",out/"reel.mp4")
    report={"poses":[i+1 for i in seq],"files":{}}
    for name,width,height,frames in [("loop.gif",390,505,90),("reel.mp4",1080,1920,270)]:
        data=probe(out/name)
        check((data["width"],data["height"],int(data["nb_read_frames"]))==(width,height,frames)
              and abs(float(data["duration"])-frames/30)<.025,f"Unexpected output {data}")
        report["files"][name]=data
    (out/"checks.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(report["files"])

if __name__=="__main__":
    try:
        run()
    except (ValueError,KeyError,TypeError,OSError,subprocess.CalledProcessError) as exc:
        sys.exit(f"Render stopped: {exc}")
