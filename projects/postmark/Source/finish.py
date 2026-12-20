"""Conform a full 60p render from the included AE project. No video recompression.

python Source/finish.py feature PMRebuild.mp4 First_export.mp4
python Source/finish.py exhibit PMBreakdown.mp4 New_breakdown.mp4
An independent audio source avoids the delay of the AAC encoder in the AE render.
Choose --wav after editing Monitor_44100.wav. Check the time and level of that mix.
"""
from pathlib import Path
import subprocess as sp,hashlib,sys,json,tempfile,argparse,os
from edit import blocks
root=Path(__file__).resolve().parent.parent
bonus=[(0,443,'無重力'),(443,886,'子羊と狼'),(886,1329,'音楽箱'),(1329,1772,'輪廻'),(1772,2215,'宛先不明'),(2215,2660,'廃線'),(2660,3103,'薄氷'),(3103,3545,'終点')]
def hashfile(p):
    h=hashlib.sha256()
    with p.open('rb')as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def grab(*args):return sp.check_output(list(map(str,args)))
def check(path,duration):
    r=json.loads(grab('ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',path))
    v=next(t for t in r['streams']if t['codec_type']=='video')
    if not ((int(v['width']),int(v['height']))==(1920,1080) and v['codec_name']=='h264'
            and v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==duration):
        raise ValueError('Use the untrimmed 1080p60 After Effects render. Found '+str((v.get('nb_frames'),v['avg_frame_rate'])))
    return r,v
def streamid(p):
    return grab('ffmpeg','-nostdin','-v','error','-xerror','-i',p,'-map','0:v:0','-c:v','copy',
        '-f','hash','-hash','sha256','-').decode('utf8').strip().split('=')[-1]
def pts_test(out,n):
    raw=grab('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,duration','-of','csv=p=0',out)
    pts=sorted(tuple(map(int,line.split(b',')[:2]))for line in raw.strip().splitlines()if line and line[:1].isdigit())
    if pts!=[(1000*k,1000)for k in range(n)]:raise ValueError('PTS mismatch')
def finish(kind,src,out,wav=False,fast=False,verify_existing=False):
    exhibit=kind=='exhibit'
    if out.exists() and not verify_existing:raise FileExistsError(out)
    if verify_existing and not out.is_file():raise FileNotFoundError(out)
    if not out.parent.is_dir()or out.suffix.lower()!='.mp4':raise ValueError('Use a new MP4 name in an existing directory.')
    story=[(a,b,k+'　'+ja)for a,b,k,en,ja in blocks]
    if exhibit:story=[(a,b,'%02d　%s'%(i+1,j))for i,(a,b,j)in enumerate(bonus)]
    n=story[-1][1];offset=9154 if exhibit else 0
    _,before=check(src,n)
    title=('夜行郵便日誌 ／ UNDERPRINT' if exhibit else '夜行郵便日誌 ／ 神様、宛先不明。')+' (Study mix)'
    text=';FFMETADATA1\ntitle='+title+'\nartist=Postmark Study\n'
    for a,b,name in story:
        text+='[CHAPTER]\nTIMEBASE=1/60000\nSTART=%d\nEND=%d\ntitle=%s\n'%(a*1000,b*1000,name)
    if not verify_existing:
        with tempfile.TemporaryDirectory(prefix='Postmark_')as tmp:
            p=Path(tmp)
            meta=p/'Chapters.ffmetadata'
            meta.write_text(text,encoding='utf-8')
            audio=p/'make-guide.m4a'
            if wav or exhibit or not audio.is_file():
                cmd='atrim=start_sample=%d:end_sample=%d,asetpts=PTS-STARTPTS,volume=-1.8dB'%(offset*735,(offset+n)*735)
                audio=p/'headroom.m4a'
                sp.run(['ffmpeg','-v','error','-nostdin','-n','-i',str(root/'Audio'/'Monitor_44100.wav'),
                    '-map','0:a:0','-af',cmd,'-ar','44100','-c:a','aac','-b:a','320k','-movflags','+faststart',str(audio)],check=True)
            sp.run(['ffmpeg','-nostdin','-loglevel','error','-xerror','-n','-i',str(src),'-i',str(audio),'-f','ffmetadata','-i',str(meta),
              '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy','-map_metadata','2','-map_chapters','2','-video_track_timescale','60000',
              '-movflags','+faststart+write_colr','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',str(out)],check=True)
    r,v=check(out,n)
    assert v['time_base']=='1/60000'and all(v.get(i)=='bt709' for i in ['color_primaries','color_transfer','color_space'])
    a=next(t for t in r['streams']if t['codec_type']=='audio')
    assert a['codec_name']=='aac' and int(a['sample_rate'])==44100 and a['channels']==2
    assert abs(float(a['start_time']))<.0001 and abs(float(a['duration'])-n/60)<.017
    assert len(r['chapters'])==len(story)
    for c,(first,last,txt) in zip(r['chapters'],story):
        assert abs(float(c['start_time'])-first/60.)<.002 and c['tags']['title']==txt
    print('Verified',len(story),'chapters and',n,'frames.',flush=True)
    pts_test(out,n)
    sig=streamid(src)
    assert sig==streamid(out)
    print('Packet timing is continuous. Identical video payload',sig,flush=True)
    if fast:return
    from verify import stats
    dest=root/'Review';dest.mkdir(exist_ok=True)
    csv=dest/(out.stem+'-luma.csv')
    lags=stats(out,offset,n,csv)
    report={'clip':out.name,'title':title,'bytes':out.stat().st_size,'sha256':hashfile(out),'videoPayload':sig,'videoUnchanged':True,
           'framesDecoded':n,'rate':'60/1','picture':[1920,1080],'colour':'BT.709','timescale':60000,'frameDuration':1000,
           'chapters':story,'audioChannels':a['channels'],'sampleRate':int(a['sample_rate']),'soundDuration':float(a['duration']),
           'soundOffsetSamplesInMaster':offset*735,'syncTestSecondsOffsetSamplesCorrelation':lags}
    (dest/(out.stem+'-QC.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    if any(abs(q[1])>4 or q[2]<.967 for q in lags):raise RuntimeError('Review the audio offset or mix')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=('feature','exhibit'))
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--wav',action='store_true',help='Re-encode from the project WAV instead of the prepared full AAC')
    p.add_argument('--fast',action='store_true',help='Check streams and timestamps without a full decode')
    p.add_argument('--verify-existing',action='store_true',help='Recheck an existing export without writing the movie')
    a=p.parse_args()
    finish(a.kind,a.source,a.output,a.wav,a.fast,a.verify_existing)
