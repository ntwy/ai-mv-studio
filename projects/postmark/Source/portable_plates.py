"""From all 30 film and comparison passes to the small AE edition.
Full-resolution AVC copies use separate grayscale luma mattes for straight alpha.
The master Blender outputs and their frame numbers are never changed.
"""
from pathlib import Path
import subprocess as sp
import json
import argparse
import sys

from plates import rows
ROOT = Path(__file__).resolve().parents[1]
ALPHA = {r['plate'] for r in rows() if r['packing']=='alpha'}
CONTROL = {r['plate'] for r in rows() if r['packing']=='avc'}

def names(plate):
    stem='90_'+Path(plate).stem
    return [stem+'.mp4']+([stem+'_Alpha.mp4'] if plate in ALPHA else [])

def light(files,lengths):
    """Return a new media table and add a key-to-matte map for the AE builder."""
    lookup={}
    for k,relative in list(files.items()):
        if not relative.startswith('Pass/'):
            continue
        versions=names(Path(relative).name)
        files[k]='Pass/'+versions[0]
        if len(versions)>1:
            alpha=k+'_Alpha'
            files[alpha]='Pass/'+versions[1]
            lengths[alpha]=lengths[k]
            lookup[k]=alpha
    return lookup

def info(file):
    d=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,codec_name,avg_frame_rate,nb_frames,width,height,pix_fmt,color_range',
        '-of','json',str(file)]))
    if len(d['streams'])!=1:raise ValueError('Expected one silent video stream in '+file.name)
    v=d['streams'][0]
    if v['avg_frame_rate']!='60/1' or v['width']!=1920 or v['height']!=1080:
        raise ValueError(str(v))
    return v

def make(directory,plate,again=False,threads=6):
    source=directory/plate
    spec=info(source)
    use_alpha=spec['pix_fmt'].startswith(('yuva','rgba','gbrap'))
    if use_alpha!=(plate in ALPHA):raise ValueError("Alpha interpretation "+plate)
    for i,name in enumerate(names(plate)):
        out=directory/name
        tmp=directory/('Build_'+name)
        if out.exists() and not again:raise FileExistsError(out)
        if not out.exists():
            prefix='alphaextract,' if i else ''
            mode='in_range=pc:out_range=tv:' if i else ''
            filt=prefix+'scale='+mode+'in_color_matrix=bt709:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1'
            sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads',str(threads),
                    '-i',str(source),'-map_metadata','-1','-map','0:v:0','-vf',filt,'-an',
                    '-fps_mode','passthrough','-c:v','libx264','-threads',str(threads),'-preset','fast',
                    '-crf','11' if i else ('12' if plate in CONTROL else ('19' if plate.startswith('XRay') else '17')),
                    '-g','30','-bf','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_range','tv',
                    '-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',
                    '-video_track_timescale','60000',str(tmp)],check=True)
            result=info(tmp)
            if result['nb_frames']!=spec['nb_frames']:raise ValueError('Frame count mismatch')
            tmp.rename(out)
        result=info(out)
        if result['nb_frames']!=spec['nb_frames'] or result['codec_name']!='h264':
            raise ValueError('Invalid proxy '+name)
        print('PASS',name,result['nb_frames'],out.stat().st_size,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--directory',type=Path,default=ROOT/'Pass')
    p.add_argument('--resume',action='store_true')
    p.add_argument('--threads',type=int,default=6)
    p.add_argument('--only',nargs='+')
    a=p.parse_args()
    inputs=[r['plate']for r in rows()]+['XRay%02d.mp4'%i for i in range(1,9)]
    if a.only and not set(a.only).issubset(inputs):p.error("Pick names from plates.py or XRay01.mp4..XRay08.mp4")
    for plate in a.only or inputs:
        make(a.directory,plate,a.resume,a.threads)
