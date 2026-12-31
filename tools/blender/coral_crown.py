"""The Elkhorn Crossing, a living crown over the sea lane to Coral Palace.

Run python -B tools/world_tour_blender.py coral_crown. Game metres, X across,
Y up, Z facing the arriving rider. Each arm follows its own sculpted spine.
"""
from math import sin, cos, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, Carving, blend, material, tone
from tour_paint import painted_glb

ART = ROOT / 'godot/art/coral'
REEF, GOLD, LUSTRE = range(3)
CORAL = ('861433', 'ed292d', 'ff5636', 'ffb36b')
FLAME = ('a71837', 'f53828', 'ff6c23', 'ffd183')
ROSE = ('8d123a', 'e91a45', 'ff5461', 'ffaf95')
MINT = ('075172', '04aea9', '1be7cc', 'aaffee')


def spine(controls):
    """Fair the bends of large antlers. The fourth coordinate carries breadth."""
    pts = [V(q) for q in controls]
    result = []
    for i,(b,c) in enumerate(zip(pts,pts[1:])):
        result.append(b)
        if (c-b).length>8.:
            a = pts[max(0,i-1)]
            d = pts[min(len(pts)-1,i+2)]
            result.append((9.*(b+c)-a-d)/16.)
    result.append(pts[-1])
    return result


def grow(g, controls, palette, n, name='antler'):
    """Flatten the fingers into fans, keeping a full, fluted volume at forks."""
    path = spine(controls)
    centers = [q.xyz for q in path]
    widths = [q.w for q in path]
    tangent = (centers[-1]-centers[-2]).normalized()
    r = widths[-1]
    last = centers[-1]
    centers.extend((last+tangent*(r*.61),last+tangent*(r*.93)))
    widths.extend((r*.77,r*.33))
    hand = controls[0][0]*.51 + controls[0][1]*.13
    rings = []
    for j,(origin,w) in enumerate(zip(centers,widths)):
        t = (centers[min(j+1,len(centers)-1)]-centers[max(j-1,0)]).normalized()
        transverse = t.cross(Z).normalized()
        front = transverse.cross(t)
        section = []
        for i in range(n):
            a = tau*i/n + hand + .11*sin(.43*j)
            shoulder = w*(1.+.068*cos(3*a-.32*j)+.058*sin(4*a+.23*j))
            side = transverse*(cos(a)*shoulder)
            depth = front*(sin(a)*w*(.70+.095*cos(.81*j+hand)))
            section.append(origin+side+depth)
        rings.append(section)

    def paint(j,i,p):
        base, middle, high, tip = palette
        age = j/(len(centers)-1)
        bud = max(0., (j+3-len(centers))*.5)
        sunlight = .64+.19*sin(i*tau/n+hand)+.14*sin(.46*j+hand)
        if name == 'crown':
            sunlight *= min(1., .12+p.y/75.)
        hue = blend(base, middle, sunlight)
        bloom = .11+.55*age**2 + .14*cos(i*3*tau/n+.36*j-hand)
        hue = blend(hue, high, max(0., min(1., bloom+bud*.23)))
        return blend(hue, tip, bud**2*.89)

    g.piece(rings, paint, REEF, name, smooth=(name=='anemone'))
    if name == 'crown':
        # Sparse patches of tiny corallites in the lee of the main forks.
        for j in (3,7,13,18,24,29):
            i = max(range(n),key=lambda i:rings[j][i].z)
            for u,v,r in ((.12,.24,.82),(.52,.05,.53),(.70,.52,.96)):
                r *= min(1.,widths[j]/8.)
                a = rings[j][i].lerp(rings[j][(i+1)%n],v)
                b = rings[j+1][i].lerp(rings[j+1][(i+1)%n],v)
                p = a.lerp(b,u)
                g.disk(p,Z,r,r*.93,r*.61,blend(palette[2],palette[3],.39),REEF,'corallite',5)


def finger(g, root, tip, points, palette=CORAL):
    controls = [(*p,tip+(root-tip)*(1.-i/(len(points)-1))**1.26)
                for i,p in enumerate(points)]
    # Bury the root inside the parent arm and flare just past the branch joint.
    controls[0] = (*points[0],root*.59)
    controls.insert(1, (*V(points[0]).lerp(V(points[1]),.45),root*.85))
    grow(g, controls, palette, 8 if root>4 else 6)


def west(g):
    # At the crest the west arm first passes behind its neighbour, crosses
    # forward over the central channel, then curls into the back of the reef.
    grow(g, [(-76,4,-1,14.7),(-78,17,-1,11.),(-73,29,-2,10.7),
             (-65,39,0,8.7),(-64,51,3,8.1),(-71,62,2,9.8),
             (-73,73,-1,7.2),(-67,84,-3,7.9),(-61,92,-2,7.1),
             (-62,103,2,8.2),(-57,114,2,7.7),(-48,121.4,0,6.4),
             (-33,123,-5,5.6),(-20,120,-7,5.3),(-10,124,-2,4.9),
             (-2,131,6,5.4),(8,132,7,4.7),(20,127,2,4.2),
             (30,131,-5,3.7),(34,138,-8,2.9),(39,141,-9,2.2)],
         CORAL, 12, 'crown')

    # The lower elbow and its sheltered, rose-red side of the passage.
    finger(g,9.,2.2,[(-75,20,0),(-86,30,4),(-91,39,7),(-98,42,6),(-102,49,3)])
    finger(g,4.4,1.8,[(-90,37,6),(-88,46,10),(-92,52,11),(-92,57,10)],FLAME)
    finger(g,2.9,1.5,[(-89,46,9),(-83,49,12),(-82,54,15)])
    finger(g,3.6,1.8,[(-86,30,4),(-95,29,6),(-101,32,6)],ROSE)
    finger(g,7.5,2.2,[(-71,32,-2),(-62,31,-5),(-55,37,-8),(-54,45,-7),(-50,49,-4)],ROSE)
    finger(g,3.9,1.8,[(-56,36,-8),(-52,36,-12),(-50,39,-13)],FLAME)
    finger(g,5.5,2.,[(-64,44,5),(-61,47,12),(-60,54,16),(-57,57,17)],FLAME)
    finger(g,3.2,1.5,[(-61,50,14),(-65,53,17),(-65,58,18)],ROSE)

    # A wide side spray frames pockets of sky between five splayed fingers.
    finger(g,8.4,2.3,[(-70,60,1),(-78,67,4),(-88,67,4),(-96,74,6),
                       (-98,83,8),(-103,91,6)],FLAME)
    finger(g,4.7,2.,[(-91,70,4),(-97,67,2),(-102,68,0)],ROSE)
    finger(g,6.1,2.1,[(-81,67,4),(-84,75,8),(-81,82,10),(-85,90,12),(-83,96,15)])
    finger(g,3.9,1.8,[(-82,80,10),(-76,85,13),(-75,91,13)],FLAME)
    finger(g,3.2,1.7,[(-85,89,12),(-91,92,11),(-92,96,9)],ROSE)
    finger(g,3.9,1.7,[(-98,82,7),(-93,87,8),(-92,90,9)])
    finger(g,8.,2.5,[(-69,61,-2),(-61,69,-6),(-55,72,-6),(-54,79,-4),(-50,83,0)])
    finger(g,4.,2.,[(-59,70,-6),(-53,67,-7),(-50,68,-9)],FLAME)
    finger(g,3.6,1.7,[(-55,73,-5),(-57,76,0),(-58,77,6)],ROSE)

    # Three forked fins grow above the outer shoulder and into the crown.
    finger(g,7.3,2.3,[(-63,96,-2),(-71,104,-4),(-78,114,-3),(-77,124,-5),
                       (-83,131,-7),(-82,137,-8)],ROSE)
    finger(g,5.,2.3,[(-72,106,-3),(-80,105,1),(-87,111,3),(-96,112,4),(-101,118,8)],CORAL)
    finger(g,3.4,1.7,[(-87,111,3),(-87,118,4),(-91,123,7)],FLAME)
    finger(g,3.,1.7,[(-96,112,4),(-96,106,5),(-99,104,5)])
    finger(g,4.9,1.8,[(-78,115,-4),(-71,120,-2),(-68,128,-1),(-70,133,2)],FLAME)
    finger(g,3.2,1.6,[(-81,129,-7),(-87,130,-5),(-91,134,-5)])
    finger(g,5.6,2.,[(-60,107,2),(-53,104,6),(-50,99,10),(-51,94,13)],FLAME)
    finger(g,5.8,2.4,[(-52,119,1),(-53,126,5),(-59,132,4),(-57,140,2),(-53,143,1)])
    finger(g,4.,1.9,[(-54,127,5),(-47,130,8),(-44,136,11)],ROSE)
    finger(g,2.7,1.4,[(-59,133,4),(-63,136,4),(-65,140,4)],FLAME)
    finger(g,4.7,1.9,[(-33,122,-5),(-26,130,-10),(-27,136,-12),(-24,142,-12)],FLAME)
    finger(g,3.4,1.6,[(-27,136,-12),(-33,138,-11),(-34,142,-10)])
    finger(g,4.2,1.9,[(1,131,6),(0,137,10),(5,141,10),(5,143,9)],FLAME)
    finger(g,2.7,1.5,[(0,137,10),(-5,138,11),(-7,142,10)],ROSE)
    finger(g,3.5,1.8,[(16,129,4),(19,135,7),(17,141,10)])
    finger(g,2.8,1.6,[(32,134,-7),(28,139,-6),(28,142,-6)],FLAME)
    finger(g,3.4,1.5,[(-97,42,6),(-102,42,10),(-103,45,11)],FLAME)
    finger(g,2.9,1.4,[(-91,52,11),(-97,54,13),(-99,57,12)],ROSE)
    finger(g,3.8,1.6,[(-64,50,1),(-72,51,2),(-75,57,2),(-80,59,2)])
    finger(g,2.7,1.3,[(-72,52,2),(-76,49,3),(-78,50,3)],FLAME)
    finger(g,3.,1.4,[(-98,76,6),(-102,78,6),(-104,83,3)])
    finger(g,2.7,1.35,[(-57,104,5),(-52,108,9),(-52,113,10)],ROSE)
    finger(g,2.5,1.4,[(-88,118,5),(-84,122,7),(-84,125,7)])
    finger(g,2.9,1.4,[(-36,130,7),(-39,127,9),(-42,127,8)],FLAME)


def east(g):
    grow(g, [(74,4,3,14.),(70,19,3,11.7),(71,28,0,10.8),
             (79,42,-4,8.5),(76,53,-2,9.4),(66,63,3,8.2),
             (62,75,4,7.2),(67,83,0,9.1),(71,94,-2,7.8),
             (68,104,-2,8.7),(57,111,-4,7.9),(50,120,-3,6.2),
             (38,122,3,5.5),(29,120,6,4.9),(19,122,5,5.1),
             (10,127,-5,4.4),(0,125,-8,4.3),(-7,130,-6,5.3),
             (-15,133,1,4.6),(-26,128,6,3.9),(-35,129,7,3.1),
             (-39,134,9,2.1)], FLAME, 12, 'crown')

    finger(g,8.6,2.1,[(71,21,4),(62,30,8),(60,38,10),(53,42,9),(51,49,8)])
    finger(g,4.2,1.9,[(60,37,10),(64,43,12),(63,48,15)],FLAME)
    finger(g,3.4,1.7,[(55,41,9),(50,39,7),(49,36,6)],ROSE)
    finger(g,9.,2.4,[(75,35,-2),(86,36,1),(95,43,2),(96,51,5),(102,57,8)],CORAL)
    finger(g,5.,2.,[(85,36,1),(92,30,6),(99,29,8),(102,33,11)],FLAME)
    finger(g,4.,1.6,[(95,43,2),(90,49,6),(91,54,7)],ROSE)
    finger(g,3.1,1.5,[(96,51,5),(103,47,5)])
    finger(g,5.2,2.2,[(77,45,-4),(84,50,-10),(84,57,-13),(88,60,-16)],FLAME)

    finger(g,7.5,2.4,[(69,61,1),(77,67,4),(86,66,5),(93,70,7),(100,69,11)],ROSE)
    finger(g,4.9,2.1,[(82,67,5),(86,74,8),(93,79,10),(94,84,10)],CORAL)
    finger(g,3.8,1.6,[(85,74,8),(82,79,11),(84,84,14)],FLAME)
    finger(g,7.6,2.6,[(63,74,3),(55,69,5),(53,62,4),(50,59,3)],FLAME)
    finger(g,3.8,1.6,[(54,67,5),(50,70,7),(49,75,9)])
    finger(g,4.5,2.,[(64,79,6),(68,84,12),(65,90,16),(60,92,17)],ROSE)
    finger(g,3.2,1.6,[(66,89,15),(71,94,18),(71,99,18)],FLAME)

    finger(g,8.1,2.4,[(68,89,-1),(77,95,2),(88,94,2),(96,98,-1),
                       (98,107,-2),(103,111,-3)])
    finger(g,4.4,2.,[(88,94,2),(94,89,3),(100,89,5)],FLAME)
    finger(g,4.8,1.8,[(96,99,-1),(91,105,1),(90,113,3),(93,117,6)],ROSE)
    finger(g,6.,2.3,[(78,95,2),(82,104,6),(78,111,8),(79,120,9),(85,127,12)],FLAME)
    finger(g,4.2,1.9,[(78,112,8),(72,116,12),(72,123,14)])
    finger(g,3.,1.6,[(80,122,10),(76,128,10),(77,133,13)],ROSE)
    finger(g,6.8,2.6,[(65,106,-3),(65,116,-5),(59,125,-8),(62,133,-5),(61,138,-7)],ROSE)
    finger(g,3.7,1.8,[(60,125,-8),(54,126,-10),(51,132,-9)],FLAME)
    finger(g,3.3,1.6,[(62,132,-5),(68,135,-6),(69,140,-4)])
    finger(g,6.3,1.9,[(69,94,-3),(60,94,-6),(54,99,-9),(50,98,-10)])
    finger(g,3.5,1.8,[(61,94,-6),(60,87,-10),(56,84,-12)],ROSE)
    finger(g,5.3,2.,[(42,120,2),(45,129,6),(43,137,9),(46,142,9)])
    finger(g,3.5,1.6,[(45,129,6),(50,133,10),(53,138,10)],FLAME)
    finger(g,4.2,1.8,[(9,127,-6),(13,134,-9),(12,140,-11)],ROSE)
    finger(g,3.5,1.9,[(-14,132,0),(-16,139,-2),(-13,144,-4)],CORAL)
    finger(g,2.8,1.6,[(-27,128,6),(-25,135,11),(-27,139,13)],FLAME)
    finger(g,3.,1.45,[(91,31,6),(91,25,6),(95,21,7)],ROSE)
    finger(g,2.6,1.4,[(96,52,6),(93,57,8),(94,60,10)],FLAME)
    finger(g,3.,1.65,[(60,35,10),(56,35,13),(54,32,16)],ROSE)
    finger(g,3.8,1.65,[(76,61,-1),(80,57,5),(79,53,8),(74,51,9)],CORAL)
    finger(g,3.2,1.4,[(94,69,8),(99,74,9),(102,79,9)],FLAME)
    finger(g,2.9,1.4,[(97,73,9),(94,76,14),(94,78,16)])
    finger(g,3.1,1.3,[(89,94,2),(89,99,5),(87,101,6)],FLAME)
    finger(g,2.6,1.25,[(91,111,3),(86,113,4),(85,117,5)])
    finger(g,3.1,1.4,[(66,112,-4),(70,115,-8),(72,121,-8)],FLAME)


def footing(g, sign):
    x = sign*(75 if sign<0 else 74)
    slate = ['152f50','233455','3c4880','586291','9aa0c5']
    g.tiers([(x,-6,0,23.,18.),(x,1.,0,23.7,17.8),(x,5.,0,20.,16.),
             (x,9.,0,18.,14.),(x,11.,0,14.,11.)], 12, slate, rough=.09)
    blocks = [(-19,1,6.,5.,9),(-14,9,6.,6.,11),(-9,14,6.2,5.,6),
              (-1,15,7.1,5.,8),(6,13,6.,6.,12),(14,9,7.,7.,8),
              (19,3,6.7,7.,5),(15,-6,8.,7.,11),(5,-11,7.,7.,9),
              (-1,-15,6.,5.,6),(-12,-9,8.,8.,11),(-18,-5,5.,6.,5)]
    for i,(dx,z,w,d,height) in enumerate(blocks):
        h = height+2*sin(i*3.9+sign)
        u = x+dx*sign
        off = sign*(1.2+.6*cos(i))
        g.tiers([(u,-4,z,w,d),(u,h*.34,z,w*.95,d*.94),
                 (u+off,h*.78,z+.37,w*.83,d*.72),
                 (u+off,h,z+.36,w*.57,d*.53),(u+off*.9,h+.72,z,w*.4,d*.32)],
                7,slate,rough=.12,phase=.42*i+sign)


def anemone(g, center, size, phase):
    x,y,z = center
    for j in range(9):
        a = phase+tau*j/9
        h = size*(.70+.32*sin(4.9*j+phase)**2)
        length = (.75+.27*cos(2.41*j))*size
        dx,dz = length*cos(a),length*.67*sin(a)
        w = .14*size
        grow(g, [(x+.17*dx,y,z+.17*dz,1.31*w),
                 (x+.32*dx,y+h*.25,z+.32*dz,1.08*w),
                 (x+.8*dx,y+h*.52,z+.8*dz,.79*w),
                 (x+dx,y+h*.75,z+dz,.68*w),
                 (x+dx*.89,y+h,z+dz*.89,.84*w)], MINT, 6,'anemone')
    grow(g, [(x,y,z,size*.21),(x,y+.63*size,z-.4,.16*size),
             (x-.7,y+.91*size,z+.3,.121*size),(x,y+1.22*size,z,.133*size)],MINT,7,'anemone')


def plate(g, center, width, lean):
    # Folded shelves of sun coral between the dark feet and the sea.
    x,y,z = center
    rings = []
    for i in range(15):
        front, back = [], []
        for v,h in ((0,.19),(.39,.64),(.8,.93),(1.,1.)):
            u = i/7.-1.
            d = width*h*u
            r = width*(.75+.05*sin(5.*u)-u*u*.35+.05*(-1)**i)
            p = V((x+d,y+d*lean+v*r,z+v*width*(.31+.047*(-1)**i)))
            front.append(p+Z*(.29+.05*v))
            back.append(p-Z*.23)
        rings.append(front+back[::-1])
    def paint(j,i,p):
        color = ('9b1941','f94b39','ff9830','ffda74')[min(i,7-i)]
        return blend(color,'ae2842',.08 if j%2 else .26)
    g.piece(rings,paint,REEF,'sun coral')


def strand(g, origin, number, scale):
    # A brass filament carries seed pearls above a larger, weighted drop.
    x,y,z = origin
    end = y-scale*(3.6*number+1.2)
    g.tube([origin,(x,end,z)],.31*scale,'ffb33c',GOLD,6,'filament')
    for i in range(number):
        height = y-scale*(3.6*(i+1)+1.2)
        r = scale*(1.91 if i==number-1 else .94+.12*i)
        g.tiers([(x,height+r*dy,z,r*b,r*b) for dy,b in
                 [(-.97,.21),(-.61,.79),(.11,1.),(.73,.70),(.97,.26)]],
                7,['ffb385','fff3cc','a1defd','f8e5fc','fffbea'],LUSTRE,'seed pearl',smooth=True)
    g.tiers([(x,end+scale*dy,z,scale*b,scale*b) for dy,b in [(1.25,1.64),(1.63,1.68),(2.46,.41)]],
            8,['b75a23','ffdc76','ffae2c'],GOLD,'clasp')


def build():
    ART.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = Carving('crown')
    for build_side in (west,east):
        build_side(g)
    for sign in (-1,1):
        footing(g, sign)
    for center, scale, phase in [((-62,8,11),11.2,1.8),((-85,8,12),8.7,.4),
                                 ((62,8,10),10.,2.4),((83,9,11),11.1,4.1),
                                 ((-70,7,-12),9.,.35),((79,7,-12),9.3,.76)]:
        anemone(g,center,scale,phase)
    for center, size, lean in [((-75,9,14),9.4,.33),((-72,7,17),7.8,-.21),
                               ((72,8.5,15),9.9,-.25),((77,6.7,18),7.7,.28)]:
        plate(g,center,size,lean)
    for point, count, scale in [((-94,71,6),3,1.),((-55,72,-6),4,1.13),
                                ((-51,95,13),2,.94),((-87,111,3),3,1.05),
                                ((54,99,-9),4,1.12),((89,94,2),3,1.),
                                ((100,69,11),2,.92),((53,42,9),4,1.13)]:
        strand(g,point,count,scale)
    mats = [material('Elkhorn · mineral bloom',.48,.05),
            material('Elkhorn · brass thread',.34,.36),
            material('Elkhorn · seed pearls',.23,.06,(.13,.088,.072))]
    obj = g.finish(mats,release_geometry=True)
    obj.data.calc_loop_triangles()
    count = len(obj.data.loop_triangles)
    print('Crown',count,'triangles',flush=True)
    assert count<=22000 and all(t.area>1e-8 for t in obj.data.loop_triangles)
    painted_glb(obj,ART/'crown.glb')


if __name__=='__main__':
    build()
