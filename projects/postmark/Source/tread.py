"""A separate left and right penny loafer. All measurements are in metres.
A full last, a raised stitched apron, a split strap, welt, arched sole,
stacked heel, counter, foxing and herringbone tread. The shank and tread
share the IK contact profile in gait.py.
"""
from gait import *
from functools import lru_cache
def polished(name,basec,diffuse,rough,metal,coat):
    m=material(name,basec);nt=m.node_tree;ln=nt.links.new
    def new(tp,x,y):
        w=nt.nodes.new(tp);w.location=(x,y);return w
    g=new('ShaderNodeTexCoord',-1450,410)
    stretch=new('ShaderNodeVectorMath',-1230,80);stretch.operation='MULTIPLY'
    stretch.inputs[1].default_value=(3.41,1.886,8.821)
    ln(g.outputs['Object'],stretch.inputs[0])
    pat=new('ShaderNodeTexNoise',-1004,73)
    pat.inputs['Scale'].default_value=79.312;pat.inputs['Detail'].default_value=2.31
    pat.inputs['Roughness'].default_value=.573
    ln(stretch.outputs['Vector'],pat.inputs[0])
    cr=new('ShaderNodeMapRange',-700,267)
    cr.inputs['From Min'].default_value=.192;cr.inputs['From Max'].default_value=.832
    cr.inputs['To Min'].default_value=rough-.033;cr.inputs['To Max'].default_value=rough+.045
    ln(pat.outputs[0],cr.inputs[0])
    bump=new('ShaderNodeBump',-428,-13)
    bump.inputs['Strength'].default_value=.139;bump.inputs['Distance'].default_value=.000109
    ln(pat.outputs[0],bump.inputs['Height'])
    facing=new('ShaderNodeLayerWeight',-779,583);facing.inputs[0].default_value=.51
    tint=new('ShaderNodeValToRGB',-414,518);ramp=tint.color_ramp
    ramp.elements[0].color=rgb(diffuse);ramp.elements[1].color=rgb('261334')
    for u,col0 in [(.126,'1C0C39'),(.688,'44225B'),(.948,'78448D'),(.991,'33153D')]:
        e=ramp.elements.new(u);e.color=rgb(col0)
    ln(facing.outputs['Facing'],tint.inputs[0])
    sh=new('ShaderNodeBsdfPrincipled',60,306)
    sh.inputs['Base Color'].default_value=rgb(basec);sh.inputs['Metallic'].default_value=metal
    sh.inputs['IOR'].default_value=1.47;sh.inputs['Coat Weight'].default_value=coat
    sh.inputs['Coat Roughness'].default_value=max(.061,rough*.654)
    sh.inputs['Emission Strength'].default_value=.56 if coat>.2 else .22
    ln(tint.outputs[0],sh.inputs['Emission Color'])
    ln(cr.outputs[0],sh.inputs['Roughness']);ln(bump.outputs['Normal'],sh.inputs['Normal'])
    if coat>.2:ln(bump.outputs['Normal'],sh.inputs['Coat Normal'])
    return output(m,sh.outputs[0])
def shadeLast():
    polished('French polish','37223E','291642',.238,.33,.211)
    polished('Black cherry','2F2245','251344',.197,.32,.318)
    polished('Saddle','352546','351952',.214,.29,.382)
    polished('Piping','483552','3C1F56',.174,.34,.431)
    polished('Burnished rubber','271F38','220D3F',.308,.286,.061)
    polished('Goodyear','2A1946','26133E',.281,.479,.191)
    polished('Toe and heel','121022','190728',.389,.133,.038)
    alloy('Old rivets','DEA182','8F4D5F',.208,.745)
    alloy('Garnet eyelet','622238','97254B',.204,.422)
    litho('Cherry thread','412141','975877','F3ACC6','FFE7EE',.238,(-.69,.213,.68))
    paint('Inset cord','130923',.812)
    paint('A crease','1B0F2A',.685)
    paint('Counter stitch','A16C92',.703)
# The cross-sections form a narrower heel and a broad, slightly raised toe.
widths=[(-68,.4),(-66,14),(-61,26),(-52,34),(-38,38),(-21,40.9),(-5,41.6),
    (12,42.7),(38,44),(57,46),(81,48.5),(99,49.6),(120,49.1),
    (137,46.4),(149,43),(159,37.8),(166,31.3),(173,22.4),(177,14),(179,7),(180,.1)]
top=[(-68,43),(-66,84),(-61,100),(-54,110),(-37,112),(-8,110),(12,108),
     (30,106),(40,104),(48,104),(55,106),(61,102),(68,95),(76,87),(88,77),
     (100,69.7),(114,64.9),(128,62.4),(146,60.5),(158,58.9),(167,56.1),(173,52.4),(177,47.6),(180,38)]
edge=[(-68,31),(-59,30),(-6,29.7),(18,29.8),(48,28.5),(73,24.2),
      (103,21.83),(132,21.42),(148,22.14),(162,24.5),(172,27.6),(180,30.5)]
# Corner preserving Hermite interpolation.
@lru_cache(maxsize=3000)
def interp(k,v):
    l=[widths,top,edge][k]
    if v<=l[0][0]:return l[0][1]
    if v>=l[-1][0]:return l[-1][1]
    i=next(i for i in range(len(l)-1)if l[i+1][0]>=v)
    x,y=l[i];z,w=l[i+1];u=(v-x)/(z-x)
    def slope(i):
        a,b=l[max(0,i-1)];c,d=l[min(i+1,len(l)-1)]
        return (d-b)/(c-a)
    return mix(y,w,ss(u))+(z-x)*u*(1-u)*(slope(i)*(1-u)-slope(i+1)*u)
def last(s,y):
    return -.001*s*(3.764*ss((y-53)/109)+.997*sin(y*.029))
def atsole(s,y,x,z):
    return V((x*.001+last(s,y),y*.001,z*.001-h))
def profile(s,y,ang=0,b=0,drop=0):
    sa=sin(ang);ca=cos(ang)
    xp=math.copysign(abs(sa)**.745,sa)
    zp=math.copysign(abs(ca)**.531,ca)
    z0=interp(2,y)-2;z1=interp(1,y)-3.6*smooth(y,65,130);blend=.5*(1+zp)
    z=mix(z0,z1,blend)
    w=interp(0,y)*(1.01-.147*max(zp,0)**3)
    r=V((xp*w,0,z))
    normal=V((sa,0,ca))
    # Flexion lines across the arch and toe box.
    if 80<y<137:
        for k in range(3):
            ridge=y-96-k*9+xp*(7.5+1.91*k)+2.3*sin(4*xp-k)
            r-=normal*(1.06*math.exp(-(ridge/2.17)**2)*smooth(zp,.2,.8))
    r+=normal*b
    return atsole(s,y,r.x,r.z-drop)
def stitch(m,pts,mat='Cherry thread',rad0=.00037):
    for i in range(len(pts)-1):
        k,v=pts[i],pts[i+1];d=v-k
        m.cylinder(k+d*.101,k+d*.79,rad0,mat,5,cap=False,smooth=True)
def shell(m,rings,colors,cap=None,soft=True):
    n=len(rings[0]);v=[];ff=[];ms=[]
    for j,row in enumerate(rings):
        v+=row
        for k in range(n):
            if not j:continue
            i=j*n+k;r=j*n+(k+1)%n
            ff.append((i-n,r-n,r,i))
            ms.append(colors[j-1]if isinstance(colors,list)else colors)
    m.push(v,ff,ms,soft)
    if cap is not None:
        m.face(rings[0][::-1],cap);m.face(rings[-1],cap)
def plies(s,m,lo,hi,widthFn,trail):
    # Measure the cross section in the plane of the sole so the shank can rise.
    def loop(level,k):
        row=[]
        for sig in (1,-1):
            for q in range(71):
                u=(q/70 if sig==1 else 1-q/70)
                y=mix(lo,hi,.5-.5*cos(pi*u))
                w=widthFn(y)*(1.-.009*(q==0 or q==70))
                z=level(y) if callable(level)else level
                row.append(atsole(s,y,sig*max(.04,w+k*(1-.99*(q==0 or q==70))),z))
        return row
    shell(m,[loop(z,k) for z,k,col0 in trail],[q[2]for q in trail],trail[1][2])
def underside(s,m):
    bead=lambda y:interp(2,y)
    shoeW=lambda y:interp(0,y)
    outer=lambda y:bead(y)-8.13
    plies(s,m,-68,180,shoeW,[(outer,-1.2,'Toe and heel'),
       (lambda y:outer(y)+1.6,1.2,'Goodyear'),
       (lambda y:bead(y)-4.07,1.8,'Burnished rubber'),
       (lambda y:bead(y)-2.92,2.03,'Goodyear'),
       (lambda y:bead(y)-2.13,2.15,'A crease'),
       (lambda y:bead(y)-1.4,2.36,'Burnished rubber'),
       (lambda y:bead(y)-.7,2.03,'Goodyear'),
       (bead,.97,'Goodyear'),(lambda y:bead(y)+.32,.07,'Goodyear')])
    heelW=lambda y:shoeW(y)*.944*math.sqrt(max(.0001,1-smooth(y,21,32)**2))
    toeW=lambda y:shoeW(y)*.959*math.sqrt(max(.0001,1-(1-smooth(y,65.5,85))**2))
    rr=lambda y:sample(sole,y*.001)*1000
    for low,high,func in [(-66,32,heelW),(66,179.86,toeW)]:
        fq=lambda y:rr(y)+1.61
        end=lambda y:bead(y)-6.18
        tier=[(rr,-2.62,'Toe and heel'),(fq,-1.13,'Toe and heel'),(lambda y:rr(y)+3.11,-.32,'Goodyear'),
            (lambda y:rr(y)+4.55,.42,'Burnished rubber')]
        if low<0:
            tier+=[(lambda y:rr(y)+5.1,.38,'A crease'),(lambda y:rr(y)+5.78,.43,'Burnished rubber')]
            for j in range(4):
                tier+=[(lambda y,j=j:mix(rr(y)+6,end(y),.14+j*.212),.641+j*.153,'Goodyear'),
                       (lambda y,j=j:mix(rr(y)+6,end(y),.196+j*.212),.534+j*.153,'Toe and heel')]
        tier+=[(end,.619,'Toe and heel')]
        plies(s,m,low,high,func,tier)
        for y in range(int(low)+7,int(high)-10,6):
            w=func(y)-5
            if w<6:continue
            for sg in (-1,1):
                a=atsole(s,y,.584*sg,rr(y)+.277)
                b=atsole(s,y+3.54,w*sg,rr(y+3.54)+.268)
                m.bar(a,b,.00159,'Goodyear',.000997)
            for sg in (-1,1):
                if y%2==0:continue
                x=atsole(s,y,sg*(func(y)-.06),rr(y)+1.29)
                m.cylinder(x,x+Z*.002,.00045,'Toe and heel',5)
    for sg in (-1,1):
        line=[atsole(s,y,sg*(interp(0,y)+1.18),bead(y)+.22)for y in np.linspace(-65,178,65)]
        stitch(m,line,'Counter stitch',.00039)
        cord(m,[atsole(s,y,sg*(interp(0,y)+1.67),bead(y)-4.77)for y in np.linspace(-68,180,100)],.00054,'Inset cord',6,.91)
def upper(s,m):
    # The sculpted shell, the derby rim and the apron get separate highlight bands.
    ys=[90-10]+list(range(83,137,2))
    ys=sorted(set([-67.9,-67,-66,-65,-63,-61,-59,-56,-53,*range(-50,151,3),154,157,160,163,166,169,171,173,175,177,178,179,179.83]+ys))
    shell(m,[[profile(s,y,i*TAU/64)for i in range(64)]for y in ys],'Black cherry','French polish')
    # Collar at the ankle, subtler on the tongue side.
    def rolled(t):
        y=-.001+.054*sin(t)
        return V((.0397*cos(t),y,.011+.0039*sin(t)-.0076*math.sin(t)**2+.008*smooth(-sin(t),.23,.954)))
    ts=np.linspace(0,TAU,104)
    cord(m,[rolled(t)for t in ts],.00334,'French polish',9,1)
    for sg in (-1,1):
        p=[profile(s,y,sg*(1.19+.265*sin(y*.042)),.779)
           for y in np.linspace(-61,67,61)]
        cord(m,p,.00088,'Inset cord',5,1)
        p=[profile(s,y,sg*(1.14+.265*sin(y*.042)),1.149)for y in np.linspace(-61,65,33)]
        stitch(m,p,'Counter stitch',.00043)
        for u0,wd,color in [(.010,.00117,'Piping'),(.006,.00045,'Inset cord')]:
            line=[V((sg*u0,-.0652+.008*(i/22)**3,-.065+i*.003338))for i in range(23)]
            cord(m,line,wd,color,6,.766)
    # Raised apron seam that rounds the toe.
    def apron(t,wide,offset):
        y=67+101.51*sin(t)
        theta=wide*cos(t)/(.952-.137*sin(t)**8)
        return profile(s,y,theta,offset)
    for woff,up,r,co in [(1.03,.48,.00172,'Inset cord'),(1.01,1.047,.00133,'Piping'),(.937,1.15,.00048,'French polish')]:
        cord(m,[apron(t,woff,up)for t in np.linspace(0,pi,73)],r,co,7,1)
    stitch(m,[apron(t,.846,1.092)for t in np.linspace(0,pi,69)])
    def saddle(k,j):
        angle=k*(1.627-.058*j)
        y=72.55+16.56*j-9.41*abs(k)**1.811
        p=profile(s,y,angle,2.78+.476*cos(j*pi/2))
        p.z+=.0018*(1.-k*k)
        return p
    levels=[-1,-.923,-.712,-.49,-.191,-.139,.13,.207,.529,.811,.906,1.]
    n=58;vs=[];ff=[];mats=[]
    for j,a in enumerate(levels):
        for i in range(n+1):
            k=i*2/n-1
            p=saddle(k,a)
            inset=abs(k)<.23 and abs(a)<.21
            if inset:p.z-=.00154
            vs.append(p)
            if i>0 and j>0:
                ix=j*(n+1)+i;iz=ix-(n+1)
                ff.append((iz-1,iz,ix,ix-1))
                color='Saddle'
                if j in (1,11):color='Piping'
                if j==6 and abs(k-1/n)<.21:color='Inset cord'
                mats.append(color)
    m.push(vs,ff,mats,True)
    for i in (-1,1):
        cord(m,[saddle(k,i) for k in np.linspace(-1,1,55)],.00117,'Piping',7,1)
        stitch(m,[saddle(k,i*.79)+Z*.00052 for k in np.linspace(-.976,.976,36)],'Counter stitch',.000344)
    for side in (-1,1):
        p=saddle(.87*side,-.57)
        v=V((side,0,.33)).normalized()
        m.cylinder(p,p+v*.0025,.00248,'Old rivets',16,.0021)
        m.cylinder(p+v*.0023,p+v*.00279,.00133,'Garnet eyelet',12)
def shoe(sg,c):
    m=Mesh();underside(sg,m);upper(sg,m)
    return m.done(('Left'if sg<0 else'Right')+'    /    69 stitches, cherry leather',c=c)
