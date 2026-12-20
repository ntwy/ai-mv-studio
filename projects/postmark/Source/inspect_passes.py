"""Decode all supplied plates. Write measured lengths, rate and colour metadata."""
from pathlib import Path
import json,subprocess as sp,sys,hashlib,time
top=Path(__file__).resolve().parents[1]
report=top/'Review';report.mkdir(exist_ok=True)
test={}
for path in sorted((top/'Pass').iterdir()):
    if path.suffix not in ['.mov','.mp4']or'.temp'in path.name:continue
    if len(sys.argv)>1 and path.name not in sys.argv[1:]:continue
    cols='width,height,nb_frames,avg_frame_rate,pix_fmt,color_space,codec_name'
    info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream='+cols,'-of','json',str(path)]))['streams'][0]
    assert int(info['width'])==1920 and int(info['height'])==1080 and info['avg_frame_rate']=='60/1' and info['color_space']=='bt709'
    raw=sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-vf','scale=30:16:flags=area,format=rgb24','-fps_mode','passthrough','-f','rawvideo','-'])
    k=len(raw)//(30*16*3)
    assert len(raw)==30*16*3*k and k==int(info['nb_frames'])
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    info.update(bytes=path.stat().st_size,framesChecked=k,sha256=h.hexdigest())
    test[path.name]=info
    print(path.name,k,info['pix_fmt'],'ok',flush=True)
assert test
(report/('Plates.json' if len(sys.argv)==1 else 'Selected_Plates.json')).write_text(json.dumps(test,indent=1),'utf8')
print('PLATES',len(test),sum(t['framesChecked'] for t in test.values()))
