"""Soft ink on animated hair. Each lock has a volume, a drawn shadow and a UV flow.
A travelling curl reaches the lower tips after the upper layers. Reflection highlights
belong to the head, while light from the windows passes over the entire subject.
"""
from gait import *
from functools import lru_cache
def hairPaint():
    m=material('Indigo  /  ink in the current','443C96')
    nt=m.node_tree;ln=nt.links.new
    def nd(name,x,y):
        a=nt.nodes.new('ShaderNode'+name);a.location=(x,y);return a
    def two(name,i,j,x,y):
        ms=nd('Math',x,y);ms.operation=name
        for a,v in enumerate((i,j)):
            if type(v)in(float,int):ms.inputs[a].default_value=v
            else:ln(v,ms.inputs[a])
        return ms.outputs[0]
    def tint(mode,coef,i,j,x,y):
        ms=nd('MixRGB',x,y);ms.blend_type=mode
        for a,v in enumerate((coef,i,j)):
            if type(v)==str:ms.inputs[a].default_value=rgb(v)
            elif type(v)in(float,int):ms.inputs[a].default_value=v
            else:ln(v,ms.inputs[a])
        return ms.outputs[0]
    def mult(x,a,b,y,z):
        ad=nd('VectorMath',y,z);ad.operation='MULTIPLY'
        ln(x,ad.inputs[0]);ad.inputs[1].default_value=(a,b,1)
        return ad.outputs[0]
    def noise(p,scale,x,y):
        n=nd('TexNoise',x,y);n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.7
        n.inputs['Roughness'].default_value=.636
        ln(p,n.inputs['Vector']);return n.outputs[0]
    def ramp(p,table,x,y):
        a=nd('ValToRGB',x,y);r=a.color_ramp;r.elements.remove(r.elements[1]);r.interpolation='EASE'
        for j,(z,c)in enumerate(table):
            k=r.elements[0] if j==0 else r.elements.new(z);k.position=z;k.color=rgb(c)
        ln(p,a.inputs[0]);return a.outputs[0]
    geom=nd('NewGeometry',-1928,-873)
    travel=nd('VectorMath',-1637,-872);travel.operation='DOT_PRODUCT';travel.inputs[1].default_value=(2.3,4.39,-2.63)
    ln(geom.outputs['Position'],travel.inputs[0])
    location=two('SINE',travel.outputs['Value'],0,-1422,-868)
    sunStrip=two('SMOOTH_MAX',location,.54,-1212,-882)
    outer=two('SUBTRACT',sunStrip,.54,-1008,-888)
    tex=nd('TexCoord',-1955,0).outputs['UV']
    layer=nd('VertexColor',-844,694);layer.layer_name='Watercolour'
    glints=nd('VertexColor',-852,-68);glints.layer_name='Rim'
    streak=noise(mult(tex,58.11,4.2,-1690,327),1.86,-1421,352)
    brush=noise(mult(tex,15.86,2.04,-1691,-131),1.3,-1426,-84)
    groove=ramp(streak,[(.026,'481E55'),(.314,'70618C'),(.485,'CAC4F0'),(.613,'F4E5F1'),(.85,'FFFDFF')],-1133,491)
    paper=ramp(brush,[(.18,'7040A5'),(.43,'9597E7'),(.58,'FFD1F8'),(.66,'7984E0'),(.81,'DBCAFF')],-1115,227)
    pigment=tint('MULTIPLY',.633,layer.outputs[0],paper,-459,689)
    pigment=tint('MULTIPLY',.656,pigment,groove,-198,681)
    sheen=tint('MULTIPLY',.892,glints.outputs[0],groove,-457,-32)
    tint1=tint('ADD',.926,pigment,sheen,74,539)
    facing=nd('LayerWeight',-714,-578);facing.inputs[0].default_value=.535
    accent=two('POWER',facing.outputs['Facing'],6.1,-471,-580)
    tip=tint('MIX',accent,tint1,'D376DD',311,488)
    warmlight=tint('ADD',outer,tip,'633D73',569,379)
    light=nd('Emission',803,287);ln(warmlight,light.inputs[0]);light.inputs[1].default_value=1.198
    output(m,light.outputs[0]);next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL').location=(1067,279)
    for key,c0,w in [('Silk contour','191243',.761),('Air shadow','33236B',1.),('Blue strand','7584F3',1.14),
           ('Side strand','CB68B6',1.13),('Cyan line','8CC1F1',1.29),('Curl','6150BD',1.04),('Rose line','FF7DAF',1.092)]:
        paint(key,c0,w)
    return m
@lru_cache(maxsize=6)
def guides(group):
    rng=random.Random(38609+group*117);n=[27,24,83][group];out=[]
    for j in range(n):
        phi=mix(-1.84,1.93,(j+rng.uniform(.114,.95))/n)
        curl=rng.uniform(-1.,1.);side=rng.uniform(-1,1)
        rate=rng.uniform(.871,1.091)
        wind=rng.uniform(-.042,.071)
        depth=rng.uniform(-.011,.009)+[0,.011,.016][group]
        size=rng.uniform(*[(.0171,.0251),(.0053,.0128),(.00047,.00107)][group])
        leng=rng.uniform(*[(.799,1.024),(.824,1.128),(.809,1.176)][group])
        if j%5==0:leng-=.123 if group==0 else .047
        if j%11==3:leng+=.055
        turn=.87*j+2.47*phi+curl
        edge=rng.choice(['Air shadow','Side strand','Blue strand','Air shadow','Silk contour','Curl','Silk contour','Cyan line'])
        if abs(phi)>1.36 and j%2==0:edge='Rose line'
        out.append((phi,curl,side,rate,wind,depth,size,leng,turn,edge))
    return out
def spine(t,g,group,N):
    phi,curl,side,rate,wind,dep,radius,length,turn,edge=g
    points=[];guides=[]
    for j in range(N):
        u=j/(N-1);l=min(1,u/.231)
        z0=.63+.167*cos(l*pi*.494)+.39*dep
        root=sin(l*pi*.509)
        v=max(0,(u-.231)/.769);wave=smooth(v,.0,1.)
        q=.087*t-6.941*u
        k=(.079*t-4.71*u)*rate+1.17
        spread=.112*wave*sin(turn+.23*k)+.032*wave*sin(6.59*u+turn+q*.56)
        theta=phi+.037*sin(8*u+turn)+.017*sin(turn*1.37+u*16)+.103*wave*cos(q+turn)
        base=.151+dep
        loosen=sin(v*pi*.81)**2
        forward=(.357+.103*cos(q-.277)+wind+.021*sin(k*1.434))*(wave**1.149)
        dx=forward+.046*wave*cos(k*1.514+turn*.28)+.034*v*sin(v*TAU+turn)*loosen
        # Late intake of air from the rear door turns just the ends of the hair upward.
        twist=(.71+.43*curl)*v**2.18*math.sin(v*4.76+q*.427+turn)
        dx+=twist*.109
        dz=(.072+.058*sin(q*1.11+turn*.6))*wave+.026*twist+.046*wave*sin(v*4.88+turn)
        dy=-.312*smooth(v,.03,.768)-.038*v-.069*loosen*cos(k+.481*turn)
        if group>0:
            dx+=spread*(.411 if group==1 else 1.)
            dy-=.037*group*wave
            dz+=wave*(.038*group*sin(turn*.814+q*.63))
        x=-.038*(1-root)+sin(theta)*base*root+dx
        y=.017-.021*root-cos(theta)*base*root+dy
        z=z0+.009*sin(turn)*root-v*(length-.166)+dz
        if v>0 and cos(theta)>0:
            y=min(y,-.163*smooth(v,0.,.241)-.034*smooth(v,.21,.5))
        w=radius*max(.041,min(1,.084+6.33*u))*max(.008,min(1.,(1-u)*1.782))
        points.append(V((x,y,z)))
        guides.append((w,theta,wave))
    return points,guides
def locks(t,group,info=None):
    m=Mesh()
    colors0=['473891','5346BC','494CB6','443885','5E4FC9','6759C1','5444A1','504BB8']
    color1=['9E7ED9','81A5F3','8480E5','D788CE','DA86D5','6B9CFC','7786F4','FF86B6']
    N=42 if group!=2 else 38
    for j,g in enumerate(guides(group)):
        phi,curl,side,rate,wind,dep,radius,ell,turn,edge=g
        pts,guide=spine(t,g,group,N)
        if group==2:
            # Most strands are shaded. Keep the illuminated hairs far apart.
            if j%4==1:edge='Air shadow'
            cord(m,pts,radius,edge,4,.076,.151)
            continue
        vb=[];ff=[];prev=None;surf=[]
        for i,(p,(w,theta,k))in enumerate(zip(pts,guide)):
            u=i/(N-1);par=math.sin(u*7.72+turn+t*.03)
            direction=(pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized()
            s0=V((cos(theta),sin(theta),0))
            guide0=s0.lerp(V((.972,.242*par,.413)),k*.94)
            span=(guide0-direction*direction.dot(guide0)).normalized()
            if prev is not None:
                tr=(prev-direction*direction.dot(prev)).normalized()
                if span.dot(tr)<0:span=-span
                span=span.lerp(tr,.612).normalized()
            prev=span
            rim=direction.cross(span).normalized()
            section=[(-1.,0),(-.832,.127),(-.619,.204),(-.321,.318),(.125,.37),(.525,.267),(.877,.137),(1.,0),(.2,-.183)]
            for ii,(toward,rise) in enumerate(section):
                v=p+w*(span*toward+rim*rise)
                vb.append(v)
                if info is not None:
                    base=V(lin(colors0[(j*13+group*3)%len(colors0)]))
                    accent=V(lin(color1[(j*9+3*group+1)%len(color1)]))
                    # Highlights form a broken arc, with a fainter repeat farther down.
                    phase=.137+.039*cos(1.49*phi)+.018*sin(j*.67)+.012*toward
                    high=math.exp(-((u-phase)/(.015+.016*abs(sin(7*j))))**2)
                    echo=math.exp(-((u-.644-.055*phi-.037*sin(.981*j))/.055)**2)
                    rib=[.106,.493,.87,1.08,1.23,.96,1.22,.094,.254][ii]
                    lum=[.0,.094,.192,.425,.574,.269,.676,.341,.0][ii]
                    stroke=(.224 if ii==6 and j%3!=2 else 0.)
                    d=.865+.379*math.cos((u-.349)*7.44+phi*.543)+.125*group
                    wash=base*max(.068,rib*d)
                    warm=accent*(lum*(high*.826+echo*.478)+stroke*min(1,1.33*u+.183))
                    info.append(((*wash,1),(*warm,1),(j*1.732+toward*.468+.663,u)))
                if i>0:
                    a=i*9+ii;b=i*9+(ii+1)%9
                    ff.append((a-9,a,b,b-9))
        m.push(vb,ff,'Indigo  /  ink in the current',True)
    return m
def coiffure(c,frames,neck,garment):
    hairPaint()
    # The first portion of the shot is below knee height, out of sight of the head.
    selected=[t for t in frames if t<-1 or t>91 or t%10==0]
    for j,name in enumerate(['Part and weight','Translucent ends','Eighty-three wisps']):
        layers=[]
        def build(t):
            return locks(t,j,layers if not layers and j!=2 else None)
        obj=shape(name,build,c,selected,par=neck)
        if j!=2:
            mesh=obj.data
            for k,attribute in enumerate(['Watercolour','Rim']):
                la=mesh.color_attributes.new(name=attribute,type='FLOAT_COLOR',domain='POINT')
                la.data.foreach_set('color',np.array([a[k]for a in layers],dtype=np.float32).ravel())
            uv=mesh.uv_layers.new(name='Combed')
            ids=np.empty(len(mesh.loops),dtype=np.int32);mesh.loops.foreach_get('vertex_index',ids)
            uv.data.foreach_set('uv',np.array([a[2]for a in layers],dtype=np.float32)[ids].ravel())
            mesh.update()
