"""Build the separate, music-synchronised negative, ID mattes and composite demonstration.
The live projects share the same frame numbers. 9154:12699 is a new editorial cut.
"""
from pathlib import Path
import sys,argparse,json,re
import make_ae as ae, edit
from outlines import Out,TTFont
root=Path(__file__).resolve().parents[1]
TYPE=root/'Timing'/'GuideType.json'
segments=[
 # tech film in/out, chapter, master in, pass, wire in and out in master time, title, fact, thought
 [0,443,6,4950,'Archive',4950,5197,'無重力','DEPTH   /   原画与遮挡','信离开指尖，五帧之后，她才伸手去追。'],
 [443,886,10,8269,'Anamorph',8403,8599,'子羊と狼','PROJECTION   /   双向投影','同一组 4,621 封信。镜头绕过九十度，羊就变成了狼。'],
 [886,1329,11,9154,'Cylinder',9154,9418,'音楽箱','SOUND   /   铜钉与簧片','从录音里取出 106 次触发，让灯光和簧片在同一帧回应。'],
 [1329,1772,9,7797,'Knot',8002,8240,'輪廻','TOPOLOGY   /   三叶结','沿着一条轨道一直往前走，最后还是回到原点。'],
 [1772,2215,13,10926,'Clock',10926,11145,'宛先不明','CORNER PIN   /   四角定位','信封飞过表盘。神明的名字跟着纸面翻转，齿轮从字上滚过。'],
 [2215,2660,16,13816,'Works',13816,14042,'廃線','CAMERA   /   连续运镜','她飞过整座夜城，才发现天空只有一枚邮票那么大。'],
 [2660,3103,14,12230,'Glass',12427,12597,'薄氷','FRACTURE   /   玻璃与倒影','同一张脸，隔着一层玻璃。305 块碎片散开，对面没有人。'],
 [3103,3545,0,None,None,None,None,'終点','CODA   /   退回原处','水落在纸上。信退回她手里。那盏灯还是红的。']]
chosen=[6,9,10,11,13,14,15,16,17]
indexes=['Z BUFFER','PAPER','CEL','COMPOSITE','BLENDER','KEY','OUTLINE','WIRE','ALPHA','OBJECT ID','BEAUTY','TYPE','INK','LIGHT','AFTER EFFECTS','HOLDOUT','ROTATION','PINS','STAVES','WINDOW','CAMERA','CLOCK','AE','END','LETTER','RENDER','RAW','FILM','RGB','PRESS','PRINT','POSTMARK','FX','TRACKING','STROKE','MATTE','BRUSH','OPTICS','SHELL','SHADOW','SCORE','VOICE','CREDITS','TIME','MOTION','POST','MASTER','COMB','FOLD','REFLECTION','CHIMES','BLADES','LENS','WIPE','SINGLE','LAYOUT','UNDERPRINT']
def prepare(font_path):
    extra='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.+-/()[]: ,·×°'
    caps=extra+''.join(''.join(a[-3:])for a in segments)
    font=TTFont(font_path)
    cmap=font.getBestCmap();gs=font.getGlyphSet(location={'wght':545});em=font['head'].unitsPerEm
    D={}
    for ch in sorted(set(caps)):
        if ch.isspace():continue
        if ord(ch) not in cmap:raise ValueError(ch)
        obj=gs[cmap[ord(ch)]]
        pen=Out(gs,obj.width,em);obj.draw(pen)
        D[ch]=[round(obj.width*1000/em,2),pen.paths]
    # Width inherited from the actual Latin letters.
    D[' ']=[282.,[]]
    TYPE.write_text(json.dumps(D,ensure_ascii=False,separators=(',',':')),'utf8')
    print('Letterpress',len(D),TYPE.stat().st_size)
def layout(tag,ids,plates,units,entry,frames,manual=False,half=False,opt=None):
    caps=json.loads(TYPE.read_text('utf8'))
    assert not set(''.join(''.join(r[-3:])for r in segments)+''.join(indexes))-set(caps)
    data={k:v for k,v in opt.items()if k not in ['departure','stride','rounds','rail']}
    data['sections']=segments;data['labels']=caps
    ask=['motif','lens','type','carriage','paper']
    subset=set()
    for i in chosen:
        ask.extend(edit.comps[i])
        subset.update(edit.cels[i])
    ask+=['exhibit']
    ask=list(dict.fromkeys(ask))
    use=[q for q in plates if q[0] not in ('Sorter','Stride','Rail','Round')]
    for i,r in enumerate(segments[:7]):
        key='XRay%02d'%(i+1)
        use.append((key,key+'.mp4',r[6]-r[5]))
    n=3545
    fn='function buildEdit(){return exhibit();}'
    return ae.save(tag,subset,use,ask,fn,n,manual,half,data)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('tag')
    ap.add_argument('--font',default='')
    ap.add_argument('--manual',action='store_true')
    ap.add_argument('--check',action='store_true')
    ap.add_argument('--quick',action='store_true',help='Use lightweight edition media')
    a=ap.parse_args();ae.check=a.check;ae.quick=a.quick;a.manual=True;a.kind='master';a.half=False
    if a.font:prepare(a.font)
    if a.tag!='Type':edit.assemble(a,layout,ae.src,root)
