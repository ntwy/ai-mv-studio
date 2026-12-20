"""02 A uniform against the glass. Parameters measured relative to the hair volume.
Every hem vertex follows the phase of the supporting leg. Front and back pleats use
separate collision envelopes rather than sliding through a cylinder at the hip.
"""
from gait import *
def pleated(t):
    m=Mesh();v=[];faces=[];tones=[];c=center(t);u=phase(t)
    hips=[hinge(t,sg)for sg in (-1,1)]
    edge=[];ink=[]
    # Tucked box pleats. The recess has a short return, a back and a knife edge.
    folds=19;n=folds*6
    cuts=[(.0,'Recess'),(.066,'Skirt'),(.215,'Skirt'),(.37,'Skirt'),(.562,'Skirt'),(.764,'Skirt'),(.922,'Skirt'),
        (.934,'Recess'),(.947,'Kerchief'),(.961,'Kerchief'),(.968,'Ink line'),(.986,'Skirt'),(.997,'Recess'),(1.,'Ink line')]
    for ii,(q,mt)in enumerate(cuts):
        for k in range(n):
            h0=k%6;j=k//6
            g=(0,.113,.67,.761,.674,.786)[h0]
            az=TAU*(j+g)/folds
            a=az+.105+.113*cos(pi*u-.96*q)+.051*sin(3*az+u*pi)*q
            co=cos(a);si=sin(a)
            kb=smooth(co,-.407,.407)
            knee=mixv(hips[0][1],hips[1][1],kb)
            dy=(knee.y-c.y)*(.626*q)
            dz=.0105*cos(4*az+pi*u-.4)+.0125*sin(2*az-.73*pi*u)
            single=.0081*sin(u*pi-4.5*q+2*a)+.0116*sin(2*az+u*pi-.61)
            folded=(.002,.006,.008,.006,-.009,-.012)[h0]*(.58+.42*q)
            r=.104+.071*q+folded+q*q*single
            x=co*(.133+.078*q+q*single+folded)+.021*q*q
            y=si*(r+.017*q*max(0,si)+.012*q*q)+dy-.035*q*q
            # Make room for both legs where a lifted knee travels under a fold.
            for p0,k0,shoe in hips:
                d0=mixv(p0,k0,q*.74)-c
                dx=x-d0.x
                if abs(dx)<.079 and abs(si)>.25:
                    h1=(1-(dx/.079)**2)**.5*(.072+.005*q)
                    y=(max(y,d0.y+h1)if si>0 else min(y,d0.y-h1))
            z=.049-.372*q+q*q*(dz+.011*co*sin(pi*u-.42)+.019*abs(dy))+.0045*sin(az+u*pi)
            pos=c+V((x,y,z))
            v.append(pos)
            if ii==len(cuts)-1:edge.append(pos)
            if not ii:continue
            i=ii*n+k;b=ii*n+(k+1)%n
            faces.append((i,b,b-n,i-n))
            mm=cuts[ii-1][1]
            if mm=='Skirt' and h0 in (3,4):mm='Recess'
            if mm=='Skirt' and h0==0:mm='Gabardine'
            if mm=='Kerchief' and h0 in (3,4):mm='Bordeaux'
            tones.append(mm)
    m.push(v,faces,tones,False)
    m.face(edge,'Ink line')
    cord(m,edge+[edge[0]],.00148,'Ink line',5,1)
    for j in range(folds):
        line=[v[z*n+j*6+3]for z in range(2,8)]
        cord(m,line,.00098,'Ink line',4,.21,.34)
    return m
from seam import outfit,tails
def mount(c,a):
    costume();frames=frameRange(a)
    torso=col('01    Sailor collar',c);head0=col('02    Part and crown',c)
    train=col('03    Curl and lag',c);step0=col('04    Two feet, five contacts',c)
    temp=a.mode in ('Quick','Draft')
    if temp:
        def shoe(sg,c):
            k=loafer(sg).done('Layout heel',c=c);k.scale=(1,1,1.1046);return k
    else:
        from tread import shadeLast,shoe
        shadeLast()
    shoes=[shoe(sg,step0)for sg in (-1,1)]
    neck=head().done('She turns toward the postbox',c=head0)
    halo=nimbus().done('The last circle',c=head0)
    jacket0=outfit().done('The coat moves with the shoulders',c=torso)
    for t in range(-4,total+6):
        r=phase(t);ti=origin+t;p=center(t)
        for j,sg in enumerate((-1,1)):
            k,rx,rz=ankle(t,sg);pin(shoes[j],ti,k,(rx,0,rz))
        bow=-8.764-1.42*cos(TAU*r)+2.731*smooth(t,207,246)
        twist=3.92+4.791*cos(pi*r)+7.872*smooth(r,1.32,3.)-9.72*smooth(r,4.415,5.84)
        swing=2.373*sin(pi*r+.21)
        pin(jacket0,ti,p,(bow,swing,twist))
        offset=p+V((-.013*sin(pi*r+.36),.016,.0035*cos(pi*r*2-.34)))
        pin(neck,ti,offset,(bow-4.529+1.793*sin(TAU*r-.86),swing+.837,twist+3.091-5.777*cos(pi*r)+4.628*smooth(t,206,239)))
        pin(halo,ti,offset+V((-.015*sin(pi*r+.51),.177,.873+.0114*sin(.127*t))),
            (5.011+4.154*cos(t*.079),14.8+.238*sin(t*.118)+.54*swing,-8+10*sin(t*.088)))
    for j,sg in enumerate((-1,1)):
        shape('Wool knit   '+str(j+1),lambda t:stockings(t,sg),step0,frames)
    shape('Nineteen pleats, double return',pleated,torso,frames)
    shape('Crimson scarf',tails,torso,frames,par=jacket0)
    if temp:
        shape('Wind test',lambda t:hair(t-139,0),train,frames,par=neck)
    else:
        from silk import coiffure
        coiffure(train,frames,neck,jacket0)
    return jacket0,neck,halo,shoes
