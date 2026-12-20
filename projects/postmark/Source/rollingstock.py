"""An imaginary two-car winter mail train. Geometry only, measurements in metres."""
from atelier import *
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def badge(b,loc,sc=.2,m=3):
    x,y,z=loc
    for a in (0,.38):b.box((x,y,z+a*sc),(1.25*sc,.012,.18*sc),m)
    b.box((x,y,z-.39*sc),(.21*sc,.012,.73*sc),m)
def coach(name,c,lead=True,lights=True):
    shell=Mesh();detail=Mesh();front=Mesh();glass=Mesh();mech=Mesh();roof=Mesh();steel=Mesh()
    root=obj(name,c=c)
    def latch(b,x,y,z,w,m=30):
        b.cylinder((x-w,y,z),(x+w,y,z),.017,m,8)
        for xx in [x-w,x+w]:b.bar((xx,y,z),(xx,y+.064,z),.035,m)
    def pane(b,x,y,z,w,h,m,t=.015):b.box((x,y,z),(w,t,h),m)
    # Fluted steel extrusion with a convex roof. Side wall ends just outside the shoe beams.
    profile=[(-1.37,.87),(-1.456,1.04),(-1.456,3.18),(-1.419,3.33),(-1.28,3.46),(-.95,3.55),(-.55,3.585),(0,3.6),(.55,3.585),(.95,3.55),(1.28,3.46),(1.419,3.33),(1.456,3.18),(1.456,1.04),(1.37,.87)]
    shell.prism([(x,.03,z)for x,z in profile],(0,15.5,0),20,20)
    for sign in [-1,1]:
        def side(x,y,z,w,h,m,t=.015):
            detail.box((x*sign,y,z),(t,w,h),m)
        side(1.46,7.78,2.18,15.53,2.04,22)
        side(1.473,7.78,1.41,15.54,.49,21)
        for z,h,m in [(3.17,.08,27),(3.1,.042,21),(1.71,.05,17),(1.75,.018,24),(1.16,.033,30),(1.095,.031,29),(.97,.027,31)]:
            side(1.489,7.77,z,15.54,h,m)
        # Four banks of triple windows separated by recessed double doors
        for i,y0 in enumerate([1.5,5.67,9.84,14.01]):
            for j in range(3):
                y=y0+(j-1)*.9
                side(1.495,y,2.428,.86,1.055,27)
                side(1.509,y,2.43,.796,.969,30)
                side(1.52,y,2.43,.75,.916,34 if (j+i)%3 else 20)
                # Reflection strips and warm light from an empty car
                for dz,width,h,m in [(.39,.701,.055,6),(.195,.74,.024,24),(.156,.735,.024,0),(-.32,.71,.035,17)]:
                    side(1.532,y,2.43+dz,width,h,m)
                jsh=sign*(1.535+.0004*j)
                top=min(.41,.31+sin(i*2.3+j*5)*.1)
                glass.face([(jsh,y-.35,z)for z in [2.35,2.43+top]]+[(jsh,y+.36,2.43+top),(jsh,y+.36,2.715)],26)
                side(1.547,y+.17,2.72,.026,.21,1)
                for k in [.2,.35]:side(1.54,y-k,2.12,.013,.25,31)
            if i==3:continue
            z=y0+2.085
            side(1.50,z,2.067,1.39,2.02,27)
            for ls in (-1,1):
                y=z+ls*.329
                side(1.515,y,2.1,.619,1.93,23)
                side(1.526,y,1.55,.603,.67,20)
                side(1.537,y,1.46,.618,.4,21)
                side(1.534,y,2.438,.5,.802,0)
                side(1.547,y,2.438,.438,.736,34)
                side(1.559,y,2.746,.383,.03,6)
                side(1.562,y-ls*.19,2.01,.035,.15,30)
                side(1.561,y,1.729,.602,.028,22)
            side(1.53,z,1.051,1.43,.089,31)
            side(1.554,z,3.036,.168,.068,8)
        for y in (2.98,7.16,11.31):
            for j in range(3):side(1.543,y+j*.059,1.91,.027,.127,27)
        for z in (3.28,3.333):side(1.453,7.77,z,15.06,.038,30)
    # Windowless utility end
    pane(front,0,15.55,2.13,1.09,2.4,27,.25)
    pane(front,0,15.69,2.13,.79,2.2,31,.02)
    if lead:
        pane(front,0,-.01,2.173,2.892,2.125,21,.102)
        pane(front,0,-.075,2.515,2.862,1.31,20,.049)
        pane(front,0,-.105,1.765,2.879,.165,22)
        pane(front,0,-.11,1.658,2.882,.025,29)
        pane(front,0,-.102,1.054,2.832,.06,24)
        for x,w,m in [(-.949,.815,34),(.949,.815,34),(0,.83,34)]:
            pane(front,x,-.126,2.51,w+.094,1.19,27)
            pane(front,x,-.145,2.51,w+.041,1.135,30)
            pane(front,x,-.17,2.505,w,1.085,m)
            pane(glass,x,-.182,2.949,w-.05,.048,6 if lights else 11)
            pane(glass,x,-.183,2.064,w-.075,.097,27)
            pane(glass,x,-.193,2.131,w-.075,.023,26)
            for a1,a2 in [(-.42,.5),(-.33,.25)]:
                y=-.192
                glass.face([(x+a1*w,y,2.864),(x+(a1+.04)*w,y,2.864),(x+(a1+.04+a2)*w,y,2.2),(x+(a1+a2)*w,y,2.2)],23 if a2>.3 else 26)
            if x:
                for y,m in [(-.24,27),(-.253,24)]:
                    detail.bar((x-.25,y,2.013),(x+.085,y,2.504),.032 if m==27 else .012,m)
                detail.bar((x+.083,-.26,2.217),(x+.155,-.26,2.8),.038,0)
                detail.cylinder((x-.25,-.23,2.013),(x-.25,-.285,2.013),.051,30)
        # Copper destination board with the single post symbol
        pane(front,0,-.159,3.342,.943,.348,20,.20)
        pane(front,0,-.275,3.342,.884,.29,29)
        pane(front,0,-.289,3.342,.8,.238,0)
        badge(front,(0,-.302,3.352),.126,6)
        for sign in (-1,1):
            x=sign*1.06
            for j in range(3):pane(front,sign*(.16+.058*j),-.3,3.348,.026,.10,17)
            for z,r in [(1.483,.124),(3.309,.101)]:
                for dep,h,pr,m in ((-.287,.097,1.39,27),(-.32,.04,1.27,30),(-.361,.05,.94,7 if lights else 14),(-.365,.01,.66,7 if lights else 4)):
                    front.cylinder((x,dep+h,z),(x,dep,z),r*pr,m,24)
            pane(front,.37*sign,-.117,1.405,.035,.64,27)
            pane(front,.397*sign,-.121,1.366,.018,.565,30)
            for j in range(5):
                pane(front,sign*.7,-.131,1.249+.072*j,.258,.028,0)
            for j in range(7):
                front.cylinder((sign*1.36,-.114,1.22+j*.205),(sign*1.36,-.142,1.22+j*.205),.015,30,6)
            latch(steel,.586*sign,-.215,1.879,.15)
            latch(steel,.745*sign,-.215,1.109,.242)
        pane(front,0,-.153,1.518,.687,.684,28)
        badge(front,(0,-.182,1.545),.308,3)
        # signal leads and coupling socket 
        mech.bar((0,.53,.8),(0,-.716,.8),.23,27)
        for k in (.27,.11,-.05):mech.cylinder((0,k,.8),(0,k-.09,.8),.27,31,14)
        mech.box((0,-.72,.8),(.48,.21,.295),23);mech.box((0,-.845,.8),(.176,.088,.182),0)
        for sign in (-1,1):
            for j in range(2):
                x=sign*(.57+j*.28)
                mech.cylinder((x,-.02,1.03),(x,-.208,1.03),.052,31)
                prev=None
                for k in range(12):
                    t=k/11
                    p=(x+t*sign*.31,-.193-sin(pi*t)*.24,1.03-.53*sin(t*pi)-.19*t)
                    if prev:mech.cylinder(prev,p,.034,27 if k not in [1,10] else 29,7)
                    prev=p
            mech.box((sign*1.148,-.152,.585),(.518,.12,.45),23,roll(-6,'X'))
            mech.box((sign*1.148,-.22,.615),(.511,.034,.085),20)
    # Wheels, tread and springs, undercarriage. Axles deliberately visible at low angles.
    mech.box((0,7.784,.858),(2.41,15.6,.36),27)
    for track in [2.36,13.2]:
        for dz in (-.84,.84):
            t=track+dz
            mech.cylinder((-1.167,t,.4),(1.167,t,.4),.109,31)
            for sg in (-1,1):
                for offset,r,d,m in [(.71,.418,.032,30),(.813,.389,.168,23),(.932,.335,.097,27),(.996,.178,.045,31),(1.048,.12,.045,30)]:
                    mech.cylinder(((offset-d*.5)*sg,t,.397),((offset+d*.5)*sg,t,.397),r,m,24)
                mech.box((1.148*sg,t,.424),(.217,.324,.278),20)
                mech.cylinder((1.24*sg,t,.436),(1.267*sg,t,.436),.077,30,10)
        for sg in (-1,1):
            x=1.115*sg
            mech.box((x,track,.58),(.267,2.29,.218),23)
            mech.box((x,track,.442),(.313,.938,.193),27)
            for ck in (-.263,.263):
                for j in range(4):
                    mech.cylinder((x,track+ck,.485+j*.089),(x,track+ck,.537+j*.089),.185,31,10)
            mech.box((x,track,.198),(.175,1.21,.106),20)
    for y in [4.9,6.6,8.3,9.94]:
        for sg in (-1,1):
            mech.box((sg*.652,y,.482),(1.093,1.529,.567),20)
            mech.box((sg*1.212,y,.468),(.048,1.431,.408),23)
            for j in range(7):mech.box((sg*1.24,y-.472+j*.156,.497),(.032,.057,.319),27)
    for sign in (-1,1):
        roof.bar((sign*1.086,.18,3.557),(sign*1.086,15.405,3.557),.042,30)
        for k in range(10):
            roof.box((sign*1.247,.344+k*1.602,3.486),(.217,.056,.08),23)
    for y in (2.115,6.06,11.09,13.23):
        roof.box((0,y,3.612),(1.53,1.72,.102),23)
        roof.cylinder((0,y,3.658),(0,y,3.74),.634,30,24)
        roof.cylinder((0,y,3.738),(0,y,3.756),.55,27,24)
        for k in range(8):
            roof.box((0,y,3.76),(.982,.022,.021),23,roll(k*22.5,'Z'))
    # Double-arm diamond pantograph
    y=8.37
    for side in (-.505,.505):
        for dz in (-.773,.773):
            for k in range(3):
                roof.cylinder((side,y+dz,3.59+.052*k),(side,y+dz,3.627+.052*k),.089,24,8)
        roof.bar((side,y-.76,3.8),(side,y+.76,3.8),.056,30)
        for sg in (-1,1):
            for p,q in [((side,y+sg*.213,3.802),(side,y+sg*1.062,4.217)),((side,y+sg*1.062,4.217),(side,y+sg*.145,4.94))]:
                roof.bar(p,q,.055,30)
    for sg in (-1,1):
        roof.bar((-.898,y+sg*.162,4.978),(.898,y+sg*.162,4.978),.066,31)
    for m,n in [(shell,'Shell'),(detail,'Livery / doors'),(glass,'Window reflections'),(mech,'Axles / underfloor'),(front,'Cab lamps and plate'),(roof,'Roof and pantograph'),(steel,'Grab irons')]:
        if m.f:m.done(name+' | '+n,root,c)
    return root

