"""Double spillway of Aster. Axes here are Godot metres, Y up, +Z upstream view.

The geometry is closed or built from engraved surfaces over a continuous backing.
All tesserae and channels are actual geometry. Run from world_tour_blender.ps1.
"""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt, hypot
from random import Random
import json
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
import numpy as np
import frost_village as geom
from frost_village import Frame, join, face

QA = geom.ROOT / "artifacts/grand-prix/world-tour/qa/falls_jugs"
ART = geom.ROOT / "godot/art/falls"
Y = V((0,1,0))
Z = V((0,0,1))
STONE, CHALK, SAND, OCHRE, RUST, UMBER = "EDBE8D","FFE2B5","DB9969","BE7549","9E5132","5C3030"
DARK, LAPIS, SKY, SEA, JADE, FOAM = "142045","133A9A","2773D9","00647B","13B7BE","9CF8E5"
OLD, GILT, AMBER, GLINT = "87402A","D48027","F6B839","FFF0A4"
PENNON, FLAME, CORAL = "F44014","FF871E","D23A2B"
MINT, AZURITE, LAMP = "21D8DB","3282E1","FFCF5B"
rng = Random(1182)
FLOW = [V((.4,-.62,.675)).normalized(), V((-.37,-.48,.795)).normalized()]


class Vessel(Frame):
    """Rotate an amphora about its fixed mouth. Positive y points toward the foot."""
    def __init__(self, side):
        self.o = V((side*62.,256.,34.))
        self.j = -FLOW[int(side>0)]
        self.i = Y.cross(self.j).normalized()
        self.k = self.i.cross(self.j)

    def pos(self,x,y,z):
        return self.o+x*self.i+y*self.j+z*self.k


def tube(f, path, col, n=8, axis=Z):
    """Carved rods with tapered section specified at each knot."""
    start = None
    for i, (x,y,z,rad) in enumerate(path):
        tangent = (V(path[min(i+1,len(path)-1)][:3])-V(path[max(i-1,0)][:3])).normalized()
        u = tangent.cross(axis).normalized()
        w = tangent.cross(u)
        ring = [f.v(*(V((x,y,z))+rad*(u*cos(a*tau/n)+w*sin(a*tau/n)))) for a in range(n)]
        if start is not None:
            join(start,ring,col)
        else:
            face(ring[::-1],OLD)
        start = ring
    face(ring,AMBER)


def disc(f, rad, back, front, col, side=OLD, n=32):
    f.prism([(rad*cos(a*tau/n),rad*sin(a*tau/n)) for a in range(n)],back,front,col,side)


def tiles(f, ri, ro, z, n, shade, turn=0):
    # Inlaid radial geometry. A dark underlay stays visible between the tiles.
    for j in range(n):
        a = (j+.035)*tau/n+turn
        b = (j+.965)*tau/n+turn
        f.prism([(cos(t)*r,sin(t)*r) for t,r in ((a,ri),(a,ro),(b,ro),(b,ri))],
                z,z+.095,shade[j%len(shade)],OLD)


def feather(f, start, end, w, z, tint, direction=1):
    dx,dy=end[0]-start[0],end[1]-start[1]
    l=hypot(dx,dy)
    tx,ty=-dy*w*direction/l,dx*w*direction/l
    def p(a,b):return start[0]+a*dx+b*tx,start[1]+a*dy+b*ty
    f.prism([p(0,0),p(.09,-.76),p(.33,-.89),p(.77,-.56),p(.995,.04),
             p(.87,.58),p(.42,1.04),p(.18,.87)],z,z+.25,tint,GILT)
    f.prism([p(.03,0),p(.64,-.07),p(.94,.04),p(.5,.19),p(.17,.16)],
            z+.22,z+.37,AMBER,OLD)


def swallow(f, r, z):
    # The forked tail and two sickle wings form a swallow silhouette.
    def relief(points,layer,col):
        f.prism([(x*r,y*r) for x,y in points],z+layer,z+layer+.19,col,GILT)
    relief([(-.27,.03),(-.12,.23),(-.42,.63),(-.76,.7),(-.49,.43),
            (-.41,.19),(-.55,.13)],0,AMBER)
    relief([(.12,.06),(.5,.28),(.65,.58),(.68,.97),(.42,.72),
            (.13,.59),(-.15,.17)],.05,AMBER)
    for j in range(4):
        feather(f,(-.05*r,.08*r),((.21+j*.144)*r,(.51+j*.135)*r),
                .079*r,z+.17+.04*j,CHALK if j%2 else GLINT)
    for j in range(3):
        feather(f,(-.18*r,.04*r),((-.32-j*.19)*r,(.37+j*.12)*r),
                .068*r,z+.15+.04*j,CHALK)
    relief([(-.34,.09),(-.67,-.01),(-.97,.22),(-.79,-.12),(-.94,-.47),
            (-.6,-.26),(-.25,-.08)],.24,GLINT)
    relief([(-.73,-.15),(-.28,.074),(.07,.185),(.43,.181),(.57,.228),
            (.7,.19),(.75,.13),(.93,.073),(.72,.06),(.41,-.083),(.07,-.16),
            (-.28,-.13)],.49,CHALK)
    relief([(.32,.158),(.61,.247),(.73,.153),(.91,.079),(.69,.06),(.55,.11)],
           .72,DARK)
    disc(f.offset(x=r*.62,y=r*.171),.048*r,z+.87,z+1.02,LAMP,n=8)


def fish(f,r,z):
    def badge(shape,b,c):
        f.prism([(x*r,y*r) for x,y in shape],z+b,z+b+.16,c,GILT)
    badge([(.19,.21),(.02,.63),(-.29,.7),(-.45,.63),(-.26,.31)],0,AMBER)
    badge([(.47,.11),(.88,.49),(.76,.07),(.89,-.48),(.51,-.21),(.36,-.02)],0,GILT)
    for j in range(4):
        feather(f,(.37*r,-.05*r),((.74+abs(j-1.5)*.09)*r,(j-1.5)*.27*r),
                r*.074,z+.18+j*.027,GLINT)
    badge([(-.91,.02),(-.72,.23),(-.36,.42),(0,.45),(.31,.32),(.58,0),
           (.35,-.22),(.07,-.38),(-.42,-.39),(-.76,-.19)],.31,GLINT)
    badge([(-.36,.39),(-.03,.415),(.293,.27),(.535,-.01),(.26,-.21),
           (-.11,-.32),(-.36,-.33),(-.24,-.01)],.5,SEA)
    for i in range(4):
        for j in range(4-i//2):
            x,y=(i*.145-.18)*r,(.244-.137*j-.044*i)*r
            f.prism([(x+cos(a*.33)*.112*r,y+sin(a*.33)*.068*r) for a in range(-4,5)],
                    z+.61,z+.78,JADE if (i+j)%2 else AMBER,GILT)
    badge([(-.29,-.25),(-.11,-.61),(.21,-.68),(.06,-.28)],.81,AMBER)
    eye=f.offset(x=-.586*r,y=.095*r)
    disc(eye,.094*r,z+.48,z+.86,DARK)
    disc(eye,.042*r,z+.82,z+.95,LAMP,n=8)


def panel(f, motif):
    disc(f,16.7,-.7,.25,OCHRE,RUST)
    disc(f,16.25,.1,.81,AMBER,GILT)
    disc(f,15.54,.7,1.06,DARK,GILT)
    tiles(f,13.13,15.37,1.01,56,[LAPIS,SKY,JADE,SKY,SEA,AMBER,SEA])
    disc(f,13.06,1.,1.3,GLINT,GILT)
    disc(f,12.45,1.25,1.49,LAPIS,OLD)
    for j in range(5):
        tiles(f,1.09+j*2.27,3.28+j*2.27,1.44,12+j*6,
              [LAPIS,"24368E","1B4EA8","0F3585","174294"],j*.071)
    motif(f,11.59,1.62)
    for j in range(12):
        a=tau*j/12
        disc(f.offset(x=14.27*cos(a),y=14.27*sin(a)),.48,1.05,1.46,LAMP,n=8)


def vessel(frame, sign):
    # Interior, fired rim, narrow throat, double swell and ornamental foot ring.
    f=Vessel(sign)
    profile=[(14,6.6),(4.3,6.8),(.13,7.25),(0,8.23),(.18,9.33),(.92,10.1),
             (2.5,10.3),(3.45,9.65),(4.2,8.31),(6,8.32),(6.3,9.16),(7.7,9.21),
             (8.2,8.35),(12.2,8.51),(14.1,8.99),(14.73,10.05),(16.28,10.37),
             (17.1,9.81),(20.17,10.68),(22.58,12.27),(25.4,15.42),(26.3,16.89),
             (27.57,17.51),(28.4,17.58),(30.3,19.78),(34.5,22.55),(37.8,23.8),
             (38.32,24.67),(39.9,25.09),(40.3,24.55),(46.5,25.42),(52.4,24.66),
             (53,25.03),(54.7,24.58),(55.1,23.61),(59.67,21.21),(62.1,18.24),
             (64.73,14.81),(66.89,11.47),(68.69,9.62),(70.,9.33),(70.6,11.3),
             (72.65,12.1),(73.84,11.37),(74.,9.12),(75.38,7.15),(76.,3.87)]
    colors=[DARK,SEA,GILT,GLINT,AMBER,GILT,AMBER,OLD,LAPIS,GILT,AMBER,GLINT,
            (LAPIS,SKY,LAPIS,LAPIS),LAPIS,JADE,AMBER,GILT,LAPIS,SKY,SEA,GLINT,
            AMBER,OLD,LAPIS,LAPIS,SKY,GILT,AMBER,GLINT,SEA,SEA,GLINT,AMBER,
            GILT,LAPIS,SKY,LAPIS,SEA,GLINT,GILT,AMBER,GILT,GLINT,OLD,SKY,GILT]
    assert len(colors)==len(profile)-1
    f.lathe(56,profile[0],[(h,r,c) for (h,r),c in zip(profile[1:],colors)])
    # Diamond tesserae follow the round body. Add a double helix of brass vines.
    def surface(a,h,r):
        return f.v(r*sin(a),h,r*cos(a))
    for i in range(32):
        a=tau*i/32
        second=[SKY,LAPIS,GLINT,JADE][i%4]
        for span,paint,swell in [(1.,AMBER,.21),(.67,second,.37)]:
            face([surface(a-.088*span,46.5,25.45+swell),
                  surface(a,46.5-5.6*span,25.40-span*.67+swell),
                  surface(a+.088*span,46.5,25.45+swell),
                  surface(a,46.5+5.6*span,25.36-span*.67+swell)],paint)
    for j in range(23):
        a=j*tau/23
        for lo,hi,paint in [(23,27,AMBER),(34,39,GILT)]:
            line=[]
            for i in range(lo,hi+1):
                h,r=profile[i]
                theta=a+.31*(i-lo)/(hi-lo)
                line.append(((r+.02)*sin(theta),h,(r+.02)*cos(theta),
                             [.32,.76,.76,.64,.36,.29][i-lo]))
            tube(f,line,paint,6,Y)
    for s in [-1,1]:
        # Cast grips sweep from the neck into two scrolled links on the shoulder.
        path=[(8.,10.4,0,2.2),(11.9,10.,0,2.15),(15.4,11.5,0,2.2),
              (18.2,15.3,0,2.31),(20.,21.,0,2.14),(22.3,25.4,0,2.1),
              (26.7,30.8,0,2.03),(28.52,35.8,0,2.35),(28.54,40.,0,2.48),
              (27.85,44.,0,2.41),(25.26,48.3,0,2.32),(23.99,49.6,0,3.27)]
        tube(f,[(x*s,y,z,r) for x,y,z,r in path[:]],(GILT,AMBER,OLD,GILT,OLD,AMBER,GLINT,AMBER),8)
        for flip in [-1,1]:
            tube(f,[(x*s,y,z+flip*r*.97,.46) for x,y,z,r in path],GLINT,6)
        for offset in [-1,1]:
            knots=[]
            for k in range(19):
                a=tau*.07+k*.392
                r=4.-k*.166
                knots.append((s*(18.+r*cos(a)),17.+r*sin(a),1.62*offset,.77-k*.011))
            tube(f,knots,AMBER,7)


def fluted(f, start, h, r, n=10):
    # Carved recesses occupy sectors of a column rather than decal stripes.
    rings=[]
    for level,scale in [(0,1.28),(1.4,1.28),(1.7,1.13),(3.5,1.08),
                        (.08*h,.96),(.60*h,.87),(.91*h,.83),(h-3.45,1.04),
                        (h-2.3,1.14),(h-.68,1.34),(h,1.35)]:
        row=[]
        for k in range(n):
            for d,s in [(0.,1.),(.41,1.),(.72,.85)]:
                a=(k+d)*tau/n
                row.append(f.v(r*s*scale*sin(a),start+level,r*s*scale*cos(a)))
        if rings:
            c=[OCHRE,OLD,STONE,CHALK,[STONE,CHALK,SAND],[STONE,CHALK,SAND],
               STONE,GILT,SAND,CHALK][len(rings)-1]
            join(rings[-1],row,c)
        else:face(row[::-1],OCHRE)
        rings.append(row)
    face(rings[-1],STONE)


def arch(f, r, rise, y0, outer, z, d, n):
    for i in range(n):
        a=(i+.027)*pi/n
        b=(i+.973)*pi/n
        key=i==n//2
        pad=2.8 if key else 0.
        shape=[(r*cos(a),y0+rise*sin(a)),(r*cos(b),y0+rise*sin(b)),
               ((r+outer+pad)*cos(b),y0+(rise+outer+pad)*sin(b)),
               ((r+outer+pad)*cos(a),y0+(rise+outer+pad)*sin(a))]
        f.prism(shape,z-d*.5,z+d*.5,AMBER if key else rng.choice([STONE,CHALK,SAND]),OCHRE)
        p,q=shape[0],shape[1]
        f.beam(p,q,1.2,z+d*.5+.2,.72,GILT)


def tiers(f):
    # Footings keep the arcades readable even over water more than 100m below.
    f.lathe(8,(-8,34),[(3.,34,OCHRE),(4.,33.,SAND),(12.,32.,STONE),
            (13.,33.,UMBER),(15.,33.,GILT),(18.,30.8,CHALK),
            (28.,27.8,SAND),(29.,28.,RUST),(32.,28.8,STONE),
            (34.,27.8,CHALK)],phase=pi/8)
    for s in [-1.,1.]:
        for z in [-15.,15.]:
            fluted(f.offset(x=15.*s,z=z),32.,68.,5.38,7)
        f.box(15.*s,67.,0.,11.,65.,21.,SAND)
    f.box(0,103.,0.,47.6,10.6,44.,SAND,OCHRE)
    for yaw in (0.,pi):
        a=f.offset(yaw=yaw)
        arch(a,10.,29.,70.,6.1,15.,9.,15)
        for s in [-1,1]:
            a.box(s*20.,101.,21.,3.,12.,3.,STONE)
    for y,w,h,c in [(107.,52.,3.,CHALK),(110.,55.,3.,GILT),(113.,56.,3.,CHALK)]:
        f.box(0,y,0,w,h,w*.83,c)
    for yaw in (0.,pi/2,pi,pi*1.5):
        a=f.offset(yaw=yaw)
        a.box(0,146.,0,31.,64.,26.,OCHRE)
        arch(a,10.1,14.,154.,3.91,14.,5.,15)
        for s in [-1.,1.]:
            fluted(a.offset(x=s*10.8,z=16.6),113.9,56.,3.13,7)
        for row in range(3):
            for j in range(9):
                color=[DARK,SEA,LAPIS,SEA][(j+row)%4]
                a.glazing((j-4)*1.8,122.+row*5.,15.67,1.66,4.87,color)
        for j in [0.,-4.,4.]:
            a.box(j,149.,15.84,1.2,18.,.56,AMBER)
    f.box(0,172.,0,42.,5.,42.,CHALK)
    f.box(0,174.,0,45.,2.,44.,GILT)
    f.box(0,177.,0,45.,4.,45.,SAND)


def banners(f,sign):
    f.lathe(9,(-9.,.42),[(48.,.42,OLD),(49.1,.97,GILT),
                              (50.4,1.03,AMBER),(53.5,.015,LAMP)])
    # The stone collar anchors this standard on the outward buttress.
    for dy in [-3.,0.,2.]:
        f.box(0,dy,-3.,2.4,1.3,6.,AMBER,GILT)
    for face_dir in [-1,1]:
        rows=[]
        for i in range(25):
            u=i/24
            row=[]
            for v in [-1.,-.91,-.62,-.26,-.09,.09,.26,.62,.91,1.]:
                length=u*(1.-.142*abs(1.-abs(v))*u*u)
                x=-sign*length*15.
                y=40.+v*5.6*(1.-u*.20)-8.*length+1.61*sin(8.*u)
                z=length*18.+face_dir*.045+2.54*sin(9.*u+v*.36)
                row.append(f.v(x,y,z))
            if rows:
                for j,col in enumerate([AMBER,FLAME,PENNON,PENNON,CHALK,PENNON,PENNON,FLAME,AMBER]
                                       if sign<0 else [GLINT,SKY,SEA,JADE,CHALK,JADE,SEA,SKY,GLINT]):
                    face([rows[-1][j],row[j],row[j+1],rows[-1][j+1]][::face_dir],col)
            rows.append(row)



def waterlily_fret(f):
    """Alternating bronze lotuses below the spill head. These protrude into
    sunlight when the older arcade is in shade on the camera-facing side."""
    for angle in (0.,pi/2.,pi,pi*1.5):
        edge=f.offset(y=177.,z=0.,yaw=angle)
        for i in range(7):
            v=edge.offset(x=(i-3)*6.,z=22.63)
            v.prism([(-2.95,-1.65),(2.95,-1.65),(2.95,1.65),(-2.95,1.65)],
                    -.19,.24,LAPIS if i%2 else SEA,GILT)
            for k in range(-2,3):
                c=GLINT if k==0 else (JADE if k%2==0 else AMBER)
                feather(v,(0,-1.47),(k*1.22,2.25-.76*abs(k)),.35,.27+.05*(2-abs(k)),c)
            disc(v.offset(y=-1.47),.64,.51,.88,AMBER,n=8)
        # The upper frieze hangs above a column of carved, staggered scales.
        for u in [-1.,1.]:
            a=edge.offset(x=u*18.5,y=-2.1,z=-1.84)
            for j in range(6):
                blade=[(-1.28,0.),(1.28,0.),(1.13,-1.64),(.73,-2.53),(0.,-3.71),
                       (-.73,-2.53),(-1.13,-1.64)]
                b=a.offset(y=-j*2.2,z=-j*.14)
                b.prism(blade,-1.75,.72,AMBER,GILT)
                b.prism([(x*.72,y*.82) for x,y in blade],.66,.87,
                        JADE if j%2==0 else LAPIS,GILT)


def volutes(f):
    # Two cast bronze consoles per side distribute the projecting stonework's
    # load. Splitting the rods and their gilding makes the curls legible below.
    for s in [-1.,1.]:
        for z in (-10.,10.):
            stem=[(18.4,197.3,2.61),(21.6,205.7,2.39),(22.,215.9,2.61),
                  (22.1,221.8,2.99),(23.8,227.2,2.47),(27.1,230.4,2.55),
                  (29.3,233.44,2.43),(30.1,237.26,2.16)]
            for k in range(1,22):
                a=k*.34
                r=6.2-.217*k
                stem.append((23.9+cos(a)*r,237.26+sin(a)*r,2.13-.038*k))
            tube(f,[(s*x,y,z,w) for x,y,w in stem],(SEA,JADE,SEA,SEA,SEA,JADE,SEA,SEA))
            for side in [-1.,1.]:
                tube(f,[(s*x,y,z+w*side*.974,.58) for x,y,w in stem],AMBER,5)
            for j in (0,2,4):
                x,y,w=stem[j]
                base=f.offset(x=s*x,y=y,z=z)
                base.lathe(10,(-1.1,w),[(-.7,w*1.23,GILT),(.7,w*1.23,AMBER),
                                         (1.1,w,GILT)])


def spill_check(triangles):
    """Trace the full 12 metre waterfall width, starting on the open mouth.
    Use Möller–Trumbore on the exported GLB, without back-face culling."""
    count=0
    for sign in (-1.,1.):
        lip=Vessel(sign).o
        for off in np.linspace(-6.,6.,25):
            first=np.array([lip.x+off,lip.y,lip.z])
            bend=first+np.array([-3.6*sign,-10.,12.])
            last=np.array([sign*55.+off,0.,66.])
            for a,b in [(first,bend),(bend,last)]:
                count+=1
                lo=np.minimum(a,b)-.0001
                hi=np.maximum(a,b)+.0001
                t=triangles[np.all((triangles.max(1)>=lo)&(triangles.min(1)<=hi),axis=1)]
                if not len(t):continue
                edge=t[:,1]-t[:,0]
                wall=t[:,2]-t[:,0]
                h=np.cross(b-a,wall)
                def dot(x,y):return (x*y).sum(axis=1)
                d=dot(edge,h)
                r=np.divide(1.,d,where=np.abs(d)>1e-8,out=np.zeros_like(d))
                q=a-t[:,0]
                p=np.cross(q,edge)
                u=dot(q,h)*r
                v=dot(b-a,p)*r
                w=dot(wall,p)*r
                hit=(u>=0)&(v>=0)&(u+v<=1.)&(w>1e-6)&(w<1.)
                assert not np.any(hit),(sign,off,t[hit][0])
    return count

def pier(f,sign):
    tiers(f)
    waterlily_fret(f)
    volutes(f)
    # The relief on the east gate is a silver fish. The swallow faces it from the west.
    f.box(0,204.,0,36.,51.,34.,OCHRE,SAND)
    for yaw in (0.,pi):
        g=f.offset(yaw=yaw)
        g.box(0,203.7,17.,37.1,47.,2.,SAND,RUST)
        g.box(0,204.,18.1,34.9,41.,1.1,UMBER,OLD)
        panel(g.offset(y=204.,z=18.68),fish if sign>0 else swallow)
        for side in [-1.,1.]:
            for level in [186.,222.]:
                h=g.offset(x=side*14.4,y=level,z=18.8)
                h.prism([(0,-3.),(2.,.1),(0,3.),(-2.,.1)],-.25,.68,AMBER,GILT)
                h.prism([(0,-2.),(1.3,.1),(0,2.),(-1.3,.1)],.63,.9,JADE,LAPIS)
            fluted(g.offset(x=side*21.,z=17.4),177.,54.,3.7,10)
    for s in [-1.,1.]:
        a=f.offset(yaw=s*pi/2.)
        a.box(0,204.,18.,23.,51.,1.6,SEA)
        for k in range(5):
            g=a.offset(x=-9.+4.5*k)
            g.box(0,203.,19.,2.6,19.+(2-abs(k-2))*6.2,2.8,OLD)
            g.box(0,203.,20.4,1.6,17.+(2-abs(k-2))*6.2,.64,MINT)
            g.box(0,203.,20.9,.57,17.+(2-abs(k-2))*6.2,.28,GLINT)
        for j in range(13):
            x=(j-6)*3.
            a.beam((x-1.3,226.),(x+1.3,226.),2.,22.,1.,AMBER)
    for y,w,h,c in [(230.,51.,3.,STONE),(232.,53.,1.2,OLD),(234.,55.,3.,GILT),
                    (236.,57.,1.4,GLINT),(240.,54.,7.,STONE),(244.,55.,2.,GILT),
                    (248.,56.,6.,CHALK)]:
        f.box(0,y,0,w,h,w*.86,c)
    for yaw in [0,pi]:
        a=f.offset(yaw=yaw)
        for j in range(-8,9):
            v=a.offset(x=j*3.05,y=240.,z=23.56)
            v.box(0,0,0,2.98,4.85,.96,SEA)
            v.prism([(0,-2.),(1.44,0),(0,2.),(-1.44,0)],.38,.88,AMBER,GILT)
        for j in range(7):
            a.box((j-3)*8.,248.,24.3,7.88,5.1,1.7,rng.choice([STONE,SAND,CHALK]))
    # A bifurcated bronze cradle follows the sloping jar. A throat remains below its lip.
    h=259. if sign<0 else 253.
    f.lathe(32,(249.,24.),[(251.2,23.8,OLD),(253.8,24.4,GILT),
                           (h+2.,21.4,SEA),(h+4.,22.1,AMBER),(h+5.4,20.8,JADE)])
    for j in range(10):
        a=tau*j/10
        g=f.offset(yaw=a)
        g.prism([(-2.,250.),(2.,250.),(2.51,h+7.),(.29,h+12.),(-2.51,h+7.)],
                18.74,21.92,GILT,OLD)
        g.beam((0,252.),(0,h+11.),.64,22.,.72,GLINT)
    banners(f.offset(x=sign*23.,y=249.,z=23.),sign)
    # The rear bridge-post rises behind the amphora, clear of the water.
    g=f.offset(x=-sign*23.,z=-12.)
    g.lathe(8,(221.,7.4),[(245.,8.5,SAND),(253.,10.,STONE),(255.,11.,GILT),
                          (259.,9.,OLD),(291.,7.92,SEA),(292.,9.,GLINT),(297.,10.32,CHALK),
                          (310.,9.,STONE),(314.,11.3,GILT),(318.,9.,STONE),
                          (325.,6.48,SEA),(333.,2.1,JADE),(336.,2.,AMBER),(340.,.19,LAMP)])
    for j in range(8):
        a=tau*j/8
        g.offset(yaw=a).box(0,275.,8.5,1.13,34.,1.36,AMBER)


def diadem(f):
    # The bridge springs above the flight opening. Stones have a common camber
    # so that the lintel joins the pediments without covering the arches.
    for j in range(25):
        a=-61.+122.*j/25.
        b=a+122./25.
        def curve(x):
            return 302.-12.*(x/61.)**2
        q=f.offset(y=0.)
        q.prism([(a+.018,curve(a)),(b-.018,curve(b)),(b-.018,316.),(a+.018,316.)],
                -5.,5.,rng.choice([CHALK,STONE,SAND]),OCHRE)
        for z in [5.34,-5.34]:
            q.beam((a,curve(a)+.42),(b,curve(b)+.42),1.39,z,.74,AMBER)
            q.beam((a,curve(a)+2.18),(b,curve(b)+2.18),1.73,z,.69,LAPIS)
    f.box(0,316.32,0,123.,1.46,12.,GILT,OLD)
    f.box(0,317.6,0,123.,1.41,13.,CHALK,STONE)
    for yaw in (0.,pi):
        g=f.offset(y=311.,z=0.,yaw=yaw)
        for s in [-1,1]:
            for j in range(8):
                end=(s*(54.-j*2.44),17.-j*2.91)
                lo=(s*8.,(1.-j*.76))
                feather(g,lo,end,3.51-j*.12,5.91+j*.46,SEA if j%2 else JADE,s)
        h=g.offset(z=9.71)
        disc(h,16.6,-5.,.06,GILT,OLD,64)
        disc(h,15.4,0.,.88,DARK,AMBER,64)
        tiles(h,11.4,15.15,.84,36,[LAPIS,SEA,JADE,SEA,SKY,LAPIS])
        disc(h,11.2,.88,1.65,AMBER,GILT,48)
        disc(h,10.2,1.61,2.25,LAPIS,OLD,48)
        for i in range(16):
            a=i*tau/16
            def p(d,r):
                return (r*cos(a+d),r*sin(a+d))
            h.prism([p(0,5.),p(-.115,8.9),p(0,21.74 if i%2==0 else 15.35),p(.115,8.9)],
                    2.19,2.73,AMBER,GILT)
            h.prism([p(0,7.),p(-.068,9.5),p(0,19.3 if i%2==0 else 13.),p(.068,9.5)],
                    2.67,2.94,GLINT,AMBER)
        for ri,z,d in [(7.98,3.,GILT),(7.08,3.55,GLINT),(6.45,4.36,AMBER),(5.,5.9,LAMP)]:
            disc(h,ri,2.62,z,d,AMBER,48)
        for j in range(7):
            x=(j-3)*15.
            g.box(x,9.97,1.62,1.64,5.2,2.,STONE)
            g.box(x,13.,1.62,2.4,1.48,2.47,AMBER)
        g.box(0,12.7,1.64,112.,1.03,1.03,GILT)


def sculpture():
    port=Frame()
    for sign in [-1,1]:
        pier(port.offset(x=84.*sign),sign)
        vessel(port,sign)
    diadem(port.offset(z=-12.))
    # An older Roman arcade at the foot of the piers crosses the water.
    arch(port,54.,64.,41.,8.2,0.,17.,25)
    for s in [-1.,1.]:
        for d in [0.,pi]:
            p=port.offset(yaw=d)
            p.box(56.*s,20.,0,12.9,42.,23.,SAND)
            p.box(57.*s,42.,0,16.,6.,27.,CHALK)
            p.box(54.*s,35.,11.,14.,2.,2.,GILT)
            for j in range(7):
                x=(15.+j*6.33)*s
                base=41.+72.*sqrt(1.-(x/62.)**2)
                p.box(x,base+(116.-base)*.5,2.,4.88,116.-base,9.,STONE)
    for y,w,h,c in [(115.,124.,3.,CHALK),(117.,125.,1.,SEA),(118.5,123.,2.,GILT)]:
        port.box(0,y,0.,w,h,19.35,c)
    for j in range(-11,12):
        port.box(j*5.,122.,0,1.1,6.,17.,STONE)
    port.box(0,125.2,0,123.,1.46,18.,CHALK)


def export():
    mesh=bpy.data.meshes.new("Cistern • amphorae and the river's crest")
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    smallest=min(t.area for t in mesh.loop_triangles)
    assert smallest>1e-7,smallest
    obj=bpy.data.objects.new("Aster • the two pitchers",mesh)
    bpy.context.collection.objects.link(obj)
    mats=[geom.paint("Cut limestone, saffron cloth and tesserae"),
          geom.paint("Hammered bronze with gilt edging"),
          geom.paint("Lapis glaze and aged copper"),
          geom.paint("Sun drops",(1.,.53,.104))]
    for mat,rough,metal in zip(mats,[.82,.31,.25,.35],[.0,.52,.12,.0]):
        surface=mat.node_tree.nodes['Principled BSDF']
        surface.inputs['Metallic'].default_value=metal
        surface.inputs['Roughness'].default_value=rough
        mesh.materials.append(mat)
    palette=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for p,c in zip(mesh.polygons,geom.colors):
        if c in (GILT,AMBER,GLINT,OLD):p.material_index=1
        if c in (SEA,LAPIS,SKY,JADE,AZURITE,MINT):p.material_index=2
        if c==LAMP:p.material_index=3
        scale=.97+.03*sin(.494*p.index)
        rgba=(*[i/255.*scale for i in bytes.fromhex(c)],1.)
        for idx in p.loop_indices:
            palette.data[idx].color_srgb=rgba
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    file=ART/"amphorae.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(file),export_format="GLB",export_yup=True,
                    use_selection=True, export_cameras=False,export_lights=False)=={"FINISHED"}
    return file,smallest


def audit(path):
    raw=path.read_bytes()
    signature,ver,total,n,tag=struct.unpack_from('<4sIII4s',raw)
    assert (signature,ver,total,tag)==(b'glTF',2,len(raw),b'JSON')
    meta=json.loads(raw[20:20+n])
    assert len(meta['nodes'])==1 and set(meta['nodes'][0])=={'name','mesh'}
    assert len(meta['meshes'])==1 and 'textures' not in meta
    def data(i):
        a=meta['accessors'][i]
        v=meta['bufferViews'][a['bufferView']]
        kind={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        count={'SCALAR':1,'VEC3':3}[a['type']]
        step=np.dtype(kind).itemsize
        return np.ndarray((a['count'],count),kind,raw,28+n+v.get('byteOffset',0)+a.get('byteOffset',0),
                          strides=(v.get('byteStride',count*step),step))
    primitives=meta['meshes'][0]['primitives']
    chunks=[]
    for part in primitives:
        assert 'COLOR_0' in part["attributes"] and 'NORMAL' in part["attributes"]
        pos=data(part["attributes"]["POSITION"])
        indices=data(part["indices"]).ravel()
        assert len(indices)%3==0 and indices.max()<len(pos) and np.isfinite(pos).all()
        chunks.append(pos[indices.reshape(-1,3)])
    tris=np.concatenate(chunks)
    lo=tris.min(axis=1)
    hi=tris.max(axis=1)
    # Whole triangles, not just vertices, are excluded from the camera corridor.
    center=(lo[:,0]<=46.) & (hi[:,0]>=-46.)
    middle=(lo[:,1]<=287.) & (hi[:,1]>=130.)
    overlap=center & middle
    report=dict(metres=True,triangles=len(tris),draws=len(primitives),bytes=len(raw),
                lower=lo.min(axis=0).round(3).astype(float).tolist(),
                upper=hi.max(axis=0).round(3).astype(float).tolist(),
                min_y_lintel=float(lo[center & (lo[:,1]>287.),1].min()),
                max_y_lower=float(hi[center & (hi[:,1]<130.),1].max()),
                min_x_clearance=float(np.maximum(lo[middle,0],-hi[middle,0]).min()),
                blocked_triangles=int(overlap.sum()),
                spouts=[dict(origin=list(Vessel(s).o),direction=list(FLOW[int(s>0)]),
                             opening_radius=7.25) for s in (-1,1)])
    report["clear_spill_segments"]=spill_check(tris)
    print('AUDIT',report,flush=True)
    assert len(primitives)==4 and len(tris)<155000
    assert np.max(np.abs(tris[:,:,0]))<123 and np.max(np.abs(tris[:,:,2]))<49
    assert not overlap.any()
    return report


if __name__=="__main__":
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sculpture()
    target,sm=export()
    report=audit(target)
    report["minimum_triangle_area"]=sm
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"falls_jugs.blend"))
