"""Twin Sun Cistern of the Whitewater Canyon, original Blender model in metres.
The fish mouths open towards +Z at (±31,102,65). Run with
tools/world_tour_blender.ps1 -Model falls_citadel.
"""
from math import sin, cos, pi, tau, radians, sqrt, hypot
from pathlib import Path
from random import Random
import sys
import struct
import json

import bpy
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import Frame, face, join

QA = geo.ROOT/'artifacts/grand-prix/world-tour/qa/falls_citadel'
ART = geo.ROOT/'godot/art/falls'
R = Random(43082)
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
INK, SLATE, EARTH, REDROCK = '16223F','524961','975B44','AE6C4A'
SHADOW, OCHRE, SAND, WALL, CREAM, LIGHT = '945238','BC8058','D89C69','E7BC86','F7D69D','FFF1D0'
MILK, IVORY = 'FFF8E5','FFE3AA'
NAVY, LAPIS, BLUE, AZURE, SKY = '0D225C','143993','2567CF','2297D8','74DBF6'
BROWN, RUST, COPPER, GOLD, LEMON, GLOW = '7C3927','B36320','E28B27','FFB71D','FFE26D','FFF79B'
MALACHITE, MINT, TURQ, TEAL, WATER = '14495A','64DAC8','2AAEAA','1D7777','4BE0E9'
MAGENTA, ROSE, CHERRY, ORANGE, VERMILION = 'AE1554','FF557F','EC163E','FC740E','CE3512'
IVY, LEAF, SUNLEAF, CITRUS = '14513C','478529','A9BA23','FED741'
BARK='724435'
METALS={COPPER,GOLD,LEMON,RUST}
GLAZE={NAVY,LAPIS,BLUE,AZURE,SKY,MINT,TURQ,TEAL,MALACHITE}
STAGES={}
MOUTHS=[(-31.,102.,65.),(31.,102.,65.)]

def at(f, angle, radius, y=0.):
    return f.offset(y=y,yaw=angle).offset(z=radius)

def path(f, points, radius, color, n=6):
    p=[V(v) for v in points]
    rings=[]
    for k,q in enumerate(p):
        t=(p[min(k+1,len(p)-1)]-p[max(k-1,0)]).normalized()
        if k:
            u=(u-t*t.dot(u)).normalized()
        else:
            u=(X if abs(t.x)<.86 else Z).cross(t).normalized()
        v=t.cross(u)
        w=radius[k] if isinstance(radius,tuple) else radius
        ring=[f.v(*(q+(u*cos(a*tau/n)+v*sin(a*tau/n))*w)) for a in range(n)]
        if k: join(rings[-1],ring,color)
        rings.append(ring)
    face(rings[0][::-1],color)
    face(rings[-1],color)

def strip(f,p,spread,normal,c1,c2):
    a,b,c=map(V,p)
    s,n=V(spread),V(normal)
    mid=[f.v(*q) for q in (a,b-s,c,b+s)]
    front=f.v(*(b+n))
    back=f.v(*(b-n*.32))
    for i in range(4):
        face([mid[i-1],mid[i],front],c1 if i<2 else c2)
        face([mid[i],mid[i-1],back],c2)

def roundel(f,width,depth,dye,n=16):
    f.prism([(width*sin(tau*i/n),width*cos(tau*i/n)) for i in range(n)],0,depth,dye,EARTH)

def reed(f,h,r,mode=0):
    """Reeded tapered column with alternating blue and white marble channels."""
    f.lathe(12,(0.,r*1.35),[(.12*r,r*1.39,SHADOW),(.38*r,1.38*r,WALL),(.51*r,1.21*r,IVORY),
            (.7*r,1.18*r,OCHRE),(.94*r,1.09*r,CREAM),(.98*r,r,BLUE),
            (h-r*1.48,.77*r,[WALL,CREAM,IVORY,WALL,SAND]),(h-r*1.36,.99*r,IVORY),
            (h-r*1.13,r,LAPIS),(h-r*1.02,.9*r,GOLD),
            (h-.84*r,.87*r,SAND),(h-.4*r,1.24*r,CREAM),(h-.27*r,1.44*r,WALL),
            (h-.07*r,1.47*r,OCHRE),(h,1.48*r,LIGHT)])
    for k in range(6):
        g=f.offset(yaw=tau*k/6)
        g.box(0,h-.035*r,r,.65*r,.19*r,.64*r,CREAM)
        if mode:
            g.prism([(-.11*r,1.2*r),(-.069*r,h-1.8*r),(.069*r,h-1.8*r),(.11*r,1.2*r)],
                    .72*r,1.01*r,WALL,IVORY)
            strip(g,[(0,h-1.23*r,.89*r),(0,h-.59*r,1.22*r),(0,h-.24*r,1.53*r)],
                  (.36*r,0.,0.),(0,-.02*r,.26*r),IVORY,GOLD if k%2 else CREAM)

def vault(f,rise,spring,half,outer,thickness,highlight):
    """Real wedge voussoirs and an open spandrel above the radiating keystone."""
    n=13
    arch=lambda a,scale: (half*scale*cos(a),spring+rise*scale*sin(a))
    for i in range(n):
        a,b=i*pi/n,(i+1)*pi/n
        depth=thickness+(.48 if i==n//2 else R.uniform(-.05,.05))
        e,f1=arch(a,1.23),arch(b,1.23)
        f.prism([arch(a,1.),e,f1,arch(b,1.)],-thickness,depth,
                GOLD if i==n//2 else [IVORY,WALL,CREAM,WALL,LIGHT][i%5],SAND)
        f.prism([arch(a,1.02),arch(a,1.08),arch(b,1.08),arch(b,1.02)],depth-.03,depth+.09,
                [LAPIS,BLUE,AZURE][i%3] if i!=6 else LEMON,EARTH)
        roof=spring+rise*1.58
        x0=e[0] if i else outer
        x1=f1[0] if i!=n-1 else -outer
        f.prism([e,(x0,roof),(x1,roof),f1],-thickness+.04,thickness-.28,
                [SAND,WALL,OCHRE,WALL,CREAM][(i*3)%5],OCHRE)
        if highlight:
            a0,a1=a+.014,b-.014
            mid=.5*(a+b)
            f.prism([arch(a0,1.13),arch(mid,1.20),arch(a1,1.13),arch(mid,1.09)],
                    depth+.01,depth+.124,NAVY if i%2 else TEAL,COPPER)
    for side in [-1,1]:
        seal=f.offset(x=side*half*.90, y=spring+rise*1.14,z=thickness-.29)
        roundel(seal,rise*.202,.32,GOLD,12)
        roundel(seal.offset(z=.31),rise*.162,.14,LAPIS,12)
        seal.prism([(0,.14*rise),(.074*rise,0),(0,-.14*rise),(-.074*rise,0)],.42,.51,IVORY)
        f.box(side*(half+outer)*.5,spring+rise*.38,0,max(.7,outer-half*1.02),rise*.76,
              thickness*1.75,SAND)

def arcade(f,radius,height,width,n,style=0):
    half=radius*sin(pi/n)
    chord=radius*cos(pi/n)
    span=.775*half
    rise=span*.95
    spring=height-rise*1.58
    for i in range(n):
        theta=tau*i/n
        post=at(f,theta-pi/n,radius)
        r=half*.234
        post.box(0,spring*.13,0,2.76*r,spring*.26,2*width+1.,WALL,SAND)
        post.box(0,spring*.25,0,2.91*r,.36*r,2*width+1.3,IVORY)
        reed(post.offset(y=spring*.25),spring*.75,r,style)
        post.box(0,spring-.41,0,2.89*r,.88,2*width+.46,CREAM)
        vault(at(f,theta,chord),rise,spring,span,half+.08,width,style)

def mosaic(f,r,y,h,n=44):
    """Geometric lapis and turquoise tesserae on the circular reservoir."""
    f.lathe(n,(y,r-.46),[(y+h,r-.46,NAVY)],phase=pi/n)
    width=r*sin(pi/n)
    for i in range(n):
        g=at(f,tau*i/n,r*cos(pi/n),y+h*.5)
        for sign in [-1,1]:
            dy=sign*h*.44
            g.prism([(-width,0),(-width,dy),(width,dy),(width,0),(0,.53*dy)],
                    -.57,.06,[BLUE,LAPIS,AZURE,LAPIS][(i+sign)%4])
        diamond=[(0,-.227*h),(.91*width,0),(0,.227*h),(-.91*width,0)]
        g.prism(diamond,-.5,.24,LEMON,COPPER)
        g.prism([(x*.64,v*.64) for x,v in diamond],.18,.36,TEAL if i%2 else CERULEAN)
    for base in [y,y+h-.34]:
        f.lathe(n,(base,r),[(base+.36,r+.22,COPPER),(base+.56,r+.08,LEMON)])

CERULEAN='399CCA'


def drapery(f,h,w,side,color):
    """Split ribbon tips, a warm border, and a woven contrasting swallow."""
    f.box(0,h*.01,0,w*1.29,.46,.49,BROWN)
    def point(t,u,bias=0.):
        a=sin(t*7.43+side*.6)
        tip=(1.-abs(u))*h*.18*t**4
        return (w*(u*.50+t*t*.22*side+.07*a),-h*t+tip,
                1.4*sin(t*6.15+u*.54)+t*2.42+u*u*.36+bias)
    cols=[-1.,-.91,-.78,-.4,0,.41,.78,.92,1.]
    for i in range(10):
        for j,(a,b) in enumerate(zip(cols,cols[1:])):
            dye=GOLD if j in (1,6) else color
            row=[f.v(*point((i+t)/10.,u)) for t,u in [(0,a),(1,a),(1,b),(0,b)]]
            face(row,dye)
            face([f.v(*point((i+t)/10.,u)) for t,u in [(0,b),(1,b),(1,a),(0,a)]],
                 VERMILION if color==ORANGE else TEAL)
    for mirror in [-1.,1.]:
        shape=[(0,.43),(.22,.37),(.72,.245),(.39,.40),(.18,.477),(.37,.575),(0,.53)]
        bird=[f.v(*point(t,mirror*u,.22)) for u,t in shape]
        face(bird,IVORY)
        face([f.v(*point(t,mirror*u,.22)) for u,t in reversed(shape)],IVORY)

def roof(f,r,h,n,large):
    profile=[(0.,1.),(.045,1.023),(.133,1.015),(.24,.98),(.37,.914),(.49,.812),
             (.58,.715),(.68,.532),(.754,.367),(.84,.227),(.91,.129),(1.,.072)]
    count=n*4
    rims=[]
    for j,(t,d) in enumerate(profile):
        rim=[]
        for i in range(count):
            a=tau*i/count
            radius=d*r*(1.+.034*sin(i*pi/4.)**2)
            rim.append(f.v(radius*sin(a),t*h,radius*cos(a)))
        if j:join(rims[-1],rim,[MALACHITE,TEAL,TURQ,MINT] if j not in (1,9) else GOLD)
        rims.append(rim)
    face(rims[0][::-1],SLATE)
    face(rims[-1],LEMON)
    for i in range(n):
        q=f.offset(yaw=tau*i/n)
        if large:
            path(q,[(0,t*h,d*r) for t,d in profile],r*.017,LEMON if i%2==0 else GOLD,6)
            # Enameled carapace/scallop at the foot of the roof.
            az=pi/n
            p=f.offset(yaw=tau*(i+.5)/n)
            a=sin(az)*r
            strip(p,[(0,.025*h,r*1.05),(0,.129*h,r*1.07),(0,.342*h,.983*r)],
                  (a*.73,0,-.04*r),(0,0,.035*r),AZURE if i%2 else TEAL,LAPIS)
            path(p,[(-a,.05*h,r*1.012),(0,h*.292,r*1.018),(a,.05*h,r*1.012)],.29,GOLD,4)
        else:
            path(q,[(0,t*h,d*r) for t,d in profile[::2]],r*.024,GOLD,4)
    f.lathe(14,(h*.977,r*.105),[(h*1.012,.117*r,COPPER),(h*1.05,.083*r,LEMON),
            (h*1.15,.107*r,GOLD),(h*1.185,.048*r,LEMON),(h*1.36,.008*r,GOLD)])

def verdure(f,length,flowers):
    """Clusters of folded leaves spill over the cornice."""
    for k in range(6):
        x=(k-2.5)*1.46
        steps=R.randint(4,9)
        h=length*R.uniform(.44,1.)
        for i in range(steps):
            t=i/steps
            y=-h*t
            x+=R.uniform(-.55,.55)
            z=R.uniform(.32,1.45)+t*.62
            side=-1 if i%2==0 else 1
            tint=R.choice([IVY,LEAF,SUNLEAF])
            strip(f,[(x,y+.5,z),(x+side*.94,y-.75,z+.37),(x+side*2.,y-2.24,z+.38)],
                    (1.06,side*.53,.1),(0.,.0,.69),tint,LEAF if tint==IVY else SUNLEAF)
            if flowers and (k+i)%3==0:
                c=R.choice([ROSE,MAGENTA,CHERRY])
                strip(f,[(x-.99,y-.9,z+1.),(x,y-.34,z+1.44),(x+.83,y+.7,z+.97)],
                      (.33,-.83,.14),(0.,-.1,.72),c,ROSE)

def porch(f):
    """The western and eastern reservoirs and their paired bell cups."""
    f.lathe(18,(14.,13.5),[(28.,13.7,SAND),(33.,13.28,OCHRE),(33.7,14.,WALL),(37.,13.78,LIGHT),
                  (40.,12.2,WALL),(71.,11.,[CREAM,WALL,SAND]),(73.,12.,IVORY),(75.,12.2,GOLD),
                  (80.,11.,[BLUE,LAPIS,TEAL]),(82.,12.,COPPER),(83.1,12.4,CREAM)])
    f.lathe(12,(83.,6.6),[(111.,6.6,[LAPIS,NAVY,BLUE])])
    for k in range(8):
        g=at(f,k*tau/8,10.,83.)
        reed(g,24.,1.29)
        bow=at(f,(k+.5)*tau/8,9.22,83.)
        bow.box(0,25.,0,7.89,2.36,3.,SAND)
        for side in [-1.,1.]:
            bow.beam((side*3.8,23.05),(side*1.25,24.58),.69,0,2.7,CREAM)
    f.lathe(20,(109.,11.1),[(110.4,12.8,IVORY),(111.5,12.8,LEMON),
                            (114.,12.15,[BLUE,TEAL]),(114.58,13.,IVORY)])
    roof(f.offset(y=114.55),12.95,26.,10,False)

def solar_relief(f):
    """Pierced sun and vertical blue inlay, set into the front of the high tank."""
    roundel(f,20.5,1.19,COPPER,48)
    roundel(f.offset(z=1.14),19.56,.89,IVORY,48)
    roundel(f.offset(z=2.),18.44,.35,LAPIS,48)
    for k in range(32):
        a=tau*k/32.
        r=18.16 if k%2 else 16.36
        points=[(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)) for x,y in
                [(-.96,7.2),(0,r),(.96,7.2),(0,6.28)]]
        f.prism(points,2.23,2.7 if k%2 else 2.9,LEMON if k%2 else GOLD,RUST)
        for n in [0,1]:
            rad=19.96+n*.26
            j=a+.036*n
            g=f.offset(x=rad*sin(j),y=rad*cos(j),z=1.12)
            roundel(g,.327,.56,TEAL if k%2 else AZURE,6)
    roundel(f.offset(z=2.37),9.,1.,GOLD,24)
    roundel(f.offset(z=3.32),7.6,.56,LEMON,24)
    # Blue glass slit continuing down to a shallow golden basin.
    f.prism([(-3.,-30.),(-2.48,1.),(0,6.1),(2.48,1.),(3.,-30.)],1.66,4.24,MALACHITE,RUST)
    for i in range(8):
        f.prism([(-1.76,-2.79*i+2.13),(-1.76,-2.79*i-1.53),(1.76,-2.79*i-1.34),(1.76,-2.79*i+2.04)],
                4.22,4.4+.04*i,[WATER,SKY,AZURE][i%3])
    f.box(0,-24.9,3.9,11.,6.2,3.2,TEAL)
    f.lathe(26,(-31.,7.2),[(-29.2,13.,WALL),(-26.,16.,IVORY),(-25.4,16.2,GOLD),
                            (-25.,15.9,TURQ)],z=4.)


def kingfish(f,side):
    """Gold knifefish. Sweep from a flared tail joint up through a bowed head.
    Build the terminal lip as a torus profile and recess its nozzle by 4m.
    """
    controls=[(9.,-45.,-10.,3.1,3.3),(10.,-39.,-8.,3.5,3.6),
              (10.,-34.,-10.,3.6,4.2),(9.,-29.,-13.,4.9,5.6),
              (8.,-24.,-16.3,6.5,7.7),(6.,-18.,-18.,8.,9.7),
              (4.,-12.,-18.8,8.7,11.1),(2.,-6.4,-18.3,8.9,11.45),
              (1.,-2.8,-17.,8.3,10.2),(0.,-.55,-14.4,7.9,9.8),
              (0.,.31,-11.21,7.32,8.6),(0.,.95,-8.04,6.2,7.77),
              (0.,.54,-5.98,5.22,6.01),(0.,.0,-4.52,4.54,4.39),
              (0.,0.,-3.,3.4,3.4),(0.,0.,-2.19,3.92,3.92),
              (0.,0.,-.8,3.85,3.85),(0.,0.,0.,3.36,3.36),
              (0.,0.,.05,2.19,2.19),(0.,0.,-1.49,2.15,2.15),
              (0.,0.,-4.,2.15,2.15)]
    basis=[]
    rings=[]
    for i,(x,y,z,w,h) in enumerate(controls):
        p=V((x*side,y,z))
        start=controls[max(i-1,0)]
        end=controls[min(i+1,len(controls)-1)]
        t=V(((end[0]-start[0])*side,end[1]-start[1],end[2]-start[2])).normalized() if i<14 else Z
        u=(X-t*t.x).normalized()
        v=t.cross(u)
        basis.append((p,u*w,v*h))
        row=[f.v(*(p+u*w*cos(tau*j/32)+v*h*sin(tau*j/32))) for j in range(32)]
        if i:
            col=[COPPER,GOLD,LEMON,GOLD] if i<13 else [RUST,GOLD,COPPER,LEMON,GOLD,RUST,INK,INK][i-13]
            join(rings[-1],row,col)
        rings.append(row)
    face(rings[0][::-1],RUST)
    face(rings[-1],INK)

    def skin(t,a,d):
        j=int(t)
        p,u,v=[one.lerp(two,t-j) for one,two in zip(basis[j],basis[j+1])]
        normal=(u*cos(a)+v*sin(a)).normalized()
        return p+u*cos(a)+v*sin(a)+normal*d
    # Rhomboid chasing follows the changing tangent rather than a flat panel.
    for i in range(12):
        t=2.1+i*.512
        for j in range(19):
            a=tau*(j+.5*(i%2))/19.
            s=pi/19.
            rgb=[COPPER,GOLD,LEMON,GOLD]
            if (i+j*2)%5==0:rgb=[RUST,COPPER,GOLD,COPPER]
            pts=[skin(t-.375,a,.19),skin(t,a+s,.28),skin(t+.44,a,.19),skin(t,a-s,.28)]
            idx=[f.v(*q) for q in pts]
            center=f.v(*skin(t,a,.655))
            for k in range(4):
                face([idx[k-1],idx[k],center],rgb[k])
    # Folded and veined side fins, mirrored over the local body plane.
    for face_side in [-1.,1.]:
        root=V((side*3.+face_side*6.,-12.,-16.))
        shoulder=V((side*4.+face_side*14.,-17.,-9.))
        for k in range(6):
            end=V((side*5.+face_side*(26.-1.72*k),-17.-3.77*k,-14.+1.9*k))
            mid=shoulder+V((face_side*(2.-.74*k),-1.81*k,-2.1+.89*k))
            strip(f,[root,mid,end],(0.,2.75,-.63),(1.*face_side,0.,2.),
                  [GOLD,LEMON,COPPER][k%3],RUST if k%2 else TEAL)
            path(f,[root,mid+Y*1.87+Z*.56,end],(.35,.22,.082),LEMON,4)
        # Large dark eyes within raised amber bezels.
        eye=f.offset(x=face_side*5.66,y=4.,z=-9.32,yaw=radians(face_side*47.))
        roundel(eye,2.53,1.26,COPPER,18)
        roundel(eye.offset(z=1.22),2.15,.53,LEMON,18)
        roundel(eye.offset(z=1.68),1.64,.51,TEAL,18)
        roundel(eye.offset(z=2.15),1.17,.36,INK,16)
        roundel(eye.offset(x=-.31,y=.56,z=2.42),.47,.29,GLOW,9)
        path(eye,[(-2.51,1.55,1.21),(0.,2.8,1.39),(1.78,2.4,1.45),(2.87,1.87,1.37)],
             (.13,.48,.33,.14),GOLD,6)
        # Forked lyre tails sweeping out of the crested lower cornice.
        tail=V((side*9.,-43.,-9.))
        for k in range(4):
            mid=V((side*9.+face_side*(6.+k*1.7),-47.+k*2.,-8.-k))
            tip=V((side*9.+face_side*(11.+k*2.9),-54.+k*6.,-8.-k*3.))
            strip(f,[tail,mid,tip],(0.,3.6,.18),(.4,0.,2.),GOLD,COPPER)
            path(f,[tail,mid+Y*2.+Z*.8,tip],(.38,.29,.011),LEMON,5)
        # Streamers from each cheek.
        path(f,[(face_side*3.12,-2.31,-3.7),(face_side*5.42,-3.38,-2.55),
                (face_side*8.97,-2.8,-3.85),(face_side*13.36,-1.03,-9.2),
                (face_side*13.13,1.57,-12.7)],(.58,.41,.32,.2,.03),LEMON,6)
    for k in range(6):
        root=V((side*(1.+k),7.-3.2*k,-16.-2.*k))
        end=root+V((side*3.,16.-1.76*k,-12.-k*1.69))
        mid=root.lerp(end,.51)+Y*3.
        strip(f,[root,mid,end],(.25,3.26,2.7),(1.7,0.,0.),TEAL if k%2 else LAPIS,GOLD)
        path(f,[root,mid+Y*3.+Z*1.5,end],(.49,.65,.15),GOLD,6)
    # Root each fish to a white corbel projecting from the reservoir.
    foot=f.offset(x=side*9.,y=-51.,z=-10.)
    foot.lathe(16,(-1.,7.5),[(1.,8.46,OCHRE),(2.,7.86,GOLD),(2.66,7.02,WALL),
                            (5.96,5.84,BLUE),(6.24,6.66,GOLD),(6.47,6.1,LEMON)])
    foot.prism([(-8.,-11.),(8.,-11.),(9.,0.),(-9.,0.)],-30.,3.,WALL,SAND)


def measure(topic):
    subtotal=sum(len(ids)-2 for ids in geo.faces)
    STAGES[topic]=subtotal-sum(STAGES.values())
    print("SCULPT",topic,STAGES[topic],flush=True)

def model():
    hall=Frame(z=-3.2)
    hall.lathe(56,(-5.2,63.4),[(.64,63.4,[EARTH,OCHRE,SHADOW]),(1.95,63.3,SAND),
                (2.7,61.51,WALL),(4.1,61.49,[SAND,CREAM,WALL]),(5.1,62.83,IVORY),(6.,62.8,CREAM)])
    hall.lathe(42,(5.,45.3),[(50.,45.1,[SHADOW,EARTH,SAND,EARTH])])
    arcade(hall.offset(y=6.),57.6,42.,3.91,14,1)
    hall.lathe(56,(47.7,61.),[(48.55,62.5,CREAM),(49.07,62.63,IVORY),
               (50.08,62.,[SAND,WALL]),(50.66,61.98,GOLD),(51.84,62.,IVORY)])
    mosaic(hall,61.78,49.1,2.75,56)
    measure("lower_arcade")

    hall.lathe(32,(51.,33.92),[(95.,33.62,[SAND,EARTH,SHADOW,EARTH])])
    arcade(hall.offset(y=52.),45.14,38.,3.36,14,0)
    hall.lathe(48,(89.81,49.11),[(91.,50.,IVORY),(92.4,50.,[WALL,SAND]),(93.5,49.,GOLD),
                                  (95.3,49.34,CREAM),(96.5,48.,LIGHT)])
    mosaic(hall,49.72,91.,4.2,48)
    for side in [-1.,1.]:
        wing=Frame(x=54.29*side,z=-10.8)
        porch(wing)
        drapery(wing.offset(y=114.,z=13.58,yaw=radians(-8.*side)),
               37.,9.,side,ORANGE if side==1 else TURQ)
    measure("upper_arcade_and_pavilions")
    front=hall.offset(z=-5.8)
    front.lathe(48,(96.,23.2),[(153.,23.,[NAVY,LAPIS,SLATE,LAPIS])])
    arcade(front.offset(y=96.),34.,50.,2.88,12,1)
    front.lathe(48,(145.3,37.),[(146.1,38.1,CREAM),(147.6,38.96,IVORY),
                (149.1,38.86,GOLD),(150.1,37.91,IVORY),(163.1,35.,TEAL),(164.,36.,LEMON),
                (165.5,39.,IVORY),(167.,39.11,WALL),(168.,39.12,COPPER)])
    mosaic(front,37.53,150.,14.,48)
    solar_relief(Frame(y=119.,z=29.))
    roof(front.offset(y=167.75),39.,59.,24,True)
    # Openwork metal crown, alternating fleches and little swallow-tail vanes.
    for k in range(24):
        g=at(front,tau*k/24.,38.27,166.81)
        g.lathe(7,(0.,1.13),[(1.6,1.28,SAND),(2.,1.42,LEMON),(3.,1.33,BLUE),
                      (4.12,1.19,COPPER),(9.57 if k%2 else 6.97,.102,LEMON)])
    measure("sunburst_and_cupola")

    for x,y,z in MOUTHS:
        kingfish(Frame(x,y,z),1. if x>0. else -1.)
    measure("fish")
    for k in range(14):
        a=(k+0.5)*tau/14.
        if k in [1,3,6,8,10,12]:
            g=at(hall,a,62.17,51.6)
            drapery(g,32.,8.73,1. if k%2 else -1.,ORANGE if k%2 else TURQ)
        if k not in [1,12]:
            verdure(at(hall,a+.12,62.4,51.95),R.uniform(7,19),k%4>0)
        if k not in [0,13]:
            verdure(at(hall,a-.14,50.21,96.7),R.uniform(9,17),True)
        if k in [1,2,4,7,9,11]:
            drapery(at(hall,a,49.94,95.9),R.uniform(23.,37.),8.4,1.,ORANGE if k%2 else TEAL)
    for k in range(12):
        g=at(front,tau*k/12.+.12,39.2,149.)
        verdure(g,R.uniform(6.,14.),k%3!=0)
    for s in [-1.,1.]:
        g=at(front,.53*s,38.7,149.)
        drapery(g,35.,8.61,s,ORANGE if s>0 else TURQ)
        for i in range(4):
            t=1.16+i*.43
            h=R.uniform(13.,25.)
            pot=at(hall,s*t,55.,51.5)
            pot.lathe(10,(0.,2.8),[(2.57,3.14,RUST),(2.91,3.29,GOLD),(3.97,3.04,TURQ)])
            pot.lathe(7,(3.7,.81),[(8.,.55,BARK)])
            pot.lathe(9,(5.,1.61),[(6.9,3.43,IVY),(.62*h,2.74,[LEAF,IVY,SUNLEAF,LEAF]),
                        (.92*h,1.03,[LEAF,SUNLEAF]),(h,.15,SUNLEAF)])
    measure("flags_and_gardens")

def binary(path):
    data=path.read_bytes()
    magic,v,total,js,kind=struct.unpack_from("<4sIII4s",data)
    assert (magic,v,total,kind)==(b'glTF',2,len(data),b'JSON')
    doc=json.loads(data[20:20+js])
    assert len(doc['nodes'])==1 and set(doc['nodes'][0])=={'mesh','name'}
    assert not doc.get('images') and len(doc['meshes'])==1
    def items(c):
        info=doc['accessors'][c]
        block=doc['bufferViews'][info['bufferView']]
        fmt=struct.Struct('<'+{'SCALAR':'','VEC3':'3'}[info['type']]+{5121:'B',5123:'H',5125:'I',5126:'f'}[info['componentType']])
        ptr=28+js+block.get('byteOffset',0)+info.get('byteOffset',0)
        return [fmt.unpack_from(data,ptr+i*block.get('byteStride',fmt.size)) for i in range(info['count'])]
    lo=[999.]*3
    hi=[-999.]*3
    faces=0
    clearance=[999.,999.]
    materials=[]
    for primitive in doc['meshes'][0]['primitives']:
        attrs=primitive['attributes']
        assert set(['COLOR_0','POSITION','NORMAL']).issubset(attrs)
        data_points=items(attrs['POSITION'])
        ind=items(primitive['indices'])
        assert len(ind)%3==0 and all(idx[0]<len(data_points) for idx in ind)
        for i in range(0,len(ind),3):
            xyz=[data_points[ind[i+j][0]] for j in range(3)]
            for q in xyz:
                for axis in range(3):
                    lo[axis]=min(lo[axis],q[axis])
                    hi[axis]=max(hi[axis],q[axis])
            if max(v[2] for v in xyz)<64.98:continue
            for j,(x,y,z) in enumerate(MOUTHS):
                left,right=min(v[0] for v in xyz),max(v[0] for v in xyz)
                lower,upper=min(v[1] for v in xyz),max(v[1] for v in xyz)
                clearance[j]=min(clearance[j],hypot(max(left-x,0.,x-right),max(lower-y,0.,y-upper)))
        faces+=len(ind)//3
        materials.append(doc['materials'][primitive['material']]['name'])
    result=dict(name=path.stem, triangles=faces, draws=len(materials), materials=materials,
                min=lo,max=hi,bytes=total,stage_triangles=STAGES,mouths=MOUTHS,
                jets_direction=[0.,0.,1.],mouths_axis_box_test=clearance)
    print("INDEXED",result,flush=True)
    assert faces==sum(STAGES.values()) and 1<=len(materials)<=6
    assert lo[0]>=-76 and lo[2]>=-70 and hi[0]<=76 and hi[1]<=255 and hi[2]<=70
    assert min(clearance)>1.75
    return result

def build():
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    model()
    mesh=bpy.data.meshes.new('Parade of the Golden Fish')
    mesh.from_pydata(geo.points,[],geo.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    area=min(t.area for t in mesh.loop_triangles)
    assert area>1.e-7,area
    materials=[geo.paint("Quarried sunstone"),geo.paint("Engraved brass"),
               geo.paint("Faience and patinated copper"),geo.paint("Illuminated spring",(.28,.75,.91))]
    for i,m in enumerate(materials):
        sh=m.node_tree.nodes["Principled BSDF"]
        sh.inputs["Metallic"].default_value=[0.,.36,.16,0.][i]
        sh.inputs["Roughness"].default_value=[.84,.395,.32,.28][i]
        mesh.materials.append(m)
    dye=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    palette={k:tuple(u/255. for u in bytes.fromhex(k))+(1.,) for k in set(geo.colors)}
    for poly,code in zip(mesh.polygons,geo.colors):
        poly.material_index=1 if code in METALS else 2 if code in GLAZE else 3 if code in (GLOW,WATER) else 0
        for j in poly.loop_indices: dye.data[j].color_srgb=palette[code]
    obj=bpy.data.objects.new('Cistern of the Two Suns',mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    target=ART/'cistern.glb'
    assert bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',export_yup=True,
                                     use_selection=True,export_cameras=False,export_lights=False)=={'FINISHED'}
    result=binary(target)
    result['min_triangle_area']=area
    (QA/'glb-audit.json').write_text(json.dumps(result,indent=2),encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'falls_citadel.blend'))
    assert 110000<=result['triangles']<=140000

if __name__=='__main__':build()
