"""The red light breaks first. Reflective steel, a millimetre of meltwater,
two circular wave sources and a brief crown of droplets solved in scene space.
Motion uses the retimed walk. The back wall is 5.475 m from the origin.
"""
from gait import *
import vestibule as car
def slick():
    m=material('Black lacquer    /    ice water','201346')
    nt=m.node_tree;ln=nt.links.new
    def at(tp,x,y):
        n=nt.nodes.new('ShaderNode'+tp);n.location=x,y;return n
    eye=at('NewGeometry',-1868,360)
    def noise(sc,zoom,y):
        v=at('VectorMath',-1657,y);v.operation='MULTIPLY'
        v.inputs[1].default_value=sc;ln(eye.outputs['Position'],v.inputs[0])
        ns=at('TexNoise',-1431,y)
        ns.inputs['Scale'].default_value=zoom;ns.inputs['Detail'].default_value=3.63
        ns.inputs['Roughness'].default_value=.627
        ln(v.outputs[0],ns.inputs[0])
        return ns.outputs[0]
    def ramp(src,x,y,values):
        cr=at('ValToRGB',x,y);r=cr.color_ramp
        r.elements.remove(r.elements[1]);r.elements[0].position=values[0][0];r.elements[0].color=rgb(values[0][1])
        for v,c in values[1:]:r.elements.new(v).color=rgb(c)
        ln(src,cr.inputs[0]);return cr.outputs[0]
    def op(fac,typ,v1,v2,x,y):
        n=at('MixRGB',x,y);n.inputs[0].default_value=fac;n.blend_type=typ
        for inp,c in enumerate([v1,v2],1):
            if type(c)==str:n.inputs[inp].default_value=rgb(c)
            else:ln(c,n.inputs[inp])
        return n.outputs[0]
    main=noise((10,13,7),.786,1064)
    streaks=noise((11.41,118.24,1.),1.549,675)
    cross=noise((414.7,28.91,.81),1.71,284)
    salt=noise((492,434,88),1.63,-177)
    tiny=ramp(salt,-1010,-439,[(.592,'110926'),(.693,'433976'),(.745,'9388CB'),(.804,'ECA9ED')])
    a0=ramp(main,-1100,1064,[(.24,'161232'),(.53,'281852'),(.738,'312268')])
    a1=ramp(streaks,-1100,713,[(.469,'0E052C'),(.572,'291E5A'),(.711,'714681'),(.856,'F391FA')])
    a2=ramp(cross,-1090,365,[(.563,'000000'),(.675,'253381'),(.84,'B459C5')])
    scratches=op(.39,'ADD',a1,a2,-662,667)
    emission=op(.526,'ADD',op(.592,'ADD',a0,scratches,-407,917),tiny,-195,876)
    # Light runs along the steepest part of the moving wave.
    n0=at('VectorMath',-1231,-704);n0.operation='DOT_PRODUCT'
    ln(eye.outputs['Normal'],n0.inputs[0]);n0.inputs[1].default_value=(0,0,1)
    waves=ramp(n0.outputs['Value'],-942,-707,[(.878,'FCAACF'),(.971,'8B62CF'),(.999,'050014')])
    emission=op(.815,'ADD',emission,waves,51,663)
    rough=at('MapRange',-409,316);rough.inputs['From Min'].default_value=.191;rough.inputs['From Max'].default_value=.81
    rough.inputs['To Min'].default_value=.0487;rough.inputs['To Max'].default_value=.189
    ln(streaks,rough.inputs[0])
    high=at('Bump',-353,-94)
    high.inputs['Strength'].default_value=.266;high.inputs['Distance'].default_value=.000829;ln(streaks,high.inputs['Height'])
    fine=at('Bump',-72,-177)
    fine.inputs['Strength'].default_value=.253;fine.inputs['Distance'].default_value=.000128
    ln(salt,fine.inputs['Height']);ln(high.outputs['Normal'],fine.inputs['Normal'])
    k=at('BsdfPrincipled',329,491)
    k.inputs['Base Color'].default_value=rgb('5A4577');k.inputs['Metallic'].default_value=.816
    k.inputs['Coat Weight'].default_value=.39;k.inputs['Coat IOR'].default_value=1.333
    k.inputs['Emission Strength'].default_value=.587
    ln(rough.outputs[0],k.inputs['Roughness']);ln(rough.outputs[0],k.inputs['Coat Roughness'])
    ln(fine.outputs['Normal'],k.inputs['Normal']);ln(high.outputs['Normal'],k.inputs['Coat Normal'])
    ln(emission,k.inputs['Emission Color'])
    return output(m,k.outputs[0])
def ripples(c,a):
    shade=slick()
    # An adaptive wake grid. Only the wet patch cut by the first sole needs
    # millimetre spacing. The rest is one continuous surface to the bulkhead.
    center0=step(1)
    n=224 if a.mode not in ('Quick','Skin')else 146
    x=np.r_[-1.657,center0.x+np.linspace(-.5,.5,n),1.657]
    y=np.r_[-7.202,center0.y+np.linspace(-.555,.631,n),5.512]
    px,py=np.meshgrid(x,y)
    vx=px-center0.x;vy=py-center0.y
    a0=np.arctan2(vy+.061,vx)
    d0=np.hypot(vx,vy+.059)*(1+.009*np.sin(8*a0)+.006*np.sin(19*a0))
    d1=np.hypot(vx+.011,vy-.116)
    rough=np.sin(63*vx+9*vy)*np.sin(157*vy-16*vx)*.000064
    amp=np.clip((np.hypot(vx,.67*vy)-.027)*62,0,1)*np.clip((.505-np.hypot(vx,vy*.88))*9,0,1)
    phase0=phase(51)
    def wave(d,w,t,depth=1):
        dt=t-w
        radius=np.power(max(0.,dt),.823)*.631
        off=d-radius-.034
        env=np.exp(-((off+.019)/.069)**2)*.996*np.clip(dt/.027,0,1)*math.exp(-2.382*max(0,dt))
        return depth*.00187*env*(np.sin(off*179-.76)+.48*np.sin(off*246+1.581))
    def verts(t):
        # Source one belongs to the heel. Source two starts on the front tread.
        time=.462*(phase(t)-phase0)
        dz=wave(d0,.0,time)+wave(d1,.046,time,.869)
        z=.000666+amp*(rough+dz)
        return np.stack((px,py,z),axis=-1).reshape((-1,3)).astype(np.float32)
    f=[];w=n+2
    for j in range(w-1):
        for i in range(w-1):
            k=j*w+i;f.append((k,k+1,k+w+1,k+w))
    m=Mesh();m.push(verts(26),f,shade,True)
    obj0=m.done('Contact waves  /  0.66 millimetres',c=c)
    times=list(range(48,166,2))+[172,186,216]
    ks=obj0.shape_key_add(name='Quiet',from_mix=False)
    keys=obj0.data.shape_keys;keys.use_relative=False
    keys.eval_time=0;keys.keyframe_insert('eval_time',frame=origin+45)
    for t in times:
        k=obj0.shape_key_add(name='Footfall %d'%(t-51),from_mix=False)
        k.data.foreach_set('co',verts(t).ravel())
        k.interpolation='KEY_LINEAR'
        keys.eval_time=k.frame;keys.keyframe_insert('eval_time',frame=origin+t)
    return obj0
def shadows(c):
    shade=car.soleBlack()
    for sg in (-1,1):
        for i,y in enumerate((-.018,.106)):
            m=Mesh()
            m.face([(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],shade)
            o=m.done('Contact umbra  /  '+str(sg)+'  '+str(i),c=c)
            o.visible_glossy=False;o.visible_shadow=False
            for t in range(-4,total+6):
                p,r,z=ankle(t,sg)
                low=p+roll(z,'Z')@roll(r,'X')@V((0,y,-h))
                spread=.047*smooth(low.z,.006,.103)
                lift=1-smooth(low.z,.012,.139)
                sc=max(.0001,lift)
                pin(o,origin+t,(low.x,low.y,.001482),r=(0,0,z),
                    scale=((.092+spread)*sc,(.094+.021*i+spread)*sc,1))
def sparkleDrops(c):
    glass=material('Capillary   /    silver edge','CDCAFF')
    nt=glass.node_tree
    n=nt.nodes.new('ShaderNodeBsdfGlass')
    n.inputs['Color'].default_value=rgb('F2E7FF');n.inputs['Roughness'].default_value=.017;n.inputs['IOR'].default_value=1.333
    n.location=(-210,164)
    output(glass,n.outputs[0])
    rng=random.Random(68713)
    for wave,idx,sg,start in [(34,1,-1,51),(39,1,-1,64),(17,2,1,139),(12,3,-1,162),(14,4,1,190),(12,5,-1,224)]:
        p=step(idx)
        at0=p+V((-.011 if start==64 else .001,-.039 if start!=64 else .113,.0016))
        for j in range(wave):
            a=rng.uniform(0,TAU)
            r=radial(a)
            spot=at0+r*rng.uniform(.041,.058)
            radius=rng.uniform(.000573,.00292)
            if j<4:radius+=.00134
            speed=rng.uniform(.21,.94)
            vz=rng.uniform(.193,.894)
            src=Mesh()
            # Two specks give the droplets an inked highlight away from the light.
            orb(src,(0.,0.,0.),1,glass,1.08,7,10)
            orb(src,(-.69,-.312,.562),.238,7 if j%3 else 5,.89,3,5)
            o=src.done('Condensation   /   %d.%02d'%(idx,j),c=c)
            o.visible_shadow=False
            offset=rng.uniform(0,.014);oi=phase(start)
            for t in range(start-2,min(total+1,start+91),2 if start<90 else 1):
                dt=.462*(phase(t)-oi)-offset
                d=dt*vz-4.903*dt*dt
                scale=radius*(.001 if d<0 else .871+.284*ss(dt/.037))
                if dt<0:d=-.009
                pos=spot+speed*r*max(0,dt)+Z*d
                pin(o,t+origin,pos,(12+dt*428,a*22.74,0),(scale,scale,scale*(1.026+1.871*(1-ss(dt/.032)))))
                if d<-.01 and dt>0:break
def lights(c):
    lamp=sun('Reflected lacquer key',(-.242,-.336,.569),(.166,-.748,.058),'FF91CC',2.85,size=.489)
    lamp.data.shape='RECTANGLE';lamp.data.size_y=.061
    lamp=sun('Rose through the seat',(.629,-.552,.343),(.22,-.677,.092),'FF59A2',3.891,size=.364)
    lamp.data.shape='RECTANGLE';lamp.data.size_y=.047
    lamp=sun('Fluorescent slot',(-.134,-1.321,.397),(.228,-.592,.079),'829FFF',3.67,size=.251)
    lamp.data.shape='RECTANGLE';lamp.data.size_y=.036
    sun('Shoe rim',(-.433,-.658,.122),(.12,-.658,.096),'D43597',.822,size=.209)
    glass=paint('Signal wash','F80D55',2.988)
    light=paint('At the signal','FF715C',5.641)
    white=paint('Core','FFE3BB',7.05)
    violet=paint('Night dwell','A89CFF',2.091)
    card=Mesh()
    target=V((1.013,-1.218,.203))
    # Reflected lights are outside the camera, arranged in the mirror direction.
    angle=roll(-.0,'Z')
    for j,(z,r,cl)in enumerate([(.0,.091,glass),(-.001,.056,light),(-.002,.018,white)]):
        card.cylinder(target+X*(z-.0002),target+X*z,r,cl,72)
    for r,mt in [(.123,glass),(.133,light),(.166,glass)]:
        card.ring(target,Y,Z,r,r+.004,mt,77)
    for i in range(8):
        card.box((.991,-.675+i*.076,.217+.099*sin(i*.56)),(.003,.038,.288),violet)
        card.box((.963,-2.271+i*.099,.186),(.003,.072,.244),glass if i%2==1 else light)
    car0=card.done('Window imprinter   /    red signal',c=c)
    car0.visible_camera=False;car0.visible_shadow=False
    reflection=[paint('Fugitive   '+str(i),c0,w) for i,(c0,w) in enumerate([('E7325A',.445),('FF8359',.426),('8164FF',.795)])]
    for sg in [-1,1]:
        q=Mesh()
        for i in range(-2,7):
            y=-1.128+i*.658
            for j in range(3):
                q.box((sg*.847,y+.036*j,.365),(.023,.041,.613),reflection[j])
        o=q.done('Vertical fluorescent tubes',c=c);o.visible_camera=False;o.visible_shadow=False
def iceFloor(c,s,a):
    gl=col('A    Surface tension',c)
    ripples(gl,a);shadows(gl);sparkleDrops(gl);lights(gl)
    m=Mesh()
    for j in range(16):
        at=car.back-.8278*j
        if abs(at+.75)>.53:
            m.box((0,at,.000831),(3.25,.00186,.00012),'Floor seam')
        for sg in (-1,1):
            m.box((1.025*sg,at-.402,.001),(.014,.792,.00043),'Strip metal')
            for i in range(5):m.box((1.025*sg,at-.067-.135*i,.00146),(.011,.018,.00026),'Perforation')
    for y in [-2.682,.515,2.682,4.417]:
        for sg in [-1,1]:
            m.box((.269*sg,y,.00077),(.005,.414,.00036),'Floor seam')
            m.box((0,y+.204*sg,.00083),(.544,.005,.00036),'Floor seam')
            for d in [-1,1]:
                m.cylinder((sg*.237,y+d*.175,.00078),(sg*.237,y+d*.175,.00177),.0081,'Polished rail',18)
                m.box((.237*sg,y+d*.175,.00172),(.009,.0017,.000413),'Floor seam',roll(sg*d*37.3,'Z'))
    m.done('Seven plates of tin',c=c)
