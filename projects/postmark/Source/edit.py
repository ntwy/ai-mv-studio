"""Editorial declarations for POSTMARK. All integer values are absolute 60 fps frames."""
from pathlib import Path
import json,math
blocks=[
(0,958,'01','The address','宛先'),
(958,2065,'02','Into the box','投函'),
(2065,2951,'03','The first dance','子羊'),
(2951,3838,'04','The second dance','狼'),
(3838,4725,'05','The third dance','満月'),
(4725,5610,'06','Weightless','無重力'),
(5610,6497,'07','The dead-letter office','返送'),
(6497,7382,'08','The return','赤い印'),
(7382,8269,'09','Inside a letter','輪廻'),
(8269,9154,'10','The blank line','余白'),
(9154,10040,'11','Two measures','平行'),
(10040,10926,'12','The overnight post','夜間飛行'),
(10926,11814,'13','An impossible address','宛先不明'),
(11814,12699,'14','The mirror','薄氷'),
(12699,13586,'15','A reply','返事'),
(13586,14471,'16','Post without a destination','廃線'),
(14471,15546,'17','Departure cancelled','終点')]
assert sum(b-a for a,b,*_ in blocks)==15546
rail=(12,'Rail','12_Rail.mov',10040,10926)
def rail_data(post):
    tn=post/'Timing'/'Rail.json'
    fresh=post/'Build'/'Rail'/'track.json'
    if fresh.is_file():
        info=json.loads(fresh.read_text('utf8'))
        rows=[info[str(i)]for i in range(10040,10926)]
        keys=[j for j,z in enumerate(rows) if j==0 or z[0]!=rows[j-1][0]]+[len(rows)]
        track=[]
        for a,b in zip(keys,keys[1:]):
            layers=[]
            for lamp in range(1,5):
                lane=[]
                for j in range(a,b):
                    x,y,z,v=rows[j][lamp]
                    z=max(.1,z)
                    if not(-300<x<2220 and -240<y<1320):v=0
                    lane.append([j,round(x,1),round(y,1),round(z,2),v])
                active=[ix for ix,ob in enumerate(lane) if ob[4]]
                if active:layers.append([lamp,lane[active[0]:active[-1]+1]])
            track.append([a,b,rows[a][0],layers])
        tn.write_text(json.dumps(track,separators=(',',':')),'utf8')
    return json.loads(tn.read_text('utf8'))
def assemble(a,save,src,post):
    ids=[];plates=[];units=['motif','lens'];opt=dict(blocks=blocks)
    if a.kind in ('stairs','second'):
        units+=['type','carriage','paper','posting']
        if a.kind=='stairs':
            return save(a.tag,[],[],units,'function buildEdit(){var q=ascending(352);soundtrack(q,1416,352);q.time=113*F;return q;}',352,a.manual,a.half,opt)
        ids=cels[2]
        opt['stride']=projected(post,'FirstStep',958,1200)
        return save(a.tag,ids,[('Stride','02_Footfall.mov',242)],units,'function buildEdit(){var q=posting();soundtrack(q,958,1107);q.time=489*F;return q;}',1107,a.manual,a.half,opt)
    if a.kind=='animal':
        ids=[61,62,94,95,96,97,98,99]
        units+=['type','carriage','projection','dance','vox','menagerie']
        opt['run']=json.loads((post/'Timing'/'Marionettes.json').read_text('utf8'))
        plates.append(('Anamorph','10_Anamorph.mov',309))
        return save(a.tag,ids,plates,units,'function buildEdit(){var q=mobile();soundtrack(q,8269,443);q.time=66*F;return q;}',443,a.manual,a.half,opt)
    if a.kind=='first':
        ids=[1,2,3,4,11,21,120,132]
        units+=['type','carriage','address']
        plates.append(('Sorter','01_Sorter.mov',358))
        opt['departure']=projected(post,'Sorter',84,358)
        return save(a.tag,ids,plates,units,'function buildEdit(){var q=address();soundtrack(q,0,958);q.time=155*F;return q;}',958,a.manual,a.half,opt)
    if a.kind=='rail':
        _,name,fn,b,e=rail
        ids=[3,5,6,7,10,11,12,14,166];plates.append((name,fn,e-b))
        units+=['rail']
        opt['rail']=rail_data(post)
        return save(a.tag,ids,plates,units,'function buildEdit(){var q=nightPost(); soundtrack(q,10040,886);q.time=298*F;return q;}',886,a.manual,a.half,opt)
    if a.kind=='master'or(a.kind.startswith('r')and'_'in a.kind):return reel(a,save,src,post)
    raise ValueError(a.kind)

# A single source can issue a standalone sequence proof or the complete master.
names={
1:'address',2:'posting',3:'firstDance',4:'secondDance',5:'thirdDance',6:'gravity',7:'returned',8:'redStamp',9:'knot',10:'falseLight',11:'parallelTime',12:'nightPost',13:'noAddress',14:'thinIce',15:'theReply',16:'lostWing',17:'lastStop'}
cels={
1:[1,2,3,4,11,21,120,132],2:[9,10,11,12,13,14,15,18,21,53,137,138,139,140],
3:[14,18,61,62,63,64,65,67,68],
4:[18,29,61,62,63,64,65,67,68],5:[18,29,54,55,56,61,62,63,64,65,67,68],13:[27,28,29,30,57,58,59],
6:[5,6,7,71,72,78,158,159,160,162,163,164,165,166,167,168,169],7:[2,4,10,11,12,13,21,29,76,77,120,132,141,142,143,145,146,147],
8:[3,18,22,80,81,82,83,84,85,86,87,88,120],
9:[18,22,89,90,91,92,93,94],
10:[61,62,94,95,96,97,98,99,100,101,102,103,104,105,106],
11:[108,109,110,111,112],12:[3,5,6,7,10,11,12,14,166],14:[28,58,59,113,114,115,116,151,152,153,155,156,157],
15:[16,17,21,121,126],16:[3,120],17:[1,2,4,21,120,123,124,127,128,129,130,131,132,133]}
comps={
1:['address'],2:['posting'],3:['dance'],4:['dance','theatre'],5:['dance','tear'],
6:['projection','gravity'],7:['projection','gravity','return'],
8:['projection','dance','bells','unwind'],
9:['projection','dance','unwind','gravity','knot','infinity'], 
10:['projection','dance','gravity','vox','menagerie','wards','halo'],
11:['projection','gravity','cylinder','beat','staves','reach'],
12:['rail'],13:['projection','rail','clock'],
14:['projection','gravity','glass'],
15:['projection','gravity','nib','reply'],
16:['projection','gravity','flight','press'],
17:['projection','gravity','press','terminus','endband','tail']}
def reel(a,save,src,post):
    first,last=(1,17)if a.kind=='master' else map(int,a.kind[1:].split('_'))
    assert 1<=first<=last<=len(blocks)
    start=blocks[first-1][0];total=blocks[last-1][1]-start
    ids=set();units=['motif','lens','type','carriage','paper']
    chapters=[];plates=[];options=dict(blocks=blocks)
    for i in range(first,last+1):
        ids.update(cels[i]);units.extend(comps[i]);chapters.append(names[i])
        if i in (3,4,5,10,11):options['run']=json.loads((post/'Timing'/'Marionettes.json').read_text('utf8'))
        if i==1:
            plates.append(('Sorter','01_Sorter.mov',358))
            options['departure']=projected(post,'Sorter',84,358)
        if i==2:
            plates.append(('Stride','02_Footfall.mov',242))
            options['stride']=projected(post,'FirstStep',958,1200)
        if i==4:
            plates.append(('Round','04_Theatre.mov',887))
            options['rounds']=projected(post,'Round',2951,3838)
        if i in (6,7) and 'archive' not in options:
            plates.extend([('Archive','06_Archive.mov',1439),('Depth','06_Depth.mp4',1439)])
            options['archive']=projected(post,'Archive',4725,6164)
        if i==9:
            plates.extend([('Knot','09_Trefoil.mov',775),('Loops','09_Loops.mp4',775)])
            options['knot']=projected(post,'Knot',7465,8240)
        if i==10:
            plates.extend([('Anamorph','10_Anamorph.mov',309),('Lamp','10_Highlight.mov',332)])
            options['lamps']=projected(post,'Lamps',8712,9044)
        if i==11:
            plates.extend([('Cylinder','11_Cylinder.mov',443),('Chimes','11_Chimes.mp4',443),('Clouds','11_Clouds.mov',443),('Planes','11_Planes.mp4',443)])
            options['cuts']=json.loads((post/'Timing'/'BrassPins.json').read_text('utf8'))
            assert all(len(v)==4 and 0<=v[0]<443 and type(v[1]) is int and 0<=v[1]<36 and v[3] in (0,1) for v in options['cuts']), 'Cylinder cue data invalid'
            options['cylinder']=projected(post,'Cylinder',9154,9597)
            options['staff']=projected(post,'Staff',9597,10040)
        if i==17:
            plates.append(('Nimbus','17_Halo.mov',685))
            options['halo']=projected(post,'Nimbus',14692,15377)
        if i==16:
            plates.extend([('Works','16_LastFlight.mov',650),('Navigation','16_Beacons.mp4',650)])
            options['works']=projected(post,'WorksR',13586,14236)
        if i==15:
            plates.extend([('Tear','15_Capillary.mov',104),('Dart','15_Dart.mov',267)])
            options['drop']=projected(post,'DropR',12699,12803)
            options['dart']=projected(post,'Dart',13319,13586)
            options['nib']=json.loads((post/'Timing'/'Nib.json').read_text('utf8'))
        if i==14:
            plates.append(('Glass','14_Mirror.mov',764))
            options['ice']=projected(post,'Glass',11935,12699)
        if i==13:
            plates.extend([('Clock','13_Escapement.mov',888),('Key','13_Separation.mp4',888)])
            options['clock']=projected(post,'Clock',10926,11814)
        if i==12:
            _,name,fn,b,e=rail
            plates.append((name,fn,e-b));options['rail']=rail_data(post)
    units=list(dict.fromkeys(units));units.append('program')
    entry='function buildEdit(){return program([%s],%d,%d,%d);}'%(','.join(chapters),first,last,187 if first==1 else 109)
    return save(a.tag,ids,plates,units,entry,total,a.manual,a.half,options)

def projected(post,base,start,stop,keep=None):
    cache=post/'Timing'/(base+'.json')
    raw=post/'Build'/base/'track.json'
    if raw.is_file():
        records=json.loads(raw.read_text('utf-8'))
        assert all(str(j)in records for j in range(start,stop))
        groups=[]
        for f in range(start,stop):
            shot,*samples=records[str(f)]
            ix=f-start
            if not groups or shot!=groups[-1][2]:
                groups.append([ix,ix+1,shot,[]])
            row=groups[-1];row[1]=ix+1
            if keep and shot not in keep:continue
            row[-1].append([[round(min(30000,max(-30000,xx)),2),round(min(30000,max(-30000,yy)),2),round(zz,3)]for xx,yy,zz in samples])
        cache.write_text(json.dumps(groups,separators=(',',':')),'utf8')
    return json.loads(cache.read_text('utf8'))
