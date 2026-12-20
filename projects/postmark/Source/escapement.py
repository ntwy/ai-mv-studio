"""Postmark | 13. The letter is sorted in a rotating escapement.
The six band rotors, small gear trains and shutters are independent scene actions.
"""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from paperwork import *
a=args(); start,end=10926,11814
s=setup('13 | Dead letter office',start,end,'0A0926',blur=.287)
house();rng=random.Random(41817)
cDial=col('01 | Limbs and rims'); cSmall=col('02 | Escapements')
cWords=col('03 | Typeset on the dial'); cPlane=col('04 | Envelopes')
cWings=col('05 | Iris'); cStars=col('06 | Hanging crystals');cSpace=col('07 | Reflections')
def leg(m,ctr,r0,r1,depth,th,mat,n=176,side=30,t0=0,t1=TAU):
    m.ring(ctr,X,Z,r0,r1,mat,n,t0,t1,depth,side)
def band(m,r,width,y,mat,deep=.02,side=31,n=184):
    leg(m,(0,y,0),r-width*.5,r+width*.5,deep,0,mat,n,side)
def tooth(m,r,w,h,d,y,t,mat):
    m.box((r*sin(t),y,r*cos(t)),(w,d,h),mat,roll(math.degrees(t)))
def stud(m,r,y,t,s,mat,inside=20):
    x=r*sin(t);z=r*cos(t)
    m.cylinder((x,y+.063,z),(x,y-.014,z),s,mat,12,s*.81,mat)
    if inside is not None:m.cylinder((x,y-.017,z),(x,y-.029,z),s*.41,inside,7)
def quality():
    for h,k,m in [('Mirrored silver','C6D7FF','444B92'),('Midnight silver','8D91C8','232449'),('Nickel gold','D8B787','523959'),('Rose silver','FD6E92','772745')]:
        alloy(h,k,m,.063,.107)
    for h,kex,amp in [('Mirror light','B3EEFF',1.47),('Rose light','D62960',1.72),('Chrome sun','FFF9E8',1.55),('Tangerine','FF9B60',1.24)]:
        paint(h,kex,amp)
quality()
def enamel(m,lo,mid,hi):
    cr=next(n for n in lib(m).node_tree.nodes if n.type=='VALTORGB').color_ramp
    for q,c in zip(cr.elements,[lo,mid,hi]):q.color=rgb(c)
enamel(22,'352352','9F8CA9','EBDDC8')
enamel(24,'161335','4C5289','8A93C1')
paint('Ice cream','434884')
litho('Paper white','5D4881','DBC8DB','FFF4DE','FFFCEC',key=(-.19,-.31,.913))
for n,t,v,e,size in [('First light',(-11,-17,9),'B1E0FF',832,11),('Sparks',(7,-5,13),'FFBCC8',1731,6.8),('Ruby',(-9,8,-5),'FF726B',2341,9.9),('Cool',(1,19,17),'CAE6FF',2738,7.7),('Bone',(11,-3,-9),'FFEAAF',1390,6.8)]:
    sun(n,t,(0,0,0),v,e*.62,'AREA',size)
# A physically lit mirror studio. Cards are only visible to reflected rays.
m=Mesh()
for j in range(35):
    t=TAU*j/35
    p=V((cos(t)*34,sin(t)*34,rng.uniform(-21,21)))
    u=V((-sin(t),cos(t),.15*rng.random()))
    z=Z*rng.uniform(5,41);w=u*rng.uniform(.8,4.5)
    m.face((p-z-w,p-z+w,p+z+w,p+z-w),rng.choice([43,39,40,41,42,21,1,2,2]))
for sg in (-1,1):
    for j in range(11):
        m.box(((j-5)*4,-5,sg*32),(2.311,54,.01),[39,40,41,42,2,2][j%6])
studio=m.done('Unseen reflector cards',c=cSpace);studio.visible_camera=False;studio.visible_shadow=False
# A moonlit hollow and annular glints
def stars():
    b=Mesh();rng=random.Random(30)
    for j in range(2923):
        v=V([rng.random()-.5,rng.random()-.5,rng.random()-.5]).normalized()
        p=v*rng.uniform(29,62);u=v.orthogonal().normalized();w=v.cross(u)
        d=rng.random()
        r=.006+.104*d**7
        b.face([p+u*r,p+w*r,p-u*r,p-w*r],rng.choice([9,11,10,11,3,6,5]))
    return b.done('Ice motes',c=cStars)
mot=stars();pin(mot,start,r=(0,0,0));pin(mot,end,r=(18,100,-11))
accents=[10926,10981,11092,11203,11313,11424,11535,11646,11687,11729,11757]
def tempo(f):
    # Time in revolutions. A tooth advances on every striking pin.
    return (min(11757.,f)-start)/886+sum(.052*fade(norm(f,k-1,k+15),3) for k in accents)+.23*smooth(f,11730,11755)
def gear(r,n,spokes=7,th=.13,sec=35,rim=37,inner=24):
    m=Mesh()
    for x,w,h,y,col1 in [(.865,.15,th,0,sec),(.925,.035,th+.03,-.012,rim),(.794,.03,th,-.01,31),(.266,.138,th,0,sec),(.184,.037,th,-.021,rim),(.108,.046,th,-.022,inner)]:
        band(m,x*r,w*r,y,col1,h,36,max(48,n*2))
    for i in range(n):
        t=TAU*i/n
        tooth(m,.96*r,2.79*r/n,.145*r,th-.021,th*.51,t,sec)
        if i%6==0:stud(m,.862*r,-.026,t,.031*r,rim,1)
    for i in range(spokes):
        t=TAU*i/spokes
        tooth(m,.554*r,.134*r,.569*r,th*.77,.067,t,sec)
        tooth(m,.568*r,.057*r,.411*r,.009,-.002,t,rim)
    m.cylinder((0,.33,0),(0,-.114,0),r*.086,31,18,r*.123,rim)
    return m
def machineroot():
    core=obj('Core / escapement',c=cDial)
    m=Mesh()
    for radius,w,d,y,mat in [(5.92,.388,.62,0,35),(5.46,.19,.443,-.213,31),(5.773,.076,.351,-.192,37),(5.823,.026,.126,-.275,39),(5.35,.042,.052,-.287,29),(4.124,.317,.323,0,36),(4.261,.038,.219,-.1,6),(3.96,.052,.319,-.135,35),(3.871,.022,.063,-.158,5)]:
        band(m,radius,w,y,mat,d)
    for i in range(144):
        t=TAU*i/144
        tooth(m,5.96,.046,.423,.168,-.082,t,29 if i%6==0 else 31)
        if i%6==0:
            tooth(m,5.675,.168,.291,.1,-.184,t,35)
            stud(m,5.654,-.326,t,.066,37,1)
        if i%12==0:
            tooth(m,4.56,.214,1.86,.222,.26,t,31)
            for j in range(7):
                tooth(m,4.321+.138*j,.163,.044,.088,.113,t,10 if j%2 else 35)
    face=m.done('Clock plate',core,cDial)
    arc=Mesh()
    # Calendar strip with apertures
    for i in range(12):
        t=TAU*i/12
        leg(arc,(0,.15,0),4.364,5.305,.183,0,22 if i%2 else 24,17,31,t+.034,t+TAU/12-.034)
        leg(arc,(0,.123,0),5.185,5.222,.012,0,27,18,31,t+.063,t+TAU/12-.063)
        leg(arc,(0,.122,0),4.452,4.489,.012,0,17,18,31,t+.063,t+TAU/12-.063)
    dial=arc.done('Perforated dial',core,cDial)
    for i,c in enumerate(['一','二','三','四','五','六','七','八','九','十','十一','十二']):
        t=(i+1)*2*pi/12-pi/12
        obj1=text3('Clock | '+c,c,17 if i%3==2 else 20,.746,.015,par=dial,c=cWords)
        obj1.rotation_mode='QUATERNION'
        obj1.rotation_quaternion=(roll(math.degrees(t))@roll(90,'X')).to_quaternion()
        obj1.location=(4.82*sin(t),.072,4.82*cos(t))
    for f in range(start-1,end+3,3):
        p=tempo(f)
        pin(core,f,r=(14*sin(p*TAU-.2),50*p,19*cos(p*TAU+.4)))
        pin(dial,f,r=(0,124*p,0))
    return core
core=machineroot()
# Epicyclic gears. The satellite drives never invert when viewed from behind.
carrier=obj('Planet carrier',par=core,c=cSmall)
sp=gear(1.946,76,8,.215,35,29,26).done('Sun wheel',core,cSmall);sp.location=(0,1.107,0)
gm1=gear(1.11,44,6,.176,37,24,13).data('Planet wheel')
gm2=gear(.572,24,5,.117,35,37,13).data('Relay wheel')
gm3=gear(.304,13,4,.095,31,37,14).data('Clutch')
gearset=[]
for i in range(8):
    t=i*pi/4
    for data,radius,shift,depth,ratio in [(gm1,3.012,0,.91,-285),(gm2,3.517,pi/8,.64,402),(gm3,2.486,pi/8,.73,644)]:
        o=put(obj('Planet '+str(i),data,carrier,cSmall),(radius*sin(t+shift),depth,radius*cos(t+shift)))
        gearset.append((o,ratio))
for f in range(start-1,end+4,4):
    ph=tempo(f);pin(sp,f,r=(0,178*ph,0));pin(carrier,f,r=(0,-131*ph,0))
    for o,vel in gearset:pin(o,f,r=(0,vel*ph,0))

# Different radii intersect only in projection. The gaps are real missing teeth.
for k in range(5):
    r=6.612+k*1.127
    gold=[37,35,38,37,35][k];em=[39,42,40,41,39][k]
    m=Mesh();band(m,r,.127,.22,35 if k%2==0 else 31,.191,n=220)
    band(m,r-.089,.028,.134,em,.028,n=220)
    for i in range(12):
        a0=(i+.079)*pi/6; a1=(i+.92)*pi/6
        leg(m,(0,-.143,0),r+.061,r+.383,.27,0,36 if i%3 else gold,18,35,a0,a1)
        leg(m,(0,-.19,0),r+.095,r+.12,.038,0,em,18,31,a0,a1)
        leg(m,(0,-.23,0),r+.39,r+.414,.018,0,em if i%2 else gold,18,31,a0+.158,a1-.081)
        for j in range(6):
            th=TAU*(i*6+j)/72
            tri=rng.choice((.33,.213,.134,.16));u=r+.447+tri*.5
            tooth(m,u,.036,tri,.071,.061,th,gold if i%2 else 24)
        stud(m,r+.297,.14,TAU*i/12,.117,35,40)
    g=m.done('Calendar track %02d'%(k+1),c=cDial)
    for f in range(start-1,end+5,3):
        t=tempo(f)
        switch=.5*sin(t*TAU*1.31+k)*island(f,accents,11)
        wingout=smooth(f,11642,11749)
        pin(g,f,p=(0,(k-2)*.351+(k-2)*3.51*wingout,0),
            r=((17+11*k)*sin(t*5.3+.8*k)+3*switch,(-1)**k*(57+31*k)*t,(13+8.7*k)*cos(t*5.7+1.35*k)-6*switch))
# A double-wound strip with two short rows of perforations, like a strip of stamps.
def spinal(rad0,u,t,w):
    pos=(t-.5)*34
    phi=TAU*u*t
    v=V((rad0*sin(phi),pos,rad0*cos(phi)))
    return v+V((sin(phi)*.19,1,cos(phi)*.19))*w
for j in range(3):
    m=Mesh();r=11.29+j*1.928
    def cord(t,w):return spinal(r,5.7-j*.286,t,w)
    for i in range(1080):
        tt=i/1080;end0=(i+1)/1080
        for x,y,mat in [(-.71,-.679,35),(-.668,-.506,41 if i%3 else 36),(-.476,.476,(28,36,24,26,36,24)[(i//3)%6]),(.50,.669,31 if i%3 else 22),(.682,.712,38)]:
            m.face([cord(tt,x),cord(end0,x),cord(end0,y),cord(tt,y)],mat)
    o=m.done('Continuous postmark / '+str(j),c=cDial)
    for f in range(start-1,end+4,5):
        t=tempo(f)
        pin(o,f,r=(4*sin(t*5+j),j*91+(231.+j*79)*t,13*sin(3*t+j)))
# Mechanical iris at the front. At the end it almost closes onto the letter.
def leaf():
    m=Mesh()
    pts=[(0.,0,.0),(-.4,0,-1.93),(.28,0,-4.56),(1.021,0,-5.81),(1.493,0,-5.358),(1.41,0,-4.049),(.967,0,-1.941),(.32,0,-.13)]
    m.prism(pts,(0,-.048,0),37,35)
    for i in range(1,5):m.bar(V(pts[i])-Y*.068,V(pts[i+1])-Y*.068,.045,39 if i in (1,3)else 37)
    for i in range(3):
        p=V((.256,.0,-.58-i*.161))
        m.bar(p-Y*.068,p+V((.503,-.069,-1.836)),.028,25 if i else 38)
    m.cylinder((0,.018,0),(0,-.133,0),.199,37,24,.163,31)
    return m.data('Shutter petal')
cutout=leaf();iris=obj('Iris / blade carrier',c=cWings)
for i in range(16):
    p=TAU*i/16;h=math.degrees(p)
    o=put(obj('Petal %02d'%i,cutout,iris,cWings),(5.964*sin(p),-.056*i,5.964*cos(p)))
    for f in range(start-2,end+4,3):
        t=tempo(f)
        cl=.56+.234*sin(t*8)-.481*smooth(f,11630,11713)+.13*island(f,accents)
        shut=92*sat(cl)
        pin(o,f,r=(0,h+shut,0))
for f in range(start-2,end+4,3):
    t=tempo(f);rush=smooth(f,11654,11771)
    pin(iris,f,p=(0,-1.231+.11*cos(t*9),0),r=(6*cos(t*5.61),171*t,-6*sin(t*6)),scale=(1.234-.259*rush))
# Four distinct levels of counterturned mail, seen tip-on and then broadside.
data=icon().data('Stacked fold')
bodies=[]
for tier in range(3):
    radius=(4.63,8.449,12.04)[tier];cnt=(17,31,47)[tier];ix=0
    par=obj('Dead letters / '+str(tier),c=cPlane)
    for j in range(cnt):
        ang=360*j/cnt;rr=radius+rng.uniform(-.38,.38)
        o=put(obj('Letter %02d.%02d'%(tier,j),data,par,cPlane),(rr*sin(rad(ang)),0,rr*cos(rad(ang))))
        tilt=rng.uniform(-10,10)
        o.scale=(.386+tier*.058,)*3
        bodies.append((o,rr,ang,tilt,tier))
    for f in range(start-2,end+5,4):
        t=tempo(f)
        pin(par,f,p=(0,-3.096-tier*1.61,0),r=(7.*sin(3*t+tier),(-1)**tier*(164.-tier*46)*t,11.*cos(4*t+tier)))
for o,rr,deg,tilt,tier in bodies:
    startY=rng.uniform(-.134,.135)
    c1=rng.uniform(.63,1.31)
    for f in range(start-2,end+7,8):
        t=tempo(f)
        wave=cos((t*6+deg*.021)*(tier+1));a0=rad(deg)
        scattered=smooth(f,11529,11755)
        distance=rr+scattered*(3+tier*.73)*c1
        z0=distance*cos(a0)+.139*wave
        p=(distance*sin(a0),startY+wave*.65-scattered*5.821*c1,z0)
        spinout=scattered*(374+c1*143)
        pin(o,f,p=p,r=(36*sin(t*13+deg*.021)+spinout,deg+tilt,tilt+24*wave+tier*14+spinout*.5))
# Floating crystal prismatic punch-outs
for group in range(3):
    m=Mesh()
    for j in range(193):
        r=rng.uniform(7,22)
        p=V((r*sin(j*2.37),rng.uniform(-15.4,8.822),r*cos(j*2.37)))
        sc=.085+rng.random()**2*.41
        mx=roll(rng.random()*180)@roll(rng.random()*180,'X')
        verts=[p+mx@V((x*sc,y*sc,z*sc))for x,y,z in [(-.6,0,0),(.12,0,-.6),(.6,0,0),(.09,0,.7),(.19,-.38,.031),(0,.38,0)]]
        m.push(verts,[(i,(i+1)%4,k) for i in range(4)for k in (4,5)],[rng.choice([35,35,35,36,30,24,37,38,39,17])for _ in range(8)])
    obj1=m.done('Glass debris '+str(group),c=cStars)
    for f in range(start-1,end+6,4):
        t=tempo(f)
        pin(obj1,f,p=(0,2*sin(t*5.17+group),0),r=(29*cos(2.7*t+group),26*t*(group+1),11*sin(3*t)))
# Foreground letter, with the flap hinged at the top.
heart,flap,body=letter('The addressee',cPlane)
for m in [body,flap]:
    for i,M in enumerate(m.data.materials):
        if M==lib(22):m.data.materials[i]=lib(44)
for f in range(start-2,end+5,2):
    t=tempo(f);cr=smooth(f,11686,11756)
    pin(heart,f,p=(.175*cos(t*8),-3.799-sin(3*t)*.5-1.279*cr,.243*sin(4*t)),r=(-15*cos(6.31*t),-13*sin(5.96*t),11*sin(10.371*t)),scale=.901+.15*sin(t*5.81)+cr*.282)
    pin(flap,f,r=(-159*smooth(f,11555,11632)+152*smooth(f,11713,11754),0,0))

# Separate optical paths. The same 888 frames are real beats and are also timeline markers.
plan=[
(10926,'Flight path',(.1,-5.595,.3),(-2.118,-12.428,1.799),(0,-4.,.31),(.29,-3.,0),(-29,8),(29,24),(.64,.13)),
(10981,'Dial',(-1.38,-36.53,9.32),(4.712,-33.891,5.231),(.03,-1.12,0),(0,0,.413),(18,-3),(49,55),(.48,.1)),
(11036,'Minute',(-3.451,-5.101,2.929),(-5.93,-3.521,-.968),(-4.,0.,1.),(-3.841,.13,-1.21),(-34,-2),(35,21),(.3,.32)),
(11092,'Rail of light',(11.636,-10.336,-.914),(4.991,-11.83,-7.09),(1.,-3.14,.064),(-.87,-1.121,.161),(8,64),(15,24),(.54,.2)),
(11147,'Imprint',(.031,-6.168,.965),(1.72,-8.685,-.193),(.933,-4.12,.454),(.29,-3.643,.132),(-15,-24),(42,29),(.24,.29)),
(11203,'Hidden train',(-7.249,13.14,-1.58),(1.48,9.13,1.474),(.256,.142,-.32),(0,.357,.22),(43,-9),(17,23),(.55,.1)),
(11257,'Gear train',(-.327,3.98,-2.638),(1.627,4.42,-2.611),(1.288,.381,-1.327),(-.331,.324,-3.328),(-31,-55),(23,28),(.17,.47)),
(11313,'Polar axis',(-7.01,-13.62,29.8),(7.414,-18.84,25.14),(0,0,0),(.417,-.541,.05),(43,-24),(44,60),(.36,.27)),
(11368,'The collector',(9.243,-2.594,-1.447),(8.188,-9.879,-3.08),(0,-.187,.449),(.28,-3.32,.1),(68,16),(28,24),(.65,.08)),
(11424,'Ninety degrees',(0,-18.256,1.62),(0,-12.775,-1.487),(.32,-3.541,.31),(0,-2.81,0),(-79,36),(43,24),(.41,.19)),
(11479,'Wing',(7.632,-7.127,1.55),(3.042,-8.701,3.057),(4.72,-2.26,.153),(.036,-1.64,1.408),(-6,19),(19,16),(.29,.31)),
(11535,'Return by hand',(-.08,-7.482,-1.016),(.562,-8.476,1.875),(.1,-3.61,.196),(.087,-3.812,.986),(18,-11),(36,29),(.48,.07)),
(11590,'Under the flap',(-2.83,-6.831,1.157),(-1.86,-7.632,3.712),(0,-3.886,.155),(0,-3.807,.69),(-43,-71),(29,28),(.27,.31)),
(11646,'Explosion',(9.377,-35.9,8.318),(-4.427,-46.78,-5.624),(0,-3.912,0),(.27,-1.632,.58),(-14,5),(56,53),(.52,.14)),
(11687,'Drift',(-11.624,-13.868,4.202),(-.94,-17.202,-4.97),(.2,-3.208,.56),(-.224,-3.845,.248),(-61,1),(18,28),(.13,.24)),
(11729,'The last blow',(-.252,-17.144,1.481),(.044,-6.11,.508),(0,-3.947,.475),(.014,-4.85,.382),(-21,0),(57,22),(.12,.64)),
(11757,'Cut to paper',(.102,-6.414,.623),(.103,-6.512,.628),(0,-5.263,.032),(.084,-5.263,.044),(-2,-2),(24,24),(.04,.05))]
for id0,(first,name,p0,p1,ta,tb,bank,lens,blend) in enumerate(plan):
    last=plan[id0+1][0] if id0+1<len(plan) else end
    def move(f,t):
        u=brake(t,*blend);p=mixv(p0,p1,u)
        tgt=mixv(ta,tb,u)
        if id0!=16:p.x+=.112*sin(t*TAU);p.z+=.273*sin(pi*t)
        return p,tgt,mix(*bank,u),mix(*lens,u)
    camera(chr(65+id0)+' | '+name,first,last,move,1)
for j,f in enumerate(accents):mark(f,'Impact %02d'%j)
def track(f):
    return [s.camera.name[0],project(s,heart),*[project(s,heart,(x,-.124,z))for z in (.99,-.99) for x in (-1.8,1.8)]]
if a.mode=='Plates':
    # Visible mattes in RGB. Red=hero, green=rotating mechanism, blue=other mail.
    # The projector animation and all occlusion edges are exactly those of the main scene.
    keys=[paint('M'+str(j),v)for j,v in enumerate(['000000','FF0000','00FF00','0000FF'])]
    for o in list(s.objects):
        if o.type not in ('MESH','FONT'):continue
        grp=o.users_collection[0]
        index=(1 if o in (body,flap)else 2 if grp in (cSmall,cWords,cWings)or o==core else 3 if grp==cPlane else 0)
        o.data.materials.clear();o.data.materials.append(keys[index])
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=[0,0,0,1]
    s.cycles.max_bounces=0
render(s,a,track)


