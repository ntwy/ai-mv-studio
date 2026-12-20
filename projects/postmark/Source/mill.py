"""16 | East works  /  winter miniature
River, viaduct, folded bridge members, transmission lattice, refineries and mill roofs.
Profile based on the city on the red wing stamp. The unit of the set is a metre.
"""
from printshop import *
from rollingstock import coach
from dart import buildDart
unit=.204;rear=560;midZ=unit*413
van=V((0,-rear,midZ))
def stamp(u,v,d=0):
    return van+V(((u-627)*unit,rear,(627-v)*unit))*(1+d/rear)
def basis(x,y,z):return Matrix([V(x),V(y),V(z)]).transposed()
def heroRoute(t):
    return motion(t,[(-117,-40,-207,12),(-42,-48,-164,12),(0,-55,-136,9.2),
      (39,-63,-114,5.3),(92,-75,-83,2.3),(133,-82.6,-57,1.06),
      (169,-84,-35,3.54),(194,-86,-21.7,5.9),(216,-90,-14,9),
      (247,-95,-13,16.6),(278,-92,-15,26),(323,-85,-14,43),
      (364,-81,-8,60.4),(412,-72,4,76.9),(445,-60,5.2,87),
      (501,-37,-8,101),(541,-12,-9.92,110),(588,10,-4,119),
      (630,31,-1,126),(682,47,1,137),(740,71,0,152)])
def motion(t,keys):
    i=max(0,min(len(keys)-2,sum(1 for k in keys if k[0]<=t)-1))
    a0,p0=keys[max(0,i-1)][0],V(keys[max(0,i-1)][1:])
    a,p=keys[i][0],V(keys[i][1:])
    b,q=keys[i+1][0],V(keys[i+1][1:])
    b0,q0=keys[min(i+2,len(keys)-1)][0],V(keys[min(i+2,len(keys)-1)][1:])
    s=(t-a)/(b-a)
    return p*(1+2*s)*(1-s)**2+q*(3-2*s)*s*s+(q-p0)*((b-a)/(b-a0)*s*(1-s)**2)+(q0-p)*((b-a)/(b0-a)*(s-1)*s*s)
def shipAxes(t):
    x=(heroRoute(t+.1)-heroRoute(t-.1)).normalized()
    z=Z*.96-Y*.026
    y=z.cross(x).normalized()
    z=x.cross(y).normalized()
    turn=sample([(-3,-25),(45,8),(113,21),(179,-24),(225,6),(253,-13),(332,32),(385,21),(414,-22),(460,-36),(505,17),(572,23),(640,-19)],t)+4.8*sin(t*.069)
    return basis(x,y,z)@roll(turn,'X')
def pilot(group,zero,maskMode):
    par=obj('One letter',c=group)
    parts=buildDart(group,par,zero,False,maskMode)
    par.rotation_mode='QUATERNION';last=None
    for i in range(-4,685,2):
        rr=shipAxes(i).to_quaternion()
        if last and last.dot(rr)<0:rr.negate()
        last=rr.copy()
        par.rotation_quaternion=rr;par.keyframe_insert('rotation_quaternion',frame=zero+i)
        size=.201+.036*smooth(i,301,421)+.123*smooth(i,440,562)
        pin(par,zero+i,p=heroRoute(i),scale=size)
    return par
def millInk():
    # Material names are stable; the CG mattes use these ids as well.
    for name,c,pow in [
       ('window red','FF1643',1.46),('hot red','FF4239',2.92),('vapor light','54C7FF',2.21),
       ('candle','FF9B67',1.53),('blue glass','212450',1),('depth','090C27',1),
       ('snowbank','969BDE',.77),('shadow','080620',1),('deep red','691142',.94),
       ('inside','4E5288',1),('salt','C2B9E6',.91),('red iron','812F4A',.62),
       ('white lamp','FCF0C8',3.),('small lens','FE4098',1.3),('icing','505689',1),
       ('black window','04061B',1),('near rail','263B74',.71),('edge','6F85ED',.94)]:
        paint(name,c,pow)
    for name,c1,c2,c3,c4 in [('cement','090A2A','121844','2B3576','3E62B0'),
      ('deep steel','050422','15184B','364D93','7177CD'),('red oxide','160729','52264C','AC3655','FD725B'),
      ('concrete','08072B','191A49','2E3471','584E95'),('windows','030527','202C55','3A3E8E','7274AD'),
      ('ice roof','1E225C','37488F','7683C4','7C86E2'),('stack','140729','473863','AA86AE','F997BB')]:
        litho(name,c1,c2,c3,c4,.053,key=(-.63,-.257,.721),breaks=(.061,.44,.88))
def snowbank(m):
    m.box((0,43.5,-1),(586,85,8),'depth')
    m.box((0,1,1.5),(616,2.6,4),'cement')
    m.box((0,.4,3.5),(587,1.52,.28),'snowbank')
    for j in range(-91,91):
        x=j*3.06
        m.box((x,-.472,1.63),(.17,.3,3.59),'deep steel')
        m.box((x,.591,4.13),(.08,.093,1.074),'deep steel')
        if j%11==3:
            m.box((x,-.56,2.63),(.611,.23,.251),'red oxide')
            m.box((x,-.705,2.63),(.426,.03,.078),'hot red')
        if j%26==6:
            for l in range(18):
                z=.285+.175*l
                m.box((x+.278*l,-1.31,z),(.453,1,.14),'cement')
                m.box((x+.278*l,-1.31,z+.078),(.41,1.04,.041),'icing')
    for z in [4.02,4.65]:m.box((0,.59,z),(558,.075,.054),'icing')
def sootHouse(m,r,x,y,z,w,l,h,back=False):
    # Gabled mill with a frosted corrugated roof.
    m.box((x,y,z+.5*h),(w,l,h),'deep steel' if back else 'cement')
    e=z+h
    peak=min(w*.245,h*.36)
    m.prism([(x-w*.5,y-l*.5-.016,e),(x+w*.5,y-l*.5-.016,e),(x,y-l*.5-.016,e+peak)],(0,l+.032,0),'deep steel')
    for sg in [-1,1]:
        z0=e-.071
        m.face([(x+sg*(w*.5+.29),yy,z0) for yy in [y-l*.5-.31,y+l*.5+.31]]+
               [(x,yy,e+peak+.216)for yy in [y+l*.5+.31,y-l*.5-.31]],'near rail' if back else 'ice roof')
        m.bar((x,y-l*.5-.292,e+peak+.163),(x+sg*(w*.5+.34),y-l*.5-.293,z0),.119,'edge')
        m.box((x+sg*(w*.5+.244),y,z0),(.123,l+.636,.108),'icing')
    m.box((x,y,e+peak+.198),(.331,l+.664,.237),'snowbank')
    if not back:
        for j in range(3):
            m.box((x-.23,y-l*.34+j*l*.37,e+peak+.442),(.927,.98,.74),'cement')
    nf=max(1,int(h/2.68));cols=max(2,int(w/1.81))
    for i in range(cols):
        u=x+(i+.5-cols*.5)*(w-.61)/cols
        for b in range(nf):
            hh=z+(b+.55)*h/nf
            ink=r.choice(['candle','blue glass','black window','icing','edge','black window','near rail'] if back else ['candle','inside','black window','edge','window red','blue glass','black window','candle'])
            m.box((u,y-l*.5-.045,hh),(1.04,.067,.98),'shadow')
            m.box((u,y-l*.5-.091,hh),(.861,.041,.74),ink)
            if not back:
                m.box((u,y-l*.5-.133,hh),(.073,.034,.83),'shadow')
                m.box((u,y-l*.5-.134,hh+.086),(.91,.034,.073),'shadow')
def mast(m,x,y,z,w,h,warm):
    for j in range(4):
        lo=V((x+(-1 if j%2 else 1)*w*.5,y+(-1 if j>1 else 1)*w*.5,z))
        hi=V((x+(lo.x-x)*.117,y+(lo.y-y)*.117,z+h))
        m.bar(lo,hi,w*.023,'deep steel')
        sign=1 if j%2 else -1
        for k in range(7):
            a=mixv(lo,hi,k/7);b=mixv(lo,hi,(k+1)/7)
            if j in [0,3]:b.x=2*x-b.x
            else:b.y=2*y-b.y
            m.bar(a,b,w*.011,'deep steel')
            a=mixv(lo,hi,(k+1)/7)
            m.bar(a,b,w*.016,'deep steel')
    for zz in [.64,.772,.892]:
        d=w*(.69 if zz>.8 else .86)
        m.box((x,y,z+h*zz),(d*2,.303,.186),'deep steel')
        for sg in [-1,1]:
            m.bar((x,y,z+h*(zz+.063)),(x+sg*d,y,z+h*zz),.104,'deep steel')
            m.box((x+sg*d*.933,y,z+h*zz-.315),(.157,.202,.559),'icing')
    m.box((x,y,z+h),(w*.196,w*.196,.51),'red oxide')
    m.box((x,y,z+h+.345),(.351,.344,.37),warm)
    m.box((x,y,z+h+.029),(.616,.616,.113),'icing')
def stack(m,x,y,z,h,r):
    for j in range(12):
        q=j/12;mat='stack'if j%2 else 'red oxide'
        m.cylinder((x,y,z+h*q),(x,y,z+h*(j+1)/12),r*(1-q*.49),mat,18,r2=r*(1-(q+1/12)*.49),cap=False)
        if j%3==2:
            w=r*(1-q*.49)
            m.cylinder((x,y,z+h*q),(x,y,z+h*q+.117),w+.133,'icing',20)
    m.cylinder((x,y,z+h-.12),(x,y,z+h+.18),r*.57,'shadow',22)
    for j in (-1,1):
        m.box((x+j*r*.517,y,z+h+.161),(.21,.22,.31),'window red')

def refinery(factory,zero):
    r=random.Random(176)
    coast=Mesh();snowbank(coast)
    for strip in range(4):
        y=8.3+strip*22
        x=-233+r.uniform(-8,2)
        while x<224:
            w=r.uniform(6.5,17.3);depth=r.uniform(8.4,13.7)
            h=r.uniform(3.3,7)if strip==0 else r.uniform(3.06,14)
            if r.random()<.79:
                sootHouse(coast,r,x,y,3,w,depth,h,strip>0)
            else:
                rad0=w*.369
                coast.cylinder((x,y,3),(x,y,3+h),rad0,'deep steel',24)
                for j in range(5):
                    z=3.13+j*.24*h
                    coast.cylinder((x,y,z),(x,y,z+.147),rad0+.16,'icing' if j in (0,4)else 'cement',26)
                coast.cylinder((x,y,3+h),(x,y,3.7+h),rad0,'ice roof',22,rad0*.27)
                for j in range(11):
                    u=TAU*j/11;p=V((x,y,3))+radial(u)*(rad0+.07)
                    coast.cylinder(p,p+h*Z,.066,'shadow',7)
            if strip>0 and r.random()<.31:
                h2=h+r.uniform(5.3,21.4)
                stack(coast,x+2.1,y+depth*.6,3,h2,r.uniform(.51,1.54))
            x+=w+r.uniform(.7,2.9)
    # The chimney in the lower-right corner of P120.
    stack(coast,60.8,24,3.,52.,2.93)
    for z in [3.1,4.3,5.71,8.1]:
        coast.cylinder((-194,14,z),(200,14,z),.41,'red oxide'if z<6 else'deep steel',10)
    coast.done('Cold storage  /  East bank',c=factory)
    m=Mesh()
    for row in range(3):
        xx=-192
        zz=18+row*5
        step=29.7+row*3.74
        h=18.5+row*5.14
        wires=[]
        for j in range(14):
            x=(j-7)*step-9*row+.74
            y=7+row*16+.047*x
            mast(m,x,y,3.25,4.36,h,'hot red')
            wires.append(V((x,y,3.25+h+.407)))
            if j==0:continue
            for k in range(4):
                def segment(u):
                    p=mixv(wires[-2],wires[-1],u)
                    p.y+=k*.31
                    return p-Z*(h*(.12+.125*k)+.83+9.22*u*(1-u))
                for ix in range(11):m.bar(segment(ix/11),segment((ix+1)/11),.042,'black window')
    m.done('Dusk   /   suspension lines',c=factory)
    return wires
def viaduct(steel,zero):
    # Bridge spans are 31m. Crossing at x=-84 is deliberately the centre of a span.
    m=Mesh();y=-33.4
    for j in range(-7,9):
        x=-99.5+31*j
        m.box((x,y,4.5),(2.81,7.1,11),'cement')
        m.box((x,y,1.7),(3.82,7.46,.71),'deep steel')
        m.box((x,y,7.43),(4.75,7.162,.96),'red oxide')
        for sg in [-1,1]:
            m.box((x,y+sg*3.595,4.98),(.94,.121,1.72),'shadow')
            m.cylinder((x,y+sg*3.67,5.1),(x,y+sg*3.869,5.1),.232,'hot red',16)
            m.bar((x,y+sg*2.31,4.43),(x+7,y+sg*2.31,9.16),.485,'cement')
            m.bar((x,y+sg*2.31,4.43),(x-7,y+sg*2.31,9.16),.485,'cement')
            yy=y+sg*2.44
            for k in range(6):
                u=x+31*k/6;v=x+31*(k+1)/6
                z,w=(10.1,16.16)if k%2==0 else (16.16,10.1)
                m.bar((u,yy,z),(v,yy,w),.216,'deep steel')
                m.bar((u,yy,16.19),(u,yy,9.28),.106,'red oxide')
                for ht in (9.6,11.6,15.83):
                    m.box((u,yy-.177,ht),(.39,.119,.386),'cement')
                    for dx in (-.132,.132):
                        m.box((u+dx,yy-.232,ht+.11),(.04,.076,.051),'icing')
            m.box((x+15.5,yy,16.19),(31.12,.34,.37),'deep steel')
            m.box((x+15.5,yy,16.42),(31.12,.331,.081),'icing')
            m.box((x+15.5,yy,9.49),(31.09,.63,1.37),'deep steel')
            m.box((x+15.5,yy,8.86),(31.09,.781,.13),'near rail')
            m.box((x+15.5,yy,10.155),(31.07,.705,.14),'icing')
            m.box((x+15.51,yy,9.32),(12.91,.668,.047),'red oxide')
            m.box((x+15.51,yy,8.84),(2.13,.81,.24),'vapor light')
        for k in range(8):
            m.box((x+31*k/8,y,9.08),(.27,5.67,.386),'near rail')
        for k in range(3):
            u=x+31*k/3
            m.box((u,y,16.168),(.21,5.14,.21),'deep steel')
            m.bar((u,y-2.3,16.176),(u+10.3,y+2.3,16.176),.15,'red oxide')
            m.bar((u,y+2.3,16.176),(u+10.3,y-2.3,16.176),.15,'red oxide')
    m.box((-13,y,9.76),(464,4.94,.638),'cement')
    for d in [-.61,.61]:m.box((-13,y+d,10.12),(462,.173,.184),'icing')
    m.box((-13,y,15.30),(461,.073,.064),'edge')
    m.done('Fifty spans of iron',c=steel)
    cars=[]
    for k in range(6):
        o=coach('Car '+str(k+1),steel,k==0)
        for f in [-4,670]:
            # Forward is minus local Y.
            pin(o,zero+f,(-84-15.92*k+.73*(f-104),y,10.21),(0,0,90))
        cars.append(o)
    return cars
def surface(name):
    mat=material(name,'0A1449');nt=mat.node_tree;wire=nt.links.new
    def nn(what,x,y):
        a=nt.nodes.new('ShaderNode'+what);a.location=(x,y);return a
    bs=nn('BsdfAnisotropic',156,162);bs.inputs['Color'].default_value=rgb('8D8AC5')
    bs.inputs['Roughness'].default_value=.044
    tc=nn('TexCoord',-1387,0)
    mul=nn('VectorMath',-1175,132);mul.operation='MULTIPLY'
    wire(tc.outputs['Object'],mul.inputs[0]);mul.inputs[1].default_value=(.65,6.1,1)
    noise=nn('TexNoise',-902,37);wire(mul.outputs[0],noise.inputs[0]);noise.inputs['Scale'].default_value=1.316
    noise.inputs['Detail'].default_value=2.3;noise.inputs['Roughness'].default_value=.56
    bump=nn('Bump',-623,159);bump.inputs['Strength'].default_value=.316;bump.inputs['Distance'].default_value=.016
    wire(noise.outputs[0],bump.inputs['Height']);wire(bump.outputs['Normal'],bs.inputs['Normal'])
    col0=nn('ValToRGB',-382,-107);cr=col0.color_ramp
    cr.elements[0].position=.244;cr.elements[0].color=rgb('0B0A34')
    cr.elements[1].position=.821;cr.elements[1].color=rgb('32397B')
    wire(noise.outputs[0],col0.inputs[0])
    em=nn('Emission',-81,-121);wire(col0.outputs[0],em.inputs[0])
    mx=nn('MixShader',391,53);mx.inputs[0].default_value=.41
    wire(bs.outputs[0],mx.inputs[1]);wire(em.outputs[0],mx.inputs[2])
    return output(mat,mx.outputs[0])
def frozen(river):
    m=Mesh()
    mat=surface('Reflections   /   the last ferry')
    m.face([(-801,-841,0),(801,-841,0),(801,0,0),(-801,0,0)],mat)
    m.done('Canal water',c=river)
    m=Mesh()
    r=random.Random(5684)
    for j in range(2241):
        x=r.uniform(-194,106);y=r.uniform(-167,.1)
        w=r.uniform(.037,1.143);l=r.uniform(.037,.246)
        p=V((x,y,r.uniform(.014,.08)))
        tint=r.choice(['icing','near rail',31,'cement','icing',11,'deep steel'])
        if j<519:
            if abs(x+74)<24:w*=2.17;l*=1.8
            pts=[]
            for i in range(8):
                theta=i*TAU/8
                pts.append(p+X*w*r.uniform(.68,1.16)*cos(theta)+Y*l*2.13*r.uniform(.72,1.36)*sin(theta))
            m.prism(pts,Z*.063,'cement',tint)
        else:m.face([p-w*X,p+l*.22*Y,p+X*w*.8,p-Y*l*.16],tint)
    m.done('Slashed silver   /   ice floes',c=river)
    waves=Mesh()
    for j in range(1109):
        x=r.choice([-163,-147,-118,-99,-84,-68,-37,-30,-9,12,28,46,68,92,106])
        y=r.uniform(-151,-6)
        p=V((x+r.uniform(-1.57,1.56),y,.047))
        m0=r.choice(['red oxide','window red','deep red','hot red',31,'icing','near rail'])
        w=r.uniform(.059,.91)
        waves.face([p-X*w,p+Y*.095,p+X*w,p-Y*.046],m0)
    waves.done('Neon   /   reflections',c=river)
