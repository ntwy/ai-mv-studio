"""Sample every frame of the saved Blender cameras. This never saves a scene.
Use Blender --background --factory-startup --disable-autoexec --python-exit-code 1.
The main table counts a camera once. Companion mattes are validated independently.
All half-open time ranges reserve the first frame after a shot for the next shot.
"""
from pathlib import Path
import json,csv,sys,math,bpy
if not bpy.app.background:raise RuntimeError('Background mode required. This opens multiple files.')
base=Path(__file__).resolve().parents[1]
sys.dont_write_bytecode=True
sys.path.insert(0,str(base/'Source'))
from plates import rows
from edit import blocks
from mathutils import Vector
out=base/'Review';out.mkdir(exist_ok=True)
def tc(n):
    return '%02d:%02d:%02d'%(n//3600,n//60%60,n%60)
def remap(row,a,b):
    for s,t,k in row['intervals']:
        if k<=a and b<=k+(t-s):
            return s+(a-k),s+(b-k)
    raise ValueError(('Scene shot crosses a gap in the feature',row['scene'],a,b))
def validate(row):
    fn=base/'Scene'/row['scene']
    bpy.ops.wm.open_mainfile(filepath=str(fn),load_ui=False,use_scripts=False)
    scene=bpy.context.scene
    start,end=row['start'],row['end']
    assert (scene.frame_start,scene.frame_end+1)==(start,end)
    assert scene.render.fps/scene.render.fps_base==60
    points=sorted([(m.frame,m.camera.name)for m in scene.timeline_markers if m.camera])
    assert points and points[0][0]==start and points[-1][0]<end
    result=[];trace=[];lenses=[];count=0
    for i,(a,name)in enumerate(points):
        b=points[i+1][0]if i+1<len(points)else end
        assert b>a
        m,t=remap(row,a,b)
        ch='+'.join(n for u,v,n,en,ja in blocks if u<t and v>m)
        loc=[];rot=[];lens=[];typ=set();dof=[];focus=[]
        for f in range(a,b):
            scene.frame_set(f)
            cam=scene.camera
            assert cam.name==name and cam.type=='CAMERA',(fn,f,name,cam.name)
            eye=cam.evaluated_get(bpy.context.evaluated_depsgraph_get())
            mat=eye.matrix_world
            p,r=mat.translation.copy(),mat.to_quaternion().normalized()
            loc.append(p);rot.append(r)
            d=eye.data;typ.add(d.type)
            assert d.type in ('PERSP','ORTHO') and d.lens>0 and d.ortho_scale>0
            num=d.lens if d.type=='PERSP'else d.ortho_scale
            lens.append(num);dof.append('yes' if d.dof.use_dof else 'no')
            if d.dof.use_dof:
                if d.dof.focus_object:
                    point=d.dof.focus_object.matrix_world.translation
                    focus.append(abs((point-p).dot(r@Vector((0,0,-1)))))
                else:focus.append(d.dof.focus_distance)
            settings=[*p,*r,num,d.sensor_width,d.sensor_height,d.shift_x,d.shift_y,d.clip_start,d.clip_end]
            if not all(math.isfinite(x)for x in settings):raise ValueError((name,f))
            if r.w<0:settings[3:7]=[-q for q in settings[3:7]]
            trace.append([f,d.type,*settings])
            count+=1
        assert len(typ)==1
        travel=sum((p-q).length for p,q in zip(loc,loc[1:]))
        sweep=0.
        for r,s in zip(rot,rot[1:]):
            angle=r.rotation_difference(s).angle
            sweep+=math.degrees(min(angle,2*math.pi-angle))
        ortho='ORTHO' in typ
        if not ortho:lenses+=lens
        result.append(dict(chapter=ch,master_in=m,master_out=t,tc_in=tc(m),tc_out=tc(t),
                    scene=row['scene'],plate=row['plate'],scene_in=a,scene_out=b,plate_in=a-start,
                    length=b-a,camera=name,projection=next(iter(typ)),unit='width'if ortho else'mm',
                    first=round(lens[0],3),last=round(lens[-1],3),low=round(min(lens),3),high=round(max(lens),3),
                    travel_units=round(travel,4),rotation_degrees=round(sweep,3),
                    dof='/'.join(sorted(set(dof))),
                    focus_min=round(min(focus),4)if focus else'',focus_max=round(max(focus),4)if focus else''))
    assert count==end-start
    return result,trace,lenses
allrows=[];checks=[];journeys={};glass=[];summary=[];samples=0;bindings=0
for row in rows():
    shots,trace,lenses=validate(row)
    iskey=row['mode']!='Night'
    key=(row['start'],row['end'])
    paired='';delta=None
    if not iskey:
        assert key not in journeys
        journeys[key]=(row['scene'],trace)
        allrows+=shots;glass+=lenses
    else:
        paired,record=journeys[key]
        assert len(record)==len(trace)and all(x[:2]==y[:2] for x,y in zip(record,trace))
        delta=max(abs(i-j)for x,y in zip(record,trace)for i,j in zip(x[2:],y[2:]))
        checks.append([row['scene'],paired,delta])
    samples+=len(trace);bindings+=len(shots)
    summary.append(dict(file=row['scene'],samples=len(trace),cameras=len(shots),
             match=paired or None,maxParameterDifference=delta))
    print('Camera',row['scene'],len(trace),len(shots),paired,delta,flush=True)
assert len(allrows)==131 and bindings==201 and len(checks)==6
with (out/'Camera_Map.csv').open('w',encoding='utf-8-sig',newline='')as fp:
    w=csv.DictWriter(fp,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
report=dict(rate=60,rangeConvention='[in,out)',sampleCount=samples,markers=bindings,
     primaryBindings=len(allrows),auxiliaryBindings=bindings-len(allrows),minLensMM=min(glass),
     maxLensMM=max(glass),scenes=summary)
(out/'Camera_Audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8')
print('Evaluated',samples,'frames',len(allrows),'primary',len(checks),'matte pairs',min(glass),max(glass))
assert all(d<.0001 for x,y,d in checks),checks
