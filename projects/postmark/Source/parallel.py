"""11.B | Parallax. A pair of punched staves run in double helix.
They share one position only in projection onto a screen perpendicular to X.
Two folded papers relay the motion to the postal train.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from printshop import *
a=args()
zero=9597;end=10040;period=443
s=setup('11.B  /  A near miss',zero,end,'090728',False,.388)
s.render.image_settings.compression=20
house()
scrolls=col('01 | Two staves')
stars=col('02 | Upper clouds')
birds=col('03 | Messengers')
wires=col('04 | Five-line crossing')
beams=col('05 | The light at the station')
sockets=col('06 | Signal flowers')
red=litho('Garnet','230B34','A40C35','FF2645','FFBB98',.21,(-.76,-.55,.444))
blue=litho('Methyl blue','0B083B','2143B6','65CBFC','B5EBFB',.16,(.62,-.41,.618))
thin=paint('Ink 817','251B46')
night=paint('Glass blue','373B81')
flame=paint('Mercury','FF3239',2.23)
lagoon=paint('Sky in a thread','44D0FB',1.96)
snow=paint('The unprinted side','EFE7DF',.82)
lav=litho('The turned side','21163B','655688','ECDBF4','B29FF2',.09,(-.626,-.71,.298))
leaf=litho('The lit side','9481AC','F7DAC5','FFF3E9','FDF4EE',.089,(-.251,-.21,.577))
plum=paint('Carbon copy','801637',.6)
opal=paint('Relief','DFD9FB',1.1)
navy=paint('Reflection','253787',.85)
ink=paint('Purple ink','35234D')
t=TAU/198;dy=.421;meet=219
def pitch(f):return (f-meet)*t+.136*sin((f-meet)*t*1.5)
def lateral(f):
    return 6.24+.58*cos(f*.0413)+2.86*smooth(f,91,180)+4.95*smooth(f,235,351)
def center(f,sg=1):
    phi=pitch(f);radius=lateral(f)*sg
    x=radius*cos(phi)
    y=dy*(f-meet)
    z=radius*sin(phi)
    # At the exit the red paper becomes a bridge. The blue recedes upwards.
    k=smooth(f,328,433)
    if sg<0:
        z=mix(z,16.+.108*(f-366),k)
        x=mix(x,23+.092*(f-383),k)
    else:
        z=mix(z,-2.2,k);x=mix(x,.0,k)
    return V((x,y,z))
def basis(f,sg=1):
    h=center(f,sg)
    v=(center(f+.05,sg)-center(f-.05,sg)).normalized()
    phi=pitch(f)
    # The paper faces the other stave on the long stretch, then opens out.
    beta=mix(phi+pi/2+sg*.392*sin(f*.038),TAU,smooth(f,344,415))
    x0=V((cos(beta),0,sin(beta)))
    n=x0.cross(v).normalized()
    u=v.cross(n).normalized()
    return h,u,v,n
def pos(f,sg=1,x=0,z=0):
    h,u,v,n=basis(f,sg)
    return h+u*x+n*z
def world(fr,dx,dh,slide=0):
    h,u,v,n=fr
    return h+u*dx+n*dh+v*slide
def strip(m,b0,b1,x0,x1,z,mat,z2=None):
    m.face([world(b0,x0,z),world(b0,x1,z),world(b1,x1,z if z2 is None else z2),world(b1,x0,z if z2 is None else z2)],mat)
def stripKey(m,b0,b1,cc,half,hh,inward,mat,mat2):
    u,p=cc-half,cc+half
    strip(m,b0,b1,u,p,hh,mat)
    for w in [u,p]:
        m.face([world(b0,w,hh),world(b1,w,hh),world(b1,w,inward),world(b0,w,inward)],mat2)
    strip(m,b0,b1,u,p,inward,mat2)
def eyelet(m,sg,f,x,cx,cy,r,src,side):
    # Ring of triangles with empty centre and a separate edge shadow.
    g=[]
    for ix in range(12):
        an=TAU*ix/12;u=cos(an);v=sin(an);d=max(abs(u),abs(v))
        e=pos(f+cy*v/dy/d,sg,x+cx*u/d,.0)
        p=pos(f+r*v/dy,sg,x+r*u,.0)
        z=pos(f+r*v/dy,sg,x+r*u,-.056)
        g.extend([e,p,z])
    ids=[]
    for j in range(0,len(g),3):
        k=(j+3)%len(g);ids.extend([(j,k,k+1,j+1),(j+1,k+1,k+2,j+2)])
    m.push(g,ids,[src,side]*12)
seq=json.loads((ROOT/'Timing'/'BrassPins.json').read_text('utf8'))
for sg in [1,-1]:
    paper=Mesh();rod=Mesh();notes=Mesh();line=Mesh()
    base=leaf if sg==1 else lav
    signal=red if sg>0 else blue
    tip=flame if sg>0 else lagoon
    hi=17 if sg>0 else 11
    spine=plum if sg>0 else navy
    for j in range(-120,555,2):
        a1=j+2
        b0,b1=basis(j,sg),basis(a1,sg)
        # The centre paper loosens into free wires above the clouds.
        if j<128 or j>344 and (sg<0 or j<424):
            stripKey(paper,b0,b1,0,1.902,.0,-.041,base,lav)
        elif 128<=j<352:
            # An occasional paper tie is left as the music unspools.
            if (j//2)%12==0:stripKey(paper,b0,b1,0,2.322,.006,-.071,signal,27)
        if j<137 or 352<=j<424:
            for side in [-1,1]:
                eyelet(paper,sg,j+1,2.159*side,.258,.421,.134,base,hi)
                stripKey(paper,b0,b1,side*2.398,.027,.01,-.037,signal,hi)
        elif j<352:
            for side in [-1,1]:stripKey(rod,b0,b1,side*2.208,.047,.021,-.038,signal,hi)
        for g in range(5):
            u=(g-2)*.69
            half=(.024 if j<128 or j>=344 else .054)
            stripKey(rod,b0,b1,u,half,.04,-.048,spine if j<128 else tip if g==2 else signal,hi)
        for sign in [-1,1]:
            stripKey(rod,b0,b1,sign*1.743,.024,.024,-.021,tip,signal)
        if sg==1 and j>=374:
            for sign in (-1,1):
                h=.026+.103*smooth(j,377,432)
                stripKey(rod,b0,b1,sign*.94,.086,h,-.221,30,27)
            frame=basis(j,sg)
            line.bar(world(frame,-1.68,-.276),world(frame,1.68,-.276),.252,27)
    paper.done('Airmail' if sg==1 else 'The other frequency',c=scrolls)
    rod.done('Staves',c=wires)
    if line.f:line.done('End of the paper',c=wires)
    for k,(hit,ii,weight,voice) in enumerate(seq):
        if (1 if voice==0 else -1)!=sg:continue
        f=hit+(.0 if sg==1 else -.97)
        u=((ii*2)%9-4)*.345
        fr=basis(f,sg)
        centre=world(fr,u,.084)
        x,y,z=fr[1:]
        ro=Matrix((x,y,z)).transposed()
        # Slanted oval note head, miniature stem and red pennant
        pts=[centre+(.319*cos(i*TAU/16)+.07*sin(i*TAU/16))*x+.215*sin(i*TAU/16)*y for i in range(16)]
        notes.prism(pts,z*.092,thin,tip if 128<=hit<352 else signal)
        sign=-1 if u>.5 else 1
        first=centre+.216*y+.055*x
        last=first+sign*x*(1.15+weight*.356)
        notes.bar(first,last,.041,signal)
        if k%3:notes.face([last,last+.394*y-.119*x*sign,last+.694*y-.44*sign*x,last-.162*x*sign],signal)
    notes.done('From the punch card',c=sockets)

# A spherical painting with two copies reversed at the edges, shared by all cameras.
sky=Mesh();n0=160;m0=48
coords=[]
for j in range(n0+1):
    th=TAU*j/n0+rad(2)
    for k in range(m0+1):
        phi=pi*(k/m0-.5)*.9999
        p=at(th,492*cos(phi),492*sin(phi))
        # Keep the whole horizon visible, with more texel density at zero latitude
        u=1-abs(j/n0*2-1)
        v=.5+.5*math.tanh(phi*1.93)/math.tanh(.5*pi*1.93)
        coords.append((p,(u,v)))
faces=[]
for j in range(n0):
    for k in range(m0):
        ii=j*(m0+1)+k
        faces.append((ii,ii+1,ii+m0+2,ii+m0+1))
# The ID pass has no colour texture. Keep its dependency list as small as
# the packed scene and avoid loading an unused sky during a rebuild.
ref=night if a.mode=='Plates' else lithoprint('Clouds, torn in half','P121_FractureSky.png',.794)
sky.push([p for p,w in coords],faces,ref)
md=sky.data('Crimson sky')
uv=md.uv_layers.new(name='Two copies')
for lp in md.loops:uv.data[lp.index].uv=coords[lp.vertex_index][1]
shell=obj('Storm above and below',md,c=stars)
shell.visible_shadow=False
# A scattering of far light, each with its own actual position in space.
m=Mesh()
rng=random.Random(9663)
for i in range(1676):
    theta=rng.uniform(-pi,pi)
    p=at(theta,rng.uniform(18,124),rng.uniform(-53,53))
    w=rng.uniform(.017,.087)
    if i%7==0:
        sparkle(m,p,w*4.56,rng.choice([9,3,12,6]),.077,rng.uniform(.75,2.06),4,roll(theta*180/pi,'Z'))
    else:m.box(p,(w,w,w),rng.choice([12,3,6,9,9,5]))
m.done('Ice dust',c=stars)
softboxes(beams)
# Every sung accent summons a section of a stave. The crossing has no vertical support.
for j in range(-2,21):
    f=j*27.692+1
    if 124<=f<=354:continue
    m=Mesh()
    for sg in [-1,1]:
        fr=basis(f,sg)
        if f>372 and sg<0:continue
        def w(x,h):return world(fr,x,h)
        m.bar(w(-2.818,-.181),w(2.818,-.181),.268,27)
        m.bar(w(-2.847,-.311),w(2.847,-.311),.141,31)
        for side in [-1,1]:
            x=side*2.74
            m.bar(w(x,-.36),w(x,2.21),.131,27)
            m.bar(w(x,.241),w(x,1.824),.148,21 if sg>0 else blue)
            m.cylinder(w(x,1.84),w(x,2.23),.244,27,12,.18,cap=7)
            m.cylinder(w(x,1.915),w(x,2.114),.266,flame if sg==1 else lagoon,14,.222)
            if f>371 and sg>0:
                m.bar(w(x,-.37),w(x,-2.828),.153,27)
                m.bar(w(x,2.187),w(x,4.711),.163,27)
                m.bar(w(x,3.496),w(.38*side,4.631),.13,27)
        if f>371 and sg>0:m.bar(w(-2.81,4.691),w(2.81,4.691),.17,27)
    m.done('Sleeper | %02d'%(j+3),c=beams)
# Two hand-folded letters leave from different rows. These do not share a track.
def foldBird(sg,material):
    mt=red if sg>0 else blue
    edge=8 if sg>0 else 5
    p=Mesh()
    for side in [1,-1]:
        nose=V((0,1.671,.036))
        root=V((0,-.816,-.449))
        cross=V((.196*side,-1.33,.006))
        outer=V((1.638*side,-1.427,.174))
        tip=V((.825*side,.157,.127))
        end=V((1.448*side,-1.194,.409))
        p.prism([root,nose,cross],(.014*side,0,0),27,mt)
        p.prism([nose,cross,outer,tip],(0,0,.009),27,material)
        p.prism([tip,outer,end],(0,0,.012),27,mt)
        for u,v in [(cross,outer),(outer,tip),(tip,nose),(cross,nose)]:p.bar(u,v,.013,mt)
        for j in range(8):
            x=(j+.117)/8;y=(j+.622)/8
            k=V((0,0,.017))
            p.face([mixv(mixv(cross,nose,t),mixv(outer,nose,t),w)+k for t,w in ((.023,x),(.023,y),(.082,y+.052),(.082,x+.052))],edge if j%2==0 else 11)
        # Coloured face at the tip
        p.face([nose+Z*.015,mixv(nose,tip,.267)+Z*.015,mixv(nose,cross,.145)+Z*.015],mt)
    p.cylinder((0,-.661,-.182),(0,-.981,-.297),.081,7,8)
    ob=p.done('Envelope | '+('red' if sg>0 else 'blue'),c=birds)
    ob.rotation_mode='QUATERNION'
    return ob
planes=[]
def planeTime(f,sg):
    if sg>0:return f+1.426*sin(.114*f)
    return f+20.281+5.78*cos(f*pi/18.461)
def bird(f,sg):
    z=planeTime(f,sg)
    h,u,v,n=basis(z,sg)
    y=.268*sin(f*.094)+.25*sin(.025*f+sg)
    rise=1.182+.248*sin(f*.145+sg)+.417*smooth(f,119,174)
    return h+y*u+rise*n,u,v,n
for sg in (1,-1):
    p=foldBird(sg,leaf if sg==1 else opal)
    prev=None
    for f in range(-1,446):
        h,u,v,n=bird(f,sg)
        q=Matrix((u,v,n)).transposed().to_quaternion() @ Quaternion((0,1,0),rad(12*math.cos(f*.083))) @ Quaternion((1,0,0),rad(4*sin(f*.171)))
        if prev and q.dot(prev)<0:q.negate()
        prev=q.copy();p.location=h;p.rotation_quaternion=q
        p.keyframe_insert('location',frame=f+zero);p.keyframe_insert('rotation_quaternion',frame=f+zero)
    planes.append(p)
    # A line caught in the wind, made of changing cross sections of the wing's history.
    length=68
    host=obj('Streamer',c=birds)
    pieces=[]
    for j in range(0,length):
        y1=j+.67;y2=j+1.79
        box0=Mesh()
        r0=(.036+(.029 if sg==1 else .062))*(1-.82*j/length)
        box0.box((0,0,0),(r0,1,r0*.635),flame if sg>0 else lagoon)
        piece=box0.done('Trail %02d'%j,host,birds)
        piece.rotation_mode='QUATERNION'
        pieces.append(piece)
    # Bake the streamer as an array of independently rotated tiny rods.
    mat0=[]
    for j in range(-79,454):
        h,u,v,n=bird(j,sg)
        mat0.append(h-v*1.162+n*(.124*sin(.331*j)))
    for j,piece in enumerate(pieces):
        previous=None
        for f in range(-1,446,3):
            p0,p1=mat0[f-j+79],mat0[f-j+78]
            d=p1-p0
            q=d.to_track_quat('Y','Z')
            if previous and previous.dot(q)<0:q.negate()
            previous=q.copy()
            piece.location=mixv(p0,p1,.5);piece.scale=(1,d.length+.065,1)
            piece.rotation_quaternion=q
            for prop in ('location','scale','rotation_quaternion'):piece.keyframe_insert(prop,frame=f+zero)

def cameraLoc(f,sg,east,up,along):
    return world(basis(f,sg),east,up,along)
def flight(f,sg,east,up,along):
    return world(bird(f,sg),east,up,along)
def both(f):return Y*((f-meet)*dy)
plan=[
 (0,'A  |  Through the puncture',(34,18),(-15,24)),
 (28,'B  |  Other measure',(43,27),(21,-12)),
 (55,'C  |  Advancing',(23,17),(-21,36)),
 (96,'D  |  In between',(18,29),(11,-72)),
 (128,'E  |  Loose ends',(34,25),(26,9)),
 (166,'F  |  Constellation',(39,44),(11,-3)),
 (194,'G  |  They only seem to meet',(56,32),(4,-18)),
 (253,'H  |  The empty distance',(23,14),(42,9)),
 (276,'I  |  Reach',(28,38),(-18,13)),
 (319,'J  |  Beyond the glass',(26,18),(-6,-16)),
 (361,'K  |  Faster',(37,17),(45,5)),
 (388,'L  |  The last stave',(20,31),(-18,5)),
 (415,'M  |  Bridge',(27,18),(8,0))]
for i,row in enumerate(plan):
    begin,name,lens,bank=row
    def travel(absf,t):
        f=absf-zero
        u=brake(t,.31,.161);v=1-u
        r=bird(f,1)[0];b=bird(f,-1)[0]
        if i==0:
            p=flight(f,1,.576-2.22*u,2.88-1.26*u,-1.333-6.119*u)
            target=mixv(r,center(f+18,1),.411*u)
        if i==1:
            p=flight(f,-1,4.02-6.617*u,2.253,-6.59+1.101*u);target=b+Y*.395
        if i==2:
            p=flight(f,1,-1.108,2.358+.32*sin(pi*u),-5.606+1.071*u);target=mixv(r,center(f+24,1),.156+.324*u)
        if i==3:
            p=both(f)-Y*(6.57+11.913*u)+Z*.8;target=both(f)+Y*6.122
        if i==4:
            p=r+V((2.2+11*u,-7+1.02*u,2.65+4.27*u))
            target=mixv(r,b,.107*u+.02)
        if i==5:
            p=V((42-5*u,-26+14*u,14-11*u));target=mixv(both(f+4),V((0,0,0)),.26+.39*u)
        if i==6:
            # X view holds for the sightline crossing then moves into a deep three-quarter shot
            theta=rad(72*ease(norm(f,208,253),2))
            p=V(((54-34*u)*cos(theta),-(54-34*u)*sin(theta),1.45-6.54*u))
            target=mixv(V((.03,.23,.48)),both(f),.58*u)
        if i==7:
            p=both(f)-Y*(11.243-6.081*u)+Z*.349
            target=mixv(r,b,.49+.28*u)+Y*2.12
        if i==8:
            p=V((43.511,dy*(f-meet)-4+10*u,3.62))
            target=both(f)+Z*(-2.12+4.59*u)
        if i==9:
            p=flight(f,-1,-2.113,1.61,-6.228+2.43*u);target=b+Y*.477
        if i==10:
            p=flight(f,1,4.531-5.1*u,2.241+.45*u,-7.732+3.6*u);target=r
        if i==11:
            p=flight(f,1,-1.706+3.06*u,1.252,-5.448+1.843*u);target=r+Y*.56
        if i==12:
            p=both(f)+V((-.71+.77*u,-3.238+5.791*u,-1.567+.45*u));target=both(f)+V((0,5.427,-1.507))
        return p,target,mix(*bank,u),mix(*lens,u)
    camera(name,zero+begin,zero+plan[i+1][0] if i+1<len(plan) else end,travel,1)
def loc(f):
    pts=[]
    for p in planes:
        for v in [(0,.479,.044),(-1.604,-1.461,.169),(1.604,-1.461,.169),(0,-.901,-.282)]:
            pts.append(project(s,p,v))
    return [s.camera.name[:1],*pts]
if a.mode=='Plates':
    sep=[paint('Ink '+str(i),t)for i,t in enumerate(['FF0000','00FF00','0000FF','000000'])]
    for o in s.objects:
        if o.type!='MESH':continue
        j=o.users_collection[0];mt=sep[0 if j==birds else 1 if j==scrolls else 2 if j in (wires,sockets,beams) else 3]
        o.data.materials.clear();o.data.materials.append(mt)
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(0.,0.,0.,1.)
    s.cycles.max_bounces=0
render(s,a,loc)
