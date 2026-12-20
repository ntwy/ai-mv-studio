"""Auditioning guide. 5 ms positive spectral flux, and three independent bands of RMS.
This supplements (never substitutes) the director's timing table.
"""
import numpy as np,wave,sys,json
from pathlib import Path
from scipy.signal import find_peaks
root=Path(__file__).resolve().parent.parent
src=root/'Audio'/'Monitor_44100.wav'
w=wave.open(str(src),'rb')
st,ed=map(int,sys.argv[1:3]) if len(sys.argv)>2 else (0,15546)
skip=st*735
w.setpos(skip)
pad=768
s=np.pad(np.frombuffer(w.readframes((ed-st)*735),dtype='<i2').astype(np.float32).reshape(-1,2).mean(-1)/32768,(pad,pad))
jump=147
frames=np.lib.stride_tricks.sliding_window_view(s,pad*2)[::jump]
win=np.hanning(pad*2).astype(np.float32)
freq=np.arange(pad+1)*44100/(2*pad)
weights=(np.log(1+freq)+2)
bands=[(0,146),(146,1700),(1700,15300)]
scores=[];b2=[];av=np.zeros(pad+1)
for h in range(0,len(frames),1000):
    p=np.abs(np.fft.rfft(frames[h:h+1000]*win))
    e=np.log1p(3*p)
    diff=np.maximum(np.diff(e,axis=0,prepend=av[None,:]),0)
    av=e[-1]
    scores.extend(np.mean(diff*weights,axis=1))
    b2.extend(np.array([np.sqrt(np.sum(p[:,(freq>=a)&(freq<b)]**2,axis=1))for a,b in bands]).T)
a=np.array(scores);b=np.array(b2)
a/=max(a[5:].max(),.00001)
b/=b.max(axis=0)+1.e-8
peaks=find_peaks(a,distance=17,prominence=.065)[0]
if st==0:
    np.savetxt(root/'Timing'/'Envelopes.csv',np.c_[np.arange(len(b[::5])),b[::5],a[::5]],delimiter=',',header='frame,low,mid,high,fluxAtFrame',comments='',fmt=['%d','%.5f','%.5f','%.5f','%.5f'])
data=[]
for k in peaks:
    seg=b[k:k+21];v=seg.max(axis=0);f=k/5
    data.append([round(f+st,1),round(float(a[k]),3),*(round(float(x),3)for x in v)])
if st==0:
    (root/'Timing'/'Transients.json').write_text(json.dumps(data),'utf-8')
else:
    print('frame numbers relative to',st)
    for j in range(0,ed-st,111):
        print(' '.join('%03d/%d'%(x-st,round(y*100))for x,y,*_ in data if j<=x-st<j+111 and y>.114))

