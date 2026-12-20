"""02 | The girl in the night train. Native spline volumes and joint animation.
An exact support interval for each shoe, an analytical two-segment leg per side,
and deferred cloth and hair animation registered to the same trajectory.
Camera faces +Y. One scene unit is a metre. Poses are measured from the floor.
"""
from printshop import *
from mill import motion
sin0=sin;cos0=cos
first=1097
last=1200
beats=[(-53,-1.56),(-27,-.78),(0,0),(23,.752),(51,1.549),(85,2.266),(112,2.95),(139,3.58)]
substeps=list(range(-2,107,2))
def costume():
    litho('Ink line','050620','130D33','261343','753E86',.027)
    litho('Violet yarn','090820','1A1950','47357B','F696EF',.085,(-.734,.512,.408),(.145,.456,.807))
    litho('Skirt','070720','1A1850','403277','FB4C9A',.065,(-.536,.361,.628),(.07,.335,.829))
    litho('Recess','070624','141036','38256B','9677F9',.049)
    litho('Wool socks','090925','211F59','3B336E','FFA1DC',.052,(-.89,.156,.263),(.109,.428,.941))
    litho('Backlit blue','1B0E37','502664','713665','FBC2DA',.033)
    litho('Leather','040429','160D37','412861','FF65F1',.087,(-.58,-.36,.57))
    litho('Sole','030218','100821','39183F','78235B',.063)
    litho('Instep','08051F','261242','6A387C','FA6FC7',.139,(-.33,.618,.68))
    litho('Sleeve','090A2C','232061','493698','FD86D3',.066,(-.8,.23,.651))
    litho('Snow thread','553D83','9272A7','EAC1DD','FFEEEF',.27)
    litho('Gold thread','401331','B44168','FFAC91','FF949E',.25)
    litho('Kerchief','270827','790A40','B21650','FE6588',.16)
    litho('Hair roots','14123A','342666','684A9F','FB77BB',.111,(-.72,-.24,.59),(.124,.389,.817))
    litho('Hair A','1B1A4D','232074','564CCE','FA8BB8',.075,(-.84,-.34,.483))
    litho('Hair B','161153','22236B','453999','FB4AAA',.058,(-.49,-.11,.735))
    litho('Hair C','211D56','342863','5642A2','85DFFF',.087,(-.387,-.22,.687))
    litho('Hair D','171337','302466','3C398F','FB72B4',.076,(-.81,-.17,.529))
    litho('Skin','78316B','BE6595','F4A4A6','FACDD8',.19)
    paint('Edge of gold','FE9392',1.025)
    paint('Cold tip','6CB5FF',1.481)
    paint('Hair shadow','24194E')
    paint('Small light','AA9FFF',.766)
    paint('Red thread','F84585',.835)
    paint('Little halo','78DCFF',1.528)
    # Surface grain and travelling shafts of sodium light in carriage coordinates.
    for name in ['Sleeve','Violet yarn','Wool socks','Skin','Skirt','Recess','Leather','Sole','Instep','Backlit blue',
                 'Hair A','Hair B','Hair C','Hair D','Hair roots','Snow thread','Kerchief']:
        inkGlow(lib(name),name.startswith('Hair'))

def ellipse(m,rr,mat,n=20,func=None,cap=1):
    # Rows are centre, X radius, Y radius, optional band material.
    v=[];indices=[];materials=[]
    for j,row in enumerate(rr):
        center,u,w=row[:3]
        for k in range(n):
            a=TAU*k/n
            q=V(center)+X*u*cos(a)+Y*w*sin(a)
            if func:q=func(q,a,j)
            v.append(q)
            if j:
                b=j*n+k;d=j*n+(k+1)%n
                indices.append((b-n,d-n,d,b))
                materials.append(rr[j-1][3] if len(rr[j-1])>3 else mat)
    if cap:
        l=len(v)
        indices.extend([tuple(range(n-1,-1,-1)),tuple(range(l-n,l))])
        materials.extend([mat,mat])
    m.push(v,indices,materials,True)
def spindle(m,a,b,r0,r1,mat,n=16,wide=1):
    a,b=V(a),V(b)
    d=(b-a).normalized()
    rt=d.cross(Y if abs(d.y)<.7 else X).normalized()
    up=d.cross(rt).normalized()
    v=[];ff=[]
    for j,(h,radial) in enumerate([(-.07,.57),(-.04,.91),(.115,1.015),(.37,1.048),(.81,.966),(1.016,.93),(1.056,.5)]):
        center=mixv(a,b,h);radius=mix(r0,r1,h)*radial
        for i in range(n):
            t=i*TAU/n
            v.append(center+(rt*cos(t)+up*wide*sin(t))*radius)
            z=j*n+i;k=j*n+(i+1)%n
            if j:ff.append((z-n,k-n,k,z))
    ff+= [tuple(range(n-1,-1,-1)),tuple(range(len(v)-n,len(v)))]
    m.push(v,ff,mat,True)
def cord(m,pts,rad0,mat,n=5,end=.22,base=1):
    v=[];ff=[];prev=None;ll=len(pts)
    for j,p in enumerate(pts):
        u=j/(ll-1)
        tangent=(pts[min(ll-1,j+1)]-pts[max(0,j-1)]).normalized()
        x=tangent.cross(Y if abs(tangent.y)<.94 else X).normalized()if prev is None else(prev-tangent*tangent.dot(prev)).normalized()
        prev=x;side=tangent.cross(x).normalized()
        radius=rad0*min(1,base+u*3)*mix(1,end,u**2)
        for k in range(n):
            a=TAU*k/n
            v.append(V(p)+(cos(a)*x+sin(a)*side)*radius)
            b=j*n+k;e=j*n+(k+1)%n
            if j:ff.append((b-n,e-n,e,b))
    m.push(v,ff,mat,True)

def bake(label,fn,c,frames=substeps,par=None):
    # Absolute shape keys make it possible to inspect or edit the cloth offline.
    ob=None;count=0
    for seq,t in enumerate(frames):
        m=fn(t)
        if not ob:
            ob=m.done(label,par,c)
            key=ob.shape_key_add(name='Pose %d'%t,from_mix=False)
            keys=ob.data.shape_keys;keys.use_relative=False
            count=len(m.v)
        else:
            if len(m.v)!=count:raise ValueError('%s changed topology'%label)
            key=ob.shape_key_add(name='Pose %d'%t,from_mix=False)
            key.data.foreach_set('co',np.asarray(m.v,dtype=np.float32).ravel())
        key.interpolation='KEY_LINEAR'
        keys.eval_time=key.frame
        keys.keyframe_insert('eval_time',frame=first+t)
    print('BETWEEN',label,count,'verts',len(frames),'keys',flush=True)
    return ob

def timeIndex(t):
    i=max(0,min(len(beats)-2,sum(1 for tt,y in beats if tt<=t)-1))
    t0,p0=beats[i];t1,p1=beats[i+1]
    return i+(t-t0)/(t1-t0)
def railX(p):return .343-.907*smooth(p,1.95,6.37)+.025*sin(p*1.7)
def pelvis(t):
    u=timeIndex(t)
    y=motion(t,[(ts,0,yy-.373,0)for ts,yy in beats]).y
    x=railX(u)-.032*sin(pi*u)
    z=.841+.045*sin(pi*u)**2-.026*smooth(t,88,108)
    return V((x,y,z))
def heel(t,side):
    u=timeIndex(t)
    i=min(len(beats)-3,max(0,int(floor(u))))
    if (i%2==1)!=(side==1):i-=1
    if i<0:i+=2
    q=u-i
    end=i+2
    def point(k):return V((railX(k+.52)+side*.067,beats[k][1],0))
    p=point(i);z=point(end)
    # At contact only the back rim is on the ground. The heel rises around
    # the ball of the foot while the shoe is still weight-bearing.
    if q<1.13:
        rot=13.5*(1-smooth(q,.0,.25))-34*smooth(q,.686,1.157)
        pivot=V((0,-.064 if rot>0 else .163,0.))
        pivot.z=.004
        xyz=p+pivot+roll(rot,'X')@(V((0,0,.086))-pivot)
    else:
        rot0=-33.84
        pivot=V((0,.163,.004))
        lift=p+pivot+roll(rot0,'X')@(V((0,0,.086))-pivot)
        pivot=V((0,-.064,.004))
        drop=z+pivot+roll(13.5,'X')@(V((0,0,.086))-pivot)
        k=norm(q,1.13,2)
        xyz=mixv(lift,drop,ss(k))
        xyz.z+=.122*sin(pi*k)**1.3+.036*sin(2*pi*k)
        xyz.x+=side*.015*sin(pi*k)
        rot=sample([(0,rot0),(.21,-45),(.415,-33),(.7,-3.8),(.895,12),(1,13.5)],k)
    return xyz,rot
def leg(t,sg):
    u=timeIndex(t)
    hip=pelvis(t)+V((sg*.081,-sg*.027*cos(u*pi),.006*sg*sin(u*pi)))
    ankle,angle=heel(t,sg)
    vec=ankle-hip
    d=vec.length;w=vec/d
    fore=V((-.161-sg*.047,.981,.023))
    v=(fore-w.dot(fore)*w).normalized()
    thigh=.427;shank=.419
    low=.5*(d+(thigh**2-shank**2)/d)
    knee=hip+w*low+v*sqrt(max(.00014,thigh**2-low**2))
    return hip,knee,ankle,angle

def tights(t,sg):
    m=Mesh()
    hip,knee,ankle,angle=leg(t,sg)
    # Continuous knee silhouette. Cross sections turn with the embedded bones.
    v=[];faces=[];mats=[]
    n=24
    levels=[(0,.037),(.108,.039),(.228,.044),(.312,.049),(.441,.057),(.53,.057),
      (.69,.054),(.841,.05),(.924,.051),(.985,.052),(1.051,.055),(1.12,.058),
      (1.198,.061),(1.364,.068),(1.62,.078),(1.81,.084),(1.98,.083)]
    for j,(h,r)in enumerate(levels):
        w=smooth(h,.79,1.21)
        low=(knee-ankle).normalized();up=(hip-knee).normalized()
        pt=mixv(knee+(knee-ankle)*(h-1),knee+(hip-knee)*(h-1),w)
        aim=mixv(low,up,w).normalized()
        x=Y.cross(aim).normalized();y=aim.cross(x)
        pt-=y*(.008*sin(pi*sat(h))**3-.006*math.exp(-((h-1)/.082)**2))
        for k in range(n):
            a=k*TAU/n
            v.append(pt+(x*cos(a)+1.061*y*sin(a))*r)
            if not j:continue
            ix=j*n+k;iz=j*n+(k+1)%n
            faces.append((ix-n,iz-n,iz,ix))
            col='Wool socks'
            if k in (11,22):col='Backlit blue'
            if k==18:col='Wool socks'
            mats.append(col)
    m.push(v,faces,mats,True)
    return m

def loafer(side):
    m=Mesh()
    # The last is wider under the ball of the foot.
    def offset(q,a,j):
        q.x*=1+.124*sin(a)
        q.x-=.0041*side*max(0,sin(a))
        return q
    ellipse(m,[((0,.056,-.077),.041,.112),((0,.056,-.073),.046,.121),
          ((0,.056,-.068),.047,.123,'Ink line'),((0,.056,-.061),.046,.122),
          ((0,.056,-.056),.047,.122)],'Sole',32,offset)
    ellipse(m,[((0,-.018,-.086),.039,.046),((0,-.018,-.082),.042,.047),
          ((0,-.018,-.065),.043,.047),((0,-.018,-.059),.041,.045)],'Sole',22)
    ellipse(m,[((0,.116,-.086),.039,.053),((0,.116,-.084),.044,.057),
          ((0,.116,-.075),.046,.057),((0,.116,-.07),.044,.055)],'Sole',24)
    for j in range(7):
        m.box((0,.081+.0117*j,-.0862),(.061,.002,.001),27)
    ellipse(m,[((0,.056,-.059),.047,.121),((0,.056,-.052),.0476,.121),
            ((0,.054,-.037),.048,.12),((0,.049,-.024),.049,.117,'Instep'),
            ((0,.035,-.015),.048,.105),((0,.022,-.007),.047,.084),
            ((0,.012,.009),.046,.069,'Instep'),((0,.004,.018),.045,.057),
            ((0,.002,.021),.043,.053)],'Leather',32,offset)
    pts=[V((.048*cos(t),.063+.103*sin(t),-.0248-.007*sin(t)))for t in np.linspace(-.03,pi+.03,24)]
    cord(m,pts,.002,'Backlit blue')
    for h,w,c in [(.074,.009,'Leather'),(.077,.0022,'Instep'),(.069,.0025,'Ink line')]:
        pts=[V((.046*cos(t),h+.0118*sin(t),-.028+.037*sin(t)))for t in np.linspace(0,pi,23)]
        cord(m,pts,w,c,7,1)
    for x in [-.008,.008]:
        m.box((x,-.062,-.026),(.0018,.002,.046),'Instep')
    return m
def jacket():
    m=Mesh()
    # Local origin at the pelvis.
    profile=[(-.008, .199,.168,'Ink line'),(.001,.212,.169,'Skirt'),
        (.02,.21,.167,'Violet yarn'),(.034,.199,.154,'Recess'),(.041,.199,.153,'Violet yarn'),
        (.074,.183,.115,'Violet yarn'),(.123,.152,.099,'Recess'),(.142,.153,.098,'Violet yarn'),
        (.232,.157,.094,'Violet yarn'),(.271,.177,.101,'Violet yarn'),(.325,.184,.102,'Violet yarn'),
        (.371,.18,.09,'Violet yarn'),(.411,.142,.073,'Recess'),(.432,.08,.058,'Recess'),(.445,.065,.052,'Recess')]
    def fold(q,a,j):
        k=.0029*cos(11*a+.58*j)+.0017*sin(15*a-j*.75)
        return q+V((cos(a)*k,k*sin(a),.004*cos(a*4+j*.68)))
    ellipse(m,[((0,.003,z),w,h,mat)for z,w,h,mat in profile],'Violet yarn',42,fold)
    ellipse(m,[((0,.003,.406),.067,.055),((0,0,.50),.057,.049),((0,.01,.548),.063,.054)],'Skin',20)
    # Two cream stripes round the folded rectangular sailor collar.
    n=23;v=[];ff=[];mats=[]
    bands=[(.173,'Ink line'),(.178,'Skirt'),(.183,'Snow thread'),(.189,'Ink line'),(.196,'Snow thread'),
        (.201,'Violet yarn'),(.275,'Violet yarn'),(.342,'Violet yarn'),(.384,'Violet yarn'),(.416,'Violet yarn'),(.442,'Recess')]
    for j,(z,colour)in enumerate(bands):
        for k in range(n):
            u=2*k/(n-1)-1
            x=.166*u*(1-.45*smooth(j,8,10))
            depth=.131+.003*cos(5*u+j*.48)-.03*u*u-.052*smooth(j,7,10)
            v.append((x,-depth,z+.011*u*u))
            if j and k:
                i=j*n+k;ff.append((i-n-1,i-n,i,i-1))
                mats.append(bands[j-1][1])
    m.push(v,ff,mats,True)
    for sg in (-1,1):
        for k in [-.004,.005]:
            pts=[V((.154*sg+k,-.106+.047*smooth(j,7,10),z+.011))for j,(z,_) in enumerate(bands[2:-1],2)]
            cord(m,pts,.0024,'Snow thread',5,1)
        # Bent arms and the two cuffs protect the letter ahead of her.
        elbow=V((sg*.204,.077,.111));shoulder=V((sg*.155,.009,.342))
        wrist=V((sg*.101,.211,.269))
        ellipse(m,[(shoulder+Z*z,.072*k,.074*k) for z,k in [(-.052,.916),(-.017,1.003),(.012,.977),(.035,.863),(.056,.597),(.065,.35),(.07,.08)]],'Sleeve',22)
        spindle(m,shoulder,elbow,.073,.061,'Sleeve',22)
        elbow0=elbow+V((-.005*sg,-.007,.015))
        ellipse(m,[(elbow0+Z*z,.061*k,.06*k)for z,k in [(-.063,.4),(-.051,.786),(-.033,.961),(-.004,1.023),(.021,.931),(.048,.681),(.064,.331)]],'Sleeve',20)
        spindle(m,elbow,wrist,.067,.048,'Sleeve',21)
        for uu,rr,ink0,depth in [(.869,.057,'Skirt',.134),(.843,.06,'Snow thread',.028),(.89,.0583,'Snow thread',.029),(.965,.052,'Violet yarn',.055)]:
            p=elbow.lerp(wrist,uu)
            m.cylinder(p,p+(wrist-elbow)*depth,rr,ink0,20)
        palm=wrist+V((-sg*.019,.011,.066))
        spindle(m,wrist,palm,.027,.039,'Skin',n=12)
        for k in range(4):
            b=palm+V((.013*sg*k-.019*sg,.009,-.019))
            spindle(m,b,b+V((-.018*sg,.022,.056-.003*k)),.008,.006,'Skin',n=8)
        if sg<0:
            m.cylinder(wrist,wrist+V((-.004,.006,.019)),.036,'Snow thread',20)
    m.box((0,.203,.333),(.238,.006,.149),22,roll(3,'X'))
    for j in range(8):
        m.box((j*.029-.105,.204,.409),(.015,.005,.005),28 if j%2==0 else 26)
    for p,r0 in [((0,0,.4),.081),((0,0,.425),.072)]:
        m.cylinder(V(p),V(p)+Z*.021,r0,'Kerchief',26)
    return m
def ribbon(t):
    m=Mesh()
    s0=timeIndex(t)
    for branch in [-1,1]:
        pts=[];edge=[]
        for j in range(21):
            u=j/20
            x=.017*branch+.009*sin(4*u+branch*.53)+(.058+.046*branch)*u**1.94+.038*sin(t*.132-u*4.7+branch*.321)*u**1.3
            y=-.069-.096*smooth(u,.557,.794)-.028*u+.009*sin(u*TAU+branch*.5)
            z=.366-(.266+.023*branch)*u+.019*u*sin(pi*s0-4*u)
            pt=V((x,y,z))
            side=V((.022-.009*u,.017*sin(u*5+t*.073),.003+.012*u))
            pts.extend((pt-side,pt+side))
            edge.append(pt+side)
        m.push(pts,[(j,j+1,j+3,j+2)for j in range(0,40,2)],'Kerchief',True)
        cord(m,edge,.0018,'Red thread')
    return m
def pleats(t):
    m=Mesh()
    k=timeIndex(t)
    h=pelvis(t)
    # Follow the two thigh segments separately. Preserve the curved hem.
    g1=leg(t,-1);g2=leg(t,1)
    n=96;v=[];ff=[];mats=[]
    down=[(-.069,'Skirt'),(.005,'Skirt'),(.134,'Skirt'),(.317,'Skirt'),(.493,'Skirt'),
          (.686,'Skirt'),(.876,'Skirt'),(.958,'Recess'),(.971,'Kerchief'),(.985,'Ink line'),(1,'Recess')]
    for j,(u,mat)in enumerate(down):
        for idx in range(n):
            angle=TAU*idx/n
            pleat=idx%4
            u0=angle-.055*cos(k*pi-1.27*u)+.049*u*sin(k*pi+.26*angle)
            xx,yy=cos(u0),sin(u0)
            thigh=mixv(g1[1],g2[1],smooth(xx,-.56,.56))-h
            sway=u*u*(.023*sin(2*u0+pi*k-.4)+.013*cos(5*u0+.21*t))
            gap=(.017 if pleat in (0,1) else -.009)*(.27+.69*u)
            r=.119+.093*u+sway+gap
            x=xx*(.159+.101*u+gap+sway)+.019*u
            y=yy*r+u*.586*(thigh.y)-.047*u**2+.014*(1-u)
            if yy>0:y+=.034*u*yy
            z=.05-.352*u+.011*u*u*cos(6*u0-pi*k)+u**2*.03*sin(pi*k-.87)*xx+.019*u**2*abs(thigh.y)*3
            v.append(h+V((x,y,z)))
            if not j:continue
            ix=j*n+idx;iz=j*n+(idx+1)%n
            ff.append((ix,iz,iz-n,ix-n))
            mm=down[j-1][1]
            if j<9 and pleat in (1,2):mm='Recess'
            mats.append(mm)
    m.push(v,ff,mats,False)
    floor=v[-n:]
    m.face(floor,'Ink line')
    return m

def head():
    m=Mesh()
    ellipse(m,[((0,.063,.44),.017,.015),((0,.057,.451),.043,.039),
         ((0,.035,.48),.084,.081),((0,.027,.517),.106,.105),
         ((0,.022,.596),.123,.117),((0,.011,.672),.118,.107),((0,.017,.717),.083,.071)],'Skin',30)
    # Back volume and parting
    ellipse(m,[((0,-.039,.473),.092,.075),((0,-.025,.484),.125,.117),
        ((0,-.003,.532),.134,.133),((0,.004,.582),.14,.135),
        ((0,.006,.635),.139,.133),((0,.009,.689),.133,.118),
        ((-.004,.01,.737),.102,.095),((-.008,.007,.767),.061,.054),((-.012,0,.778),.016,.014)],'Hair roots',42)
    return m
def hair(t,layer):
    # An authored travelling wave moves from the part to each free tip.
    # It changes the direction of separate curved volumes in object space.
    m=Mesh();r=random.Random(741+layer*79)
    rate=.088
    number=[24,22,32][layer]
    for i in range(number):
        n=30
        a0=mix(-1.76,1.85,(i+r.uniform(.08,.92))/number)
        radius=.148+.008*layer+r.uniform(-.008,.003)
        part=-.031
        ell=r.uniform(.8,1.048) if layer==0 else r.uniform(.667,1.152)
        if layer==2:ell+=.047
        curl=r.uniform(-.055,.087)
        force=r.uniform(.785,1.063)
        w=r.uniform(.019,.036) if layer==0 else(.011+r.uniform(-.007,.003) if layer==1 else .00144)
        phase=i*.944+r.uniform(-.6,.86)
        col0=r.choice(['Hair A','Hair B','Hair C','Hair D','Hair B'])
        if layer==2:col0=r.choice(['Red thread','Cold tip','Small light','Hair shadow','Hair shadow','Hair B','Hair C'])
        v=[];ff=[];materials=[];edge0=[];edge1=[];edge2=[]
        spine=[];u0=k=0
        for j in range(n):
            u=j/(n-1)
            h1=sat(u/.36)
            h0=h1*pi*.57
            ext=max(0,(u-.309)/.691)
            alpha=a0+.042*sin(u*9+phase)+.027*ext*sin(.17*t-3.14*u+phase)
            # Offset the apparent crown very slightly from the root.
            gust=t*rate-u*6.12
            rootXY=radius*sin(h0)
            shift=ext**1.586*force
            loose=smooth(u,.275,1.)
            dx=(.372+.131*cos(gust+.122)+curl)*shift+.059*loose*sin(gust*1.381+phase*.22)
            dy=-.193*ext**1.3-.034*shift*cos(phase+u*10+t*.1)-.049*loose*sin(gust)
            dz=(.112+.063*sin(gust*1.47+phase))*shift+.014*loose*sin(gust*1.867+phase)
            if layer==2:
                dx+=loose*.061*sin(phase)
                dy-=loose*.044
                dz+=.083*loose*sin(phase*3.18+gust)
            x=part*(1-h1)+sin(alpha)*rootXY+dx
            y=-.006-cos(alpha)*rootXY+.009*h1+dy-.031*loose
            z=.624+.156*cos(h0)+layer*.004+.006*sin(phase*1.5)*sin(h0)-(ell-.199)*ext+dz
            if layer==0:z-=.037*ext
            center=V((x,y,z))
            unit=V((cos(alpha),sin(alpha),0))
            normal=V((sin(alpha),-cos(alpha),0))
            side=unit.lerp(V((.57,.065,.83)),loose*.97).normalized()
            normal=normal.lerp(V((.02,-.986,.13)),loose*.91).normalized()
            radius0=w*min(1,.4+5*u)*min(1,.019+(1-u)*2.746)
            # The outer locks catch a cool filament and a thin warm rim.
            if layer<2:
                for l,(across,bump) in enumerate([(-1,0),(-.42,.34),(.37,.44),(1,0),(.0,-.19)]):
                    v.append(center+radius0*(across*side+bump*normal))
                    if j:
                        e=j*5+l;b=j*5+(l+1)%5
                        ff.append((e-5,e,b,b-5))
                        materials.append('Hair roots' if l>=3 else col0)
                edge0.append(center-radius0*side+normal*.0006)
                edge1.append(center+radius0*side*.81+normal*radius0*.171)
                edge2.append(center+radius0*(.076*side+.44*normal))
            spine.append(center)
        if layer==2:cord(m,spine,w*r.uniform(.57,1.04),col0,4,.11,.28)
        else:
            m.push(v,ff,materials,True)
            cord(m,edge0,.00184 if layer==0 else .0012,'Hair shadow',4,.041,.1)
            cord(m,edge1[4:],.00117,r.choice(['Small light','Cold tip','Red thread','Hair A','Hair C','Hair B']),4,.13,.42)
            if i%3!=0:
                ij=r.randint(4,8)
                cord(m,edge2[ij:ij+r.randint(3,7)],.0018,r.choice(['Small light','Hair C','Hair A','Small light']),4,.05,.27)
    return m

def nimbus():
    m=Mesh()
    m.ring((0,0,0),X,Y,.163,.167,'Little halo',110,solid=.0018)
    m.ring((0,0,.002),X,Y,.165,.16595,15,110)
    m.ring((0,0,.003),X,Y,.171,.17181,'Cold tip',104,0,pi*1.758)
    return m

def assembleBody(group):
    costume()
    bones=col('A  |  Foot and knee',group)
    coat=col('B  |  Clothes and folded letter',group)
    hair0=col('C  |  The wind under the doors',group)
    face=col('D  |  Crown',group)
    torso=jacket().done('01  /  I have something to send',c=coat)
    neck=head().done('02  /  On her way to the door',c=face)
    ring=nimbus().done('03  /  Unbroken',c=face)
    shoes=[loafer(sg).done('04  /  Lead foot' if sg<0 else '05  /  Follow',c=bones)for sg in (-1,1)]
    reach=[]
    for t in range(-2,107):
        p=pelvis(t);k=timeIndex(t);f=first+t
        for j,sg in enumerate((-1,1)):
            start,knee,ank,phi=leg(t,sg)
            reach.append((knee-start).length+(knee-ank).length)
            pin(shoes[j],f,ank,(phi,0,-4.15*sg+6.933))
        lean=-6.8-1.04*cos(pi*2*k)+1.821*smooth(t,70,105)
        rx=-2.31*sin(pi*k+.48)
        spin=8.71-5.41*cos(k*pi)-12.16*smooth(t,78,108)
        pin(torso,f,p,(lean,rx,spin))
        adj=V((.017*sin(k*pi+.22),.012,.0026*cos(k*pi*2-.44)))
        pin(neck,f,p+adj,(lean-3.6+1.31*sin(k*pi*2-.43),rx+1.93,spin-4.09+4.28*cos(pi*k)))
        pt=p+adj+V((.019*sin(pi*k+.662),.133,.876+.013*sin(.117*t)))
        pin(ring,f,pt,(5.33+4.7*cos(t*.083),16.9+2.23*sin(t*.118),-11+8*sin(t*.083)))
    print('MAX SUM OF LEG SEGMENTS',max(reach),min(reach),flush=True)
    bake('06  /  Near heel',lambda t:tights(t,-1),bones)
    bake('07  /  Far heel',lambda t:tights(t,1),bones)
    bake('08  /  Forty-eight folds',pleats,coat)
    bake('09  /  Under the collar',ribbon,coat,par=torso)
    for i,title in enumerate(['10  /  Primary locks','11  /  Flyaways','12  /  Loose filaments']):
        bake(title,lambda t:hair(t,i),hair0,par=neck)
    return torso,neck,ring,shoes

def inkGlow(material,hair):
    nt=material.node_tree;link=nt.links.new
    def new(n,x,y):
        v=nt.nodes.new(n);v.location=(x,y);return v
    glow=next(nd for nd in nt.nodes if nd.type=='EMISSION')
    color=glow.inputs[0];old=color.links[0].from_socket
    geo=next(nd for nd in nt.nodes if nd.type=='NEW_GEOMETRY')
    shade=new('ShaderNodeVectorMath',-636,482);shade.operation='DOT_PRODUCT'
    link(geo.outputs['Position'],shade.inputs[0])
    shade.inputs[1].default_value=(.628,1.12,-.628)
    film=new('ShaderNodeMath',-403,496);film.operation='MULTIPLY_ADD'
    link(shade.outputs['Value'],film.inputs[0]);film.inputs[1].default_value=4.629;film.inputs[2].default_value=.981
    sn=new('ShaderNodeMath',-189,501);sn.operation='SINE';link(film.outputs[0],sn.inputs[0])
    line=new('ShaderNodeMapRange',54,496);line.interpolation_type='SMOOTHSTEP'
    line.inputs['From Min'].default_value=.763;line.inputs['From Max'].default_value=.986
    line.inputs['To Min'].default_value=0;line.inputs['To Max'].default_value=.756 if hair else .57
    link(sn.outputs[0],line.inputs[0])
    light=new('ShaderNodeMixRGB',344,282);light.blend_type='ADD'
    link(line.outputs[0],light.inputs[0]);link(old,light.inputs[1])
    light.inputs[2].default_value=rgb('813995' if hair else '592568')
    uv=new('ShaderNodeTexCoord',-682,759)
    size=new('ShaderNodeVectorMath',-451,843);size.operation='MULTIPLY'
    size.inputs[1].default_value=(9.884,9.139,.671) if hair else (2.3,1.9,2.13)
    link(uv.outputs['Generated'],size.inputs[0])
    scratch=new('ShaderNodeTexNoise',-155,838)
    scratch.inputs['Scale'].default_value=24.114 if hair else 49.1
    scratch.inputs['Detail'].default_value=2.3
    link(size.outputs['Vector'],scratch.inputs['Vector'])
    layer=new('ShaderNodeMapRange',161,820)
    layer.inputs['To Min'].default_value=.294;layer.inputs['To Max'].default_value=1.47
    link(scratch.outputs['Fac'],layer.inputs[0])
    printing=new('ShaderNodeMixRGB',564,259);printing.blend_type='MULTIPLY'
    printing.inputs[0].default_value=.668
    link(layer.outputs[0],printing.inputs[2]);link(light.outputs[0],printing.inputs[1])
    link(printing.outputs[0],color);glow.location=(847,260)
    next(nd for nd in nt.nodes if nd.type=='OUTPUT_MATERIAL').location=(1114,278)
