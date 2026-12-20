"""17 / The return of gravity.
Optical-axis geometry is calibrated against the wide shot at 1920 x 1080.
One severed ring, sixty minute marks and condensed frost. All geometry and
bounce motion are editable independently. The floor is at z = -462.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from atelier import *
a=args()
t0=14471
s=setup("17 | The return of gravity",t0+221,t0+906,'04052A',True,.451)
house()
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
C=V((529,0,162))
height=-462
rng=random.Random(120033)
crown=col("01 | Glass tubing")
glass=col("02 | Sixty marks")
dust=col("03 | Frost")
paint('Halo / interior','A0E6FF',1.14)
litho('Halo / underside','38459C','6498F5','E8E7FF','61FBFF',.29,(-.34,-.74,.54))
paint('Halo / edge','649DF8',1.36)
paint('Halo / hot','D6FAFE',1.48)
paint('Halo / last light','FF536A',1.0)
paint('Halo / ice','71B5FB',1.2)
def origin(t):
    light=smooth(t,553,636)
    return C+V((3.52*sin(t*.021),-2.15*cos(t*.029),2.09*sin(t*.043)-light*5.8))
def tilt(t):
    ang=22.91+.63*sin(.017*t)+smooth(t,548,644)*8.9
    dip=18.59+1.37*cos(t*.024)
    return roll(ang)@roll(dip,'X')
# The ring is separated along radial cleavage planes. A few tenths of a
# millimetre are removed by the seam. A datum nick travels around the crown.
n=39;r=57.9
sizes=[rng.uniform(.437,1.87) for _ in range(n)]
arcs=np.cumsum([0]+sizes)*TAU/sum(sizes)
parts=[]
def around(t):return V((cos(t),sin(t),0))
for j in range(n):
    start,stop=arcs[j],arcs[j+1]
    mid=(start+stop)/2;pt=around(mid)*r
    m=Mesh()
    for z,inner,outer,h,matt in [(0,1.98,1.98,2.18,'Halo / underside'),
         (.31,.96,1.11,1.26,'Halo / interior'),(.71,-1.19,1.94,.58,'Halo / edge')]:
        m.ring(-pt+Z*(z+h/2),X,Y,r-inner,r+outer,matt,9,start+.0003,stop-.0003,h)
    if j%4!=0:
        m.ring(-pt+Z*1.201,X,Y,r-.45,r+.39,'Halo / hot',6,start+.005,stop-.012)
    parts.append((m.done('Arc   /   %02d'%j,c=crown),mid,pt,1))
for j in range(60):
    u=TAU*j/60
    w=3.9 if j%5 else 9
    pt=around(u)*(r-5.1-w/2)
    m=Mesh()
    m.box((0,0,0),(w,1.53 if j%5 else 2.1,1.06),
        ('Halo / ice' if j%5 else 'Halo / hot') if j%15 else 'Halo / last light',roll(math.degrees(u),'Z'))
    parts.append((m.done('Minute  /   %02d'%j,c=glass),u,pt,2))
for j in range(118):
    u=rng.uniform(0,TAU)
    pt=around(u)*rng.uniform(56,61)
    m=Mesh()
    sz=.6+rng.random()**2*1.89
    m.push([(-sz,0,0),(0,sz*.66,.17),(.82*sz,-.21,0),(.176,0,.973*sz),(.115,.12,-sz*.394)],
           [(0,1,3),(1,2,3),(2,0,3),(0,4,1),(1,4,2),(2,4,0)],
           ['Halo / hot','Halo / ice',10,'Halo / interior',16,12 if j%11==0 else 9])
    parts.append((m.done('Frost   /   %03d'%j,c=dust),u,pt,3))
# Integrate ballistics at four substeps per frame. Horizontal loss on impact and
# an exponential air-drag term keep the fragments on the carriage floor.
hits=[]
for j,(ob,u,pt,kind) in enumerate(parts):
    trigger=635+round(6*abs(sin(.5*(u-2.75)))+rng.uniform(0,3.4))
    if j in (17,18):trigger=635
    def k(f,p,R,scale):
        ob.location=p;ob.rotation_quaternion=R;ob.scale=(scale,)*3
        for key in ('location','rotation_quaternion','scale'):
            ob.keyframe_insert(data_path=key,frame=t0+f)
    ob.rotation_mode='QUATERNION'
    def active(t):return (1 if kind==1 else .001+.999*smooth(t,551+j%60,625) if kind==2 else .001+.999*smooth(t,trigger-2,trigger+3))
    if kind!=3:
        for t in range(220 if kind==1 else 537,trigger,6):
            R=tilt(t);k(t,origin(t)+R@pt,R.to_quaternion(),active(t))
    R=tilt(trigger);q=R.to_quaternion()
    p=origin(trigger)+R@pt
    k(trigger,p,q,active(trigger))
    theta=u+rng.uniform(-.412,.412)
    size=[0,.87,1.34,1.55][kind]
    vt=size*rng.uniform(.93,3.05)
    vel=V((cos(theta)*vt+rng.uniform(-.8,.15),-abs(sin(theta))*vt*.75-.53,rng.uniform(-1.29,2.93)))
    g=rng.uniform(.142,.179) if kind<3 else rng.uniform(.102,.218)
    restitution=rng.uniform(.14,.35)
    axis=V(tuple(rng.uniform(-1,1) for i in range(3))).normalized()
    ang=rng.uniform(.045,.168)*size
    st=0;done=False
    foot=height+(1.32 if kind==1 else .69)
    for frame in range(trigger+1,893):
        bounce=False
        for _ in range(4):
            q=Quaternion(axis,ang*.25)@q
            vel.z-=g*.25
            vel*=1-.25*(.00414 if kind==3 else .00111)
            p+=vel*.25
            if p.z<foot:
                p.z=foot+min((foot-p.z)*restitution,1.19)
                vel.z=abs(vel.z)*restitution;vel.x*=.76;vel.y*=.78
                ang*=-.57
                if st==0:hits.append([frame,j])
                st+=1;bounce=True
                if vel.z<.48:done=True;break
        if (frame-trigger)%3==1 or bounce or frame<trigger+8 or done:
            k(frame,p,q,active(frame))
        if done:break
    ob['Release frame']=trigger+t0;ob['Bounces']=st
print('Break at',635+t0,'Contacts',len(hits),'earliest',min(hits),flush=True)
def cam(f,t):
    return ((0,-2600,0),(0,0,0),0,48.75)
oc=camera('01 | Three windows',t0+221,t0+906,cam,240)
oc.data.clip_end=5480
def sampleLight(f):
    return ['A']+[project(s,parts[k][0])for k in (0,7,12,17,18,25,29,34,37)]
s.cycles.samples=24
mark(t0+635,'The last bell')
mark(t0+min(hits)[0],'First contact')
render(s,a,sampleLight)
