"""Surface detail for the last flight: switchyard, steel fittings, snow,
a distant city, and the papers that make the engraved wing at one angle."""
from mill import *

def ironworks(c):
    m=Mesh();r=random.Random(3719)
    def pipe(start,end,d,co='deep steel'):
        m.cylinder(start,end,d,co,8)
    def rack(x,y,z,l,h):
        for i in range(7):
            x0=x+l*(i/7-.5);x1=x+l*((i+1)/7-.5)
            wall=(9.02 if i%3 else 5.31)
            m.box((x0,y,z+h*.5),(.29,.29,h),'deep steel')
            m.box((x0,y,z+h+.082),(.27,1.68,.16),'near rail')
            m.bar((x0,y,z+h-.213),(x1,y,z+h-1.52),.061,'icing')
            m.bar((x0,y,z+h-1.52),(x1,y,z+h-.213),.09,'shadow')
            if i%3==0:
                m.box((x0,y-.21,z+h-.56),(.25,.142,.47),'inside')
                m.box((x0,y-.22,z+h-.54),(.11,.187,.11),'hot red')
        for i in range(3):
            p=V((x-l*.5,y+(i-1)*.46,z+h+.363))
            pipe(p,p+X*l,.149,['cement','red oxide','near rail'][i])
            if i<2:pipe(p,p-Z*h,.165)
        for v in (-1.5,-.184):m.box((x,y,z+h+v),(l,.17,.097),'near rail')
    for j,y in enumerate([1.73,17,23,35.2,39,43,56.91,62.7,80]):
        n=58 if j<3 else 33
        for i in range(9):
            x=(i-5)*n+r.uniform(-8,12)
            if y==1.73 and r.random()<.57:continue
            rack(x,y,3,r.uniform(19,n),r.uniform(2.4,5.11)if j==0 else r.uniform(5,15))
    for y in (1.4,18.4,42.3,61.4):
        for k in range(45):
            x=-174+k*6.45
            v=r.uniform(2,6.1)
            m.box((x,y,3.5+v*.5),(.089,.09,v),'shadow')
            m.box((x+.403,y,3.53+v),(.91,.083,.09),'icing')
            m.box((x+.693,y,3.4+v),(.36,.156,.164),r.choice(['vapor light','candle','inside']))
            if k%3==2:
                for q in range(5):
                    m.box((x-.2-.31*q,y,3.723),(.27,.355,.53),'cement')
                    m.box((x-.2-.31*q,y,4.088),(.29,.374,.121),'snowbank')
    m.done('Pipe gantries  /  all night shift',c=c)
    m=Mesh()
    # Rail yards beyond the works, a second skyline on all three sides.
    m.box((0,258,-.846),(960,509,7.22),'depth')
    for j in range(575):
        x=r.uniform(-261,207);y=r.uniform(79.6,311)
        z=3.
        w=r.uniform(2.07,12.56);l=r.uniform(5.7,15.86);h=r.uniform(2.81,16.3)
        if y>151:h+=r.uniform(0,13)
        m.box((x,y,z+h*.5),(w,l,h),r.choice(['depth','blue glass','shadow','near rail']))
        m.box((x,y,z+h+.092),(w+.188,l+.26,.22),'near rail')
        if j%3==0:m.box((x-.18*w,y,z+h+.827),(.47*w,.61*l,1.139),'blue glass')
        if j%2==0:
            m.box((x+.18*w,y,z+h+1.307),(.099,.1,2.618),'icing')
            m.box((x+.18*w,y,z+h+2.74),(.23,.24,.29),'hot red')
        for i in range(int(h/2.58)):
            if r.random()<.271:continue
            for col0 in range(int(w/2.02)):
                xx=x-w*.5+1.5+col0*1.8
                m.box((xx,y-l*.5-.05,z+1.81+i*2.59),(.821,.134,.521),r.choice(['near rail','icing','candle','edge','deep red','blue glass']))
    for j in range(41):
        x=r.uniform(-220,221);y=r.uniform(132,357)
        stack(m,x,y,3,r.uniform(14.38,48.2),r.uniform(.53,1.97))
    m.done('All the unused windows',c=c)
    m=Mesh()
    for y in [18.1,61.15,86.72,137,252]:
        m.box((0,y,3.13),(578,4.05,.139),'depth')
        for d in (-1.0,1):
            m.box((0,y+d,3.245),(571,.096,.062),'icing')
        for j in range(-90,61):
            x=j*1.78
            m.box((x,y,3.194),(.29,2.69,.087),'near rail')
    # Distant silhouettes hide the edge of the water and the turn into the cyclorama.
    for j in range(1195):
        x=r.uniform(-507,431);y=r.uniform(99,468);h=r.uniform(4,29)
        w=r.uniform(4,13);l=r.uniform(4,15)
        m.box((x,y,h/2+2),(w,l,h),r.choice(['depth','blue glass','shadow']))
        for i in range(2+int(h*.16)):
            z=h+1.1-i*3.44
            if z<3:continue
            m.box((x+.09*w,y-l*.5-.15,z),(w*r.uniform(.16,.74),.31,.33),r.choice(['icing','deep red','near rail','inside','edge','blue glass','inside','near rail']))
            if i%3==1:m.box((x-.3*w,y-l*.5-.14,z+.76),(.462,.351,.451),r.choice(['hot red','candle','vapor light','edge']))
        if j%4==0:m.box((x,y,h+2.94),(.21,.26,2.1),'red oxide')
        m.box((x+.274,y-2.41,h+2.47),(.314,.325,.364),r.choice(['window red',11,'near rail',11]))
    m.done('Service line  /  quay shadows',c=c)
def gussets(c):
    m=Mesh()
    for j in range(-2,4):
        x=-99.5+j*31
        for k in range(2):
            y=-33.4+3.561*(2*k-1)
            for dx in (-1.26,-.92,0,.92,1.26):
                m.box((x+dx,y,4.2),(.046,.115,7.1),'near rail')
            for z in (2.42,3.,4.09,6.71,7.91):
                m.box((x,y,z),(2.89,.111,.061),'near rail')
                m.box((x,y,z+.074),(2.89,.142,.032),'icing')
                for dd in (-1.12,-.81,.81,1.12):
                    m.box((x+dd,y,z+.104),(.056,.19,.117),'shadow')
            m.box((x,y,2.096),(2.94,.19,.191),'red oxide')
            m.box((x,y,2.36),(2.94,.16,.069),'icing')
            m.box((x,y,4.85),(.72,.216,1.135),'depth')
            m.cylinder((x,y-.09,5.21),(x,y+.09,5.21),.212,'hot red',18)
            for h in range(7):
                p=V((x+(h-3)*.381,y,2.16))
                m.bar(p,p+.217*X+.548*Z,.073,'deep red')
    for i in range(8):
        # Interlocking horizontal girders over the plane
        y=-35.92+i*.74
        m.box((-84,y,8.67),(33,.26,.75),'deep steel')
        m.box((-84,y,8.305),(33,.393,.084),'near rail')
        if i%3==1:m.box((-84,y,8.245),(2.15,.324,.091),'candle')
    m.done('Luminous rafters',c=c)
def quay(c):
    m=Mesh();r=random.Random(618)
    for y in [-121,-107,-93,-77,-59,-46]:
        dst=heroRoute((y+136)/.6)
        for sg in [-1,1]:
            x=dst.x+sg*r.uniform(5.21,9.61)
            m.cylinder((x,y,-1),(x,y,.415),.942,'deep steel',12,.689)
            m.cylinder((x,y,.42),(x,y,.89),.497,'red oxide',14,.398)
            m.cylinder((x,y,.91),(x,y,2.016),.092,'shadow',10)
            m.cylinder((x,y,1.918),(x,y,2.047),.247,'icing',12)
            m.cylinder((x,y,2.07),(x,y,2.53),.144,'hot red'if sg<0 else 'vapor light',12)
            m.cylinder((x,y,2.535),(x,y,2.661),.207,'shadow',12)
            for i,rad1 in enumerate((.97,1.07,1.52,1.89)):
                m.ring((x,y,.012+.004*i),X,Y*.68,rad1-.014,rad1,'icing',38,-.37,4.38+i*.4)
    m.done('Channel buoys  /  port and starboard',c=c)

def flockScene(c,zero):
    # Anamorphic alignment. The reference hue is sampled at the chosen paper centres.
    # Each copy is a solid folded dart, not a projected image of the stamp.
    ref=bpy.data.images.load(str(ROOT/'Art'/'P120_Platform.png'),check_existing=True)
    if not ref.packed_file:ref.pack()
    width,height=ref.size
    pixels=np.empty((height,width,4),np.float32)
    ref.pixels.foreach_get(pixels.ravel())
    def lightAt(x,y):
        row=int(height-1-y*height/1254);column=int(x*width/1254)
        return max(0,min(1,float(pixels[row,column,1])))
    def ink(nm,colour,ex=1):return paint('Feather / '+nm,colour,ex)
    amber=ink('Garnet','FF3369',1.37)
    gold=ink('Gold','F7A275',1.05)
    ivory=ink('Ivory','FFDEBC',.94)
    azure=ink('Mercury','4CC1FF',1.06)
    snow=ink('Snow','ABC7FF',.73)
    plum=ink('Plum','B1447A',.97)
    soft=ink('Wax','F39EA8',.91)
    cobalt=ink('Sea','6C7ADA',1)
    # One feather is made of many individual pointed envelopes that have the same profile as the heroine's.
    def paper(m,p,R,sz,a,b,d,k):
        pts=[(1.07,0,0),(-.87,-.465,.356),(-.972,-.120,.223),(-.923,0,-.16),(-.972,.120,.223),(-.87,.465,.356),(-.676,0,.277),(-.873,-.425,.345),(-.873,.425,.345)]
        pp=[p+R@V(u)*sz for u in pts]
        m.push(pp,[(0,1,2),(0,2,3),(0,3,4),(0,4,5),(0,6,2),(0,4,6)], [a,b,d,b,d,a])
        if k:m.push(pp,[(0,7,1),(0,5,8)],[d,d])
    layers=[Mesh()for i in range(58)]
    rng=random.Random(5315);n0=0
    # Inside the shape of the red-wing stamp, exclude the fillet border and the steelworks at the bottom.
    left=[(192,967),(297,881),(415,626),(510,400),(629,271),(750,206),(880,156),(990,124)]
    right=[(188,1011),(312,1020),(443,1046),(516,1016),(630,971),(700,886),(776,733),(822,584),(877,417),(972,219)]
    for j in range(232):
        for i in range(272):
            v=201+3.41*j+rng.uniform(-1.57,1.57)
            u=124+3.4*i+rng.uniform(-1.57,1.57)
            if u<sample(left,v)or u>sample(right,v):continue
            if (v>776 and v>1017-(u-133)*.429)or (u<451 and (390-v)>(u-312)*.407):continue
            lum=lightAt(u,v)
            if lum<.10 or lum<rng.uniform(-.24,.88):continue
            band=rng.randrange(len(layers))
            # Four scales of paper, located at different depths, with different takeoff times.
            depth=rng.uniform(46.8,137.3)+29.8*sin(u*.016+v*.008)+10*cos(v*.046)
            loc=stamp(u,v,depth)
            dt=atan2(621-v,u-326);acc=.31+.64*sat((530-u)/240)
            ang=(1-.67*sat((u-361)/410))*acc+.17*cos(u*.013+v*.011)
            direction=V((cos(ang),rng.uniform(-.21,.26),sin(ang))).normalized()
            side=Y.cross(direction).normalized()
            up=direction.cross(side).normalized()
            R=basis(direction,side,up)@roll(rng.uniform(-42,42),'X')
            sc=unit*(1+depth/rear)*rng.uniform(3.41,6.16)
            a=ivory if lum>.51 else gold if lum>.32 else soft
            b=snow if lum>.41 else cobalt if lum>.26 else plum
            d=rng.choice([gold,soft,azure,amber,ivory])
            paper(layers[band],loc,R,sc,a,b,d,n0%4==0)
            n0+=1
    for j,m in enumerate(layers):
        ob=m.done('Wing flight %02d'%j,c=c)
        # Rigid flocks emerge from different factories and line up in the final long lens.
        az=rng.uniform(-36,35);lift=rng.uniform(-16,32)
        entry=rng.uniform(271,417);lock=rng.uniform(580,620)
        lane=rng.uniform(-68,103);height=rng.uniform(21,69)
        for t in range(208,675,7):
            u=smooth(t,entry,lock)
            v=smooth(t,entry-32,entry+91)
            rate=1-u
            sc=.0001+.9999*v
            lo=(1-v)*V((lane,67,height))
            pos=lo+V((rate*(-66+.903*az),rate*(32+.744*lift),rate*(-16+.533*lift)))
            pin(ob,zero+t,pos,(rate*az,rate*(lift+6),rate*(az*.28)),sc)
    # The exact thin ellipse of the original stamp, built as segments of luminous wire.
    m=Mesh()
    def bent(a,t,r):
        th=rad(23)
        x=222*cos(a);y=29.12*sin(a)
        x1=x*cos(th)+y*sin(th)
        y1=-x*sin(th)+y*cos(th)
        return stamp(532.1+x1+t,299+y1+r,22+78*sin(a))
    for j in range(384):
        a=TAU*j/384;b=TAU*(j+1)/384
        m.cylinder(bent(a,0,0),bent(b,0,0),.373,ivory if j%4 else snow,8,cap=False)
        m.cylinder(bent(a,0,3.71),bent(b,0,3.71),.077,amber,5,cap=False)
        if j%3==0:m.cylinder(bent(a,0,-2.78),bent(b,0,-2.78),.163,azure,6,cap=False)
        if j%41==13:sparkle(m,bent(a,0,0),1.39,gold,.076,1.43)
    ring=m.done('An address without a name',c=c)
    for t in range(317,657,5):
        u=smooth(t,393,593)
        pin(ring,zero+t,(0,0,226*(1-u)),(0,-31*(1-u),0))
    print('FLYING LETTERS',n0,flush=True)
    # Several bird flights in the foreground, in small families.
    for j in range(15):
        m=Mesh()
        for k in range(27):
            az=rng.uniform(-2.67,2.67)
            ang=rng.uniform(.31,1.35)
            direction=V((cos(ang),rng.uniform(.11,.43),sin(ang))).normalized()
            side=Y.cross(direction).normalized()
            up=direction.cross(side).normalized()
            R=basis(direction,side,up)@roll(az*44,'X')
            p=V((rng.uniform(-12.4,17.57),rng.uniform(-4.11,6.77),rng.uniform(-13,17)))
            paper(m,p,R,rng.uniform(.08,.57),rng.choice([gold,soft,snow]),cobalt,rng.choice([azure,amber]),True)
        fl=m.done('Drawn from the river %02d'%j,c=c)
        delay=253+j*11.56
        xx=rng.uniform(-46,36)
        for t in range(202,648,5):
            u=norm(t,delay,delay+211)
            v=ss(u);st=ss(norm(u,0,.28))*(1-ss(norm(u,.63,.98)))
            pin(fl,zero+t,(-99+21*u+xx,-9+8*u+11*sin(j),9+141*u),
                (az*31*u,az*23+u*42,19*u),max(.00001,st))
    return n0
