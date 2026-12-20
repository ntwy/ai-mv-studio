"""10  |  Dual orthographic anamorphosis.
One mobile of two-colour folded letters projects the lamb on -Y and the wolf on +X.
For each z, a random edge cover of the two ink rows defines the three-dimensional
point cloud. Every card has a white face, dark back, inked flap and red stamp.
The camera changes the subject. No picture is painted on the lens.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
a=args();zero=8269;start=zero+134;end=zero+443
s=setup('10   /   In a different light',start,end,'0A0526',True,.29)
s.render.image_settings.compression=26
s.cycles.max_bounces=0
rng=random.Random(91127)
house()
setup0=col('01 | Two-faced blocks')
setup1=col('02 | One lattice')
setup2=col('03 | The wolf in the lamb')
setup3=col('04 | Counterweight')
groups=json.loads((ROOT/'Timing'/'Marionettes.json').read_text('utf8'))
lamb=groups['P61']['poses'][3]
wolf=groups['P62']['poses'][2]
rows=70;ht=7.13;dz=ht/rows;dx=dz*1.243
def linewalk(poly,index,scale):
    x,y,w,h=poly['bounds']
    k=(index+.5)/rows
    # Map top and bottom of the engraving to the same two levels on the mobile.
    v=y+k*(h-1)
    curve=poly['path']
    crosses=[]
    for (xa,ya),(xb,yb)in zip(curve,curve[1:]+curve[:1]):
        if ya==yb:continue
        if min(ya,yb)<=v<max(ya,yb):
            u=xa+(xb-xa)*(v-ya)/(yb-ya)
            crosses.append((u-x-w*.5)*ht*scale/h)
    assert len(crosses)%2==0
    out=set();c=sorted(crosses)
    for low,high in zip(c[::2],c[1::2]):
        i0=math.ceil(low/dx);i1=math.floor(high/dx)
        if i1<i0:out.add(round((low+high)*.5/dx))
        else:out.update(range(i0,i1+1))
    return sorted(out)
def cover(aa,bb,r):
    # An edge cover prevents holes in either view without filling the Cartesian product.
    if not aa or not bb:return []
    rng.shuffle(aa);rng.shuffle(bb)
    edges=set();n=max(len(aa),len(bb));m=min(len(aa),len(bb))
    for i in range(n):edges.add((aa[i%len(aa)],bb[i%len(bb)]))
    for i in range(int(.135*n)):
        x=rng.choice(aa);y=rng.choice(bb)
        if all((x+w,y+v)not in edges for w in [-1,0,1]for v in [-1,0,1]):edges.add((x,y))
    return sorted(edges)
points=[];nA=nB=0
for row in range(rows):
    aa=linewalk(lamb,row,1.0);bb=linewalk(wolf,row,.971)
    nA+=len(aa);nB+=len(bb)
    pairs=cover(aa,bb,row)
    if pairs:
        assert len({pair[0]for pair in pairs})==len(aa)and len({pair[1]for pair in pairs})==len(bb)
    for xx,yy in pairs:
        p=V(((xx+rng.uniform(-.041,.041))*dx,(yy+rng.uniform(-.041,.041))*dx,(34.5-row)*dz))
        points.append(p)
print('Lamb',nA,'wolf',nB,'cards',len(points),flush=True)
# Two sides are complementary. The wolf sees only the dark ink. The lamb sees paper.
light=paint('Cotton paper','F8E7C9')
fine=paint('Printed pleat','946584')
ink=paint('Reverse','181033')
shimmerBlue=paint('Sunken line','393567')
shoot=paint('Vermilion','CE1337')
def card():
    # Negative Y is the outside of the folded envelope.
    b=Mesh()
    x=dx*.775;z=dz*.549;h=dz*.014
    b.box((0,0,0),(2*x,2*h,2*z),[23,19,light,25,ink,23])
    for j in [-1,1]:
        tint=fine if j<0 else shimmerBlue
        y=j*h*1.32
        for k in [-1,1]:
            b.bar((x*k,y,z*.95),(0,y,-.13*z),dz*.019,tint)
            b.bar((x*k,y,-z),(.373*x*k,y,.216*z),dz*.012,tint)
        b.box((x*j*.687,y*2,.53*z),(x*.33,h*.71,.509*z),shoot if j<0 else 28)
        b.box((x*j*.687,y*2.6,.548*z),(x*.242,h*.43,.039*z),19 if j<0 else 13)
        # Twin die marks are just visible when travelling in the field of cards.
        for v in [-1,1]:b.box((0,y*1.54,v*.919*z),(1.87*x,h*.33,.019*z),tint)
    return b
prototype=card().done('Duplex envelope',c=setup0)
prototype.hide_render=True;prototype.hide_set(True)
cloud=bpy.data.meshes.new('Position and curvature')
cloud.from_pydata(points,[],[]);cloud.update()
swarm=obj('Mobile  /  %d letters'%len(points),cloud,c=setup1)
swarm['Sighting']='At relative frame 165 look from -Y. At 241 look from +X.'
swarm['Number of folded letters']=len(points)
swarm['Projection rows']=rows
swarm['Lamb cells']=nA;swarm['Wolf cells']=nB
# Card orientation is evaluated as a function of the paper storm.
def vecAttr(name,coords):
    ar=cloud.attributes.new(name,'FLOAT_VECTOR','POINT')
    ar.data.foreach_set('vector',np.asarray(coords,dtype=np.float32).ravel());return ar
normal=[(0,0,-pi*.25+rng.uniform(-.015,.015))for p in points]
vecAttr('Rest',normal)
dust=[];spins=[];sphere=[];gather=[];trail=[];anchors=[]
for i,p in enumerate(points):
    # One continuous spiral with almost equal area per letter as the moon is born.
    v=1-2*(i+.5)/len(points);d=sqrt(max(1e-5,1-v*v))
    angle0=i*2.3999632297286
    ray=V((cos(angle0)*d,sin(angle0)*d,v))
    r=rng.uniform(8.8,18.8);lng=rng.uniform(.0,TAU)
    dust.append(V((r*cos(lng),r*sin(lng),rng.uniform(-5.,5.)))+p*.35)
    orbPos=ray*3.59
    sphere.append(orbPos)
    gather.append(roll(180*ray.z,'Z')@ray*(5.3+.91*sin(7*ray.z)+rng.uniform(.0,1.3)))
    trail.append(roll(-45*ray.y-12*ray.x,'Y')@ray*(4.2+rng.random()**4*16.))
    spins.append((rng.uniform(-6.71,6.71),rng.uniform(-3.12,3.12),rng.uniform(-8.3,8.3)))
    # Orient the light front face AWAY from the observer as the moon moves past.
    ang=(-ray).to_track_quat('Y','Z').to_euler()
    anchors.append(tuple(ang))
vecAttr('Weather',spins);vecAttr('Sphere',anchors)

# Shape keys move the CENTRES only. Envelopes are instanced as rigid bodies.
base=swarm.shape_key_add(name='01   /   The two faces')
def shapeKey(n,v,keys):
    k=swarm.shape_key_add(name=n)
    k.data.foreach_set('co',np.array(v,dtype='f').ravel())
    for i,u in keys:k.value=u;k.keyframe_insert('value',frame=zero+i)
shapeKey('02   /   Pulse',dust,[(272,0),(285,.078),(293,.126),(306,.197),(319,.492),(330,1),(341,.852),(351,.517),(363,.116),(372,0)])
shapeKey('03   /   Orbits',gather,[(330,0),(341,.148),(351,.483),(363,.884),(372,1),(383,.51),(396,.046),(402,0)])
shapeKey('04   /   A moon',sphere,[(372,0),(383,.49),(396,.954),(402,1),(426,1),(434,.78),(442,.221),(443,0)])
shapeKey('05   /   Fire',trail,[(426,0),(434,.22),(442,.779),(443,1)])
ng=bpy.data.node_groups.new('10   /   Folded paper','GeometryNodeTree')
ngi=ng.interface
ngi.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
ngi.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
def node(name,label,x,y):
    n=ng.nodes.new(name);n.label=label;n.location=(x,y);return n
inp=node('NodeGroupInput','Centres',-910,360)
out=node('NodeGroupOutput','Archive',725,126)
inst=node('GeometryNodeInstanceOnPoints','One card at every intersection',443,142)
info=node('GeometryNodeObjectInfo','One model',131,363)
info.inputs['Object'].default_value=prototype
lnk=ng.links.new
lnk(inp.outputs[0],inst.inputs['Points'])
lnk(info.outputs['Geometry'],inst.inputs['Instance'])
lnk(inst.outputs['Instances'],out.inputs[0])
def attr(name,y):
    t=node('GeometryNodeInputNamedAttribute',name,-913,y);t.data_type='FLOAT_VECTOR'
    t.inputs['Name'].default_value=name
    return t.outputs['Attribute']
def clock(label,y,keys):
    k=node('ShaderNodeValue',label,-912,y)
    for frm,val in keys:
        k.outputs[0].default_value=val;k.outputs[0].keyframe_insert('default_value',frame=zero+frm)
    return k.outputs[0]
def mixAngle(x,y,u,z):
    # Euler fields are read on point domain. The two stages have independent weights.
    t=node('ShaderNodeMix','Heading',z,-191);t.data_type='VECTOR';t.factor_mode='UNIFORM'
    lnk(u,t.inputs[0]);lnk(x,t.inputs[4]);lnk(y,t.inputs[5])
    return t.outputs[1]
normal0=attr('Rest',106)
gust=attr('Weather',-80)
pole=attr('Sphere',-274)
u=clock('Turbulence',-496,[(271,0),(290,.081),(318,.671),(342,1),(420,1)])
v=clock('Gravity',-645,[(340,0),(367,.341),(380,.798),(396,1),(428,1),(443,.546)])
angle=mixAngle(mixAngle(normal0,gust,u,-569),pole,v,-268)
lnk(angle,inst.inputs['Rotation'])
m=swarm.modifiers.new('Rigid paper','NODES');m.node_group=ng
for f in range(267,447,2):
    t=norm(f,273,443)
    turn=312*ease(norm(f,272,415),2.163)+19*t
    pin(swarm,f+zero,r=(157*t*t-23*sin(pi*t),97*t+55*sin(pi*t)**2,turn))
def shotA(f,t):
    # The half-way point passes directly through the diagonal of each card.
    q=f-zero;v=ease(norm(q,181,230),3.273)
    theta=v*pi/2
    z=5.1*sin(pi*v)
    return at(theta,34,z),V((0,0,0)),-17*sin(pi*v)+3.3*sin(TAU*v),50
cam=camera('A    Two engravings with a shared edge',start,zero+275,shotA,1)
cam.data.type='ORTHO'
for f in range(133,277):
    ang=norm(f,181,230);u=smooth(f,134,181);k=smooth(f,231,275)
    cam.data.ortho_scale=16.76-1.393*u+5.1*ss(ang)-2.39*k+2*sin(pi*ang)**3
    cam.data.keyframe_insert('ortho_scale',frame=f+zero)
def high(f,t):
    u=brake(t,.281,.183)
    return at(.5*pi+.62*u,mix(21.,8.21,u),2.861*u),(0,-4.11+3.88*u,1.729-1.232*u),5-51*u,52-27*u
camera('B    A wolf at the door',zero+275,zero+304,high,1)
def through(f,t):
    v=brake(t,.213,.369)
    return at(3.66*v,mix(14.239,1.937,v),-4.3+4.12*v),V((0,0,.309)),14+127*v,27-12*v
camera('C    Bits of mercury',zero+304,zero+331,through,1)
def wide(f,t):
    v=brake(t,.43,.13)
    return at(4.11+1.374*v,2.98+23.69*v,-1.549-5.19*v),V((0,0,0)),98-135*v,21+24*v
camera('D    The lift',zero+331,zero+371,wide,1)
def sphereCam(f,t):
    v=brake(t,.32,.1)
    return at(-.22+.732*v,21.063-3.11*v,2.275*v),V((0,0,0)),17-21*v,28+12*v
camera('E    The moon',zero+371,end,sphereCam,1)
for f,k in [(165,'Lamb'),(206,'Edge on'),(239,'Wolf'),(275,'First crack'),(331,'Burst'),(406,'Silver moon')]:mark(f+zero,k)
render(s,a)


