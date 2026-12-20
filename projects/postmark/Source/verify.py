"""Decode the entire movie, compare per-frame movement and stereo sync to the source."""
import os,sys,subprocess as sp,numpy as np,json
from pathlib import Path
from scipy.io import wavfile
from scipy.signal import correlate
root=Path(__file__).resolve().parents[1]
def run(*args):return sp.check_output(list(map(str,args)))
def stats(film,offset,count,stats_csv=None):
    rr=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',film))['streams']
    vid=next(v for v in rr if v['codec_type']=='video')
    assert (int(vid['width']),int(vid['height']))==(1920,1080)
    assert vid['avg_frame_rate']=='60/1'
    out=sp.Popen(['ffmpeg','-v','error','-xerror','-i',str(film),'-an','-vf','scale=160:90:flags=area','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    v=[];prev=None;k=0
    while True:
        chunk=out.stdout.read(90*160*3)
        if not chunk:break
        c=np.frombuffer(chunk,np.uint8).reshape(90,160,3).astype('f')
        d=0 if prev is None else np.mean(np.abs(c-prev))
        y=c[:,:,0]*.2126+c[:,:,1]*.7152+c[:,:,2]*.0722
        v.append((k+offset,float(y.mean()),float(y.std()),float(d),float(np.mean(y>=230)),float(np.mean(y<=12))))
        prev=c;k+=1
    assert out.wait()==0
    arr=np.array(v)
    if stats_csv:np.savetxt(stats_csv,arr,fmt=['%d','%.3f','%.3f','%.3f','%.4f','%.4f'],delimiter=',',header='frame,luma_avg,luma_stdev,rgb_change,white_area,black_area')
    assert len(v)==count,(len(v),count)
    print('frames',k,'dark,bright,largest jump',np.round([arr[:,1].min(),arr[:,1].max(),arr[:,3].max()],2),'avg luminance extreme frames',np.argmin(arr[:,1]),np.argmax(arr[:,1]))
    print('low contrast',arr[arr[:,2]<3.,0].astype(int).tolist()[:22],'top cuts',sorted(arr[np.argsort(-arr[:,3])[:20],0].astype(int).tolist()))
    xx=run('ffmpeg','-v','error','-xerror','-i',film,'-vn','-ac','2','-ar','44100','-f','s16le','pipe:1')
    pcm=np.frombuffer(xx,'<i2').reshape(-1,2);print('stereo',pcm.shape,'peak',round(float(np.max(np.abs(pcm.astype('i4')))/32768),4))
    origin=root/'Audio'/'Monitor_44100.wav'
    sr,ref=wavfile.read(origin,mmap=True);assert sr==44100
    ref=ref[offset*735:(offset+count)*735]
    lags=[]
    # Center and normalize every candidate window separately. A louder passage
    # next to a rest can otherwise outrank the actual synchronized passage.
    def measure(x,y):
        n=len(x);x=x-x.mean()
        def rolling(v):
            z=np.concatenate(([0.],np.cumsum(v)))
            return z[n:]-z[:-n]
        cov=correlate(y,x,mode='valid',method='fft')
        norm=np.sqrt(np.maximum(1.,rolling(y*y)-rolling(y)**2/n)*np.sum(x*x))
        values=cov/norm
        ix=int(np.argmax(values))
        return ix-6000,round(float(values[ix]),6)
    for st in np.linspace(.71,min(len(pcm),len(ref))/sr-1.2,max(5,count//720)).tolist():
        q=int(st*sr);pairs=[]
        for channel in (0,1):
            x=ref[q:q+20900,channel].astype('d');y=pcm[q-6000:q+26900,channel].astype('d')
            if np.std(x)>=12:pairs.append(measure(x,y))
        if not pairs:continue
        lag=max(pairs,key=lambda v:abs(v[0]))[0]
        lags.append((round(st,4),lag,min(v[1] for v in pairs)))
    if not lags:raise ValueError('No usable audio windows. Verify the recording manually.')
    print('lags',lags if len(lags)<9 else lags[:2]+lags[-2:],'worst',max(abs(q[1])for q in lags),'samples mincorr',min(q[2] for q in lags))
    return lags
if __name__=='__main__':
    film=Path(sys.argv[1]);stats(film,int(sys.argv[2]),int(sys.argv[3]),root/'Review'/(film.stem+'-luma.csv'))
