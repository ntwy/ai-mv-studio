"""Chapter 10, second half. A moon that is merely an operating light.
The beam cluster is a practical model. Individual switch cues are animated
and the reflector centres are projected for a second exposure in AE.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
from paperwork import postlogo
a=args();zero=8269;start=zero+443;end=zero+775
s=setup('10.B   /   False morning',start,end,'0A0732',False,.342)
s.render.image_settings.compression=24;s.cycles.max_bounces=2
house()
c1=col('01 | Beam splitter');c2=col('02 | Six cups')
c3=col('03 | Handle and housing');c4=col('04 | The carriage ceiling')
c5=col('05 | Rear spring');c6=col('06 | Red emergency circuit')
ceiling=col('07 | Distant light')
cold=litho('White paint','170D35','726DA0','C1D4ED','ACE0FF',.13,(.31,-.49,.62))
white=litho('White enamel','241947','8E9CB5','F8ECE7','DFBFF7',.163,(-.61,-.33,.74))
brass=alloy('Prongs','BE806F','83413F',.109,.42)
housing=alloy('Ceramic','8087C1','55619E',.257,.35)
cool=paint('Reflector','ACC8FB',.69)
aub=paint('Cut steel','171237')
ink=paint('Black glass','090720')
shade=paint('Aluminium','202052')
red=shimmer('The red sun',[zero+i for i in [510,552,605,692,719,762]],'FF2F34',.41,2.67,5,19)
hot=shimmer('Moon',[zero+i for i in [443,494,553,608,663,719,759]],'F6FBFF',.572,1.92,4,18)
root=put(obj('Armature',c=c3),(0,0,0),(90,0,0))
rotor=obj('Centrifuge',None,root,c2)
for f in range(436,780,2):
    u=norm(f,443,775)
    lev=1-smooth(f,440,477)
    wobble=island(f,[443,498,552,608,663,718],13)
    pin(root,zero+f,p=(.11*sin(u*pi*2),.054*wobble,.12*cos(u*pi*3)),
        r=(90+4.4*sin(u*pi*4)-11*lev,8*sin(u*pi*2)-12*lev,6.67*cos(u*4*pi)))
    pin(rotor,zero+f,r=(0,0,-29.48+61*u+21*fade(norm(f,442,515))+144*smooth(f,545,711)+21*ease(norm(f,718,781))))
# A U shaped yoke joins the moving light to the carriage ceiling.
m=Mesh()
for q in [-1,1]:
    m.cylinder((q*2.459,0,.02),(q*2.853,0,.02),.187,30,24)
    m.cylinder((q*2.644,0,.02),(q*2.89,0,.02),.147,23,24,cap=26)
    m.bar((q*2.761,0,.043),(q*2.761,0,-.727),.203,white)
    m.bar((q*2.761,0,-.727),(q*1.814,0,-1.22),.203,white)
    m.bar((q*1.814,0,-1.22),(0,0,-1.228),.203,white)
m.cylinder((0,0,-1.17),(0,0,-3.87),.149,housing,24)
m.cylinder((0,0,-1.1),(0,0,-1.702),.257,23,24)
m.done('Rotational yoke',root,c3)
m=Mesh()
turn(m,[(.001,-.628,23),(1.57,-.572,24),(2.234,-.356,white),(2.45,-.209,23),(2.51,-.109,cold),(2.523,.021,30),(2.493,.062,white),(2.447,.08,23),(2.409,.089,aub),(.01,.089,aub)],n=154)
floorBand(m,.107,2.465,.068,23,.035,30)
floorBand(m,.127,2.433,.027,9,.023,30)
floorBand(m,.109,2.384,.019,hot,.013,29)
floorBand(m,.121,2.264,.135,23,.025,30)
for k in range(232):
    t=k*TAU/232;v=at(t,2.264,.142)
    m.box(v,(.021,.086 if k%4 else .114,.019),red if k%29==0 else 27,roll(math.degrees(t),'Z'))
for k in range(32):
    t=k*TAU/32;v=at(t,2.465,.144)
    m.cylinder(v-Z*.03,v+Z*.015,.023,30,10,cap=24)
    m.bar(v+Z*.016-X*.014,v+Z*.016+X*.014,.009,aub)
# A wheel of numbered bayonet mounts.
for j in range(6):
    t=j*pi/3
    for a0 in (-.383,.383):
        p=at(t+a0,1.871,.162)
        m.cylinder(p,p+Z*.06,.061,housing,12,cap=23)
        m.cylinder(p,p+Z*.089,.037,27,8,cap=brass)
    for k in range(8):
        a0=t+pi/6+(k-3.5)*.029
        m.bar(at(a0,1.658,.112),at(a0,2.177,.112),.021,30)
    m.bar(at(t,1.726,-.227),at(t,2.24,-.195),.155,23)
    m.cylinder(at(t,1.427,.025),at(t,1.427,.091),.828,white,54,cap=27)
m.done('The pearled edge',rotor,c3)
# Sterile handle, centred in the beam, with rubber grip and slide plate.
m=Mesh()
turn(m,[(.01,.11,23),(.729,.132,23),(.719,.233,30),(.671,.277,white),(.552,.322,31),(.516,.372,27),(.396,.379,23),(.337,.408,30),(.32,.436,23),(.292,.464,white),(.239,.525,23),(.191,.594,white),(.158,.714,30),(.136,.727,cold),(.144,1.011,30),(.193,1.04,white),(.149,1.113,23),(.057,1.135,23),(.001,1.135)],n=91)
for r,p,z1,mat in [(.641,.018,.304,5),(.587,.03,.335,31),(.383,.038,.421,red),(.184,.032,1.042,30)]:
    floorBand(m,z1,r,p,mat,.011,23,n=83)
for k in range(12):floorBand(m,.751+.022*k,.147,.018,23,.011,30,n=29)
for k in range(22):
    t=k*TAU/22;v=at(t,.463,.382)
    m.cylinder(v-Z*.014,v+Z*.017,.018,30,8)
m.done('Handle',rotor,c3)

hotCups=[]
for j in range(6):
    t=j*pi/3
    ear=obj('Reflector '+str(j+1),None,rotor,c2);hotCups.append(ear)
    put(ear,at(t,1.433,.158),(0,0,math.degrees(t)))
    for f in range(435,781,3):
        tilt=5+3*cos(t+f*.044)+4*(1-smooth(f,442+6*j,477+6*j))
        pin(ear,zero+f,r=(-tilt,0,math.degrees(t)))
    lamp=shimmer('Hot lens '+str(j+1),[zero+i for i in [443,476+j*8,552+j*4,607+j*4,636+j*5,692+j*4,719+j*4,759+j*2]],'F5F3D6',.567,1.81,2,21)
    m=Mesh()
    turn(m,[(.742,-.211,31),(.798,-.169,23),(.813,-.055,white),(.784,.038,30),(.752,.062,23),(.687,.067,30),(.644,.022,cold),(.602,-.033,31),(.514,-.098,31),(.432,-.12,30),(.051,-.158,30)],n=73)
    for r,w,z0,mat in [(.785,.037,.055,9),(.706,.061,.089,30),(.682,.017,.097,5),(.658,.021,.071,23),(.633,.019,.048,hot),(.546,.017,-.04,33),(.282,.012,.055,cool)]:
        floorBand(m,z0,r,w,mat,.009,23,n=64)
    # A 13-lens flower behind fluted glass and a smaller, faceted central lens.
    for i in range(13):
        a0=TAU*i/13;v=at(a0,.458,.001)
        m.cylinder(v-Z*.051,v+Z*.015,.128,23,19,r2=.136,cap=30)
        m.cylinder(v+Z*.02,v+Z*.041,.122,cool,19,r2=.111,cap=cool)
        m.cylinder(v+Z*.04,v+Z*.048,.105,30,19,r2=.09,cap=lamp)
        m.cylinder(v+Z*.044,v+Z*.059,.069,white,19,r2=.063,cap=hot)
        m.cylinder(v+Z*.06,v+Z*.067,.045,lamp,14,r2=.019,cap=7)
        for k in range(4):
            v0=v+.079*radial(k*pi/2+a0)
            m.cylinder(v0+Z*.051,v0+Z*.054,.009,23,5)
    turn(m,[(.001,-.053,aub),(.313,-.028,24),(.309,.076,30),(.268,.092,9),(.254,.137,hot),(.204,.148,lamp),(.101,.156,hot),(.001,.171)],n=66)
    for k in range(32):
        a0=k*pi/16
        m.bar(at(a0,.265,.112),at(a0,.298,.085),.004,23)
    m.done('Cut glass '+str(j+1),ear,c2)
# Slanted rails, light boxes, keepsakes of the train. A ceiling without an end.
deep=paint('Deep blue enamel','191439')
night=paint('Violet enamel','252051')
shine=paint('Velvet reflection','64264E')
edge=paint('Sodium glints','5D62A1')
m=Mesh(); tubes=Mesh()
m.box((0,4.314,0),(34,.271,118),27)
for sg in [-1,1]:
    for k in range(16):
        x=(k+.21)*sg
        m.box((x,4.02,0),(.944,.103,84.),deep if k%4==1 else night)
        m.box((x-.502,3.946,0),(.056,.09,94),deep)
        for i in range(13):
            z=i*5.82-35
            m.box((x,3.94,z),(.981,.079,.043),27)
            if k in (3,7,14):
                m.box((x,3.766,z),(.629,.391,4.997),27)
                tubes.box((x,3.56,z),(.411,.076,4.898),night)
                for ds in [-.105,.105]:tubes.box((x+ds,3.513,z),(.117,.021,4.86),edge)
            if k in (0,4,6,10):
                for g in range(26):m.box((x,3.801,z+(.062*g-.802)),(.83,.097,.029),night)
    x=sg*4.93
    m.cylinder((x,2.644,-24),(x,2.644,24),.068,30,19)
    for v in range(-10,11):
        z=v*1.714+.418
        if v%3==1:m.cylinder((x,2.644,z),(x,4.02,z),.062,31,10)
        m.box((x,2.138,z),(.052,1.09,.138),27)
        m.box((x,1.614,z),(.109,.256,.12),23)
        pts=[(x,1.611,z),(x,.772,z+.431),(x,.689,z+.371),(x,.689,z-.371),(x,.772,z-.431),(x,1.611,z)]
        for p,q in zip(pts,pts[1:]):m.cylinder(p,q,.062,20,8)
        tubes.bar((x-.048,.656,z-.371),(x-.048,.656,z+.371),.018,red)
    m.box((sg*6.68,0,0),(.337,7.961,127),34)
    for j in range(-7,7):
        m.box((sg*6.441,1.73,j*4),(.319,4.29,.151),night)
        m.box((sg*6.437,1.66,j*4),(.325,4.13,.106),shine)
m.done('Ceiling',c=c4);tubes.done('Night illumination',c=c4)
softboxes(ceiling)
for c in [c1,c2,c3,c4]:
    for o in c.objects:
        if o.type=='MESH':o.visible_diffuse=False
# Shutter released on the transients in the second half of the verse.
plan=[
 (443,'A  |  Orbit', (.131,-9.403,1.429),(.355,-6.235,-.81), (0,0,0),(.051,.175,.243), (26,15),(28.84,22),(.5,.22)),
 (497,'B  |  Glass', (3.374,-1.636,1.03),(2.523,-3.449,2.246), (1.2,.1,.11),(.43,0,-.178), (12,-16),(32,31),(.23,.12)),
 (552,'C  |  White moon',(-3.66,-4.85,-.921),(-.011,-9.019,.023),(-.67,.063,0),(0,0,0), (-23,9),(28,31),(.52,.08)),
 (608,'D  |  Out of sight',(-.124,-9.103,.202),(.06,-3.052,-.18),(0,.116,0),(0,-.001,.137),(7,92),(26,38),(.11,.48)),
 (663,'E  |  Revolver', (1.235,-2.28,-2.21),(-2.135,-1.943,1.424), (.462,0,-.91),(-1.43,0,.476),(-41,12),(29,24),(.29,.06)),
 (719,'F  |  Startle', (3.32,-7.041,.286),(.061,-4.109,.19),(.017,-.16,.038),(.01,.08,-.011), (19,-17),(21,27),(.58,.25))]
for ix,row in enumerate(plan):
    f,n,p0,p1,t0,t1,bank,lens,ease0=row
    def motion(f,t):
        u=brake(t,*ease0)
        p=mixv(p0,p1,u)
        if ix==4:p.y-=.993*sin(t*pi)
        return p,mixv(t0,t1,u),mix(*bank,u),mix(*lens,u)
    camera(n,f+zero,zero+plan[ix+1][0]if ix+1<len(plan)else end,motion,1)
def track(f):
    # Occlusion is limited to the case where the opaque grip is over a lamp.
    return [s.camera.name[:1],project(s,rotor,(0,0,1.121)),*[project(s,b,(0,0,.173))for b in hotCups]]
render(s,a,track)


