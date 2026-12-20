"""Build a local, frame-addressable screening room from public study movies.

Use an editable installation restored with --set workshop. The browser works
offline. Source links in the inspector only open when clicked.
"""
from __future__ import annotations
import argparse
import base64
import io
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile

THIS=Path(__file__).resolve().parent
SRC=THIS.parent
sys.path.insert(0,str(SRC))
sys.path.insert(0,str(SRC/"Source"))
import pmshot
from compare import params
from edit import blocks
from fontTools.ttLib import TTFont
from fontTools import subset


def b64(data):
    return base64.b64encode(data).decode("ascii")


def decode(src,frames,dest,width):
    frames=sorted(set(frames))
    select="+".join("eq(n,"+str(f)+")" for f in frames)
    files=str(dest/"%03d.jpg")
    sp.run(["ffmpeg","-nostdin","-v","error","-xerror","-n","-i",str(src),"-map","0:v:0","-an",
            "-vf",f"select='{select}',scale={width}:-2:flags=lanczos",
            "-fps_mode","vfr","-pix_fmt","yuvj444p","-q:v","3","-map_metadata","-1",files],check=True)
    jpgs=sorted(dest.glob("*.jpg"))
    if len(jpgs)!=len(frames):raise ValueError("Input movie missing shots")
    return {k:"data:image/jpeg;base64,"+b64(path.read_bytes()) for k,path in zip(frames,jpgs)}


def trace():
    idx=pmshot.Index()
    starts=set(idx.starts)
    for cut in idx.cuts:
        starts.update([int(cut["master_in"]),int(cut["master_out"])])
    for p in idx.plates.values():
        for a,b,_ in p["intervals"]:starts.update([a,b])
    chapters=[]
    for frame in idx.starts[:-1]:
        record=idx.at(frame)
        chapters.append({key:record[key] for key in
            "chapter comp chapter_interval entry function modules chapter_art".split()})
    segments=[]
    for frame in sorted(starts-{pmshot.STOP}):
        block=idx.at(frame)
        segments.append({key:block[key] for key in ("frame","chapter","camera","passes")})
    cues=[dict(name=x["moment"],chapter=int(x["chapter"]),frame=int(x["master"]))for x in idx.cues]
    lessons=[json.loads(line)for line in (SRC/"lessons.jsonl").read_text("utf8").splitlines() if line]
    return dict(segments=segments,chapters=chapters,cues=cues,lessons=lessons)


def blob(data):
    return json.dumps(data,ensure_ascii=False,separators=(",",":")).replace("<",r"\u003c").replace(">",r"\u003e").replace("&",r"\u0026")


def compile_room(dest,kit,cover):
    feature=dest/"Night-Mail.mp4"
    breaks=dest/"Underprint.mp4"
    pairs=dest/"CameraPairs.mp4"
    home=dest/"Screening.html"
    if home.exists():raise FileExistsError("Keep old edits. Use a fresh viewing folder.")
    for film,count in [(feature,15546),(breaks,3545),(pairs,1802)]:
        info=json.loads(sp.check_output(["ffprobe","-v","error","-show_entries",
            "stream=codec_type,width,height,avg_frame_rate,nb_frames","-of","json",str(film)]))
        v=next(s for s in info["streams"] if s["codec_type"]=="video")
        if int(v["nb_frames"])!=count or v["avg_frame_rate"]!="60/1" or v["width"]*9!=v["height"]*(32 if film==pairs else 16):
            raise ValueError(film.name+" has unexpected geometry or cadence.")
    table=params()
    pick=[u[1]for u in notes]+[r['a']+r['pick'] for r in table]+[c[1]for c in cuts]+[10952]
    with tempfile.TemporaryDirectory()as folder:
        images=decode(feature,pick,Path(folder),304)
    def img(f):return images[f]
    def uri(file):return file.name
    m0=[dict(s=a,e=b,title=t,pick=f,note=v,thumb=img(f))for (t,f,v),(a,b,*_)in zip(notes,blocks)]
    m1=[dict(s=t,e=([q[0]for q in cuts]+[3545])[i+1],title=title,ref=f,pick=t+45,note=note,thumb=img(f))for i,(t,f,title,note)in enumerate(cuts)]
    m2=[]
    for row in table:
        i=row['id'];x=row['a'];y=row['b'];a=row['start'];f=row['pick']
        m2.append(dict(s=a,e=a+y-x,ref=x,pick=a+f,id=i,title=side[i][0],note=side[i][1],thumb=img(x+f)))
    data=[dict(src=uri(f),rows=q,heading=h,frames=n) for f,q,h,n in [(feature,m0,'放映目录',15546),(breaks,m1,'幕后拆解',3545),(pairs,m2,'拖动分界线',1802)]]
    for r in data:
        assert (dest/r['src']).is_file()
        for j,t in enumerate(r['rows']):
            assert (j or t['s']==0)and t['s']<=t['pick']<t['e']and t['e']==(r['rows'][j+1]['s']if j+1<len(r['rows'])else r['frames'])
    template=(THIS/'screening.html').read_text('utf8')
    letters="夜行郵便日誌放映目录幕后拆解拖动分界线"+''.join(t['title']for r in data for t in r['rows'])
    font=TTFont(kit/'Fonts/ShipporiMincho-Regular.ttf')
    sub=subset.Subsetter()
    sub.populate(text=letters)
    sub.subset(font)
    for rec in font['name'].names:
        if rec.nameID in [1,3,4,6,16]:rec.string='PostmarkMincho'.encode(rec.getEncoding())
    stream=io.BytesIO()
    font.save(stream)
    license=(kit/'Fonts/OFL.txt').read_text('utf8').replace('--','- -')
    doc=template.replace('<head>','<head>\n<!-- Embedded title font, subset.\n'+license+'\n-->')
    if not cover.read_bytes().startswith(b'\xff\xd8'):raise ValueError('Use a JPEG cover')
    for key,value in (("DATA",blob(data)),("TRACE",blob(trace())),("POSTER","data:image/jpeg;base64,"+b64(cover.read_bytes())),
                      ("TYPE","data:font/ttf;base64,"+b64(stream.getvalue()))):
        token="@@"+key+"@@"
        if doc.count(token)!=1:raise ValueError(token)
        doc=doc.replace(token,value)
    if "@@" in doc:raise ValueError("Unresolved field")
    with home.open("x",encoding="utf8")as file:file.write(doc)
    print(home.name,len(table),"matched sequences, 95 cues, 17 chapters.")


notes=[
('宛先',405,'一封只写了收信人的信。窗外是红灯，车里只有她。'),
('投函',1117,'鞋底的两圈涟漪还没平，她已经走到了门前。信封在投递口里铺成一段向上的台阶。'),
('邮票上的羊',2220,'羊从邮票的齿孔里跑出去，背后那轮红日还留在原地。'),
('旋转剧场',3313,'等镜头退后一点，就能看见小羊背后那根竖杆。'),
('满月',4451,'月亮挤进瞳孔。她闭眼的一刻，投递口的另一边打开了。'),
('失重',5179,'信先滑走，五帧后她才伸手。指尖始终够不到那道白边。'),
('退回',6387,'投递口把原信吐了回来，信封上多了四个字。'),
('红印',6758,'收信人的名字上又压过一枚红印，她没有再抬起头。'),
('轮回',8137,'车门、车窗和轨道慢慢收紧。从最外侧看过去，铁轨打成一个结。'),
('掌心',8468,'她托着一只羊。转过九十度，手上托着的就成了狼。'),
('平行',9799,'手环上的孔转成八音盒的滚筒。两条谱线在远处擦过。'),
('夜间飞行',10162,'红灯移到车头。列车穿过街道，沿着一节节铁轨钻进钟表。'),
('查无此人',11433,'纸在齿轮的缝隙里翻面。她看清了退件的理由。'),
('薄冰',12468,'她伸出左手，玻璃里那只手也一样。第二次撞击后，窗外只剩雪。'),
('回信',12723,'水落在纸上，墨向外洇开。提问和回答都是她的字迹。'),
('最后一班',14189,'纸飞机沿着夜车飞过工厂。邮戳落下，天空只剩邮票那么大。'),
('终点',15141,'车没有开。')]
cuts=[
(0,5179,'失重','把人物原画放进转动的信件井里。比较她松手前后的前景遮挡。'),
(443,8468,'羊与狼','4,621 封折纸信从两个方向投出两种动物的侧影。'),
(886,9244,'八音盒','上方 36 个刻度跟随簧片起落。关掉光效看触发点怎样对齐。'),
(1329,8137,'三叶结','轨道、车头和信件分别出现在不同的颜色通道里。'),
(1772,10952,'齿轮与地址','四个角跟着纸面走，红色遮罩决定哪里还能看见字。'),
(2215,13917,'越过夜城','纸飞机从她手里出发，到邮票边缘才切断这条长镜头。'),
(2660,12492,'玻璃','线框里能看清裂缝的走向，碎片沿着同一组边散开。'),
(3103,15141,'退回原处','一滴水、一枚退件章，最后回到同一节车厢。')]
side={8:('一脚踏空','鞋跟先碰水，接着是前掌。青色标出水面的起伏。镜头绕到她背后，最终将焦点交给投递口。'),
1:('信件井','相机绕着抽屉下坠，少女原画跟随投影点。前景信纸依据遮罩穿过她身前。'),
2:('双向投影','镜头转过 90°，信封从羊变成狼。切到四分之一速能看清两种轮廓交接的时刻。'),
3:('滚筒与簧片','比较铜钉、簧片与接触点高光。AE 将发光的位置绑在 Blender 的相机投影上。'),
4:('三叶结','列车沿一条闭合轨道行驶。左边能看清轨道的前后关系，右边的字从缝里穿过去。'),
5:('机械钟表','把分界线拖过信纸，观察地址怎样跟随纸的透视变化。'),
6:('折纸飞行','镜头追着信飞过高架，整座城在机翼下转动。'),
7:('碎裂的倒影','左边那只手来自她自己的倒影。裂缝扩到指尖，305 块碎片从这一扇窗分开。')}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("destination",type=Path,help="Directory containing Night-Mail.mp4, Underprint.mp4 and CameraPairs.mp4")
    ap.add_argument("--kit",type=Path,required=True,help="Restored Postmark directory with Fonts")
    ap.add_argument("--cover",type=Path,default=SRC.parents[1]/"docs/stills/night-mail.jpg")
    args=ap.parse_args()
    compile_room(args.destination,args.kit,args.cover)
