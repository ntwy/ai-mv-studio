"""Detect edit, sync and projection mistakes in a delivered file.
Luma flags are inspection hints. They cannot certify photosensitivity safety.
"""
from __future__ import annotations
from fractions import Fraction
from pathlib import Path
import json
import math
import subprocess as sp

import numpy as np

from score import SR, sound_id, fps_value, pcm, read_json, read_table, table, write_json


def probe(media):
    raw = sp.check_output(["ffprobe","-v","error","-select_streams","v:0",
          "-show_frames","-show_streams","-show_entries",
          "stream=width,height,time_base,avg_frame_rate:frame=best_effort_timestamp",
          "-of","json",str(media)])
    info = json.loads(raw)
    if not info.get("streams"):
        raise ValueError("No video stream")
    if not info.get("frames"):
        raise ValueError("No video frames")
    v=info["streams"][0]
    base=Fraction(v["time_base"])
    pts=[int(fr["best_effort_timestamp"]) for fr in info["frames"]]
    return v, base, np.array(pts,dtype="int64")


def decoded(media):
    """Timestamps relative to the original container epoch. Keep a deliberate late start."""
    av=sp.check_output(["ffprobe","-v","error","-select_streams","a:0","-show_entries",
                  "stream=start_time,sample_rate,channels,duration","-of","json",str(media)])
    streams=json.loads(av)["streams"]
    if not streams:
        raise ValueError("Missing audio")
    args=["ffmpeg","-nostdin","-v","error","-xerror","-copyts","-i",str(media),"-map","0:a:0",
          "-vn","-af","aresample=48000:async=1:first_pts=0","-ac","2","-f","s16le","-"]
    return streams[0], np.frombuffer(sp.check_output(args),"<i2").reshape(-1,2)


def correlation(a,b,i,n,margin):
    """Normalized cross-correlation in a window. Positive lag means the movie is late."""
    # Compare the strongest stereo dimension as well as the sum to handle out-of-phase material.
    block=a[i:i+n].astype("f")
    if len(block)<n or n<128:
        return None
    s=block.mean(axis=1)
    ch=-1
    if np.std(s)<.35*np.std(block):
        ch=int(np.argmax(np.std(block,axis=0)))
        s=block[:,ch]
    s=s.astype("d")-np.mean(s)
    if np.sqrt(s@s/n)<30:
        return None
    j=max(0,i-margin)
    region=b[j:i+n+margin].astype("d")
    z=region.mean(axis=1) if ch==-1 else region[:,ch]
    if len(z)<n:
        return None
    size=1<<(len(z)+n-2).bit_length()
    xy=np.fft.irfft(np.fft.rfft(z,size)*np.fft.rfft(s[::-1],size),size)[n-1:len(z)]
    def win(v):
        c=np.r_[0,np.cumsum(v)]
        return c[n:]-c[:-n]
    energy=np.maximum(1.0,win(z*z)-win(z)**2/n)
    c=xy/np.sqrt(energy*(s@s))
    # Prefer a close alignment if a sustained pure tone has many nearly equal peaks.
    best=int(np.argmax(c))
    ties=np.flatnonzero(c>=c[best]-.00001)
    ix=int(ties[np.argmin(abs(ties+j-i))])
    other=np.where(abs(np.arange(len(c))-ix)>round(.005*SR),c,-2).max()
    return dict(at_seconds=round(i/SR,6),lag_samples=int(ix+j-i),
                similarity=round(float(c[ix]),6),ambiguous=bool(other>=c[ix]-.003))


def test_audio(ref,got):
    n=min(round(SR*1.65),len(ref)//3)
    if n<128:
        return []
    count=min(9,max(3,math.ceil(len(ref)/SR/30)))
    # Keep both timing directions searchable near the first and last windows.
    # Otherwise a late track can look early on the last note of a trimmed export.
    guard=min(int(SR*.35),max(0,(len(ref)-n)//4))
    points=np.linspace(guard,len(ref)-n-guard,count).round().astype(int)
    results=[]
    for i in points:
        x=correlation(ref,got,int(i),n,int(SR*.35))
        if x is not None:
            results.append(x)
    return results


def picture(media):
    w,h=160,90
    rows=[]
    prev=None
    hold=0
    holds=[]
    changes=[]
    with sp.Popen(["ffmpeg","-nostdin","-xerror","-v","error","-i",str(media),"-map","0:v:0","-vf",
                   f"scale={w}:{h}:flags=area,format=gray","-fps_mode","passthrough",
                   "-f","rawvideo","-"], stdout=sp.PIPE) as proc:
        while True:
            raw=proc.stdout.read(w*h)
            if not raw:
                break
            if len(raw)!=w*h:
                raise ValueError("Incomplete frame")
            a=np.frombuffer(raw,"u1").astype("f")
            k=len(rows)
            delta=0.
            y=float(a.mean())
            if prev is not None:
                delta=float(np.mean(abs(a-prev)))
                if delta<.20:
                    hold+=1
                else:
                    if hold:
                        holds.append((k-hold-1,k))
                    hold=0
                if abs(y-rows[-1]["luma"])>40:
                    changes.append(k)
            rows.append(dict(frame=k,luma=round(y,3),delta=round(delta,3),
                        dark=round(float(np.mean(a<10)),4),bright=round(float(np.mean(a>245)),4)))
            prev=a
        if proc.wait():
            raise ValueError("Movie decode failed")
    if hold:
        holds.append((len(rows)-hold-1,len(rows)))
    return rows,holds,changes

def inspect(folder, movie, report=None):
    root=Path(folder).resolve()
    movie=Path(movie).resolve()
    out=Path(report) if report else root/"Review"/(movie.stem+".json")
    csv=out.with_suffix(".csv")
    if out.suffix.lower()!=".json" or out.exists() or csv.exists():
        raise ValueError("Choose a new --report NAME.json")
    score=read_json(root/"score.json")
    fps=fps_value(score["fps"])
    v,base,pts=probe(movie)
    errors=[]
    warnings=[]
    count=len(pts)
    expected=score["frames"]
    if count!=expected:
        errors.append("Frame count")
    clock=np.arange(count,dtype="f8")/float(fps)
    drift=pts*float(base)-clock
    tolerance=max(0.00003,float(base)*.55)
    if np.max(abs(drift))>tolerance or np.any(np.diff(pts)<=0):
        errors.append("Presentation timestamps")
    audio,signal=decoded(movie)
    ref=pcm(root/"Audio"/"Mix.wav")
    if len(ref)!=score["samples"] or ("pcm_sha256" in score and score["pcm_sha256"]!=sound_id(ref)):
        errors.append("Reference changed")
    if abs(len(signal)-len(ref))>max(2048,math.ceil(SR/fps)):
        errors.append("Audio duration")
    sync=test_audio(ref,signal)
    if not sync:
        warnings.append("Insufficient signal for sync checks")
    elif any(t["ambiguous"] for t in sync):
        warnings.append("Several similar audio matches. Listen for alignment")
    if sync and min(t["similarity"] for t in sync)<.90:
        errors.append("Mismatch against reference audio")
    if any(abs(t["lag_samples"])>max(2,round(SR/float(fps)*.25)) and not t["ambiguous"] for t in sync):
        errors.append("Audio alignment outside one quarter frame")
    rows,holds,changes=picture(movie)
    if len(rows)!=count:
        errors.append("Inconsistent decode counts")
    cuts=read_table(root/"shots.csv")
    review_cuts=[]
    for s in cuts:
        i=int(s["start"])
        if i<len(rows):
            review_cuts.append(dict(shot=s["id"],frame=i,delta=rows[i]["delta"]))
    long_holds=[dict(start=i,end=j) for i,j in holds if j-i>=max(3,round(float(fps)*.35))]
    clusters=[f for i,f in enumerate(changes) if i>=3 and f-changes[i-3]<float(fps)]
    report=dict(schema=1,frames=count,expected_frames=expected,fps=str(fps),
                size=[v["width"],v["height"]],max_pts_error_ms=round(float(np.max(abs(drift)))*1000,5),
                audio=audio,decoded_samples=len(signal),reference_samples=len(ref),sync=sync,
                cut_changes=review_cuts,holds=long_holds,global_luma_jumps=changes,
                rapid_luma_jumps=clusters,errors=errors,warnings=warnings,
                note="Inspect the candidate frames by eye at speed. No flash safety guarantee.")
    out.parent.mkdir(exist_ok=True,parents=True)
    write_json(out,report)
    table(csv,rows,["frame","luma","delta","dark","bright"])
    print(out.name,count,"frames,",len(sync),"audio comparisons,",len(long_holds),
          "held ranges,",len(changes),"large luma steps,",len(clusters),"in clusters")
    for warning in warnings:
        print("Review",warning)
    if errors:
        raise ValueError(", ".join(errors))
