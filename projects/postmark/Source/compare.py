"""Make a frame-locked left/right comparison element for the local screening room.
Both images occupy one video sample. This prevents drift while seeking and playing.
The assembled record contains selected runs only, in story order. The browser corrects
the additional AE translation and scale for the orthographic portrait of the two animals.
"""
import argparse,sys,subprocess as sp,json,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
# Index of XRay pass, first frame of actual chapter footage, end exclusive, wireframe split.
SHOTS=[(8,958,1200,159),(1,4950,5197,169),(4,8002,8240,135),(2,8403,8599,83),(3,9154,9418,98),(5,10926,11145,26),(7,12427,12597,65),(6,13816,14042,101)]
def seconds(f):return '%.9f'%(f/60)
def params():
    table=[];start=0
    for index,a,b,k in SHOTS:
        table.append(dict(id=index,a=a,b=b,start=start,pick=k))
        start+=b-a
    assert start==1802
    return table
def wirefile(index):
    f=root/'Pass'/('XRay%02d.mp4'%index)
    return f if f.is_file() else f.with_name('90_'+f.name)
def make(source,out,enc,override=None):
    check=all(wirefile(i).is_file() for i in range(1,9)) and source.exists()
    if not check:raise ValueError('Master or wireframe missing')
    ins=[];filters=[];pair=[]
    for i,(idx,a,b,k) in enumerate(SHOTS):
        wire=wirefile(idx)
        t=b-a
        ins+=['-threads','2','-ss',seconds(a),'-t',seconds(t),'-i',str(source),'-threads','2','-i',str(wire)]
        filters.append(f'[{2*i}:v:0]trim=end_frame={t},setpts=N/(60*TB),setsar=1[f{i}]')
        reverse='hflip,' if idx==7 else ''
        filters.append(f'[{2*i+1}:v:0]{reverse}trim=end_frame={t},setpts=N/(60*TB),setsar=1[x{i}]')
        filters.append(f'[x{i}][f{i}]hstack=inputs=2:shortest=1[v{i}]')
        # The final AAC source is continuous. Get the PCM directly from this project's WAV.
        filters.append(f'[track{i}]atrim=start_sample={a*735}:end_sample={b*735},asetpts=N/SR/TB,volume=-1.8dB,afade=t=in:ns=735,afade=t=out:ss={t*735-1470}:ns=1470[s{i}]')
        pair.append(f'[v{i}][s{i}]')
    wav=override or root/'Audio'/'Monitor_44100.wav'
    filters.insert(0,f'[{len(SHOTS)*2}:a:0]asplit={len(SHOTS)}'+''.join(f'[track{i}]'for i in range(len(SHOTS))))
    filters.append(''.join(pair)+f'concat=n={len(SHOTS)}:v=1:a=1[vx][a]')
    filters.append('[vx]settb=1/60000,setpts=N*1000[v]')
    vid=['-c:v','h264_nvenc','-preset','p7','-tune','hq','-rc','vbr','-b:v','36000k','-maxrate','62000k','-bufsize','92M','-spatial-aq','1','-temporal-aq','1','-rc-lookahead','23','-bf','3','-cq','16'] if enc=='nvenc' else ['-c:v','libx264','-preset','medium','-crf','16','-threads','8']
    cuts=','.join(seconds(t['start'])for t in params())
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-n',*ins,'-i',str(wav),'-filter_complex_threads','6','-filter_complex',';'.join(filters),
       '-map','[v]','-map','[a]','-map_metadata','-1','-map_chapters','-1',*vid,'-fps_mode','cfr','-r','60','-g','48','-force_key_frames',cuts,
       '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-pix_fmt','yuv420p',
       '-video_track_timescale','60000','-c:a','aac','-b:a','286k','-ar','44100','-movflags','+faststart+write_colr',
       '-metadata','title=POSTMARK / Camera pairs for local A-B playback',str(out)]
    sp.run(cmd,check=True)
def sample(p,f,filter='',width=120,count=1):
    cmd=['ffmpeg','-v','error','-nostdin','-xerror','-ss',seconds(f),'-i',str(p),'-an','-vf',filter+f'scale={width}:68:flags=area,format=gray',
           '-frames:v',str(count),'-fps_mode','passthrough','-f','rawvideo','-']
    return np.frombuffer(sp.check_output(cmd),'u1').reshape(-1,68,width).astype('f')
def verify(source,out):
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(out)]))
    v,a=probe['streams'][:2]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']),v['time_base'])==(3840,1080,'60/1',1802,'1/60000')
    assert abs(float(a['duration'])-1802/60)<.018 and int(a['sample_rate'])==44100 and a['channels']==2
    times=sp.check_output(['ffprobe','-v','error','-show_entries','packet=pts','-select_streams','v:0','-of','csv=p=0',str(out)])
    assert sorted(int(z)for z in times.splitlines())==list(range(0,1802000,1000))
    pair=sample(out,0,'',240,1802)
    assert len(pair)==1802
    info=[]
    for row in params():
        i=row['id'];a=row['a'];d=row['b']-a;off=row['start']
        w=sample(wirefile(i),0,'hflip,'if i==7 else'',120,d)
        y=sample(source,a,'',120,d)
        assert len(w)==len(y)==d
        l=pair[off:off+d,:,:120];r=pair[off:off+d,:,120:]
        errors=[float(np.max(np.mean(np.abs(x-z),axis=(1,2)))) for x,z in ((w,l),(y,r))]
        same=np.mean(np.abs(y-r));advanced=np.mean(np.abs(y[1:]-r[:-1]));early=np.mean(np.abs(y[:-1]-r[1:]))
        print(i,d,'max luma diff',np.round(errors,2),'matched, +/- one frame',np.round([same,advanced,early],2),flush=True)
        assert same<min(advanced,early) and max(errors)<4.5
        info.append(dict(**row,maxMeanLumaDelta=errors))
    print('Verified left and right images for 1802 samples, 60 fps. Bytes',out.stat().st_size)
    out.with_suffix('.json').write_text(json.dumps(info,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--encoder',choices=['nvenc','x264'],default='x264')
    p.add_argument('--wav',type=Path)
    p.add_argument('--test',action='store_true')
    options=p.parse_args()
    if not options.test:make(options.src,options.out,options.encoder,options.wav)
    verify(options.src,options.out)
