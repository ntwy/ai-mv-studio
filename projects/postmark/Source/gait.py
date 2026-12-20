"""Car 02. Ankle contact, foot roll, body trajectory and continuous camera.
Distances are in metres. The film begins 51 camera frames before the first contact.
The time map changes the shutter speed of a single walk, not just the camera speed.
"""
from passenger import *
import passenger as base
from functools import lru_cache
origin=958;stop=1200;total=stop-origin
h=.095
feet=[0,23,51,85]
contacts=[51,139,162,190,224]
def phase(t):
    return motion(t,[(-30,.483,0,0),(0,.696,0,0),(26,.828,0,0),(51,1,0,0),(74,1.163,0,0),
           (101,1.324,0,0),(121,1.575,0,0),(139,2,0,0),(162,3,0,0),(190,4,0,0),(224,5,0,0),(252,6,0,0),(280,7,0,0)])[0]
def aisle(s):
    return .305-.888*smooth(s,1.91,6.25)+.012*sin(1.61*s)
plant={-3:-3.586,-2:-2.866,-1:-2.149,0:-1.432,1:-.724,2:0.,3:.705,4:1.393,5:2.044,6:2.638,7:3.129,8:3.522,9:3.85}
def step(k):
    return V((aisle(k+.5)+(.071 if k%2==0 else -.071),plant[k],0))
def direction(k):
    return math.degrees(math.atan2(aisle(k+.03)-aisle(k+.97),plant[k+1]-plant[k]))+(-3.8 if k%2==0 else 3.8)
# The contact line follows the actual lower profile of the tread.
sole=[(-.066,.0050),(-.060,.0009),(-.052,.00045),(.018,.00045),(.029,.0026),(.032,.0084),
      (.066,.009),(.08,.0031),(.095,.00045),(.144,.00045),(.153,.001),(.16,.00255),(.17,.0058),(.177,.0108)]
def rest(k,r):
    angle=rad(r)
    grounded=min(y*sin(angle)+(z-h)*cos(angle)for y,z in sole)
    x=step(k);pivot=-.052 if r>0 else .157
    # Rock heel to toe with a fixed contact point. The passive pivot is under the last.
    yaw=direction(k)
    x+=roll(yaw,'Z')@V((0,pivot*(1-cos(angle))-h*sin(angle),.00064-grounded))
    return x
@lru_cache(maxsize=1024)
def ankle(t,sg):
    u=phase(t);k=int(math.floor(u))
    if (k%2==1)!=(sg==-1):k-=1
    s=u-k
    a=11.9*(1-smooth(s,.0,.126))-33.51*smooth(s,.708,1.171)
    if s<=1.171:return rest(k,a),a,direction(k)
    q=norm(s,1.171,2)
    a=sample([(0,-33.51),(.157,-43.31),(.316,-42.78),(.529,-24.74),(.713,-3.64),(.901,10.73),(1,11.9)],q)
    yaw=mix(direction(k),direction(k+2),ss(q))-.88*sg*sin(q*pi)
    dest=rest(k+2,11.9);src=rest(k,-33.51)
    p=mixv(src,dest,ss(q))
    p.z+=.094*sin(q*pi)**1.16+.024*sin(q*TAU)
    p.x+=.024*sg*sin(pi*q)**2
    p.z=max(rest(k+2,a).z,p.z)
    return p,a,yaw
def hip(sg,u):
    return V((sg*.068,sg*.0241*cos(pi*u),-.005*sg*sin(pi*u)))
@lru_cache(maxsize=512)
def center(t):
    u=phase(t);l=motion(u,[(k,0,v,0)for k,v in plant.items()]).y
    x=aisle(u)-.026*sin(pi*u)
    y=l-.346+.045*smooth(u,3.9,6)
    z=.840+.044*sin(pi*u)**2-.021*smooth(u,4.93,6.09)
    # Keep both soles planted within a common reach envelope.
    for sg in (-1,1):
        delta=ankle(t,sg)[0]-hip(sg,u)
        z=min(z,delta.z+math.sqrt(max(.005,.838**2-(x-delta.x)**2-(y-delta.y)**2)))
    return V((x,y,z))
@lru_cache(maxsize=1024)
def hinge(t,sg):
    u=phase(t);a=ankle(t,sg)[0]
    p=center(t)+hip(sg,u)
    v=a-p;d=v.length;z=v.normalized()
    front=V((-.077-.153*smooth(u,2.1,3.4)+.048*sg,.982,.008))
    q=(front-z.dot(front)*z).normalized()
    f0=.423;f1=.417
    g=.5*(d+(f0*f0-f1*f1)/d)
    knee=p+z*g+q*math.sqrt(max(.0,f0*f0-g*g))
    return p,knee,a
def stockings(t,sg):
    m=Mesh();p,k,a=hinge(t,sg)
    v=[];poly=[];mats=[]
    n=36
    geo=[(-.041,.034),(.015,.0341),(.081,.0348),(.116,.0344),(.183,.0358),(.249,.0387),
        (.332,.0432),(.414,.0461),(.481,.0475),(.557,.0481),(.626,.0477),(.733,.0441),
        (.817,.0424),(.898,.0423),(.951,.0437),(1.,.0448),(1.053,.0465),(1.127,.0487),
        (1.205,.0518),(1.371,.0589),(1.675,.0672),(1.81,.0697),(2.,.0697)]
    for j,(h0,r)in enumerate(geo):
        b=smooth(h0,.816,1.189)
        q=mixv(k+(k-a)*(h0-1),k+(p-k)*(h0-1),b)
        up=mixv((k-a).normalized(),(p-k).normalized(),b).normalized()
        x=Y.cross(up).normalized();y=up.cross(x)
        q-=y*(.00886*sin(pi*sat(h0))**3-.0051*math.exp(-((h0-.98)/.086)**2))
        q+=x*sg*(.0028*math.exp(-((h0-.581)/.179)**2))
        for i in range(n):
            ang=i*TAU/n
            sh=.00075*sin(5*ang-8*h0)*smooth(h0,.19,.07)
            v.append(q+(x*cos(ang)+1.076*y*sin(ang))*(r+sh))
            if j==0:continue
            ix=j*n+i;iz=j*n+(i+1)%n
            poly.append((ix-n,iz-n,iz,ix))
            mats.append('Wool socks')
    m.push(v,poly,mats,True)
    return m
def shape(label,fn,c,times,par=None):
    return base.bake(label,lambda j:fn(j+139),c,[i-139 for i in times],par)
def cameraPath(f,_=0):
    t=f-origin
    # Macro to dolly to shoulder. The door is a fixed aiming point.
    eye=motion(t,[(-13,-.231,-.93,.123),(0,-.291,-.877,.117),
          (26,-.346,-.389,.159),(51,-.413,-.248,.138),
          (74,-.422,-.427,.132),(96,-.444,-.703,.116),
          (115,-.488,-1.126,.105),(128,-.472,-1.604,.428),
          (139,-.403,-2.362,.751),(154,-.129,-2.794,.917),
          (174,.368,-2.514,1.246),(192,.695,-2.164,1.561),
          (207,.423,-1.992,1.607),(220,-.237,-1.858,1.412),
          (230,-.656,-1.174,1.325),(237,-.839,-.318,1.377),
          (241,-.874,.273,1.412),(246,-.891,.796,1.41)])
    look=motion(t,[(-10,.287,-.905,.12),(0,.287,-.929,.102),(25,.302,-.937,.10),
          (51,.307,-.884,.083),(79,.291,-.823,.070),(96,.289,-.777,.084),
          (114,.28,-.729,.097),(126,.22,-.561,.127),(139,.107,-.456,.511),
          (152,.048,.014,.867),(165,-.069,.312,.9),(190,-.381,1.165,.906),
          (207,-.543,1.855,.896),(220,-.614,2.156,.933),
          (230,-.742,2.927,1.067),(237,-.899,4.71,1.093),
          (241,-.924,5.393,1.053),(247,-.926,5.46,1.09)])
    optics=motion(t,[(-5,61,-4.18,0),(16,53.6,-1.7,0),(53,44.35,1.53,0),
          (87,43.4,2.83,0),(108,41.1,2.,0),(121,34.6,-4,0),
          (136,30.5,-6.88,0),(151,28.1,-2.46,0),(170,30.96,1.15,0),
          (190,32.14,4.128,0),(208,33.38,.23,0),(225,32.9,-3.5,0),
          (231,36.42,-1.63,0),(237,46.27,-4.3,0),(241,60.712,-7.42,0),(246,66.3,-8.03,0)])
    if t<127:
        tip=ankle(t,-1)[0]+V((-.012,.071,-.045-.022*(1-smooth(t,0,40))))
        d=(tip-eye).length
        axis=(tip-eye).cross(Z).normalized()
        lead=tip-d*36/optics.x*axis*(.176-.119*smooth(t,2,67)+.018*sin(t*.061))
        look=lead.lerp(look,smooth(t,95,127))
    return eye,look,optics.y,optics.x
def frameRange(args):
    if args.mode not in ('Skin','Draft','Check','Solo','Quick'):return list(range(-4,249,2))
    if not args.frames:return [0,51,100,130,139,160,194,214,241]
    trial=[]
    for r in args.frames.split(','):
        if r=='all':return list(range(-4,249,3))
        if ':' in r:trial.extend(range(*map(int,r.split(':'))))
        else:trial.append(int(r))
    return sorted({k-origin+v for k in trial for v in ([0,1] if args.mode=='Check' else [0])}|{-4,248})
