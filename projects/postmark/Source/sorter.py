"""01 | Sorting at midnight.
0..83 enters the red postbox, 84..357 is the departure board at master frame 684.
The two sides of each flap are different. Font outlines are cut through the hinge.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
from mill import motion
import bmesh
a=args()
s=setup("01 | The post office is still open",0,358,'2C234A',True,.328)
s.cycles.max_bounces=2;s.cycles.samples=52
s.cycles.use_denoising=True
s.cycles.denoiser='OPTIX' if a.device=='OPTIX' else 'OPENIMAGEDENOISE'
s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.sample_clamp_direct=5.362
s.cycles.sample_clamp_indirect=2.1
house()
bronze=alloy('35 Cabinet brass','DE8350','712146',.223,.16)
wine=alloy('36 Oxblood enamel','AA1345','940A45',.28,.385)
steel=alloy('37 Blued steel','4D5BAD','150E46',.24,.43)
rim=paint('38 Burnished rim','FFC492',.722)
snow=paint('39 Manifest','FFECD6',.883)
lacquer=paint('40 Painted blue','141231')
red=paint('41 Postal red','C1173C',.868)
teeth=paint('42 Burnt vellum','F2B89C',.671)
hit=[14,35,54,75,108,134,163]
phrase='スタコラサッサ'
box0=col('01 | Outer gate')
iron=col('02 | Inner workings')
board=col('03 | Last departures')
racks=col('04 | The escapement')
curtain=col('05 | Punches')
bin0=col('06 | Uncut metal type')
pi2=pi/2

def sector(m,o,n,r,t,ink=bronze,edge=33):
    o=V(o)
    m.ring(o,X,Z,r*.77,r,ink,n*3,solid=t,side=edge)
    m.ring(o-Y*.003,X,Z,r*.801,r*.85,edge,n*3)
    m.ring(o,X,Z,r*.145,r*.28,ink,36,solid=t,side=edge)
    for j in range(6):
        x=roll(j*60,'Y')
        m.box(o+Y*t*.5+x@X*.521*r,(r*.554,t*.86,r*.081),ink,x)
    for j in range(n):
        x=roll(360*j/n,'Y')
        m.box(o+Y*t*.5+x@X*1.03*r,(r*.124,t,r*3/n),edge if j%4==0 else ink,x)
    m.cylinder(o-Y*.018,o+Y*(t+.016),r*.146,27,20,cap=33)
    m.cylinder(o-Y*.041,o-Y*.019,r*.086,29,6,cap=bronze)

def pinhead(m,p,r,axis=Y,mat=33):
    p=V(p)
    m.cylinder(p,p-axis*.016,r*1.21,27,16)
    m.cylinder(p-axis*.018,p-axis*.039,r,mat,12,r*.82)
    if axis==Y:m.box(p-Y*.041,(r*1.1,.006,r*.24),0,roll(32))

def faceplate():
    # Fold the drawn lid of the postbox over a real, recessed brass opening.
    print0=lithoprint('Weathered red enamel','P11_Release.png',.865)
    relief=lithoprint('Brass under the red light','P11_Release.png',1,True,.68)
    def pos(u,v,d=0):return V(((u-841)*.01,d,(481-v)*.01))
    def strip(u1,v1,u2,v2,y1,y2,mt,n):
        px=[(u1,v2,y2),(u2,v2,y2),(u2,v1,y1),(u1,v1,y1)]
        me=printedBackdrop(n,1672,941,mt,[pos(u,v,d) for u,v,d in px],[(u,941-v)for u,v,d in px])
        return obj(n,me,c=box0)
    strip(0,0,1672,313,0,0,print0,'Top | Post')
    strip(0,313,330,435,0,0,print0,'Lacquer L')
    strip(1354,313,1672,435,0,0,print0,'Lacquer R')
    strip(330,313,1354,416,0,-.432,relief,'Sloping hood')
    strip(330,416,1354,432,-.432,-.431,print0,'Flashing')
    strip(330,432,1354,435,-.431,0,bronze,'Under the hood')
    strip(0,435,396,527,0,0,print0,'Stile 1')
    strip(1287,435,1672,527,0,0,print0,'Stile 2')
    strip(0,527,1672,941,0,0,print0,'The seal')
    m=Mesh()
    # Extend the enamel past its frame in case an oblique view exposes one corner.
    for sign in [-1,1]:
        m.box((sign*13.14,.14,0),(9.78,.21,16),28)
        m.box((0,.14,sign*6.366),(17,.16,3.61),wine)
        m.box((sign*4.533,.313,0),(.161,.639,1.287),bronze)
        m.box((0,.31,sign*.61),(8.934,.621,.295),steel)
        m.box((0,.039,sign*.472),(8.91,.093,.027),33)
        for x in (-1,1):
            pinhead(m,(x*4.611,-.004,sign*.362),.046,mat=bronze)
    m.box((0,-.416,.501),(10.15,.037,.019),rim)
    for xx in (-4.16,4.16):
        m.cylinder((xx,-.15,1.276),(xx,-.291,1.276),.103,bronze,12)
        pinhead(m,(xx,-.294,1.276),.061)
    m.done('Cast brass lintel and sills',c=box0)
    # Two louvres prevent the world on the other side appearing too soon.
    for dir in (1,-1):
        m=Mesh()
        m.box((0,0,-dir*.244),(8.88,.036,.494),steel)
        for j in range(47):
            m.box(((j-23)*.19,-.022,-dir*.235),(.014,.012,.445),bronze)
        m.box((0,-.028,-dir*.47),(8.84,.018,.024),rim)
        m.box((0,-.033,-dir*.424),(8.84,.018,.007),bronze)
        for xx in range(-22,24,2):
            pinhead(m,(xx*.19,-.031,-dir*.075),.034)
        k=m.done('Rain flap',c=iron)
        put(k,(0,.153,dir*.483))
        for f,t in [(0,0),(16,0),(22,.07),(31,.68),(39,1),(43,.946),(47,.99),(52,.979),(340,.979),(353,.126),(356,0),(358,0)]:
            pin(k,f,r=(dir*103*t,0,0))
faceplate()

def sorting():
    # Rolled, indexed collars. Axles are perpendicular to the camera's travel.
    m=Mesh()
    for sign in (-1,1):
        for j in range(4):
            y=.749+j*.474
            z=(.597+.046*j)*sign
            m.cylinder((-4.6,y,z),(4.6,y,z),.181,steel,32,smooth=True)
            g=Mesh()
            for i in range(-8,9):
                x=i*.536+j%2*.24
                g.cylinder((x-.169,0,0),(x+.169,0,0),.219,bronze if i%3 else 33,20)
                for dx in [-.174,.175]:
                    g.cylinder((x+dx,0,0),(x+dx+.018,0,0),.228,rim if i%4==1 else wine,24)
                for idx in range(14):
                    rot=roll(360*idx/14,'X')
                    g.box(X*x+rot@Z*.222,(.268,.014,.017),30 if idx%5 else 6,rot)
            shaft=g.done('Registration roller  %02d  /  %d'%(j,sign),c=iron)
            for f in (0,30,82,276,319,358):
                pin(shaft,f,(0,y,z),(-sign*(f*(3.9+j*.314)+14*i),0,0))
            for end in (-1,1):
                m.box((end*4.443,y,z),(.174,.42,.583),bronze)
                pinhead(m,(end*4.443,y-.209,z),.144)
    for sign in [-1,1]:
        m.box((0,2.54,sign*.941),(9.1,.049,.58),wine)
        m.box((0,2.515,sign*.685),(8.96,.03,.023),33)
        m.box((0,2.516,sign*.743),(8.85,.03,.009),rim)
        for i in range(-44,45):
            m.box((.1*i,2.521,sign*.827),(.018,.037,.085 if i%5 else .138),5 if i%11==0 else 29)
    m.done('Brass bearings and stop plates',c=iron)
sorting()
# This cluster is below the line of sight until the master cuts to 11:24.
mover=obj('Departure annunciator',c=board)
pin(mover,82,(0,21,-54))
pin(mover,83,(0,21,-54))
pin(mover,83.6,(0,21,0))
times=[i+84 for i in hit]
def teethAndHinges():
    m=Mesh()
    for sign in (-1,1):
        # Hinges and the outside rods are fixed to the chassis.
        m.box((0,.223,sign*1.041),(10.53,.301,.096),steel)
        m.box((0,.015,sign*1.068),(10.49,.158,.026),bronze)
        m.cylinder((-5.47,.332,sign*1.276),(5.47,.332,sign*1.276),.071,bronze,14)
        m.cylinder((-6.96,.364,sign*1.428),(6.96,.364,sign*1.428),.028,31,10)
        for side in (-1,1):
            x=side*4.793
            m.cylinder((x,.45,sign*.96),(x,.45,sign*7.1),.052,steel,10)
            for w in (1.54,1.73,2.02,3.93):
                m.cylinder((x,.45,sign*w),(x,.45,sign*(w+.045)),.114,bronze,12)
            m.bar((x,.44,sign*2.5),(side*3.68,.44,sign*1.07),.035,bronze)
            m.bar((x,.44,sign*2.5),(side*6.27,.44,sign*1.428),.034,27)
        for i in range(-2,3):
            m.cylinder((i*1.46,.241,sign*1.06),(i*1.46,.295,sign*1.28),.021,33,10)
            m.box((i*1.46,.302,sign*1.266),(.091,.223,.179),27)
            m.box((i*1.46,.307,sign*1.372),(.117,.191,.009),33)
        for i in range(-49,50):
            m.box((i*.104,-.033,sign*1.029),(.012,.052,.068 if i%5==0 else .033),rim)
    for i in range(8):
        x=(i-3.5)*1.439
        for sign in (-1,1):
            m.box((x,.103,sign*.543),(.102,.186,.904),steel)
            m.box((x,-.018,sign*.562),(.024,.034,.783),bronze)
            pinhead(m,(x,-.061,sign*.935),.041)
        m.box((x,-.013,0),(.141,.392,.214),27)
        m.cylinder((x,-.207,0),(x,-.24,0),.084,bronze,16)
        pinhead(m,(x,-.24,0),.044)
        m.cylinder((x,.211,1.03),(x,.211,5.42),.009,30,6)
        m.cylinder((x,.211,-1.03),(x,.211,-4.4),.007,steel,6)
    m.done('Escapement / crosspieces',mover,racks)
    # No two coaxial gears turn at the same speed.
    for side in (-1,1):
        for j,(x,z,r,nu) in enumerate([(5.48,.098,.528,32),(5.21,-.804,.349,21),(5.368,.982,.302,18),(6.47,.317,.412,25)]):
            g=Mesh();sector(g,(0,0,0),nu,r,.116,steel if j%2 else bronze)
            collar=g.done('Drive wheel %d   /   %d teeth'%(side,nu),mover,racks)
            put(collar,(side*x,.034,z))
            for f in range(84,359,3):
                impulse=sum(smooth(f,a-8,a+7)for a in times)
                pin(collar,f,r=(0,(-1 if j else 1)*side*(f*.48+26*impulse)*32/nu,0))
teethAndHinges()

def glyph(index,char,parent,card,ink0,x):
    original=text3('Whole type %02d | %s'%(index,char),char,ink0,1.12,.004,c=bin0,bevel=.002)
    original.hide_render=True
    bpy.context.view_layer.update()
    graph=bpy.context.evaluated_depsgraph_get()
    source=original.evaluated_get(graph)
    me=source.to_mesh()
    verts=np.array([v.co[:]for v in me.vertices])
    if not len(verts):raise ValueError('Missing type '+char)
    x0,y0,z0=(verts.max(axis=0)+verts.min(axis=0))*.5
    ratio=(.78 if char=='ッ' else 1.056)/max(np.ptp(verts[:,0]),np.ptp(verts[:,1]))
    for sign in (1,-1):
        bm=bmesh.new()
        bm.from_mesh(me)
        for v in bm.verts:
            v.co=(v.co-V((x0,y0,z0)))*ratio
            if char=='ッ':v.co.y-=.128
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.00001,
            plane_co=(0,.014*sign,0),plane_no=(0,sign,0),clear_inner=True,clear_outer=False)
        half=bpy.data.meshes.new("Type | %s (%d)"%(char,sign));bm.to_mesh(half);bm.free()
        half.materials.append(ink0);half.update()
        if sign==1:put(obj('%s  |  upper half'%char,half,parent,board),(x,-.064,0),(90,0,0))
        else:put(obj('%s  |  falling half'%char,half,card,board),(0,.042,0),(-90,0,0))
    source.to_mesh_clear()
    original.hide_viewport=True

lamps=[]
def flap(i,char,f0):
    x=(i-3)*1.439
    pp=red if i==5 else snow
    ii=snow if i==5 else lacquer
    m=Mesh()
    m.box((x,.141,0),(1.366,.121,1.96),27)
    m.box((x,-.027,.451),(1.279,.046,.876),pp)
    m.box((x,-.029,-.451),(1.279,.046,.871),steel)
    m.box((x,-.056,-.841),(.962,.018,.009),rim)
    for v in [-1,1]:
        m.box((x+v*.671,.004,0),(.022,.134,1.823),bronze)
        m.box((x,-.005,v*.912),(1.346,.137,.038),bronze)
        for sg in [-1,1]:
            pinhead(m,(x+v*.563,-.052,sg*.805),.023,mat=29)
    for sg in [-1,1]:
        m.box((x,-.054,.757+sg*.024),(.957,.004,.007),teeth if i!=5 else snow)
    # An index dot sits just above each letter and stays lit for its syllable.
    flare=shimmer('Small lens %d'%i,[f0+2],'FF411F'if i==5 else 'FFC579',.052,3.2,3,21)
    m.cylinder((x,.019,.985),(x,-.13,.985),.077,bronze,26)
    m.cylinder((x,-.131,.985),(x,-.172,.985),.059,flare,22,.046)
    m.box((x,-.054,.666),(.021,.004,.012),red if i!=5 else snow)
    # Vertical engravings remain on the closed faces. A symbol is fixed in the iris.
    m.cylinder((x-.669,-.109,0),(x+.669,-.109,0),.017,bronze,10)
    m.ring((x,-.062,0),X,Z,.248,.26,33,32,pi,TAU)
    m.ring((x,-.062,0),X,Z,.226,.23,rim,32,pi,TAU)
    m.box((x,-.067,-.338),(.049,.013,.079),8)
    m.done('Letterbox %d   /   fixed'%i,mover,board)
    foil=Mesh()
    foil.box((0,0,.451),(1.273,.045,.877),27)
    foil.box((0,-.0215,.451),(1.271,.012,.873),steel)
    foil.box((0,.022,.451),(1.27,.011,.871),pp)
    for v in (-1,1):
        foil.box((0,-.037,.754+v*.033),(.892,.006,.006),29)
        foil.box((0,.032,.757+v*.024),(.957,.004,.007),teeth if i!=5 else snow)
        pinhead(foil,(v*.563,-.033,.805),.023,mat=33)
        foil.cylinder((v*.563,.03,.805),(v*.563,.049,.805),.021,bronze,10)
    foil.ring((0,-.035,0),X,Z,.248,.26,33,32,0,pi)
    foil.ring((0,-.035,0),X,Z,.226,.23,rim,32,0,pi)
    foil.box((0,-.035,.312),(.082,.006,.061),8,roll(45))
    foil.box((0,-.036,.4),(.008,.006,.113),29)
    card=foil.done('Falling shutter %d  |  %s'%(i,char),mover,board)
    put(card,(x,-.107,0))
    glyph(i,char,mover,card,ii,x)
    for delta,v in [(-27,0),(-9,1.25),(-6,8),(-4,15),(-2,29),(1,77),(3,115),(6,169),(7,182.4),
                    (10,171.6),(13,181),(15,178),(18,180),(67,180)]:
        pin(card,f0+delta,r=(v,0,0))
    lamps.append((x,-.184,.985))
    # The counter wheels and labels are proper type rather than decals.
    put(text3('Sort %02d'%i,'0'+str(i+1),rim,.14,.003,par=card,c=board),(0,-.044,.581),(90,0,0))
    for sg in [-1,1]:
        m=Mesh();sector(m,(0,0,0),14,.215,.081,bronze,steel)
        rat=m.done('Release %02d / %d'%(i,sg),mover,racks)
        put(rat,(x+sg*.318,.246,-1.277))
        for dt,v in [(-26,0),(-9,26),(-1,76),(6,168),(15,180),(71,210)]:
            pin(rat,dt+f0,r=(0,sg*v,0))
for j,(letter,f) in enumerate(zip(phrase,times)):
    flap(j,letter,f)
    mark(f,letter+'   |   '+str(f+600))

# Practical light and two lenses. The second camera comes backwards through the same throat.
sun('Top left / setting sun',(-4.6,-2.44,2.98),(0,0,.44),'FF955C',238,size=2.4)
sun('Along the blade',(3.46,-2.03,-1.41),(0,1.14,0),'9D96F8',98,size=3)
sun('Guide / cold',(-3.62,3.18,.4),(0,1.62,.4),'97BCFF',136,size=3)
sun('Station left',(-5.9,17,2.1),(1.71,21,-.36),'FF935E',308,size=3.7)
sun('Board / sign',(3.19,16,2.575),(-.6,20,.61),'97C6FF',497,size=4.2)
sun('Board / bounce',(-.4,19.8,-4.3),(0,21,0),'A797FF',270,size=2.6)

def lent(f,_):
    pt=motion(f,[(-15,-2.77,-17.33,1.98),(0,-2.073,-14.7,1.42),(24,-.665,-12.215,.71),
        (43,.061,-5.49,.17),(56,.276,-.571,.005),(60,.294,.693,-.009),
        (66,.318,2.928,-.031),(83,.06,6.696,-.123),(106,-1.17,8.371,-.446)])
    tar=motion(f,[(-8,.28,.3,.21),(0,.085,.55,.278),(36,.221,.643,-.005),(55,.304,1.4,0),
                  (69,.511,9.73,.087),(84,.365,13.9,.11),(104,.3,15,.1)])
    r=sample([(0,-4.4),(30,1.7),(51,3.7),(62,-1.6),(82,.2)],f)
    lens=sample([(0,39.94),(28,36.7),(49,28),(61,23.6),(74,40),(84,41)],f)
    return pt,tar,r,lens

def ann(f,_):
    t=f-84
    p=motion(t,[(-10,-5.37,19.66,-.68),(0,-5.278,18.941,-.374),(14,-4.866,17.227,.022),
         (38,-3.128,15.485,.719),(61,-.194,14.3,.396),(87,1.966,12.245,-.847),
         (121,2.841,10.174,-1.279),(146,1.898,8.427,-.67),(171,.923,7.234,.39),
         (194,.301,6.036,.545),(209,.072,4.367,.261),(218,-.144,2.711,.032),
         (225,-.21,1.056,-.013),(231,-.22,-.612,0),(243,.274,-6.718,.414),
         (258,.283,-13.05,.352),(273,.038,-16.236,-.08),(288,-.212,-19.23,-.33)])
    target=motion(t,[(-10,-4.931,21,.467),(0,-4.663,21,.19),(14,-4.011,21,-.04),
            (35,-3.513,21,.043),(66,-2.74,21,-.079),(85,-1.85,21,.064),
            (119,-1.15,21,-.216),(146,-.467,21,.156),(174,.098,21,-.046),
            (202,.039,21,-.031),(222,.031,21,0),(239,.024,20.88,-.03),
            (260,.03,21,.355),(274,0,21,.24),(294,0,21,-.242)])
    bank=motion(t,[(-6,22,0,0),(14,8,0,0),(32,3.19,0,0),(76,-8,0,0),(123,4.4,0,0),
             (160,2.3,0,0),(194,-2.8,0,0),(214,-6.3,0,0),(228,-13.64,0,0),(254,-1.6,0,0),(273,.4,0,0)])[0]
    lens=sample([(0,32),(16,36),(63,34),(109,36),(152,38.75),(185,39),(210,39),(231,31),(254,40),(273,42.78)],t)
    return p,target,bank,lens

eye=camera('01 | Rain shutter',0,84,lent,1)
gate=camera('02 | Waiting board',84,358,ann,1)
for cam,f0,f1,fn in [(eye,0,84,lent),(gate,84,358,ann)]:
    k=cam.data.dof;k.use_dof=True;k.aperture_blades=7
    for f in range(f0-1,f1+2,2):
        p,q,_,_=fn(f,0)
        if fn is lent:
            k.focus_distance=max(1.13,(q-p).length-.39)
            k.aperture_fstop=4.8
        else:
            d=smooth(f,291,327)
            k.focus_distance=max(1.27,mix((q-p).length-.26,abs(p.y)+.5,d))
            k.aperture_fstop=1.832+2.21*smooth(f,94,142)-1.69*d
        k.keyframe_insert('focus_distance',frame=f)
        k.keyframe_insert('aperture_fstop',frame=f)
mark(22,'Wind / contact')
mark(63,'Rear roller')
mark(285,'End of line')
def drive(f):
    if f<84:return ['A']
    return ['B']+[project(s,mover,k)for k in lamps]
render(s,a,drive)
