"""Printed theatre | Relief mounts, UVs, turned rims, small lighting instruments.
True cut-outs with two printed faces and extruded, golden edges.
"""
from atelier import *
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def radial(t):return V((sin(t),-cos(t),0))
def tangent(t):return V((cos(t),sin(t),0))
def at(t,r,z=0,u=0):return radial(t)*r+Z*z+tangent(t)*u
def floorBand(m,z,r,w,mat=29,thick=.02,side=33,n=144,lo=0,hi=TAU):
    m.ring((0,0,z),X,Y,r-w/2,r+w/2,mat,n,lo,hi,thick,side)
def turn(m,profile,defaultMat=33,n=144,arc=0,end=TAU,pivot=(0,0,0)):
    # radius, z, outside material on strip above this ring
    loc=V(pivot)
    for a,b in zip(profile,profile[1:]):
        mtl=a[2]if len(a)>2 else defaultMat
        v=[loc+at(mix(arc,end,i/n),r,h)for i in range(n+1)for r,h in [a[:2],b[:2]]]
        m.push(v,[(i,i+2,i+3,i+1)for i in range(0,n*2,2)],mtl,False)
def orb(m,p,r,mat,girth=1,steps=6,n=10):
    for j in range(steps):
        def profile(a):
            t=pi*(a/steps-.5)
            return (max(.0001,r*cos(t)),r*sin(t)*girth,mat)
        turn(m,[profile(j),profile(j+1)],mat,n,pivot=p)
def sparkle(m,p,r,h=7,shape=.23,aspect=1,n=4,M=None,deep=.016):
    v=[]
    if M is None:M=Matrix.Identity(3)
    for j in range(2*n):
        t=TAU*j/(2*n);rad0=r*(1 if j%2==0 else shape)
        v.append(V(p)+M@V((cos(t)*rad0,0,sin(t)*rad0*aspect)))
    m.prism(v,M@V((0,deep,0)),h,h)
def softboxes(c):
    # Photographic strips beyond the print stage, visible only in reflections
    m=Mesh();rng=random.Random(819)
    for j in range(57):
        t=TAU*j/57
        p=at(t,35,rng.uniform(-13,13));u=tangent(t);v=Z*rng.uniform(5,29);w=u*rng.uniform(.71,3.4)
        m.face([p-v-w,p-v+w,p+v+w,p+v-w],rng.choice([6,7,8,0,9,2,5,17,9,10,4,7]))
    for z in (28,-25):
        for i in range(-6,7):
            m.box((4*i,0,z),(2.69,53,.02),[0,19,7,9,17,6,0][i%7])
    o=m.done('Strip banks / specular light only',c=c);o.visible_shadow=False;o.visible_camera=False
    return o
def lithoprint(nm,path,k=1,emboss=False,light=.85):
    m=material(nm,'ECCDA4');nt=m.node_tree;link=nt.links.new
    def no(what,x,y):
        t=nt.nodes.new(what);t.location=(x,y);return t
    fp=bpy.data.images.load(str(ROOT/'Art'/path),check_existing=True)
    if not fp.packed_file:fp.pack()
    tex=no('ShaderNodeTexImage',-625,50);tex.image=fp;tex.interpolation='Linear';tex.extension='EXTEND'
    uv=no('ShaderNodeTexCoord',-857,70);link(uv.outputs['UV'],tex.inputs[0])
    if emboss:
        sh=no('ShaderNodeBsdfPrincipled',70,128)
        link(tex.outputs[0],sh.inputs['Base Color']);sh.inputs['Metallic'].default_value=.13
        sh.inputs['Roughness'].default_value=.49
        link(tex.outputs[0],sh.inputs['Emission Color']);sh.inputs['Emission Strength'].default_value=light
        relief=no('ShaderNodeBump',-186,-196)
        relief.inputs['Strength'].default_value=.41;relief.inputs['Distance'].default_value=.0043
        link(tex.outputs[0],relief.inputs['Height']);link(relief.outputs['Normal'],sh.inputs['Normal'])
    else:
        sh=no('ShaderNodeEmission',126,11);link(tex.outputs[0],sh.inputs[0]);sh.inputs[1].default_value=k
    return output(m,sh.outputs[0])
def mount(group,ix,name,mat,edge='33 gold',unit=.0045,thick=.076):
    w,h=group['size'];r=group['poses'][ix];cx,cy=r['center']
    # Reference coordinates are in image pixels. Local X right, Z up.
    pts=[V(((px-cx)*unit,0.,(cy-py)*unit)) for px,py in r['path']];n=len(pts)
    uv=[(px/w,1-py/h) for px,py in r['path']]
    m=Mesh()
    other=[v+Y*thick for v in pts]
    quads=[(i,(i+1)%n,n+(i+1)%n,i+n)for i in range(n)]
    caps=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    m.push(pts+other,quads+caps,[edge]*n+[mat,mat])
    me=m.data(name)
    uvmap=me.uv_layers.new(name='Copperplate')
    for loop in me.loops:uvmap.data[loop.index].uv=uv[loop.vertex_index%n]
    return me
def printedBackdrop(name,wp,hp,mat,verts,coords=None):
    m=Mesh();m.face(verts,mat);me=m.data(name)
    uv=me.uv_layers.new(name='Paper grain')
    if not coords:coords=[(0.,0.),(wp,0.),(wp,hp),(0.,hp)]
    for loop in me.loops:
        x,y=coords[loop.vertex_index];uv.data[loop.index].uv=(x/wp,y/hp)
    return me
def skybox(nm,path,r,z,c,first=0,last=360,amount=.7,parent=None,n=96):
    mt=lithoprint(nm+' / woodblock',path,amount)
    height=TAU*r*(last-first)/360*822/1914
    m=Mesh();b=rad(last-first)
    v=[at(rad(first)+b*i/n,r,z+height*k)for i in range(n+1)for k in [-.5,.5]]
    m.push(v,[(i,i+1,i+3,i+2)for i in range(0,n*2,2)],mt)
    me=m.data(nm);uv=me.uv_layers.new(name='Cylinder')
    for loop in me.loops:
        j=loop.vertex_index;uv.data[loop.index].uv=(1-(j//2)/n,float(j%2))
    ob=obj(nm,me,parent,c);ob.visible_shadow=False
    return ob
def shimmer(name,peaks,colour,low,high,rise,decay):
    m=paint(name,colour,low)
    x=next(n for n in m.node_tree.nodes if n.type=='EMISSION').inputs[1]
    for a in peaks:
        for f,b in [(a-rise,low),(a,high),(a+decay*.39,low+(high-low)*.291),(a+decay,low)]:
            x.default_value=b;x.keyframe_insert('default_value',frame=f)
    return m

