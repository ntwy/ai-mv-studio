"""Reconcile AE chapter names, script tabs, camera and plate offsets and the locator.
Run from a copy of the kit with Python 3 after editing the timeline.
"""
from pathlib import Path
import csv,sys,json,re
sys.dont_write_bytecode=True
from edit import blocks,cels,comps,names
from plates import rows
root=Path(__file__).resolve().parents[1]
dest=root/'Review'
def tc(n):
    return '%02d:%02d:%02d'%(n//3600,n//60%60,n%60)
def link(s,title):
    if s.startswith(('../Pass/','../Scene/')) and not (dest/s).is_file():return chr(96)+title+chr(96)
    assert (dest/s).is_file(),s
    return '[%s](%s)'%(title,s)
def chapters():
    v=(root/'PMFocus.jsx').read_text('utf-8-sig')
    table=json.loads(v.split('var book=')[1].split(';')[0])
    data=json.loads((dest/'Chapter_Counts.json').read_text('utf-8'))
    chapters={int(x[:2]):(x,ls)for x,ls in data if re.match(r'^\d{2}    ',x)}
    assert len(chapters)==len(table)==len(blocks)==17
    where={q['scene']:q for q in rows()}
    with (dest/'Camera_Map.csv').open(encoding='utf-8-sig')as f:cuts=list(csv.DictReader(f))
    assert len(cuts)==131
    overview=['# 从画面找到合成和镜头','',
        '在 AE 打开完整正片，运行 [PMFocus.jsx](../PMFocus.jsx)。输入总帧号，可在正片或本章时间轴上找到同一画面。影片总长 15,546 帧，第一帧为 0。时间码依次为分、秒、帧，每秒 60 帧。所有出点都指下一段的第一帧。','',
        '本表保留 AE 中实际显示的合成名。第 4 章的剪辑标记叫「狼」，合成名叫「嘘」。第 10 章标记叫「余白」，合成名叫「手紙を映」。',
        '',
        '想查单个镜头，可打开 [帧号与原画](Director_Cues.csv) 或 [相机与焦距](Camera_Map.csv)。原画编号对应 Art 文件名，每章列出建造脚本声明使用的整组原画。Blender 底片帧号是该段的对照位置，AE 在上层另有遮挡、转场和时间处理。','',
        '| 章 | 总帧入点 | 时间码 | 合成名 | 直接图层 | 本章主函数 |',
        '| --- | ---: | --- | --- | ---: | --- |']
    details=[];output=[]
    for i,((first,end,no,en,ja),(a,b,title,points))in enumerate(zip(blocks,table),1):
        assert (first,end)==(a,b)and int(no)==i
        comp,count=chapters[i]
        tags=[(first,'章首')]+points
        assert sorted(set(n for n,c in tags))==[n for n,c in tags] and tags[-1][0]<end
        overview.append(f'| {no}　{title} | {first} | {tc(first)} | {" ".join(comp.split())} | {count} | {names[i]}() |')
        details+=['',f'## {no}　{title}','',f'总帧范围 [{a}, {b})，本章 {b-a} 帧。主函数为 {names[i]}()。','']
        modules=[link('../Source/ae_'+s+'.jsxinc',s) for s in comps[i]]
        details+=['合成脚本包含 '+'、'.join(modules)+'。','']
        plates=[];scenes=[]
        for row in where.values():
            if any(end>u and first<v for u,v,k in row['intervals']):
                plates.append(link('../Pass/'+row['plate'],row['plate']))
                scenes.append(link('../Scene/'+row['scene'],row['scene']))
        if scenes:
            details+=['三维场景用到 '+'、'.join(scenes)+'。','','渲染底片用到 '+'、'.join(plates)+'。','']
        else:details+=['这一章由 AE 直接合成，没有单独导入的三维底片。','']
        details+=['| 取景点 | 总帧 | 本章帧 | 时间码 | Blender 帧 |',
                  '| --- | ---: | ---: | --- | --- |']
        art=[]
        for j in cels[i]:
            key='P%02d'%j
            if (root/'Art').is_dir():assert len(list((root/'Art').glob(key+'_*.png')))==1
            art.append(key)
        for n,loc in tags:
            hits=[v for v in cuts if int(v['master_in'])<=n<int(v['master_out'])]
            assert len(hits)<=1
            blender=plate=sname=pname=camera=''
            if hits:
                cam=hits[0];sname=cam['scene'];pname=cam['plate'];camera=cam['camera']
                blender=int(cam['scene_in'])+n-int(cam['master_in'])
                plate=int(cam['plate_in'])+n-int(cam['master_in'])
                assert blender-where[sname]['start']==plate
            details.append(f'| {loc} | {n} | {n-a} | {tc(n)} | {blender} |')
            output.append(dict(chapter=i,title=title,master=n,tc=tc(n),chapter_frame=n-a,
                moment=loc,comp=comp,blender=sname,blender_frame=blender,plate=pname,media_frame=plate,
                camera=camera,ae_function=names[i],ae_modules=' '.join(comps[i]),chapter_art=' '.join(art)))
        details+=['','本章原画组 · '+'　'.join(art)]
    (dest/'Edit_Map.md').write_text('\n'.join(overview+details)+'\n','utf-8')
    with (dest/'Director_Cues.csv').open('w',encoding='utf-8-sig',newline='')as fp:
        w=csv.DictWriter(fp,fieldnames=list(output[0]));w.writeheader();w.writerows(output)
    print('Checked',len(chapters),'chapters',len(output),'moments',len(cuts),'primary camera bindings')
if __name__=='__main__':chapters()
