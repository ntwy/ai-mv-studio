"""Tidal Study. Newly synthesized notes, a missing beat and a tempo change.
This score is separate from the commissioned film and has no sampled recordings.
"""
from math import pi
import wave

import numpy as np

from score import SR, table, write_json, to_frame


def beats():
    return [.25 + i*.5 for i in range(8)] + [4.75 + i*.625 for i in range(8)] + [9.75]


def compose(dst):
    rng = np.random.default_rng(207)
    y = np.zeros((12*SR, 2), dtype="f")

    def note(t, midi, power, seconds, kind, side=.15):
        i = round(t * SR)
        t = np.arange(min(len(y)-i, round(seconds*SR))) / SR
        w = 2*pi*440*2**((midi-69)/12)
        attack = .005
        if kind == "bar":
            a = sum(v*np.sin(w*r*t+.03*np.sin(23*t))*np.exp(-t*d)
                    for r,v,d in [(1,1,2.8),(2.013,.4,5),(3.96,.18,7),(6.08,.11,8)])
            a += rng.normal(size=len(t))*.08*np.exp(-45*t)
            attack = .001
        elif kind == "hull":
            a = (np.sin(w*t)+.22*np.sin(w*t*2.005)+.06*np.sin(w*t*3.02))*np.exp(-2*t)
            attack = .035
        elif kind == "kick":
            a = np.sin(2*pi*48*t+9.1*(1-np.exp(-38*t)))*np.exp(-14*t)
            attack = .0004
        elif kind == "spray":
            a = np.diff(rng.normal(size=len(t)+1)) * np.exp(-75*t)
            attack = .0002
        else:
            a = (.7*np.sin(w*t+.25*np.sin(16*t))+.26*np.sin(1.498*w*t))
            a *= np.sin(np.linspace(0, pi, len(t)))**2
        a *= power * (1 - np.exp(-t / attack)) * np.clip((t[-1]-t)/.035,0,1)
        y[i:i+len(a),:] += a[:,None] * np.sqrt([.5-.5*side,.5+.5*side])

    tones = [65,72,76,79,71,72,60,67,62,69,74,77,81,72,67,62,60]
    for k,(t,key) in enumerate(zip(beats(),tones)):
        note(t,key,.48 if k%4==0 else .31,1.72 if k!=7 else .42,"bar",.51*np.sin(k*1.9))
        note(t,0,.088,.08,"spray",.61*(-1)**k)
        if k%2==0:
            note(t,0,.54,.5,"kick",0)
            note(t,[41,36,35,36,38,34,41,43,36][k//2],.39,1.18,"hull",-.05)
        if k not in (7,15,16):
            note(t+(.25 if k<8 else .3125),0,.026,.09,"spray",-.6*(-1)**k)
    for t,pitch in [(.02,60),(1.91,59),(4.64,62),(6.83,65),(9.03,60)]:
        note(t,pitch,.21,2.57,"tide",-.64)
        note(t+.048,pitch+7,.18,2.61,"tide",.54)
    for d,gain in [(.173,.14),(.289,.117),(.51,.061)]:
        n = round(d*SR)
        y[n:] += y[:-n,::-1] * gain
    y *= .81/max(.001, float(np.max(np.abs(y))))
    y[round(4.1*SR):round(4.36*SR)] *= np.linspace(1,.13,round(4.36*SR)-round(4.1*SR))[:,None]
    y[round(4.36*SR):round(4.72*SR)] *= np.linspace(.13,1,round(4.72*SR)-round(4.36*SR))[:,None]
    y[-SR:] *= np.linspace(1,0,SR)[:,None]**2
    with wave.open(str(dst), "wb") as f:
        f.setparams((2,2,SR,0,"NONE","not compressed"))
        f.writeframes(np.round(y*32767).astype("<i2").tobytes())
    table(dst.parent.parent/"manual-beats.csv",
          [dict(seconds=f"{t:.5f}") for t in beats()], ["seconds"])


def edit(fps):
    """Original audiovisual study. Four distinct shots, one moving object."""
    scenes = [
        ("A",0,2.25,.25,"A brass horizon before sunrise","edge of the sun","edge-on lens","Strike the first bar."),
        ("B",2.25,4.75,3.75,"Follow the rising lens through the fins","edge-on lens","empty socket","Hold over the missing attack."),
        ("C",4.75,9.75,7.25,"The lens splits one sun into many","empty socket","two horizons","The return is slower, let it breathe."),
        ("D",9.75,12,9.75,"Wait until the tide becomes a single line","two horizons","sunset","No new cuts during the decay.")
    ]
    return [dict(id=k,start=to_frame(round(a*SR),fps),end=to_frame(round(b*SR),fps),
                 accent=to_frame(round(c*SR),fps),action=act,in_anchor=x,out_anchor=z,
                 reason=why,plate="Pass/Tide.mov",source_frame=to_frame(round(a*SR),fps))
            for k,a,b,c,act,x,z,why in scenes]


def cues(dst, fps):
    marks = [(.25,"01    TIDAL STUDY"), (2.25,"02    THE ASCENT"),
             (4.75,"03    REFRACTION"), (9.75,"04    STILL WATER")]
    write_json(dst, [dict(frame=to_frame(round(p*SR),fps),text=s) for p,s in marks])
