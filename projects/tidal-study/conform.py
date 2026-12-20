"""Make a clean 1080p60 QuickTime plate and its measured AE screen-space anchor.
For a draft at half-resolution Blender size, resampling is optional but the AE pin
always remains in the coordinates of the 1920x1080 master composition.
"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess as sp
import tempfile


def conform(root, name, codec):
    def read(file):
        return json.loads(file.read_text("utf8"))
    root=root.resolve()
    shot=read(root/"score.json")
    if shot.get("exercise")!="Tidal Study" or not re.fullmatch("[A-Za-z][A-Za-z0-9_]{0,35}", name):
        raise ValueError("Choose the Tidal Study project and the Blender revision name")
    build=root/"Build"/name
    setup=read(build/"render.json")
    n=shot["frames"]
    rate=Fraction(shot["fps"])
    if n!=setup["frames"] or rate!=Fraction(setup["fps"]):
        raise ValueError("Timebase differs from the score")
    points=read(build/"points.json")
    if len(points)!=n or any(len(p)!=3 or not 0<=p[2]<=1 for p in points):
        raise ValueError("Projection table incomplete")
    for k in range(n):
        path=build/f"f{k:05d}.png"
        if not path.is_file() or path.stat().st_size<1024:
            raise ValueError("Missing frame "+path.name)
    dest=root/"Pass"
    mov=dest/"Tide.mov"
    pin=dest/"points.json"
    if mov.exists() or pin.exists():
        raise FileExistsError("Keep revisions in separate projects. Pass output already exists.")
    options=["-c:v","libx264","-crf","13","-preset","fast","-g","24","-bf","1","-pix_fmt","yuv420p"]
    if codec=="prores":
        options=["-c:v","prores_ks","-profile:v","3","-vendor","apl0","-pix_fmt","yuv422p10le"]
    with tempfile.TemporaryDirectory(dir=dest)as tmp:
        out=Path(tmp)/mov.name
        sp.run(["ffmpeg","-v","error","-nostdin","-xerror","-n","-framerate",str(rate),
           "-start_number","0","-i",str(build/"f%05d.png"),"-frames:v",str(n),"-an","-map_metadata","-1",
           "-vf","scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int:in_range=pc:out_range=tv:out_color_matrix=bt709,setsar=1",
           *options,"-color_trc","bt709","-color_primaries","bt709","-colorspace","bt709","-color_range","tv",
           "-video_track_timescale",str(rate.numerator*100 if rate.denominator==1 else rate.numerator),
           "-movflags","+faststart+write_colr",str(out)],check=True)
        v=json.loads(sp.check_output(["ffprobe","-v","error","-of","json","-show_entries",
               "stream=width,height,avg_frame_rate,nb_frames","-select_streams","v:0",str(out)]))["streams"][0]
        if (v["width"],v["height"],int(v["nb_frames"]),Fraction(v["avg_frame_rate"]))!=(1920,1080,n,rate):
            raise ValueError(str(v))
        out.rename(mov)
    with pin.open("x",encoding="utf8")as h:
        json.dump(points,h,separators=(",",":"))
    print("Tide",mov.stat().st_size,"bytes.",n,"frames.",sum(p[2]>0 for p in points),"visible projections")


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder",type=Path)
    p.add_argument("--version",default="Optics")
    p.add_argument("--codec",choices=["avc","prores"],default="avc")
    a=p.parse_args()
    conform(a.folder,a.version,a.codec)
