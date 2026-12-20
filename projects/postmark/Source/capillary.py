"""15.a   |   A single tear in macro. 
An animated free-surface profile with a crown and droplets under gravity.
One unit is 2.3cm. The shot is retimed as it approaches the paper.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dart import *
a=args();zero=12699
s=setup('15a | Condensation',zero,zero+104,'17132D',False,.37)
s.cycles.max_bounces=8;s.cycles.transmission_bounces=7;s.cycles.glossy_bounces=4
s.cycles.samples=192;s.cycles.sample_clamp_indirect=7.8
s.cycles.use_animated_seed=True
s.cycles.use_denoising=True
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoiser='OPTIX' if a.device=='OPTIX' else 'OPENIMAGEDENOISE'
house()
well=col('01 | The night in a tear')
stage=col('02 | Paper and passing lights')
droplets=col('03 | Secondary splashes')
origin=obj('Full stop',c=stage)
def water(name):
    m=material(name,'DCE7FF');nt=m.node_tree
    def sh(what,x,y):
        item=nt.nodes.new('ShaderNode'+what);item.location=(x,y);return item
    wire=nt.links.new
    v=sh('BsdfGlass',-189,265)
    v.inputs['Color'].default_value=rgb('D2E3FF');v.inputs['Roughness'].default_value=.0096
    v.inputs['IOR'].default_value=1.333
    g=sh('BsdfAnisotropic',-194,-61)
    g.inputs['Roughness'].default_value=.064;g.inputs['Color'].default_value=rgb('FCD5E8')
    mx=sh('MixShader',126,115)
    mx.inputs[0].default_value=.065;wire(v.outputs[0],mx.inputs[1]);wire(g.outputs[0],mx.inputs[2])
    return output(m,mx.outputs[0])
mt=water('One part air in water')
paperInk=makeVellum()
paper=printedBackdrop('Stationery',1,1,paperInk,[(-A,-B,0),(A,-B,0),(A,B,0),(-A,B,0)])
sheet=obj('The first character',paper,None,stage)
sheet.location=(3.53,-1.74,0)
# Warm/cool colour separation in the droplet is the view through the carriage.
box=skybox('Chimneys at night','P21_Factory.png',6.2,2.1,stage,0,360,.86)
for t in range(-2,111,2):pin(box,zero+t,(0,0,.27-.53*smooth(t,0,52)),(0,0,-21+t*.107))
hot=paint('Signal light','FF2357',3.92)
cold=paint('Arcing neon','8BEDFC',3.3)
stripe=paint('White strip','FFF3E9',6.43)
noir=paint('Dark counterweight','04011B')
rng=random.Random(7111)
cage=Mesh()
for j in range(19):
    th=j*TAU/19
    co=at(th,4.6,3.51)
    tun=rng.choice([noir,noir,noir,25,26,hot,12,11,0,cold,stripe])
    cage.box(co,(rng.uniform(.008,.051),.06,6.95),tun,roll(math.degrees(th),'Z'))
for j in range(3):
    cage.box((2+j*.61,1.74,5.57),(.199,3.81,.053),[stripe,hot,cold][j],roll(-27,'Z'))
# Broken arc of the halo in a soft box
tints=paint('Sea glass','7FE8FF',4.87)
for r0,thick,h in [(1.48,.087,tints),(1.71,.036,stripe)]:
    cage.ring((-1.661,-1.7,4.611),X,V((0,.736,.68)),r0,r0+thick,h,n=132,start=.376,end=4.53)
cage.box((-3.842,-1.328,2.108),(.056,.324,1.932),stripe,roll(26,'X'))
# Curved strips outside the lens. Only a filament or two appear in the eye.
cage.box((-3.743,-2.418,2.5),(.13,1.216,.313),paint('Amber arc','FFE3AF',7.59),roll(58,'X'))
cage.box((2.827,-1.924,3.513),(.978,.519,.286),paint('Cyan arc','96CBFF',6.82),roll(-35,'Y'))
cage.box((2.073,-1.133,3.669),(.238,.413,.238),stripe,roll(15,'Y'))
cage.box((-3.842,-1.918,2.401),(.046,.142,1.56),hot,roll(26,'X'))
ceiling=cage.done('A second world / reflected only',c=stage);ceiling.visible_camera=False;ceiling.visible_transmission=False
for i in range(31):
    a0=(i-15)/15*.71
    m=Mesh()
    r=rng.uniform(.01,.033)
    mat=rng.choice([16,10,hot,hot,hot,7,9])
    m.cylinder((0,0,0),(0,.012,0),r,mat,24)
    beacon=m.done('Signal %02d'%i,c=stage)
    for t in [0,42,68,104]:
        pin(beacon,zero+t,(a0*4.6+.24-.007*t,3.67+rng.uniform(-.031,.031),1.9+(i%6)*.091+.012*t))
r0=.119
impact=43
def center(t):
    d=(43-t)
    return V((-.00191*d,.00031*d,r0+d*.0848-.000457*d*d))
def pearl(m,mat,n=192,mids=96,force=1):
    # Weld every latitude; duplicate poles and split bevel normals would make
    # the water read as a faceted stone when it fills the lens.
    vertices=[(0.,0.,-1.)];faces=[]
    for i in range(1,mids):
        t=pi*(i/mids-.5)
        k=sin(t)
        for j in range(n):
            th=TAU*j/n
            rr=cos(t)*(1-.049*k*force+.014*cos(3*th+.28)*cos(t)**2*force)
            z=k+force*(.082*max(0.,k)**10+.008*cos(3*th)*cos(t)**4)
            vertices.append((rr*cos(th),rr*sin(th),z))
            o=1+n*(i-1)
            b=o+j;d=o+(j+1)%n
            if i==1:faces.append((0,d,b))
            else:faces.append((b-n,d-n,d,b))
    pole=len(vertices)
    vertices.append((0,0,1+.082*force))
    for j in range(n):faces.append((pole-n+j,pole-n+(j+1)%n,pole))
    m.push(vertices,faces,mat,True)
m=Mesh()
pearl(m,mt)
dew=m.done('00   /   The falling bead',c=well)
for t in range(-2,51):
    r=r0*(1-.99999*smooth(t,42,49))
    squash=1.025+.042*cos(t*.18)-.726*smooth(t,40,47)
    p=center(min(t,43));p.z=max(.005,min(p.z-.021*max(0,t-43),r*squash+.0003) if t>=43 else p.z-.005*smooth(t,40,43))
    pin(dew,zero+t,p,(0,-4.4+.2*t,0),(r/sqrt(squash),r/sqrt(squash),r*squash))
# The bead is a short-focal-length lens. Only transmitted light sees
# these three registered cels, upside down behind the actual water.
cels=col('04 | The last blink')
for e,(first,last,fn) in enumerate([(-3,31,'P54_Close.png'),(31,35,'P56_Lid.png'),(35,43,'P55_Shut.png')]):
    mtEye=lithoprint('Drowned sky '+str(e),fn,2.786)
    w,h=1.017,.572
    me=printedBackdrop('Iris',1,1,mtEye,[(-w,0,-h),(w,0,-h),(w,0,h),(-w,0,h)],[(1,1),(0,1),(0,0),(1,0)])
    face=obj('Inside the water '+str(e),me,c=cels)
    face.visible_camera=False;face.visible_shadow=False;face.visible_glossy=False
    face.visible_diffuse=False
    for t in range(first-1,last+1):
        u=smooth(t,0,36)
        dist=.841
        p=center(t)+V((.195-.296*u,dist,-.155-.039*u+.023*cos(t*.13)))
        pin(face,t+zero,p,(0,.9-4.11*u,0),scale=.613-.216*u)
    for t,vis in [(first-1,False),(first,True),(last-1,True),(last,False)]:
        face.hide_render=not vis;face.keyframe_insert('hide_render',frame=zero+t)
# A soft contact ellipse in the paper fibres, fading into the wet stain.
def dampInk():
    m=material('Wet offset','59336E')
    n=m.node_tree;wire=n.links.new
    sh=n.nodes.new('ShaderNodeBsdfTransparent');sh.location=(261,40)
    tex=n.nodes.new('ShaderNodeTexCoord');tex.location=(-971,-11)
    dist=n.nodes.new('ShaderNodeVectorMath');dist.operation='DISTANCE';dist.location=(-715,0)
    wire(tex.outputs['UV'],dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,0)
    r=n.nodes.new('ShaderNodeValToRGB');r.location=(-311,0)
    r.color_ramp.interpolation='EASE'
    a,b=r.color_ramp.elements;a.color=rgb('7A6090');b.color=rgb('FFFFFF');b.position=.5
    wire(dist.outputs['Value'],r.inputs[0]);wire(r.outputs[0],sh.inputs[0])
    return output(m,sh.outputs[0])
damp=obj('Ink contact',printedBackdrop('Contact',1,1,dampInk(),[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)]),None,well)
for t,sz in [(35,.011),(39,.126),(41,.185),(43,.231),(47,.259),(51,.31),(64,.388),(103,.441)]:
    pin(damp,zero+t,(.012,.014,.000235),scale=sz)
# A bleed in rough fibres. The capillary front moves as the square root of
# exposure, advected by two differently oriented fibre fields. All textures
# remain in paper coordinates when the overhead camera rolls.
def wick():
    m=material('Wash / failure to deliver','170D3C')
    nt=m.node_tree;wire=nt.links.new
    def node(tp,label,x,y):
        n=nt.nodes.new('ShaderNode'+tp);n.location=(x,y);n.label=label;return n
    def feed(v,b):
        if hasattr(v,'node'):wire(v,b)
        else:b.default_value=v
    def math2(op,a,b,x,y):
        n=node('Math',op,x,y);n.operation=op;feed(a,n.inputs[0]);feed(b,n.inputs[1]);return n.outputs[0]
    geo=node('TexCoord','Unmoving cotton',-2210,145)
    uv=geo.outputs['Object']
    field=node('VectorMath','Distance to impact',-1700,822);field.operation='LENGTH'
    wire(uv,field.inputs[0])
    def grain(v,scale,x,y,amount):
        mul=node('VectorMath','Fibre direction',x,y);mul.operation='MULTIPLY'
        feed(uv,mul.inputs[0]);mul.inputs[1].default_value=v
        n=node('TexNoise','Grain',x+204,y);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=4.33;n.inputs['Roughness'].default_value=.674
        n.inputs['Distortion'].default_value=.39
        feed(mul.outputs[0],n.inputs[0])
        return math2('MULTIPLY',math2('SUBTRACT',n.outputs[0],.5,x+421,y),amount,x+621,y)
    broad=grain((1.087,.928,1),5.71,-1995,412,.177)
    fine=grain((.198,1.821,1),106,-1995,-17,.067)
    tufts=grain((1.045,.348,1),88.8,-1995,-456,.047)
    spot=math2('ADD',math2('ADD',field.outputs['Value'],broad,-891,720),math2('ADD',fine,tufts,-910,-22),-679,514)
    extent=node('Value','Wetting front',-889,293).outputs[0]
    for f in range(39,109,2):
        extent.default_value=.421*sqrt(max(0,(f-42)/62))-.122*(1-smooth(f,40,50))
        extent.keyframe_insert('default_value',frame=zero+f)
    edge=math2('SUBTRACT',extent,spot,-451,391)
    e=math2('MULTIPLY',edge,1.663,-272,404)
    q=node('ValToRGB','Sumi-e, violet & dried rim',-17,447)
    wire(e,q.inputs[0]);cr=q.color_ramp;cr.interpolation='EASE'
    for i,(p,h) in enumerate([(0,'FFFFFF'),(.672,'181036'),(.034,'F8F7FF'),(.092,'B8ADD1'),
            (.128,'867293'),(.186,'A495B2'),(.319,'88768D'),(.389,'554761'),(.546,'33254D')]):
        element=cr.elements[i] if i<2 else cr.elements.new(p);element.position=p;element.color=rgb(h)
    mul=node('BsdfTransparent','Ink settles into paper',313,442)
    wire(q.outputs[0],mul.inputs[0]);return output(m,mul.outputs[0])
inkPool=obj('Wicking along the fibres',printedBackdrop('Watermark',1,1,wick(),[(-.74,-.74,0),(.74,-.74,0),(.74,.74,0),(-.74,.74,0)]),None,well)
inkPool.location=(0,0,.000135)
# The last film of water becomes optically clear as the ink remains.
nat=mt.node_tree
lastNode=next(n for n in nat.nodes if n.type=='OUTPUT_MATERIAL')
socket=lastNode.inputs[0];original=socket.links[0].from_socket
v=nat.nodes.new('ShaderNodeBsdfTransparent');v.location=(208,-164)
extra=nat.nodes.new('ShaderNodeMixShader');extra.location=(525,88)
nat.links.new(original,extra.inputs[1]);nat.links.new(v.outputs[0],extra.inputs[2]);nat.links.new(extra.outputs[0],socket)
lastNode.location=(788,126)
for t,value in [(0,0),(63,0),(71,.118),(81,.512),(94,.923),(102,1)]:
    extra.inputs[0].default_value=value;extra.inputs[0].keyframe_insert('default_value',frame=zero+t)
# Impact model. Displaced volume initially forms a rim. Momentum carries it outward
# while capillarity draws the crest inward. Absorption flattens the final wave.
def rim(t,k):
    x=sat((t-41)/45)
    height=sample([(41, .0001),(43,.002),(46,.056),(52,.12),(57,.145),(63,.096),(70,.041),(77,.012),(91,.002),(104,.0007)],t)
    radius=sample([(41,.0005),(43,.011),(45,.116),(50,.165),(59,.237),(70,.268),(77,.286),(91,.32),(104,.34)],t)
    jet=sample([(41,.001),(46,.023),(51,.006),(56,.012),(61,.067),(65,.103),(69,.054),(72,.024),(86,.002)],t)
    spur=smooth(t,45,53)*(1-smooth(t,60,80))
    spines=(.5+.5*sin(10*k+.32*sin(5*k)))**4*spur
    splits=1+.044*sin(7*k+t*.042)+.028*cos(13*k)
    r=radius*splits;h=height*(.594+.664*spines+.12*sin(3*k+t*.33)+.071*cos(8*k-t*.09))
    flare=1+.113*spines
    return [(.000078,.0003),(.52*r,.00048),(.94*r,.0007),(.998*r+.005,h*.11),(r*1.053,h*.28),
        (r*1.11*flare,h*.68),(r*1.193*flare,h*.916),(r*1.195*flare,h*.989),
        (r*1.179*flare,h*1.023),(r*1.155*flare,h*.997),(r*1.059*flare,h*.72),
        (r*.948,h*.31),(r*.846,h*.136),(r*.69,h*.054+.003),(.49*r,h*.039+.004),
        (.264*r,.00331+jet*.22),(r*.118,.005+jet*.74),(r*.071,.0053+jet*.945),(.000086,.0055+jet)]
n=240
def vertices(t):
    return [(r*cos(k),r*sin(k),z)for j in range(n)for k in [j*TAU/n]for r,z in rim(t,k)]
v=vertices(41);cnt=len(v)//n
m=Mesh()
m.push(v,[(j*cnt+i,((j+1)%n)*cnt+i,((j+1)%n)*cnt+i+1,j*cnt+i+1)for j in range(n)for i in range(cnt-1)],mt,True)
burst=m.done('01   /   Free surface   •   crown',c=well)
basis=burst.shape_key_add(name='Impact');basis.interpolation='KEY_LINEAR'
for frame in [43,45,46,48,50,52,54,56,57,59,61,63,65,67,69,71,73,77,82,87,94,102,105]:
    key=burst.shape_key_add(name='Crown  /  %03d'%frame)
    key.data.foreach_set('co',np.array(vertices(frame),dtype=np.float32).reshape(-1))
    key.interpolation='KEY_LINEAR'
burst.data.shape_keys.use_relative=False
for j,frame in enumerate([41,43,45,46,48,50,52,54,56,57,59,61,63,65,67,69,71,73,77,82,87,94,102,105]):
    prop=burst.data.shape_keys
    prop.eval_time=j*10;prop.keyframe_insert('eval_time',frame=zero+frame)
for t in (40,41,101,104):
    pin(burst,zero+t,scale=.00001 if t==40 else 1)

silk=burst.modifiers.new('Fluid tension','SUBSURF')
silk.levels=1;silk.render_levels=2
for j in range(34):
    th=((j%10)*TAU+.5*pi)/10+rng.uniform(-.067,.067)
    dist=rng.uniform(.14,.31);up=rng.uniform(.012,.029)
    v=rng.uniform(.005,.026)
    t0=rng.uniform(48,57);r=rng.uniform(.0021,.0135)
    fall=.00099
    lifetime=(up+sqrt(up*up+4*fall*.106))/(2*fall)
    chip=obj('Mist   /   %02d'%j,dew.data if j<1 else chipMesh,None,droplets)
    if j==0:
        m=Mesh();pearl(m,mt,36,24,.51)
        chipMesh=m.data('Mist')
        chip.data=chipMesh
    for t in range(46,102):
        u=max(0,t-t0);sx=dist+u*v
        h=.112+up*u-fall*u*u
        alf=smooth(t,t0,t0+3.5)*(1-smooth(u,lifetime-2.54,lifetime))
        pin(chip,zero+t,(sx*cos(th),sx*sin(th),max(h,.0001)),(0,15+4.5*u,math.degrees(th)),
              scale=(r*(alf+.00001),r*(alf+.00001),1.24*r*(alf+.00001)))
def falling(f,u):
    t=f-zero;w=norm(t,0,39);v=norm(t,43,105)
    width=3.23-2.543*fade(w,2.63)+.477*fade(v,2.1)+.806*v**4
    k=.166+.094*w+.116*v+1.136*v**3
    yaw=-.28+.38*ss(w)+1.30*ss(v)
    d=width*58.75/36
    aim=center(min(t,43))
    aim.z+=.426*(1-fade(w,2.14))-.029*ss(w)-.077*v
    # Move down with the falling tear. The short deceleration takes place on contact.
    aim.z+=.028*max(0,1-abs(t-43)/4)**2
    aim.x+=.027*v
    return (aim+d*V((cos(k)*sin(yaw),-cos(k)*cos(yaw),sin(k))),aim,3.77-6.7*w-math.degrees(yaw)*smooth(v,.32,1),58.75)
eye=camera('A / Full stop',zero,zero+104,falling,1)
dof=eye.data.dof
dof.use_dof=True;dof.aperture_fstop=3.8;dof.aperture_blades=7
for t in range(-1,107):
    pos,aim,_,_=falling(zero+t,0)
    target=center(t) if t<=43 else V((0,0,.084-.081*norm(t,48,98)))
    dof.focus_distance=(pos-target).length-.051*(1-smooth(t,31,54))
    dof.keyframe_insert(data_path='focus_distance',frame=zero+t)
mark(zero+31,'Eyelid')
mark(zero+35,'No more light')
mark(zero+43,'The page')
mark(zero+56,'Crown')
mark(zero+65,'Rebound')
mark(zero+94,'Ink')
def tr(f):
    return [s.camera.name[0],project(s,dew),project(s,origin),project(s,origin,(.28,0,0)),project(s,origin,(0,.28,0)),project(s,origin,(-.28,0,0)),project(s,origin,(0,-.28,0))]
render(s,a,tr)
