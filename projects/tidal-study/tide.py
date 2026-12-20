"""Tidal Study / optical tide clock. Blender 5.x in background mode.
See README.md. Scene, materials, motion, lenses and light are constructed locally.
The frame clock is the same one used by the edit. The projected index is measured
from the evaluated camera, never re-simulated in the compositor.
"""
import argparse
from fractions import Fraction
import json
from math import sin, cos, pi, atan2, sqrt, exp, floor, radians
from pathlib import Path
import random
import re
import sys
import time

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V, Quaternion

tau=2*pi
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
rng=random.Random(101)

if not bpy.app.background:
    raise RuntimeError("Use a new background Blender process")
parser=argparse.ArgumentParser()
parser.add_argument("folder",type=Path)
parser.add_argument("--version",default="Optics")
parser.add_argument("--frames",default="all",help="all, none or comma-separated frames/ranges like 15,115:135")
parser.add_argument("--samples",type=int,default=48)
parser.add_argument("--size",type=int,default=100)
parser.add_argument("--device",choices=["CPU","AUTO","OPTIX","CUDA","HIP","METAL","ONEAPI"],default="AUTO")
parser.add_argument("--resume",action="store_true",help="Skip existing frames after checking render parameters")
a=parser.parse_args(sys.argv[sys.argv.index("--")+1:])
root=a.folder.resolve()
data=json.loads((root/"score.json").read_text("utf8"))
if data.get("exercise")!="Tidal Study":
    raise ValueError("Run mv.py demo first")
if not re.fullmatch("[A-Za-z][A-Za-z0-9_]{0,35}",a.version) or not (10<=a.size<=200 and 1<=a.samples<=1024):
    raise ValueError("Use a valid revision, sample count and size")
fps=Fraction(data["fps"])
if not (12<=fps<=99):
    raise ValueError("Choose 12..99 fps for this study")
n=data["frames"]
folder=root/"Build"/a.version
blend=root/"Scene"/(a.version+".blend")
meta=folder/"render.json"
def ticket():
    import hashlib
    return dict(schema=1,frames=n,fps=str(fps),samples=a.samples,size=a.size,
                blender=bpy.app.version_string,scene=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
if blend.exists() or folder.exists():
    if not a.resume or not meta.exists() or not blend.exists() or json.loads(meta.read_text("utf8"))!=ticket():
        raise ValueError("Choose a fresh --version, or --resume an identical setup")
else:
    folder.mkdir(parents=True)

def idx(t):
    return int(floor(t*float(fps)+.5))
cuts=[0,idx(2.25),idx(4.75),idx(9.75),n]
beats=[.25+i*.5 for i in range(8)]+[4.75+i*.625 for i in range(8)]+[9.75]
def clip(z):
    return min(max(z,0),1)
def u(t,a,b):
    return clip((t-a)/(b-a))
def smooth(t,a,b):
    s=u(t,a,b)
    return s*s*(3-2*s)
def pulse(t):
    return max((exp(-8.2*(t-k)) for k in beats if k<=t+.00001),default=0.)
def rise(t):
    return smooth(t,1.05,3.79)*.55+smooth(t,4.55,5.89)*.45
def fall(t):
    return smooth(t,9.39,11.68)
def active(t):
    return (1-smooth(t,3.71,4.26)) + smooth(t,4.68,4.88)
def key(o,frame,*props):
    for prop in props:
        o.keyframe_insert(prop,frame=frame)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.name="TIDE      /      The last light"
r=sc.render
r.engine="CYCLES"
r.resolution_x=1920
r.resolution_y=1080
r.resolution_percentage=a.size
r.fps=round(float(fps))
r.fps_base=r.fps/float(fps)
r.use_persistent_data=True
r.use_motion_blur=True
r.motion_blur_shutter=.33
r.image_settings.file_format='PNG'
r.image_settings.color_mode='RGB'
r.image_settings.color_depth='16'
r.image_settings.compression=10
sc.frame_start=0
sc.frame_end=n-1
sc.cycles.samples=a.samples
sc.cycles.max_bounces=7
sc.cycles.glossy_bounces=4
sc.cycles.transmission_bounces=6
sc.cycles.diffuse_bounces=1
sc.cycles.use_denoising=True
sc.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
sc.cycles.use_animated_seed=False
sc.cycles.sample_clamp_indirect=9
sc.cycles.use_adaptive_sampling=True
sc.cycles.adaptive_threshold=.025
sc.view_settings.view_transform="AgX"
sc.view_settings.look="AgX - Medium High Contrast"
sc.view_settings.exposure=.08

def group(name):
    c=bpy.data.collections.new(name)
    sc.collection.children.link(c)
    return c
def obj(name,mesh=None,owner=None,at=(0,0,0)):
    o=bpy.data.objects.new(name,mesh)
    G.objects.link(o)
    o.parent=owner
    o.location=at
    if not mesh:o.empty_display_size=.08
    return o
def rgb(s):
    a=[int(s[j:j+2],16)/255 for j in (0,2,4)]
    return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in a)+(1.,)
def node(tree,kind,at=(0,0)):
    x=tree.nodes.new(kind)
    x.location=at
    return x
def shader(name,hex,metal=0,rough=.26,light=0,trans=0):
    mat=bpy.data.materials.new(name)
    mat.diffuse_color=rgb(hex)
    mat.use_nodes=True
    tree=mat.node_tree
    p=tree.nodes.get("Principled BSDF")
    if p is None:
        p=node(tree,'ShaderNodeBsdfPrincipled')
        out=node(tree,'ShaderNodeOutputMaterial',(370,0))
        tree.links.new(p.outputs[0],out.inputs["Surface"])
    for name,v in {"Base Color":rgb(hex),"Metallic":metal,"Roughness":rough,
                   "Transmission Weight":trans,"IOR":1.46,"Emission Color":rgb(hex),
                   "Emission Strength":light}.items():
        p.inputs[name].default_value=v
    return mat
def etch(mat,scale,amp,depth,factor=(1,1,1),pointer=None):
    t=mat.node_tree
    co=node(t,"ShaderNodeTexCoord",(-1060,80))
    if pointer:co.object=pointer
    mul=node(t,"ShaderNodeVectorMath",(-847,80))
    mul.operation="MULTIPLY"
    mul.inputs[1].default_value=factor
    no=node(t,"ShaderNodeTexNoise",(-620,80))
    no.inputs["Scale"].default_value=scale
    no.inputs["Detail"].default_value=3.6
    no.inputs["Roughness"].default_value=.55
    bump=node(t,"ShaderNodeBump",(-320,80))
    bump.inputs["Strength"].default_value=amp
    bump.inputs["Distance"].default_value=depth
    t.links.new(co.outputs["Object"],mul.inputs[0])
    t.links.new(mul.outputs[0],no.inputs[0])
    t.links.new(no.outputs["Fac"],bump.inputs["Height"])
    t.links.new(bump.outputs["Normal"],t.nodes.get("Principled BSDF").inputs["Normal"])

gold=shader("01    /    Brushed sun","D59243",.92,.245)
etch(gold,175,.165,.00078,(.12,1,1))
edge=shader("02    /    Polished brass","FFCB7A",1,.135)
blue=shader("03    /    Enamel","064854",.66,.22)
black=shader("04    /    Ancient bronze","271B1A",.71,.34)
pearl=shader("05    /    Mother of pearl","F2DEB0",.25,.225)
ruby=shader("06    /    Red silk","C63B16",.32,.23)
phosphor=shader("07    /    Luminous indices","58F7EA",.16,.2,3.3)
ember=shader("08    /    Incandescent","FF8025",.12,.17,5.23)
glass=shader("09    /    Optical crown","B0F3EF",.06,.042,0.,.965)
smoke=shader("10    /    Verdigris","187B7A",.63,.29)
water=shader("11    /    Salt water","045263",.515,.123)
sunlight=shader("12    /    Sun","FF9349",.0,.06,9.5)
G=group("01     /     A mechanical tide")
gimbal=obj("00    /    Tidal elevation")
rotor=obj("01    /    Polar axis",owner=gimbal)
frame=obj("02    /    Equator",owner=rotor)
drum=obj("03    /    Seconds",owner=frame)
core=obj("04    /    Pupil",owner=frame)
pinwheel=obj("05    /    Petal drive",owner=frame)


class Parts:
    """Turned profiles and stamped metal collected into one evaluated mesh per assembly."""
    def __init__(self):
        self.verts=[]
        self.faces=[]
        self.slots=[]
        self.mats={}
        self.smoothed=[]
    def face(self,loop,m,smooth=False):
        self.slots.append(self.mats.setdefault(m,len(self.mats)))
        self.faces.append(loop)
        self.smoothed.append(smooth)
    def turn(self,profile,m,count=192,start=0,end=tau,offset=(0,0,0),closed=True,rounding=False):
        j=len(self.verts)
        k=len(profile)
        dx,dy,dz=offset
        partial=abs(end-start-tau)>.00001
        for i in range(count+partial):
            ang=start+(end-start)*i/count
            self.verts.extend([(dx+sin(ang)*r,dy+y,dz+cos(ang)*r)for r,y in profile])
        for i in range(count):
            p=j+i*k
            q=(p+k) if i<count-1 or partial else j
            for x in range(k-(not closed)):
                z=(x+1)%k
                self.face((p+x,q+x,q+z,p+z),m,rounding or abs(profile[z][1]-profile[x][1])>.0001)
        if partial and closed:
            self.face(tuple(j+x for x in range(k)),m)
            self.face(tuple(j+count*k+x for x in reversed(range(k))),m)
    def hoop(self,r,w,y,height,m,bevel=0,**kw):
        v=min(bevel,.45*w,.45*height)
        a,b,c,d=r-w*.5,r+w*.5,y-height*.5,y+height*.5
        cross=[(a,c),(b,c),(b,d),(a,d)] if not v else [
            (a,c+v),(a+v,c),(b-v,c),(b,c+v),(b,d-v),(b-v,d),(a+v,d),(a,d-v)]
        self.turn(cross,m,**kw)
    def gem(self,r,depth,y,m,x=0,z=0,size=40,facets=12):
        # Both optical poles have a shared vertex. A tiny axial hole can refract
        # into two highly visible black dots in the macro shot.
        base=len(self.verts)
        self.verts.extend([(x,y-depth,z),(x,y+depth,z)])
        first=base+2
        count=facets-1
        for j in range(size):
            phi=tau*j/size
            for i in range(1,facets):
                alpha=pi*(i/facets-.5)
                self.verts.append((x+r*cos(alpha)*sin(phi),y+depth*sin(alpha),z+r*cos(alpha)*cos(phi)))
        for j in range(size):
            a=first+j*count
            b=first+((j+1)%size)*count
            self.face((base,b,a),m,True)
            for i in range(count-1):
                self.face((a+i,b+i,b+i+1,a+i+1),m,True)
            self.face((a+count-1,b+count-1,base+1),m,True)
    def stamp(self,points,m,y,h):
        # Points are specified clockwise in the X,Z view, facing -Y.
        j=len(self.verts)
        k=len(points)
        self.verts.extend([(x,q,z)for q in (y-h*.5,y+h*.5) for x,z in points])
        top=tuple(j+t for t in reversed(range(k)))
        self.face(top,m)
        self.face(tuple(j+k+t for t in range(k)),m)
        for i in range(k):
            p=j+i
            q=j+(i+1)%k
            self.face((p,q,q+k,p+k),m)
    def stick(self,angle,start,end,width,y,h,m):
        x,z=sin(angle),cos(angle)
        self.stamp([(r*x+w*width*z,y1) for r,w in [(start,-.5),(end,-.5),(end,.5),(start,.5)]
                    for y1 in [r*z-w*width*x]],m,y,h)
    def done(self,name,parent,at=(0,0,0)):
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.verts,[],self.faces)
        me.update()
        for m in self.mats:me.materials.append(m)
        me.polygons.foreach_set("material_index",self.slots)
        me.polygons.foreach_set("use_smooth",self.smoothed)
        return obj(name,me,parent,at)

# Brass calendar, five minute ticks, drilled recesses and pins.
a0=Parts()
a0.hoop(1.515,.121,0,.12,gold,.012)
a0.hoop(1.515,.089,-.061,.008,blue,.003)
for radius in (1.453,1.473,1.558,1.577):
    a0.hoop(radius,.006,-.066,.011,edge,.002)
for i in range(240):
    ang=tau*i/240
    a0.stick(ang,1.49 if i%5==0 else 1.521,1.545,.009 if i%5==0 else .0034,-.066,.004,
             pearl if i%5 else (phosphor if i%20==0 else edge))
    if i%10==0:
        sn,cs=sin(ang),cos(ang)
        a0.gem(.011,.009,-.066,edge,1.477*sn,1.477*cs,12,6)
        a0.hoop(.034,.014,0,.068,gold,.003,count=26,offset=(1.624*sn,0,1.624*cs))
        a0.stick(ang,1.56,1.601,.034,0,.036,edge)
a0.hoop(1.406,.019,0,.027,edge,.008)
a0.hoop(1.344,.055,0,.049,black,.007)
for i in range(24):
    a0.hoop(1.345,.026,-.024,.009,phosphor if i%3 else ember,.002,
            count=20,start=tau*(i+.05)/24,end=tau*(i+.90)/24)
    a0.stick(tau*i/24,1.34,1.456,.018,0,.029,gold)
a0.done("Calendar     /     240 divisions",frame)

# Dynamically nested armillary rings. Offset axes keep the three rings physically separated.
armatures=[]
for j,radius in enumerate([1.785,1.91,2.044]):
    a1=Parts()
    a1.hoop(radius,.044,0,.048,gold if j!=1 else smoke,.011)
    for phase in (-1,1):
        a1.hoop(radius+.019,.006,phase*.018,.005,edge,.002)
    for k in range(36):
        a1.stick(tau*k/36,radius-.05,radius+.027,.028,0,.039,black if k%3 else edge)
        if k%3==0:
            ang=tau*k/36
            a1.gem(.036,.035,0,phosphor if k%9 else ruby,radius*sin(ang),radius*cos(ang),16,8)
    armatures.append(a1.done("Orbit %d    /    applied numerals"%(j+1),gimbal))
a2=Parts()
a2.hoop(1.212,.087,0,.155,gold,.012)
a2.hoop(1.171,.016,0,.145,edge,.004)
a2.hoop(1.22,.032,-.078,.011,black,.005)
a2.hoop(1.219,.008,-.083,.009,ember,.003)
for i in range(84):
    ang=i*tau/84
    a2.stick(ang,1.243,1.299,.04,-.01,.074,edge)
    if i%3==0:
        a2.gem(.017,.011,-.076,edge,1.188*sin(ang),1.188*cos(ang),16,6)
    a2.hoop(1.115,.045,0,.056,blue if i%6 else pearl,.003,count=7,
            start=ang+.006,end=ang+tau/84-.006)
a2.done("Escapement    /    84 teeth",drum)
a2=Parts()
a2.hoop(.053,.016,-.096,.046,edge,.005,count=36)
a2.gem(.046,.041,-.106,phosphor,size=24)
pin=a2.done("AE    /    Luminous bearing",drum,(0,0,1.218))

# Curved blades are actual solids. Rotation at the outer rivet closes the aperture.
iris=[]
leaf=Parts()
shape=[(-.045,.032),(.032,.056),(.176,-.089),(.236,-.27),(.193,-.55),(.034,-.854),
       (-.308,-1.121),(-.194,-.937),(-.103,-.712),(-.062,-.457)]
leaf.stamp(shape,blue,0,.006)
leaf.stamp([(.025,-.011),(.154,-.13),(.199,-.294),(.159,-.511),(.053,-.713),
            (.137,-.47),(.177,-.285),(.139,-.133)],gold,-.0036,.001)
leaf.stamp([(-.013,-.16),(.021,-.331),(-.009,-.57),(-.059,-.688)],smoke,-.0037,.0012)
leaf.gem(.039,.015,-.004,edge,0,0,20,8)
for b in range(16):
    alpha=b*tau/16
    holder=obj("Shutter pin %02d"%(b+1),owner=pinwheel)
    holder.rotation_euler.y=alpha
    if b==0:
        blade=leaf.done("Shutter 01",holder)
    else:
        blade=obj("Shutter %02d"%(b+1),iris[0].data,holder)
    blade.location=(0,-.064+b*.008,1.109)
    iris.append(blade)

a3=Parts()
a3.gem(.664,.156,0,glass,size=160,facets=58)
a3.hoop(.682,.045,0,.12,gold,.009)
a3.hoop(.678,.019,-.061,.013,edge,.004)
for i in range(18):
    a3.stick(i*tau/18,.648,.704,.013,-.065,.012,edge)
a3.done("Crown lens     /     1.46 IOR",core)
satellites=[]
pistons=[]
a4=Parts()
a4.gem(.177,.096,0,glass,size=56,facets=22)
a4.hoop(.193,.026,0,.058,gold,.008,count=63)
a4.hoop(.207,.006,-.026,.01,edge,.002,count=63)
a4.stick(0,.193,.27,.019,0,.024,edge)
a4.gem(.025,.025,0,pearl,0,.267,16,8)
a4.stick(pi,.193,.25,.017,0,.027,gold)
rod=Parts()
rod.hoop(.008,.012,.5,1,edge,count=16)
for k in [.02,.092,.394,.91]:
    rod.hoop(.019,.01,k,.044,black,count=16)
rod.hoop(.016,.005,.22,.35,gold,count=16)
rod.hoop(.016,.003,.885,.17,smoke,count=16)
for i in range(12):
    pivot=obj("Sunstone %02d"%(i+1),owner=core)
    pivot.rotation_euler.y=tau*i/12
    item=a4.done("Split lens 01",pivot) if i==0 else obj("Split lens %02d"%(i+1),satellites[0].data,pivot)
    item.location=(0,0,.93)
    satellites.append(item)
    shaft=rod.done("Piston 01",pivot) if not i else obj("Piston %02d"%(i+1),pistons[0].data,pivot)
    pistons.append(shaft)
# A fine bridge across each inner hinge.
fixed=Parts()
fixed.hoop(.686,.008,0,.015,edge,count=144)
fixed.hoop(1.198,.018,0,.024,blue,count=163)
for i in range(12):
    fixed.stick(i*tau/12,1.175,1.225,.027,0,.035,gold)
    fixed.stick(i*tau/12,.67,.715,.021,0,.034,edge)
fixed.done("Structural rings",core)
G=group("02     /     Sea and sky")
# A large water surface with moving capillary ripples, broad rings, and a true horizon.
wind=obj("Trade wind")
etch(water,2.6,.375,.038,(.4,2.25,1),wind)
wind.keyframe_insert("location",frame=0)
wind.location=(1.44,1.38,.03)
wind.keyframe_insert("location",frame=n)
mesh=bpy.data.meshes.new("Tide")
verts=[]
faces=[]
nr=444
ns=448
for i in range(nr):
    rad=.0005+13.*(i/(nr-1))**1.37 if i<nr-1 else 256
    for j in range(ns):
        w=tau*j/ns
        x,y=rad*cos(w),rad*sin(w)
        z=(.012*sin(8*rad-1.5+.32*sin(4*w))+.0047*sin(16*rad+.55*cos(w*7)))*exp(-.25*rad)
        z+=.008*cos(.5*x+5*y)*sin(x*1.75-2*y)+.009*sin(x*3+4*y+.3)*cos(y*2)
        verts.append((x,y,z))
        k=(j+1)%ns
        if i>0:
            p=(i-1)*ns
            faces.append((p+j,p+j+ns,p+k+ns,p+k))
mesh.from_pydata(verts,[],faces)
mesh.materials.append(water)
mesh.polygons.foreach_set("use_smooth",[True]*len(faces))
sea=obj("Tide    /    capillary reflections",mesh)
del verts,faces

# Light imprints travel where each small lens aims. The locations are
# driven from the evaluated lens assembly before saving, so the scene is portable.
sunlets=[]
sunlet=Parts()
sunlet.gem(.067,.059,0,sunlight,size=32,facets=16)
sunlet.hoop(.11,.006,0,.005,ember,count=48)
sunlet.hoop(.137,.003,0,.003,phosphor,count=56)
for m in range(6):
    sunlet.stick(tau*m/6,.137,.161,.008,0,.007,edge)
for i in range(12):
    sunlets.append(sunlet.done("Afterimage 01",None) if not i else obj("Afterimage %02d"%(i+1),sunlets[0].data))

# The star and thin bands are geometry, so the optics, water and camera see the same source.
solar=Parts()
solar.gem(4.81,.125,0,sunlight,size=224,facets=30)
for ri in [4.97,5.18,5.21,6.88]:
    solar.hoop(ri,.014,0,.023,ember,count=250)
sun=solar.done("Sun    /    Apparent limb",None,(.29,33,4.01))
for dt,z in [(0,2.15),(4.25,3.25),(7.25,4.3),(9.75,2.6),(12,-3.35)]:
    sun.location.z=z
    key(sun,idx(dt),"location")
# Long distant headlands and narrow, uneven clouds.
for i in range(4):
    far=Parts()
    seq=[]
    for j in range(250):
        x=-51+j*102/249
        z=cos(.35*x+i*.93)*.38+.19*cos(x*.7+i)+.06*cos(2*x)
        z=(1.22+z+rng.uniform(-.15,.15))*smooth(abs(x),3,19)*(.6+i*.63)
        seq.append((x,z))
    far.stamp([(-51,-.21)]+seq+[(51,-.21)],shader("Distance %02d"%(i+1),["0B3941","285D5D","6E8376","D6965B"][i],.01,.9,.44+.2*i),0,.14)
    far.done("Headland %02d"%(i+1),None,(0,10+i*5.2,0))
cloud=Parts()
cloudmat=shader("Rose vapour","F8A06A",0,.9,.83)
for i in range(72):
    k=rng.uniform(-29,29)
    z=rng.uniform(1.65,10.52)
    reach=rng.uniform(.63,6.)
    h=rng.uniform(.024,.083)
    cloud.stamp([(k,z),(k+reach*.5,z+h),(k+reach,z+h*.53),(k+reach*.38,z-h*.2)],cloudmat,0,.09)
vapour=cloud.done("High clouds",None,(0,29,0))
vapour.keyframe_insert("location",frame=0)
vapour.location.x+=1.64
vapour.keyframe_insert("location",frame=n)

# A continuous directional sky gradient including the off-camera reflection hemisphere.
world=bpy.data.worlds.new("Cyan hour")
sc.world=world
world.use_nodes=True
tree=world.node_tree
tree.nodes.clear()
coords=node(tree,'ShaderNodeTexCoord',(-950,0))
vec=node(tree,'ShaderNodeSeparateXYZ',(-745,0))
maprange=node(tree,'ShaderNodeMapRange',(-520,0))
maprange.inputs["From Min"].default_value=-.05
maprange.inputs["From Max"].default_value=.61
grad=node(tree,'ShaderNodeValToRGB',(-250,0))
grad.color_ramp.interpolation='EASE'
colors=[(0,"FF9A5D"),(.095,"FFCA87"),(.234,"83CBBC"),(.48,"1B8C98"),(1,"002639")]
for i,(where,tint) in enumerate(colors):
    cell=grad.color_ramp.elements[i] if i<2 else grad.color_ramp.elements.new(where)
    cell.position=where
    cell.color=rgb(tint)
light=node(tree,'ShaderNodeBackground',(64,0))
light.inputs[1].default_value=1.1
out=node(tree,'ShaderNodeOutputWorld',(343,0))
for s,dest in [(coords.outputs["Generated"],vec.inputs[0]),(vec.outputs["Z"],maprange.inputs[0]),
               (maprange.outputs[0],grad.inputs[0]),(grad.outputs[0],light.inputs[0]),(light.outputs[0],out.inputs[0])]:
    tree.links.new(s,dest)
def area(title,pos,point,power,code,length,depth):
    l=bpy.data.lights.new(title,"AREA")
    l.energy=power
    l.color=rgb(code)[:3]
    l.shape="RECTANGLE"
    l.size=length
    l.size_y=depth
    o=obj(title,l,at=pos)
    o.rotation_euler=(V(point)-V(pos)).to_track_quat("-Z","Y").to_euler()
    return o
area("Rim    /    sun",(.71,4.4,4.6),(0,0,1.5),987,"FFD694",3.92,2.12)
area("Softbox    /    sky",(-3.2,-2.5,5.33),(0,0,1.2),550,"ABFFFF",1.26,4.75)
area("Strip    /    sunset",(4.2,-1,2.87),(0,0,1.33),441,"FF9040",.31,5.11)

# A few motes drifting up from the clock. Two balanced schools, no flat sprites.
foam=[]
for side in [-1,1]:
    s=Parts()
    for i in range(96):
        x,y,z=rng.uniform(-4.1,4.1),rng.uniform(-1.1,3),rng.uniform(.22,4.2)
        size=rng.uniform(.003,.012)
        s.gem(size,size,y,edge if i%3 else (phosphor if side<0 else ember),x,z,8,5)
    foam.append(s.done("Salt motes "+str(side),None))


G=group("03     /     Four lenses")
cameras=[]
for j,nm in enumerate(["A  /  Surface","B  /  Missing beat","C  /  Spring tide","D  /  Still water"]):
    c=bpy.data.cameras.new(nm)
    c.clip_start=.017
    c.clip_end=600
    c.dof.use_dof=True
    c.dof.aperture_blades=9
    cam=obj(nm,c)
    cam.rotation_mode="QUATERNION"
    cameras.append(cam)
    marker=sc.timeline_markers.new(nm,frame=cuts[j])
    marker.camera=cam
sc.camera=cameras[0]
for j,sec in enumerate(beats):
    if idx(sec) not in cuts:
        sc.timeline_markers.new("Strike   /   %02d"%(j+1),frame=idx(sec))
sc.timeline_markers.new("NO ATTACK    /    close the pupil",frame=idx(4.25))

def elevation(t):
    return .455+rise(t)*1.84-fall(t)*3.19+sin(t*3.1)*.055

def pose(f):
    t=f/float(fps)
    h=elevation(t)
    p=pulse(t)
    # The missing beat winds down the drive. The slower return reopens it.
    stage=smooth(t,1.45,3.15)
    wave=smooth(t,4.55,7.25)
    stop=fall(t)
    flare=active(t)
    gimbal.location=(0,0,h)
    gimbal.rotation_euler=(.051*sin(t*1.8)-stop*pi*.496,0,.047*sin(t*1.49))
    key(gimbal,f,"location","rotation_euler")
    rotor.rotation_euler=(.16*sin(2.44*t),0,.065+.86*sin(pi*smooth(t,.35,4.18))-.45*sin(tau*smooth(t,4.75,9.75)))
    key(rotor,f,"rotation_euler")
    frame.rotation_euler.y=-.17*t
    key(frame,f,"rotation_euler")
    drum.rotation_euler.y=-.69+.66*t+.4*stage+.45*wave+.071*(1-p)
    key(drum,f,"rotation_euler")
    core.rotation_euler=(.027*sin(t*4),-.72*t,.12*sin(t*2.5))
    core.location.y=-.21-.25*rise(t)-.052*p-.11*wave
    key(core,f,"location","rotation_euler")
    for k,unit in enumerate(satellites):
        unit.rotation_euler.z=(.6+.43*sin(t*3.64+k*.62))*(.15+.85*wave)
        unit.location.y=.067*cos(tau*k/12+t*3.8)+.115*sin(k*pi*.5+t*3)*wave
        key(unit,f,"rotation_euler","location")
        rod=pistons[k]
        rod.location=(0,unit.location.y,1.197)
        rod.scale.y=max(.04,-core.location.y-unit.location.y)
        key(rod,f,"location","scale")
    pinwheel.rotation_euler.y=1.54*(1-flare)+t*.297
    key(pinwheel,f,"rotation_euler")
    for blade in iris:
        blade.rotation_euler.y=-.236-(.72+.106*sin(t*4.5))*flare-.074*p
        key(blade,f,"rotation_euler")
    for k,unit in enumerate(armatures):
        phase=t*(.77+.12*k)+k*2
        unit.rotation_euler=((.24+wave*.83)*sin(phase)+k*.13,
                              t*(.14+.13*k),
                              (.33+k*.19)*cos(phase*.81)+wave*(k-1)*.56)
        unit.rotation_euler.x*=1-stop
        unit.rotation_euler.z*=1-stop
        key(unit,f,"rotation_euler")
    for k,unit in enumerate(foam):
        unit.location=(.25*sin(t*.3+k),0,-.63+t*.117+.09*sin(t*2+k))
        unit.rotation_euler.z=t*(.155-k*.24)
        key(unit,f,"location","rotation_euler")

def lens(f,j):
    t=f/float(fps)
    h=elevation(t)
    q=u(f,cuts[j],cuts[j+1])
    if j==0:
        # The first lens peers along the surface, then glides towards the seam.
        x=.37*q+.63*smooth(q,0,1)
        eye=(-1.24+3.52*x,-6.47+3.39*x,.149+.87*x)
        look=(.08-.15*x,0,.83+.8*x)
        length=43+12*x
        roll=-.106*x
        aperture=3.58
        near=.2+x*.25
    elif j==1:
        x=1-(1-q)**1.45
        eye=(2.01*(1-x)-.13,-2.48+.31*sin(q*pi)-.59*x,1.33+1.11*x)
        look=(.38*(1-x),0,h+.91*(1-x))
        length=55-9*x
        roll=-.112+.385*sin(x*pi)+.12*x
        aperture=2.71+2.66*x
        near=.24-.19*x
    elif j==2:
        # A long descending orbit across three different silhouettes.
        x=smooth(q,0,1)
        theta=-.19+2.62*sin(q*pi)-.4*q
        dist=4.23+4.39*sin(q*pi*.652)+.76*x
        zoff=.23+5.58*sin(pi*q)**2-1.98*x
        eye=(dist*sin(theta),-dist*cos(theta),h+zoff)
        look=(0,0,h-.17*x)
        length=36+13*x
        roll=.128-.359*sin(q*tau)
        aperture=4.6
        near=.39
    else:
        x=.72*q+.28*smooth(q,0,1)
        eye=(-.45+.66*x,-10.45-2.09*x,.57-.381*x)
        look=(.0,0,1.95-1.55*x)
        length=49-1.2*x
        roll=0.
        aperture=5.6
        near=-1.21*fall(t)
    cam=cameras[j]
    cam.location=V(eye)
    a=V(look)-cam.location
    rot=a.to_track_quat("-Z","Y")@Quaternion(Z,roll)
    if cam.rotation_quaternion.dot(rot)<0:rot.negate()
    cam.rotation_quaternion=rot
    cam.data.lens=length
    cam.data.dof.focus_distance=a.length-near
    cam.data.dof.aperture_fstop=aperture
    key(cam,f,"location","rotation_quaternion")
    key(cam.data,f,"lens","dof.focus_distance","dof.aperture_fstop")

for k in range(-1,n+1):pose(k)
for j in range(4):
    for k in range(cuts[j]-1,cuts[j+1]+1):lens(k,j)
for action in bpy.data.actions:
    for layer in action.layers:
        for strip in layer.strips:
            for bank in strip.channelbags:
                for track in bank.fcurves:
                    for keyframe in track.keyframe_points:
                        keyframe.interpolation="LINEAR"
                    track.update()

# Rays reach the sea in the third shot. Cast only during the physical pass over it.
for k in range(cuts[2],cuts[3]+1):
    sc.frame_set(k)
    t=k/float(fps)
    for m,light in enumerate(sunlets):
        emit=smooth(t,5.17+m*.112,5.69+m*.112)*(1-smooth(t,8.92+m*.032,9.32+m*.032))
        xy=satellites[m].matrix_world.translation
        phase=tau*m/12+1.34*(t-5.17)+.06*sin(4.2*t)
        ring=V((2.93*cos(phase),2.93*sin(phase),.14+.065*sin(phase*2.-t)))
        xyz=xy.lerp(ring,emit)
        xyz.z+=.28*sin(emit*pi)
        light.location=xyz
        light.scale=(.00001+emit*(1+pulse(t)*.37),)*3
        light.rotation_euler=(1.11*emit,phase,0)
        key(light,k,"location","scale","rotation_euler")

points=[]
for k in range(n):
    sc.frame_set(k)
    t=k/float(fps)
    j=sum(k>=c for c in cuts)-1
    if sc.camera!=cameras[j]:
        raise RuntimeError("Camera assignment changed at %d"%k)
    target=pin.matrix_world@V((0,-.106,0))
    uv=world_to_camera_view(sc,sc.camera,target)
    x,y,depth=uv.x,1.-uv.y,uv.z
    power=min(1,.143+.87*pulse(t))
    power*=active(t)*clip(min(x,y,1-x,1-y)*15)*(1-fall(t))
    if depth<.01 or target.z<.03:power=0.
    if power>.004:
        origin=sc.camera.matrix_world.translation
        delta=target-origin
        hit,pt,axis,face,o,mat=sc.ray_cast(bpy.context.evaluated_depsgraph_get(),origin,delta.normalized(),distance=delta.length)
        if hit and o!=pin:power=0.
    points.append([round(x*1920,3),round(y*1080,3),round(power,4)])

sc.frame_set(idx(7.25))
r.filepath="//../Build/"+a.version+"/f#####"
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=="VIEW_3D":
            view=area.spaces.active
            view.region_3d.view_perspective="CAMERA"
            view.shading.color_type="MATERIAL"
            view.overlay.show_overlays=False
if not blend.exists():
    bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
    meta.write_text(json.dumps(ticket(),indent=2),"utf8")
    (folder/"points.json").write_text(json.dumps(points,separators=(",",":")),"utf8")
print("Scene",len(bpy.data.objects),"objects",n,"frames",sum(z>0 for x,y,z in points),"visible pin frames",flush=True)

def select_gpu():
    prefs=bpy.context.preferences.addons["cycles"].preferences
    for name in (["OPTIX","CUDA","HIP","METAL","ONEAPI"] if a.device=="AUTO" else [a.device]):
        if name=="CPU":return "CPU"
        try:
            prefs.compute_device_type=name
            prefs.refresh_devices()
        except (TypeError,RuntimeError):
            continue
        if any(d.type==name for d in prefs.devices):
            for dev in prefs.devices:dev.use=dev.type==name
            sc.cycles.device="GPU"
            return name
    if a.device!="AUTO":raise RuntimeError("Requested device unavailable")
    return "CPU"

if a.frames!="none":
    backend=select_gpu()
    sc.cycles.denoiser="OPTIX" if backend=="OPTIX" else "OPENIMAGEDENOISE"
    sequence=[]
    for query in a.frames.split(","):
        if query=="all":sequence.extend(range(n))
        elif ":" in query:sequence.extend(range(*map(int,query.split(":"))))
        else:sequence.append(int(query))
    if not sequence or min(sequence)<0 or max(sequence)>=n:
        raise ValueError("Frame request outside the project")
    print("Begin",backend,len(sequence),flush=True)
    start=time.perf_counter()
    for k in sequence:
        out=folder/f"f{k:05d}.png"
        if out.exists() and a.resume and out.stat().st_size>2048:continue
        sc.frame_set(k)
        r.filepath=str(out)
        bpy.ops.render.render(write_still=True)
        print("FRAME",k,"elapsed %.1f s"%(time.perf_counter()-start),flush=True)

