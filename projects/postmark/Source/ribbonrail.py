"""09  |  A train whose far end is its own beginning
A train following a closed (2,3) torus knot. Arc length sampling keeps the spacing
of hand rails, lights and sleepers independent of curvature. The twisted local
basis used for every rivet also drives the cameras, letters and projection data.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
from rollingstock import coach
from paperwork import postlogo,icon
a=args();zero=7382;start=zero+83;end=zero+858
s=setup('09   /   Captive',start,end,'080523',False,.315)
s.render.image_settings.compression=26
s.cycles.max_bounces=1;s.cycles.glossy_bounces=1
s.cycles.sample_clamp_indirect=3.2
rng=random.Random(1447)
house()
c1=col('01 | A seamless railway');c2=col('02 | Strips of light')
c3=col('03 | Letters');c4=col('04 | Four sides of a word')
c5=col('05 | Rails on nails');c6=col('06 | Depth and starlight')
c7=col('07 | Prism');c8=col('08 | Passenger')
ice=shimmer('Cold cathode',[zero+v for v in [95,111,166,387,443,499,554,609,637,665,720,774,831]],'9AD8FF',.778,2.57,4,21)
red=shimmer('Emergency',[zero+v for v in [151,166,195,222,277,304,329,355,406,494,554,615,663,715,774,830]],'FF134D',.615,1.91,3,29)
rail=litho('Wash of cold light','10082A','25205A','4153A4','91B6FC',.051,(-.24,.22,.84))
blue=litho('Cobalt glass','08061E','0D1241','243682','5D87EC',.046)
silver=litho('Window metal','0E0C28','36316C','8C85CA','EFBBD3',.146)
rose=litho('Cloth','16092D','500F40','93245C','F56083',.14,(.3,-.4,.74))
border=paint('Round the windows','8F6098')
umber=paint('Car seat stitching','58265D')
neon=paint('Cabin low beam','364298')
nadir=paint('Hollow sky','080521')
# Knotted curve, units in metres. Parameter y below is true distance.
def knot(t):
    r=10.85+5.33*cos(3*t)
    return V((r*cos(2*t),r*sin(2*t),7.1*sin(3*t)))
angles=np.linspace(0,TAU,6145)
pts=np.asarray([tuple(knot(t)) for t in angles])
dist=np.concatenate(([0],np.cumsum(np.sqrt(np.sum(np.diff(pts,axis=0)**2,axis=1)))))
length=dist[-1]
N=57;pitch=length/N
print('Track length',length,'m. Window pitch',pitch,flush=True)
def frame(d):
    t=np.interp(d%length,dist,angles)
    o=knot(t)
    v=(knot(t+.0004)-knot(t-.0004)).normalized()
    x=v.cross(Z).normalized()
    # A full revolution, with three inside-out sections in time with the waltz.
    theta=2*t+.63*sin(3*t-1.341)+.21*cos(6*t+.15)
    u=Quaternion(v,theta)@x
    z=u.cross(v)
    return o,u,v,z
def pos(d,x=0,z=0):
    o,u,v,w=frame(d)
    return o+x*u+z*w
def bend(model,dist0):
    # Work in segment coordinates to keep the pitch exact at every junction.
    memo={};out=Mesh();out.f=model.f;out.sm=model.sm;out.mi=model.mi;vert=[]
    for x,y,z in model.v:
        if y not in memo:memo[y]=frame(dist0+y)
        p,r,f,w=memo[y]
        vert.append(tuple(p+x*r+z*w))
    out.v=vert
    return out
def curved(b,dx,y,z,sx,sy,sz,mat,n=7):
    # Sample a sweep at several stations, including curved normals at the two ends.
    points=[];faces=[]
    for j in range(n+1):
        for a0,b0 in [(-1,-1),(1,-1),(1,1),(-1,1)]:
            points.append((dx+sx*a0*.5,y+sy*(j/n-.5),z+sz*b0*.5))
    for j in range(n):
        for k in range(4):
            start=4*j;u=(k+1)%4
            faces.append((start+k,start+k+4,start+u+4,start+u))
    faces += [(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)]
    b.push(points,faces,mat)
def section(gate,idx):
    a=Mesh();c=Mesh();b=Mesh();r=pitch/2
    def deck(m,x,z,w,h,k,i=7):
        curved(m,x,0,z,w,pitch+.002,h,k,i)
    # Deep blue floor and reflected luminous paint. Exposed metal undercarriage.
    deck(b,0,-1.279,3.145,.19,rail)
    deck(b,0,-1.202,2.62,.074,31)
    deck(a,0,-1.415,2.31,.137,27)
    deck(a,0,1.304,2.821,.126,blue)
    deck(a,0,1.375,2.63,.044,blue)
    for ss1 in (-1,1):
        for ii in (.46,.61,.78,.96,1.13):
            deck(a,ss1*ii,1.428,.064,.061,23,6)
        deck(a,ss1*1.28,1.423,.028,.026,29,7)
        for ii in range(3):
            yy=(ii-1)*pitch*.279
            a.box((ss1*1.109,yy,1.452),(.26,.093,.086),1)
            a.box((ss1*1.083,yy,1.489),(.128,.116,.06),26)
    a.box((0,0,1.439),(.695,1.112,.094),20)
    a.cylinder((0,0,1.456),(0,0,1.532),.298,23,13)
    a.cylinder((0,0,1.511),(0,0,1.538),.226,2,13)
    for k in range(5):
        a.box((0,0,1.543),(.441,.015,.019),silver,roll(k*36,'Z'))
    if idx%3!=0:a.box((0,-.606,1.484),(.494,.106,.053),red)
    deck(a,0,1.228,.52,.052,20)
    for j in range(-6,7):deck(a,j*.036,1.196,.008,.017,1,4)
    for j in range(4):
        y=pitch*(j/4-.375)
        a.box((0,y,-1.57),(2.37,.126,.119),rail)
    for j in [-1,1]:
        def trim(m,x,z,w,h,v,n=7):deck(m,j*x,z,w,h,v,n)
        def post(m,x,y,z,w,l,h,v):m.box((j*x,y,z),(w,l,h),v)
        trim(a,.687,-1.47,.12,.15,silver)
        trim(a,.691,-1.661,.062,.022,neon)
        trim(a,1.27,-1.306,.124,.122,27)
        trim(a,1.537,-.684,.118,.897,20)
        trim(a,1.537,1.011,.118,.528,blue)
        trim(a,1.46,1.185,.202,.179,rail)
        trim(a,1.61,-.541,.044,.37,28)
        trim(c,1.636,-.791,.017,.022,red)
        trim(c,1.623,-.287,.024,.064,19)
        trim(a,1.622,.932,.033,.206,24)
        trim(a,1.632,1.073,.023,.042,21)
        trim(a,1.613,-.986,.023,.067,23)
        for t in [-.992,-1.034,1.129]:trim(a,1.631,t,.018,.023,30)
        trim(a,1.458,.971,.066,.372,20)
        trim(a,1.446,-.131,.133,.059,30)
        trim(a,1.461,.735,.094,.066,30)
        trim(a,1.524,.701,.02,.024,border)
        trim(a,1.524,-.072,.02,.019,border)
        trim(a,1.564,.341,.025,.018,23)
        trim(a,1.457,1.08,.043,.031,silver)
        trim(c,1.426,1.064,.016,.019,10)
        trim(a,.489,1.207,.221,.119,23)
        trim(a,.496,1.143,.189,.045,1)
        curved(c,.493*j,0,1.113,.096,pitch-.23,.027,ice)
        for dx in [-.066,.066]:curved(c,(.494+dx)*j,0,1.101,.016,pitch-.33,.028,9)
        trim(a,1.123,1.2,.23,.112,27)
        for k in range(6):trim(a,1.033+.036*k,1.138,.02,.021,silver,4)
        # Knurled central rail and straps
        trim(a,.927,.934,.049,.041,30)
        trim(a,.953,.917,.009,.014,24)
        trim(a,.803,-1.161,.054,.006,27)
        trim(a,.778,-1.157,.01,.006,10)
        trim(a,.732,-1.158,.012,.006,11)
        for y in [-r,0]:
            post(a,1.533,y,.324,.139,.094,.892,rail)
            post(a,1.609,y,.324,.016,.087,.81,silver)
            post(a,1.456,y,.324,.036,.049,.796,silver)
            post(c,1.432,y,.458,.008,.012,.423,10)
        if gate:
            for sg in [-1,1]:
                y=sg*r*.51
                post(a,1.39,y,-.684,.129,r-.013,.927,23)
                post(a,1.418,y,-.512,.111,r-.028,.452,21)
                for k in [-.427,.427]:
                    post(a,1.466,y+k*r,.318,.144,.149,.941,rail)
                post(a,1.382,y,.311,.075,r*.78,.021,30)
                post(a,1.369,y,.922,.064,r-.013,.225,silver)
                post(c,1.308,y,.917,.013,.144,.066,red)
            post(a,1.322,0,-.055,.049,.041,2.267,30)
        else:
            # Wine velvet cushions, quadrant piping, brass bars
            for x,z,w,h,k in [(1.358,-.907,.356,.412,1),(1.217,-.754,.57,.115,27),(1.23,-.671,.611,.103,rose),(1.421,-.444,.111,.447,rose),(1.401,-.215,.115,.069,25)]:
                curved(a,x*j,0,z,w,pitch-.09,h,k)
            for x,z,w,h,k in [(.93,-.631,.03,.026,umber),(1.36,-.567,.037,.013,26),(1.366,-.239,.021,.013,17),(.983,-.618,.011,.006,21)]:
                curved(a,x*j,0,z,w,pitch-.068,h,k)
            for k in range(5):
                y0=pitch*(k-2)/5
                post(a,1.329,y0,-.464,.014,.014,.306,17)
                post(a,1.143,y0,-.618,.393,.013,.006,25)
            a.cylinder((j*.89,-r,-1.157),(j*.89,-r,1.173),.022,30,9)
            a.cylinder((j*.89,-r,-.759),(j*1.304,-r,-.731),.023,23,8)
            for z in [-1.04,-.659,.874]:a.cylinder((j*.89,-r,z),(j*.89,-r,z+.05),.03,29,10)
        # The triangular moulding matches the seven grips in AE chapter 08.
        for k in range(5):
            y=pitch*((k+.5)/5-.5);x=j*.927
            post(a,.943,y,1.013,.018,.042,.193,silver)
            x0=x+sin(k*.75+idx*1.26+j)*.045
            a.bar((x,y,.926),(x0,y,.659),.031,27,.043)
            a.bar((x-j*.014,y,.933),(x0-j*.017,y,.655),.006,silver,.041)
            a.cylinder((x0,y-.031,.649),(x0,y+.031,.649),.028,29,8)
            loop=[(x0,y,.644),(x0,y-.092,.488),(x0,y-.074,.469),(x0,y+.074,.469),(x0,y+.091,.488),(x0,y,.644)]
            for n0,n1 in zip(loop,loop[1:]):a.cylinder(n0,n1,.014,23,6,cap=False)
            a.bar((x0,y-.071,.483),(x0,y+.074,.483),.004,border)
    return a,b,c
for j in range(N):
    model=section(j%4==2,j)
    for k,obj0 in enumerate(model):
        nm=['Compartments','Floor','Arc lamps'][k]+' %02d'%(j+1)
        bend(obj0,j*pitch).done(nm,c=c1 if k<2 else c2)

# Angular enclosure. Take the mail train from chapter twelve and place four units
# nose to tail along the boundaries of the printed character. Arrow of motion is -Y.
booth=V((0,173,0));square=put(obj('Composing stick   /   口',c=c4),booth)
walls=[];impact=[177,182,188,194]
for j in range(4):
    pivot=put(obj('Joint '+str(1+j),par=square,c=c4),r=(0,-90*j,0))
    train=coach('Lock '+str(1+j),c4,True,True);train.parent=pivot
    train.rotation_euler.z=-pi/2
    walls.append(train)
    for f in range(126,388):
        time=f-impact[j]
        off=(max(0,-time)*.458)**1.17 if time<=0 else -.153*sin(.592*time)*math.exp(-.179*time)
        miss=19*smooth(f,318+j*6,392+j*12)**2
        pin(train,zero+f,p=(-4.89+off+miss,.006,-10.963-.078*miss))
    m=Mesh();ink=Mesh()
    for y in [-.752,.752]:
        m.box((0,y,-11.067),(22.38,.13,.17),33)
        ink.box((0,y-.12,-11.154),(22.37,.073,.052),red)
    for ix in range(31):
        m.box((-10.66+.707*ix,0,-11.281),(.153,2.27,.21),23)
    for z,mat,r in [(-11.422,20,.065),(-11.653,11,.023),(-11.712,24,.016),(-11.777,17,.063)]:
        ink.box((0,-1.156,z),(22.79,.021,r),mat)
    for k in [-1,1]:
        for dz in [-12.616,-12.771,-13.285]:
            ink.bar((-13.42,k*.9,dz),(13.42,k*.9,dz),.011,border)
    for ix in range(19):
        x=(ix-9)*1.228
        ink.face([(x,-1.161,-11.76),(x+.677,-1.161,-11.76),(x+.54,-1.161,-12.03),(x-.137,-1.161,-12.03)],3 if ix%2 else 28)
    for x in [-11.28,11.28]:
        m.box((x,-1.192,-11.32),(.918,.234,.932),28)
        ink.box((x,-1.41,-11.32),(.66,.067,.66),1)
        postlogo(ink,x,-1.479,-11.251,.303,7)
        sparkle(ink,(x,-1.912,-11.31),.912,19,.037,1)
    for b,nm in [(m,'Tie'),(ink,'Rule')]:b.done('09  /  '+nm+'  '+str(j),pivot,c5)
    mark(zero+impact[j],'Shackle '+str(j+1))
# One person. The four locking carriages around 人 are the strokes of 囚.
core=put(obj('Person   /   人',par=square,c=c8),(0,.07,0))
stamp=text3('Inscription   /   人','人',21,10.33,.196,par=core,c=c8,bevel=.014)
put(stamp,(0,.19,.24),(90,0,0))
for t,z in [(185,.0001),(191,.0001),(195,1.24),(199,1.03),(209,1),(221,1),(228,.81),(233,.001),(346,.001)]:pin(stamp,zero+t,scale=z)
# Layers of letterpress rules behind the negative space.
for j in range(5):
    m=Mesh();nn=j
    for k in range(4):
        r=roll(k*90);x=-12.62-j*.274
        m.box(r@V((0,0,x)),(-2*x,.047,.052 if j<2 else .021),[19,13,10,1,12][j],r)
        m.box(r@V((x,0,x)),(.413,.093,.435),28,r)
        if j in (1,4):
            for l in range(28):
                u=(l-13.5)*.776
                m.box(r@V((u,0,x+.124)),(.031,.024,.11 if l%3 else .343),9 if j==1 else 13,r)
        for l in [-1,1]:
            m.bar(r@V((l*(x+.038),-.03,x)),r@V((l*(x-1.539),-.03,x)),.046,23)
    fr=m.done('Counterform '+str(j+1),square,c5)
    for f in range(125,406,2):
        t=norm(f,144,385)
        sg=(-1)**j;v=(j+1)*sg
        pin(fr,f+zero,p=(0,2.121+2.49*j,0),r=(0,6.43*v*math.sin(pi*t)+63*ease(norm(f,295,402))*v,0),scale=(1.27+.144*j))
for f in range(129,405,2):
    w=brake(norm(f,133,384),.34,.33)
    phi=22*(1-fade(norm(f,138,197)))+4*sin((f-190)*.046)+59*smooth(f,268,390)
    pin(square,zero+f,r=(8*sin(w*pi*2),-phi,5.3*cos(w*TAU)))
blade=Mesh()
for i in range(400):
    x=rng.uniform(-57,57);z=rng.uniform(-39,39)
    y=rng.uniform(14,58)
    if abs(x)<11.94 and abs(z)<12.3:continue
    a1=V((x,y,z))
    blade.bar(a1,a1+X*rng.uniform(-4,4),.011,rng.choice([10,17,23]))
    sparkle(blade,a1,rng.uniform(.021,.16),rng.choice([3,9,19,10,23,12]),.167,1,n=4)
sky=blade.done('Franking ink',c=c6);put(sky,booth)
# Dark relief behind every window of the knot. Printed stars and broken rails
# at very different depths throw useful motion parallax on the close approach.
for i in range(3):
    m=Mesh()
    for j in range(877):
        d=rng.uniform(27+14*i,37+15*i)
        p=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-1,1))).normalized()*d
        if min(abs(p.x),abs(p.y))<.052:continue
        M=(-p).to_track_quat('Y','Z').to_matrix()
        sparkle(m,p,rng.uniform(.013,.163),rng.choice([6,17,11,9,16,23,23,3]),.183,rng.uniform(.35,1.072),M=M)
    stars=m.done('Signs   /   '+str(i+1),c=c6)
    for f in [0,390,611,858]:pin(stars,zero+f,r=(i*8,15*i+f*.023,i*f*.019))
# Light leaks on the chrome.
softboxes(c2)
# Unclaimed letters swimming through the closed tunnel.
proto=icon().data('Undeliverable')
birds=[]
for j in range(62):
    b=obj('Mail '+str(j+1),proto,c=c3)
    birds.append(b)
    adv=rng.uniform(0,length);speed=rng.uniform(.062,.272)
    x=rng.uniform(-.72,.72);z=rng.uniform(-.71,.174)
    vel=rng.choice([1,-1]);sz=rng.uniform(.042,.115)
    for f in range(76,866,7):
        dt=(f-83)/60
        op=adv-(f-83)*speed
        px=pos(op,x+.185*sin(3*dt+j),z+.217*cos(j*.35+3.54*dt))
        pin(b,f+zero,px,(j*52+76*dt*vel,j*173-35*dt,17*j+129*dt),sz)

# Cinematography. Bank rotates around the rolled rail, never around the screen centre.
# On rushes a person's position is measured again on every frame through the real camera.
def cameraRail(n,a0,b,proc):
    def run(f,t):
        p,aim,up,bank,mm=proc(f-zero,t)
        front=(aim-p).normalized()
        base=front.to_track_quat('-Z','Y')
        actual=(base.inverted()@up).normalized()
        correction=-math.degrees(atan2(actual.x,actual.y))
        return p,aim,bank+correction,mm
    o=camera(n,a0+zero,b+zero,run,1)
    o.data.clip_end=117
    return o
def travel(n,a0,b,first,last,dx,dz,xz,aim,bank,mm,ex):
    def st(f,t):
        u=brake(sat(t),*ex);d=mix(first,last,u)
        p=pos(d,mix(*dx,u),mix(*dz,u)+.08*sin(u*pi))
        look=pos(d+mix(*aim,u),mix(xz[0],xz[1],u),mix(xz[2],xz[3],u))
        return p,look,frame(d)[-1],mix(*bank,u),mix(*mm,u)
    cameraRail(n,a0,b,st)
travel('A | Cold light',83,137,11.4,24.5,(-.52,.31),(-.63,.17),(.1,0,-.32,.04),(3.45,2.95),(-13,9),(26,16),(.22,.26))
def shutterCam(n,begin,stop,xx,yy,zz,bank,mm,ex,target=((0,0,0),(0,0,0))):
    def plan(f,t):
        u=brake(t,*ex)
        loc=V((mix(*xx,u),mix(*yy,u),mix(*zz,u)))
        return booth+loc,booth+mixv(*target,u),Z,mix(*bank,u),mix(*mm,u)
    cameraRail(n,begin,stop,plan)
def coal(f,t):
    w=brake(norm(f,133,384),.34,.33)
    phi=22*(1-fade(norm(f,138,197)))+4*sin((f-190)*.046)+59*smooth(f,268,390)
    R=mu.Euler(tuple(map(rad,(8*sin(w*pi*2),-phi,5.3*cos(w*TAU))))).to_matrix()
    x=-4.89+(max(0,impact[0]-f)*.458)**1.17
    u=brake(sat(t),.16,.43)
    p=booth+R@V((x-3.4-4.3*u,-2.11-8.7*u,-10.13+2.95*u))
    tar=booth+R@V((x-.04+u*2.33,0,-8.75+1.79*u))
    return p,tar,R@Z,mix(-22,17,u),mix(31,25,u)
cameraRail('B | Engine of a word',137,165,coal)
shutterCam('C | Four sides',165,247,(5.19,-2.17),(-22.6,-54.1),(7.4,-2.11),(31,-1),(23,41),(.71,.025))
shutterCam('D | A face for the word',247,305,(-23.,12.71),(-38.7,-48.73),(12.89,-9.82),(-28.,12.),(31,35),(.17,.06))
shutterCam('E | Four walls give way',305,387,(11.8,.033),(-43.1,-4.74),(-7.1,-1.67),(9,-117),(31,24),(.22,.537))
travel('F | Back inside',387,485,23.7,43.44,(.032,-.572),(.013,-.785),(-.04,.013,.02,-.66),(3.52,3.86),(-44,13),(14,25),(.04,.27))
travel('G | Letters at my feet',485,554,64.,82.13,(-.583,.06),(-.981,-.765),(.02,.15,-.359,-.58),(3.5,2.88),(17,-18),(18,15),(.39,.19))
travel('H | The last grip',554,610,140.25,147.22,(.747,.219),(.53,-.339),(.843,.246,.471,-.2),(1.116,2.849),(5,-19),(39,19),(.31,.479))
def outside(f,t):
    # Pull sidewards through a single open window; flange and seat stay above the lens.
    u=brake(sat(t),.16,.144)
    d=-.79+.29*t
    o,x,y,z=frame(d)
    p=o+x*(.21+2.74*min(1,t*2.96)+t**2*14)+z*(.221+3.62*t**2)
    look=o+y*(3.8-4.91*t)-x*6.46*t*t+z*(.19+.246*u)
    return p,look,z,39*t,mix(18,25,u)
cameraRail('I | The aperture',610,667,outside)
def trefoil(n,f0,f1,A,B,h,lens,tilt,look0=(0,0,0),look1=(0,0,0),k=(.15,.25)):
    def anim(f,t):
        u=brake(t,*k)
        theta=mix(A[0],B[0],u);r=mix(A[1],B[1],u)
        return at(theta,r,mix(*h,u)),mixv(look0,look1,u),Y,mix(*tilt,u),mix(*lens,u)
    cameraRail(n,f0,f1,anim)
trefoil('J | Braid',667,720,(1.03,22.32),(-.88,31.26),(13.35,32.5),(25,33),(8,-17),(7,1,0),(0,0,1))
trefoil('K | No outer edge',720,803,(-.83,21.34),(.67,9.36),(46.71,64.39),(31.8,39.5),(-19,39),k=(.356,.116))
trefoil('L | Nowhere',803,858,(.67,10.44),(1.3,1.94),(61.12,4.92),(37,19),(41,183),k=(.064,.46))
for t in [83,137,165,193,276,305,387,443,498,554,609,664,720,775,830]:mark(t+zero,'Vocal')
def track(f):
    d=f-zero
    # Projections are stored on the negative-space plane, never baked into the plate.
    h=5.41
    ref=[project(s,square,k)for k in [(0,-.08,0),(-h,-.08,h),(h,-.08,h),(-h,-.08,-h),(h,-.08,-h)]]
    ref+=[project(s,p,(0,-.291,3.22)) for p in walls]
    return [s.camera.name[:1],*ref]

# A chase of phosphor lamps runs through the knot like a live conducting wire.
# Fast pairs approach from behind at the beginning of each of the three measures.
def instrument(index):
    beats=[]
    for t in range(-1,4):
        beat=zero+581+((index-4)%N)*109/N+109*t
        beats.append(beat)
    return shimmer('Signal %02d'%index,beats,'FF4F70',.123,2.8,2.8,16.4)
for idx in range(N):
    m=Mesh();hot=instrument(idx)
    for j in [-1,1]:
        def edge(x,z,w,h,k):curved(m,x*j,0,z,w,pitch-.025,h,k,9)
        edge(1.593,.524,.058,.048,hot)
        edge(1.37,1.458,.089,.057,hot)
        edge(1.35,-1.424,.078,.057,hot)
        edge(.952,-1.144,.016,.014,hot)
        for y in [-1.26,-.61,0,.731,1.25]:
            m.box((.729*j,y,-1.14),(.049,.103,.016),hot)
            m.box((1.636*j,y,-.979),(.017,.168,.061),hot)
        for y in [-1.06,1.06]:
            m.box((1.636*j,y,-.481),(.044,.148,.147),3)
    bend(m,idx*pitch).done('Chase   /   '+str(idx),c=c2)
# Letters lost outside, above and below the orbital plane.
for ix in range(3):
    ringM=Mesh();p1=Mesh();k=icon();r=21.22+ix*6.6
    for j in range(73):
        t=TAU*j/73
        pp=at(t,r+rng.uniform(-2.02,2.48),rng.uniform(-2.565,3.041))
        R=roll(t*180/pi,'Z')@roll(rng.uniform(17,112),'X')@roll(rng.uniform(-19,52),'Y')
        ringM.merge(k,R,pp,sc=rng.uniform(.089,.442))
        if j%3:
            p1.ring((0,0,0),X,Y,r-.01,r+.01,28 if ix%2==0 else 11,7,t,t+.0792,.029)
        if j%6==3:
            sparkle(p1,at(t,r,-.071),.319,6,.121,.98,M=roll(90,'X'))
    for m,nm in [(ringM,'Storm'),(p1,'Orbit')]:
        art=m.done(nm+' '+str(ix+1),c=c3)
        for u in range(80,866,14):
            pin(art,u+zero,r=(ix*19-13,9-ix*17,u*.153*(-1)**ix))
# Editorial separation. Red is in front of the target plane, green is mail,
# blue is the carriage silhouette. The other pass contains the final light.
if a.mode=='Plates':
    depths=[]
    for j in range(start,end):
        s.frame_set(j)
        camera_matrix=s.camera.matrix_world
        front=camera_matrix.to_3x3()@V((0,0,-1))
        target=booth if zero+137<=j<zero+387 else V((0,0,0))
        depth=(target-camera_matrix.translation).dot(front)
        if (zero+387<=j<zero+650) or j<zero+137:depth=3.643
        depths.append(max(0,depth))
    def passInk(nm,g,b):
        mat=material(nm,'000000')
        nt=mat.node_tree;link=nt.links.new
        sense=nt.nodes.new('ShaderNodeCameraData');sense.location=(-615,5)
        k=nt.nodes.new('ShaderNodeMath');k.operation='LESS_THAN';k.location=(-384,5)
        link(sense.outputs['View Z Depth'],k.inputs[0])
        for i,v in enumerate(depths):
            k.inputs[1].default_value=v;k.inputs[1].keyframe_insert('default_value',frame=i+start)
        mux=nt.nodes.new('ShaderNodeCombineXYZ');mux.location=(-112,0)
        link(k.outputs[0],mux.inputs[0]);mux.inputs[1].default_value=g;mux.inputs[2].default_value=b
        ink=nt.nodes.new('ShaderNodeEmission');ink.location=(125,3)
        link(mux.outputs[0],ink.inputs[0]);return output(mat,ink.outputs[0])
    channel=[passInk('Car',0,1),passInk('Letters',1,0),paint('Clear','000000')]
    done=set()
    for item in s.objects:
        if item.type not in ('MESH','FONT')or item.data in done:continue
        done.add(item.data);index=1 if item.users_collection[0]==c3 else 2 if item.users_collection[0]==c6 else 0
        item.data.materials.clear();item.data.materials.append(channel[index])
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0,0,0,1)
    s.cycles.max_bounces=0
# Hoist these projected lamps onto the optical flares in AE.
def chase(f):
    phi=(f-zero-581)*N/109+4
    emit=[pos((phi+j)*pitch,1.632,1.445) for j in (0,-2,-5)]
    def uv(world):
        a1=world_to_camera_view(s,s.camera,world)
        return [round(1920*a1[0],2),round(1080*(1-a1[1]),2),round(a1.z,3)]
    return track(f)+[uv(p) for p in emit]
render(s,a,chase)




