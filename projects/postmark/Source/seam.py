"""Sailor collar and mitts. Single swept sleeves from one shoulder into each cuff.
Twin piping follows the curved edge of the yoke. The red fabric is hinged under it.
"""
from gait import *
def materials():
    # Hard cusp on the rim, a soft worn sheen in the middle.
    for name,a,b,c,li,fac in [
        ('Gabardine','0F0A2A','211954','3B3184','EF4C92',.089),
        ('Gabardine seam','0B0927','131140','20194C','FD5497',.068),
        ('Window tint','150F37','231F5A','5046A4','FD85BE',.078),
        ('Marine blue','0D0A2B','201847','343274','E965A5',.073),
        ('Frost trim','4D3671','A783B2','E8C7E5','FFF1DD',.193),
        ('Crease','140D37','110E35','242067','BC4C9F',.051),
        ('Satin','380626','891038','C32657','FF608B',.135),
        ('Bordeaux','2B0827','5F0E3D','921650','FF7196',.094),
        ('Carnation','6C1231','B53A52','E14B77','FF95AA',.123)]:
        g=litho(name,a,b,c,li,fac,(-.763,-.276,.563),(.081,.37,.849))
        inkGlow(g,False)
    paint('Sumi binding','180B39')
    paint('Window stitch','7459A2',1.095)
    paint('Frosted rose','E44C91',1.018)
    paint('Violet cord','574795',.935)
def shoulder(m,sg):
    # Continuous curved sleeve. The normal rotates around one tangent as the elbow curls.
    nodes=[(0,.119,.006,.404),(1,.138,.008,.383),(2,.154,.013,.34),
        (3,.163,.013,.291),(4,.171,.022,.237),(5,.180,.03,.18),
        (6,.183,.04,.133),(7,.18,.062,.112),(8,.172,.099,.116),
        (9,.159,.132,.151),(10,.137,.166,.189),(11,.115,.19,.24),(12,.107,.206,.268)]
    profile=[(0,.013),(.4,.036),(.86,.049),(1.42,.055),(2.2,.0564),(3,.0568),(4.64,.055),(5.4,.054),
        (6,.0549),(6.89,.0541),(7.36,.053),(8.,.057),(9.,.052),(9.94,.0442),(10.42,.0491),
        (10.772,.044),(11.11,.0464),(11.881,.0427),(12,.039)]
    lines=[];markers=[];v=[];ff=[];tones=[];n=38
    uvals=sorted(set([*np.linspace(.0,12.,76),10.821,10.943,11.21,11.31,11.93]))
    for i,h in enumerate(uvals):
        p=motion(h,nodes)
        direction=(motion(h+.02,nodes)-motion(h-.02,nodes)).normalized()
        x=(X-X.dot(direction)*direction).normalized()
        y=direction.cross(x)
        c='Window tint'
        if 10.52<h:c='Marine blue'
        if 10.821<h<=10.943 or 11.21<h<=11.31:c='Frost trim'
        if h>11.93:c='Crease'
        radius=sample(profile,h)
        for j in range(n):
            a=TAU*j/n;w=sin(3.2*a-.473*h)
            fold=.00193*sin(13*a-.96*h)+.00113*sin(6*a+2*h)
            tight=0
            for idx,(z,delta,d)in enumerate([(3.611,.089,.37),(5.39,.195,.644),(5.93,.147,.53),(7.94,.241,.357),(8.59,.134,.631),(9.81,.102,.472)]):
                q=h-z-d*sin(a+z*.57)
                fold-=.00734*math.exp(-(q/delta)**2)
                fold+=.00243*math.exp(-((q+.146)/(delta+.15))**2)
                tight=max(tight,math.exp(-(q/(delta*.61))**2))
            w0=radius+fold*(1-smooth(h,10.38,10.959))+.0027*w
            loc=p+(x*cos(a)+y*sin(a))*w0;loc.x*=sg
            v.append(loc)
            if j==5:lines.append(loc)
            if j==2:markers.append(loc)
            if i:
                k=i*n+j;l=i*n+(j+1)%n
                poly=(k-n,l-n,l,k)
                ff.append(poly if sg==1 else poly[::-1])
                tones.append('Window tint'if tight>.72 and h<10.51 else c)
    m.push(v,ff,tones,True)
    m.face(v[-n:],'Sumi binding')
    cord(m,lines[9:62],.00124,'Sumi binding',6,.31,.44)
    cord(m,markers[14:40],.00079,'Window stitch'if sg<0 else'Violet cord',4,.091,.628)
    elbow=V((sg*.18,.057,.112))
    wrist=V((sg*.107,.206,.268));knuckle=wrist+V((-.005*sg,.016,.047))
    spindle(m,wrist,knuckle,.026,.031,'Skin',16)
    for k in range(4):
        a=knuckle+V((sg*(k-1.55)*.012,-.004,.011))
        b=a+V((-.009*sg,.007,.042-.00349*k))
        spindle(m,a,b,.0078,.0061,'Skin',n=10)
        spindle(m,b,b+V((-.008*sg,-.008,.009)),.0062,.00491,'Skin',n=10)
    spindle(m,knuckle,knuckle+V((-.038*sg,-.009,.028)),.013,.0074,'Skin',n=10)
    if sg<0:
        m.cylinder(wrist,wrist+V((.0023,.002,.0163)),.0296,'Frost trim',26)
        for i in range(8):orb(m,wrist+V((.0296*sin(i*.37),-.0292*cos(i*.37),.009)),.00181,'Sumi binding',.91,3,6)
def coatBody(m):
    silhouette=[(-.004,.136,.115),(.002,.137,.119),(.015,.14,.121),(.029,.138,.118),(.043,.142,.114),
      (.058,.143,.108),(.074,.139,.103),(.094,.13,.094),(.143,.116,.085),(.203,.122,.09),(.268,.132,.091),
      (.319,.144,.089),(.352,.147,.083),(.381,.142,.072),(.395,.126,.066),(.416,.093,.049),(.435,.057,.037)]
    v=[];ff=[];colors=[];n=84;H=83
    ridges=[(3,.00263,2.42,.4), (6,.00231,2.9,-.6), (9,.00174,.80,1.2)]
    for j in range(H):
        z=mix(-.004,.433,j/(H-1))
        width=sample([(v[0],v[1])for v in silhouette],z)
        dep=sample([(v[0],v[2])for v in silhouette],z)
        for i in range(n):
            theta=i*TAU/n
            # Pinching around the waistband feeds diagonal tension into the shoulder.
            waves=sum(amp*sin(freq*theta+off-8.71*z)for freq,amp,off,_ in ridges)
            waves+=.0011*sin(14*theta+3.1*z)+.0014*sin(19*theta-22*z)
            shadow=0.
            for k,b in enumerate([.038,.055,.083,.104,.121,.177,.236]):
                r=z-b-(.008+.007*k)*cos(2.78*theta-b*11)-.007*sin(theta*3.9+1.14*k)
                amount=math.exp(-(r/(.00469+.00064*k))**2)
                shadow=max(shadow,amount)
                waves-=.0069*amount
                waves+=.0039*math.exp(-((r+.0086)/.011)**2)
            height=z+.004*cos(theta*3.1-.44)+.0083*sin(theta+.4)
            pos=V(((width+waves)*cos(theta),.003+(dep+waves)*sin(theta),height))
            v.append(pos)
            if not j:continue
            a=j*n+i;b=j*n+(i+1)%n
            ff.append((a-n,b-n,b,a))
            mat='Gabardine'
            if z<.026:mat='Marine blue'
            if shadow>.858:mat='Gabardine'
            if j==1 or i in (3,39):mat='Crease'
            colors.append(mat)
    m.push(v,ff,colors,True)
    cord(m,v[:n]+[v[0]],.0025,'Sumi binding',6,1)
    for j in (2,6):
        cord(m,v[j*n:(j+1)*n]+[v[j*n]],.001,'Crease',6,1)
    ellipse(m,[((0,.019,.41),.052,.048),((0,.017,.506),.044,.042),((0,.012,.543),.052,.04)],'Skin',27)
    ellipse(m,[((0,.001,.398),.081,.069),((0,0,.424),.085,.064),((0,.01,.443),.083,.061)],'Bordeaux',40)
def cape(m):
    # The yoke tapers in toward the nape. Both mitred white stripes have real width.
    cross=[(-1.,'Sumi binding'),(-.989,'Gabardine'),(-.962,'Frost trim'),(-.93,'Gabardine'),(-.907,'Frost trim'),(-.879,'Gabardine')]
    cross+= [(v,'Gabardine')for v in np.linspace(-.858,.858,40)]
    cross+=[(.879,'Frost trim'),(.907,'Gabardine'),(.93,'Frost trim'),(.962,'Gabardine'),(.989,'Sumi binding'),(1.,'Sumi binding')]
    layers=[(.0,'Sumi binding'),(.0036,'Gabardine'),(.0075,'Frost trim'),(.012,'Marine blue'),(.0157,'Frost trim'),(.0198,'Marine blue')]
    layers +=[(h,'Marine blue')for h in np.linspace(.022,.226,28)]
    v=[];ff=[];colors=[];n=len(cross)
    for j,(h,mat)in enumerate(layers):
        for i,(k,side)in enumerate(cross):
            x=k*(.1413-.0612*smooth(h,.147,.232))
            z=.211+h+.0148*sin(k*1.44+.144)-.0182*k*k+.004*sin(k*6.77-4.91*h)
            y=-.113-.008*cos(6*k+.63)+.025*k*k+.051*smooth(h,.147,.223)+.004*cos(12*k-.86*h)
            v.append(V((x,y,z)))
            if i*j==0:continue
            a=j*n+i
            ff.append((a-n-1,a-n,a,a-1))
            c=layers[j-1][1]
            if abs(k)>=.854 and h>=.02*(1.-abs(k))/.121:c=cross[i-1][1]
            colors.append(c)
    m.push(v,ff,colors,True)
    cord(m,v[:n],.00197,'Sumi binding',6,.74)
    cord(m,[v[n*j]for j in range(len(layers))],.00158,'Window stitch',6,.74)
    # A letter held between the two palms.
    m.box((0,.219,.344),(.216,.004,.134),22,roll(-1.46,'Y'))
    for j in range(8):m.box(((j-3.5)*.026,.215,.407),(.013,.0016,.004),28 if j%2==0 else 26)
def outfit():
    materials()
    m=Mesh();coatBody(m);cape(m)
    for sg in (-1,1):shoulder(m,sg)
    return m
def tails(t):
    m=Mesh();n=43;k=phase(t)
    for sg in (-1,1):
        v=[];faces=[];mat=[];edge=[];low=[]
        for j in range(n):
            u=j/(n-1);tau=t*.113-5.061*u+.357*sg
            r=sin(u*6.62-t*.081+sg*.66)
            center0=V((.018*sg-.021+.179*u**1.27+.031*u*sin(tau)-.019*sg*u,
                -.089-.083*smooth(u,0,.45)-.055*u+.031*u*sin(tau*.617),
                .248-.159*u+.059*u*sin(tau)-.031*sg*u+.0091*sin(k*pi-u*4.11)))
            side=V((.047-.022*u,.028*sin(4*u+.113*t),.009+.019*u*r))
            for q,w in enumerate([-1,-.934,-.795,-.329,.264,.637,.921,1]):
                loc=center0+w*side+V((0,.009*w**2+.00274*cos(w*5.09),.038*(1-abs(w))*smooth(u,.854,1)))
                v.append(loc)
                if q==0:low.append(loc)
                if q==7:edge.append(loc)
                if q*j:
                    i=j*8+q;faces.append((i-9,i-8,i,i-1))
                    mat.append('Bordeaux' if q<3 or q==7 else 'Satin')
        m.push(v,faces,mat,True)
        cord(m,edge,.00103,'Carnation',4,.23)
        cord(m,low,.00108,'Sumi binding',4,.23)
    return m
