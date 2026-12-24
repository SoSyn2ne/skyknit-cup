"""Sunflower choir above the Elven Forest. All dimensions are Godot metres.

The gallery faces +Z, the eastern lantern addresses the approaching pilot,
and the feet of the supporting boughs gather 50m below the terrace.
Build via tools/world_tour_blender.ps1 -Model forest_treetop.
"""
from math import atan2, cos, sin, pi, tau, hypot
from pathlib import Path
from random import Random
import json
import struct
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import Frame, face, join, HONEY, SUN


ART = geo.ROOT / 'godot/art/forest/cathedral.glb'
QA = geo.ROOT / 'artifacts/grand-prix/world-tour/qa/forest_treetop'
rng = Random(1498)
BRONZE, GILT, GOLD, SUNRAY = '8F4728', 'D28533', 'FFBC4D', 'FFE494'
CREAM, SHELL, MARBLE, CHALK = 'EAC99D', 'C59570', 'FFE7BB', 'FFF5DC'
NIGHT, PATINA, JADE, AZURE, SEA = '11233F', '09525E', '088580', '28B9AB', '86F3D3'
PEACH, BERRY, PINK, BLUSH = 'FCA897', 'A3245C', 'F84A8D', 'FF9CCB'
BARK, WOOD, CEDAR, TIMBER = '392335', '693446', '9D5245', 'B87745'
FERN, LEAF, TIP = '0F4945', '438341', 'A9CB45'


def bez(p, q, r, s, n=8):
    a, b, c, d = map(Vector, (p, q, r, s))
    return [a*(1-t)**3 + b*(3*t*(1-t)**2) + c*(3*t*t*(1-t)) + d*t**3
            for t in (i/n for i in range(n+1))]


def stem(f, path, radius, paint, n=6, end=None):
    """Tapered swept sections, with a transported normal for curved veins."""
    path = [Vector(p) for p in path]
    axis = (path[1]-path[0]).normalized()
    u = axis.orthogonal().normalized()
    end = radius if end is None else end
    for i, point in enumerate(path):
        axis = (path[min(i+1, len(path)-1)]-path[max(i-1, 0)]).normalized()
        u = (u-axis*u.dot(axis)).normalized()
        v = axis.cross(u)
        r = radius+(end-radius)*i/(len(path)-1)
        ring = [f.v(*(point+r*(u*cos(tau*j/n) + v*sin(tau*j/n)))) for j in range(n)]
        if not i:
            face(ring[::-1], paint if isinstance(paint, str) else paint[0])
        else:
            join(last, ring, paint)
        last = ring
    face(last, paint if isinstance(paint, str) else paint[0])


def tier(f, section, n=48):
    for i, (y, xrad, zrad, color) in enumerate(section):
        rim = [f.v(xrad*sin(q*tau/n), y, zrad*cos(q*tau/n)) for q in range(n)]
        if i:
            join(last, rim, color)
        else:
            face(rim[::-1], color)
        last = rim
    face(last, color)


def garland(f, amount=6):
    """Leaf rosettes with pendant clusters of pink florets."""
    for i in range(amount):
        x = (i-(amount-1)*.5)*1.7
        z = rng.uniform(-.8, .8)
        y = rng.uniform(-.5, .5)
        drop = rng.uniform(3., 10.)
        if i % 3 == 0:
            drop *= 1.45
        for s in [-1, 1]:
            g = f.offset(x, y, z, rng.uniform(-.6, .6))
            a, b = g.v(0, 0, 0), g.v(3.5*s, rng.uniform(1., 3.), -.7)
            ring = [g.v(1.35*s, dy, dz) for dy, dz in
                    [(.7, .74), (2.43, 0), (1., -.71), (-.6, 0)]]
            if s > 0:
                ring.reverse()
            for k in range(4):
                face([a, ring[k], ring[k-1]], FERN if k > 1 else LEAF)
                face([ring[k-1], ring[k], b], LEAF if k > 1 else TIP)
        shade = [PINK, BLUSH, PEACH] if i % 3 else [BERRY, PINK, BLUSH]
        for j in range(4):
            d = drop*j*.22
            r = 1.44-.23*j
            bloom = f.offset(x+.45*sin(j*1.4+i), y-d, z+.34*sin(j*1.5))
            bloom.lathe(5, (-.30*drop, r*.25),
                        [(-.12*drop, r, shade[min(j, 2)]), (.12, .66*r, shade[2])],
                        phase=rng.random())


def blossom(f):
    """The main deck grows out of a folded, eight-petalled orchid."""
    tier(f, [(-69., 9., 8., BARK), (-49., 15., 13., WOOD), (-27., 20., 17., CEDAR),
             (-13., 48., 29., CREAM), (-7., 69., 41., SHELL), (-5., 76., 45., BRONZE),
             (-3., 78., 46., GOLD), (-1., 78., 46., MARBLE), (0., 78., 46., TIMBER)], 64)
    for k in range(8):
        a = tau*(k+.5)/8.
        sn, cs = sin(a), cos(a)
        # Midrib and recurved lips of each petal follow different radii.
        def folded(t, v):
            angle = a+v*(.051+.415*sin(t*pi)**.69)
            r = .13+.946*sin(t*pi*.535)-.12*(1-v*v)*sin(t*pi)
            height = -49.+t*56.+(3.+13.*abs(sn))*t**6+6.*v*v*sin(t*pi)
            return (87.*r*sin(angle), height, 52.*r*cos(angle))
        for back in [0, 1]:
            for j in range(11):
                row = [f.v(x, y-1.95*back, z) for x, y, z in
                       (folded(j/10., (i-4)/4.) for i in range(9))]
                if j:
                    for i in range(8):
                        verts = [last[i], last[i+1], row[i+1], row[i]]
                        tint = [PEACH, BLUSH, CREAM, MARBLE][min(i, 7-i)]
                        face(verts if back else verts[::-1], tint if back else CREAM)
                last = row
        for v in [-1, 0, 1]:
            path = [folded(j/10., v) for j in range(11)]
            stem(f, path, 1.9 if v == 0 else 1.1, (GILT, GOLD, SUNRAY), 6, .52)
        # Wrapped wooden braces taper to the outer rim.
        p = bez((12*cs, -56., -11*sn), (34*sn, -23, 19*cs),
                (76*sn, -31, 42*cs), (77*sn, -.8, 44*cs))
        stem(f, p, 7.7, (BARK, WOOD, CEDAR, TIMBER, WOOD), 10, 2.05)
        for side in [-1, 1]:
            q = a+side*.34
            p = bez((15*sn, -50., 9*cs), (53*sn, -20., 34*cs),
                    (65*sin(q), -32., 37*cos(q)), (73*sin(q), -2, 43*cos(q)))
            stem(f, p, 3.7, (WOOD, CEDAR, GILT), 6, 1.4)
        # Hanging ivy forms teardrops in the negative space between roots.
        p = [(75*sin(a+t*.785), -2.-24.*sin(pi*t), 44*cos(a+t*.785))
             for t in [i/12. for i in range(13)]]
        stem(f, p, .83, (FERN, LEAF, GILT))
        orb = f.offset(*p[6])
        orb.lathe(7, (-9., .13), [(-5.6, 1.93, GOLD), (-4.3, 2.38, HONEY),
                                   (-1.4, .84, SUN), (1., .59, BRONZE)])
    for layer in range(5):
        r = .901+.017*layer
        y = .15+layer*.29
        tier(f, [(y-.48, 72*r, 44*r, BARK), (y, 72*r, 44*r, CEDAR if layer%2 else TIMBER)])


def rotunda(f, rad, height, bays, roof, scale):
    """Gold-edged twisted lantern roof, petal cupola and pinion."""
    r, h = rad, height
    tier(f, [(0, r, r, SHELL), (.09*h, r*1.06, r*1.06, GOLD), (.14*h, r, r, CREAM),
             (.22*h, .88*r, .88*r, MARBLE), (.84*h, .88*r, .88*r, PATINA),
             (.96*h, 1.04*r, 1.04*r, CREAM), (h, 1.1*r, 1.1*r, GOLD)], bays*3)
    for i in range(bays):
        bay = f.offset(yaw=tau*i/bays).offset(z=.89*r, y=.22*h)
        w = r*sin(pi/bays)
        pane = [(s*tx*w, ty*h) for s, line in [(-1, [(1., .0), (.85, .35), (.62, .5)]),
                                                (1, [(0., .641), (.62, .5), (.85, .35), (1., .0)])]
                for tx, ty in line]
        bay.prism(pane, -2., .31, HONEY if i%2 else SEA, BRONZE)
        for s in [-1,1]:
            path = bez((s*w, 0, .72), (s*.97*w, .38*h, .72),
                       (s*1.02*w, .5*h, .49), (0, .652*h, .48), 6)
            stem(bay, path, .55*scale, (GILT, GOLD, CREAM), 5, .27*scale)
        bay.box(0, .30*h, .59, .33*scale, .61*h, .5*scale, GILT)
        bay.lathe(6, (.12*h, .07*scale), [(.21*h, 1.07*scale, GOLD), (.31*h, .10*scale, MARBLE)], z=.8)
    # Raised roof gathers into a spiral of chased copper ribs.
    def fold(a, t):
        phase = a+.59*t**1.57
        depth = cos(a*bays)
        radius = r*(.106+1.15*(1.-t)**2.06)*(1.+.071*depth)
        return (radius*sin(phase), h+roof*(t-.083*depth*(1.-t)**2), radius*cos(phase))
    for j in range(11):
        ring = [f.v(*fold(tau*i/(bays*4), j/10.)) for i in range(bays*4)]
        if j:
            join(last, ring, (PATINA, JADE, AZURE, JADE) if j<6 else (JADE, AZURE, SEA, AZURE))
        else:
            face(ring[::-1], PATINA)
            lip = [f.v(x, y-.91*scale, z) for x,y,z in (fold(tau*i/(bays*4),0.) for i in range(bays*4))]
            join(lip, ring, (GILT, GOLD))
            face(lip[::-1], SHELL)
        last = ring
    for i in range(bays):
        a = tau*i/bays
        stem(f, [fold(a,j/10.) for j in range(11)], .618*scale, (SUNRAY, GOLD, GILT), 5, .23*scale)
    tip = f.offset(y=h+roof)
    tip.lathe(9, (-2.*scale, r*.13), [(1.*scale, r*.152, GOLD), (3.*scale, .77*scale, BRONZE),
                                       (4.9*scale, 1.52*scale, SUN), (6.5*scale, .83*scale, HONEY),
                                       (12.*scale, .055*scale, GOLD)])
    for s in [-1, 1]:
        stem(tip, bez((0,0,0), (s*4.*scale,3.*scale,0), (s*2.8*scale,5.2*scale,0),
                      (0,9.*scale,0),6), .51*scale, GOLD, 5, .13*scale)


def rosace(f):
    """Radial panes recessed into a bronze disc, readable from the east."""
    def polar(a, r, z):
        return (r*cos(a), r*sin(a), z)
    def ring(r, width, at, c, steps=48):
        faces = [[f.v(*polar(i*tau/steps, d, at+depth)) for i in range(steps)]
                 for d, depth in ((r-width, -.6), (r+width, -.6), (r+width, 0.), (r-width, 0.))]
        for i in range(4):
            join(faces[i-1], faces[i], c)
    f.prism([polar(i*tau/52, 22, 0.)[:2] for i in range(52)], -.3, 1.3, NIGHT, WOOD)
    for r,w,z,color in [(22,1.14,1.77,CREAM), (21.54,.49,2.06,GOLD), (19,.7,2.52,GILT),
                        (18.61,.35,2.9,CHALK), (5.45,.56,3.3,GOLD), (4.98,.35,3.61,SUNRAY)]:
        ring(r,w,z,color)
    # The petals share a root at the solar centre and taper separately at the tips.
    for i in range(16):
        a = tau*i/16
        verdure = [polar(a+side*offset, radius, 2.08) for side, arc in
                  [(-1, [(0.,5.), (.123,7.4), (.178,12.1), (.151,15.2)]),
                   (1, [(0.,19.), (.151,15.2), (.178,12.1), (.123,7.4)])]
                  for offset, radius in arc]
        # explicitly fan-triangulate the rose tracery
        mid = f.v(*polar(a, 13.45, 2.46))
        outer = [f.v(*v) for v in verdure]
        for k in range(len(outer)):
            face([mid, outer[k-1], outer[k]], HONEY if k<5 else SUN)
        stem(f, [(*p[:2], 2.89) for p in verdure+[verdure[0]]], .27, (GOLD, GILT), 5)
        rib = [polar(a + .025*sin(j*pi/6), 5.+j*1.85, 2.84) for j in range(7)]
        stem(f,rib,.25,GILT,4,.079)
        stone = [polar(a+q, r, 3.)[:2] for q,r in [(0,19.22), (.054,20.13), (0.,21.04), (-.054,20.13)]]
        f.prism(stone,2.03,2.97, AZURE if i%2 else PINK, GOLD)
    f.prism([polar(i*tau/24, 4.9, 0.)[:2] for i in range(24)], 1.59,3.33, HONEY, GILT)
    star = [polar(i*tau/16, 2.5 if i%2 else 5.28, 0.)[:2] for i in range(16)]
    f.prism(star,3.35,3.78,SUN,SUNRAY)


def clerestory(f, side):
    """A lantern of blue petal glass for viewers coming along either transept."""
    for layer in [0,1]:
        r = 10.6-.96*layer
        f.prism([(r*cos(tau*i/32),r*sin(tau*i/32)) for i in range(32)],
                -3.,.63*layer, BRONZE if layer else MARBLE, GOLD if layer else GILT)
    for j in range(10):
        a = tau*j/10.
        pane = [(r*cos(a+t),r*sin(a+t)) for t,r in
                [(0.,1.8),(-.26,5.),(-.21,7.5),(0.,9.3),(.21,7.5),(.26,5.)]]
        f.prism(pane,.66,1.13, SEA if j%2 else SUN, GILT)
        stem(f, [(x,y,1.31) for x,y in pane+[pane[0]]], .19, GOLD, 5)
    f.prism([(2.23*cos(tau*i/15),2.23*sin(tau*i/15)) for i in range(15)],.6,1.73,HONEY,GOLD)
    for s in [-1,1]:
        branch = bez((0.,-14.,-1.),(s*17.,-4.,-.2),(s*14.,8.,-.4),(0.,15.,-1.),10)
        stem(f,branch,.85,(SHELL,MARBLE,CREAM,GOLD),7,.37)
        for i in [3,4,6,7]:
            x,y,z = branch[i]
            plume = bez((x,y,z),(x+4*s,y+1.,z),(x+5*s,y+4.,z-1.),(x+4*s,y+5.,z-2.),5)
            stem(f,plume,.72,(GOLD,CREAM),5,.045)
    garland(f.offset(-2.9*side,-10.4,1.7),6)


def arcade(f, side):
    """Five curved bays form one glazed, gold-ribbed transept."""
    def arc(t):
        return (22.+50.*t)*side, 7.-12.*sin(t*pi)+5.*t
    for i in range(5):
        x0,z0 = arc(i/5.)
        x1,z1 = arc((i+1)/5.)
        bay = f.offset((x0+x1)*.5, 2., (z0+z1)*.5, atan2((z0-z1)*side, (x1-x0)*side))
        w = .54*hypot(x1-x0,z1-z0)
        h = 31.-4.6*sin((i+.5)*pi/5.)
        bay.box(0,h*.5,0,2.1*w,h,20., PATINA, BARK)
        bay.box(0,1.,0,2.1*w,2.5,22.8,GILT, CREAM)
        for direction in [1,-1]:
            wall = bay.offset(yaw=pi if direction < 0 else 0).offset(z=10.15)
            wall.prism([(-.92*w,2.),(-.89*w,h*.59),(-.55*w,.8*h),(0,h-.9),
                        (.55*w,.8*h),(.89*w,h*.59),(.92*w,2.)],-.22,.23,
                       SUN if direction==1 else SEA, BRONZE)
            for s in [-1,1]:
                rail = bez((s*w,0,.5), (s*(w-.9),h*.55,1.54),
                           (s*1.085*w,h*.67,1.5), (0,h-.9,.71),6)
                stem(wall,rail,1.28,(CREAM,SHELL,MARBLE),6,.49)
                trail = bez((0,2.,.75),(0,.45*h,.75),(s*.53*w,.53*h,.75),
                            (s*.62*w,.735*h,.75),5)
                stem(wall,trail,.41,(GILT,GOLD),5,.27)
            wall.prism([(0,h*.48),(-1.6,h*.62),(0,h*.84),(1.6,h*.62)],.61,.94,JADE,GILT)
            wall.box(0,h,0,2.22*w,1.26,2.7,GOLD,GILT)
            wall.box(0,h*.33,.61,2.*w,.56,1.,BRONZE)
        # Sagging copper-green vaults with a gilt ridge.
        contour = [(-12.,-.8), (-6.,1.9), (0,8.9), (6.,1.9), (12.,-.8)]
        roof = bay.offset(y=h+.7,yaw=pi*.5)
        for a,b in zip(contour,contour[1:]):
            roof.beam(a,b,.87,0,w*2.5,JADE,PATINA)
            roof.beam(a,b,.62,w,.61,GOLD,GILT)
        roof.box(0,9.,0,1.33,1.18,2.5*w,GOLD)
        balcony = bay.offset(z=13., y=-.3)
        balcony.box(0,0,0,2.45*w,1.48,9.,TIMBER,CREAM)
        balcony.box(0,3.4,4.6,2.4*w,.59,.72,GOLD)
        for k in range(-2,3):
            balcony.lathe(5,(0,.44),[(2.,.31,SHELL),(3.72,.48,MARBLE)],x=w*k*.48,z=4.66)
        garland(balcony.offset(y=3.,z=5.3),6)


def choir(f):
    nave = f.offset(z=-6.)
    tier(nave, [(0.,33.,30.,WOOD),(5.,35.,34.,CREAM),(8.,33.,30.,GOLD),
                (63.,30.,29.,PATINA),(69.,31.,30.,MARBLE)],40)
    # Crown of the basilica, flanked by two tall silver bell towers.
    rotunda(nave.offset(y=60.), 31., 25., 12, 54., 1.48)
    for side in [-1,1]:
        rotunda(f.offset(32.*side,1.,-24.), 12.9, 75., 7, 40., 1.14)
        arcade(f,side)
        out = f.offset(70.*side,0.,10.,side*.74)
        tier(out,[(-16.,4.,4.,WOOD),(-8.,13.,13.,CREAM),(-2.,22.,22.,GILT),(0,22.,22.,MARBLE)],24)
        rotunda(out, 16.1, 38., 8, 35., 1.)
        clerestory(out.offset(y=20.,z=16.2),side)
        for j in range(-3,4):
            at = out.offset(yaw=j*pi/7.).offset(z=20.)
            at.box(0,3.,0,9.,.48,.51,GOLD)
            for k in [-1,0,1]:
                at.box(k*3.,1.5,0,.42,3.,.52,CREAM)
            garland(at.offset(y=2.5,z=.5),4)
            stem(at, bez((0,-.4,.6),(0,-9.,.2),(0,-14.,-9.),(0,-18.,-16.)),
                 1.26, (GILT, MARBLE, CREAM), 6, 1.64)
    # Sunflower choir screen and canopied main entrance.
    g = f.offset(z=24.)
    shape = [(-25.,0.),(-25.,44.),(-21.,57.),(-12.,66.),(0,77.),(12.,66.),
             (21.,57.),(25.,44.),(25.,0.)]
    g.prism(shape,-22.,2.,WOOD,SHELL)
    for side in [-1,1]:
        stem(g,bez((side*25.,0.,2.), (side*21.,33.,5.), (side*36.,46.,5.),
                   (0,78.,3.),14),3.35,(CREAM,MARBLE,GILT),8,1.3)
        stem(g,bez((side*25.,2.,4.), (side*26.,31.,9.), (side*33.,46.,7.),
                   (0,78.,4.8),12),.82,(GOLD,SUNRAY),6,.39)
        for j in range(4):
            x = side*(11.+j*3.56)
            g.lathe(7,(1.,1.32),[(5.,1.25,CREAM),(11.+j*2.2,.8,MARBLE),
                                  (13.1+j*2.2,1.2,GILT),(20.+j*2.6,.05,GOLD)],x=x,z=4.)
        arch = bez((side*8.,1.,6.),(side*7.,10.,7.),(side*8.,14.,8.),(0,20.,7.),9)
        stem(g,arch,1.51,(CREAM,GILT,GOLD),7,.66)
        for i in [-1,1]:
            g.box(side*(3.53+1.54*i),8.,3.2,.54,12.1,1.4,BRONZE)
        # Front staircase, ending in the open terrace.
        for j in range(5):
            g.box(side*5.8,.35+j*.57,14.1-j*1.37,11.6,1.23,1.48,CREAM,TIMBER)
    g.prism([(-7.,2.),(-6.,12.),(0,19.),(6.,12.),(7.,2.)],1.77,2.76,HONEY,GILT)
    g.box(0,10.,3.2,.65,16.,1.24,BRONZE)
    rosace(g.offset(y=43.,z=3.3))
    for s in [-1,1]:
        rotunda(f.offset(28.5*s,1.,21.5), 8., 49., 6, 29., .75)
        garland(f.offset(23.*s,6.,33.),7)
        # Bending tracery from pavement to either side of the rose.
        stem(g, bez((s*17.,2.,17.),(s*17.,17.,10.),(s*26.,26.,10.),
                    (s*26.,47.,4.)),1.6,(MARBLE,SHELL,GOLD),7,.52)
        for i in range(3):
            x = s*(9.+5.65*i)
            foot = f.offset(x,1.2,39.7-1.42*i)
            foot.lathe(7,(0,1.),[(1.4,.72,GILT),(5.8,.39,MARBLE),(6.4,1.18,BRONZE),
                                 (8.2,1.18,SUN),(10.,.08,GOLD)])
    # Gilded seams around the wide front loggia, and blossom balustrades.
    for side in [-1,1]:
        for i in range(9):
            t0 = .19+i*.137
            t1 = t0+.137
            a,b = [(78.*side*sin(t),.7,46.*cos(t)) for t in (t0,t1)]
            p = (a[0],4.27,a[2])
            q = (b[0],4.27,b[2])
            stem(f,[p,q],.44,GOLD)
            stem(f,[a,p],.63,MARBLE)
            stem(f,[a,q],.23,GILT,5)
            stem(f,[b,p],.23,GILT,5)
            if i%3!=1:
                garland(f.offset(*p,yaw=side*t0),5)


def rose_sightlines():
    """Fraction of the rose visible from each of three positions on the course."""
    bvh = BVHTree.FromPolygons(geo.points,geo.faces)
    trials = {}
    for eye in [(313,-36,202),(189,-8,122),(47,30,128)]:
        start = Vector((eye[0],-eye[2],eye[1]))
        count = 0
        samples = 0
        for radius in (2., 7., 12., 17.):
            for j in range(20):
                a = tau*(j+.5)/20
                target = Vector((radius*cos(a),-29.,43.+radius*sin(a)))
                p,normal,idx,distance = bvh.ray_cast(start, (target-start).normalized())
                samples += 1
                if p and 28.2 <= -p.y <= 30.91 and hypot(p.x,p.z-43.) <= 22.:
                    count += 1
        trials[str(eye)] = count/samples
    assert min(trials.values()) >= .70, trials
    print('ROSE',trials,flush=True)
    return trials


def audit(visibility):
    data = ART.read_bytes()
    magic,version,byte_count,n,kind = struct.unpack_from('<4sIII4s',data)
    assert (magic,version,byte_count,kind) == (b'glTF',2,len(data),b'JSON')
    meta = json.loads(data[20:20+n])
    assert len(meta['nodes']) == 1 and set(meta['nodes'][0]) == {'name','mesh'}
    assert len(meta['meshes']) == 1
    def fetch(index):
        attr = meta['accessors'][index]
        view = meta['bufferViews'][attr['bufferView']]
        fmt = struct.Struct('<'+{'VEC3':'3','SCALAR':''}[attr['type']]
                            +{5126:'f',5121:'B',5123:'H',5125:'I'}[attr['componentType']])
        start = 28+n+view.get('byteOffset',0)+attr.get('byteOffset',0)
        step = view.get('byteStride',fmt.size)
        return [fmt.unpack_from(data,start+i*step) for i in range(attr['count'])]
    parts = meta['meshes'][0]['primitives']
    lo, hi, counts = [500.]*3, [-500.]*3, {}
    for piece in parts:
        attrs = piece['attributes']
        assert {'POSITION','COLOR_0','NORMAL'} <= set(attrs)
        p = fetch(attrs['POSITION'])
        indices = fetch(piece['indices'])
        assert len(indices)%3 == 0 and all(0 <= v[0] < len(p) for v in indices)
        counts[meta['materials'][piece['material']]['name']] = len(indices)//3
        for j, values in enumerate(zip(*p)):
            lo[j] = min(lo[j],round(min(values),4))
            hi[j] = max(hi[j],round(max(values),4))
    total = sum(counts.values())
    report = dict(name=ART.stem,triangles=total,draws=len(parts),min=lo,max=hi,
                  materials=counts,bytes=byte_count,front='+Z',vertical='+Y',
                  trunk_join=[0,-50,0], world_origin=[12,333,-1125],
                  gap_to_local_z104=round(104.-hi[2],3),rose_visibility=visibility)
    print('TREETOP',report,flush=True)
    assert len(parts) == 4 and 80000 <= total <= 140000,report
    assert lo[0]>=-100 and hi[0]<=100 and lo[2]>=-68 and hi[2]<=68,report
    assert -76<=lo[1]<-50 and 140<hi[1]<=162,report
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')


def build():
    QA.mkdir(exist_ok=True,parents=True)
    ART.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    blossom(Frame())
    choir(Frame())
    mesh = bpy.data.meshes.new('Sunflower choir')
    mesh.from_pydata(geo.points,[],geo.faces)
    mesh.update()
    assert not mesh.validate()
    mesh.calc_loop_triangles()
    print('Tessellated',len(mesh.loop_triangles),'min area',min(t.area for t in mesh.loop_triangles),flush=True)
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    visibility = rose_sightlines()
    church = bpy.data.objects.new('Cathedral of the first blossom',mesh)
    bpy.context.collection.objects.link(church)
    metal = geo.paint('Chased brass and gold')
    bsdf = metal.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = .36
    bsdf.inputs['Roughness'].default_value = .44
    for m in [geo.paint('Porcelain, wood and leaves'),metal,
              geo.paint('Amber stained glass',(1.,.31,.043)),geo.paint('Honey lamps',(1.,.62,.114))]:
        mesh.materials.append(m)
    paint = mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
    assert len(mesh.polygons)==len(geo.colors)
    for poly, color in zip(mesh.polygons,geo.colors):
        if color in [BRONZE,GILT,GOLD,SUNRAY]:
            poly.material_index = 1
        elif color in [HONEY,SUN]:
            poly.material_index = 2 if color==HONEY else 3
        scale = .968+.032*cos(poly.index*1.663)
        rgba = (*[scale*x/255 for x in bytes.fromhex(color)],1.)
        for i in poly.loop_indices:
            paint.data[i].color_srgb = rgba
    church.select_set(True)
    bpy.context.view_layer.objects.active = church
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'forest_treetop.blend'))
    assert bpy.ops.export_scene.gltf(filepath=str(ART),export_format='GLB',export_yup=True,
                                     use_selection=True,export_lights=False,export_cameras=False) == {'FINISHED'}
    audit(visibility)


if __name__=='__main__':
    build()
