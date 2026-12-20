"""Punch card for the last chorus.
64 time positions per turn. The loudest narrow-band FFT peaks in two registers
are turned into brass pins. These are triggers for picture, not a transcription.
"""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from scipy.signal import find_peaks
import math,json
root=Path(__file__).resolve().parents[1]
audio=root/'Audio'/'Monitor_44100.wav'
sr,s=wavfile.read(audio,mmap=True)
assert sr==44100
waves=s[9146*735:10051*735].astype('f').mean(axis=1)/32768
k=8
n=8192
spec=np.fft.rfftfreq(n,1/sr)
def analyse(j):
    i=(k+round(j*443/64))*735
    m=math.floor(735*4.5)
    seg=waves[i-355:i-355+m]*np.hanning(m)
    f=np.abs(np.fft.rfft(seg,n))[:438]
    # Reduce bias from the loud bass drum. Limit to peaks with strong tonal contrast.
    top=np.sqrt(f)
    sal=f/(.13+np.convolve(f,np.ones(21)/21,'same'))**.67
    pos=find_peaks(sal,distance=4,prominence=.3)[0]
    pos=pos[(spec[pos]>96)&(spec[pos]<1950)]
    pitches=[]
    for p in pos:
        u=.5*(top[p-1]-top[p+1])/(top[p-1]-2*top[p]+top[p+1]+1e-8)
        midi=round(69+12*math.log2((spec[p]+min(1,max(-1,u))*sr/n)/440))
        weight=sal[p]*(spec[p]/220)**.114
        pitches.append([round(weight,3),midi,round(float(f[p]),2)])
    pitches.sort(reverse=True)
    return pitches
notes=[];an=[]
flux=np.loadtxt(root/'Timing'/'Envelopes.csv',skiprows=1,delimiter=',')
for j in range(64):
    hit=round(j*443/64);pos=analyse(j);an.append(pos)
    prominence=max(flux[9154+hit:9154+hit+5,3])
    for ir,(low,high) in enumerate([(43,62),(62,87)]):
        peak=next((p for p in pos if low<=p[1]<high),None)
        if not peak:continue
        weight,midi,amp=peak
        if j%2 and (amp<5.4 or weight<3.2 or prominence<.21) and ir==0:continue
        if j%2 and (amp<2.1 or weight<2.2) and ir==1:continue
        notes.append([hit,midi,round(min(1.,weight/14+prominence/4),3),ir])
def level(x):return math.floor((x-43)*36/44)
for r in notes:r[1]=level(r[1])
assert max(z[1]for z in notes)<36
if __name__=='__main__':
    dest=root/'Timing'/'BrassPins.json'
    dest.write_text(json.dumps(notes),'utf8')
    print('Brass pins',len(notes),'for',len(set(c[1]for c in notes)),'combs of 36')
    print('steps',len(set(c[0]for c in notes)),'/',64)
    for first in range(0,64,8):print('  '.join(f'{j:02}:{an[j][0][1]}'for j in range(first,first+8)))
