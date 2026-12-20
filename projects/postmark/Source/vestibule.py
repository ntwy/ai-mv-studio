"""02 | Winter carriage. Independent material for each surface of the car.
Radiance from the shoes is reflected by the steel floor in the same render.
"""
from printshop import *
from passenger import first,last,beats,pelvis,timeIndex
from mill import motion
back=5.475
sill=1.641
ceiling=2.486
def surfaces():
    alloy('Polished rail','A3A4D0','291D59',.163,.39)
    alloy('Strap hinge','514875','3A1760',.21,.34)
    litho('Fabric seam','0B0C2C','341637','701B60','DD6495',.148)
    litho('Cooling grille','131134','3E3D79','75618E','B193BC',.19)
    litho('Wrist strap','06051A','241643','38396B','918EEE',.149,(-.55,-.19,.78))
    litho('Strip metal','161332','292863','574E9D','F687CA',.238)
    paint('Shadow in the aisle','110D34')
    paint('Floor seam','252451',.74)
    paint('Perforation','71689E',.882)
    paint('Blue glass','357CD0',.82)
    paint('Ceiling aluminum','343465',.965)
    paint('Brass bevel','724575',.886)
    paint('Reading lamp','89BEFB',1.81)
    paint('White filaments','BFFAFF',2.89)
    paint('Emergency','BB4163',1.7)
    paint('Balance','3C3384',.716)
def chromium():
    m=material('Wax | reflected night','1B1350');nt=m.node_tree;link=nt.links.new
    def graph(tp,x,y):
        n=nt.nodes.new(tp);n.location=(x,y);return n
    q=graph('ShaderNodeBsdfPrincipled',140,0)
    q.inputs['Metallic'].default_value=.91
    q.inputs['Roughness'].default_value=.104
    q.inputs['Base Color'].default_value=rgb('886AB4')
    uv=graph('ShaderNodeTexCoord',-1150,0)
    warp=graph('ShaderNodeVectorMath',-944,64);warp.operation='MULTIPLY'
    warp.inputs[1].default_value=(10.3,41,.77)
    link(uv.outputs['Object'],warp.inputs[0])
    level=graph('ShaderNodeTexNoise',-704,100)
    level.inputs['Scale'].default_value=1.22
    level.inputs['Roughness'].default_value=.621
    level.inputs['Detail'].default_value=3.41
    link(warp.outputs[0],level.inputs[0])
    br=graph('ShaderNodeMapRange',-291,46)
    br.inputs['From Min'].default_value=.16;br.inputs['From Max'].default_value=.9
    br.inputs['To Min'].default_value=.054;br.inputs['To Max'].default_value=.166
    link(level.outputs[0],br.inputs[0]);link(br.outputs[0],q.inputs['Roughness'])
    bump=graph('ShaderNodeBump',-136,-212)
    bump.inputs['Strength'].default_value=.114;bump.inputs['Distance'].default_value=.00091
    link(level.outputs[0],bump.inputs['Height']);link(bump.outputs['Normal'],q.inputs['Normal'])
    mix0=graph('ShaderNodeMixRGB',-409,281)
    mix0.inputs[1].default_value=rgb('151137');mix0.inputs[2].default_value=rgb('443178')
    link(level.outputs[0],mix0.inputs[0]);link(mix0.outputs[0],q.inputs['Emission Color'])
    q.inputs['Emission Strength'].default_value=.644
    return output(m,q.outputs[0])
def soleBlack():
    # Transparent, soft contact occlusion, positioned by the actual heel and ankle.
    m=material('Violet shadow','0F103B');nt=m.node_tree;link=nt.links.new
    def graph(tp,x,y):
        n=nt.nodes.new(tp);n.location=(x,y);return n
    uv=graph('ShaderNodeTexCoord',-941,0)
    dist=graph('ShaderNodeVectorMath',-733,0);dist.operation='DISTANCE'
    plane=graph('ShaderNodeVectorMath',-956,-232);plane.operation='MULTIPLY'
    plane.inputs[1].default_value=(1,1,0)
    link(uv.outputs['Generated'],plane.inputs[0])
    link(plane.outputs['Vector'],dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,0)
    op=graph('ShaderNodeMapRange',-420,-97)
    op.inputs['From Min'].default_value=.043;op.inputs['From Max'].default_value=.497
    op.inputs['To Min'].default_value=.69;op.inputs['To Max'].default_value=0
    op.interpolation_type='SMOOTHERSTEP'
    link(dist.outputs['Value'],op.inputs[0])
    tr=graph('ShaderNodeBsdfTransparent',-205,115)
    ink=graph('ShaderNodeEmission',-192,-177);ink.inputs[0].default_value=rgb('060423')
    both=graph('ShaderNodeMixShader',158,49)
    link(op.outputs[0],both.inputs[0]);link(tr.outputs[0],both.inputs[1]);link(ink.outputs[0],both.inputs[2])
    return output(m,both.outputs[0])
def buildFloor(c):
    from passenger import heel
    m=Mesh()
    m.box((0,-.86,-.029),(3.329,12.77,.058),chromium())
    for j in range(16):
        at=back-.828*j
        m.box((0,at,.00012),(3.3,.002,.00018),'Floor seam')
        for sg in (-1,1):
            x=sg*1.025
            m.box((x,at-.402,.0003),(.023,.798,.00023),'Strip metal')
            for k in range(6):
                m.box((x-.005,at-.067-.135*k,.0005),(.012,.021,.00036),'Perforation')
    for y in [-2.746,-.399,2.682,4.36]:
        for sg in [-1,1]:
            m.box((.258*sg,y,.00046),(.009,.421,.00048),'Floor seam')
            m.box((0,y+.204*sg,.00047),(.516,.007,.00048),'Floor seam')
            for d in [-1,1]:m.cylinder((sg*.22,y+d*.174,.0005),(sg*.22,y+d*.174,.001),.0097,'Polished rail',8)
    m.done('Linoleum and the four hatches',c=c)
    shad=soleBlack()
    for sg in (-1,1):
        m=Mesh()
        m.face([(-.175,-.236,0),(.175,-.236,0),(.175,.236,0),(-.175,.236,0)],shad)
        dot=m.done('Contact | '+str(sg),c=c)
        dot.visible_glossy=False
        for f in range(first-1,last+1):
            ank,ang=heel(f-first,sg);k=smooth(ank.z,.113,.245)
            pin(dot,f,(ank.x,ank.y+.038+.087*smooth(-ang,1,27),.0025),scale=(1+.45*k,1+.39*k,1))
def roof(c):
    m=Mesh()
    m.box((0,-.86,ceiling+.061),(3.37,12.831,.12),'Ceiling aluminum')
    for sg in (-1,1):
        for dx in [.131,.356,.437,.641,.704,.873,1.125,1.319,1.65]:
            m.box((sg*dx,-.86,ceiling-.002),(.019,12.83,.026),'Strip metal' if dx>.5 else 20)
            m.box((sg*(dx+.012),-.86,ceiling-.016),(.003,12.83,.003),'Brass bevel')
    bulbs=[]
    for ind in range(17):
        y=back-.43-.75*ind
        m.box((0,y+.34,ceiling-.005),(3.307,.017,.037),'Cooling grille')
        if ind%3==0:
            m.cylinder((0,y,2.490),(0,y,2.432),.135,'Polished rail',40,.103,cap=1)
            for j in range(4):
                m.ring((0,y,2.431),X,Y,.0231*j+.012,.0231*j+.019,'Cooling grille',32)
            for j in range(9):
                m.box((0,y,2.429),(.205,.003,.005),1,roll(j*20,'Z'))
        else:
            m.box((0,y,ceiling-.012),(.218,.553,.052),'Strip metal')
            m.box((0,y,ceiling-.041),(.209,.542,.004),'Shadow in the aisle')
            for j in range(24):
                m.box((0,y+(j-11.5)*.022,ceiling-.045),(.211,.004,.01),'Ceiling aluminum')
        for sg in (-1,1):
            x=sg*.522
            if ind%2==0:
                m.box((x,y,2.441),(.192,.682,.089),'Strip metal')
                m.box((x,y,2.393),(.177,.666,.018),'Blue glass')
                m.box((x,y,2.381),(.148,.614,.015),'Reading lamp')
                for j in (-1,0,1):
                    m.cylinder((x+j*.043,y-.286,2.369),(x+j*.043,y+.286,2.369),.013,'White filaments',10)
                for j in range(-6,7):m.box((x,y+j*.051,2.359),(.157,.004,.011),'Blue glass')
                bulbs.append((x,y,2.351))
            m.box((sg*.994,y,ceiling-.011),(.212,.693,.039),1)
            for j in range(24):
                m.box((sg*.994,y+(j-11.5)*.028,ceiling-.031),(.219,.006,.009),'Cooling grille')
    m.done('Six pairs of winter lamps',c=c)
    return bulbs

def wall(c):
    up=lithoprint('Papered iron','P150_Bulkhead.png',.825)
    def uv(x,y,d):return V(((x-724)*.00229,back-d,(1086-y)*.00229))
    def plane(n,x1,y1,x2,y2,b,t=None):
        xy=[(x1,y2),(x2,y2),(x2,y1),(x1,y1)]
        verts=[uv(x,y,b if i<2 or t==None else t)for i,(x,y)in enumerate(xy)]
        return obj(n,printedBackdrop(n,1448,1086,up,verts,[(x,1086-y)for x,y in xy]),None,c)
    plane('Rear bulkhead',0,0,1448,1086,0.)
    m=Mesh()
    def block(n,x1,y1,x2,y2,d,e,mat):
        a,b=uv(x1,y1,d),uv(x2,y2,d)
        m.box(.5*(a+b)+Y*e*.5,(b.x-a.x,e,a.z-b.z),mat)
        plane(n,x1,y1,x2,y2,d+.0008)
    block('The last door',509,44,936,1085,.018,.019,1)
    block('Cowl',133,347,447,679,.081,.085,25)
    block('Latch / incised edge',190,516,394,551,.094,.018,33)
    plane('Light falling on brass',178,472,400,516,.157,.08)
    m.box(uv(291,516,.122),(.498,.07,.011),33)
    m.cylinder(uv(545,588,.02),uv(545,588,.086),.024,'Polished rail',14)
    m.cylinder(uv(545,588,.087),uv(628,588,.087),.014,'Polished rail',14)
    m.done('Postal hardware',c=c)
    return uv(267,506,.159)
def poles(c):
    m=Mesh()
    for sg in (-1,1):
        # These share the width of the animated passenger grips in 08.
        for x,z,r in [(1.041,2.16,.016),(1.487,2.143,.023),(1.392,2.18,.009),(1.304,2.19,.009),(1.251,2.192,.019)]:
            m.cylinder((sg*x,-7,z),(sg*x,back,z),r,'Polished rail',14,smooth=True)
        for i in range(12):
            y=back-.65-i*1.062
            m.cylinder((sg*1.04,y,1.994),(sg*1.04,y,ceiling),.012,'Polished rail',14)
            m.cylinder((sg*1.04,y,2.146),(sg*1.634,y,2.146),.014,'Polished rail',14)
            for x in [1.041,1.48]:
                m.cylinder((sg*x,y-.024,2.151),(sg*x,y+.024,2.151),.03,30,14)
        for i in range(5):
            y=back-(i+.68)*2.122
            x=(1.222 if i==0 else 1.067)*sg
            m.cylinder((x,y,.006),(x,y,1.83),.018,'Polished rail',16,smooth=True)
            m.cylinder((x,y,1.83),(1.212*sg,y,2.061),.019,'Polished rail',16,smooth=True)
            m.cylinder((1.212*sg,y,2.061),(1.634*sg,y,2.061),.019,'Polished rail',12)
            m.cylinder((x,y,.883),(1.647*sg,y,.883),.016,'Polished rail',14)
            for z in (.008,.754,.872,1.795):
                m.cylinder((x,y,z),(x,y,z+.041),.026,31,12)
                m.cylinder((x,y,z+.034),(x,y,z+.038),.028,30,10)
        for k in range(36):
            y=back-.305-.336*k
            r=obj('Grip '+str(sg)+'    /    '+str(k+1),c=c)
            xx=sg*1.036
            put(r,(xx,y,2.162))
            e=Mesh();e.cylinder((0,-.024,0),(0,.024,0),.026,27,12)
            e.box((0,0,-.089),(.009,.033,.159),'Wrist strap')
            e.box((0,0,-.169),(.027,.047,.039),'Strap hinge')
            e.cylinder((-.018,0,-.169),(.018,0,-.169),.008,30,12)
            for j in (-1,1):
                e.cylinder((0,0,-.166),(j*.068,0,-.275),.01,'Wrist strap',12,smooth=True)
                e.cylinder((0,0,-.168),(j*.068,0,-.277),.007,20,10)
                orb(e,(j*.068,0,-.275),.012,27,steps=5)
            e.cylinder((-.068,0,-.275),(.068,0,-.275),.012,'Wrist strap',12,smooth=True)
            e.done('The hanging triangle',r,c)
            for t in range(-3,110,4):
                shake=-7.68*sin(t*.09-.145*k)-7.91*math.exp(-max(0,t-42)*.035)*sin((t-31)*.102+.07*k)
                pin(r,t+first,r=(1.77*sin(t*.076-.1*k),shake,3.769*sin(t*.051+.081*k)))
    m.done('Two rows of silver poles',c=c)

def dolly(f,_):
    t=f-first
    p=motion(t,[(-9,-.174,-2.189,.397),(0,-.071,-2.327,.448),
        (15,-.014,-2.108,.604),(30,.39,-1.776,.894),
        (49,.668,-1.524,1.372),(62,.461,-1.458,1.568),
        (82,-.498,-1.387,1.171),(93,-.729,-.649,1.295),
        (100,-.886,.576,1.427),(104,-.924,1.683,1.487),(111,-.946,3.089,1.414)])
    target=motion(t,[(-9,-.131,-.67,.295),(0,-.068,-.542,.403),
          (17,-.085,.04,.823),(28,-.145,.371,.943),
          (51,-.304,1.329,.921),(66,-.534,1.637,.984),
          (86,-.693,2.412,1.01),(93,-.911,3.4,1.121),
          (103,-1.019,5.23,1.3),(112,-1.08,5.35,1.224)])
    bank=motion(t,[(-5,-7,0,0),(8,-3,0,0),(27,1.39,0,0),(47,4.61,0,0),(73,-.91,0,0),(91,-2.831,0,0),(104,3.37,0,0),(113,6,0,0)])[0]
    lens=sample([(0,31),(15,21.76),(29,21.31),(52,22.92),(65,24.2),(85,26),(94,32),(104,43)],t)
    return p,target,bank,lens

def live(s,hero,c):
    surfaces()
    buildFloor(c)
    stripLight(c)
    hinges=wall(c)
    poles(c)
    lights=roof(c)
    if (ROOT/'Art'/'P149_Compartment.png').is_file():bench(c)
    cam=camera('A | In the aisle',first,last,dolly,1)
    dof=cam.data.dof;dof.use_dof=True;dof.aperture_blades=7
    for f in range(first-2,last+2,2):
        p,t,b,z=dolly(f,0)
        w=smooth(f,first+85,first+101)
        dof.focus_distance=mix((pelvis(f-first)-p).length-.117,(p-hinges).length,w)
        dof.aperture_fstop=2.936+.652*sin(.036*(f-first))-1.257*w
        dof.keyframe_insert('focus_distance',frame=f)
        dof.keyframe_insert('aperture_fstop',frame=f)
    for t0 in [0,23,51,85]:mark(first+t0,'Footfall   /   '+str(1+[0,23,51,85].index(t0)))
    mark(first+96,'Destination')
    origin=obj('The running line',c=c)
    def track(f):
        return ['A',project(s,hero[2]),project(s,origin,hinges),project(s,hero[3][0]),project(s,hero[3][1])]+[project(s,origin,k)for k in lights[:10]]
    return track

def bench(c):
    painted=lithoprint('Winter    /    from the window seat','P149_Compartment.png',.831)
    m=Mesh()
    for sg in [-1,1]:
        # Follow the upholstery in section. A bent return around the seat edge
        # carries the same weave through every viewing angle.
        rows=[(0,1.645,2.497),(142,1.643,2.035),(183,1.624,1.952),
          (194,1.64,1.926),(503,1.64,1.057),(538,1.625,.969),(547,1.56,.964),
          (578,1.537,.951),(690,1.464,.599),(734,1.429,.51),
          (736,1.399,.478),(743,1.126,.485),(752,1.089,.474),
          (762,1.072,.455),(785,1.057,.402),(820,1.058,.345),
          (838,1.084,.308),(842,1.121,.298),(940.7,1.122,0)]
        for section in range(3):
            y=back-4.246*section
            for j,(v0,p,h) in enumerate(rows[:-1]):
                v1,q,z=rows[j+1];y0=y-4.248
                verts=[(q*sg,y0,z),(q*sg,y,z),(p*sg,y,h),(p*sg,y0,h)]
                coord=[(0,941-v1),(1672,941-v1),(1672,941-v0),(0,941-v0)]
                if sg<0:coord=[(1672-u,v)for u,v in coord]
                label=['L','R'][int(sg>0)]+' %d | fabric %02d'%(section,j)
                obj(label,printedBackdrop(label,1672,941,painted,verts,coord),c=c)
            for jj in range(3):
                yc=y-.706-1.415*jj
                m.box((sg*1.611,yc+.69,1.519),(.038,.011,1.071),'Strip metal')
                m.box((sg*1.61,yc+.691,1.999),(.035,.075,.032),'Strip metal')
                m.box((sg*1.541,yc,2.102),(.07,.031,.026),'Polished rail')
            m.cylinder((sg*1.614,y,.986),(sg*1.614,y0,.986),.011,'Polished rail',12)
            m.cylinder((sg*1.625,y,2.199),(sg*1.625,y0,2.199),.015,'Strip metal',12)
            for i in range(9):
                u=y-.47*i
                # Piping and seams.
                for lo,hi in [(7,8),(8,9),(10,11),(12,13),(13,14),(14,15),(15,16)]:
                    m.cylinder((sg*rows[lo][1],u,rows[lo][2]),(sg*rows[hi][1],u,rows[hi][2]),.0027,'Fabric seam',6)
        for j in range(17):
            y=back-.626-j*.75
            m.cylinder((sg*1.647,y,2.129),(sg*1.262,y,2.129),.014,'Strip metal',10)
    m.done('Seams in the velvet',c=c)

def stripLight(c):
    # The film sees the warm windows and the two blue rows indirectly.
    m=Mesh()
    hot=paint('Exterior signage / mercury','449EFF',1.25)
    warm=paint('Exterior signage / pink','FF679A',1.798)
    for n in range(23):
        y=back-n*.631
        for sg in (-1,1):
            for i in range(3):
                x=.792+.122*i
                for j in [-1,1]:
                    m.box((x*sg,y+j*.101,1.15),(.097,.16,.003),warm)
            m.box((sg*.316,y,1.193),(.068,.41,.005),hot)
    g=m.done('Sodium and mercury reflections',c=c)
    g.visible_camera=False;g.visible_shadow=False
    for sg in (-1,1):
        h=sun('Window wash',(.791*sg,2.614,-.39),(.9*sg,1.425,1.377),'FF547F',6,size=1.4)
        sun('Ceiling bounce',(.534*sg,1.934,2.201),(-.642*sg,.951,1.473),'91D2FF',4.8,size=1.8)
