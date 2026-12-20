"""A local shot board. Export a JSON patch; review it before applying it to a project."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import quote

import numpy as np

from score import pcm,read_table,read_json,sound_id,table


def checksum(b):
    return hashlib.sha256(b).hexdigest()


def build(folder, name, movie, schema):
    import mv
    base=folder.resolve()
    mv.project(base)
    if not re.fullmatch("[A-Za-z][A-Za-z0-9_-]{0,31}",name):
        raise ValueError("Use a short letter-first board name")
    file=base/(name+".html")
    if file.exists():
        raise FileExistsError("Choose a new board version")
    s=read_json(base/"score.json")
    sound=pcm(mv.inside(base,s["file"]))
    # Reduce to 50 peak measurements per second. Include the last partial window.
    width=960
    amps=np.maximum(np.abs(sound[:,0].astype(np.int32)),np.abs(sound[:,1].astype(np.int32)))
    peaks=np.maximum.reduceat(amps,np.arange(0,len(amps),width))
    peaks=np.round(255*np.sqrt(peaks/32768.)).astype("u1").tolist()
    rows=read_table(base/"shots.csv")
    for row in rows:
        for key in ("start","end","accent","source_frame"):
            row[key]=int(row[key])
    audio=quote(s["file"])
    media=audio
    if movie:
        movie=movie.resolve()
        if not movie.is_file() or not movie.is_relative_to(base) or movie.suffix.lower() not in (".mp4",".webm"):
            raise ValueError("Use a local MP4 or WebM inside this project")
        media=quote(movie.relative_to(base).as_posix())
    data=dict(schema=1,name=name,number=s["frames"],rate=s["fps"],seconds=len(sound)/48000,
              audio=audio,media=media,video=bool(movie),peaks=peaks,
              source=sound_id(sound),edit=checksum((base/"shots.csv").read_bytes()),
              shotKeys=schema,shots=rows,cues=read_json(base/"cues.json"),
              beats=[int(t["frame"]) for t in read_table(base/"events.csv") if t["event"]=="beat"],
              estimate=s["grid"].get("basis"),title=s.get("exercise",""))
    blob=json.dumps(data,ensure_ascii=True,separators=(",",":"),allow_nan=False)
    # No markup supplied by the music, cue sheet or editor enters the document tree as HTML.
    blob=blob.replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")
    template=Path(__file__).with_name("board.html").read_text("utf8")
    if template.count("/*LOCAL_BOARD*/null")!=1:raise ValueError("Missing data slot")
    with file.open("x",encoding="utf8")as h:
        h.write(template.replace("/*LOCAL_BOARD*/null",blob))
    print(file)


def apply(folder, patch, columns):
    import mv
    base=folder.resolve()
    target=base/"shots.csv"
    if target.is_symlink():
        raise ValueError("Keep shots.csv in the project itself")
    current=target.read_bytes()
    edits=read_json(patch)
    if not isinstance(edits,dict) or edits.get("schema")!=1:
        raise ValueError("Choose a board export")
    if edits.get("edit")!=checksum(current):
        raise ValueError("shots.csv changed since this board was made. Reconcile the two versions first.")
    mix=pcm(mv.inside(base,read_json(base/"score.json")["file"]))
    if edits.get("source")!=sound_id(mix):
        raise ValueError("This edit belongs to another soundtrack")
    lines=edits.get("shots")
    if not isinstance(lines,list) or not lines:raise ValueError("Empty shot list")
    for row in lines:
        if not isinstance(row,dict) or set(row)!=set(columns):
            raise ValueError("Unknown edit columns")
        for key in ("start","end","accent","source_frame"):
            if type(row[key]) is not int:raise ValueError("Use integer frames in the board")
        for key in ("id","action","in_anchor","out_anchor","reason","plate"):
            v=row[key]
            if not isinstance(v,str) or "\0" in v or len(v)>4000:
                raise ValueError("Invalid shot text")
    mv.project(base,override=[dict(r)for r in lines])
    snapshot=mv.inside(base,"Versions/shots-"+checksum(current)[:16]+".csv")
    snapshot.parent.mkdir(exist_ok=True)
    if not snapshot.exists():
        with snapshot.open("xb")as h:h.write(current)
    if snapshot.read_bytes()!=current:
        raise ValueError("Version conflict")
    with tempfile.TemporaryDirectory(dir=base)as tmp:
        new=Path(tmp)/"shots.csv"
        table(new,lines,columns)
        if target.read_bytes()!=current:
            raise ValueError("Another edit arrived during validation")
        os.replace(new,target)
    print("Applied",len(lines),"shots. Previous edit preserved as",snapshot.name)
