"""16   /   FROM HERE TO THE POSTMARK
Scale change without a cut. Lens moves from canal to press registration.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from winterworks import *
a=args();start=13586
s=setup("16 | A quarter of an inch",start,start+650,'08092B',False,.375)
house();millInk()
s.cycles.max_bounces=2;s.cycles.sample_clamp_indirect=4.5
hero=col("01 | Single letter")
factory=col("02 | The East Works")
steel=col("03 | Six cars off the main line")
sky=col("04 | Winter")
river=col("05 | Canal / snow")
flock=col("06 | The sky folds")
plane=pilot(hero,start,False)
wires=refinery(factory,start);cars=viaduct(steel,start)
frozen(river)
# The sky rotates through three separate engraved panels. Keep it outside
# the arc of the camera even after the lens has retreated half a kilometre.
def heaven():
    m=Mesh();n=153
    v=[at(TAU*i/n,721,z)for i in range(n+1)for z in (-108,539)]
    m.push(v,[(i,i+1,i+3,i+2)for i in range(0,n*2,2)],lithoprint('Blue hour','P125_Distance.png',.731))
    me=m.data('Night cyclorama');uv=me.uv_layers.new(name='Night')
    for l in me.loops:
        j=l.vertex_index;ix=j//2;frame=(ix%51)/51
        # Last edge of each UV island.
        if ix and ix%51==0 and l.index%4>=2:frame=1.
        uv.data[l.index].uv=(1-frame,j%2)
    o=obj('Three panels of winter',me,None,sky)
    f=Mesh();r=random.Random(847)
    for j in range(3254):
        theta=TAU*r.random();p=at(theta,431,r.uniform(6,416))
        if p.y<0 and abs(p.x)<85:continue
        size=r.uniform(.05,.39);nn=tangent(theta)
        f.face([p-size*nn,p+size*Z,p+size*nn,p-size*Z],r.choice([10,5,9,'edge','white lamp','near rail',12]))
    f.done('The year turning',c=sky)
heaven()
ironworks(factory);quay(river);gussets(steel)
flightCount=flockScene(flock,start)
s['Darts on the stationary plate']=flightCount
s.cycles.samples=44
if a.mode=='Keys':
    inks=[paint('R   /   blue flower','FF0000'),paint('G   /   the rest of the sky','00FF00'),
       paint('B   /   signal glasses','0000FF'),paint('K   /   opaque','000000')]
    hot=['window red','hot red','white lamp','small lens','vapor light','candle','05 pool','06 lemon','07 lamp','16 azure']
    for ob in s.objects:
        if ob.type!='MESH':continue
        if ob.users_collection[0]==hero:slot=0
        elif ob.users_collection[0]==flock:slot=2 if 'address without' in ob.name else 1
        else:slot=None
        for m in ob.material_slots:
            k=slot if slot!=None else 2 if m.material.name in hot else 3
            m.link='OBJECT';m.material=inks[k]
# Binders for the impression
def lens(f,t):
    u=f-start;h=heroRoute(u)
    # Decouple the camera dolly from the bird as it reaches the second bank.
    away=motion(u,[(-71,2.6,-6.85,4.7),(0,2.69,-5.964,1.385),
       (34,2.55,-4.92,1.48),(73,-1.86,-4.06,.513),
       (114,-4.19,-2.76,.704),(142,-1.45,-3.18,.076),
       (165,.146,-4.321,-.627),(187,1.03,-5.763,-1.53),(217,3.58,-5.503,-2.56),
       (253,3.14,-3.88,.15),(289,2.07,-4.851,1.98),(327,1.326,-4.53,1.267),
       (355,-1.65,-6.33,-1.24),(395,-8.88,-6.62,-6.18),(424,-8.33,-4.24,-5.77),
       (454,-3.94,-6.76,-2.5),(481,1.38,-14.16,-2.81),(501,7.62,-35.1,-6.8),
       (529,21,-108,-11),(570,23,-295,-29),(626,21,-545,-38),(655,16,-588,-38)])
    lock=smooth(u,507,626)
    p=mixv(h+away,van,lock)
    p.x+=.76*smooth(u,82,106)*(1-smooth(u,106,130))
    off=motion(u,[(-30,-.37,0,.05),(0,-.594,.028,.211),(42,.28,0,.38),(96,.41,.13,.11),
       (151,.07,.25,.26),(181,.085,.42,.51),(205,-.14,.44,1.01),(248,-.09,.097,.228),
       (309,-.25,.46,-.05),(353,.32,1.73,.1),(426,1.74,1.32,.16),
       (460,.53,.2,.3),(499,-1.92,0,-2.83),(537,-1,0,-9),(594,0,0,0)])
    tar=mixv(h+off,stamp(627,627),smooth(u,504,625))
    bank=motion(u,[(-10,5,0,0),(29,-6,0,0),(70,7,0,0),(118,14,0,0),(153,0,0,0),
       (192,-18,0,0),(221,-37,0,0),(261,-63,0,0),(294,-31,0,0),(338,7,0,0),
       (397,23,0,0),(449,11,0,0),(502,-12,0,0),(585,-3,0,0),(625,0,0,0),(680,0,0,0)])[0]
    lens=motion(u,[(-10,37,0,0),(0,42,0,0),(65,30,0,0),(141,37,0,0),(198,26,0,0),
       (263,33.2,0,0),(328,44.6,0,0),(394,32,0,0),(443,38.4,0,0),(478,34,0,0),
       (545,48,0,0),(592,63,0,0),(625,85.4,0,0),(675,84,0,0)])[0]
    lens=mix(lens,36*rear/(unit*mix(1530,1730,norm(u,579,650))),smooth(u,529,587))
    return(p,tar,bank,lens)
oc=camera('A | From her hand to a single stamp',start,start+650,lens,1)
# Track focus as the aircraft skims the freezing surface.
oc.data.dof.use_dof=True;oc.data.dof.aperture_blades=7
for i in range(-4,656,3):
    xyz0=lens(start+i,0)[0];point=heroRoute(i)
    oc.data.dof.focus_distance=(xyz0-point).length
    oc.data.dof.aperture_fstop=2.96+1.24*smooth(i,278,364)-2.57*smooth(i,395,441)+6.932*smooth(i,495,571)
    oc.data.dof.keyframe_insert('focus_distance',frame=start+i)
    oc.data.dof.keyframe_insert('aperture_fstop',frame=start+i)
origin=obj('The graving plane',c=sky)
def track(f):
    points=[project(s,plane,p)for p in ((4.58,0,0),(0,0,0),(-4.58,0,0))]
    points.extend(project(s,origin,stamp(x,y)) for x,y in [(0,0),(1254,0),(0,1254),(1254,1254),(532,299),(909,791)])
    for p in [(-84,-36.17,8.89),(-99.5,-37.136,5.12),(-68.5,-37.136,5.12)]:points.append(project(s,origin,p))
    return ['A']+points
render(s,a,track)
