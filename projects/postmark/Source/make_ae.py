"""Generate portable, stand-alone AE scripts. Rebuild with Python 3 and fontTools."""
from pathlib import Path
import sys, json, math, subprocess, re, argparse, shutil
from outlines import build
src=Path(__file__).resolve().parent
post=src.parent
timing=json.loads((post/'Timing'/'music.json').read_text('utf8'))
def assets(ids,plates):
    files={'Sound':'Audio/Monitor_44100.wav'};d={}
    for i in sorted(ids):
        if i<1:raise ValueError(i)
        k='P%02d'%i;art=list((post/'Art').glob(k+'_*.png'))
        assert len(art)==1,(k,art);files[k]='Art/'+art[0].name
    for name,fn,dur in plates:files[name]='Pass/'+fn;d[name]=dur
    return files,d
def save(tag,ids,plates,units,entry,frames,manual=True,half=False,opt=None):
    assert re.fullmatch('PM[A-Za-z0-9_]{1,30}',tag)
    files,durations=assets(ids,plates)
    data=dict(id=tag,files=files,lengths=durations,manual=manual,frames=frames,half=half,**timing)
    if opt:data.update(opt)
    if quick:
        from portable_plates import light
        data['lumaMasks']=light(files,durations)
    code='\n'.join([(src/('ae_'+u+'.jsxinc')).read_text('utf8')for u in ['core']+units]+[entry,(src/'ae_finish.jsxinc').read_text('utf8')])
    chars='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz /.-+?()「」　。・、！？〒零一二三四五六七八九十行神私宛先不明配達不能届差出人受取人切手往復紙雪'+'夜行郵便日誌'+'POSTMARK Study ntwy AI'+''.join(v for _,v in timing['lines'])+''.join(re.findall(r'[^\x00-\x7f]',code))+data.get('extra','')
    data['glyph']=build(chars)
    code=code.replace('/*PAYLOAD*/null',json.dumps(data,separators=(',',':'),ensure_ascii=False))
    folder=post
    fn=folder/(tag+'.jsx')
    body='#target aftereffects\n'+code
    missing=[p for p in files.values() if not (folder/p).is_file()]
    if missing:raise FileNotFoundError(missing)
    if check:
        if fn.read_text('utf-8-sig')!=body:raise ValueError('JSX does not match the source files.')
        print('Rebuilt in memory. All definitions, footage and script text agree.')
    else:
        job=folder/(tag+'.json')
        if fn.exists() or job.exists():raise FileExistsError(str(fn))
        with fn.open('x',encoding='utf-8-sig') as f:f.write(body)
        with job.open('x',encoding='utf8') as f:f.write(json.dumps(list(files.values()),ensure_ascii=False,indent=2))
    if shutil.which('node'):
        subprocess.run(['node','-e',"new (require('vm').Script)(require('fs').readFileSync(process.argv[1],'utf8').split('\\n').slice(1).join('\\n'))",str(fn)],check=True)
    print('Script OK',fn.name,fn.stat().st_size,len(data['glyph']),'glyphs',len(files),'media')
check=False
quick=False
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('tag');ap.add_argument('kind');ap.add_argument('--manual',action='store_true');ap.add_argument('--half',action='store_true')
    ap.add_argument('--check', action='store_true',help='Rebuild in memory and compare with the supplied JSX.')
    ap.add_argument('--quick',action='store_true',help='Use the lightweight edition and its luma mattes')
    a=ap.parse_args();a.manual=True;check=a.check;quick=a.quick
    from edit import assemble
    assemble(a,save,src,post)
