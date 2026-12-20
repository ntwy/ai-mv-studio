"""Postmark / Night Mail. An independent instrumental timing score.
Everything audible is synthesized here with NumPy and SciPy. No audio input,
impulse response, sample library or transcription of the original recording is used.
Run in the installed study project. Positions on screen take precedence over a click.
"""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
import argparse
from math import pi
import json
import wave

import numpy as np
from scipy import signal

from edit import blocks

SR = 44100
TOTAL = 11425792
STEP = 735
ROOT = Path(__file__).resolve().parents[1]
TAU = 2 * pi

# Four voices, written bottom up. A, G and D remain common tones over changing roots.
HARMONY = {
    "dm":(38,57,60,65,76),
    "g": (31,55,62,65,69),
    "c": (36,55,59,64,74),
    "f": (29,53,57,64,67),
    "bb":(34,53,57,62,72),
    "eb":(39,55,62,65,70),
    "a": (33,55,61,64,70),
    "e": (28,55,59,62,65),
    "b": (35,53,57,62,76),
    "as":(33,55,62,64,69),
    "d": (26,54,57,64,74),
}
# Each chapter spans a fixed number of hand-placed measures. Play the clock
# through the rhythm change instead of quantizing cuts to a global tempo.
BARS = [
    "dm dm bb f g g as a",
    "dm dm f f eb eb g g as a",
    "bb g dm dm eb g as a",
    "dm f bb e eb g as a",
    "bb g dm c b bb as a",
    "dm dm bb bb f c eb eb",
    "g g dm f bb bb a a",
    "dm dm f g eb eb as a",
    "dm f g c bb e as a",
    "dm dm bb f e e as a",
    "bb g dm f eb g as a",
    "dm f bb g dm c eb a",
    "bb g dm f eb e as a",
    "dm dm f f g eb as as",
    "bb bb g g e e as a",
    "dm f bb g dm c eb as",
    "bb bb g g as as dm dm dm dm",
]
# Negative space in the writing is deliberate. At 17 the last two bars are silent.
LEVELS = [
# reed  glass  bass  kit   speed
 (.45, .69, .28, .02, 1),(.54, .48, .58, .35, 2),
 (.55, .73, .63, .47, 3),(.66, .63, .74, .69, 3),
 (.74, .74, .81, .84, 4),(.68, .46, .45, .07, 1),
 (.44, .35, .72, .63, 2),(.57, .61, .59, .44, 2),
 (.63, .65, .91, .89, 4),(.38, .71, .39, .05, 2),
 (.51, .85, .49, .32, 4),(.74, .61, .99, .93, 4),
 (.69, .68, .98,1.00, 4),(.57, .51, .39, .17, 2),
 (.65, .58, .35, .02, 1),(.86, .73, .91, .81, 4),
 (.44, .53, .27, .00, 1),
]

def filt(x, hz, band="lowpass", order=2):
    return signal.sosfilt(signal.butter(order,hz,fs=SR,btype=band,output="sos"),x).astype("f")

def timebase(secs):
    return np.arange(max(2,round(SR*secs)), dtype="f")/SR

def stop(x,duration=.018):
    n=min(len(x),round(duration*SR))
    x[-n:]*=np.linspace(1,0,n,dtype="f")**2
    return x

def hz(note):
    return TAU*440*2**((note-69)/12)

class Orchestra:
    def __init__(self):
        self.rng=np.random.default_rng(922)
        self.mix=np.zeros((TOTAL,2),"f")
        self.send=np.zeros_like(self.mix)
        self.cache={}
        self.events=[]
    def sound(self,kind,note,d):
        # A short physical model for the contact noise and decaying modes of each idiophone.
        d=round(d,2)
        ident=(kind,note,d)
        if ident in self.cache:return self.cache[ident]
        t=timebase(d)
        w=hz(note)
        x=w*t
        noise=self.rng.standard_normal(len(t),dtype=np.float32)
        if kind=="key":
            modes=[(1.,.61,1.63),(1.0015,.35,2.5),(2.007,.32,3.8),(3.04,.16,6.),(4.09,.085,8.),(5.13,.051,14.)]
            body=sum(v*np.sin(x*f+.071*np.exp(-25*t)*np.sin(x*3.27))*np.exp(-t*q) for f,v,q in modes)
            y=body+.14*filt(noise,2800)*np.exp(-54*t)
            y*=1-np.exp(-448*t)
        elif kind=="bell":
            y=sum(v*np.sin(x*f)*np.exp(-t*q)for f,v,q in
                  [(1,.62,1.5),(1.003,.27,.89),(2.71,.19,1.7),(4.31,.14,2.35),(6.48,.064,3.9),(8.71,.04,4.1)])
            y*=1-np.exp(-880*t)
        elif kind=="glass":
            y=(np.sin(x+.251*np.sin(x*3.91)*np.exp(-7*t))+.25*np.sin(x*2.005))*np.exp(-6*t)
            y*=1-np.exp(-670*t)
        elif kind=="bow":
            vib=.079*np.sin(31.6*t)+.08*np.sin(4.7*t)
            y=sum(v*np.sin(x*k+vib*k)*np.exp(-t*.11*k)for k,v in [(1,.55),(2,.21),(3,.13),(4,.08),(5,.064),(7,.035)])
            y+=.39*np.sin(x*1.003-vib)+.27*np.sin(x*.997-vib*.19)
            y+=.22*filt(noise,[220,3500],"bandpass")
            y*=np.maximum(0,np.sin(pi*t/d))**1.65
        elif kind=="whistle":
            # The breath arrives roughly ten milliseconds before the stable pitch.
            drift=.236*np.sin(31*t)*np.minimum(1,t*5)+.042*np.sin(23.1*t)
            tone=x+drift+1.49*np.exp(-21*t)
            y=.58*np.sin(tone)+.2*np.sin(2*tone+.47)+.145*np.sin(3*tone-.32)
            y+=.16*np.sin(x*1.004+drift*.26)
            y+=.18*filt(noise,[1700,3100],"bandpass")
            y*=np.minimum(1,t/.075)*np.maximum(0,np.sin(pi*t/d))**.41
        elif kind=="rivet":
            y=sum(.205*np.sin(x*v+1.41*np.sin(x*.5)*np.exp(-61*t))*np.exp(-t*h) for v,h in
                  [(1,17),(2.07,24),(3.65,34),(6.22,61)])
            y+=filt(noise,[1100,3400],"bandpass")*.16*np.exp(-34*t)
            y*=1-np.exp(-2401*t)
        elif kind=="arch":
            # A small chorus which gathers weight during a single bow.
            v=.156*np.sin(27*t+.09*np.sin(8*t))+.123*np.sin(6*t)
            y=sum(np.sin(x*k+k*v)/k for k in range(1,10))
            y+=.38*sum(np.sin(x*k*.996+k*v*.53)/k for k in range(1,6))
            y=filt(y,4750)
            y*=np.maximum(0,np.sin(pi*t/d))**1.11
        elif kind=="bass":
            y=np.tanh(1.23*np.sin(x)+.26*np.sin(x*2.001)+.12*np.sin(x*3.))
            y*=np.exp(-1.87*t)*(1-np.exp(-55*t))
        elif kind=="swell":
            y=filt(noise,[173,1831],"bandpass")
            y+=.071*np.sin(x*.99)+.079*np.sin(x*2)
            y*=np.sin(pi*t/d)**2
        elif kind=="kick":
            y=(np.sin(2*pi*46*t+13.81*(1-np.exp(-39*t)))+.062*noise*np.exp(-70*t))
            y*=np.exp(-12*t)*(1-np.exp(-3800*t))
        elif kind=="brush":
            y=(filt(noise,[1700,8900],"bandpass")+.36*np.sin(1224*t+1.1*np.sin(491*t)))*np.exp(-19*t)
            y+=.17*filt(noise,[520,4700],"bandpass")*np.exp(-11*t)
        elif kind=="tick":
            y=(filt(noise,6140,"highpass")+.26*np.sin(24116*t))*np.exp(-72*t)
        elif kind=="paper":
            y=filt(noise,[760,8900],"bandpass")*(.1+.36*np.sin(t*40.15)**4)
            y*=np.maximum(0,np.sin(pi*t/d))**1.72
        elif kind=="rail":
            y=sum(.14*np.sin(x*r)*np.exp(-t*e)for r,e in [(1,30),(2.57,18),(6.52,16),(8.13,15),(9.9,24)])
            y+=.58*filt(noise,[513,4190],"bandpass")*np.exp(-31*t)
        else:
            raise KeyError(kind)
        y=stop(y.astype("f"),min(.25*d,.65 if kind in ["bell","bow","key"] else .07))
        self.cache[ident]=y
        return y
    def hit(self,frame,kind,note,gain,d,pan=0,wet=.12,back=False):
        pos=int(round(frame*STEP))
        if gain<.001 or pos>=TOTAL:return
        s=self.sound(kind,note,d)
        if back:s=s[::-1]
        start=max(pos,0)
        end=min(pos+len(s),TOTAL)
        if end<=start:return
        y=s[start-pos:end-pos,None]*gain*np.sqrt(np.array([(1-pan)*.5,(1+pan)*.5],"f"))
        self.mix[start:end]+=y
        if wet:self.send[start:end]+=wet*y
        self.events.append((round(frame,3),kind,note,round(gain,3)))
    def score(self):
        for index,(a,b,tag,en,ja) in enumerate(blocks):
            c=index+1
            chords=BARS[index].split()
            sustained,keys,bass,kit,density=LEVELS[index]
            bar=(b-a)/len(chords)
            for j,chord in enumerate(chords):
                down=a+j*bar
                if (c==17 and j>=8) or (c==14 and j==6):continue
                notes=HARMONY[chord]
                base=notes[0]
                sec=bar/60.
                # Defer the marimba in the well. A held chord spans the loss of the envelope.
                air=c in (6,15,17)
                gain=.69 if air else 1.
                for k,pitch in enumerate(notes[1:]):
                    self.hit(down-bar*.41+k*.73,"bow",pitch,.136*sustained*(1.-.088*k),
                             sec*1.81,(-1)**k*(.41+.09*k),.45)
                self.hit(down,"bass",base,.43*bass,sec*.94,0,.18)
                if density>=3:
                    self.hit(down+bar*.62,"bass",base+12,.233*bass,.39,.02)
                if not(c==6 and j in (3,4)):
                    # Two descending close voices with the answer displaced by a sixth.
                    rhythm={1:[0,.61],2:[0,.3125,.625],3:[0,1/6,2/6,.5,.75],
                            4:[0,.125,.25,.375,.5,.6875,.75,.875]}[density]
                    pattern=[1,3,2,4,3,1,2,3]if j%2==0 else [4,3,2,3,1,4,2,1]
                    for i,frac in enumerate(rhythm):
                        p=notes[pattern[i]]+(12 if j%4==2 and i in (1,3)else 0)
                        side=(-1 if (j+c)%2 else 1)*(.29+.23*frac)
                        size=.28*keys*(1 if not i else .61+(i%3)*.083)
                        self.hit(down+bar*frac,"key" if i%3!=2 else "glass",p,size,
                                 1.38 if i%3!=2 else .56,side,.52)
                if j in [0,2,5,7] and c not in (6,7,10,14,15):
                    self.hit(down+(.75 if j==2 else .5)*bar,"bell",notes[3]+12,.095*keys,2.68,.27,.44)
                if c==6 and j in (2,3,4):continue
                for frac,z in [(0,1.),(.5,.87),(.8125,.46)]:
                    if z<.5 and (j%4!=3 or kit<.8):continue
                    self.hit(down+bar*frac,"kick",0,.589*kit*z,.44,0,.043)
                if kit>.2:
                    for i,frac in enumerate([.25,.75]):
                        self.hit(down+bar*frac+.63,"brush",0,.214*kit,.282,-.13,.26)
                    for i in range(8):
                        t=down+(i+(i%2)*.054)*bar/8
                        self.hit(t,"tick",0,(.044 if i%2 else .082)*kit,.106,(-1)**i*.57,.12)
                    if c in [7,9,12,13]:
                        for frac in [0,.375,.68,.75]:
                            self.hit(down+bar*frac,"rail",50,.186*kit,.28,frac*1.6-.73,.24)
                if j==len(chords)-1 and c not in (6,14,15,16,17):
                    self.hit(b-bar*.67,"swell",notes[1],.181+(kit*.208),sec*.67,.05,.55)
                if c in (4,5,9,11,12,13,16):
                    self.hit(down+.037*bar,"bow",base+19,.142*gain,sec,.14,.18)
        self.foley()
        self.counterpoint()
    def counterpoint(self):
        # Calls and replies move toward opposite windows of the carriage.
        calls=[(0,69,1.25),(1.5,76,.43),(2,75,1.8),(4.5,74,.73),
               (5.25,72,.63),(6.,67,1.66),(8,65,.68),(9,72,1.04),
               (10.25,69,.46),(10.75,67,.42),(11.5,64,2.1),(14.1,62,1.63)]
        answers=[(0,74,1.73),(1.75,72,.56),(2.5,70,1.3),(4.2,69,1.96),
                 (6.23,65,.68),(7.,64,.64),(7.75,62,2.98),(11,61,1.7),
                 (13,59,.66),(14,60,.72),(15,57,1.66)]
        for c,phrase,off,pan,step,amp in [
                (1,calls,0,-.21,2,.169),(3,answers,0,.28,1,.21),
                (4,calls,16,-.11,1,.21),(5,answers,0,.17,2,.24),
                (8,calls,0,.15,1,.177),(10,answers,16,-.14,1,.15),
                (12,calls,0,-.31,2,.238),(13,answers,0,.11,1,.26),
                (16,calls,0,-.12,1,.31),(16,answers,16,.04,1,.24)]:
            a,b=blocks[c-1][:2]
            beat=(b-a)/32
            for place,note,span in phrase:
                i=a+beat*(place*step+off)
                self.hit(i,"whistle",note,amp,beat*step*span/60,pan,.29)
                if c in (4,12,13,16):
                    self.hit(i+beat*.185,"arch",note-12,.119,beat*step*span/60,-pan,.41)
        for c in (4,5,7,9,12,13,16):
            a,b=blocks[c-1][:2]
            unit=(b-a)/128
            for j in range(32):
                tones=HARMONY[BARS[c-1].split()[j//4]]
                if c in (4,5):grid=[.15,1.23,3.09]
                elif c in (7,9):grid=[.12,1.69,2.82] if j%2 else [1.68]
                else:grid=[.04,.78,1.55,2.6] if j%4==3 else [.1,2.67]
                for k,t in enumerate(grid):
                    ix=(j*4+t)*unit+a
                    self.hit(ix,"rivet",tones[1+(j+k)%3]+12,.19 if k==0 else .11,.31,.59*(-1)**k,.19)
                if c in (5,9,13,16):
                    note=tones[[1,3,2,1][j%4]]
                    self.hit(a+(4*j-.61)*unit,"arch",note-12,.187,unit*5.32/60,.28*(-1)**j,.168)
            if c in (5,9,13):
                for k in range(15):
                    self.hit(b-unit*(14.5-k),"rivet",49+k//2,.069*(k/4+1),.17,.69-k*.083,.28)
        for at,midi in ((5167,81),(6178,72),(8403,69),(11757,61),(12448,86),(13217,74),(15106,62)):
            self.hit(at-148,"bell",midi,.133,148/60.,.27,.35,True)
            self.hit(at+4,"bow",midi-12,.219,2.64,-.43,.79)
        for k,f in enumerate((12803,12890,13005,13141,13217,13319,13525)):
            self.hit(f,"key",[72,65,64,62,69,70,64][k],.239,2.38,.48-.163*k,.72)
    def foley(self):
        hit=self.hit
        for i,f in enumerate((22,405,684,942,1246,1776,2065,2680,3313,3795,4720,5172,6387,6758,8403,8544,9597,10952,11433,11757,12524,13217,13586,13917,14219,14347,14802,15138)):
            hit(f-7,"paper",0,.17,.31,.58*(-1)**i,.19)
        for i,f in enumerate([1009,1097,1122,1149,1173]):
            hit(f,"rail",34,.48/(1+i*.19),.31,-.29+.08*i,.41)
            hit(f+13,"brush",0,.068,.38,-.27+.08*i,.31)
        hit(1025,"bell",88,.14,1.81,.52,.61)
        hit(1550,"key",81,.18,2.31,.41,.63,True)
        hit(5167,"rail",59,.369,.36,.4,.27)
        hit(5167,"paper",0,.49,.48,.22,.14)
        hit(5172,"glass",92,.11,.71,-.56,.56)
        for i,f in enumerate([8241,8249,8259,8475,8482,8489,10012,10021,10031,10898,10907,10916]):
            hit(f,"rail",50+(i%3)*5,.49,.32,(-1)**i*.44,.19)
        for f in [10926,10981,11092,11203,11314,11424,11535,11646,11687,11729,11757]:
            hit(f,"kick",0,.51,.58,0,.08)
            hit(f,"bell",50,.26,1.,.18,.18)
        for i,f in enumerate([12005,12034,12256,12448,12742,13005,13141,13586,14249,15106]):
            note=[81,74,83,69,79,76,64,70,81,62][i]
            hit(f,"bell",note,.405,4.2,(-1)**i*.24,.68)
        for i in range(37):
            f=12448+(i*.91)**1.127
            hit(f,"glass",[81,98,83,89,95,99][i%6],.157*(1-i/53),.44,np.sin(i*2.4)*.77,.62)
        for i,f in enumerate([12803,12890,13005,13141,13217]):
            for k in range(4):
                hit(f+k*4.35,"paper",0,.157,.093,.36-i*.16,.14)
        hit(15106,"rail",62,.43,.178,-.33,.71)
        hit(15108,"bass",26,.178,2.11,0,.17)
        hit(15392,"key",57,.097,1.85,-.35,.64)
        for f in [0,1893,4703,6236,8110,9813,11743,13573,14471,15026]:
            hit(f,"swell",38,.077,6.1,.26,.44)
    def print_mix(self,path):
        # Independent asymmetric early reflections followed by a diffuse synthetic tail.
        for start,level,side in [(.059,.51,True),(.108,.34,False),(.237,.269,True),(.382,.196,False)]:
            k=int(SR*start)
            self.mix[k:]+=self.send[:-k,::-1 if side else 1]*level
        t=timebase(3.98)
        for ear in (0,1):
            air=self.rng.standard_normal(len(t),dtype=np.float32)*np.exp(-1.82*t)
            air=filt(air,[112,5340],"bandpass")
            air/=max(.01,float(np.sqrt(air@air)))
            self.mix[:,ear]+=signal.oaconvolve(self.send[:,ear],air)[:TOTAL]*.78
        x=self.mix
        for ear in (0,1):
            x[:,ear]=filt(x[:,ear],27,"highpass",3)
        x*=.156/np.std(x)
        # The valleys frame the lost sheet and the delayed chime.
        for f,dur,depth in [(4719,.27,.76),(5167,.47,.61),(8269,.26,.69),(12448,.36,.84),(15106,.58,.82)]:
            n=int(round(dur*SR))
            x[f*STEP-n:f*STEP]*=np.linspace(1,1-depth,n,dtype="f")[:,None]
        x[:1058]*=np.linspace(0,1,1058,dtype="f")[:,None]
        x[-2*SR:]*=np.linspace(1,0,2*SR,dtype="f")[:,None]**1.68
        x=np.tanh(1.25*x)*.90
        if not np.isfinite(x).all():raise ValueError("Non-finite audio")
        path.parent.mkdir(exist_ok=True,parents=True)
        with path.open("xb") as stream:
            with wave.open(stream,"wb") as w:
                w.setparams((2,2,SR,0,"NONE","uncompressed"))
                w.writeframes(np.round(x*32767).astype("<i2").tobytes())
        print("Score",path.name,len(self.events),"events",TOTAL,"samples. Peak",round(float(abs(x).max()),5))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=ROOT/"Audio"/"Monitor_44100.wav")
    parser.add_argument("--events",type=Path)
    args=parser.parse_args()
    if args.output.exists() or args.events and args.events.exists():
        raise FileExistsError("Choose unused filenames. Existing audio kept.")
    orchestra=Orchestra()
    orchestra.score()
    orchestra.print_mix(args.output)
    if args.events:
        args.events.parent.mkdir(exist_ok=True,parents=True)
        args.events.write_text(json.dumps(sorted(orchestra.events),indent=1),"utf8")
