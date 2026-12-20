"""Postmark | 12 | 夜間飛行 | 60p, f10040 through f10925."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from rollingstock import *
a=args(); start,end=10040,10926
dark=a.mode!='FirstLight'
s=setup('12 | The overnight post',start,end,'110D35' if dark else 'FFC795',blur=.34)
house()
rng=random.Random(817)
cTrain=col('01 | Local post, two cars')
cIron=col('02 | Sleepers, bridges, contact wire')
cBeam=col('03 | Signal lights and arches')
cCity=col('04 | Forty winks')
cSky=col('05 | Astronomical canopy')
cFX=col('06 | After AC power')
train=obj('NIGHT POST | 817',c=cTrain)
cab=coach('No 01',cTrain)
cab.parent=train
car=coach('No 02',cTrain,False,False);car.parent=train
put(car,(0,15.96,0))
route=obj('Travel | +Y | 60 fps',c=cIron)
def distance(f):
    # accelerating onto the bridge, braking at the throat, opening to the night
    return (f-start)*.215+smooth(f,10039,10185)*10+smooth(f,10260,10347)*9.5+smooth(f,10400,10614)*11.2+smooth(f,10855,10929)*17.0
for f in range(start-6,end+8,3):
    t=(f-start)
    pin(train,f,p=(.011*sin(t*.151),0,.005*cos(t*.272)),r=(0,.24*sin(t*.047),0))
    pin(route,f,p=(0,distance(f),0))
# These four animated locators are exported for AE optical tracking.
CATCH=[]
for i,x in enumerate([-1.06,1.06]):
    for j,z in enumerate([1.483,3.309]):
        CATCH.append(put(obj('Lamp.%d.%d'%(i,j),par=cab,c=cTrain),(x,-.39,z)))
badgeFocus=put(obj('Postmark axis',par=cab,c=cTrain),(0,-.21,1.545))
# Blend selectively occluded sunlight over the coloured pencil ramps on the train.
def wash(index,k,base=None,rough=.62):
    m=lib(index);nt=m.node_tree;link=nt.links.new
    em=next(n for n in nt.nodes if n.type=='EMISSION')
    em.inputs[1].default_value=k
    surf=nt.nodes.new('ShaderNodeBsdfDiffuse');surf.location=(150,-280)
    inp=em.inputs[0]
    if inp.is_linked:link(inp.links[0].from_socket,surf.inputs[0])
    else:surf.inputs[0].default_value=inp.default_value
    if base:surf.inputs[0].default_value=rgb(base)
    surf.inputs['Roughness'].default_value=rough
    add=nt.nodes.new('ShaderNodeAddShader');add.location=(420,110)
    link(em.outputs[0],add.inputs[0]);link(surf.outputs[0],add.inputs[1])
    out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    link(add.outputs[0],out.inputs['Surface'])
for j,k in [(20,.68),(21,.48),(22,.43),(23,.61),(24,.55),(25,.66),(26,.57),(28,.55)]:wash(j,k)
sun('Snowlight',(9,-4,10),(0,0,0),'D3E2FF',2.05,'SUN',3.3)
sun('Low paper sun',(-18,27,3),(0,0,1),'FF7668',3.8,'SUN',5.9)
# Blue-to-pink gradient over the paper horizon
def canopy():
    nt=s.world.node_tree;link=nt.links.new
    back=next(n for n in nt.nodes if n.type=='BACKGROUND')
    n=nt.nodes.new('ShaderNodeTexCoord');n.location=(-965,0)
    sep=nt.nodes.new('ShaderNodeSeparateXYZ');sep.location=(-745,0)
    link(n.outputs['Normal'],sep.inputs[0])
    remap=nt.nodes.new('ShaderNodeMath');remap.operation='MULTIPLY_ADD'
    remap.inputs[1].default_value=-1.0;remap.inputs[2].default_value=.23;remap.location=(-545,0)
    link(sep.outputs[2],remap.inputs[0])
    g=nt.nodes.new('ShaderNodeValToRGB');g.location=(-337,45)
    cr=g.color_ramp;cr.interpolation='EASE'
    stops=[(0,'4035A6'),(.15,'B2508E'),(.236,'FF8674'),(.32,'6155C2'),(.47,'282777'),(.73,'110F3D'),(1,'080627')] if dark else [(0,'DB787B'),(.211,'FFEBAC'),(.315,'F58D71'),(.59,'9276CB'),(1,'352760')]
    cr.elements[0].color=rgb(stops[0][1]);cr.elements[1].color=rgb(stops[-1][1])
    for t,h in stops[1:-1]:cr.elements.new(t).color=rgb(h)
    link(remap.outputs[0],g.inputs[0]);link(g.outputs[0],back.inputs[0])
canopy()
# Directed wires with signal blocks and paired tubular rails
def tracksection():
    m=Mesh()
    for sg in (-1,1):
        for x,z,w,h,mat in [(0.811,-.082,.136,.159,23),(.811,-.022,.187,.041,30),(.811,-.159,.21,.034,31),(1.22,-.114,.14,.127,0),(1.298,-.053,.069,.055,29),(1.677,-.312,.252,.372,20),(2.106,-.184,.155,.12,31),(1.67,-.509,.39,.035,30),(1.869,-.256,.018,.041,16)]:
            m.box((sg*x,6,z),(w,12.013,h),mat)
    for j in range(16):
        d=(j+.5)*.75
        m.box((0,d,-.225),(4.23,.22,.147),27 if j%3 else 20)
        for sg in (-1,1):
            m.box((sg*1.03,d,-.14),(.384,.269,.088),31)
            m.box((sg*.643,d,-.122),(.158,.233,.107),23)
            if j%2==0:m.box((sg*1.926,d,-.058),(.142,.15,.077),6 if j%4==0 else 14)
    for j in range(3):
        y=j*4
        for sg in (-1,1):
            for z in (-.427,-2.25):m.box((sg*1.58,y+2,z),(.288,4.003,.239),20)
            m.bar((sg*1.58,y,-.395),(sg*1.58,y+2,-2.21),.18,23)
            m.bar((sg*1.58,y+2,-2.21),(sg*1.58,y+4,-.395),.18,23)
            m.bar((sg*1.58,y,-.395),(sg*1.58,y,-2.25),.178,27)
            m.box((sg*1.741,y+2,-2.184),(.046,4.013,.093),28)
        m.bar((-1.58,y,-2.19),(1.58,y,-2.19),.162,20)
        m.bar((-1.58,y,-2.21),(1.58,y+4,-2.21),.106,27)
        m.bar((1.58,y,-2.21),(-1.58,y+4,-2.21),.106,27)
    m.box((0,0,-2.38),(5.1,.88,.524),20)
    for sg in (-1,1):
        m.bar((1.177*sg,0,-3.98),(2.427*sg,0,-2.411),.48,23)
        m.box((1.13*sg,0,-15.57),(.593,.797,26.2),20)
        m.box((sg*1.437,0,-15.24),(.021,.086,25.3),26)
        for j in range(5):
            z=-4*j-4.17
            m.bar((sg*1.13,0,z),(-sg*1.13,0,z-4),.148,31)
            m.box((sg*1.13,0,z),(.713,.899,.326),27)
    return m.data('Truss.12m')
def postbeam(signal):
    m=Mesh()
    for sg in (-1,1):
        x=sg*2.522
        m.box((x,0,3.15),(.21,.293,7.18),20)
        m.box((x-sg*.124,0,3.417),(.034,.124,6.484),23)
        m.box((x,0,-.247),(.531,.48,.48),31)
        m.box((x,0,5.621),(.307,.378,1.223),27)
        for z in (.241,3.213,5.096,6.05,6.532):
            m.box((x,0,z),(.316,.338,.096),31)
        m.bar((x,0,4.521),(sg*.832,0,6.473),.131,20)
        m.bar((x,0,6.43),(sg*3.38,0,6.43),.144,31)
        for i in range(3):m.box((x,0,.76+i*.19),(.218,.305,.083),6)
        for j in range(2):
            cx=sg*(2.898+j*.391)
            for i in range(5):m.cylinder((cx,0,6.418+.064*i),(cx,0,6.462+.064*i),.086,24,8)
            m.cylinder((cx,0,6.42),(cx,0,6.814),.032,31)
        m.box((x,0,6.865),(.256,.283,.218),8)
        m.box((sg*2.02,-.128,6.088),(.738,.089,.051),6)
    for z in (6.128,6.499):m.bar((-2.527,0,z),(2.527,0,z),.13,20)
    for j in range(14):
        x=-2.52+j*.36
        m.bar((x,0,6.12+(j%2)*.38),(x+.36,0,6.124+((j+1)%2)*.38),.066,31)
    m.bar((0,0,6.164),(.04,0,4.999),.068,31)
    m.bar((-.498,0,6.179),(.0,0,5.265),.045,30)
    m.box((0,0,5.185),(.102,.129,.268),20)
    for k in range(5):m.box((0,0,5.127+k*.074),(.214,.181,.036),23)
    if signal:
        x=-2.021
        m.box((x,0,3.235),(.537,.26,1.723),0)
        for i in range(3):
            z=2.695+i*.54
            for y in (-1,1):
                m.cylinder((x,.152*y,z),(x,.22*y,z),.215,31,16)
                m.cylinder((x,.22*y,z),(x,.24*y,z),.149,4 if i==2 else 20,16)
                m.box((x,.23*y,z+.177),(.409,.28,.045),27)
    return m.data('Low voltage gantry')
T=tracksection();B=[postbeam(i)for i in (0,1)]
for j in range(-31,13):
    put(obj('Bridge %02d'%j,T,route,cIron),(0,j*12,0))
    if j%2==0 or j in [-23,-21,-17,-9,-3,7]:
        put(obj('Signal %02d'%j,B[int(j%4==2)],route,cBeam),(0,j*12-1.81,0))
# long wire comb and catenary sag
w=Mesh()
for x,r,z in [(0,.017,5.012),(.012,.011,5.698)]+[(sx*t,.018,6.837)for sx in (-1,1)for t in (2.91,3.29)]:
    last=(x,-1.81,z)
    for j in range(1,13):
        t=j/12
        pt=(x,24*t-1.81,z-(.393 if z>5.118 else 0)*sin(pi*t))
        w.bar(last,pt,r*2,27);last=pt
        if x==.012 and j%2:w.bar(pt,(0,24*t-1.81,5.021),.016,31)
wme=w.data('Catenary')
for j in range(-16,7):put(obj('Thread %02d'%j,wme,route,cIron),(0,j*24,0))

# A distant field of low industrial apartment blocks facing the viaduct.
far=[]
for i,h in enumerate(('141036','231E57','342977','463586','58449B','8455AF','AE5B9C')):
    far.append(paint('Distance %d'%i,h))
def towerbank(layer,sg):
    b=Mesh()
    y=-439
    while y<271:
        width=rng.uniform(2.46,6.471)*(1+layer*.45);depth=rng.uniform(2.34,6.18)
        x=sg*(rng.uniform(13.5,22)+21*layer)
        top=rng.uniform(-14.6,-4.31)+layer*.86
        if rng.random()>.82:top+=rng.uniform(4.84,11.16)
        if layer==0 and -81<y<12:top-=2.8
        mat=far[rng.choice([layer,layer+1])]
        b.box((x,y,top-14.7),(depth,width,29.4),[far[layer],far[layer+2],mat,far[layer],mat,far[layer]])
        xf=x-sg*(depth*.5+.016)
        if rng.random()>.43:
            b.box((x,y,top+.638),(depth*.45,width*.41,1.27),far[layer+1])
            b.box((x,y,top+1.296),(depth*.466,width*.421,.061),far[layer+3])
        if layer<=1:
            for j in range(5):
                if rng.random()>.37:
                    length=width*rng.uniform(.16,.32)
                    yy=y+rng.uniform(-.21,.21)*width
                    z=top-.811-1.13*j
                    b.box((xf,yy,z),(.024,length,.236),rng.choice([10,11,6,12,19,9,11,10]))
                    if rng.random()>.37:b.box((xf,yy+length*.82,z),(.031,length*.35,.236),rng.choice([11,10,19]))
            b.box((xf,y,top-.21),(.029,width,.067),far[layer+3])
        if rng.random()>.76:
            h=rng.uniform(3.123,13.29)
            b.cylinder((x,y,top),(x,y,top+h),.443,mat,8,.329)
            for i in range(3):b.cylinder((x,y,top+h-.694*i),(x,y,top+h+.268-.694*i),.345,13 if i%2 else far[layer+2],8)
            b.box((x,y,top+h+.358),(.279,.267,.245),4)
        y+=.533+width
    b.done(('East'if sg==1 else 'West')+' | roofs %02d'%layer,route,cCity)
for i in range(4):
    for sg in [-1,1]:towerbank(i,sg)
def mast():
    b=Mesh()
    for k in range(14):
        z=-16.6+k*2.097
        def mpos(i,j,k):
            w=1.808-.101*k
            return (i*w,j*w,-16.6+2.097*k)
        for sx in (-1,1):
            for sy in (-1,1):
                pt=mpos(sx,sy,k)
                for tx,ty in [(-sx,sy),(sx,-sy)]:
                    b.bar(pt,mpos(tx,ty,k+1),.043,20)
                b.bar(pt,mpos(sx,sy,k+1),.094,27)
                if sx==1:b.bar(pt,mpos(-1,sy,k),.079,20)
                if sy==1:b.bar(pt,mpos(sx,-1,k),.079,20)
    for j in range(3):
        z=6.341+j*2.327
        w=3.791-j*.45
        b.bar((-w,0,z),(w,0,z),.184,20)
        for sg in (-1,1):
            b.bar((w*sg,0,z),(0,0,z+1.38),.116,20)
            b.cylinder((sg*w*.91,0,z),(sg*w*.91,0,z-.613),.088,23,7)
            b.box((sg*w*.91,0,z-.7),(.251,.232,.256),0)
    b.bar((0,0,12.6),(0,0,14.1),.146,26)
    b.box((0,0,14.21),(.308,.302,.41),4)
    # Outgoing pylon wires curve into next tower
    for j in range(3):
        for sg in (-1,1):
            x=(3.79-j*.45)*.91*sg
            z=5.64+j*2.33
            last=(x,0,z)
            for k in range(1,19):
                t=k/18;pt=(x,34*t,z-2.688*sin(pi*t))
                b.bar(last,pt,.033,0);last=pt
    return b.data('Transmission mast')
mastdata=mast()
for j in range(-10,7):
    for sg in (-1,1):
        if j in (-4,-3) and sg==-1:continue
        put(obj('63 kV %02d'%j,mastdata,route,cCity),(sg*(10.89 if sg==1 else 20.735),j*34+sg*6,-.35 if sg==-1 else -4.15))
# Moon, fine engraving, minute indices. No copies of the girl in any windows.
dome=Mesh()
for j in range(2801):
    v=V([rng.random()-.5,rng.random()-.5,rng.random()*.799-.254]).normalized()
    p=v*rng.uniform(182,286)
    u=v.orthogonal().normalized();w=v.cross(u)
    r=.023+.287*rng.random()**5
    dome.face([p+u*r,p+w*r,p-u*r,p-w*r],rng.choice([9,11,10,10,3,6,5]))
dome.done('Seeds of snow / dome',c=cSky)
def seal(yaw,x,y,z,r):
    b=Mesh()
    u=V((1,0,0));v=V((0,0,1))
    b.cylinder((0,1,0),(0,0,0),r,6,160)
    b.ring((0,-.4,0),u,v,r*.93,r,7,142)
    b.ring((0,-.5,0),u,v,r*.862,r*.883,19,142)
    b.ring((0,0,0),u,v,r*1.034,r*1.042,3,176)
    b.ring((0,0,0),u,v,r*1.29,r*1.299,14,176)
    for i in range(96):
        th=i*TAU/96
        q=V((sin(th),0,cos(th)))
        b.bar(q*r*1.087,q*r*(1.263 if i%4==0 else 1.162),r*(.021 if i%12==0 else .0081),19 if i%2 else 6)
    for i in range(5):
        zz=r*(.285-i*.133)
        b.box((0,-.67,zz),(1.232*r,.085,.018*r),19,roll(-9))
    obj1=b.done('The lunar stamp',c=cSky);put(obj1,(x,y,z),(0,0,yaw))
    return obj1
moon=seal(31,80,138,43,23.6)
lam=Mesh()
for f in range(3200):
    x=rng.choice((-1,1))*(2.56+rng.random()**1.75*19)
    y=rng.uniform(-287,102)
    z=rng.uniform(-8,19.5)
    r=.009+.068*rng.random()**5
    lam.face([(x-r,y,z),(x,y+.032,z-r*.9),(x+r,y,z),(x,y,z+r*.9)],rng.choice([5,9,9,7,10,16,14]))
lam.done('Along the line | suspended points',route,cFX)

# A detached strip of letter edging spins past like an escaped film leader.
# The longitudinal bands are continuous and the slants connect across actual 3D geometry.
def ribbon(phase,major,width,angle,label,count=920):
    ob=Mesh()
    def pt(i,k):
        u=(i+k*.42)/count
        phi=TAU*4.73*u+phase
        r=major+.89*sin(phi*2.2)
        tw=phi*.779+angle+sin(u*36)*.88
        ctr=V((r*cos(phi),-37+u*93,r*sin(phi)+1.89))
        side=V((cos(tw)*cos(phi)-sin(tw)*sin(phi),.25*sin(tw*2),cos(tw)*sin(phi)+sin(tw)*cos(phi)))
        return ctr+width*k*side
    for i in range(count):
        for x,y,m in [(-.55,-.42,29),(-.42,.42,[22,28,3,26][(i//2)%4]),(.42,.55,24)]:
            ob.face([pt(i,x),pt(i+1,x),pt(i+1,y),pt(i,y)],m)
    r=ob.done(label,c=cFX)
    # hide edges until the return kick. Move parallel to the line through real perspective.
    for f in range(start-6,end+8,3):
        e=smooth(f,10200,10277)
        travel=1.47*(1-e)+smooth(f,10278,10414)*6.3+(f-start)*.099-36.
        pin(r,f,p=(.47*sin(f*.061+angle),travel,1.89+.37*sin(f*.023+angle)),r=(0,33*sin(.015*f+phase)+.053*(f-start),0),scale=(1+4*(1-e),1,1+4*(1-e)))
ribbon(-1,7.61,.692,1.85,'Air mail / leading edge')
ribbon(-1.165,7.72,.094,1.87,'Air mail / gold keyline')
ribbon(2.712,10.53,.344,-1.857,'Air mail / counterturn')
# Inlaid conductor lights and track ballast
u=Mesh()
for j in range(450):
    x=rng.uniform(-36.,36.)
    if abs(x)<2.8:continue
    y=rng.uniform(-257,93); z=-rng.uniform(14.6,23.1)
    for k in range(rng.randint(2,10)):
        u.box((x,y+k*.34,z),(.179,.198,.048),rng.choice([11,10,10,9,6,26]))
u.done('Road sparks',route,cCity)
# Chief unit. Start/exclusive end and a real projection for each shot.
# Keys are in the music timeline so native Blender markers line up with the same AE markers.
# x,y,z camera start/end  |  focal point start/end  |  bank degrees  |  lens   |  braking
plan=[
 (10040,'A / Ignite',      (-1.54,-1.75,1.4),(-3.66,-6.26,1.89),(-1.05,-.33,1.48),(0,.17,2.04),(-16,5),(53,29),(.64,.04)),
 (10095,'B / Shoe spark',  (1.542,8.827,.245),(1.67,.761,.291),(1.098,5.1,.43),(.9,-1.64,.714),(-12,-3),(18,16),(.3,.37)),
 (10136,'C / A city',     (-26.11,-32.4,13.3),(-25.447,-20.163,2.843),(1,7,1),(-1.24,6,3.72),(-15,12),(65,73),(.45,.14)),
 (10192,'D / Signal',     (-.189,-9.58,2.69),(.248,-8.81,1.614),(0,0,2.741),(.098,-.24,2.369),(-3,0),(73,88),(.61,.25)),
 (10220,'E / Crossing',   (12.22,-2.494,-1.148),(5.004,4.368,-1.121),(.666,6.457,1.227),(.56,.337,1.174),(3,-20),(28,18),(.37,.17)),
 (10261,'F / Catenary',    (.941,16.48,4.264),(-.504,9.92,4.789),(0,8.17,4.287),(0,6.576,4.917),(-22,12),(42,20),(.04,.22)),
 (10303,'G / Hollow rail',(-.44,-11.5,.428),(.154,-1.772,.267),(.36,0,1.386),(0,0,.891),(13,-8),(36,16),(.2,.59)),
 (10358,'H / Coupling',    (-.639,-2.12,.236),(.687,-1.528,.293),(-.2,-.618,.644),(.181,-.253,.686),(16,-8),(29,19),(.36,.36)),
 (10400,'I / Mark',         (.445,-3.813,1.443),(.045,-1.91,1.548),(0,-.246,1.532),(0,-.226,1.578),(-9,0),(71,89),(.67,.12)),
 (10442,'J / High track',   (7.968,-4.358,10.931),(1.282,-16.35,16.492),(.528,4.182,.361),(0,6.572,0),(-13,42),(20,24),(.15,.42)),
 (10483,'K / Voltage',    (-1.71,14.766,6.981),(-4.526,2.335,6.361),(0,6.747,3.789),(0,.497,2.648),(14,-21),(20,26),(.17,.35)),
 (10538,'L / Window',       (2.019,11.998,2.654),(1.891,1.361,2.217),(1.409,10.62,2.431),(1.45,.292,2.306),(6,-3),(18,24),(.13,.19)),
 (10579,'M / Ignition',     (-4.411,-8.078,2.622),(-2.126,-4.427,.691),(0,0,2.146),(0,.113,2.258),(-11,-24),(33,26),(.47,.11)),
 (10635,'N / Express',    (-6.415,-24.363,-.825),(-5.038,-2.561,1.367),(.804,3.363,1.72),(.0,.036,2.435),(3,15),(81,21),(.0,.52)),
 (10691,'O / Night arc',  (-9.16,6.043,10.115),(-8.14,17.806,4.624),(.71,10.397,1.158),(-.29,3.87,2.095),(22,-3),(27,35),(.51,.16)),
 (10746,'P / Relays',     (1.955,-1.595,3.488),(2.047,-1.248,2.992),(1.084,-.297,3.336),(1.155,-.256,3.266),(-9,8),(47,38),(.48,.12)),
 (10788,'Q / Viaduct',    (13.589,-28.319,-5.911),(17.58,-12.416,-2.52),(-.033,6.38,1.965),(-4,5.87,4.345),(-8,3),(54,57),(.4,.16)),
 (10843,'R / Speed',        (2.202,-6.929,1.939),(-.488,-6.591,1.419),(.19,.552,1.98),(0,.357,1.891),(13,-4),(26,29),(.37,.16)),
 (10898,'S / Through',      (0,-5.627,2.136),(0,-.229,2.689),(0,-.236,2.312),(0,-.18,2.76),(-6,-25),(28,19),(.1,.64))]
for i,rec in enumerate(plan):
    first,n,p0,p1,t0,t1,br,le,ex=rec
    last=plan[i+1][0] if i+1<len(plan) else end
    def anim(f,t):
        u=brake(t,*ex)
        p=mixv(p0,p1,u)
        look=mixv(t0,t1,u)
        v=sat(t)
        p.z+=.141*sin(pi*v) if i not in [1,7,8,15,18] else .013*sin(pi*v)
        p.x+=.156*sin(2*pi*v) if i in [0,4,6,9,12,17] else 0
        return p,look,mix(*br,u),mix(*le,u)
    camera(n,first,last,anim,1)
for t in [10040,10151,10261,10372,10483,10594,10704,10815]:mark(t,'BAR')
def track(f):
    out=[*CATCH,badgeFocus]
    cam=s.camera;dg=bpy.context.evaluated_depsgraph_get()
    def uv(it):
        x,y,z=project(s,it)
        if z<.05 or not (-500<x<2420 and -500<y<1580):return [x,y,z,0]
        pos=cam.matrix_world.translation;vec=it.matrix_world.translation-pos
        behind=pos.y>-.27 or abs(vec.normalized().y)<.08
        hit=s.ray_cast(dg,pos,vec.normalized(),distance=vec.length-.056)[0]
        return [x,y,z,0 if hit or behind else 1]
    return [s.camera.name[:1],*[uv(it)for it in out]]
render(s,a,track)


