"""Night Post | shared cinema and model tools, Blender 5.3
All sets are regular meshes. Actions, scene markers and editorial cameras are native.
This module is a standalone background build tool. Never reset an interactive workspace.
"""
import sys,random,math,os,time,json,struct,argparse,pathlib
from math import pi,sin,cos,tan,radians as rad, sqrt, atan2, floor
from pathlib import Path
import bpy,mathutils as mu
from mathutils import Matrix,Vector as V,Quaternion
from bpy_extras.object_utils import world_to_camera_view
import numpy as np
if not bpy.app.background:raise RuntimeError('Build only in separate background mode')
ROOT=Path(__file__).resolve().parents[1]
TAU=2*pi
def lin(h):
    if isinstance(h,(list,tuple)):return list(h[:3])
    def f(i):
        v=int(h[i:i+2],16)/255
        return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
    return [f(i) for i in (0,2,4)]
def rgb(h,ex=1):return [v*ex for v in lin(h)]+[1.]
def sat(x):return max(0,min(1,x))
def norm(f,a,b):return sat((f-a)/(b-a))
def ss(x):
    y=sat(x)
    return y*y*(3-2*y)
def smooth(f,a,b):return ss(norm(f,a,b))
def mix(a,b,t):return a+(b-a)*t
def mixv(a,b,t):return V(a)+(V(b)-V(a))*t
def fade(t,k=3):return 1-(1-sat(t))**k
def ease(t,k=3):
    t=sat(t)
    return (.5*(2*t)**k) if t<.5 else (1-.5*(2-2*t)**k)
def brake(t,opening=.43,takeoff=.18):
    return (1-opening-takeoff)*t+opening*fade(t,5)+takeoff*t**5
def sample(keys,f):
    if f<=keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:return mix(x,y,(f-a)/(b-a))
    return keys[-1][1]
def island(f,peaks,fall=6):
    return sum(math.exp(-(f-w)/fall) for w in peaks if f>=w and f-w<fall*7)
def stretch(f,a,b):return (f-a)/max(1,b-a)
def roll(degs,axis='Y'):return Matrix.Rotation(rad(degs),3,axis)
def xyz(c):return tuple(c) if c is not None else (0,0,0)
def args():
    p=argparse.ArgumentParser()
    p.add_argument('--file',type=str,default='')
    p.add_argument('--frames',type=str,default='')
    p.add_argument('--size',type=int,default=50)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--device',choices=['CPU','CUDA','OPTIX','AUTO'],default='AUTO')
    p.add_argument('--name',type=str,default='Preview')
    p.add_argument('--skip',action='store_true')
    p.add_argument('--no-mb',action='store_true')
    p.add_argument('--keep',action='store_true')
    p.add_argument('--mode',type=str,default='Night')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
def hardware(scene,backend):
    scene.cycles.device='CPU'
    if backend=='CPU':return
    p=bpy.context.preferences.addons["cycles"].preferences
    for k in (['OPTIX','CUDA','HIP','METAL'] if backend=='AUTO' else [backend]):
        try:p.compute_device_type=k;p.refresh_devices()
        except Exception:continue
        if any(d.type==k for d in p.devices):
            for d in p.devices:d.use=(d.type==k)
            scene.cycles.device='GPU'
            print('Accelerator',k,flush=True)
            return
    print('CPU fallback',flush=True)
def setup(title,start,end,sky='0A0A27',alpha=False,blur=.38):
    global S, MAIN, LIB
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene;S.name=title
    S.render.engine='CYCLES';S.render.resolution_x=1920;S.render.resolution_y=1080;S.render.resolution_percentage=100
    S.render.fps=60;S.render.fps_base=1.;S.frame_start=start;S.frame_end=end-1
    S.cycles.samples=12;S.cycles.use_denoising=False;S.cycles.use_adaptive_sampling=False
    S.cycles.max_bounces=2;S.cycles.glossy_bounces=1;S.cycles.diffuse_bounces=0;S.cycles.transmission_bounces=2
    S.cycles.transparent_max_bounces=5;S.cycles.sample_clamp_indirect=6.
    S.cycles.use_light_tree=False
    S.render.use_persistent_data=True;S.render.use_motion_blur=blur>0;S.render.motion_blur_shutter=blur
    S.render.motion_blur_position='CENTER'
    S.render.film_transparent=alpha;S.render.image_settings.file_format='PNG'
    S.render.image_settings.color_mode='RGBA' if alpha else 'RGB';S.render.image_settings.compression=10
    S.render.filepath='//Plates/'+title[:2]+'-'
    S.view_settings.view_transform='Standard';S.view_settings.look='None'
    S.world=bpy.data.worlds.new('Beyond the glass')
    S.world.color=tuple(lin(sky));S.world.use_nodes=True
    w=S.world.node_tree
    nd=w.nodes.get('Background')
    if not nd:
        nd=w.nodes.new('ShaderNodeBackground')
        wo=w.nodes.new('ShaderNodeOutputWorld');w.links.new(nd.outputs[0],wo.inputs['Surface'])
    nd.inputs[0].default_value=rgb(sky)
    nd.inputs[1].default_value=1
    S['Entry at 60 fps']=start;S['Exit exclusive']=end
    S['Plate instructions']='Timeline cameras are bound on editorial cuts. File paths relative to this scene. Set the render output folder before running.'
    MAIN=col('00 | Camera cuts');LIB={}
    return S
def col(name,par=None):
    c=bpy.data.collections.new(name);(par or S.collection).children.link(c)
    return c
def obj(name,dat=None,par=None,c=None):
    o=bpy.data.objects.new(name,dat)
    (c or MAIN).objects.link(o)
    if par:o.parent=par
    if dat is None:o.empty_display_type='PLAIN_AXES';o.empty_display_size=.55
    return o
def put(o,p=None,r=None,scale=None):
    if p is not None:o.location=p
    if r is not None:o.rotation_euler=tuple(rad(k) for k in r)
    if scale is not None:o.scale=scale if isinstance(scale,(list,tuple,V)) else (scale,)*3
    return o
def pin(o,f,p=None,r=None,scale=None):
    put(o,p,r,scale)
    for k,it in zip(('location','rotation_euler','scale'),(p,r,scale)):
        if it is not None:o.keyframe_insert(data_path=k,frame=f)
def linear():
    for act in bpy.data.actions:
        for layer in act.layers:
            for strip in layer.strips:
                for c in strip.channelbags:
                    for fc in c.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation='LINEAR'
def mark(f,name,cam=None):
    o=S.timeline_markers.new(name,frame=f)
    if cam:o.camera=cam
    return o
def camera(name,start,end,func,step=2,parent=None):
    data=bpy.data.cameras.new(name)
    oc=obj(name,data,parent)
    oc.rotation_mode='QUATERNION'
    data.clip_start=.035;data.clip_end=1600
    data.lens_unit='MILLIMETERS';data.sensor_width=36
    data.show_passepartout=True;data.passepartout_alpha=.9
    prev=None
    for f in sorted(set([*range(start-1,end+1,step),start,end,end+1])):
        p,tar,bank,lens=func(f,stretch(f,start,end))
        q=(V(tar)-V(p)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),rad(bank))
        if prev is not None and prev.dot(q)<0:q.negate()
        prev=q.copy()
        oc.location=p;oc.rotation_quaternion=q
        data.lens=lens
        oc.keyframe_insert(data_path='location',frame=f)
        oc.keyframe_insert(data_path='rotation_quaternion',frame=f)
        data.keyframe_insert(data_path='lens',frame=f)
    if not S.camera:S.camera=oc
    mark(start,name,oc)
    return oc
def sun(name,pt,tar,color,strength,shape='AREA',size=4):
    l=bpy.data.lights.new(name,shape);l.energy=strength;l.color=lin(color)
    if shape=='AREA':l.shape='DISK';l.size=size
    if shape=='SUN':l.angle=rad(size)
    o=obj(name,l)
    o.location=pt;o.rotation_euler=(V(tar)-V(pt)).to_track_quat('-Z','Y').to_euler()
    return o
def material(name,c):
    m=bpy.data.materials.new(name);m.diffuse_color=rgb(c);m.use_nodes=True
    m.node_tree.nodes.clear()
    try:m.cycles.emission_sampling_method='NONE'
    except Exception:pass
    LIB[name]=m
    return m
def output(mat,shade):
    nt=mat.node_tree;out=nt.nodes.new('ShaderNodeOutputMaterial')
    out.location=(650,0);nt.links.new(shade,out.inputs['Surface'])
    return mat
def paint(name,tone,strength=1):
    m=material(name,tone); nt=m.node_tree
    sh=nt.nodes.new('ShaderNodeEmission');sh.location=(400,0)
    sh.inputs[0].default_value=rgb(tone);sh.inputs[1].default_value=strength
    return output(m,sh.outputs[0])
def litho(name,down,half,up,shine='',fres=.15,key=(.39,-.47,.79),breaks=(.20,.48,.69)):
    m=material(name,half);nt=m.node_tree;link=nt.links.new
    def node(t,x,y=0):
        a=nt.nodes.new(t);a.location=(x,y);return a
    normal=node('ShaderNodeNewGeometry',-995)
    light=node('ShaderNodeVectorMath',-790);light.operation='DOT_PRODUCT'
    link(normal.outputs['Normal'],light.inputs[0]);light.inputs[1].default_value=key
    shift=node('ShaderNodeMath',-575);shift.operation='MULTIPLY_ADD'
    link(light.outputs['Value'],shift.inputs[0]);shift.inputs[1].default_value=.5;shift.inputs[2].default_value=.5
    ramp=node('ShaderNodeValToRGB',-390)
    link(shift.outputs[0],ramp.inputs[0])
    cr=ramp.color_ramp;cr.interpolation='EASE'
    cr.elements[0].position=breaks[0];cr.elements[0].color=rgb(down)
    cr.elements[1].position=breaks[-1];cr.elements[1].color=rgb(up)
    cr.elements.new(breaks[1]).color=rgb(half)
    sh=node('ShaderNodeEmission',98)
    link(ramp.outputs[0],sh.inputs[0])
    if shine:
        fr=node('ShaderNodeLayerWeight',-369,-290);fr.inputs['Blend'].default_value=.48
        ed=node('ShaderNodeMath',-140,-275);ed.operation='POWER'
        link(fr.outputs['Facing'],ed.inputs[0]);ed.inputs[1].default_value=max(1.,1./fres)
        mix=node('ShaderNodeMixRGB',-75,25);link(ed.outputs[0],mix.inputs[0]);link(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=rgb(shine)
        link(mix.outputs[0],sh.inputs[0])
    return output(m,sh.outputs[0])
def alloy(name,tone,light='FFF6E1',rough=.16,lum=.21):
    m=material(name,tone);nt=m.node_tree;link=nt.links.new
    mat=nt.nodes.new('ShaderNodeBsdfPrincipled');mat.location=(-90,30)
    mat.inputs['Base Color'].default_value=rgb(tone)
    mat.inputs['Roughness'].default_value=rough;mat.inputs['Metallic'].default_value=.9
    mat.inputs['Emission Color'].default_value=rgb(light);mat.inputs['Emission Strength'].default_value=lum
    return output(m,mat.outputs[0])
def house():
    paint('00 ink','0B0826')
    paint('01 iron','1E193F')
    paint('02 void','07051B')
    paint('03 ivory','F7E8D7')
    paint('04 flame','FF374D')
    paint('05 pool','8FE9FF',1.14)
    paint('06 lemon','FFC57C',1.42)
    paint('07 lamp','FFF3D7',1.55)
    paint('08 red','EC174C')
    paint('09 ice','CBD6FF')
    paint('10 wisteria','8B82ED')
    paint('11 hydrangea','464FB9')
    paint('12 magenta','FC659B')
    paint('13 plum','69163F')
    paint('14 tangerine','FF6942')
    paint('15 paper','F8F3EE')
    paint('16 azure','439EFE')
    paint('17 maroon','9D1741')
    paint('18 jade','3ADACB')
    paint('19 apricot','FFBA92')
    litho('20 indigo','07051B','231C4C','5659BB','96B6FF')
    litho('21 enamel','180D36','7A2550','FA414A','FF9A82')
    litho('22 parchment','47276E','C8A7CA','FFF3DC','FFF7D1',key=(-.24,-.38,.88))
    litho('23 steel','100B32','3A3776','899EDB','AFE1F5')
    litho('24 porcelain','1C1442','565293','BDE2FD','DFF4FF')
    litho('25 bruise','120829','32133E','A52C63','FF6680')
    litho('26 ultramarine','0B0935','243880','637FFF','ACE2FF',.21)
    litho('27 rubber','050519','100C2B','211D4E','423E8D',.06)
    litho('28 charmine','1C133F','7C113D','F72C52','FFD194',.18,(-.62,-.55,.55))
    litho('29 gold','31142F','CD604B','FFC77E','FFF9D2',.24)
    alloy('30 mercury','C7D4FF','2C3162',.09,.45)
    alloy('31 cobalt','4B69B9','221D5B',.17,.41)
    alloy('32 rose','FDB1D9','AC1F3B',.14,.25)
    alloy('33 gold','FFC893','AE333B',.09,.30)
    alloy('34 window','6E68CB','100C33',.13,.45)
def lib(index):return list(LIB.values())[index] if type(index)==int else LIB[index] if type(index)==str else index

class Mesh:
    def __init__(self):self.v=[];self.f=[];self.mi=[];self.sm=[]
    def push(self,verts,faces,mat,smooth=False):
        base=len(self.v);self.v.extend(tuple(v) for v in verts)
        self.f.extend(tuple(i+base for i in face) for face in faces)
        self.mi.extend(list(mat) if type(mat)==list else [mat]*len(faces))
        self.sm.extend([smooth]*len(faces))
    def face(self,verts,m):self.push(verts,[list(range(len(verts)))],m)
    def box(self,ctr,d,m,R=None):
        x,y,z=ctr;a,b,c=d[0]*.5,d[1]*.5,d[2]*.5
        verts=[(-a,-b,-c),(a,-b,-c),(a,b,-c),(-a,b,-c),(-a,-b,c),(a,-b,c),(a,b,c),(-a,b,c)]
        if R is None:verts=[(a+x,b+y,c+z)for a,b,c in verts]
        else:verts=[V(ctr)+R@V(v)for v in verts]
        self.push(verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
    def bar(self,a,b,r,m,depth=None):
        p=V(a);v=V(b)-p
        self.box(p+.5*v,(r,depth or r,v.length),m,v.to_track_quat('Z','Y').to_matrix())
    def cylinder(self,a,b,r,m,n=10,r2=None,cap=None,smooth=False):
        v=V(b)-V(a);h=v.normalized()
        u=h.orthogonal().normalized();w=h.cross(u)
        rim=[cos(i*TAU/n)*u+sin(i*TAU/n)*w for i in range(n)]
        verts=[V(a)+p*r for p in rim]+[V(b)+p*(r if r2 is None else r2) for p in rim]
        self.push(verts,[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)],m,smooth)
        if cap is not False:
            c=m if cap is None else cap
            self.face(verts[:n][::-1],c);self.face(verts[n:],c)
    def prism(self,poly,delta,m,cap=None):
        n=len(poly);end=[V(p)+V(delta) for p in poly]
        self.push([*poly,*end],[(i,(i+1)%n,n+(i+1)%n,n+i)for i in range(n)],m)
        self.face(poly[::-1],m if cap is None else cap);self.face(end,m if cap is None else cap)
    def ring(self,o,u,w,inside,outside,m,n=64,start=0,end=TAU,solid=0,side=None):
        # radii around u and w, the normal is u cross w
        u=V(u);w=V(w);o=V(o);h=u.cross(w).normalized()
        v=[(cos(mix(start,end,i/n))*u+sin(mix(start,end,i/n))*w) for i in range(n+1)]
        verts=[o+vec*r for vec in v for r in (inside,outside)]
        idx=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]
        self.push(verts,idx,m)
        if solid:
            b=[p-h*solid for p in verts];self.push(b,[face[::-1] for face in idx],m)
            for k in range(n):
                i=2*k
                mat=m if side is None else side
                self.face((verts[i],verts[i+2],b[i+2],b[i]),mat)
                self.face((verts[i+3],verts[i+1],b[i+1],b[i+3]),mat)
    def merge(self,other,M=None,off=(0,0,0),mat=None,sc=1):
        off=V(off);b=len(self.v)
        if M is not None:self.v.extend(tuple(M@(V(v)*sc)+off)for v in other.v)
        else:self.v.extend(tuple(V(v)*sc+off)for v in other.v)
        self.f.extend(tuple(i+b for i in f)for f in other.f)
        self.mi.extend([mat]*len(other.mi) if mat is not None else other.mi);self.sm.extend(other.sm)
    def data(self,name):
        mats=list(dict.fromkeys(self.mi));ix={v:i for i,v in enumerate(mats)}
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f)
        for m in mats:me.materials.append(lib(m))
        assert len(self.mi)==len(self.f)
        me.polygons.foreach_set('material_index',np.array([ix[i] for i in self.mi],dtype=np.int32))
        if any(self.sm):me.polygons.foreach_set('use_smooth',np.asarray(self.sm,dtype=np.bool_))
        me.update()
        return me
    def done(self,name,par=None,c=None,bevel=0):
        o=obj(name,self.data(name),par,c)
        if bevel:
            md=o.modifiers.new('Rolled edges','BEVEL');md.width=bevel;md.segments=2
            md.limit_method='ANGLE';md.use_clamp_overlap=True
        return o
def text3(name,word,mat,size,depth=0.02,fontfile='ShipporiMincho-Regular.ttf',par=None,c=None,bevel=0):
    path=ROOT/'Fonts'/fontfile
    font=bpy.data.fonts.load(str(path),check_existing=True)
    data=bpy.data.curves.new(name,type='FONT');data.align_x='CENTER';data.align_y='CENTER'
    data.body=word;data.font=font;data.resolution_u=6;data.size=size;data.extrude=depth
    data.bevel_depth=bevel;data.bevel_resolution=1
    data.materials.append(lib(mat))
    o=obj(name,data,par,c)
    return o
def project(s,o,point=(0,0,0)):
    p=o.matrix_world@V(point)
    uv=world_to_camera_view(s,s.camera,p)
    return [round(uv[0]*1920,2),round(1080-uv[1]*1080,2),round(uv.z,4)]
def render(s,a,track=None):
    if a.file and not a.file.endswith('.blend'):raise ValueError('Scene file extension')
    if a.file and not a.keep:
        fn=ROOT/'Scene'/a.file
        if fn.exists():raise RuntimeError('Choose a different filename. This scene already exists')
        linear();s.frame_set(s.frame_start)
        bpy.context.view_layer.update()
        for screen in bpy.data.screens:
            for ar in screen.areas:
                if ar.type=='VIEW_3D':
                    st=ar.spaces.active;st.region_3d.view_perspective='CAMERA'
                    st.shading.type='SOLID';st.shading.color_type='MATERIAL';st.shading.light='FLAT'
                    st.overlay.show_overlays=False;st.clip_end=1600
        for f in bpy.data.fonts:
            if f.filepath and f.filepath!='<builtin>':
                try:f.pack()
                except Exception:pass
        s.cycles.samples=a.samples
        s.render.filepath='//../Build/'+a.name+'/f#####'
        bpy.ops.wm.save_as_mainfile(filepath=str(fn),compress=True)
        print('Scene saved',fn.name,flush=True)
    if not a.frames:return
    if not a.keep:linear()
    output=ROOT/'Build'/a.name
    output.mkdir(parents=True,exist_ok=True)
    hardware(s,a.device)
    s.render.resolution_percentage=a.size
    s.cycles.samples=a.samples
    if a.samples<6:s.cycles.use_animated_seed=False
    if a.no_mb:s.render.use_motion_blur=False
    frames=[]
    for r in a.frames.split(','):
        if ':' in r:
            ii=[int(n)for n in r.split(':')]
            frames+=list(range(*ii))
        elif r=='all':frames+=list(range(s.frame_start,s.frame_end+1))
        else:frames+=[int(r)]
    times=[];tout=time.perf_counter()
    tags={}
    print('Frames',len(frames),flush=True)
    for f in frames:
        filename=output/('f%05d.png'%f)
        if filename.exists() and a.skip and filename.stat().st_size>1024:continue
        t0=time.perf_counter()
        s.frame_set(f);s.render.filepath=str(filename)
        if track:tags[str(f)]=track(f)
        bpy.ops.render.render(write_still=True)
        times.append(time.perf_counter()-t0)
        print('SHOT',s.camera.name,f,'in %.3fs'%times[-1],'total %.1f'%(time.perf_counter()-tout),flush=True)
    if tags:(output/'track.json').write_text(json.dumps(tags,ensure_ascii=False),'utf8')
    print('RATE',len(times),round(sum(times),1),'sec, median',round(float(np.median(times)),3) if times else '---',flush=True)

