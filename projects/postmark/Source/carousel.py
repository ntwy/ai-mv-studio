"""POSTMARK / 04: Twelve prints in a clockwork theatre.
Cameras, revolving horses, pendants, crown, handrail and five lamp circuits are separate.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from printshop import *
a=args();A,B=2951,3838;d=B-A
s=setup('04 | The little paper theatre',A,B,'100A27',blur=.275)
house();rng=random.Random(1366)
cSet=col('01 | Rosewood stage')
cRing=col('02 | Counter-rotating gallery');cLift=col('03 | Twelve lift rods')
cPup=col('04 | Etched paper silhouettes');cHat=col('05 | Porcelain canopy')
cSpark=col('06 | Chimes');cAround=col('07 | Star fields')
cLum=col('08 | Bulbs');cWars=col('09 | Moon, sun and orbiting letters')
cShake=col('10 | Overhead instruments')
rig=obj('01  |  Lower platform',c=cSet);camHead=obj('02  |  Crown',c=cHat)
tower=obj('03  |  Lantern gallery',c=cRing);chime=obj('04  |  Inner swings',c=cSpark)
cap=obj('05  |  Sky clock',c=cWars)
TURN=60*60/130
def rate(f):
    t=(f-A)/TURN
    return t*12.85+30*smooth(t,6.2,8.0)+42*smooth(t,11,13)-16*smooth(t,14,19)+38*smooth(t,26,29.7)
def phase(f,j=0):return rad(rate(f)+30*j)
def bounce(f,j=0):
    t=(f-A)/TURN
    return 1.63+.363*sin(pi*(t*.532+j*.3-.25))+.076*sin(pi*t*1.062)
for f in range(A-1,B+2,3):
    k=rate(f)
    pin(rig,f,r=(0,0,k));pin(camHead,f,r=(0,0,-k*.61))
    pin(tower,f,r=(0,0,-k*.416));pin(chime,f,r=(0,0,k*.27))
    pin(cap,f,r=(0,0,k*.75))
softboxes(cShake)
def pigments():
    litho('Night enamel','090824','171137','342970','8A83DB',.14)
    litho('Velvet','130925','791D46','BD2146','F96276',.09)
    litho('Oxide','140F32','4F2452','B25C55','FFDB92',.18)
    litho('Salt','482158','CB98B0','F8E7CC','FFFFD2',key=(-.27,-.14,.91))
    litho('Dull Brass','2B1237','C15D45','FFCE89','FFF3B8',.28)
    litho('Washed blue','1E1043','58428A','629AE2','AEE1FF',.19)
    paint('Lunar ash','FFEDC7',1.07)
    paint('Cyan ink','566FC7',.67)
    paint('Lacquer red','BE1239',.81);paint('Dusk','250926')
    alloy('Rose brass','FFCC8C','DA7041',.146,.32)
    alloy('Galvanized','B4D9FF','352456',.17,.34)
    for i,(cc,tint,pwr) in enumerate([('Ice','FFE7C4',1.90),('Ruby','FE395B',1.56),('Moon','9BDFFF',1.57),('Footlights','FFCF72',1.91),('Glow','FFE8C0',2.31)]):
        shimmer(cc,[A+round(TURN*j)for j in range(i%3-3,34,2 if i<3 else 1)],tint,.61 if i>0 else 1.02,pwr,3,23 if i<3 else 15)
pigments()
for n,pow0,xyz,cc in [('Dawn',312,(-8,-9,6),'FFD8A4'),('Aster',710,(3,5,9),'AAACFF'),('Vermilion',334,(8,-6,7),'FF9997'),('Through the roof',290,(-3,8,10),'FFF2D9')]:
    sun(n,xyz,(0,0,1.7),cc,pow0,'AREA',7.3)
def flange():
    m=Mesh()
    turn(m,[(.01,-1.65,0),(3.84,-1.69,'Oxide'),(4.44,-1.52,'Velvet'),(4.87,-1.16,'Rose brass'),(5.01,-1.13,13),(5.02,-1.07,'Dull Brass'),(5.74,-.81,'Oxide'),(5.82,-.76,'Rose brass'),(5.857,-.69,'Night enamel'),(5.85,-.29,'Dull Brass'),(5.96,-.22,13),(5.96,-.129,'Rose brass'),(5.88,-.087,20),(5.84,.0,'Night enamel'),(.001,.0)])
    for rr,wd,col0 in [(5.78,.042,'Ice'),(5.65,.024,29),(5.12,.018,'Dull Brass'),(4.8,.05,13),(4.7,.019,'Rose brass'),(3.84,.016,33),(3.76,.026,9),(3.63,.046,'Oxide'),(2.71,.024,'Ice'),(2.65,.079,'Rose brass')]:
        floorBand(m,.018,rr,wd,col0)
    for i in range(96):
        t=i*TAU/96
        r=at(t,5.886,-.489)
        m.cylinder(r-radial(t)*.076,r+radial(t)*.011,.112,'Rose brass',12,cap=13)
        orb(m,r+radial(t)*.027,.080,['Ice','Ruby','Footlights'][i%3],steps=4,n=8)
        m.box(at(t,5.438,.019),(.032 if i%4 else .136,.194 if i%4 else .349,.023),[29,12,29,6][i%4],roll(math.degrees(t),'Z'))
        if i%2:
            x=at(t,4.443,.012);y=at(t+.037,4.06,.019);u=at(t-.037,4.06,.019);w=at(t,3.867,.019)
            m.face((x,y,w,u),'Velvet'if i%4==1 else 'Washed blue')
    for i in range(24):
        t=i*TAU/24
        m.cylinder(at(t,5.5,-.83),at(t,4.8,-1.37),.044,33)
        orb(m,at(t,4.91,-1.33),.141,29)
    m.done('Ivory and mother of pearl / stage',rig,cSet)
    o=Mesh()
    turn(o,[(.001,0,20),(2.61,.002,27),(2.66,.102,'Rose brass'),(2.6,.133,'Velvet'),(2.5,.409,33),(2.236,.441,0),(2.23,2.92,33),(2.42,2.96,'Velvet'),(2.645,3.109,33),(2.59,3.22,20),(.03,3.26)])
    for j in range(20):
        t=j*TAU/20
        mod=roll(math.degrees(t),'Z')
        o.box(at(t,2.237,1.714),(.572,.053,2.356),['Night enamel','Velvet',20,'Oxide'][j%4],mod)
        o.cylinder(at(t+.151,2.276,.398),at(t+.151,2.276,2.937),.03,'Rose brass',8)
        o.box(at(t,2.285,1.695),(.416,.016,2.143),0,mod)
        o.box(at(t,2.303,1.695),(.345,.009,2.044),[20,'Velvet'][j%2],mod)
        for z0 in [.89,2.50]:orb(o,at(t,2.314,z0),.05,'Moon'if j%2 else 'Ruby',1.44,4,8)
        sparkle(o,at(t,2.324,1.67),.14,'Dull Brass',.33,3.8,4,mod)
    o.done('Looking glass organ',tower,cRing)
flange()

def horses():
    dishes=json.loads((ROOT/'Timing/Marionettes.json').read_text('utf-8'))
    mt=[lithoprint(n,dishes[e]['file'],emboss=True,light=.788)for n,e in [('羊 / ivory ink','P61'),('狼 / wine ink','P62')]]
    m=Mesh();pups=[]
    for i in range(12):
        iswolf=i%2;actor=dishes[['P61','P62'][iswolf]];word=['Lamb','Wolf'][iswolf]
        t=TAU*i/12;pose=i//2;u=tangent(t);r=radial(t)
        shape=mount(actor,pose,word+' / '+str(pose+1),mt[iswolf],'Rose brass',.00430 if iswolf else .00412,.064)
        pillar=obj('Lift %02d'%(i+1),None,rig,cLift);put(pillar,at(t,4.79),(0,0,i*30))
        trap=obj('Pump %02d'%(i+1),None,pillar,cLift)
        puppet=obj(word+' %02d'%(pose+1),shape,trap,cPup)
        pups.append(puppet);puppet.location=(0,-.147,0)
        flag=Mesh();flag.cylinder((0,0,-.291),(0,0,.343),.080,'Dull Brass',14)
        for z in [-.29,.31]:flag.cylinder((0,0,z-.041),(0,0,z+.041),.096,'Rose brass',12)
        flag.done('Crank / '+word,trap,cLift)
        for f in range(A-1,B+4,4):
            psi=pi*((f-A)/TURN*.532+i*.3-.25)
            fall=norm(f-A,773+abs(4-i)*5,847+abs(4-i)*5)**2.13
            pin(trap,f,(0,0,bounce(f,i)-fall*1.375),(0,(1 if iswolf else -1)*(7.64*cos(psi)+1.3)+fall*(77 if not iswolf else -66),0))
        # Actual helicoidal gilt trim and turned ends
        ctr=at(t,4.79)
        m.cylinder(ctr,ctr+Z*3.406,.053,'Rose brass',14)
        v0=ctr+u*.057
        for j in range(1,161):
            ph=j*.47
            v1=ctr+u*cos(ph)*.054+r*sin(ph)*.054+Z*(j*3.4/160)
            m.bar(v0,v1,.018,6 if i%3 else 10);v0=v1
        for sg in (-1,1):
            z0=1.683+sg*1.674
            for base,top,w1,w2,c in [(0,.12,.227,.222,33),(.12,.179,.186,.156,29),(.179,.314,.149,.065,'Oxide')]:
                m.cylinder(ctr+Z*(z0-sg*base),ctr+Z*(z0-sg*top),w1,c,18,w2)
            orb(m,ctr+Z*(z0-sg*.328),.097,'Ruby'if i%2 else 'Moon')
    m.done('Twelve helical posts',rig,cLift)
    return pups
puppets=horses()
def canopy():
    m=Mesh()
    turn(m,[(.002,3.22,'Night enamel'),(5.267,3.22,0),(5.587,3.243,'Dull Brass'),(5.64,3.304,'Velvet'),(5.671,3.43,33),(5.7,3.47,'Night enamel'),(5.67,4.005,33),(5.61,4.101,20),(5.483,4.105,0),(4.02,4.251,0),(.748,5.718,13),(.497,6.03,33),(.142,6.114,29),(.012,6.592,33)])
    n=24
    for j in range(n):
        a=TAU*j/n;b=TAU*(j+1)/n;t=(a+b)*.5
        colors=[['Velvet','Salt',21],['Night enamel','Velvet',20]][(j//2)%2]
        c=['Velvet','Salt','Velvet','Night enamel'][j%4]
        # Pleats with a parabolic edge: held by brass ribs.
        for band in range(7):
            for part in range(6):
                def p(v,w):
                    rr=5.635-4.83*v
                    return at(mix(a,b,w),rr,4.12+.83*v+1.032*v*v+.093*sin(w*pi))
                m.face([p(band/7,part/6),p(band/7,(part+1)/6),p((band+1)/7,(part+1)/6),p((band+1)/7,part/6)],c)
            m.cylinder(p(band/7,0)+Z*.021,p((band+1)/7,0)+Z*.021,.028,33,7)
        m.cylinder(at(a,5.635,4.12),at(a,5.768,4.2),.035,29,8)
        orb(m,at(a,5.769,4.2),.098,'Footlights',1.4,5,10)
        r=at(t,5.687,3.728);rot=roll(math.degrees(t),'Z')
        m.box(r,(1.256,.037,.408),[20,'Velvet'][j%2],rot)
        m.box(r+radial(t)*.036,(1.191,.039,.341),'Night enamel',rot)
        for off in (-.531,-.403,.403,.531):
            orb(m,at(t,5.793,3.728,off),.041,'Footlights',1.21,5,7)
        sparkle(m,r+radial(t)*.135,.132,'Moon'if j%2 else 'Ice',.31,1.06,4,rot)
        for k in (-1,1):sparkle(m,at(t,5.797,3.728,k*.234),.065,'Oxide',.21,1.5,4,rot)
        # Under the eaves, swags carrying three layers of coloured lacquer.
        for k in range(16):
            u=k/16;v=(k+1)/16
            for offset,h0,h1,ink in [(0,3.262,2.993,13),(.011,3.268,3.037,29),(.016,3.281,3.074,'Night enamel')]:
                m.face([at(a+(b-a)*f,5.67+offset,h0-(h0-h1)*sin(pi*f)*v0)for f,v0 in [(u,0),(u,1),(v,1),(v,0)]],ink)
            if k%2==0:
                orb(m,at(mix(a,b,u),5.698,3.252-.285*sin(pi*u)),.035,'Ruby'if j%3 else 'Ice',1,4,6)
        m.bar(at(t,5.646,3.22),at(t,5.646,2.83),.012,33)
        sparkle(m,at(t,5.693,2.814),.065,'Ice',.34,1.8,4,rot)
    turn(m,[(.74,6.026,'Rose brass'),(.84,6.077,'Night enamel'),(.845,6.307,29),(.75,6.353,13),(.01,6.414,33)])
    orb(m,(0,0,6.456),.241,'Glow',1.11,7,14)
    m.cylinder((0,0,6.68),(0,0,7.242),.035,33,12)
    m.done('Striped tent and shade',camHead,cHat)
    dial=Mesh()
    dial.ring((0,0,7.456),X,Z,.547,.584,33,54,solid=.063,side=13)
    dial.ring((0,0,7.456),X,Z,.628,.646,6,54)
    sparkle(dial,(0,0,7.456),.437,'Ice',.335,1,8,deep=.052)
    dial.done('The compass above the tent',chime,cSpark)
canopy()

def cage():
    # The toy is already inside a birdcage. Its bars descend on the second waltz.
    shutter=obj('The cage falls',c=cAround)
    m=Mesh();n=32
    for j in range(n):
        t=j*TAU/n;r=7.42
        m.cylinder(at(t,r,-2.36),at(t,r,5.0),.039 if j%4 else .074,'Oxide',9)
        m.cylinder(at(t,r,-1.99),at(t,r,-1.31),.083,'Rose brass',9)
        m.cylinder(at(t,r,4.64),at(t,r,5.04),.084,'Rose brass',9)
        if j%2==0:
            def pole(u):return at(t,r*math.cos(u),5+4.5*sin(u))
            for i in range(9):
                m.cylinder(pole(i*pi/18),pole((i+1)*pi/18),.037,33,8)
        orb(m,at(t,7.46,-1.395),.099,'Dull Brass',1.42)
        orb(m,at(t,7.46,4.568),.084,'Ruby',1.31)
    for z,r,w in [(-2.12,7.43,.155),(-1.996,7.412,.052),(4.92,7.43,.132),(5.03,7.424,.05),(8.17,5.23,.06),(9.36,1.84,.11)]:
        floorBand(m,z,r,w,33,.11,29)
    orb(m,(0,0,9.48),.342,33)
    m.ring((0,0,10.14),X,Z,.484,.561,33,48,solid=.112,side=29)
    m.cylinder((0,0,10.438),(0,0,27),.037,33)
    m.done('Thirty-two bars',shutter,cAround)
    for fr in range(A-2,B+5,3):
        k=fr-A;t=norm(k,334,400)
        c=sat((k-400)/24)
        z=13.1*(1-t**2.38)+(.414*math.exp(-3.96*c)*abs(sin(1.95*pi*c))if k>=400 else 0)
        pin(shutter,fr,(0,0,z),(0,0,.087*k-11))
    return shutter
bars=cage()
def dome():
    m=Mesh()
    for i in range(1480):
        t=rng.uniform(-pi,pi);r=rng.uniform(8.3,24.23);z=rng.uniform(-9.8,15.78)
        if i<15:
            r=9.063;z=rng.uniform(-2.,8.71)
        p=at(t,r,z)
        x=rng.random()**6*.069+.0077
        if i%29==1:sparkle(m,p,x*3,'Ice'if i%2 else 29,.103,1.69,4,roll(math.degrees(t),'Z'))
        else:
            m.face([p+v*x for v in [Z,tangent(t),-Z,-tangent(t)]],rng.choice(['Moon','Ruby',6,7,10]))
    m.done('Outer dust / musical snow',c=cAround)
    m=Mesh()
    for i in range(24):
        t=i*TAU/24;r=9.61-.7*math.cos(i*2.915)*.546;z=5.14-3.067*math.sin(i*3.519+.462)
        M=roll(math.degrees(t),'Z')
        m.cylinder(at(t,r,z+.08),at(t,r,14.11),.009,29,5)
        sparkle(m,at(t,r,z),.112+.114*abs(sin(i*5.1)),[6,29,7][i%3],.32,1.81,4,M)
        if i%2==0:
            m.ring(at(t,r,z),tangent(t),Z,.426,.449,33,40,solid=.042,side=6)
    m.done('Stolen wishes',chime,cSpark)
    for j in range(4):
        color='P64_Dawn.png' if j==0 else 'P63_Moon.png'
        skybox('Scenery '+str(j),color,31,-1.7,cAround,j*90-45,j*90+45,.43 if j else .68,n=48)
    m=Mesh()
    for j in range(8):
        z=2.62*j-9.8
        floorBand(m,z,25.8,.04,29,.085,11,n=168)
    for i in range(72):
        t=i*TAU/72
        m.cylinder(at(t,25.4,-11.0),at(t,25.4,16.343),.061,0,7)
    for z0 in (-12.096,8.696):
        floorBand(m,z0,30.89,.096,0,.121,'Oxide',228)
        floorBand(m,z0-.141,30.837,.093,6,.036,'Oxide',228)
    for j in range(4):
        t0=TAU*j/4+pi/4
        m.cylinder(at(t0,30.863,-12.18),at(t0,30.863,8.78),.321,0,14)
        m.cylinder(at(t0,30.546,-12.18),at(t0,30.546,8.78),.046,6,10)
    m.done('Backdrop supports',c=cAround)
dome()
def moon():
    t=rad(169);cen=at(t,14.64,5.284);right=-tangent(t)
    holder=put(obj('The distant moon',c=cWars),cen,(0,0,-11))
    # High-resolution printed surface on a genuinely solid suspended disc.
    r=4.2;p=next((ROOT/'Art').glob('P68_*.png'),None)
    m=Mesh()
    m.cylinder((0,.014,0),(0,.161,0),4.205,'Dull Brass',144,cap='Lunar ash')
    if p:
        texture=lithoprint('Sea of rains',p.name,.947)
        vs=[(r*cos(i*TAU/172),0,r*sin(i*TAU/172))for i in range(172)]
        uv=[(.5+x*.426/r,.5+z*.426/r) for x,y,z in vs]
        me=printedBackdrop('Moon print',1.,1.,texture,vs,uv)
        obj('Lunar engraving',me,holder,cWars)
    for j in [4.242,4.41,5.435,5.467]:
        m.ring((0,.055,0),X,Z,j,j+.0153,6,140,solid=.03,side=29)
    for j in range(112):
        x=TAU*j/112
        v=V((sin(x),0,cos(x)))
        m.cylinder(v*4.62,v*(4.93+(j%7==0)*.417),.013 if j%7 else .053,'Ice',6)
    m.done('Copper lunar plate',holder,cWars)
    eclipse=Mesh()
    eclipse.cylinder((0,-.21,0),(0,-.061,0),4.257,'Oxide',148,cap=2)
    eclipse.ring((0,-.222,0),X,Z,4.228,4.263,'Ruby',164)
    dark=eclipse.done('Eclipse / lid',holder,cWars)
    for f in range(A-2,B+3,4):
        t=f-A
        pin(dark,f,(32.365*(1-smooth(t,401,662))+.041,-.19,-1.31+1.283*smooth(t,485,657)))
    return holder
moonobj=moon()
for t0 in [-1,655,676,888]:
    p=at(rad(169),14.64,5.284+(27.31 if t0>655 else 0))
    pin(moonobj,A+t0,p)

cuts=[(0,'A | One revolution'),(53,'B | Below the crown'),(108,'C | The lamb'),(179,'D | Feet above the boards'),(217,'E | Chased'),(282,'F | Eyes'),(332,'G | The lift'),(411,'H | Prison'),(441,'I | Eclipse'),(509,'J | The moon behind the bars'),(588,'K | The last sliver'),(662,'L | The false sunrise'),(730,'M | A turn in the dark'),(780,'N | Pinned'),(837,'O | Vortex'),(887,'---')]
def choreo(i,f,t):
    k=brake(t,.37,.21)
    def u(x,y):return mix(x,y,k)
    def pos(actor,r,start,finish,up,down,aim,shift,c0,c1,l0,l1):
        a=phase(f,actor);o=bounce(f,actor)
        p=at(a+rad(u(start,finish)),u(*r),o+u(up,down))
        v=at(a,4.868,o+u(*aim),u(*shift))
        return p,v,u(c0,c1),u(l0,l1)
    if i==0:return at(rad(u(1,52)),u(.04,6.123),u(11.13,14.38)),(0,0,4.91),u(-31,53),u(42,29)
    if i==1:return at(phase(f,6)+rad(u(-29,13)),u(9.2,6.7),u(-.42,.82)),at(phase(f,6),4.72,u(2.54,1.52),u(.45,-.37)),u(-16,9),u(29,23)
    if i==2:return pos(6,(8.224,7.08),-9,13,.43,-.537,(-.15,.045),(-.441,-.347),12,-8,34,24)
    if i==3:return pos(6,(6.073,6.38),11,-19,-.689,-.46,(-.319,-.183),(-.67,.567),-19,7,31,28)
    if i==4:return pos(5,(7.935,7.256),-28,7,-.479,.093,(.079,-.046),(.516,.34),-17,8,32,26.7)
    if i==5:return pos(5,(6.846,5.903),-13,1.2,.197,.23,(.154,.169),(-.428,-.561),4,-5,39,41)
    if i==6:return at(rad(u(53,-44)),u(8.93,23.74),u(1.525,8.11)),(0,0,u(2,3.72)),u(-13,6),u(31,33)
    if i==7:return at(rad(u(-70,-44)),u(11.17,10.01),u(10.2,11.24)),(0.,.1,7.58),u(17,42),u(53,43)
    if i==8:return V((u(3.35,8.05),u(-3.17,1.679),u(6.04,4.26))),at(rad(169),14.64,5.284)+V((u(4.8,-1.231),0,.5)),u(-14,8),u(39,33)
    if i==9:return V((u(11.502,6.223),u(-7.9,-10.52),u(2.16,1.59))),V((u(3.9,4.89),14,4.58)),u(-8,-12),u(58,76)
    if i==10:return V((u(8.61,4.842),6.48,u(4.725,5.41))),at(rad(169),14.64,5.284)+V((u(-.7,-2.66),0,.55)),u(5,13),u(26,32)
    if i==11:return at(rad(u(137,162)),u(18.67,21.8),u(-.09,1.521)),(1,0,3.41),u(-6,8),u(32,40)
    if i==12:return at(rad(u(135,63)),7.97,u(3.5,1.12)),at(rad(u(164,37)),4.875,1.721),u(9,-21),u(17,21)
    if i==13:return pos(4,(6.212,9.104),3,12,-.071,.164,(-.014,-.592),(-.151,-.432),-17,18,28,37)
    if i==14:return at(rad(u(192,12)),u(6.361,.38),u(12.52,20.56)),(0,0,3.65),u(-26,61),u(25,47)
for i,((f,n),(exit,_)) in enumerate(zip(cuts,cuts[1:])):
    camera(n,A+f,A+exit,lambda f,t:choreo(i,f,t),1)
def track(f):
    return [s.camera.name[0],project(s,puppets[6]),project(s,puppets[5]),project(s,moonobj),project(s,bars,(0,0,10.14)),project(s,puppets[4])]
s.cycles.samples=max(a.samples,26)
s.render.image_settings.compression=34
render(s,a,track)



