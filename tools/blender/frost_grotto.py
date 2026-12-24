"""Sculpt the Mirror Lake arches and the glacial quarter of the Frost circuit.

Blender 4.5, --background --factory-startup --threads 2 --python frost_grotto.py
Append -- preview for optional isolated CPU lighting checks. World-space geometry
is authored in metres, +Y up. The cave uses the race's actual cubic spline.
"""
from functools import lru_cache
from math import cos, pi, sin, tau, sqrt
from pathlib import Path
import json
import random
import re
import struct
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'godot/art/frost'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/frost_grotto'
COURSE = (ROOT / 'godot/regions/frost/path.gd').read_text(encoding='utf8')
P = [Vector(tuple(map(float, v.split(',')))) for v in re.findall(r'Vector3\(([^)]+)\)', COURSE)]
UP = Vector((0, 1, 0))
X = Vector((1, 0, 0))
Z = Vector((0, 0, 1))
rand = random.Random(439777)
vary = rand.uniform

# Several depths of frozen water, plus the veins running just under the surface.
ICE, GLASS, FROST, DEEP, VEIN, LIGHT, SNOW = range(7)
FINISHES = [
    ('Serac', .45, .03, (.003, .031, .074)),
    ('Beryl', .24, .13, (.005, .075, .12)),
    ('Rime', .34, .06, (.008, .062, .103)),
    ('Cobalt', .38, .03, (.003, .024, .069)),
    ('Diffused light', .29, .02, (.002, .80, .98)),
    ('Light seam', .26, .05, (.37, 1.36, 1.51)),
    ('Wind blown snow', .77, .00, (.012, .019, .032)),
]
INK, NIGHT, COBALT = '162A5B', '163982', '2362A7'
SEA, GLACIER, POOL, MINT = '107A96', '348AE1', '40C7EC', '60EFEE'
RIME, SKY, WHITE = 'BDF4FF', 'A0C5F8', 'F5FAFF'
sample_info = {}


@lru_cache(maxsize=None)
def srgb(color):
    return Vector(tuple(b / 255. for b in bytes.fromhex(color)))


def mixed(a, b, fac):
    return srgb(a).lerp(srgb(b), min(1., max(0., fac)))


def axis(i):
    if i in (0, 1, 2, 3, 29):
        return -Z
    if i in (23, 24):
        return -X
    a, b = P[i] - P[i-1], P[(i+1) % len(P)] - P[i]
    return (a.normalized() + b.normalized()).normalized()


def curve(u):
    i = int(u)
    t = u - i
    j = (i + 1) % len(P)
    a, d = P[i], P[j]
    handle = (d - a).length * .34
    b, c = a + axis(i)*handle, d - axis(j)*handle
    return a*(1-t)**3 + b*(3*t*(1-t)**2) + c*(3*t*t*(1-t)) + d*t**3


def frame(u):
    p = curve(u)
    across = (curve(u+.001) - curve(u-.001)).cross(UP).normalized()
    return p, across, across.cross(UP)


class Paint:
    """One indexed triangle mesh with flat facet normals and corner colors."""
    def __init__(self):
        self.points, self.faces, self.colors = [], [], []

    def vertex(self, pos, color, brightness=1.):
        self.points.append(Vector(pos))
        rgb = srgb(color) if isinstance(color, str) else color
        return len(self.points)-1, rgb * brightness

    def tri(self, a, b, c, kind=ICE, shade=1.):
        self.faces.append((a[0], b[0], c[0]))
        self.colors.append((kind, (a[1]*shade, b[1]*shade, c[1]*shade)))

    def panel(self, a, b, c, d, kind=ICE, reverse=False, jitter=.08):
        if reverse:
            b, d = d, b
        if rand.random() > .5:
            a, b, c, d = b, c, d, a
        self.tri(a, b, c, kind, vary(1.-jitter, 1.+jitter))
        self.tri(a, c, d, kind, vary(1.-jitter, 1.+jitter))

    def spike(self, base, vector, width, foot, top, mat=GLASS, sides=6, depth=.8, crown=.71):
        # Uneven hexagonal columns terminating in a slanted pyramid.
        axis = vector.normalized()
        u = axis.cross(Z if abs(axis.z)<.9 else X).normalized()
        v = axis.cross(u)
        phase = vary(0,tau)
        bands = []
        for dist, scale, tint in [(0, 1., foot), (crown, vary(.36,.95), top)]:
            ring = []
            for i in range(sides):
                a = phase + tau*i/sides
                cap = dist * (1 + cos(a)*.1)
                edge = (u*cos(a) + v*(sin(a)*depth)) * (width*scale*vary(.93,1.07))
                ring.append(self.vertex(base + vector*cap + edge, tint, vary(.87,1.11)))
            bands.append(ring)
        bottom, top_ring = bands
        tip = self.vertex(base + vector, top)
        bright = rand.randrange(sides)
        for i in range(sides):
            f = LIGHT if mat in (GLASS, VEIN) and i == bright and width < 1.7 else mat
            self.panel(bottom[i-1], bottom[i], top_ring[i], top_ring[i-1], f)
            self.tri(top_ring[i-1], top_ring[i], tip, f, vary(.9,1.09))
        for i in range(2,sides):
            self.tri(bottom[0],bottom[i],bottom[i-1],mat)

    def serac(self, base, rise, width, depth, lean, sides=9, snow=.12):
        # Sheared buttress with a pale crevasse line and a separate snow lip.
        phase = vary(0,tau)
        ridge = [vary(.83,1.12) for _ in range(sides)]
        cuts = [vary(-1.,1.) for _ in range(sides)]
        slope = vary(-.22,.22)
        a = []
        for t,scale,kind,tint in [
                (0,1.15,ICE,NIGHT),(.36,.99,ICE,COBALT),(.51,.87,ICE,SEA),
                (.54,.89,GLASS,POOL),(.62,.94,FROST,GLACIER),
                (1-snow,.78,ICE,SKY),(1-snow+.018,.86,SNOW,SKY),
                (.976,.71,SNOW,WHITE),(1.,.34,SNOW,WHITE)]:
            ring = []
            for i in range(sides):
                angle = phase + tau*i/sides
                f = scale * ridge[i]
                h = t * (1. + slope*cos(angle) + .05*cuts[i]*scale)
                offset = X*(width*sin(angle)) + Z*(depth*cos(angle))
                ring.append(self.vertex(base + UP*(rise*h) + lean*t + offset*f, tint, vary(.9,1.06)))
            if a:
                for i in range(sides):
                    self.panel(a[i-1],a[i],ring[i],ring[i-1],kind)
            a = ring
        for i in range(2,sides):
            self.tri(a[0],a[i-1],a[i],SNOW)

    def build(self, name):
        mesh = bpy.data.meshes.new('Mirror Lake · ' + name)
        mesh.from_pydata([(x,-z,y) for x,y,z in self.points],[],self.faces)
        mesh.update()
        assert not mesh.validate(verbose=True)
        obj = bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(obj)
        for title,rough,metal,glow in FINISHES:
            mat = bpy.data.materials.get(title)
            if not mat:
                mat = bpy.data.materials.new(title)
                mat.use_nodes = True
                mat.use_backface_culling = True
                tree = mat.node_tree
                bsdf = tree.nodes['Principled BSDF']
                bsdf.inputs['Roughness'].default_value = rough
                bsdf.inputs['Metallic'].default_value = metal
                bsdf.inputs['Emission Color'].default_value = (*glow,1.)
                bsdf.inputs['Emission Strength'].default_value = 1.
                paint = tree.nodes.new('ShaderNodeVertexColor')
                paint.layer_name = 'Rime'
                tree.links.new(paint.outputs['Color'], bsdf.inputs['Base Color'])
            mesh.materials.append(mat)
        paint = mesh.color_attributes.new(name='Rime',type='BYTE_COLOR',domain='CORNER')
        for face,(material,colors) in zip(mesh.polygons,self.colors):
            face.material_index = material
            for loop_idx,rgb in zip(face.loop_indices,colors):
                paint.data[loop_idx].color_srgb = (*rgb,1.)
        mesh.calc_loop_triangles()
        assert min(f.area for f in mesh.loop_triangles)>1.e-7
        return obj


def check(name, g):
    """Check nearest triangle, including the crown and small decorative shards."""
    bvh = BVHTree.FromPolygons(g.points,g.faces,all_triangles=True)
    extents = [[round(x,3) for x in (min(a), max(a))] for a in zip(*g.points)]
    info = sample_info[name] = {'bounds_xyz_m':extents,'triangles':len(g.faces)}
    if name=='cavern':
        count = len(P)*160
        value, u, hit = min((r[-1],i/160,tuple(r[0]))
                            for i in range(count) if (r:=bvh.find_nearest(curve(i/160))))
        info['route_samples'] = count
        info['clearance_m'] = round(value,3)
        info['closest_path_u'] = u
        info['closest_triangle_point'] = list(hit)
        info['palace_footing_distance_m'] = round(min(sqrt(p.x**2 + (p.z+631)**2)
                                                      for p in g.points if p.y<48),2)
        assert info['palace_footing_distance_m']>101, info
        assert value > 32.45, info
    else:
        for f in g.faces:
            x,y,z = zip(*(g.points[i] for i in f))
            assert min(x) >= 19 or max(x)<=-19 or min(y) > 14 or max(y)<0, (x,y,z)
        info['clear_width_m'] = 38
        info['clear_height_m'] = 14
        info['base_route_overhead_m'] = 34-extents[1][1]
        assert 20 <= extents[1][1] <= 21 and extents[0][1]<33
    print('GLACIER',name,info,flush=True)


def export(name,g):
    check(name,g)
    obj = g.build(name)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    path = ART / (name+'.glb')
    result = bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_yup=True,
                                       use_selection=True,export_lights=False,export_cameras=False)
    assert result == {'FINISHED'}
    with path.open('rb') as f:
        magic,version,size,length,typ = struct.unpack('<4sII I4s',f.read(20))
        assert magic == b'glTF' and version==2 and size==path.stat().st_size and typ==b'JSON'
        doc = json.loads(f.read(length))
    assert len(doc['meshes'])==1 and not doc.get('images')
    prims = doc['meshes'][0]['primitives']
    assert all('COLOR_0' in p['attributes'] for p in prims)
    count = sum(doc['accessors'][p['indices']]['count'] for p in prims)//3
    assert len(prims)<12 and count==len(g.faces) and count<145000
    for i,expected in enumerate(sample_info[name]['bounds_xyz_m']):
        acces = [doc['accessors'][p['attributes']['POSITION']] for p in prims]
        actual = (min(a['min'][i] for a in acces),max(a['max'][i] for a in acces))
        assert all(abs(a-b)<.001 for a,b in zip(expected, actual)), (expected,actual)
    sample_info[name].update({'draws':len(prims),'glb_bytes':size})
    return obj



def cavern():
    g = Paint()
    first, last = 4.208, 6.823
    steps, half = 54, 18
    shells = []
    # Lower five bands are the plumb walls. Above, an asymmetric elliptic
    # vault winds around the route, allowing the floor to open onto the lake.
    for i in range(steps+1):
        t = i/steps
        p,across,back = frame(first + (last-first)*t)
        light = .5+.5*cos(4*pi*t)
        lip = abs(2*t-1)**12
        w = 45 + 4*sin(t*11) + 3*light + lip*2
        h = 57 + 5*cos(t*15) + 4*light
        inside,outside = [],[]
        for j in range(half*2+1):
            k = min(j,half*2-j)
            f = min(k/5,1.)
            a = max(0., (k-5)/(half-5)) * pi*.5
            s = -1. if j<half else 1.
            radial = sin(i*1.12+j*.31) + .86*sin(i*.76-j*.95)
            dx = s*w*cos(a) + 2.2*sin(8*t + a*1.31) + radial
            y = -5 + (p.y+5)*f + h*sin(a) + (radial + vary(-1.45,1.45))*f
            shear = 2*sin(j*1.88) + 1.8*cos(j*.42+i*.31)
            z = shear + vary(-.56,.56)
            if i in (0,steps):
                z += (1 if i==0 else -1)*(4*sin(j*.86) + 5*cos(j*.65))
            pos = p + across*dx + UP*(y-p.y) + back*z
            # Sublimated skylight bounces from the ice at the waterline.
            strand = sin(29*t + .31*j) + .44*sin(67*t + 1.18*j)
            tint = mixed(NIGHT, GLACIER, .42 + .23*strand + .19*light)
            tint = tint.lerp(srgb(POOL), min(1.,.85*(1.-f)**1.5 + .43*lip))
            tint = tint.lerp(srgb(MINT),.38*max(0.,sin(i*1.44+j*.25))**2)
            if k>7:
                tint = tint.lerp(srgb(INK),.2+.08*sin(91*t))
            inside.append(g.vertex(pos,tint,vary(.89,1.08)))

            # The palace-facing slope is cropped into a narrow ridge. The
            # western face spreads into a succession of hanging seracs.
            radius = (114+9*sin(14*t) if s<0 else 70+4*cos(19*t))
            roof = 102+17*sin(8*t+.8)+12*cos(16*t-.6)
            side = radius*(1.04-.15*f)*cos(a)**.8
            top = -5+(p.y+11)*f + max(h+34, roof)*sin(a)**.87
            top += f*(2*radial + vary(-2.6,2.6))
            snow = max(0.,min(1.,(k-9.2-.8*sin(t*15))*.55))
            tint = mixed(COBALT,SKY,.3+.21*sin(i*.73+j*.31))
            tint = tint.lerp(srgb(WHITE),snow)
            pos = p + across*(s*side + 1.8*radial) + UP*(top-p.y) + back*(z*.68)
            outside.append(g.vertex(pos,tint,vary(.91,1.04)))
        if i:
            inner,outer = shells[-1]
            for j in range(1,half*2+1):
                k = min(j,half*2-j+1)
                highlight = sin(i*.97 + sin(j*.31)) > .35
                kind = GLASS if highlight or k<=2 else DEEP if k>10 else ICE
                g.panel(inner[j-1],inside[j-1],inside[j],inner[j],kind)
                g.panel(outer[j-1],outside[j-1],outside[j],outer[j],
                        SNOW if k>=11 else FROST if k>=9 else ICE,True)
        shells.append((inside,outside))

    for mouth in [0,1]:
        direction = 1 if mouth==0 else -1
        inner,outer = shells[-mouth]
        p,r,front = frame((first,last)[mouth])
        front *= direction
        prev = inner
        # A broken series of turquoise layers curls to face the entrance,
        # tapering into brighter wind-scoured ice where the snow breaks off.
        for frac,reach,c,material in [
                (.055,3.6,POOL,VEIN),(.096,4.3,MINT,VEIN),(.17,4,SEA,GLASS),
                (.24,5.1,POOL,GLASS),(.39,6.9,GLACIER,ICE),(.64,5.2,COBALT,ICE),
                (.82,1.8,SKY,FROST),(1.,0,WHITE,ICE)]:
            layer = []
            for j,(a,b) in enumerate(zip(inner,outer)):
                k = min(j,half*2-j)
                q = g.points[a[0]].lerp(g.points[b[0]],frac) + front*(reach+vary(-.94,1.1))
                layer.append(g.vertex(q,c,vary(.84,1.10)) if frac<1 else b)
                if j:
                    snowy = k>=9 and frac==1
                    g.panel(prev[j-1],prev[j],layer[j],layer[j-1],
                            SNOW if snowy else material, bool(mouth))
            if frac in (.096,.64,.82):
                # Pendant draperies, lighter and longer at the top.
                for j in range(7,half*2-7):
                    a,b = (g.points[layer[n][0]] for n in (j,j+1))
                    wide = (a-b).length
                    ratio = frac+.35
                    for k in range(3):
                        base = a.lerp(b,(k+.5)/3) + UP*1.5
                        size = vary(.09,.20)*wide
                        drop = vary(6,24)*ratio
                        ice = RIME if frac>.5 else POOL
                        g.spike(base,front*vary(.2,1.8)-UP*drop,size,ice,
                                SKY if frac>.5 else MINT,GLASS if frac<.5 else FROST,
                                sides=5,crown=.39)
            prev=layer

        # Crested glacial spurs at each portal with snow piled against them.
        for s in (-1,1):
            for d,y,w,reach in [(60,28,7,13),(64,44,8,1),(68,32,10,-14)]:
                base = p+r*(d*s)+front*reach
                base.y = -5
                g.serac(base, y + p.y*.7,w,9, r*(s*4),8)
            for j in range(13):
                base = p + r*(s*vary(51,85)) + front*vary(4,23)
                base.y = -4
                g.serac(base,vary(5,14),vary(2,6),vary(2,7),Vector(),7,.21)
            for j in range(14):
                base = p+r*(s*vary(49,62))+front*vary(3,11)
                base.y = -1
                g.spike(base,UP*vary(8,28)+r*(s*vary(-5,4)),vary(.77,3.6),
                        SEA,rand.choice((RIME,SKY,POOL)),GLASS)
    # An uneven, hand-shaped skyline, rising west of the castle.
    for u,d,rise,w,deep,lean in [
            (4.27,-94,74,34,31,5),(4.41,-113,121,24,20,-6),
            (4.53,-85,118,20,27,-2),(4.63,-128,149,29,32,13),
            (4.75,-103,95,26,35,-12),(4.91,-88,141,29,28,19),
            (5.23,-105,162,31,38,-10),(5.36,-134,120,27,28,0),
            (5.65,-109,160,32,38,4),(5.88,-90,139,24,36,-3),
            (6.22,-99,156,25,33,-5),(6.34,-94,111,28,29,-14),
            (6.52,-101,137,24,28,9),(6.76,-85,122,23,28,0),
            (6.72,70,76,12,21,-2),(6.15,70,98,13,17,3),
            (5.24,75,67,12,21,2),(4.52,64,49,13,24,4)]:
        p,across,z = frame(u)
        base = p + across*d
        base.y = -5.
        g.serac(base,rise,w,deep,across*lean,10)
        if d<0:
            for i in range(5):
                pt = base-across*vary(15,32)+z*vary(-24,24)
                g.serac(pt,rise*vary(.14,.66),vary(9,21),vary(7,20),across*vary(-8,5),7)
    # A bright break in the inner strata guides the eye around both corners.
    for i in range(1,steps-1):
        p,r,back = frame(first+(last-first)*i/steps)
        for s in (1,-1):
            # Sporadic shelves and rising crystals emerge from the lake.
            if sin(i*.82+s*.92)>.08:
                for _ in range(3):
                    base = p + r*s*vary(44,49) + back*vary(-2,2)
                    base.y = -1.5
                    g.spike(base,UP*vary(6,30)-r*(s*vary(2,6)),
                            vary(.85,2.8),NIGHT,rand.choice((POOL,GLACIER,MINT)),GLASS)
            j = 3 if s<0 else half*2-3
            prev = g.points[shells[i-1][0][j][0]]
            here = g.points[shells[i][0][j][0]]
            # Subtle luminous cracks fractured at the natural corner nodes.
            for k in range(3):
                a,b = (q-r*(s*(.55+.55*k))+UP*(k*.65) for q in (prev,here))
                if k==0 or sin(i*2+k)>0:
                    g.spike(a,b-a,vary(.06,.28),POOL,MINT,VEIN if k else LIGHT,4,crown=.63)
        if sin(i*2.31)>.08:
            for j in rand.sample(range(8,29),rand.randint(3,9)):
                q = g.points[shells[i][0][j][0]]+UP*2
                for _ in range(4):
                    start = q + r*vary(-2,2) + back*vary(-2,2)
                    g.spike(start,-UP*vary(6,15)+r*vary(-2,1),
                            vary(.43,2.26),COBALT,rand.choice((GLACIER,POOL,RIME)),GLASS,5,crown=.51)
    # Fluted blue-green crystals welling from the two smaller aquifers.
    for u,s,h in [(4.41,-1,32),(4.88,1,34),(5.11,-1,42),(5.26,-1,52),
                  (5.67,1,50),(5.74,1,39),(6.03,-1,59),(6.47,1,69)]:
        p,r,back = frame(u)
        for _ in range(15):
            w = vary(1.2,4.3)
            base = p + r*(s*vary(44,49)) + back*vary(-14,14)
            base.y = -2
            ray = UP*vary(h*.32,h) - r*(s*vary(-2,7)) + back*vary(-8,8)
            mat = GLASS if w>2.1 else VEIN
            g.spike(base,ray,w,COBALT,rand.choice((MINT,POOL,SKY)),mat,6,.72,.83)
    # These veins follow the folds of the walls. Short tributaries split
    # away from the main fissures, thinning as they climb the vault.
    for i,j0,j1 in [(1,3,17),(3,26,35),(11,4,12),(14,22,34),(18,6,19),
                    (19,13,23),(22,23,34),(27,3,10),(32,26,33),
                    (37,12,27),(43,3,16),(49,18,34),(51,4,21)]:
        def inset(v):
            point = g.points[shells[i][0][v][0]]
            c = curve(first+(last-first)*i/steps)
            return point + (c-point).normalized()*.53
        for j in range(j0,j1):
            a,b = inset(j),inset(j+1)
            m = a.lerp(b,vary(.33,.67)) + Vector((vary(-.32,.32),.2,vary(-.66,.66)))
            width = vary(.18,.6)*(.5 + .5*sin(pi*(j-j0)/(j1-j0)))
            g.spike(a,m-a,width,MINT,RIME,VEIN,4,crown=.72)
            g.spike(b,m-b,width*.55,POOL,RIME,VEIN,4,crown=.83)
            if j % 2:
                c = g.points[shells[i-1][0][j][0]]
                g.spike(m,(c-m)*.8,.13,POOL,MINT,VEIN,4)
    # The steep inner slope of the glacier abuts the palace island.
    # Compress the basal strata so the terrace arcades remain uncovered.
    for point in g.points:
        radius = sqrt(point.x**2+(point.z+631.)**2)
        if radius<111.:
            floor = 101.5-16.*min(1.,max(0.,(point.y-48.)/32.))
            factor = (111.-(111.-floor)*(111.-radius)/50.)/radius
            point.x *= factor
            point.z = (point.z+631.)*factor - 631.
    return g



def ice_arch():
    """Low natural bridge, split from the serac by winter melt."""
    g = Paint()
    # Profiles are drawn from the west heel to the eastern heel.
    inside = [(-21,-1),(-20,2),(-20.6,5),(-19.5,9),(-19.8,12),(-19.3,14.3),
              (-17,15.5),(-14,15.9),(-11,16.6),(-8,16),(-5,16.5),(-2,16.4),
              (1,16.8),(4,16.3),(7,16.6),(10,16.2),(13,16.1),(16,15.8),
              (18.6,14.9),(19.7,14.3),(19.6,12),(20.3,9),(19.9,6),(20.9,3),(20.3,-1)]
    outside = [(-31,-1),(-30,3),(-28.2,7),(-27.4,10.3),(-25.6,14.3),(-24.3,16.5),
               (-21,18.5),(-16,18.9),(-13,19.5),(-9,19.48),(-6,19.6),(-3,20.2),
               (0,20.62),(3,20.4),(7,19.9),(11,19.1),(15,19.1),(18,18.7),
               (20.7,18.32),(23.5,16.9),(26.3,13.9),(27.6,10),(28.3,6),(30.1,3),(31,-1)]
    profile = [(0, 0, SEA, ICE), (.01, 2.1, POOL, GLASS), (.05, 3.3, MINT, GLASS),
               (.15,4.22,RIME,VEIN),(.28,4.4,POOL,GLASS),(.34,4.7,GLACIER,GLASS),
               (.5,5,SEA,ICE),(.61,4.75,SKY,ICE),(.77,5.3,RIME,FROST),
               (.84,5.15,SKY,ICE),(.86,5.46,RIME,SNOW),(.948,4.94,WHITE,SNOW),
               (1,3.1,WHITE,SNOW),(1.,0.,WHITE,SNOW)]
    for s in (-1,1):
        prev = None
        for f,depth,color,material in profile:
            layer=[]
            for j,((x,y),(x2,y2)) in enumerate(zip(inside,outside)):
                i = min(j,len(inside)-j-1)
                w = f*(1-f)
                dx = x+(x2-x)*f + w*sin(2*j+5*f)
                dy = y+(y2-y)*f + w*sin(j+7*f)
                z = depth*(1.+.063*sin(j*2.7)) + vary(-.14,.14) if depth else 0
                layer.append(g.vertex((dx,dy,s*z),color,vary(.89,1.05)))
                if j and prev:
                    g.panel(prev[j-1],prev[j],layer[j],layer[j-1],material,s<0)
            if f in (.15,.84):
                for j in range(6,18):
                    a,b = (g.points[layer[i][0]] for i in (j,j+1))
                    for k in range(4):
                        start = a.lerp(b,(k+.5)/4) + UP*.21
                        h = min(start.y-14.22, vary(.46,1.77) if f<.3 else vary(.47,2.75))
                        g.spike(start, Z*(s*.19)-UP*h, vary(.06,.32),
                                RIME, POOL if f<.3 else SKY, GLASS if f<.3 else FROST,5,crown=.38)
            prev=layer

        for side in (-1,1):
            for x,w,y,z in [(27.8,1.7,8,3.5),(25.3,1.5,9.6,4.1),(22.9,1,5.8,4.4),
                            (29,1.6,4.2,4),(27,1.2,4.6,5)]:
                p = Vector((side*x,-.75,s*z))
                g.serac(p,y,w,1.5,X*side*.66,6,.16)
            for j in range(13):
                p = Vector((side*vary(22.2,27),-.48,s*vary(4,5.5)))
                g.spike(p,UP*vary(1.2,6.1)+X*side*vary(-.91,2.),vary(.3,.91),
                        SEA,rand.choice((RIME,MINT,POOL)),GLASS)
    return g



def preview(cave,bridge):
    """Small CPU-only renders for modeling checks. The game uses its own sky and lake."""
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 4
    scene.cycles.use_denoising = True
    scene.cycles.denoising_use_gpu = False
    scene.cycles.max_bounces = 1
    scene.render.resolution_x = 768
    scene.render.resolution_y = 432
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = 'AgX'
    scene.world = bpy.data.worlds.new('Sunrise')
    scene.world.color = (.27,.41,.67)
    bpy.ops.object.light_add(type='SUN', location=(30,-50,70))
    sun = bpy.context.object
    sun.data.energy = 3.2
    sun.data.angle = .16
    sun.data.color = (1.,.8,.66)
    sun.rotation_euler = Vector((-.65,.48,-.68)).to_track_quat('-Z','Y').to_euler()
    bpy.ops.mesh.primitive_plane_add(size=6000)
    water = bpy.context.object
    mat = bpy.data.materials.new('Lake')
    mat.use_nodes = True
    bs = mat.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (.026,.35,.61,1.)
    bs.inputs['Metallic'].default_value = .62
    bs.inputs['Roughness'].default_value = .18
    water.data.materials.append(mat)
    bpy.ops.object.camera_add()
    cam = bpy.context.object
    cam.data.angle = 1.51
    cam.data.clip_end = 2000
    scene.camera = cam
    for name,start,target in [
            ('arch',Vector((.4,8.,38)),Vector((0,9,0))),
            ('lake',curve(2.1),curve(4.72)+UP*18),
            ('mouth',curve(3.31)+UP*14,curve(4.56)+UP*22),
            ('inner',curve(4.7)+UP*5,curve(5.2)+UP*9),
            ('exit',curve(6.14)+UP*5,curve(6.98)+UP*4),
            ('ridge',Vector((-510,186,-381)),curve(5.46)+UP*42)]:
        bridge.hide_render = name!='arch'
        cave.hide_render = name=='arch'
        cam.location = (start.x,-start.z,start.y)
        d = target-start
        cam.rotation_euler = Vector((d.x,-d.z,d.y)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(QA / (name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    cave = export('cavern',cavern())
    bridge = export('ice_arch',ice_arch())
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'glacier.blend'),compress=True)
    (QA / 'clearance.json').write_text(json.dumps(sample_info, indent=2), encoding='utf8')
    if 'preview' in sys.argv:
        preview(cave,bridge)
    print('GLACIER Built both models.',flush=True)
