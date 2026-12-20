"""The post office at the bottom of the sky · chapters 06 and 07
A vertical railway constructed inside a cylindrical post-office. Every door has
an articulated lid. The projection used to register animation drawings in AE
is measured in actual camera space. No character texture is mapped to geometry.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
from paperwork import icon,letter,postlogo
args0=args()
a=args0
start=4725;exit=6164;handover=5610
s=setup('06–07   /   Letters for nobody',start,exit,'0A0C24',False,.402)
s.render.image_settings.compression=32
s.cycles.max_bounces=1
s.cycles.glossy_bounces=1
rng=random.Random(19731111)
house()
cSteps=col('01 · Spiral bookcases');cWalls=col('02 · The wall of drawers')
cLight=col('03 · Sixteen powers');cDoors=col('04 · Mechanical lids')
cBirds=col('05 · Undelivered');cHeart=col('06 · One letter')
cSnow=col('07 · Air');cGate=col('08 · Last mailbox');cTravel=col('09 · Lift')
levels=18;rows=32;H=5.48;R=10.105
top=15.93
accents=[5665,5776,5887,5998,6108]
def level(j):return top-(.5+j)*H
for f in [4725,4946,5167,5389,5610,5832,6053]:mark(f,'Cold breath')
for i,f in enumerate(accents):mark(f,'Rejected %d'%(i+1))
# Surface variation at three scales. The large masses darken with distance.
def inlay(name,dark,light,frequency=4,oxide=.2,rough=.24,shade=True):
    m=material(name,dark);n=m.node_tree;link=n.links.new
    def node(k,x,y):
        z=n.nodes.new(k);z.location=(x,y);return z
    p=node('ShaderNodeNewGeometry',-1430,-310)
    uv=node('ShaderNodeTexCoord',-1450,255)
    tx=node('ShaderNodeTexNoise',-1190,240);tx.inputs['Scale'].default_value=frequency;tx.inputs['Detail'].default_value=5.
    tx.inputs['Roughness'].default_value=.79
    link(uv.outputs['Object'],tx.inputs[0])
    f=node('ShaderNodeMath',-1208,-312);f.operation='MULTIPLY';f.inputs[1].default_value=.65;link(tx.outputs[0],f.inputs[0])
    sun=node('ShaderNodeVectorMath',-953,-309);sun.operation='DOT_PRODUCT'
    sun.inputs[1].default_value=(.13,-.23,.32);link(p.outputs['Normal'],sun.inputs[0])
    g=node('ShaderNodeMath',-790,-68);g.operation='ADD';link(f.outputs[0],g.inputs[0]);link(sun.outputs[1],g.inputs[1])
    cr=node('ShaderNodeValToRGB',-582,203);link(g.outputs[0],cr.inputs[0])
    ramp=cr.color_ramp;ramp.elements[0].position=.028;ramp.elements[0].color=rgb(dark)
    ramp.elements[1].position=.62;ramp.elements[1].color=rgb(light)
    sh=node('ShaderNodeEmission',-248,38);link(cr.outputs[0],sh.inputs[0]);sh.inputs[1].default_value=1-oxide
    spec=node('ShaderNodeBsdfAnisotropic',-206,-154);spec.inputs['Roughness'].default_value=rough
    spec.inputs['Color'].default_value=rgb(light,oxide)
    both=node('ShaderNodeAddShader',90,8);link(sh.outputs[0],both.inputs[0]);link(spec.outputs[0],both.inputs[1])
    return output(m,both.outputs[0])
brass=inlay('Deep brass','170F2B','CE7661',14,.37,.236)
blueblack=inlay('Lacquer / violet','08061C','302359',4,.27,.235)
door=inlay('Prussian porcelain','060620','415A94',2.7,.23,.22)
verm=inlay('Sealing wax','220722','BC1945',4.4,.38,.231)
env=inlay('Moonlit paper','9174B7','FFEBE0',7,.13,.158)
pearl=paint('Jasper','FFE3B0',.84)
sunlit=paint('Bright moon','EFEBFF',2.8)
coals=paint('Embers','FF205D',1.96)
pool=paint('Sanctuary glass','C1E7FF',1.84)
hyacinth=paint('Lapis glass','5534DD',1.15)
frost=paint('Ice white','BBDAFF',.58)
oculus=paint('Velvet cavity','020114')
tunings=[shimmer('Shards of time %02d'%i,[x+i*4 for x in [4725,4836,4946,5056,5167,5278,5389,5499,5610,5665,5776,5887,5998,6108]],'9DCFFF',.51,2.21,19,57)for i in range(6)]
signals=[shimmer('Chase the fire %02d'%i,[x+i*4 for x in accents],'FF275B',.082,2.74,8,82)for i in range(8)]
softboxes(cLight)
# Large round plum-coloured cell of glass with double lancets and studs.
def rose(name,h,inside,dim):
    frame=Mesh();bulb=Mesh();petals=Mesh()
    sides=16
    for i in range(sides):
        t=TAU*i/sides
        Rz=roll(360*i/sides,'Z')
        # leaded window lancet
        def pt(u,v,z=.0):return Rz@V((u,-v,z))
        def glass(x,r,rx,ry,z,col):
            poly=[]
            for k in range(41):
                q=TAU*k/40
                poly.append(pt(x+rx*cos(q)*(.64+.35*abs(cos(q))),r+ry*sin(q),z))
            petals.face(poly[:-1],col)
            for p0,p1 in zip(poly,poly[1:]):frame.bar(p0,p1,.036,blueblack)
        glass(0,5.351,.95,3.352,-.006,tunings[i%6]if not dim else hyacinth)
        glass(0,5.56,.741,2.706,.04,16 if not dim else 11)
        glass(0,5.69,.566,2.369,.11,hyacinth)
        glass(0,5.62,.257,1.691,.121,pool if not dim else coals)
        # Tiny lozenges of antique ruby and ultramarine plus leaded ribs.
        for j in range(20):
            r=2.94+.277*j
            a0=(r-5.58)/2.859
            w=.185+.658*sqrt(sat(1.-a0*a0))
            frame.bar(pt(-w,r,.143),pt(w,r+(j%3-1)*.15,.143),.012,27)
            for sign in (-1,1):
                q=.633*w*sign
                petals.face([pt(q,r-.129,.15),pt(q+.059,r,.15),pt(q,r+.129,.15),pt(q-.059,r,.15)],
                        [pearl,9,5,12,10,8,10,9][(j+i)%8] if not dim else [25,19,17,17][j%4])
        for j in range(8):
            rr=4.125+j*.519
            for sg in (-1,1):
                frame.bar(pt(1.163*sg,rr,.287),pt(1.69*sg,rr+1.09,.287),.016,27)
        for sign in (-1,1):
            p=pt(1.123*sign,8.31,.25)
            bulb.ring(p,X,Y,.308,.347,brass,20,solid=.047)
            bulb.ring(p,X,Y,.016,.303,19 if not dim else 8,20)
        frame.bar(pt(.565,2.711,.19),pt(1.77,9.145,.19),.073,brass,.075)
        frame.bar(pt(.312,2.555,.19),pt(1.059,9.474,.19),.031,22)
        bulb.cylinder(pt(0,2.536,.14),pt(0,2.536,.22),.151,pearl,12,.021)
    for r,w,hue in [(1.737,.13,brass),(1.945,.015,20),(2.17,.177,27),(2.41,.052,pearl),(2.76,.031,brass),(8.92,.29,brass),(9.17,.036,3),(9.28,.087,20),(9.47,.056,29),(9.83,.347,blueblack)]:
        floorBand(frame,.108,r,w,hue,.18,blueblack,192)
    for i in range(192):
        t=TAU*i/192
        bulb.box(at(t,9.46,.19),(.137,.943 if i%8==0 else .35,.048),27,roll(360*i/192,'Z'))
    bulb.ring((0,0,-.45),X,Y,0,11.87,11 if not dim else 1,144)
    bulb.ring((0,0,-.02),X,Y,0,2.46,sunlit if not dim else oculus,144)
    bulb.ring((0,0,.15),X,Y,.43,.48,pearl if not dim else 8)
    parent=put(obj(name,c=cLight),(0,0,h),(180 if inside else 0,0,0))
    petals.done('Sixteen cobalt lights',parent,cLight)
    frame.done('Leading',parent,cLight);bulb.done('Gilt',parent,cLight)
    for k in range(8):
        pin(parent,start+k*217,r=(180 if inside else 0,0,-13*k))
rose('Stationary sun',top+.38,True,False)
rose('Eclipse',top-levels*H,False,True)
# Slots have visible walls inside the aperture. Lock, handle, studs and raised lip face inward.
def cabinet(kind):
    d=Mesh();match=kind==7;skin=verm if match else (blueblack if kind%2 else door)
    h=.983;b=.934
    d.box((0,.13,0),(b*2,.39,h*2),skin)
    for sg in [-1,1]:
        d.box((sg*.93,-.073,0),(.064,.11,1.98),27)
        d.box((sg*.873,-.08,0),(.017,.051,1.813),brass if kind%3==0 else 23)
        d.box((0,-.09,sg*.901),(1.753,.064,.016),brass if kind%3==0 else 23)
        d.box((0,-.081,sg*.976),(1.875,.07,.098),27)
        for v in [-.815,.819]:
            d.cylinder((sg*.795,-.095,v),(sg*.795,-.137,v),.0367,brass,8,.026,pearl)
    d.box((0,-.167,.042),(1.57,.241,.417),brass)
    d.box((0,-.291,.039),(1.425,.031,.295),oculus)
    d.box((0,-.319,-.077),(1.467,.032,.031),29)
    # Tiny illuminated window and a locked keyhole with a wing.
    d.box((-.214,-.161,-.536),(.823,.089,.257),brass)
    d.box((-.214,-.214,-.536),(.75,.018,.192),oculus if match else tunings[kind%6] if kind%3 else 23)
    for i in range(0 if match else 6):
        g=-.54+i*.102
        d.box((g,-.232,-.541),(.042 if (kind+3*i)%5<2 else .018,.016,.113+.023*((i*3+kind)%3)),27)
    for j in [-1,1]:
        d.box((j*.619,-.128,.52),(.246,.046,.076),pearl if kind==2 else brass)
    d.cylinder((.512,-.098,-.506),(.512,-.24,-.506),.192,33,20,.142)
    d.cylinder((.512,-.248,-.501),(.512,-.26,-.501),.068,2,12)
    d.box((.512,-.267,-.55),(.047,.014,.119),2)
    postlogo(d,0,-.139,.612,.281,3 if match else (pearl if kind%4==0 else 23))
    return d.data('Post office %02d'%kind)
def lid(ii):
    b=Mesh()
    b.box((0,0,-.153),(1.542,.048,.329),brass if ii<4 else 23)
    b.box((0,-.035,-.163),(1.393,.038,.196),door if ii<4 else blueblack)
    b.box((0,-.061,-.226),(.705,.02,.029),signals[ii%8])
    b.cylinder((-.832,0,0),(.832,0,0),.044,33,10)
    for sign in (-1,1):
        b.cylinder((.65*sign,-.082,-.105),(.65*sign,-.053,-.105),.034,pearl,8)
    return b.data('Latch %02d'%ii)
cabs=[cabinet(i)for i in range(8)];lids=[lid(i)for i in range(8)]
# Gallery, ribs, keys and cathedral arches
iron=Mesh();alcove=Mesh()
for r,w,z,mat,d,edge in [
    (9.83,.93,2.355,20,.35,blueblack),(9.586,.48,2.41,brass,.087,33),(8.92,2.693,2.63,blueblack,.247,27),
    (7.57,.227,2.674,brass,.125,brass),(7.554,.249,2.554,27,.084,23),
    (7.68,.022,2.707,11,.029,9),(7.743,.031,2.707,brass,.091,11),
    (9.698,.62,-2.198,20,.126,blueblack),(9.704,.447,.012,27,.158,brass),
    (7.65,.112,3.843,brass,.096,33),(7.66,.066,3.168,door,.035,23),
    (7.676,.057,3.592,27,.045,23)]:
    floorBand(iron,z,r,w,mat,d,edge,160)
turn(iron,[(10.47,-2.75,blueblack),(10.47,2.764)],blueblack,96)
for r,w,m in [(7.997,.036,23),(8.173,.071,27),(8.259,.016,pearl),(8.763,.015,11),(9.317,.062,27),(9.5,.033,brass),(9.83,.087,27)]:
    floorBand(iron,2.666,r,w,m,.016,23,160)
for j in range(128):
    t=TAU*j/128;rz=roll(360*j/128,'Z')
    iron.box(at(t,8.711,2.649),(.046,1.99,.019),27,rz)
    iron.box(at(t,8.087,2.671),(.089 if j%4==0 else .042,.656 if j%4==0 else .211,.034),brass,rz)
    if j%4==0:
        for sg in (-1,1):
            iron.bar(at(t,8.386,2.681),at(t,8.928,2.681,.171*sg),.022,brass)
            iron.bar(at(t,8.928,2.681,.171*sg),at(t,9.256,2.681),.026,brass)
        iron.cylinder(at(t,8.864,2.672),at(t,8.864,2.696),.059,23,8)
for i in range(rows):
    t=TAU*(i+.5)/rows;rz=roll(360*(i+.5)/rows,'Z')
    for w,r1,z,l,mtl in [(.191,9.708,0,4.468,door),(.097,9.564,0,4.486,27),(.023,9.45,.0,3.775,33 if i%4==0 else brass),(.487,9.624,1.985,.104,brass),(.403,9.611,-1.99,.155,27)]:
        alcove.box(at(t,r1,z),(w,.175,l),mtl,rz)
    for sign in (-1,1):
        alcove.bar(at(t,9.532,1.521),at(t,9.532,2.187,.621*sign),.072,brass)
        alcove.bar(at(t,7.646,2.831),at(t,7.648,3.573,.681*sign),.029,27)
        alcove.bar(at(t,7.646,3.577),at(t,7.648,2.824,.681*sign),.023,27)
    alcove.cylinder(at(t,7.664,2.698),at(t,7.664,3.88),.048,27,8)
    orb(alcove,at(t,7.664,3.864),.092,33,1.12,3,7)
    if i%4==0:
        for j in range(3):
            rr=8.185+j*.128
            alcove.cylinder(at(t,rr,-2.824),at(t,rr,2.534),.053 if j!=1 else .092,brass if j==1 else 20,8)
            alcove.cylinder(at(t,rr,2.057),at(t,rr,2.456),.086,27,8,.23)
        # Under-gallery corbel and tube light
        alcove.bar(at(t,7.572,2.438),at(t,8.518,1.38),.167,27)
        for e in (-1,1):
            alcove.bar(at(t,7.64,2.284,e*.512),at(t,8.275,1.445),.073,brass)
wme=iron.data('Balcony moulding');cel=alcove.data('Ribbed supports')
# The office for unclaimed letters is never occupied. The shutters are coordinated
# in a travelling wave. Each floor is a collection instance in spirit but can open by itself.
irisOb=[]
branch=12;special=11;doorTheta=TAU*special/rows
zslot=level(branch)+1.06
for j in range(levels):
    z0=level(j)
    put(obj('Balcony %d'%j,wme,None,cWalls),(0,0,z0))
    put(obj('Ribs %d'%j,cel,None,cSteps),(0,0,z0))
    led=Mesh()
    for i in range(rows):
        t=TAU*i/rows;Rz=roll(360*i/rows,'Z')
        for dz in (-1.06,1.06):
            tg=(i==special and j==branch and dz>0)
            spotlight=(i==15 and j==10 and dz>0)
            ix=7 if tg else rng.randrange(7)
            gate=cGate if tg else cWalls
            n=(j*rows+i)*2+(1 if dz>0 else 0)
            main=put(obj('Box %04d'%n,cabs[ix],None,gate),at(t,R,z0+dz),(0,0,180+360*i/rows))
            lid0=put(obj('Lock %04d'%n,lids[ix],main,cDoors),(0,-.324,.218))
            if tg:finalGate=main
            # At most three mechanical beats affect one mechanism
            if 6<=j<=14 or tg:
                base=int(round((9-j)*1.67));idx=(i+3*j)%8
                for nb,bang in enumerate(accents):
                    if not (tg or spotlight) and (nb+j+i+int(dz))%3==2:continue
                    time0=bang+(0 if (tg or spotlight) else base+idx*2)
                    k=-103 if (tg or spotlight) else -67-3.536*idx
                    for ad,rx in [(-48,0),(-18,k*.863),(-5,k),(0,0),(3,k*.11),(8,0)]:pin(lid0,time0+ad,r=(rx,0,0))
            elif rng.random()<.087:put(lid0,r=(-64,0,0))
        p=at(t,8.99,2.174)
        if (i+j)%3==0:
            led.box(p,(1.572,.162,.091),blueblack,Rz)
            led.box(p-Z*.062,(1.51,.128,.056),tunings[(i+j)%6],Rz)
        if i%4==1:
            for rr,zz,sz,colr in [(7.539,3.124,.072,brass),(7.445,3.119,.052,signals[(i//4+j)%8])]:
                led.box(at(t,rr,zz),(.729,sz,.079),colr,Rz)
        if i%8==0:
            for sgn in (-1,1):
                p0=at(t,7.523,2.324,.784*sgn)
                led.cylinder(p0,p0-Z*1.235,.013,27,6)
                p1=p0-Z*1.209
                led.cylinder(p1+Z*.088,p1-Z*.023,.03,29,8,.139)
                led.cylinder(p1-Z*.034,p1-Z*.433,.086,tunings[j%6],9,.041)
                led.cylinder(p1-Z*.432,p1-Z*.519,.084,brass,8,.027)
            for d0 in (-1,1):
                p1=at(t+pi/32,7.76,1.54)
                led.box(p1,(.27,.155,.78),door,Rz)
    put(led.done('Transit lamp %d'%j,None,cLight),(0,0,z0))
# Four suspended chains of small crystalline flakes in the centre of the well
for i in range(4):
    wind=Mesh()
    for j in range(640):
        t=rng.uniform(0,TAU);r=rng.uniform(.825,7.483)
        p=at(t,r,rng.uniform(-78,14))
        w=rng.uniform(.003,.019)
        m=roll(j*76.56,'Z')@roll(54*cos(j*1.387),'X')
        if j%11==2:
            sparkle(wind,p,w*1.84,rng.choice([5,6,7,10]),.11,1.77,4,m,.002)
        else:
            u=w*(m@X);v=w*2.31*(m@Z);wind.face([p-u,p+v,p+u,p-v],rng.choice([10,11,8,11,9,23,9,5]))
    o=wind.done('Frost, suspended %d'%i,None,cSnow)
    for f in range(start-1,exit+24,20):
        t=(f-start)/60
        pin(o,f,p=(.07*sin(t+i),.058*cos(t+i),2.341*sin(t*.43+i)),r=(0,0,5*t*(i+1)))
# Vertical guide cables and a barber-pole spiral of warning points
ropes=Mesh()
for i in range(12):
    t=i*TAU/12+.175;r=6.934+.24*(i%2)
    for w in (-.093,.093):ropes.cylinder(at(t,r,top,w),at(t,r,-79,w),.024,27,7)
    for j in range(42):
        z=14.643-2.12*j
        ropes.cylinder(at(t,r,z,.093),at(t,r,z+.132,.093),.045,brass,8)
        ropes.box(at(t,r,z),(.298,.091,.054),27,roll(math.degrees(t),'Z'))
        if (j+i)%4==0:
            ropes.box(at(t,r-.074,z),(.157,.039,.043),signals[(2*i+j)%8],roll(math.degrees(t),'Z'))
ropes.done('Lifts • no ground floor',None,cTravel)
# Rising paper returning in a helicoid. Distributed in four independently orbiting flocks.
mailMe=icon().data('Lost mail')
for slot,mat in enumerate(mailMe.materials):
    if mat==lib(22):mailMe.materials[slot]=env
for strand in range(4):
    count=88 if strand<2 else 65
    par=obj('Gale / '+str(strand),c=cBirds)
    for j in range(count):
        phase=j/count
        t=(TAU*phase*(4.111-strand*.153)+strand*1.77+rng.uniform(-.304,.304))
        rr=rng.uniform(3.99,6.787) if strand<2 else rng.uniform(2.508,6.21)
        z=10.-82*phase+rng.uniform(-.308,.308)
        if strand>1:z-=15
        u=.035+.124*(rng.random()**1.29)
        if strand==0:u*=1.53
        g=put(obj('Reject %d.%d'%(strand,j),mailMe,par,cBirds),at(t,rr,z),scale=u)
        pitch=rng.uniform(-80,30);bank=rng.uniform(-40,28);spin=rng.uniform(0,360)
        v=rng.uniform(11,55)
        for k in range(14):
            f=start-10+k*115
            pin(g,f,r=(pitch+v*k+11*sin(k*2.175),bank+27*cos(k*2.481+j)+10*k,spin+17*k))
    for f in range(start-8,exit+12,8):
        t=(f-start)/60;beat=island(f,accents,7)
        pin(par,f,p=(.55*sin(t*.353+strand),.152*cos(t*.57),.146*t+2.824*sin(t*.32+strand)+.376*beat),r=(1.281*sin(t*.49),1.158*cos(t*.371),-(8+strand*1.591)*t+6*strand))
# Blade particles crisscross the camera. Their material ID is also part of the depth pass.
def falling(f):
    t=(f-start)/60
    return V((.31*sin(.616*t),.396*cos(.77*t),10.54-.0521*(f-start)-.0000217*(f-start)**2+.303*cos(t*1.072)))
rider=obj('Girl   /   pencil registration',c=cTravel)
for f in range(start-2,exit+4,2):
    pin(rider,f,p=falling(f))
# One address stamped on the last doorway. Printed outside the moving lid.
put(text3('No delivery','00:00',pearl,.211,depth=.001,par=finalGate,c=cGate),(-.215,-.266,-.538),(90,0,0))
# The bends in the optical track change the perceived weight of the moving character.
def optic(f,shot):
    v=falling(f)
    if shot=='A':
        t=stretch(f,4725,4946);u=brake(t,.188,.134)
        bank=-11+94*u
        r=.114+5.697*smooth(u,.27,1.18)
        z=-3.64-4.855*sin(pi*u)+1.872*u
        p=v+at(.165+u*1.756,r,z);tar=v+V((-.059,.041,0))+Z*.19*sin(u*TAU)
        return p,tar,bank,32-13.97*smooth(u,.0,.82)
    if shot=='B':
        t=stretch(f,4946,5057);u=brake(t,.277,.347)
        p=v+at(2.31+.774*u,3.713+.546*sin(t*3.131),.756-2.194*u)
        tar=v+Z*(.42+.096*u)+tangent(2.31+.774*u)*(.366-.537*u)
        return p,tar,-33+46*u,62-21*u
    if shot=='C':
        t=stretch(f,5057,5333);u=brake(t,.41,.187)
        # Long single lateral axis at the release. Return to the vertical as the focus leaves.
        g=smooth(f,5136,5317)
        theta=3.19+.92*u+g*.93
        p=v+at(theta,3.56+.638*cos(u*TAU)+1.61*g,-.31+1.06*sin(t*TAU)+5.945*g)
        tar=v+Z*(.171-.17*sin(pi*u)+.504*g)-tangent(theta)*(.21+.82*g)
        return p,tar,13-23*cos(u*5.476)+47*g,30.5-6.319*u+5.2*sin(u*4.923)
    if shot=='D':
        t=stretch(f,5333,5499);u=brake(t,.117,.081)
        p=v+at(5.244+.936*u,3.0-2.911*u,6.93+2.305*u)
        tar=v+Z*(4.552-6.92*u)
        return p,tar,35+113*u,24.21-10.16*u
    return None
def eyeAxes(result):
    p,tar,bank,lens=result
    q=(V(tar)-V(p)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),rad(bank))
    return (V(p),q@X,q@Y,q@(-Z),lens)
def pointXY(f,shot,x,y,d=None):
    P,U,W,D,lens=eyeAxes(optic(f,shot))
    depth=(falling(f)-P).dot(D) if d is None else d
    k=depth*36/(lens*1920)
    return P+D*depth+U*(x-960)*k+W*(540-y)*k
heart,crease,paper=letter('One return',cHeart,detail=True,seal=True)
heart.rotation_mode='QUATERNION'
for part in (paper,crease):
    for k,mat in enumerate(part.data.materials):
        if mat==lib(22):part.data.materials[k]=env
def through(f):
    if f<5166.5:return V((0,0,69))
    if f<5332.5:
        v=falling(f);p,x,y,d,l=eyeAxes(optic(f,'C'))
        t=norm(f,5167,5333)
        u=smooth(f,5167,5221);n=smooth(f,5221,5333);pull=smooth(f,5181,5333)
        dx=-.718-.338*fade(norm(f,5167,5201),1.6)+.844*n
        dy=.366+.593*fade(norm(f,5167,5202),1.81)+.317*u-.202*n
        z0=(v-p).dot(d)
        w=v+x*dx+y*dy
        ray=pointXY(f,'C',.5*1920+62-307*sin(pi*t),.5*1080-164+66*math.sin(t*TAU),z0*(1-.951*pull))
        return mixv(w,ray,pull)
    t=norm(f,5333,5610)
    angle=2.046+TAU*t
    if f<=5610:
        d=smooth(f,5356,5583);z=-23.33-15.744*t-.44*sin(t*9.055)
        return at(angle,.37+4.24*d,z)
    v=norm(f,5610,6053)
    st=norm(f,6053,6108)
    out=norm(f,6108,6164)
    angle=2.046+1.106*sin(v*TAU)+.226*sin(4*v*TAU)+(doorTheta-2.046)*v
    r=4.61+1.322*sin(pi*v)+2.55*v+2.348*(.43*st+.57*ss(st))-4.153*(.763*fade(out,1.944)+.237*out)
    z=mix(through(5610).z,zslot+.047,v)+.429*sin(pi*v*5)+.073*sin(st*TAU)+.134*sin(pi*out)
    return at(angle,r,z,-.205*sin(out*4))
def flat(p,u=0,v=0,w=0):
    origin,target,bank,lens=p
    q=(V(target)-V(origin)).to_track_quat('-Z','Y') @ Quaternion((0,0,1),rad(bank))
    return q@Quaternion(X,rad(-90+u))@Quaternion(Y,rad(v))@Quaternion(Z,rad(w))
def fate(f):
    if f<5333:
        t=norm(f,5167,5333)
        return flat(optic(f,'C'),-21*(1-t)+52*sin(TAU*t),9-201*t+13*sin(TAU*t),-18*(1-t)+77*sin(TAU*t))
    if f<=5610:
        t=norm(f,5333,5610)
        return Quaternion(Z,rad(76+472*t))@Quaternion(X,rad(-76-181*t))@Quaternion(Y,rad(29+101*t))
    u=norm(f,5610,6053)
    t=norm(f,6053,6108)
    n=norm(f,6108,6164)
    Q=Quaternion(Z,doorTheta+pi)@Quaternion(X,rad(-90+7*sin(10*u)*(1-u)+34*math.pow(n,2)))@Quaternion(Y,rad(-5*(1-t)*u+362*n))
    main=Quaternion(Z,rad(188+501*u))@Quaternion(X,rad(-257+211*u+11*sin(20*u)))@Quaternion(Y,rad(130+334*u))
    return main.slerp(Q,smooth(f,5986,6053))
prev=None
for f in range(5167,6166):
    q=fate(f)
    if prev and prev.dot(q)<0:q.negate()
    prev=q.copy()
    heart.rotation_quaternion=q
    heart.keyframe_insert(data_path='rotation_quaternion',frame=f)
    sz=.066+.169*smooth(f,5201,5333)+.038*smooth(f,5499,5610)+.023*smooth(f,6048,6108)
    pin(heart,f,p=through(f),scale=sz)
pin(heart,5166,p=(0,0,69),scale=0)
# A split pass hides the one-frame pop at the moment the drawing becomes real paper.
for p in (crease,paper):
    p.hide_render=True;p.keyframe_insert('hide_render',frame=5166)
    p.hide_render=False;p.keyframe_insert('hide_render',frame=5167)
pin(heart,5332.99,p=through(5332.4))
pin(heart,5166.9375,p=through(5167),scale=.066)
def frameCam(f,shot):
    known=optic(f,shot)
    if known:return known
    v=through(f);gt=at(doorTheta,R-.31,zslot+.066)
    if shot=='E':
        t=stretch(f,5499,5610);u=brake(t,.21,.249)
        p=v+at(math.atan2(v.x,-v.y)+2.765+.641*u,3.88-2.935*u,1.32-2.245*u)
        return p,v+tangent(3.8)*(.319-.36*u),43-91*u,28-3*u
    if shot=='F':
        t=stretch(f,5610,5645);u=brake(t,.39,.221)
        p=v+at(3.9+2.414*u,1.611+2.158*u,1.02-1.36*u)
        return p,v+Z*.026,31-68*u,26-11*u
    if shot=='G':
        t=stretch(f,5645,5720);u=brake(t,.71,.133)
        tv=TAU*15/rows
        target=at(tv,R-.169,level(10)+1.135)
        p=at(tv,8.035+.215*u,level(10)+.923+.521*u,-.666+1.411*u)
        return p,target,27-51*u,26+9*u
    if shot=='H':
        t=stretch(f,5720,5776);u=brake(t,.36,.33)
        p=at(.79+u,3.57-3.41*u,v.z+.581-1.626*u)
        return p,v+Z*.189,-17-113*u,17.21+15*u
    if shot=='I':
        t=stretch(f,5776,5832);u=brake(t,.37,.117)
        p=V((.316,-.038,-35.428-11.135*u))
        return p,V((.183,-.017,-74)),117+119*u,17.33-4.854*u
    if shot=='J':
        t=stretch(f,5832,5887);u=brake(t,.354,.281)
        p=v+at(5.27-.653*u,2.687-.943*u,-.929+2.657*u)
        return p,v,-17+51*u,19.54+17*u
    if shot=='K':
        t=stretch(f,5887,5942);u=brake(t,.319,.211)
        tv=TAU*(4.68+3.453*u)/rows
        p=at(tv,6.907,level(11)-.408-1.01*u)
        return p,at(tv+.154,R,level(11)-.424-.682*u),-28+47*u,28-12*u
    if shot=='L':
        t=stretch(f,5942,5998);u=brake(t,.18,.475)
        p=at(3.419-2.134*u,2.468-.43*u,v.z+2.853*cos(t*pi))
        return p,v+Z*.185,81-116*u,28-9*u
    if shot=='M':
        t=stretch(f,5998,6053);u=brake(t,.473,.326)
        p=at(doorTheta,.349+5.84*u,zslot-2.762+2.151*u,-.19+1.591*sin(u*pi))
        return p,mixv(gt,v,min(.55,(1.-u)**4*1.1)),-19+21*u,19.9-3.27*u
    if shot=='N':
        t=stretch(f,6053,6108);u=brake(t,.5,.232)
        p=at(doorTheta,8.533+.182*u,zslot+.566-.324*u,1.483-1.106*u)
        return p,gt+Z*.015,18-26*u,23.16+3.713*u
    t=stretch(f,6108,6164);u=brake(t,.268,.126)
    p=at(doorTheta,6.991-1.87*u,zslot-.38+.516*u,-.714+.914*u)
    return p,v+Z*.031,-12+19*u,34-15*u
shots=[(4725,'Beneath the sun'),(4946,'The address'),(5057,'All at once'),
       (5333,'The well'),(5499,'A letter falls'),(5610,'Undeliverable'),
       (5645,'Shutter'),(5720,'Hanging'),(5776,'Spiral'),(5832,'Ink'),
       (5887,'Six rows of keyholes'),(5942,'A door'),(5998,'Zero'),(6053,'Lock'),(6108,'Refusal')]
for j,(b,nm) in enumerate(shots):
    stop=shots[j+1][0] if j+1<len(shots) else exit
    sy=chr(65+j)
    cam=camera(sy+' | '+nm,b,stop,lambda f,t:frameCam(f,sy),1)
    if sy in ('C','D','F','G','N','O'):
        # Narrow the shutter at the editorial boundary by projecting the endpoint.
        cam.data.clip_start=.018
def film(f):
    P=s.camera.data.lens*(1920./36.)
    rect=[project(s,heart,(x,-.089,z))for z in (.982,-.982)for x in (-1.8,1.8)]
    focus=project(s,rider)
    return [s.camera.name[0],focus,[P,0,0],project(s,heart),*rect,project(s,finalGate,(0,-.324,.108))]
def selectID(m,name,green,blue):
    depth=material(name,'000000')
    tree=depth.node_tree;lnk=tree.links.new
    sense=tree.nodes.new('ShaderNodeCameraData');sense.location=(-610,0)
    less=tree.nodes.new('ShaderNodeMath');less.operation='LESS_THAN';less.location=(-390,0)
    lnk(sense.outputs['View Z Depth'],less.inputs[0])
    for f in range(start-1,5504):
        j='A' if f<4946 else 'B' if f<5057 else 'C' if f<5333 else 'D' if f<5499 else 'E'
        p,x,y,d,l=eyeAxes(frameCam(f,j))
        less.inputs[1].default_value=max(0.,(falling(f)-p).dot(d)) if f<5499 else 0.
        less.inputs[1].keyframe_insert('default_value',frame=f)
    mux=tree.nodes.new('ShaderNodeCombineXYZ');mux.location=(-110,0)
    lnk(less.outputs[0],mux.inputs[0]);mux.inputs[1].default_value=green;mux.inputs[2].default_value=blue
    ink=tree.nodes.new('ShaderNodeEmission');ink.location=(190,0)
    lnk(mux.outputs[0],ink.inputs[0]);return output(depth,ink.outputs[0])
def distanceMist(m,last=.91,tone='130F32'):
    nt=m.node_tree
    so=next(v for v in nt.nodes if v.type=='OUTPUT_MATERIAL')
    if not so.inputs[0].links:return
    c=nt.nodes.new('ShaderNodeCameraData');c.location=(-120,561)
    r=nt.nodes.new('ShaderNodeMapRange');r.location=(127,550)
    r.inputs[1].default_value=3.45;r.inputs[2].default_value=36
    r.inputs[3].default_value=.022;r.inputs[4].default_value=last
    r.clamp=True
    nt.links.new(c.outputs['View Distance'],r.inputs[0])
    original=so.inputs[0].links[0].from_socket
    mask=nt.nodes.new('ShaderNodeEmission');mask.location=(414,356)
    mask.inputs[0].default_value=rgb(tone)
    k=nt.nodes.new('ShaderNodeMixShader');k.location=(723,143)
    nt.links.new(r.outputs[0],k.inputs[0]);nt.links.new(original,k.inputs[1]);nt.links.new(mask.outputs[0],k.inputs[2])
    so.location=(940,183)
    nt.links.new(k.outputs[0],so.inputs[0])
if a.mode!='Plates':
    for m in (brass,blueblack,door,verm,env,lib(23),lib(20),lib(22),lib(33),lib(29),lib(27),pearl):
        distanceMist(m,.966,'0F0925')
    for m in tunings+[lib(16),lib(9),lib(5),hyacinth,coals,sunlit]:
        distanceMist(m,.64,'1E104B')
if a.mode=='Plates':
    # The red channel is the holdout, a live depth comparison (no fake painted mask).
    # Green tracks the one letter, blue distinguishes the other unclaimed mail.
    colors=[selectID(None,'ID / '+n,g,b)for n,g,b in [('Wall',0,0),('Wing',1,0),('Lost',0,1)]]
    memo=set()
    for o in list(s.objects):
        if o.type not in ('MESH','FONT') or o.data in memo:continue
        memo.add(o.data)
        index=1 if o in (crease,paper)else 2 if o.users_collection[0] in (cBirds,cSnow) else 0
        o.data.materials.clear();o.data.materials.append(colors[index])
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0,0,0,1)
    s.cycles.max_bounces=0
render(s,a,film)



