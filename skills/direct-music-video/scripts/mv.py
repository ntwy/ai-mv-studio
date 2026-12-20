"""Offline music-video workshop. Run this file with Python 3.10+."""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
from fractions import Fraction
from decimal import Decimal
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory

from score import sound_id, analyse, decode, duration_frames, fps_value, pcm, read_json, read_table, table, write_json, SR

HERE = Path(__file__).resolve().parent
COLUMNS = ["id","start","end","accent","action","in_anchor","out_anchor","reason","plate","source_frame"]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def create(a):
    target = a.folder.resolve()
    check(not target.exists(), f"Choose a new project folder. Kept {target}")
    fps = fps_value(a.fps)
    target.parent.mkdir(parents=True, exist_ok=True)
    demo = a.cmd=="demo"
    with TemporaryDirectory(dir=target.parent, prefix=".mv-") as temp:
        out = Path(temp)/"edit"
        for d in ["Audio","Pass","Art","Scene","Versions","Review"]:
            (out/d).mkdir(exist_ok=True,parents=True)
        wav = out/"Audio/Mix.wav"
        if demo:
            import example
            example.compose(wav)
            score, events = analyse(wav,out,fps,beats=out/"manual-beats.csv")
            shots = example.edit(fps)
            example.cues(out/"cues.json", fps)
            score["cues"] = 4
            score["exercise"] = "Tidal Study"
            write_json(out/"score.json",score)
        else:
            decode(a.audio, wav)
            score, events = analyse(wav,out,fps,a.bpm,a.first_beat,a.lrc,a.beats)
            cuts = score["section_starts"]+[score["frames"]]
            shots = []
            for j,(i,k) in enumerate(zip(cuts,cuts[1:]),1):
                att = [t for t in events if t["event"]=="attack" and i<=t["frame"]<k]
                accent = max(att,key=lambda t:t["strength"])["frame"] if att else i
                shots.append(dict(id=f"S{j:03}",start=i,end=k,accent=accent,action="",
                                  in_anchor="",out_anchor="",reason="",plate="",source_frame=0))
        table(out/"shots.csv",shots,COLUMNS)
        brief = "# 音乐影像创作记录\n\n"
        if demo:
            brief += ("## 潮差\n\n玻璃透镜试图留住日出。它每转动一次，投影就离太阳远一点。"
                      "第一段每分钟 120 拍。空一拍后以 96 拍返回，最后一次起音后静候余响。"
                      "青绿的潮水与橘色日轮之间，只有一枚金属环。参考录音由代码合成。\n")
        else:
            brief += ("## 曲目和版本\n\n## 愿望、代价和最后一个画面\n\n"
                      "## 角色约束、认可的设计与光线方向\n\n## 需要回听的时刻\n\n"
                      "## 先验证的转场及理由\n\n## 许可范围与交付规格\n")
        (out/"brief.md").write_text(brief,"utf8")
        (out/"lessons.jsonl").touch()
        (out/".gitignore").write_text("Audio/\ncues.json\n*.html\n*.edit.json\n*.jsx\nPass/\nVersions/\n*.aep\n*.blend*\n_local/\n","utf8")
        if target.exists():
            raise FileExistsError(target)
        out.rename(target)
    print(f"Created {target.name}. {score['frames']} frames, {fps} fps, {len(shots)} shots")
    print("Pulse evidence",json.dumps(score["grid"],ensure_ascii=False))


def inside(root, name):
    p = Path(name)
    check(name and name.strip()==name and not p.is_absolute() and ":" not in name and
          not any(part in ("", ".", "..") for part in name.replace("\\","/").split("/")),
          "Use a relative path under the project")
    target = (root/p).resolve()
    check(target.is_relative_to(root), "A media path leaves the project")
    return target


def video_info(media):
    return read_probe(media, "v:0")[0]


def read_probe(media, streams):
    result = subprocess.check_output(["ffprobe","-v","error","-select_streams",streams,
            "-show_entries","stream=codec_type,nb_frames,width,height,avg_frame_rate,r_frame_rate,duration,pix_fmt,sample_rate,channels",
            "-of","json",str(media)])
    records = json.loads(result)["streams"]
    check(records, "Stream "+streams+" missing from "+media.name)
    return records


def project(folder, require_plates=False, override=None):
    root = folder.resolve()
    data = read_json(root/"score.json")
    fps = fps_value(data["fps"])
    count = data["frames"]
    audio = inside(root,data["file"])
    ref = pcm(audio)
    n = len(ref)
    if "pcm_sha256" in data:
        check(sound_id(ref)==data["pcm_sha256"],"Audio content changed. Reanalyse a fresh project first.")
    check(data["samples"]==n and count==duration_frames(n,fps) and data["sample_rate"]==SR,
          "Recording duration or timebase changed. Reanalyse a fresh copy.")
    rows = read_table(root/"shots.csv") if override is None else override
    check(rows and all(k in rows[0] for k in COLUMNS),"shots.csv fields incomplete")
    check(all(None not in row and all(row.get(k) is not None for k in COLUMNS) for row in rows),"Invalid CSV quoting or missing cells")
    ids = set()
    sizes = {}
    last = 0
    for z in rows:
        key = z["id"]
        check(re.fullmatch(r"[A-Za-z0-9_-]{1,32}",key) and key not in ids, "Duplicate or unsafe shot id "+key)
        ids.add(key)
        for field in ["start","end","accent","source_frame"]:
            z[field] = int(z[field])
        start,end = z["start"], z["end"]
        check(start==last and start<=z["accent"]<end<=count, f"Gap, overlap, empty shot or accent outside {key}")
        check(z["source_frame"]>=0,"Negative source frame in "+key)
        last = end
        plate = z["plate"]
        if not plate:
            if require_plates:
                raise ValueError("Assign media in shots.csv for "+key)
            continue
        p = inside(root,plate)
        check(p.suffix.lower() in (".png",".jpg",".jpeg",".mov",".mp4"),"Expected an image or a movie")
        z["plate"] = p.relative_to(root).as_posix()
        if not p.is_file():
            if require_plates:
                raise FileNotFoundError(p)
            print("Guide only. Plate not present for", key)
            z["plate"] = ""
            continue
        if p not in sizes:
            sizes[p] = video_info(p)
        v = sizes[p]
        if p.suffix.lower() in (".mp4",".mov"):
            check(Fraction(v["avg_frame_rate"])==fps and Fraction(v["r_frame_rate"])==fps, "Plate cadence "+plate)
            check(int(v.get("nb_frames",0))>=end-start+z["source_frame"],"Plate too short at "+key)
        else:
            check(z["source_frame"]==0,"Stills have no source frame offset")
    check(last==count,"Last shot must end at "+str(count))
    cues = read_json(root/"cues.json")
    previous = -1
    for cue in cues:
        check(isinstance(cue.get("frame"),int) and previous<=cue["frame"]<count
              and cue["frame"]>=0 and isinstance(cue.get("text"),str), "Invalid or unsorted cue")
        previous=cue["frame"]
    track_file = root/"Pass"/"points.json"
    points = read_json(track_file) if track_file.is_file() else []
    if points:
        import math
        check(len(points)==count,"Use one [x,y,intensity] per global frame")
        for p in points:
            check(len(p)==3 and all(isinstance(x,(int,float)) and math.isfinite(x) for x in p) and 0<=p[2]<=1,
                  "Invalid camera projection")
    return dict(fps=float(fps),frames=count,file=data["file"],shots=rows,cues=cues,points=points)


def build(a):
    root = a.folder.resolve()
    data = project(root,a.require_plates)
    name = a.name
    check(re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]{0,35}", name),"Use a short alphanumeric revision name")
    out=root/(name+".jsx")
    if any((root/(name+ext)).exists()for ext in [".aep",".jsx",".mp4",".mov","_Err.aep"]):
        raise FileExistsError("Use a new --name")
    data["name"]=name
    data["exercise"]=read_json(root/"score.json").get("exercise","")
    template=(HERE/"timeline.jsxinc").read_text("utf8")
    check(template.count("/*EDIT_DATA*/null")==1,"Timeline template must have exactly one input slot")
    body=template.replace("/*EDIT_DATA*/null",json.dumps(data,ensure_ascii=True,separators=(",",":"),allow_nan=False))
    with out.open("x",encoding="utf-8-sig") as f:
        f.write(body)
    print("Wrote",out)
    print("In a new empty AE project run this script. No render was started.")


def mux(a):
    """Join the full picture to the reference mix once, then check the exported file."""
    from review import inspect, probe
    folder=a.folder.resolve()
    data=project(folder)
    movie=a.movie.resolve()
    out=a.output.resolve()
    check(out.suffix.lower()==".mp4" and out.parent.is_dir(),"Choose an existing folder and a new MP4 name")
    report=folder/"Review"/(out.stem+".json")
    check(not any(f.exists() for f in [out, report,report.with_suffix(".csv")]),"Output or review already exists")
    video,base,pts=probe(movie)
    score=read_json(folder/"score.json")
    rate=Fraction(score["fps"])
    check(len(pts)==score["frames"],"Check picture duration first")
    check(all(abs(float(pts[i]*base)-float(i/rate))<=max(float(base)*.55,.00003)
              for i in range(len(pts))),"Check picture timestamps first")
    source=inside(folder,data["file"])
    # Keep all video samples intact. Put only vetted shot IDs in chapter metadata.
    with TemporaryDirectory(dir=out.parent) as temp:
        meta=Path(temp)/"edit.ffmetadata"
        with meta.open("w",encoding="utf8") as h:
            h.write(";FFMETADATA1\n")
            for shot in data["shots"]:
                h.write(f"[CHAPTER]\nTIMEBASE={rate.denominator}/{rate.numerator}\n")
                h.write(f"START={shot['start']}\nEND={shot['end']}\ntitle={shot['id']}\n")
        target=Path(temp)/out.name
        subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-n","-i",str(movie),"-i",str(source),
           "-f","ffmetadata","-i",str(meta),"-map","0:v:0","-map","1:a:0","-map_metadata","2",
           "-map_chapters","2","-c:v","copy","-c:a","aac","-b:a","320k",
           "-ar","48000","-af","volume="+str(a.gain)+"dB",
           "-video_track_timescale",str(rate.numerator if rate.denominator>1 else rate.numerator*1000),
           "-movflags","+faststart",str(target)],check=True)
        labels=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_chapters","-of","json",str(target)]))["chapters"]
        check(len(labels)==len(data["shots"]) and all(
              chapter.get("tags",{}).get("title")==shot["id"]
              and abs(float(chapter["start_time"])-float(shot["start"]/rate))<.0011
              for chapter,shot in zip(labels,data["shots"])),"Exported chapter names or times changed")
        inspect(folder,target,report)
        target.rename(out)
    print("Saved",out)


def remember(a):
    folder=a.folder.resolve()
    path=folder/"lessons.jsonl"
    score=read_json(folder/"score.json")
    check(0<=a.frame<score["frames"],"Frame outside this recording")
    tags=sorted({x.strip().casefold() for x in a.tags.split(",") if x.strip()})
    check(tags,"At least one tag")
    check(all(s.strip() for s in [a.problem,a.change,a.evidence,a.exception]),"Keep concrete evidence and a counterexample")
    lesson=dict(date=datetime.now(timezone.utc).date().isoformat(), frame=a.frame, fps=score["fps"],
                tags=tags, problem=a.problem,change=a.change,evidence=a.evidence,
                exception=a.exception,status=a.status)
    with path.open("a",encoding="utf8") as f:
        f.write(json.dumps(lesson,ensure_ascii=False)+"\n")
    print("Recorded",path.name,a.frame)


def recall(a):
    keys={t.strip().casefold()for t in a.tags.split(",") if t.strip()}
    hits=[]
    if not (1<=a.limit<=1000):
        raise ValueError("Choose --limit 1..1000")
    inputs=a.inputs or [HERE.parent/"references"/"lessons.jsonl"]
    for f in inputs:
        path=f/"lessons.jsonl" if f.is_dir() else f
        for line in path.read_text("utf-8-sig").splitlines():
            if not line.strip():
                continue
            z=json.loads(line)
            n=len(set(z["tags"]) & keys)
            if n or not keys:
                hits.append((n,z))
    hits.sort(key=lambda pair:pair[0],reverse=True)
    print(json.dumps([k for _,k in hits[:a.limit]],ensure_ascii=False,indent=2))


def main():
    p=argparse.ArgumentParser(description="From an audio edit to a reviewed music video")
    sub=p.add_subparsers(dest="cmd",required=True)
    for cmd in ["new","demo","build","check","board","apply","review","mux","learn","recall"]:
        sp=sub.add_parser(cmd)
        if cmd!="recall":
            sp.add_argument("folder",type=Path)
        if cmd in ("new","demo"):
            sp.add_argument("--fps",default="60")
        if cmd=="new":
            sp.add_argument("--audio",type=Path,required=True)
            sp.add_argument("--lrc",type=Path)
            sp.add_argument("--bpm",type=float)
            sp.add_argument("--first-beat",type=Decimal)
            sp.add_argument("--beats",type=Path,help="CSV column seconds, one observed beat per row")
        if cmd in ("build","check"):
            sp.add_argument("--require-plates",action="store_true")
        if cmd=="board":
            sp.add_argument("--name",default="Board")
            sp.add_argument("--movie",type=Path)
        if cmd=="apply":
            sp.add_argument("patch",type=Path)
        if cmd=="build":
            sp.add_argument("--name",default="Assembly")
        if cmd=="mux":
            sp.add_argument("movie",type=Path)
            sp.add_argument("output",type=Path)
            sp.add_argument("--gain",type=float,default=-1.5)
        if cmd=="review":
            sp.add_argument("movie",type=Path)
            sp.add_argument("--report",type=Path)
        if cmd=="learn":
            sp.add_argument("--frame",required=True,type=int)
            for field in ("tags","problem","change","evidence","exception"):
                sp.add_argument("--"+field,required=True)
            sp.add_argument("--status",choices=["hypothesis","tested","retested","limited"],default="tested")
        if cmd=="recall":
            sp.add_argument("inputs",type=Path,nargs="*",help="Lesson file(s) or project folders. Defaults to the included casebook.")
            sp.add_argument("--tags",default="")
            sp.add_argument("--limit",type=int,default=8)
    a=p.parse_args()
    if a.cmd in ("new","demo"):
        create(a)
    elif a.cmd=="check":
        d=project(a.folder,a.require_plates)
        print(f"OK {len(d['shots'])} shots, {d['frames']} frames. {len(d['cues'])} cues")
    elif a.cmd in ("board","apply"):
        import board
        if a.cmd=="board":board.build(a.folder,a.name,a.movie,COLUMNS)
        else:board.apply(a.folder,a.patch,COLUMNS)
    elif a.cmd=="build":
        build(a)
    elif a.cmd=="mux":
        check(-48<=a.gain<=12,"Check the mix gain")
        mux(a)
    elif a.cmd=="review":
        from review import inspect
        inspect(a.folder, a.movie, a.report)
    elif a.cmd=="learn":
        remember(a)
    else:
        recall(a)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError,KeyError,ZeroDivisionError,subprocess.CalledProcessError) as exc:
        print("Error:",exc,file=sys.stderr)
        sys.exit(2)
