"""15.b / A hand folds itself away. Hinges and moving camera, no path warping.
Angle sequence: two corners, the two leading edges, central fold and two wings.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from dart import *
a=args();zero=12699
s=setup('15b | A reply',zero+620,13586,'211934',True,.342)
s.cycles.samples=26;house()
rig=col('01 | Letter');paper=col('02 | The same handwriting')
hub=obj('Centre of lift',c=rig)
parts=buildDart(paper,hub,zero)
def move(f):
    t=f-zero
    u=smooth(t,637,787);launch=norm(t,803,894)
    z=(t-620)*.002+smooth(t,634,681)*.916+launch**1.71*3.12
    r=V((0,-.09+.076*cos(t*.085),z))
    r+=V((launch**1.848*7.12,launch**1.764*4.74,0))
    return r
for t in range(612,892):
    fly=smooth(t,790,891);j=smooth(t,653,800)
    pin(hub,zero+t,move(zero+t),
        (7.8*sin((t-627)*.024)*smooth(t,622,662)-21.16*fly,
        -6.8*smooth(t,634,701)+12.14*smooth(t,728,806)-14.65*fly,
        -.74-8.44*smooth(t,633,667)+14.62*smooth(t,675,730)+30.1*fly))
def shot1(f,t):
    # A tiny lateral offset avoids an orientation singularity crossing the zenith.
    u=ss(t);p=move(f);x=norm(f-zero,620,640);v=smooth(f-zero,634,689)
    at=V((.23*v,-.36+.11*v,0))
    v1=p+V((v*2.45,-.451-v*6.02,20.95-v*4.71))
    return(v1,p+at,-1.86*v,45.12-v*1.67)
def shot2(f,t):
    e=brake(t,.2,.14);center=move(f)
    return(center+V((6.83-17.58*e,-9.9+4.68*e,2.17+4.3*e)),
            center+V((1.34-1.77*e,-.082,.48)),14.1-26*e,38.44-5.14*e)
def shot3(f,t):
    e=ss(t);p=move(f);ang=-.745+.87*e
    at=p+V((-.84+.61*t,-.241,.38))
    return (p+V((11.2*sin(ang),-11.2*cos(ang),6.2-3.49*e)),
        at,3-15.2*e,34-3.13*t)
def shot4(f,t):
    p=move(f);u=ss(t);v=t*t
    eye=V((-9.87-6.48*u,-7.34+5.37*u,4.32+4.56*u))
    tar=V((-.971+3.38*t,1.12+5.22*u,1.86+2.79*u))
    return(eye,tar,-9.3+13.4*u,39.88-12.82*ss(t))
for tag,left,right,fn in [('A / Corners',620,679,shot1),('B / Leading edge',679,733,shot2),
              ('C / Repeated letter',733,803,shot3),('D / Try again',803,887,shot4)]:
    camera(tag,zero+left,zero+right,fn,1)
def tr(f):
    pts=[project(s,hub,(A,0,0)),project(s,hub,(-A,0,0)),project(s,hub)]
    for p in [(-A,B,0),(A-.41,B,0),(-A,-B,0),(A-.41,-B,0),(-3.53,1.74,0),(.63,-1.75,0),(3.65,-1.71,0)]:
        chosen=min(parts,key=lambda ob:min((v.co-(V(p)-X*A)).length for v in ob.data.vertices[:12]))
        pts.append(project(s,chosen,V(p)-A*X))
    return [s.camera.name[0]]+pts
render(s,a,tr)
