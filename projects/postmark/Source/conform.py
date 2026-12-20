"""Pack Blender output with explicit Rec.709 matrix. Only the named plate is written."""
from pathlib import Path
import sys,os,subprocess as sp,json,time,re,argparse
root=Path(__file__).resolve().parents[1]
def movie(name,start,end,fmt='hq',filename='',step=1):
    assert re.fullmatch(r'[A-Za-z0-9_]+',name)
    d=root/'Build'/name
    if not filename:filename=name+('.mp4'if fmt=='avc' else'.mov')
    assert re.fullmatch(r'[A-Za-z0-9_]+\.(mp4|mov)',filename)
    out=root/'Pass'/filename
    missing=[i for i in range(start,end,step) if not (d/('f%05d.png'%i)).is_file()]
    if missing:raise RuntimeError('%d missing from %d'%(len(missing),missing[0]))
    if out.exists():raise RuntimeError(f'Use a new plate name. {filename} already present.')
    assert step==1
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-stats_period','4','-stats','-n','-framerate','60','-start_number',str(start),'-i',str(d/'f%05d.png'),'-frames:v',str(end-start),'-an','-map_metadata','-1','-threads','10']
    mode={'avc':'yuv420p','hq':'yuv422p10le','std':'yuv422p10le','full':'yuv444p10le','alpha':'yuva444p10le'}[fmt]
    cmd+=['-vf',f'scale=1920:1080:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format={mode}','-pix_fmt',mode,'-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv']
    if fmt=='avc':cmd+=['-c:v','libx264','-preset','fast','-crf','10','-g','24','-bf','1']
    else:cmd+=['-c:v','prores_ks','-profile:v',{'hq':'3','std':'2','full':'4','alpha':'4'}[fmt],'-vendor','apl0','-alpha_bits','16' if fmt=='alpha'else'0']
    tmp=out.with_name(out.stem+'.temp'+out.suffix)
    cmd+=['-movflags','+faststart+write_colr',str(tmp)]
    t=time.perf_counter();sp.run(cmd,check=True)
    inf=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=codec_name,avg_frame_rate,width,height,nb_frames,pix_fmt,color_space','-of','json',str(tmp)]))['streams'][0]
    if (inf['width'],inf['height'])!=(1920,1080):raise ValueError(inf)
    if int(inf['nb_frames'])!=end-start or inf['avg_frame_rate']!='60/1':raise ValueError(inf)
    tmp.rename(out)
    print('Plate',filename,out.stat().st_size,inf,round(time.perf_counter()-t,3))
if __name__=='__main__':
    movie(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),*sys.argv[4:])
