"""Sanctuary of the dawn. Model as a single two-surface GLB in local Y-up metres.

The front spillways face +Z. The illuminated tracery, branches and gardens are
hand-authored as surfaces, with variation confined to rock, foliage and bark.
Run via tools/world_tour_blender.ps1 -Model forest_sun.
"""
from pathlib import Path
from math import cos, sin, pi, tau, sqrt, hypot
from random import Random
import json
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geom
from frost_village import Frame, face, join, SUN, HONEY
from fjord_wharf import audit

QA = geom.ROOT / 'artifacts/grand-prix/world-tour/qa/forest_sun'
ART = geom.ROOT / 'godot/art/forest/sanctuary.glb'
R = Random(9361)
P = Frame()
UP = V((0, 1, 0))
X = V((1, 0, 0))
CUT, OAK, IRON, HEART, GOLDWOOD = '8A4629', '66311E', '38222D', '53232A', 'B57038'
BARK = [HEART, OAK, CUT, OAK, GOLDWOOD, CUT, HEART, OAK, CUT, HEART]
RIDGES = ['994A2B', 'D08847', '7C3F2C', 'BB692C', 'A26539', 'A35B2F', '6B3726']
GILT, BRASS, SUNSET, GLOW, CREAM = 'EA9222', 'B15D12', 'ED6B21', 'FFCA33', 'FFF1B5'
MARBLE, ALABASTER, STONE, SAND, JADE = 'FDECB4', 'FFF7DF', '1A4045', 'C49657', '178074'
MEADOW, LIME, LEAF, LEAFTIP, FOREST = '77AD2D', 'BADE41', '488B33', '95D134', '135040'
ROCK = ['2C4548', '535954', '655B4B', '6E6B52', '465052', '226261', '454743']
MOSSES = ['427226', '5E9028', '7CBA24', '83C42D', '306632', '31782A', '7C9F29']
CROWN = [
    ['125446', '317227', '64972C', '73AB28', '94C233', 'B3D747', 'C6E450'],
    ['245B36', '428026', '69961F', '8FB130', 'BDD32C', 'DAD72E', 'F5EB50'],
    ['104541', '1F724B', '2B813E', '41972A', '73B432', 'A0CD27', '94DD45'],
    ['6D302B', 'A74F19', 'E27810', 'EDA112', 'FFC515', 'FADB52', 'FFEC87'],
]
FLOWERS = [
    ['6F305D','92397D','B667A6','E88DB9','FBB6D6','FFE0DE','FFEED2'],
    ['763261','B73966','ED5086','FA6FA3','FF85A5','FFB4B8','FFE0CC'],
    ['36416C','5253A0','856BD3','938BEE','BDB8FF','DDDBFF','FAEBFF'],
]
STAGES = {}
# (flat spillway lip radius, top level). The plants and columns leave a
# clear channel on a common meridian above the water level.
SHELVES = [(108, 17), (89, 43), (68, 69), (50, 95)]


def mark(name):
    total = sum(len(f)-2 for f in geom.faces)
    STAGES[name] = total - sum(STAGES.values())
    print('Section', name, STAGES[name], 'total', total, flush=True)


def radial(a, y, r):
    return V((r*sin(a), y, r*cos(a)))


def tube(path, radii, colors, n=7, ripple=0., closed=False):
    """Transport the section along a limb, including its arch and taper."""
    path = [V(p) for p in path]
    if isinstance(radii, (float,int)):
        radii = [radii] * len(path)
    rim = None
    guide = X
    for i, (p, r) in enumerate(zip(path, radii)):
        tangent = (path[min(i+1,len(path)-1)] - path[max(i-1,0)]).normalized()
        if abs(guide.dot(tangent)) > .98:
            guide = tangent.orthogonal().normalized()
        side = tangent.cross(guide).normalized()
        guide = side.cross(tangent).normalized()
        points = []
        for j in range(n):
            a = tau*j/n + i*.023
            w = r*(1. + ripple*sin(3.*a+i*.37))
            points.append(P.v(*(p+w*(guide*cos(a)+side*sin(a)))))
        if rim is not None:
            join(rim, points, colors)
        elif not closed:
            face(points[::-1], colors[0] if isinstance(colors, list) else colors)
        rim = points
    if not closed:
        face(rim, colors[-1] if isinstance(colors, list) else colors)


def cushion(p, rx, ry, rz, palette, n=8):
    """Dense foliage in shaded strata with a ragged, overlapping edge."""
    p = V(p)
    angle = R.uniform(-pi,pi)
    low = P.v(*(p - UP*ry*.88))
    high = P.v(*(p + UP*ry*.93))
    prev = None
    for k, (dy, span) in enumerate([(-.48,.79),(.03,1.),(.52,.72)]):
        ring = []
        for i in range(n):
            a = angle + tau*(i+k*.23)/n
            s = span*R.uniform(.86,1.10)
            ring.append(P.v(p.x+s*rx*sin(a),p.y+ry*(dy+R.uniform(-.17,.17)),p.z+s*rz*cos(a)))
        if prev:
            join(prev, ring, [R.choice(palette[k*2-1:k*2+2]) for _ in ring])
        else:
            for i in range(n):
                face([ring[i],ring[i-1],low],palette[0])
        prev = ring
    for i in range(n):
        face([prev[i-1],prev[i],high],R.choice(palette[-2:]))


def leaf(start, end, wide, bend, light, shade):
    """A pleat with an upturned tip, seen from above and below."""
    s, e, w, b = map(V, (start, end, wide, bend))
    mid = s.lerp(e,.43)+b*.74
    start, end, left, right, peak = (P.v(*v) for v in (s, e, mid-w, mid+w, mid+b*.49))
    face([start,left,peak],light)
    face([left,end,peak],light)
    face([end,right,peak],shade)
    face([right,start,peak],shade)
    face([start,right,end,left],shade)


def spillway(radius,y):
    """Basalt steps with flaring corners and horizontal mossy lips."""
    n = 86
    start = y-27. if y > 17 else -5.
    phase = R.uniform(0.,tau)
    prev = None
    def ledge(a):
        return 2.*sin(a*5.+phase)+1.9*sin(a*9.-phase)+1.3*cos(a*3.)
    ribs = [R.uniform(-1.,1.) for i in range(n)]
    for height, delta, colors in [
        (start,-8.,ROCK), (start+4.8,-6.,ROCK), (y-14.2,-7.4,ROCK),
        (y-8.1,-6.,ROCK), (y-6.2,-2.,ROCK), (y-5.7,.4,MOSSES),
        (y-2.6,1.1,MOSSES), (y-.3,.65,MOSSES), (y,0.,MOSSES),
        (y,-5.,MOSSES), (y-1.,-15.,MOSSES),
    ]:
        ring = []
        for i in range(n):
            a = tau*i/n
            near = min(1.,max(0.,(abs(sin(a))*radius-14.)*.095)) if cos(a)>0 else 1.
            r = radius+delta+ledge(a)*near+2.1*near*ribs[i]
            x, z = sin(a)*r, cos(a)*r
            h = height+near*R.uniform(-1.5,1.5) if height <= y-2.6 else height
            # For each of the four cascades a straight stone crest emerges from the moss.
            if cos(a) > 0:
                z = z*near + (radius+min(delta,0.))*(1-near)
            ring.append(P.v(x, h, z))
        if prev:
            join(prev,ring,[R.choice(colors) for _ in ring])
        elif y==17:
            face(ring[::-1], STONE)
        prev = ring
    center = P.v(0,y-.83,0)
    for i in range(n):
        face([prev[i-1],prev[i],center],R.choice(MOSSES))

    # At the outer bends, worn vertical flutes cast shadows below the canopy.
    count = int(radius*.31)
    for j in range(count):
        a = (j+R.uniform(-.22,.22))*tau/count
        if cos(a)>0 and abs(sin(a))*radius<21.: continue
        w = R.uniform(2.8,6.)
        f = Frame(yaw=a).offset(z=radius+ledge(a)-6.)
        f.lathe(6,(start,w*.92),[
            (start+4.,w,ROCK), (y-9.,w*.8,ROCK), (y-6.,w*.73,MOSSES),
        ])


def garland(a, radius, y, length):
    b = radial(a, y, radius)
    swirl = radial(a+pi/2,0,1.)
    points = [b + UP*(-length*i/5.) + swirl*(sin(i*1.32+a)*1.1)
              + radial(a,0,1.1+min(3.,i*2.)) for i in range(6)]
    tube(points,[.61,.67,.59,.49,.31,.11],[FOREST,LEAF,MEADOW,FOREST],4)
    for i, p in enumerate(points[1:]):
        direction = swirl * (1. if i%2 else -1.)
        tip = p + direction*(2.65-i*.21)-UP*2.27
        leaf(p+UP,tip,UP*.79,radial(a,0,.68),LEAFTIP,LEAF)


def lantern(f, y, scale):
    """Elven beacon resembling a honey-filled flower bud."""
    q = scale
    f.lathe(6, (y,1.15*q),[(y+.56*q,1.31*q,BRASS), (y+1.01*q,.71*q,CREAM),
        (y+1.24*q,1.18*q,GILT),(y+3.7*q,1.32*q,SUN),(y+4.*q,1.59*q,GLOW),
        (y+5.32*q,.64*q,JADE),(y+6.86*q,.1*q,GLOW)])
    for i in range(3):
        s = f.offset(yaw=tau*i/3.)
        tube([s.pos(0,y+q,.97*q),s.pos(0,y+2.96*q,1.49*q),s.pos(0,y+4.*q,1.29*q)],.135*q,GILT,4)


def terraces():
    for level, (radius, y) in enumerate(SHELVES):
        spillway(radius,y)
        # Balustrade arches stop either side of the water gates.
        n = 39 - level*6
        u = (14.+level*.36)/radius
        sweep = tau - 2.*u
        for side in [-1,1]:
            f = Frame(yaw=side*u).offset(z=radius-3.8)
            lantern(f,y,1.33)
        for j in range(n):
            a = u + sweep*j/n
            b = u + sweep*(j+1)/n
            r = radius-4.
            panel = [radial(a+(b-a)*frac,y+dy,r)
                     for frac,dy in [(0.,.19),(.19,2.92),(.5,4.14),(.81,2.92),(1.,.19)]]
            tube(panel,.36,[MARBLE,SAND,CREAM,GLOW],4)
            headrail = [radial(a+(b-a)*i/3.,y+4.19,r) for i in range(4)]
            tube(headrail,.27,GLOW,4)
            f = Frame(yaw=a).offset(z=r)
            f.lathe(5,(y-.7,.82),[(y+2.43,.4,MARBLE),(y+4.23,.7,GLOW),(y+4.91,.17,CREAM)])
            if j%5==3:
                lantern(f,y+4.3,.83)
            # Wisteria at the lip and rounded planting beds behind the rails.
            for i in range(2):
                theta = a+(b-a)*(.23+.51*i)
                cushion(radial(theta,y-1.42,radius+1),R.uniform(3.1,6.4),3.1,
                        R.uniform(2.51,4.6),R.choice(CROWN[:3]),6)
            if j%2==0:
                cushion(radial(a,y+.58,radius-4.72),4.53,2.91,4.15,R.choice(FLOWERS),6)
            if j%3!=2:
                garland((a+b)/2,radius+2.,y,R.uniform(10.,20.))
                if j%4==0: garland(a+.017,radius-.5,y-2.,R.uniform(6.,14.))
    mark('shelves_gardens_and_light_rails')


def altar():
    """Three nested pointed arches open onto a luminous seed and sun rose."""
    f = Frame(0,95.,31.)
    for i, (w, base, apex) in enumerate([(20.6,-1.,57.),(17.1,-.5,51.5),(14.,0.,47.5),(12.,.11,45.)]):
        pts = [(0.,apex),(.48*w,.84*apex),(.87*w,.69*apex),
               (w,.51*apex),(.99*w,.24*apex),(.88*w,base)]
        shape = pts + [(-x,y) for x,y in pts[:0:-1]]
        f.prism(shape,-23.+i*5.73,i*1.24,[JADE,MARBLE,GILT,SUN][i],SAND)
        for side in (-1,1):
            tube([f.pos(side*x,y,i*1.24+.51) for x,y in pts],
                [.62,1.15,1.3,1.03,.83,1.9], [GLOW,BRASS,GILT,GLOW,CREAM],5)
    for side in (-1,1):
        for j in range(3):
            x = 14.4+3.51*j
            pilaster = f.offset(x=side*x,z=4.-j*2.)
            pilaster.lathe(9,(-2.,2.71),[(1.7,3.,SAND),(2.31,3.5,GLOW),(4.,2.85,MARBLE),
                (5.,2.15,BRASS),(23.,1.36,MARBLE),(25.,1.86,GLOW),(26.1,2.1,MARBLE),
                (28.,2.28,GLOW),(31.,1.1,JADE),(36.2,.15,GLOW)])
            stalk = [(x,4.),(x-.6,17.),(x+1.2,28.),(x+5.5,37.4),(x+10.3,43.4),(x+12.5,52.+j*3.32)]
            tube([f.pos(side*u,v,4.3-j*2.) for u,v in stalk],[1.36,.85,.67,1.11,.69,.17],
                [MARBLE,ALABASTER,CREAM,SAND,GLOW],6)
            # Leaves running up the curve are part of the capital mouldings.
            for k in range(2,5):
                u,v = stalk[k]
                leaf(f.pos(side*u,v,4.3-j*2.),f.pos(side*(u+6.31),v+9.61,4.7-j*2.),
                     V((1.61,-1.14,0)),V((0,0,1.56)),GLOW,BRASS)
        for k in range(3):
            a = 5.+k*2.07
            coords = [(a,.3),(a,9.),(a*.91,14.),(a*.53,18.),(.05,21.+k*4.)]
            tube([f.pos(side*x,y,4.04) for x,y in coords],.39,[SUNSET,GLOW,GILT,SAND],4)
        for j in range(2):
            path = [f.pos(side*x,y,4.+j*.67) for x,y in
                    [(0,18.),(9.+j*2.,24.),(10.+j*2.,31.),(9.+j,36.),(.4,44.+j*2.)]]
            tube(path,.42+j*.12,[GLOW,SUNSET,GILT,SAND],5)
        # Stretched blades open upward in prayer, disappearing into the branches.
        for i in range(3):
            r = 16.+i*3.41
            tube([f.pos(side*x,y,2.7-2.65*i) for x,y in [(r,20.),(r+4.,31.),(r-3.,43.),
                    (10.+i,50.),(4.+i,58.),(1.+i*.82,64.5+3.*i)]],
                [2.52,2.,1.91,1.39,1.34,.16],[GILT,GLOW,GLOW,MARBLE,BRASS],6)

    # A gilded rosette in relief sits in front of the luminous glass.
    for r in (6.94,7.73):
        tube([f.pos(r*cos(tau*j/26),31.+r*sin(tau*j/26),4.85) for j in range(27)],
             .47,[GLOW,BRASS,GILT,GLOW],5,closed=True)
    for i in range(12):
        a = tau*i/12
        spoke = []
        for da,r in [(0.,1.96),(-.2,4.7),(0.,6.83),(.2,4.7),(0.,1.96)]:
            spoke.append(f.pos(r*cos(a+da),31.+r*sin(a+da),4.94))
        tube(spoke,.245,[BRASS,GILT,GLOW],4,closed=True)
    f.offset(y=31.,z=5.41).lathe(10,(-2.25,.11),[(0.,2.39,BRASS),(2.21,.1,GLOW)])
    # Lead the eye inward from the water lip with a stepped, gilded fan.
    for j in range(7):
        f.box(0,j*.57-.37,15.55-j*1.27,22.6-j*.77,.81,1.73,MARBLE,SAND)
        f.box(0,j*.57-.19,16.42-j*1.27,22.62-j*.77,.11,.12,GILT)
    mark('rose_and_leaf_sanctum')


def trunk():
    levels = [(88.,39.,0.,-7.),(94.,37.,0.,-8.),(100.,30.,1.,-7.),
              (111.,26.,2.,-8.),(129.,24.,1.,-7.),(144.,25.,-2.,-7.),
              (156.,29.,-4.,-4.),(167.,25.,-5.,-4.),(178.,20.,-3.,-3.),
              (195.,15.,-3.,-5.),(213.,9.,1.,-7.),(227.,5.,5.,-6.),(238.,1.,7.,-4.)]
    prev = None
    tracks = []
    for i, (y,r,x,z) in enumerate(levels):
        axis = []
        for j in range(74):
            a = j*tau/74.
            ripple = 1.+.053*cos(a*19.-i*.4)+.09*sin(a*9.+i*.34)+.03*sin(a*4.-i)
            p = radial(a+.053*i,y,r*ripple) + V((x,0.,z))
            axis.append(p)
        tracks.append(axis)
        rim = [P.v(*p) for p in axis]
        if prev: join(prev,rim,BARK)
        prev = rim
    for i in range(0,74,4):
        tube([v[i] for v in tracks[:-1]],[2.1,2.4,1.91,1.25,1.65,1.6,1.4,1.41,1.33,.93,.44,.14],
             RIDGES,6,.07)
    # Through the plaza on the far side, the roots break the terrace profile.
    for j in range(11):
        a = .83+j*.482
        drop = j%3==0
        path = [radial(a+da,y,r) for y,r,da in [
            (144.,18.,-.21),(119.,24.,-.19),(103.,31.,.08),(97.,43.,.16),
            (88.,51.,.21),(78.,53.,.13),(70.,59.,-.07)]]
        widths = [5.42,8.5,8.2,6.,4.2,2.,.31]
        if drop:
            path += [radial(a-.18,66.,69.),radial(a-.11,46.,75.),radial(a-.23,42.,84.)]
            widths = widths[:-2]+[3.83,3.48,2.41,2.87,.24]
        tube(path,widths,BARK,10,.14)
        tube([p+radial(a,0.,w*.77) for p,w in zip(path,widths)],[w*.33 for w in widths],
             [CUT,GOLDWOOD,OAK,MEADOW,CUT],5,.12)
    mark('trunk_and_fluting')


def crown_cluster(p, width, hue):
    """Overlapping light and dark cushions plus a loose edge of smaller tufts."""
    p = V(p)
    palette = CROWN[hue]
    cushion(p,width,width*.68,width*.83,palette,11)
    for j in range(6):
        a = tau*j/6.
        w = width*R.uniform(.39,.66)
        unit = radial(a,0.,width)
        cluster = p + unit*.68+UP*R.uniform(-.17,.34)*width
        leaves = palette if j%4 else CROWN[(hue+1)%3]
        cushion(cluster,w,w*.73,w*.8,leaves,8)
        tip = cluster + unit*.32 + UP*w*.31
        cushion(tip,w*.57,w*.49,w*.53,leaves,6)
        if j%2==0:
            bloom = cluster + unit*.45
            cushion(bloom,w*.28,w*.19,w*.28,R.choice(FLOWERS),5)


def crown():
    # Lower branches spread like a fan. The upper whorls close the centre
    # while leaving gaps for the afternoon sky between the lower limbs.
    boughs = [
        (-1.49,127.,85.,197.,-1),(-.96,147.,74.,207.,1),(-.31,165.,69.,203.,-1),
        (.46,145.,80.,202.,1),(1.11,127.,89.,192.,-1),(1.72,142.,84.,205.,1),
        (2.04,157.,76.,222.,-1),(2.61,133.,84.,203.,1),(-2.98,143.,82.,204.,-1),
        (-2.42,149.,88.,205.,1),(-1.97,169.,72.,225.,1),(-1.28,162.,59.,231.,-1),
        (-.53,174.,55.,232.,1),(.34,177.,48.,235.,1),(1.03,157.,60.,220.,-1),
        (1.56,177.,50.,228.,1),(2.77,171.,56.,238.,-1),(-2.37,172.,55.,235.,1),
        (-1.45,184.,29.,245.,1),(.74,176.,28.,243.,-1),(-2.91,181.,22.,241.,-1),
    ]
    tips = []
    for i, (a, base, reach, high, turn) in enumerate(boughs):
        root = V((-3.,0.,-4.))
        def at(dx,dy,da=0.):
            return root+radial(a+da*turn,base+(high-base)*dy,reach*dx)
        path = [at(.06,-.10,.2), at(.26,.18,.09), at(.36,.4,-.01),at(.49,.54,-.11),
                at(.73,.66,-.11), at(.87,.75,-.07), at(.97,.88,-.03),at(1.,1.)]
        scale = 1. if i<11 else .61
        widths = [x*scale for x in [12.,11.,8.73,7.4,5.19,4.,2.51,.9]]
        tube(path,widths,BARK,11,.13)
        for k in range(3):
            d = radial(a+k*tau/3.,.22,1.)
            tube([v+d*r*.92 for v,r in zip(path,widths)], [r*.24 for r in widths], RIDGES,6)
        for k, sign in enumerate([-1.,1.]):
            fork = [path[k+3],at(.64,.67,.12*sign),at(.77,.78,.21*sign),at(.85,.90,.31*sign)]
            tube(fork,[4.6*scale,3.6*scale,2.21*scale,.59],BARK,7,.19)
            twig = [fork[1],fork[1]+UP*5.,fork[1]+UP*12.+radial(a+.8*sign,0,3.32)]
            tube(twig,[1.61,1.,.19],RIDGES,5)
            tips.append((fork[-1],R.uniform(9.,13.4),R.randrange(3)))
        tips.append((path[-1],R.uniform(12.,15.),1 if i<11 else 3))
    mark('forks')
    for tip, width, palette in tips:
        crown_cluster(tip,width,palette)
    crown_cluster((1.,249.,-4.),19.,3)
    mark('crowns')


def reliquaries():
    """On the high side of the bend, small petals of the choir catch sunlight."""
    for i, angle in enumerate((.94, 1.63, 2.33, 2.88, 3.55, 4.18, 4.95, 5.47)):
        level = [1, 2, 1, 0, 2, 1, 2, 1][i]
        r,y = SHELVES[level]
        f = Frame(yaw=angle).offset(y=y,z=r-11.)
        f.lathe(12,(-1.1,8.27),[(.85,8.51,SAND),(1.35,8.33,MARBLE),(2.,6.12,GLOW),
            (3.,5.89,BRASS),(12.,5.24,SUN),(14.,6.33,MARBLE),(15.11,8.56,GLOW),
            (15.63,8.48,BRASS),(18.21,5.21,JADE),(22.1,2.8,FOREST),(26.,.47,JADE)])
        for j in range(8):
            q = f.offset(yaw=tau*j/8.)
            q.lathe(6,(1.,.74),[(3.12,1.08,GILT),(5.27,.54,MARBLE),(11.3,.48,MARBLE),
               (13.,.9,SAND),(14.,.98,GLOW)],z=6.)
            tube([q.pos(0,y,z) for y,z in [(14.61,8.),(15.34,8.83),(18.55,5.4),
                   (22.5,2.74),(26.42,.4)]], [.45,.35,.28,.26,.14], [GLOW,GILT,GLOW,CREAM],4)
            for side in (-1.,1.):
                tube([q.pos(side*x,y,z) for x,y,z in [(0.,7.,6.41),(.61,10.85,6.43),
                    (1.64,12.63,6.43),(2.64,13.74,6.17)]], [.36,.33,.29,.24], CREAM,4)
        lantern(f,25.91,.8)
    mark('choir_towers')


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    QA.mkdir(parents=True, exist_ok=True)
    ART.parent.mkdir(parents=True, exist_ok=True)
    terraces()
    reliquaries()
    trunk()
    altar()
    crown()
    mesh = bpy.data.meshes.new('Sun gate on the four weirs')
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    minimum = min(t.area for t in mesh.loop_triangles)
    assert minimum>1.e-7, minimum
    obj = bpy.data.objects.new('Sanctuary of the dawn', mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    mesh.materials.append(geom.paint('Garden, ivory, oak and gilt'))
    mesh.materials.append(geom.paint('Wellspring of the sun',(1.,.512,.062)))
    palette = mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
    paints = {c:(*[v/255. for v in bytes.fromhex(c)],1.) for c in set(geom.colors)}
    for poly,c in zip(mesh.polygons,geom.colors):
        poly.material_index = int(c in (SUN,HONEY))
        for index in poly.loop_indices:
            palette.data[index].color_srgb = paints[c]
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'forest_sun.blend'),compress=True)
    assert bpy.ops.export_scene.gltf(filepath=str(ART),export_format='GLB',export_yup=True,
        export_cameras=False,export_lights=False)=={'FINISHED'}
    report = audit(ART)
    report['source_min_triangle_area'] = minimum
    report['stages'] = STAGES
    report['spillway_z_y'] = SHELVES
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    assert report['triangles']==sum(STAGES.values())
    assert report['radius']<=122. and report['max'][1]<270.
    assert 110000<=report['triangles']<=155000


if __name__ == '__main__':
    build()
