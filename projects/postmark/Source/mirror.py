"""14   THIN ICE   |   One hand / one planar image
The silver surface and the broken pieces share registered UV coordinates.
Progressive radial / tangential fracture lines are made from the same edge graph.
World: X screen right, Z up, Y away. Lens positions in decimetres.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *

opt=args();start=11814;pre=121
s=setup("14 | Thin ice",start+pre,12699,'080926',False,.33)
house()
rng=random.Random(486104)
glass=col('01 | Safety glass  /  separated prisms')
inside=col('02 | On this side')
seams=col('03 | Crack fronts')
river=col('04 | Winter railway')
spec=col('05 | Reflections')
debris=col('06 | Glass powder')
refs=obj('Contact',c=seams)
step=.0097; anchor=1228; base=544
def pixel(x,y,side=1,d=0):
    return V(((x-anchor)*step*side,d,(base-y)*step))
tip=pixel(anchor,454)
t0=634
s.cycles.transparent_max_bounces=8
s.cycles.glossy_bounces=2
s['Broken image']='The 3 cel states drive both the reflection and the figure. UV sign is reversed at the contact edge.'
def curve(socket,table):
    for tt,val in table:
        socket.default_value=val;socket.keyframe_insert('default_value',frame=start+tt)
def travel(t):return -.89*(1-smooth(t,109,191))
def node(nt,typ,x,y):
    sh=nt.nodes.new('ShaderNode'+typ);sh.location=(x,y);return sh
def plate(name,mirror=False,loose=False):
    mat=material(name,'779AEF' if mirror else '9E83D7')
    nt=mat.node_tree;wire=nt.links.new
    uv=node(nt,'TexCoord',-1940,-140)
    vect=uv.outputs['UV']
    if mirror and not loose:
        add=node(nt,'VectorMath',-1700,30);add.operation='ADD'
        wire(vect,add.inputs[0])
        curve(add.inputs[1],[(t,(-travel(t)/(1254*step),0,0))for t in range(115,195,2)])
        vect=add.outputs[0]
    imgs=[]
    for j,file in enumerate(('P19_Near.png','P117_Mirror.png','P20_Closed.png')):
        im=bpy.data.images.load(str(ROOT/'Art'/file),check_existing=True)
        if not im.packed_file:im.pack()
        tex=node(nt,'TexImage',-1450,500-j*339);tex.image=im;tex.interpolation='Linear';tex.extension='CLIP'
        wire(vect,tex.inputs[0]);imgs.append(tex)
    c,a=imgs[0].outputs[:2]
    for j,beats in enumerate([[(333,0),(337,1),(465,1),(469,0),(611,0),(620,1)],[(344,0),(347,1),(450,1),(457,0),(629,0),(633,1)]]):
        top=node(nt,'MixRGB',-1070+245*j,500-190*j)
        bot=node(nt,'MixRGB',-1070+245*j,82-190*j)
        wire(c,top.inputs[1]);wire(a,bot.inputs[1])
        wire(imgs[j+1].outputs[0],top.inputs[2]);wire(imgs[j+1].outputs[1],bot.inputs[2])
        curve(top.inputs[0],beats);curve(bot.inputs[0],beats)
        c,a=top.outputs[0],bot.outputs[0]
    tr=node(nt,'BsdfTransparent',-218,-201)
    em=node(nt,'Emission',-205,242)
    if mirror:
        shade=node(nt,'MixRGB',-570,285)
        shade.blend_type='MULTIPLY';shade.inputs[0].default_value=.90
        wire(c,shade.inputs[1]);shade.inputs[2].default_value=rgb('81BAFF')
        cold=node(nt,'MixRGB',-335,325)
        cold.blend_type='ADD';cold.inputs[0].default_value=1.0
        wire(shade.outputs[0],cold.inputs[1]);cold.inputs[2].default_value=rgb('235081',.26)
        c=cold.outputs[0]
        tr.inputs[0].default_value=rgb('CFDAF4',.88)
        curve(em.inputs[1],[(121,.81),(191,.94),(200,.6),(220,.5),(408,.62),(442,.86),(512,.68),(620,.42),(634,1.04),(679,.63),(792,.17)])
        scale=node(nt,'Math',-386,-154);scale.operation='MULTIPLY'
        wire(a,scale.inputs[0]);scale.inputs[1].default_value=.33
        a=scale.outputs[0]
    else:
        curve(em.inputs[1],[(125,.84),(234,.76),(381,.73),(436,.8),(445,.87),(572,.69),(632,.57),(635,1.03),(659,.78),(789,.66),(855,.37),(885,.24)])
    if not mirror:
        # The wet trail replaces only the bead on the cheek. A soft falloff
        # holds the registration of the blue hair strands on the other inks.
        im=bpy.data.images.load(str(ROOT/'Art'/'P118_Window.png'),check_existing=True)
        if not im.packed_file:im.pack()
        tex=node(nt,'TexImage',-1398,-631);tex.image=im;tex.interpolation='Linear';tex.extension='CLIP'
        wire(vect,tex.inputs[0])
        xy=node(nt,'VectorMath',-1590,-1033);xy.operation='SUBTRACT'
        wire(vect,xy.inputs[0]);xy.inputs[1].default_value=(724/1254,1-665/1254,0)
        stretch0=node(nt,'VectorMath',-1380,-1033);stretch0.operation='MULTIPLY'
        wire(xy.outputs[0],stretch0.inputs[0]);stretch0.inputs[1].default_value=(1254/24,1254/67,0)
        fall=node(nt,'VectorMath',-1140,-1033);fall.operation='LENGTH';wire(stretch0.outputs[0],fall.inputs[0])
        matte=node(nt,'Math',-903,-929);matte.operation='MULTIPLY_ADD';matte.use_clamp=True
        wire(fall.outputs['Value'],matte.inputs[0]);matte.inputs[1].default_value=-3.21
        curve(matte.inputs[2],[(790,0),(791,3.21)])
        clear=node(nt,'MixRGB',-596,411)
        wire(matte.outputs[0],clear.inputs[0]);wire(c,clear.inputs[1]);wire(tex.outputs[0],clear.inputs[2])
        c=clear.outputs[0]
    wire(c,em.inputs[0])
    m=node(nt,'MixShader',12,90)
    wire(a,m.inputs[0]);wire(tr.outputs[0],m.inputs[1]);wire(em.outputs[0],m.inputs[2])
    result=m.outputs[0]
    if loose:
        # A polished back becomes visible as each sliver turns.
        gleam=node(nt,'BsdfAnisotropic',-208,-451);gleam.inputs['Color'].default_value=rgb('A8C8FF')
        gleam.inputs['Roughness'].default_value=.046
        fac=node(nt,'LayerWeight',-474,-670)
        face=node(nt,'Math',-232,-690);face.operation='MULTIPLY_ADD'
        wire(fac.outputs['Facing'],face.inputs[0]);face.inputs[1].default_value=.64;face.inputs[2].default_value=.047
        mix0=node(nt,'MixShader',253,-49)
        wire(face.outputs[0],mix0.inputs[0]);wire(result,mix0.inputs[1]);wire(gleam.outputs[0],mix0.inputs[2])
        result=mix0.outputs[0]
    return output(mat,result)
def panel(name,mt,verts,side,ctr,group):
    m=Mesh();m.face(verts,mt)
    me=m.data(name);putUV(me,side,ctr)
    return obj(name,me,None,group)
def putUV(me,side,pivot):
    uv=me.uv_layers.new(name='Reflection at touch' if side<0 else 'Self')
    for loop in me.loops:
        x,y,z=me.vertices[loop.vertex_index].co+V(pivot)
        uv.data[loop.index].uv=((anchor+side*x/step)/1254,1-(base-z/step)/1254)
def vis(o,t,on):
    for f,h in [(start+t-1,on),(start+t,not on)]:
        o.hide_render=h;o.keyframe_insert(data_path='hide_render',frame=f)
        o.hide_viewport=h;o.keyframe_insert(data_path='hide_viewport',frame=f)

hero=panel('The passenger  /  3 eyelid positions',plate('Lid  |  living'),[pixel(x,y)for x,y in [(0,1254),(1254,1254),(1254,0),(0,0)]],1,(0,0,0),inside)
for t in range(117,196,2):pin(hero,start+t,(travel(t),-.035,0))
reflect=panel('Condensation  /  intact silver',plate('Lid  |  behind the glass',True),[(0,0,-8),(15,0,-8),(15,0,8),(0,0,8)],-1,(0,0,0),glass)
vis(reflect,t0,False)
front=plate('Lid  |  after break',True,True)
# Stamped rail at the edge of the train window. Two reflections separated by the thickness of the glass.
metal=Mesh()
for x,w,ma,y in [(-.038,.056,0,.117),(.003,.019,11,.132),(.016,.006,9,.093),(.066,.025,26,.151),(.079,.006,16,.046)]:
    metal.box((x,y,0),(w,.029,19),ma)
bar=metal.done('Inside edge  /  gasket',c=inside)
# A river in a long exposure crawls behind the pane.
riverInk=lithoprint('Blue-black  |  the opposite shore','P21_Factory.png',.512)
rvw=91;rvh=rvw*778/2022
back=obj('Outside / reflected pylons',printedBackdrop('The last canal',1,1,riverInk,
 [(-rvw/2,0,-rvh/2),(rvw/2,0,-rvh/2),(rvw/2,0,rvh/2),(-rvw/2,0,rvh/2)]),None,river)
for t in [111,191,220,336,460,634,690,777,901]:
    pin(back,start+t,(6-(t-121)*.015,23,4.63))
blue=paint('Moon / silver','B7EBFF',1.18)
violet=paint('Moon / lilac','7984DF',.8)
for j in range(6):
    flakes=Mesh()
    for _ in range(130):
        p=(rng.uniform(-23,27),rng.uniform(-1.1,1.1),rng.uniform(-12,19))
        r=rng.uniform(.004,.029)
        flakes.face([V(p)+k*r for k in [X,1.43*Z,-X,-1.43*Z]],rng.choice([blue,violet,11,11,10,26]))
    snow=flakes.done('November %d   /   flakes'%j,c=river)
    for t in range(100,911,9):pin(snow,start+t,(5+1.38*cos(t/81+j)-t*.015,2.7+2.8*j,4.9-t*(.011+.003*j)))
softboxes(spec)

# Fracture. The main ray R9 aims for the reflected iris. Separate families of
# crack fronts travel with different time of flight. Cut at 634, never earlier.
angles=[-90,-86,-73,-69,-58,-43,-34,-19,-13,-5,0,14,23,40,46,61,77,83,90]
radii=[0,.118,.29,.41,.69,1.06,1.61,2.39,3.32,4.33,5.43,7.46,10.23,13.28,18.5]
last=len(angles)-1;outer=len(radii)-1
pts={(0,0):tip};dirs={}
def tag(j,k):return (j,k)if j else (0,0)
for j,r in enumerate(radii[1:],1):
    for k,an in enumerate(angles):
        delta=min(an-angles[k-1],angles[k+1]-an) if k not in (0,last) else 0.
        a0=rad(an+rng.uniform(-.24,.24)*delta)
        rr=r+rng.uniform(-.39,.39)*min(r-radii[j-1],radii[j+1]-r if j<outer else 3.9)
        pts[j,k]=tip+rr*(cos(a0)*X+sin(a0)*Z)
# Paths cache in both directions so the tessellation is watertight.
edges={};particles=[];travelTable={}
def ranEdge(a,b):
    key=tuple(sorted([a,b]))
    if key not in edges:
        a0,b0=key
        v,w=pts[a0],pts[b0];d=(w-v).length
        off=(w-v).normalized().cross(Y)
        rr=[v]
        if d>.23:
            jitter=min(.048,d*.046)
            for u in ([.31,.49,.62,.83] if d>.79 else [.39,.58]):
                rr.append(mixv(v,w,u+rng.uniform(-.044,.044))+off*rng.uniform(-jitter,jitter))
        rr.append(w);edges[key]=rr
        ia,ka=a0;ib,kb=b0
        rt=(v-tip).length
        # The first strong clock tick. Long, isolated rays first, cross-links later.
        force=ka==kb or ia==0
        main=kb in [4,9,12,15] and force
        if force:
            baseAt={4:191,9:374,12:218,15:325,2:435,6:477,7:351,11:442,17:468}.get(kb,554+rng.randrange(0,62))
            speed=14 if kb==9 else 8 if kb in [4,12] else 18
            if kb==9:baseAt=379
            t=baseAt+speed*rt+rng.uniform(-.52,.52)
            if kb==4 and rt>2.1:t+=182
            if kb==12 and rt>4:t+=240
        else:
            t=(427 if (kb+ka+ib)%5==1 else 517 if (kb+ib)%4==1 else 578)+rt*11+rng.uniform(-19,60)
        t=max(191,min(t,633))
        travelTable[key]=(t,t+max(.9,min(14 if main else 8,d*(15 if kb==9 else 8))),main,force,rng.uniform(.52,1.25))
    return edges[key] if a==key[0] else list(reversed(edges[key]))
# Shard bodies are inset at the front. Edge normals rotate through a bank of strip lights.
bead=alloy('Knife edge / blue','AED9FF','5BB7FF',.081,.85)
navy=alloy('Knife edge / dark','4159A3','404688',.094,.39)
glint=alloy('Knife edge / frost','D1EAFF','EEF5FF',.092,.87)
redge=alloy('Knife edge / ruby','FEB5D3','D72E66',.083,.52)
centers=[]
def fragment(tags,j,k):
    ps=sum((ranEdge(a,b)[:-1] for a,b in zip(tags,tags[1:]+tags[:1])),[])
    ctr=sum(ps,V())/len(ps)
    v=ctr-tip;length=v.length
    if ctr.x>13.6 or abs(ctr.z)>8.91:return
    m=Mesh();n=len(ps)
    r=min((ps[i]-ctr).length for i in range(n))
    thickness=min(r*.30,.049)
    inset=1-min(.092,.007/(r+.021))
    lens=[(v-ctr)*inset for v in ps]
    bevel=[(v-ctr)+Y*thickness*.37 for v in ps]
    back=[(v-ctr)*.998+Y*thickness for v in ps]
    mats=[[bead,navy,glint,navy,redge][rng.choices([0,1,2,3,4],weights=[7,15,4,10,1])[0]]for i in range(n)]
    sides=[(k0,(k0+1)%n,(k0+1)%n+n,k0+n)for k0 in range(n)]
    m.face(lens,front)
    m.push(lens+bevel,sides,mats)
    m.push(bevel+back,sides,[rng.choice([navy,bead,navy,31,34])for _ in sides])
    me=m.data('Facet %04d'%len(centers));putUV(me,-1,ctr)
    ob=obj('F%03d    /    R%d . %02d'%(len(centers),j,k),me,None,glass)
    centers.append((ob,ctr));vis(ob,t0,True)
    d0=v.normalized()
    speed=rng.uniform(.027,.077)*min(1.5,1.62/(.81+r))
    # Weight and air resistance vary with section. Velocity in decimetres/frame.
    kick=(d0*.52+Y*rng.uniform(-2.9,2.24)+X*rng.uniform(.14,.74)+Z*rng.uniform(-.37,.88))*speed
    if kick.y<0:kick.y*=.79
    omega=V([rng.uniform(-4.6,4.8) for _ in range(3)])*min(1.46,1.18/(.57+r))
    settle=rng.uniform(.56,.82)
    delay=.91*length+rng.uniform(-.2,1.52)
    for t in [633,634,635,*range(637,667,3),*range(667,897,7)]:
        # Fast release, near stop, then normal gravity. No motion before impact.
        u=max(0,t-634-delay)
        f=min(16,u)*1.32+max(0,u-16)*.245+max(0,u-85)**1.39*.216
        drift=121*(1-math.exp(-f/121))
        p=ctr+kick*drift-Z*(settle*.00089*f*f)
        pin(ob,start+t,p,omega*drift)
for k in range(last):
    for j in range(outer):
        a,b,c,d=[tag(i,q)for i,q in [(j,k),(j+1,k),(j+1,k+1),(j,k+1)]]
        if not j:fragment([a,b,c],j,k)
        elif rng.random()<.56:fragment([a,b,c,d],j,k)
        elif rng.random()<.5:fragment([a,b,d],j,k);fragment([b,c,d],j,k)
        else:fragment([a,b,c],j,k);fragment([a,c,d],j,k)
print('FRACTURE',len(centers),len(edges),flush=True)

def iceShader(name,cold,hot):
    mat=material(name,cold);nt=mat.node_tree;wire=nt.links.new
    uv=node(nt,'TexCoord',-1140,271)
    sep=node(nt,'SeparateXYZ',-912,238);wire(uv.outputs['UV'],sep.inputs[0])
    life=node(nt,'Math',-675,451);life.operation='SUBTRACT'
    curve(life.inputs[0],[(180,180),(634,634)])
    wire(sep.outputs[0],life.inputs[1])
    on=node(nt,'Math',-440,451);on.operation='GREATER_THAN'
    wire(life.outputs[0],on.inputs[0])
    flash=node(nt,'Math',-445,108);flash.operation='MULTIPLY_ADD';flash.use_clamp=True
    wire(life.outputs[0],flash.inputs[0]);flash.inputs[1].default_value=-.094;flash.inputs[2].default_value=1
    tint=node(nt,'MixRGB',-156,319);tint.inputs[1].default_value=rgb(cold);tint.inputs[2].default_value=rgb(hot,2.75)
    wire(flash.outputs[0],tint.inputs[0])
    ink=node(nt,'Emission',93,237);wire(tint.outputs[0],ink.inputs[0]);wire(sep.outputs[1],ink.inputs[1])
    see=node(nt,'BsdfTransparent',26,469)
    mixsh=node(nt,'MixShader',376,329)
    wire(on.outputs[0],mixsh.inputs[0]);wire(see.outputs[0],mixsh.inputs[1]);wire(ink.outputs[0],mixsh.inputs[2])
    return output(mat,mixsh.outputs[0])
ice=iceShader('Frost   /   leading edge','96C9FF','F0FAFF')
black=iceShader('Frost   /   deep cyan bevel','171C55','437DFA')
pink=iceShader('Frost   /   oil slick','728DFC','FE5AA4')
def ribbon(m,times,ps,weight,mt,ta,tb,lum,off=0,depth=-.005):
    vv=[];ff=[]
    L=len(ps)-1
    for j,p in enumerate(ps):
        t=ta+(tb-ta)*((p-ps[0]).length/max(.00001,(ps[-1]-ps[0]).length))
        nor=(ps[min(L,j+1)]-ps[max(0,j-1)]).normalized().cross(Y)
        v=p+Y*depth+nor*off
        w=weight*(.39 if j in (0,L) else rng.uniform(.512,1.))
        vv.extend([v+w*nor,v-w*nor])
        times.extend([(t,lum)]*2)
        if j:ff.append((2*j-2,2*j-1,2*j+1,2*j))
    m.push(vv,ff,mt)
field=Mesh();times=[]
for key,ps in edges.items():
    ta,tb,main,force,w=travelTable[key]
    if ta>632.51:continue
    z=(.012 if main else .006 if force else .0042)*w
    lum=(1.36 if main else .63 if force else .49)*w
    ribbon(field,times,ps,z*2.1,black,ta,tb,.93,.002,-.003)
    ribbon(field,times,ps,z,ice,ta,tb,lum,0,-.006)
    if main or force and w>.91:ribbon(field,times,ps,z*.55,pink,ta+2,tb+2,.72,-.024,-.009)
    for j in range(1,len(ps)-1):
        if not (main or force and rng.random()<.31):continue
        q=ps[j];ln=(ps[j+1]-q).length;direction=(ps[j+1]-ps[j-1]).normalized()
        u=rng.uniform(.39,1.34)*min(ln,.51)
        v=direction.cross(Y)*(1 if j%2 else -1)
        f=ta+(tb-ta)*j/(len(ps)-1)
        path=[q,q+u*(.25*direction+.17*v),q+u*(.42*direction+.74*v),q+u*(.76*direction+1.13*v)]
        ribbon(field,times,path,z*.42,ice,f+.6,f+4.75,lum*.62,0,-.011)
net=field.done('Advancing fronts   /   clocked edge graph',c=seams)
uv=net.data.uv_layers.new(name='Frame of arrival and edge strength')
for l in net.data.loops:uv.data[l.index].uv=times[l.vertex_index]
vis(net,t0,False)
# Minute chips and spark fronts in the pressure wave
for g in range(27):
    cloud=Mesh()
    for k in range(18):
        v=rng.uniform(-1.49,1.51);r=rng.uniform(.2,5.4)
        p=V((cos(v)*r,rng.uniform(-.43,.42),sin(v)*r))
        e=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()
        l=rng.uniform(.012,.118)
        cloud.prism([p+e*l,p+e.orthogonal()*.53*l,p-e*l],l*.10*Y,rng.choice([bead,glint,5,30,32,16,10,7]))
    group=cloud.done('Ejecta %02d'%g,c=debris)
    sp=rng.uniform(.62,1.44)
    for t in range(633,897,5):
        u0=max(0,t-634)
        u=(min(u0,14)*1.31+max(0,u0-14)*.165+.0018*u0*u0)*sp
        pin(group,start+t,tip+V((u*.052,u*(g-15)*.012,-u*u*.00089)),(u*2.45,u*(g-13)*.3,u*.5),max(.00001,min(1.38,u*.058))*(1-smooth(u0,156,211))+.000001)

# Single falling bead. Rotationally symmetric water with a neck stretched
# by surface tension. The separate highlight belongs to the drop.
def water():
    mat=material('Condensation / 1.333','93B7FA')
    nt=mat.node_tree;wire=nt.links.new
    p=node(nt,'BsdfPrincipled',-229,336)
    p.inputs['Transmission Weight'].default_value=.972
    p.inputs['IOR'].default_value=1.333
    p.inputs['Roughness'].default_value=.053
    p.inputs['Base Color'].default_value=rgb('BDD5FF')
    p.inputs['Emission Color'].default_value=rgb('5E9ADF')
    p.inputs['Emission Strength'].default_value=.171
    return output(mat,p.outputs[0])
dew=water()
beadBody=Mesh()
turn(beadBody,[(.00001,-1),(.31,-.95),(.52,-.79),(.661,-.61),(.763,-.32),(.771,-.091),(.70,.208),(.551,.489),(.341,.859),(.136,1.31),(.041,1.54),(.0001,1.59)],dew,36)
beadBody.sm=[True]*len(beadBody.f)
orb(beadBody,(.307,-.701,.203),.123,15,1.51,6,12)
orb(beadBody,(-.274,-.658,-.559),.056,7,1.24,5,10)
waterObject=beadBody.done('One drop',c=inside);vis(waterObject,791,True)
def dropAt(t):
    u=smooth(t,793,854);v=norm(t,853,884)
    return pixel(724-3.06*u+1.64*sin(2*pi*u)-2*v,653+90*u+157*v*v,1,-.073-.028*u-.154*v)
for t in range(789,891):
    d=.072+.019*smooth(t,796,845)
    recoil=smooth(t,858,871)
    spread=1+recoil*.16-.057*sin(.53*(t-861))*recoil
    pin(waterObject,start+t,dropAt(t),(0,4+2.63*sin(.22*t),0),(d*spread,d*spread,d*(1.16+.416*smooth(t,826,857)-.63*recoil+.095*sin(.53*(t-861))*recoil)))
s.cycles.max_bounces=4;s.cycles.transmission_bounces=4

# Dolly along the lead crack, punch through the back of the pane.
chosen=min(centers,key=lambda p:(p[1]-pixel(742,507,-1)).length)
def camera14(name,startT,stopT,func):
    def lift(f,t):
        x,z,width,lean,pitch,roll0,lens=func(f-start,t)
        point=V((x,0,z));travel0=V((lean,-1,pitch)).normalized()*width*lens/36
        return (point+travel0,point,roll0,lens)
    return camera(name,start+startT,start+stopT,lift,1)
camera14('A / Last centimetre',121,220,lambda t,u:(
 -.25+.38*u,.92+.38*fade(u,3)-.28*u,4.41-1.65*fade(u,2)+.45*u**8,
 -.034+.13*u,.087,-9.08+8.27*fade(u,3),70))
camera14('B / Two sides of one surface',220,328,lambda t,u:(
 -1.88+.66*u,.697-.186*u,13.4+1.65*fade(u,3)+.32*u,.047-.077*u,.013,-2.85+2.2*u,48))
camera14('C / Holding her breath',328,407,lambda t,u:(
 -4.84+.42*u,.185-.44*u,4.78-1.02*fade(u,3),-.127+.057*u,-.023,6.9-2.81*u,77))
def transit(t,u):
    # reframe from the moving line to the most visible sliver, on the eye
    p=.35*ss(u*2.41)+.65*(1-(1-u)**4.72 if u<1 else 1)
    return(2.15+3.06*p,.59-.41*p,3.2+1.95*u,.134-.226*u,.036,-17+24*p,65)
camera14('D / The line outruns her',407,554,transit)
camera14('E / Silvery ruin',554,691,lambda t,u:(
 -1.61+.71*ss(u)+.53*smooth(t,634,696),.16+.21*u,15.27-2.12*u+1.42*smooth(t,634,677),-.077+.141*u,.02-.04*u,1.9*ss(u)-.9-5*smooth(t,634,704),49))
def passThrough(f,t):
    # Camera enters the now empty gap. A beacon lights the far bank.
    q=brake(t,.18,.47)
    return ((4.58-1.79*t,-6.15+10.71*q,1.75-2.03*ss(t)),
            (4.61+.064*t,6.71,-.274+.791*t),-20+246*ease(t,1.73),43-13*ss(t))
camera('F / Passage through a missing facet',start+691,start+791,passThrough,1)
camera14('G / No answer',791,885,lambda t,u:(
 -4.38-.54*u,-.715-1.256*u-1.119*u**6,6.47-1.116*fade(u,2)-1.96*u**6,.14-.095*u,.096,-3.68+2.36*u,63))
def track(f):
    p=[project(s,hero,pixel(*xy))for xy in [(739,511),(772,661),(1227,454),(730,593),(395,88)]]
    p.extend([project(s,refs,tip),project(s,refs,pixel(739,511,-1)),project(s,chosen[0]),project(s,waterObject),project(s,refs,pixel(724,653))])
    return [s.camera.name[0]]+p
print('lead splinter',chosen[0].name,chosen[1],flush=True)
render(s,opt,track)
