"""11.A  |  The cylinder.  One turn per four bars.
A paper band drives a pair of counter-rotating reels. Separate keys are
plucked at the impulse crossing of each pin, with a decaying vibration.
The trigger data is extracted in musicbox.py. No sound is generated here.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
from paperwork import postlogo,trim
a=args()
zero=9154;period=443;end=zero+period
s=setup('11.A   /   The melody box',zero,end,'100D2D',False,.31)
s.cycles.max_bounces=2
s.render.image_settings.compression=17
house()
static=col('01 | Postal music box')
drum=col('02 | Punched paper')
teeth=col('03 | The comb')
base=col('04 | Orrery')
glass=col('05 | Cloud of unwritten music')
lights=col('06 | Light beyond')
paper=litho('Wrist band','4A304D','CFB0A8','EFD5C1','FFF9EF',.16,(-.4,-.7,.54))
backing=litho('Paper below','221334','877086','C99185','E3B8A6',.081)
tipped=litho('Tips','1D0A34','73354F','FFCA91','FFFFE8',.28,(-.45,-.77,.34))
cobalt=litho('Blunt steel','15152D','173E6E','318ADE','ACE3FB',.22,(-.16,-.35,.8))
slate=alloy('Blued steel','4863A8','0C0B29',.196,.49)
gold=alloy('Wound brass','F0AE74','984532',.157,.39)
vermilion=alloy('Scarlet','FFA287','C9223B',.12,.62)
enamel=litho('Oxford blue','060621','120F2E','29264E','7171BC',.09,(.3,-.63,.41))
scarlet=paint('Cadmium','EA2946')
black=paint('Black ink','150A23')
clay=paint('Inkless','F4E2D4')
fire=paint('Wax core','FF3836',1.68)
marine=paint('String','367CCF')
cuts=json.loads((ROOT/'Timing'/'BrassPins.json').read_text('utf8'))
xstep=.192
r=2.632
xmid=18*xstep
def centre(i):return (i-17.5)*xstep
def where(f):return f/period*TAU
cuts.sort(key=lambda e:(e[0],-e[2]))
barrel=put(obj('The cylinder',c=drum),r=(0,90,0))
axle=obj('The mechanism',None,barrel,drum)
for f in [-10,0,period,period+10]:pin(axle,zero+f,r=(0,0,360*f/period))
m=Mesh()
# Dark core, blade grooves and double milled rim with a bronze lip.
turn(m,[(.06,-4.31,27),(.344,-4.3,33),(.71,-4.23,30),(1.84,-4.13,27),(2.217,-4.1,29),
        (2.531,-4.057,33),(2.573,-3.98,25),(2.586,3.98,33),(2.508,4.07,29),(1.63,4.071,27),(.115,4.286)],n=224)
for sg in [-1,1]:
    turn(m,[(rad0,h*sg,ink)for rad0,h,ink in [
        (r-.11,3.905,30),(r+.035,3.905,29),(r+.096,3.983,33),(r+.096,4.051,21),
        (r+.06,4.082,8),(r+.07,4.118,33),(r-.024,4.152,33),(r-.086,4.15,20),
        (r-.232,4.151,29),(r-.243,4.192,21),(r-.307,4.198,27),(r-.608,4.198,33),
        (r-.646,4.247,29),(r-1.089,4.257,34),(r-1.247,4.31,27),(1.2,4.35,33),
        (.894,4.37,29),(.706,4.48,33),(.466,4.481,21),(.358,4.655,33),(.196,4.721,29),(.04,4.742,21)]],n=144)
    for j in range(128):
        t=TAU*j/128
        m.box(at(t,r+.109,3.975*sg),(.064,.037,.09),29 if j%4 else 7,roll(j*360/128,'Z'))
        m.box(at(t,r-.414,4.204*sg),(.027,.201 if not j%8 else .386,.032),29 if j%4 else 3,roll(j*360/128,'Z'))
        if j%8==0:
            m.cylinder(at(t,1.78,4.246*sg),at(t,1.78,4.308*sg),.067,33,12,cap=14 if sg<0 else 5)
    for i in range(7):
        floorBand(m,(3.463+.009*i)*sg,r-.012,.037,13 if i==0 else 29,.073,25,128)
    for rr,ww,h,img in [(2.178,.025,4.213,3),(1.432,.031,4.292,13),(1.25,.017,4.357,3),(.75,.036,4.487,7)]:
        floorBand(m,h*sg,rr,ww,img,.021,33)
m.done('1  |  Engine turned rims',axle,drum)
# Rigidly wound paper. Each rectangular tile with a hole is a 16-segment inscribed annulus.
m=Mesh()
def aperture(m,theta,x,half,h0,radius):
    loc=[];g=[];w0=h0*r
    for j in range(16):
        t=TAU*j/16;u,v=cos(t),sin(t);d=max(abs(u),abs(v))
        p=at(theta+u*radius/r,r,x+v*radius)
        e=at(theta+h0*u/d,r,x+v*half/d)
        loc.extend([e,p,at(theta+u*radius/r,r-.057,x+v*radius)])
    for j in range(0,48,3):
        k=(j+3)%48;g.extend([(j,k,k+1,j+1),(j+1,k+1,k+2,j+2)])
    m.push(loc,g,[paper,backing]*16)
theta=pi/64
lookup={(round(hit/443*64),index):(weight,voice) for hit,index,weight,voice in cuts}
for j in range(64):
    t=-TAU*j/64
    for i in range(36):
        x=centre(i)
        if (j,i) in lookup:
            aperture(m,t,x,xstep/2,theta,.071)
        else:
            # keep the winding continuous with the pierced tiles
            v=[at(t+k*.5*theta,r,x+side*xstep/2)for k in range(-2,3) for side in [-1,1]]
            m.push(v,[(k,k+2,k+3,k+1)for k in range(0,8,2)],paper)
    for sg in [-1,1]:
        x=(3.94+xmid)/2*sg
        aperture(m,t,x,(3.94-xmid)/2,theta,.094)
        for z in [3.53,3.868]:
            m.ring((0,0,z*sg),X,Y,r+.001,r+.004,17 if sg==1 else 11,6,t-pi/2-theta,t-pi/2+theta,.012,17 if sg==1 else 11)
    # The register marks follow the music, not world time
    if j%2==0:
        for sg in [-1,1]:
            for k in range(17):
                x=sg*(k*.192+.102)
                m.cylinder(at(t,r+.002,x),at(t,r+.003,x),.008 if j%8 else .012,13 if j%8 else 11,6)
for n in range(5):
    for sg in [-1,1]:
        z=sg*(.566+.579*n)
        floorBand(m,z,r+.003,.002,11 if sg>0 else 17,.009,11 if sg>0 else 17,328)
m.done('2  |  Perforated card',axle,drum)
pins=Mesh()
for hit,index,weight,voice in cuts:
    t=-where(hit);x=centre(index)
    foot=at(t,r-.06,x);top=at(t,r+.138,x)
    pins.cylinder(foot,top,.048,30 if voice else 33,10,.038,cap=7)
    pins.cylinder(at(t,r+.088,x),at(t,r+.143,x),.064,slate if voice else 21,11,.061,cap=5 if voice else 4)
    orb(pins,at(t,r+.145,x),.035,5 if voice else fire,.496,3,8)
pins.done('3  |  '+str(len(cuts))+' pins from sound',axle,drum)

# In each of the two banks a pin first bends a blade down then releases it.
tines=[];strikeAt=[];flames=[]
for i in range(36):
    x=centre(i)
    voice=i>=16
    sig=5 if voice else 4
    active=[(f,w) for f,l,w,v in cuts if l==i]
    events=[(f+b*period,w)for f,w in active for b in (-1,0,1) if -48<=f+b*period<=period+20]
    stem='Tooth %02d'%(i+1);u=2.133
    glow=shimmer(stem+' signal',[zero+f for f,w in sorted(events)],'89EEFF' if voice else 'FF3241',.19,3.49,2,9)
    b=Mesh()
    b.box((0,1.012,0),(.146,2.096,.071),30 if voice else gold)
    b.box((0,.081,0),(.16,.271,.12),slate)
    b.box((0,u-.117,.012),(.106,.31,.105),tipped)
    b.box((0,u+.025,.016),(.111,.074,.068),glow)
    b.box((0,1.011,.037),(.081,1.954,.002),24 if voice else 29)
    b.box((0,.173,.067),(.097,.153,.019),sig)
    length=.351+1.401*i/36
    b.box((0,(u-length)*.5+length,.041),(.019,u-length,.011),glow)
    for k in range(1+(i+1)%4):
        b.box((0,.354+.044*k,.041),(.115,.021,.01),glow)
    b.box((0,1.87,.047),(.121,.043,.025),glow)
    o=b.done(stem,c=teeth,bevel=.0091);o.location=(x,-4.88,0)
    for f in sorted(set([0,period]+[hit+j for hit,w in events for j in range(-6,23)if -8<=hit+j<=period+10])):
        a0=0
        for hit,w in events:
            d=f-hit
            if -5<=d<=0:a0-=2.87*norm(d,-5,0)**1.35
            if 0<d<22:a0-=(2.87*math.cos(d*(1.21+i*.012))+1.43*w*math.sin(d*1.617))*math.exp(-.151*d)
        pin(o,zero+f,r=(a0,0,0))
    tines.append(o)
    strikeAt.append((0,u+.017,.076))
    flames.append(glow)
# Two wire racks isolate the rows of resonating teeth from the lower train of gears.
b=Mesh()
b.box((0,-4.913,-.317),(7.664,.834,.489),enamel)
b.box((0,-5.16,-.04),(7.448,.518,.109),28)
b.box((0,-5.296,.037),(7.527,.133,.055),33)
b.box((0,-4.813,-.083),(7.394,.239,.117),slate)
for i in range(36):
    x=centre(i)
    b.cylinder((x,-5.102,0),(x,-5.102,.062),.066,33,14,.058,cap=29)
    b.box((x,-5.102,.061),(.016,.099,.01),black,roll(91*i,'Z'))
    b.box((x,-5.336,-.317),(.061,.054,.336),31)
    b.box((x,-5.345,-.311),(.033,.052,.158),flames[i])
for sg in [-1,1]:
    x=4.14*sg
    b.box((x,-3.56,-.389),(.711,3.7,.943),21)
    b.box((x,-3.818,.082),(.57,3.076,.122),27)
    b.box((x,-3.993,.147),(.5,2.609,.053),33)
    for j in range(19):
        y=-5.16+j*.124
        if j%3==1:b.box((x,y,.188),(.353,.067,.044),27)
        b.box((x+sg*.346,y,-.357),(.116,.027,.534),33 if j%2 else 27)
    b.box((x,-.807,-2.796),(.937,7.581,.792),21)
    b.box((x,-.807,-3.178),(.967,7.53,.106),33)
    b.box((x+sg*.414,-.872,-2.84),(.168,7.479,.167),27)
    x=sg*4.917
    b.cylinder((x-sg*.433,0,0),(x+sg*.53,0,0),.427,30,48)
    b.box((x-.05*sg,0,-1.576),(.284,1.373,3.117),28)
    b.box((x+.109*sg,0,-1.576),(.049,1.079,3.098),enamel)
    b.cylinder((x-.193,0,0),(x+.193,0,0),.794,29,64,cap=33)
    for y in [-.389,.389]:
        b.box((x+.143*sg,y,-1.564),(.034,.044,1.591),33)
    for j in range(8):b.box((x+.142*sg,0,-2.4+j*.236),(.03,.455,.044),4 if sg<0 else 5)
b.box((0,0,-3.34),(9.405,6.344,.58),27)
for j in range(12):b.box((0,2.73-j*.491,-3.03),(8.8,.195,.052),31)
b.box((0,-3.104,-3.195),(9.168,.335,.34),21)
b.box((0,-3.29,-3.248),(9.168,.043,.062),29)
b.box((0,3.072,-2.979),(9.037,.559,.379),21)
b.done('4  |  Seat and spring housing',c=static,bevel=.021)
# A second reel and a double-pole governor on each side
for sg in [-1,1]:
    for ix,z0 in enumerate((0,-1.841)):
        rad0=1.06 if ix==0 else .82
        h=put(obj('Gear mount',c=base),(sg*5.344,0,z0),(0,90*sg,0))
        gear=obj('Tempo wheel',None,h,base)
        for d in [0,period]:pin(gear,zero+d,r=(0,0,d/period*720*(1 if not ix else -1.292)*sg))
        b=Mesh()
        floorBand(b,.086,rad0-.16,.192,33,.225,slate,128)
        floorBand(b,.103,rad0-.093,.031,19,.033,29)
        b.cylinder((0,0,-.152),(0,0,.152),.307,33,48,cap=21)
        for j in range(10):
            t=TAU*j/10
            b.bar(at(t,.236),at(t,rad0-.141),.103,33)
        cols=36 if not ix else 28
        for j in range(cols):b.box(at(TAU*j/cols,rad0-.019),(.096,.169,.169),tipped,roll(360*j/cols,'Z'))
        b.done('Flywheel',gear,base)
        b=Mesh()
        b.cylinder((0,0,.145),(0,0,.211),.223,27,18,cap=29)
        b.box((0,0,.219),(.273,.045,.045),black)
        b.done('Fixed bearing',h,base)
from unspool import station
station(static,glass,enamel,paper,flames,zero)
softboxes(lights)

plan=[
 # Time, code, lens, start and end position, start and end aim, bank
 (0,'A  |  Perforation',(72,35),(3.704,-3.258,.312),(2.057,-6.244,2.366),(3.695,-2.612,.009),(2.119,-2.45,.795),(-68,-27)),
 (27,'B  |  Pins',(47,22),(-3.35,-3.92,.746),(-.76,-4.389,1.917),(-1.46,-2.71,.522),(.363,-2.68,.253),(11,33)),
 (55,'C  |  Keys',(22,31),(2.211,-3.854,.274),(-1.126,-6.991,.468),(.668,-2.782,0),(-2.341,-2.763,.221),(-7,17)),
 (96,'D  |  At the hammer',(24,31),(-2.788,-4.345,2.14),(.238,-5.457,7.734),(-2.264,-2.953,.075),(.417,-2.107,.223),(-39,5)),
 (145,'E  |  Reel',(36,28),(-8.06,-2.277,.482),(-9.052,-5.126,4.045),(-5.431,-.069,-.46),(-2.802,-.689,-.915),(-11,-87)),
 (166,'F  |  Box',(28,23),(-7.036,-8.74,3.193),(-6.918,-11.821,6.178),(-.422,-.408,-.164),(.388,-.568,-.313),(13,-9)),
 (194,'G  |  Two chambers',(42,43),(4.76,-14.021,7.022),(15.177,-5.599,-.286),(.57,-.418,-.132),(1.547,-.421,-.051),(-22,45)),
 (276,'H  |  Name in red',(45,31),(-3.339,-4.326,.779),(-.286,-5.953,3.781),(-2.092,-2.704,.072),(-2.383,-1.903,.29),(-13,-38)),
 (318,'I  |  Missing in blue',(36,22),(3.555,-3.81,1.624),(.973,-5.034,.842),(1.791,-2.721,.565),(2.306,-2.811,.098),(26,7)),
 (360,'J  |  The governor',(28,24),(7.557,-3.564,-2.63),(9.926,-2.931,3.581),(5.273,-.137,-1.273),(5.171,.273,0),(19,127)),
 (387,'K  |  What the paper holds',(38,26),(6.714,-10.272,7.927),(.053,-3.014,5.174),(-.062,-.567,-.104),(-.01,-1.189,1.964),(-11,21)),
 (429,'L  |  Inside a note',(36,62),(-2.263,-1.363,4.298),(-3.668,-.342,2.963),(-2.938,-.059,2.612),(-3.694,.034,2.623),(14,0)) ]
for i,info in enumerate(plan):
    when,n,lens,p0,p1,t0,t1,bank=info
    def move(f,t):
        u=brake(t,.39,.16)
        if i==6:
            # Camera rotates across the entire print so the two channels appear to cross
            u=brake(t,.19,.31)
            spot=mixv(p0,p1,u)
            spot+=V((2.46,-3.82,1.916))*sin(u*pi)
        else:spot=mixv(p0,p1,u)
        aim=mixv(t0,t1,u)
        return spot,aim,mix(*bank,u),mix(*lens,u)
    cam=camera(n,zero+when,zero+plan[i+1][0]if i+1<len(plan)else end,move,1)
    if i in (0,1,2,3,7,8,9,11):
        cam.data.dof.use_dof=True
        cam.data.dof.aperture_fstop=[.94,.65,.63,.66,.7,.6,.8,.4,.45,.43,.68,.43][i]
        cam.data.dof.aperture_blades=8
        for f in range(zero+when-1,(zero+plan[i+1][0] if i+1<len(plan)else end)+1):
            p,target,_,_=move(f,stretch(f,zero+when,zero+plan[i+1][0] if i+1<len(plan)else end))
            cam.data.dof.focus_distance=(p-target).length
            cam.data.dof.keyframe_insert('focus_distance',frame=f)
if a.mode=='Plates':
    assign=[paint('Separation '+str(n),k) for n,k in enumerate(['FF0000','00FF00','0000FF','000000'])]
    for o in s.objects:
        if o.type!='MESH':continue
        home=o.users_collection[0]
        ix=0 if home in [static,base] else 1 if home==drum else 2 if home==teeth else 3
        o.data.materials.clear();o.data.materials.append(assign[ix])
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0,0,0,1)
    s.cycles.max_bounces=0
def track(f):
    loc=[project(s,tines[i],strikeAt[i]) for i in range(36)]
    return [s.camera.name[:1],*loc,project(s,barrel,(0,0,5.617)),project(s,barrel,(0,0,-5.617))]
render(s,a,track)
