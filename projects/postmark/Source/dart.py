"""A single reply. Hinged panels, Japanese handwriting and studs cut on
seven creases of an actual dart. X toward the nose, Y page top, Z face up.
The transformation is piecewise rigid. Every letter is also split on creases.
"""
from printshop import *
from hand import pressure
LE=9.16; WID=5.69;A=LE*.5;B=WID*.5
k2=tan(pi/8);k3=.118
def clip(poly,fn):
    out=[]
    a=poly[-1];fa=fn(a)
    for b in poly:
        fb=fn(b)
        if fa*fb<0:out.append(mixv(a,b,fa/(fa-fb)))
        if fb>=-1e-7:out.append(b)
        a=b;fa=fb
    return [p for i,p in enumerate(out)if(out[i-1]-p).length>.000001]
def area(rr):
    return sum(p.x*r.y-p.y*r.x for p,r in zip(rr,rr[1:]+rr[:1]))*.5
def corner(angle,sg,ratio):
    return Matrix.Rotation(rad(angle)*sg,3,V((1,-sg*ratio,0)))
def creaseList():
    result=[]
    c=.386
    for sg in [-1,1]:
        poly=[V((x,y,0))for x,y in [(-A+c,-B),(A-c,-B),(A,-B+c),(A,B-c),(A-c,B),(-A+c,B),(-A,B-c),(-A,-B+c)]]
        poly=clip(poly,lambda p:sg*p.y)
        layers=[(poly,[],Matrix.Identity(3))]
        for slope in (1,k2,k3):
            new=[]
            for pp,flags,rot in layers:
                def score(x,sg=sg,slope=slope,rot=rot):
                    p=rot@(x-A*X)
                    return sg*p.y+slope*p.x
                for piece,m in [(False,-1),(True,1)]:
                    cut=clip(pp,lambda p:score(p)*m)
                    if len(cut)>2 and area(cut)>.000005:
                        new.append((cut,flags+[piece],corner(180 if piece else 0,sg,slope)@rot))
            layers=new
        result.extend([(sg,p,flags)for p,flags,R in layers])
    target=LE*WID-2*c*c
    assert abs(sum(area(p) for _,p,_ in result)-target)<1e-4
    return result
def foldBasis(sg,flags,t):
    lead=0 if sg>0 else 8
    unfold=smooth(t,634+lead,670+lead)
    r=corner(179.51*unfold if flags[0] else 0,sg,1)
    r=corner(179.39*smooth(t,679+lead,717+lead) if flags[1] else 0,sg,k2)@r
    r=corner(-85.91*smooth(t,766+lead,801+lead)if flags[2] else 0,sg,k3)@r
    r=corner(87.4*smooth(t,726,767),sg,0)@r
    return r
def curveInk():
    polys=[]
    for ln,c,x,y,paths in pressure():
        for _,_,path,w in paths:
            pts=[]
            for p,b in zip(path,path[1:]):
                a=V((p[0],p[1],0));d=V((b[0],b[1],0))
                cp=a+V((p[2],p[3],0));cq=d-V((b[2],b[3],0))
                for j in range(5):
                    u=j/5
                    pts.append(a*(1-u)**3+cp*3*u*(1-u)**2+cq*3*u*u*(1-u)+d*u**3)
            pts.append(d)
            def tangent(k):return (pts[min(len(pts)-1,k+1)]-pts[max(0,k-1)]).normalized()
            q=[]
            for j,p in enumerate(pts):
                span=Z.cross(tangent(j))*(.54*w*(.90+.21*sin(j*pi/(len(pts)-1))))
                q.extend([p-span,p+span])
                if j:
                    poly=[q[2*j-2],q[2*j],q[2*j+1],q[2*j-1]]
                    polys.append((poly,ln))
                if j in (0,len(pts)-1):
                    polys.append(([p+.493*w*(X*cos(i*TAU/8)+Y*sin(i*TAU/8))for i in range(8)],ln))
    return [(p,j,min(u.x for u in p),max(u.x for u in p),min(u.y for u in p),max(u.y for u in p)) for p,j in polys]
def makeVellum(back=False):
    mat=lithoprint('Reverse  /  airmail','P122_NightSilver.png',1.045)if back else lithoprint('A blue flower  /  the writing side','P119_Touch.png',.98)
    nt=mat.node_tree;wire=nt.links.new
    src=next(n for n in nt.nodes if n.type=='TEX_IMAGE')
    ink=next(n for n in nt.nodes if n.type=='EMISSION')
    def nn(what,x,y):
        nd=nt.nodes.new('ShaderNode'+what);nd.location=(x,y);return nd
    g=nn('NewGeometry',-1062,-292)
    pr=nn('VectorMath',-795,-294);pr.operation='DOT_PRODUCT'
    wire(g.outputs['Normal'],pr.inputs[0]);pr.inputs[1].default_value=(.47,-.416,.724) if back else (.47,-.383,.817)
    value=nn('Math',-533,-339);value.operation='MULTIPLY_ADD'
    wire(pr.outputs['Value'],value.inputs[0]);value.inputs[1].default_value=.5;value.inputs[2].default_value=.5
    pal=nn('ValToRGB',-334,-242);cr=pal.color_ramp
    for i,(z,col) in enumerate([(.04,'543591'),(.88,'FFFEFF'),(.38,'9085D0'),(.69,'E9D0DE')]):
        e=cr.elements[i] if i<2 else cr.elements.new(z);e.position=z;e.color=rgb(col)
    wire(value.outputs[0],pal.inputs[0])
    mix0=nn('MixRGB',-163,211);mix0.blend_type='MULTIPLY';mix0.inputs[0].default_value=1
    wire(src.outputs[0],mix0.inputs[1]);wire(pal.outputs[0],mix0.inputs[2]);wire(mix0.outputs[0],ink.inputs[0])
    return mat
def buildDart(collection,parent,zero=0,animated=True,mode=False):
    patches=creaseList()
    vell=makeVellum() if not mode else 3
    backing=makeVellum(True) if not mode else 3
    ink=[paint('Waterman / %02d'%i,h)for i,h in enumerate(['262448','412344','692144'])]
    parts=[];glyphs=curveInk() if not mode else []
    for j,(sg,poly,flags) in enumerate(patches):
        m=Mesh();n=len(poly)
        def loc(p):return p-A*X
        # Front and back are separate sheets, so markings never migrate through the paper.
        m.face([loc(p) for p in poly],vell)
        m.face([loc(p)-Z*.0038 for p in reversed(poly)],backing if not mode else 3)
        for p,q in zip(poly,poly[1:]+poly[:1]):
            v=loc(p);w=loc(q)
            m.face([v,v-Z*.0038,w-Z*.0038,w],22 if not mode else 3)
        x0=min(p.x for p in poly);y0=min(p.y for p in poly)
        x1=max(p.x for p in poly);y1=max(p.y for p in poly)
        for path,idx,l,r,b,t in glyphs:
            if r<x0 or l>x1 or t<y0 or b>y1:continue
            cur=path
            for p,q in zip(poly,poly[1:]+poly[:1]):
                normal=Z.cross(q-p)
                cur=clip(cur,lambda v:(v-p).dot(normal))
                if len(cur)<3:break
            if len(cur)>=3:m.face([loc(v)+.003*Z for v in cur],ink[idx])
        me=m.data('Segment %02d'%j);uv=me.uv_layers.new(name='Paper grain')
        for loop in me.loops:
            u,v,z=me.vertices[loop.vertex_index].co
            uv.data[loop.index].uv=(1+u/LE,.5+v/WID)
        desc='%02d / '%j+('port' if sg<0 else 'starboard')+'  '+''.join('1'if i else'-'for i in flags)
        o=obj(desc,me,parent,collection)
        o.location=A*X
        o.rotation_mode='QUATERNION';before=None
        for t in (list(range(631,815,2))if animated else [814]):
            rot=foldBasis(sg,flags,t).to_quaternion()
            if before and before.dot(rot)<0:rot.negate()
            o.rotation_quaternion=rot;before=rot.copy()
            if animated:o.keyframe_insert(data_path='rotation_quaternion',frame=zero+t)
        parts.append(o)
    print('DART',len(patches),'panels /',len(glyphs),'ink cells',flush=True)
    return parts
