"""Platform and five-way strips projected into the sight line of the musical box."""
from printshop import *
from paperwork import postlogo
def station(c,overlay,enamel,paper,flames,zero):
    xmid=3.456
    b=Mesh()
    # A miniature carriage under a hinged soundboard, with the same numbers and steady tail lights
    for sg in [-1,1]:
        x=4.156*sg
        b.box((x,-3.726,-1.718),(.71,2.78,1.768),enamel)
        b.box((x+sg*.272,-3.726,-1.721),(.236,2.57,1.318),21)
        for j in range(2):
            y=-4.24+j*1.067
            b.box((x+sg*.359,y,-1.687),(.106,.972,.938),27)
            b.box((x+sg*.384,y,-1.649),(.079,.885,.768),34)
            b.box((x+sg*.407,y,-1.257),(.031,.856,.074),19)
            b.box((x+sg*.434,y,-1.689),(.024,.046,.851),27)
        for y in [-2.707,-4.969]:
            for z in (-.989,-2.399):
                b.cylinder((x+sg*.301,y,z),(x+sg*.437,y,z),.082,33,10)
        for y in [-5.313,-4.963,2.873]:
            b.cylinder((x,y,-.796),(x,y,-3.214),.102,33,18)
        b.box((x,-4.114,-2.966),(.907,3.077,.67),28)
        b.box((x,-4.114,-3.236),(.951,3.563,.172),33)
        b.box((x+sg*.49,-4.175,-2.987),(.039,3.212,.076),3)
    b.box((0,-3.89,-3.274),(8.096,3.842,.302),27)
    b.box((0,-5.197,-1.707),(8.573,.29,1.891),21)
    for z in [-.82,-2.575]:b.box((0,-5.357,z),(8.811,.093,.13),33)
    for z in [-1.016,-2.389]:b.box((0,-5.357,z),(8.763,.031,.049),3)
    b.box((0,-5.483,-2.984),(9.319,.727,.399),27)
    for sg in [-1,1]:
        x=sg*2.079
        b.box((x,-5.368,-1.657),(2.229,.082,1.047),27)
        b.box((x,-5.418,-1.664),(2.064,.022,.897),34)
        b.box((x,-5.439,-1.279),(2.066,.031,.079),19)
        for j in range(3):
            b.box((x-.925+.911*j,-5.466,-1.662),(.053,.051,.891),27)
        for z in [-1.431,-1.903]:
            b.cylinder((sg*3.763,-5.369,z),(sg*3.763,-5.527,z),.244,33,24,.199,cap=17)
            b.cylinder((sg*3.763,-5.527,z),(sg*3.763,-5.601,z),.148,3,24,.143,cap=4 if z<-1.5 else 6)
        for j in range(5):b.box((sg*(1.22+j*.355),-5.863,-2.948),(.131,.039,.172),31)
        b.box((sg*4.01,-5.596,-3.354),(.616,.384,.299),31)
    postlogo(b,0,-5.403,-1.677,.938,3)
    for i in range(36):
        x=(i-17.5)*.192
        b.box((x,-5.871,-3.),(.121,.025,.128),flames[i])
    b.done('5  |  Train with no passenger',c=c,bevel=.015)
    # Carpeted plinth. Run a brass rod along the punched margin.
    m=Mesh()
    for sg in [-1,1]:
        for j in range(62):
            x=sg*(1.715+j%2*.54)
            h=-35+1.412*j
            if not j%2:m.box((0,h,-4.156),(7.4,.319,.31),27)
        x=sg*2.879
        m.box((x,-3.,-3.791),(.31,102.,.461),20)
        m.box((x,-3.,-3.563),(.369,102.,.071),33)
        m.box((x,-3.,-3.552),(.183,102.,.087),30)
        for y in (-3.617,.964):
            m.cylinder((x-.344,y,-3.188),(x+.416,y,-3.188),.411,27,20,cap=33)
    m.done('6  |  Two lines under every beat',c=c)
    # The two ends of the score escape, following different curves.
    for sg in (-1,1):
        m=Mesh()
        def strip(t,u,w=0):
            distance=t*71
            phi=sin(t*10.66)*.43
            rise=smooth(t,0,.21)
            x=sg*(1.892+7.16*rise+5.04*rise*sin(t*18.9))
            y=distance
            z=2.71+rise*(sg*5.46*sin(t*14.71)+2.55+4.29*cos(t*14.166))
            beta=sg*rise*4.75*cos(11.313*t)
            return V((x+u*cos(beta)-w*sin(beta),y,z+u*sin(beta)+w*cos(beta)))
        for j in range(280):
            t=j/280;k=(j+1)/280
            # Narrower after the spool to leave sky between the two lines
            for u,v,mt,z in [(-1.844,1.844,paper,0),(-1.723,-1.667,13,.021),(1.667,1.723,13,.021)]+[(l*.467-.012,l*.467+.012,11 if sg>0 else 17,.021)for l in range(-2,3)]:
                m.face([strip(t,u,z),strip(t,v,z),strip(k,v,z),strip(k,u,z)],mt)
            if j%5==1:
                for u in [-1.513,1.513]:
                    m.cylinder(strip(t,u,-.018),strip(t,u,.032),.081,0,10)
            if not j%4:
                u=sin(j*.874+sg)*.959
                m.cylinder(strip(t,u,-.022),strip(t,u,.037),.218,11 if sg>0 else 8,12)
        ob=m.done('7  |  Unspooled music',c=overlay)
        for ix in range(-1,465,8):
            pin(ob,zero+ix,r=(.65*sin(ix*.032),sg*2.47*sin(ix*.013),sg*2.228*cos(ix*.0193)))
    # False stars in a void behind the paper
    m=Mesh()
    rng=random.Random(217)
    for j in range(1887):
        t=rng.uniform(-pi,pi)
        d=rng.uniform(27,81)
        z=rng.uniform(-47,47)
        if j%9==0:sparkle(m,at(t,d,z),rng.uniform(.087,.641),rng.choice([6,9,3,7]),.082,1.4,M=roll(t*180/pi,'Z'))
        else:
            p=at(t,d,z)
            m.face([p+tangent(t)*u+Z*k for u,k in [(.047,-.041),(.039,.042),(-.044,.036),(-.038,-.042)]],rng.choice([6,3,10,5,11,17,9]))
    m.done('8  |  Black velvet',c=overlay)
