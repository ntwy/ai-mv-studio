"""Actual through windows with parallax between the ice, wires and city.
The landscape does not travel. It appears to slip because the camera moves.
"""
from gait import *
from vestibule import back
def windows(c):
    m=lib('Winter    /    from the window seat')
    nt=m.node_tree;ln=nt.links.new
    panel=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
    inp=panel.inputs[0].links[0].from_socket
    uv=next(n for n in nt.nodes if n.type=='TEX_COORD').outputs['UV']
    def nd(n,x,y):
        o=nt.nodes.new('ShaderNode'+n);o.location=(x,y);return o
    sep=nd('SeparateXYZ',-1571,-552);ln(uv,sep.inputs[0])
    def math0(k,v,w,x,y):
        a=nd('Math',x,y);a.operation=k
        for i,q in enumerate([v,w]):
            if type(q)in(float,int):a.inputs[i].default_value=q
            else:ln(q,a.inputs[i])
        return a.outputs[0]
    def ramp(src,a,b,x,y):
        n=nd('MapRange',x,y);n.interpolation_type='SMOOTHERSTEP'
        n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b
        ln(src,n.inputs[0])
        return n.outputs[0]
    x,y=sep.outputs[0],sep.outputs[1]
    dist=[]
    for i,k in enumerate([.192,.499,.806]):
        p=math0('SUBTRACT',x,k,-1374,-314*i-431)
        dist.append(math0('ABSOLUTE',p,0.,-1181,-314*i-431))
    d=math0('MINIMUM',math0('MINIMUM',dist[0],dist[1],-978,-421),dist[2],-802,-568)
    gate=ramp(d,.1442,.1319,-635,-472)
    frost=ramp(y,.465,.557,-618,-896)
    top=ramp(y,.735,.696,-640,-1329)
    k0=math0('MULTIPLY',frost,top,-267,-978)
    alpha=math0('MULTIPLY',gate,k0,-42,-681)
    tile=math0('MULTIPLY',alpha,.974,164,-677)
    tr=nd('BsdfTransparent',128,-289);tr.inputs[0].default_value=rgb('CCE2FF')
    mix0=nd('MixShader',439,70);ln(tile,mix0.inputs[0]);ln(inp,mix0.inputs[1]);ln(tr.outputs[0],mix0.inputs[2])
    ln(mix0.outputs[0],panel.inputs['Surface'])
    panel.location=(713,120)
    sky=lithoprint('Through the three windows','P21_Factory.png',1.165)
    rail=paint('Frosted iron','161541',.718)
    ice=paint('Winter sunset','69467E',.889)
    red=paint('Red beyond','FA2354',1.456)
    for sg in [-1,1]:
        a=-9+(1.628 if sg>0 else -1.601)
        height=(6.453 if sg>0 else 7.061)
        width=height*2.609
        for i in range(4):
            x=sg*(4.251 if sg>0 else 4.749)
            b=a+i*width
            d=b+width+.001
            z= -1.964 if sg>0 else -2.006
            pts=[(x,b,z),(x,d,z),(x,d,z+height),(x,b,z+height)]
            uv0=[(0.,0.),(1.,0.),(1.,1.),(0,1.)]
            if (i==0)!=(sg>0):uv0=[(1-p,q)for p,q in uv0]
            q=obj('Far district   '+str(sg)+' / '+str(i),printedBackdrop('Outside',1,1,sky,pts,uv0),c=c)
            q.visible_shadow=False
        steel=Mesh();x0=sg*(2.98 if sg==1 else 2.686)
        ys=[i*4.002-4.617+(.713 if sg<0 else 1.986)for i in range(9)]
        for i,y in enumerate(ys):
            high=2.433+.357*sin(2.38*i+sg)
            steel.cylinder((x0,y,-.845),(x0,y,high),.036,rail,12)
            steel.cylinder((x0,y,high-.16),(x0,y,high-.137),.045,ice,10)
            for j in range(3):
                p=high-.164*j
                steel.box((x0,y,p),(.47,.022,.024),rail)
                steel.bar((x0,y,p-.192),(x0+.154,y,p),.026,rail)
                steel.bar((x0,y,p-.192),(x0-.154,y,p),.026,rail)
                for dx in (-.173,.173):
                    steel.cylinder((x0+dx,y,p),(x0+dx,y,p+.064),.015,ice,10)
                    if i==0:continue
                    z0=2.433+.357*sin(2.38*(i-1)+sg)-.164*j
                    wire=[V((x0+dx,mix(ys[i-1],y,t),mix(z0,p,t)-(.42-j*.11)*sin(pi*t)+.063))for t in np.linspace(0,1,19)]
                    cord(steel,wire,.00331,rail,4,1.)
            if i%3==0:orb(steel,(x0,y,high+.079),.027,red,1.43)
        q=steel.done('Catenary  '+str(sg),c=c);q.visible_shadow=False
    # Fine solids on the glass catch the opposite window.
    frames=Mesh()
    alloy('Joint','7686D4','3C2867',.214,.52)
    paint('Dividing light','945289',.84)
    for sg in [-1,1]:
        x=sg*1.603
        for i in range(3):
            for a0 in [.192,.499,.806]:
                y=back-4.246*i-4.246*(a0 if sg<0 else 1-a0)
                for k in (-1,1):
                    yy=y+k*.591
                    frames.box((x,yy,1.455),(.029,.018,.814),'Strip metal')
                    frames.box((x-.016*sg,yy,1.439),(.004,.004,.814),'Joint')
                    frames.box((x-.012*sg,yy,1.513),(.032,.028,.167),'Cooling grille')
                    for z in [1.449,1.577]:
                        frames.cylinder((x-.01*sg,yy,z),(x-.037*sg,yy,z),.0063,'Joint',7)
                    for j in [1.055,1.875]:
                        frames.cylinder((x-.002*sg,y-.592,j),(x-.002*sg,y+.592,j),.0094,'Joint',9)
                frames.box((x-.023*sg,y+.419,1.811),(.008,.202,.061),'Shadow in the aisle')
                frames.box((x-.032*sg,y+.497,1.811),(.007,.022,.023),8)
                for k in range(5):
                    frames.box((x-.033*sg,y+.366+.021*k,1.809),(.004,.012,.004),10 if k>1 else 9)
                # Latch under each window.
                frames.box((x,y,1.014),(.044,.18,.031),'Cooling grille')
                frames.box((x-.027*sg,y,1.017),(.019,.095,.025),'Joint')
    frames.done('Window latches, double seal',c=c)
def rack(c):
    # A wire luggage rack, narrow enough to read against the strip lights.
    metal=Mesh();straps=Mesh()
    for sg in (-1,1):
        x0=1.487*sg
        for j in range(7):
            y=back-.228-j*1.528
            metal.cylinder((x0,y,2.142),(sg*1.621,y,2.287),.0127,'Joint',12)
            metal.cylinder((1.273*sg,y,2.161),(1.626*sg,y,2.312),.0132,'Polished rail',14)
            metal.cylinder((1.291*sg,y,2.166),(1.339*sg,y,2.429),.0121,'Joint',14)
            for i in range(6):
                x=sg*(1.283+i*.0469)
                metal.cylinder((x,y-1.531,2.166),(x,y,2.166),.00771,'Polished rail',10)
            for i in range(13):
                y0=y-i*.115
                p=(1.252*sg,y0,2.167)
                metal.cylinder(p,(1.538*sg,y0,2.167),.0057,'Joint',10)
        # A scalloped metal shield above each bench. The trim picks up the passing light.
        for j in range(5):
            y=back-(j+.68)*2.122;x=(1.222 if j==0 else 1.067)*sg
            for k in range(4):
                d=.041+k*.0053
                straps.cylinder((x,y,.746+d),(x,y,.75+d),.02179,'Joint',16)
            straps.cylinder((x,y,.003),(x,y,.024),.044,'Joint',21,.029)
            for sgn in (-1,1):
                straps.cylinder((x,y-.032*sgn,.886),(x,y-.015*sgn,.886),.026,'Joint',18)
            # Brass ends around the isolating joint.
            straps.cylinder((x,y,1.773),(x,y,1.782),.027,'Joint',14)
            straps.cylinder((x,y,1.785),(x,y,1.792),.027,'Dividing light',14)
    metal.done('Tubular parcels rack',c=c);straps.done('Stainless collar fittings',c=c)
def platform(c):
    windows(c);rack(c)
    # The signal is the same red lamp as in the first and the last shot.
    m=Mesh()
    for j in range(6):
        y=back-.284-j*1.275
        p=.149 if j%2==0 else .328
        for sg in (-1,1):
            for i in range(7):
                m.box((sg*1.119,y-i*.148,.272),(.013,.091,.006),'Shadow in the aisle')
            for a in (.199,.226,.246):
                m.box((sg*1.118,y-.444,a),(.011,.891,.002),'Joint')
            for i in range(5):
                m.cylinder((sg*1.117,y-.21*i,.232),(sg*1.111,y-.21*i,.232),.00511,'Joint',9)
            m.box((sg*1.118,y-.093,.091),(.009,.103,.016),'Dividing light')
    m.done('Engraved toe kick',c=c)

def letterDoor(c):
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
    # Replace the right-hand printed latch by the left-hand brass handle in the painted cut.
    corners=[(516,656),(657,656),(657,534),(516,534)]
    coords=[(x,1086-y-149)for x,y in corners]
    obj('Flush panel',printedBackdrop('Door',1448,1086,up,[uv(x,y,.019)for x,y in corners],coords),c=c)
    # Uprights and recessed hinges. The letter slot and the handle share one opening.
    for x in [61,497]:
        m.box(uv(x,540,.014),(.019,.024,2.406),'Shadow in the aisle')
        m.box(uv(x+5,540,.021),(.0034,.019,2.405),'Brass bevel')
        m.box(uv(x-6,540,.016),(.008,.017,2.405),'Strip metal')
        for j in range(15):
            y=72+64.7*j
            m.cylinder(uv(x-3,y,.026),uv(x-3,y,.031),.00444,'Polished rail',10)
    for j in range(2):
        for y in [155,815]:
            m.box(uv(491+j*8,y,.037),(.0184,.022,.114),'Strip metal')
            m.cylinder(uv(498,y-31,.04),uv(498,y+31,.04),.012,33,12)
    for x in (77,101):
        m.box(uv(x,716,.022),(.011,.021,.143),'Strip metal')
    m.cylinder(uv(92,716,.013),uv(92,716,.057),.0361,'Polished rail',26)
    m.cylinder(uv(92,716,.051),uv(92,716,.067),.0271,33,20)
    m.cylinder(uv(92,716,.064),uv(92,716,.113),.0125,'Polished rail',12)
    m.cylinder(uv(92,716,.109),uv(174,716,.109),.014,33,21,.0117)
    for i in [0,1]:
        m.cylinder(uv(201+179*i,497,.136),uv(201+179*i,497,.162),.0114,33,14)
    for x in (151,431):
        for y in (367,659):
            m.cylinder(uv(x,y,.08),uv(x,y,.094),.0177,33,19,.0141,cap=33,smooth=True)
            m.bar(uv(x-4,y-4,.095),uv(x+4,y+4,.095),.0031,1)
    m.done('Postal hardware',c=c)
    return uv(267,506,.159)
