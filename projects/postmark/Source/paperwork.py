"""Postal objects: folded and hinged envelopes with scalloped stamps. All materials from atelier."""
from atelier import *
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def postlogo(b,x,y,z,size,m):
    for k in (0,.38):b.box((x,y,z+size*k),(1.32*size,.002,size*.145),m)
    b.box((x,y,z-size*.383),(size*.173,.002,.77*size),m)
def trim(b,x0,x1,z0,z1,y=0,h=.043,n=20,s=True,ex=0):
    # Alternate diagonal airmail slashes with narrow unprinted spaces
    w=(x1-x0)/n
    for j in range(n):
        x=x0+w*j;m=28 if (j+ex)%2==0 else 26
        p=[(x,y,z0),(x+w*.594,y,z0),(x+w*.594+h,y,z1),(x+h,y,z1)]
        if not s:p=[(z,y,x)for x,y,z in p[::-1]]
        b.face(p,m)
def decal(b,x,z,r,y):
    # A feather engraved as fourteen individually shaped barbs on a perforated stamp
    n=9;pts=[]
    for side in range(4):
        for j in range(n*6):
            theta=(j%6)/6*pi
            p=(1-.096*sin(theta),-1+2*(j/(n*6)))
            dx,dz=[p,(-p[1],p[0]),(-p[0],-p[1]),(p[1],-p[0])][side]
            pts.append((x+dx*r,y,z+dz*r))
    b.face(pts,3);b.box((x,y-.003,z),(1.674*r,.004,1.674*r),28)
    for s in (-1,1):
        b.box((x+.765*r*s,y-.006,z),(.016*r,.002,1.54*r),3)
        b.box((x,y-.006,z+.765*r*s),(1.548*r,.002,.016*r),3)
    for j in range(14):
        q=j/14
        x1=-.518+.65*q;z1=-.485+.802*q
        x2= .022+.613*q;z2= .608-(1.-q)**1.66*.955
        midx=x1*.44+x2*.56;midz=z1*.5+z2*.5-.071
        b.face([(x+u*r,y-.01,z+v*r) for u,v in [(x1,z1),(midx,midz-.023),(x2,z2),(midx,midz+.012),(x1,z1+.039)]],3)
    b.bar((x-.567*r,y-.011,z-.542*r),(x+.154*r,y-.011,z+.377*r),r*.031,3)
def mailplane(body,flap,detailed=True,natural=False,hue=22,seal=True):
    x,z=1.8,.982
    b=body
    b.box((0,0,0),(2*x,.038,2*z),hue)
    # Lower envelope flap. Front faces viewer on negative Y.
    b.face([(-1.78,-.022,-.967),(1.78,-.022,-.967),(1.537,-.022,-.704),(0,-.022,.186),(-1.537,-.022,-.704)],hue)
    for sg in [-1,1]:
        b.bar((0,-.025,.177),(1.758*sg,-.025,-.887),.0068,25)
        b.bar((0,-.025,.169),(1.758*sg,-.025,-.895),.007,3)
    if detailed:
        for j in [-1,1]:
            b.box((1.675*j,.025,0),(.007,.003,1.61),25)
            b.box((0,.025,j*.807),(3.35,.003,.007),25)
    # Two score lines on the reverse, for an editable addressee
    for z0 in (-.127,-.359):b.box((-.12,.023,z0),(1.911,.004,.007),23)
    if seal:postlogo(b,.02,.033,.289,.318,28)
    for y in [-.031,.031]:
        trim(b,-1.783,1.752,-.975,-.901,y,.055,22)
        trim(b,-.891,.844,1.726,1.79,y,.038,11,False,1)
        trim(b,-.891,.844,-1.791,-1.722,y,.038,11,False,0)
        if y>0:trim(b,-1.783,1.752,.901,.975,y,.055,22)
    # Folded triangular part is centred at the hinge instead of its centroid.
    tri=[(-1.80,0,0),(-1.681,0,-.205),(0,0,-1.036),(1.681,0,-.205),(1.8,0,0)]
    flap.prism(tri,(0,-.013,0),22,22)
    for i in range(4):flap.bar(V(tri[i])-Y*.016,V(tri[i+1])-Y*.016,.009,23)
    trim(flap,-1.783,1.752,-.081,-.007,-.021,.055,22)
    if detailed and seal:
        decal(flap,1.442,-.272,.171,-.031)
        decal(b,-1.426,.661,.174,.048)
    elif seal:flap.box((1.427,-.025,-.253),(.248,.016,.248),28)
def letter(name,c,par=None,detail=True,seal=True):
    root=obj(name,None,par,c)
    b=Mesh();fl=Mesh();mailplane(b,fl,detail,seal=seal)
    carrier=b.done(name+' | carrier',root,c)
    hinge=fl.done(name+' | fold line',root,c)
    hinge.location=(0,-.045,.983)
    return root,hinge,carrier
def icon():
    m=Mesh()
    m.box((0,0,0),(3.6,.063,1.964),22)
    for sign in [-1,1]:
        m.bar((1.782*sign,-.039,.96),(0,-.039,-.075),.043,25)
        m.bar((1.782*sign,-.039,-.96),(.911*sign,-.039,.451),.014,23)
        for j in range(9):
            p=-1.749+.384*j
            m.face([(p,-.053,.967*sign),(p+.141,-.053,.967*sign),(p+.216,-.053,.887*sign),(p+.075,-.053,.887*sign)],8 if j%2 else 26)
    m.box((1.447,-.055,.598),(.439,.021,.438),28)
    postlogo(m,1.45,-.074,.615,.19,3)
    postlogo(m,0,.049,.124,.48,13)
    return m
def foldedwing(name,c,par,m1=22,m2=24,spine=28):
    b=Mesh()
    a=(0,-1.76,0);h=(0,.4,-.43);l=(0,1.6,.0)
    for s in (-1,1):
        tip=(1.34*s,1.31,.343);corner=(.178*s,1.32,.073);fold=(.422*s,-.153,.04)
        b.face([a,tip,corner],m1)
        b.face([a,corner,h],m2)
        b.face([h,l,corner],m2)
        b.bar(a,corner,.013,spine)
        b.bar(a,tip,.018,spine)
        b.bar(corner,tip,.015,3)
        b.face([(.811*s,.821,.22),(.933*s,.822,.25),(.89*s,.983,.26),(.756*s,.982,.219)],28)
    return b.done(name,par,c)

