"""Cinder King's remains. Run with Blender 4.5 --background --factory-startup -P this_file.py.

The flight corridor runs down -Z through the jaws. All control points use
Godot coordinates. Each complete landmark is a single vertex-painted mesh.
"""
from math import sin, cos, tau, pi
from pathlib import Path
from random import Random

import bmesh
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

OUT = Path(__file__).resolve().parents[2] / "godot/art/cinder"
BONE, RIM, ASH, UMBER = "D1AD81", "F6D9A6", "AB805F", "684637"
CREAM, DENTIN, CHALK = "FFEBBF", "DDA873", "EDD09D"
BASALT, SOOT, FISSURE, RUST = "28212E", "171420", "432836", "7A4841"
BRASS, GILT, BRONZE = "CA7329", "FFCA68", "853D24"
JADE, TEAL, FIRE = "19877D", "06434D", "5DFFE3"


class Relic:
    def __init__(self, name):
        self.name = name
        self.seed = Random(31423)
        self.points, self.faces, self.paint, self.materials = [], [], [], []
        self.side = 1

    def dot(self, p, color, shade=1.):
        x, y, z = p
        self.points.append((self.side*x, -z, y))
        # Warm, iron-stained edges and occasional sun-bleached flecks.
        tint = shade*(1.+.043*sin(x+2*y-z)+.038*cos(.6*x-z)+self.seed.uniform(-.045,.045))
        self.paint.append(tuple(min(1., c*tint/255.) for c in bytes.fromhex(color))+(1.,))
        return len(self.points)-1

    def face(self, indices, material):
        self.faces.append(indices)
        self.materials.append(material)

    def shell(self, rows, material=0, capped=True):
        for a, b in zip(rows, rows[1:]):
            for i in range(len(a)):
                self.face((a[i-1], a[i], b[i], b[i-1]), material)
        if capped:
            self.face(tuple(reversed(rows[0])), material)
            self.face(tuple(rows[-1]), material)

    def relief(self, outline, layers, material=0, origin=None):
        """Solid bevels, raised crests and stepped hollows measured from the carved rim."""
        edge = list(map(V, outline))
        center = V(origin) if origin else sum(edge, V((0, 0, 0)))/len(edge)
        rows = []
        for scale, depth, color in layers:
            rows.append([self.dot(center.lerp(p, scale)+V((0, 0, depth)), color) for p in edge])
        self.shell(rows, material)

    def sweep(self, stations, tint, n=10, guide=(0, 0, 1), material=0, twist=0., flute=0.):
        """Sweep elliptical sections using a parallel transported local frame."""
        points = [V(s[:3]) for s in stations]
        rows, axis = [], V(guide)
        for j, (c, station) in enumerate(zip(points, stations)):
            t = (points[min(j+1, len(points)-1)] - points[max(j-1, 0)]).normalized()
            lateral = t.cross(axis).normalized()
            axis = lateral.cross(t).normalized()
            assert axis.length > .99
            rx, ry = station[3], station[-1]
            base = tint if isinstance(tint, str) else tint[j]
            row = []
            for k in range(n):
                a = tau*k/n + twist*j
                rib = 1. + flute*(1 if k%2 else -1)
                v = (axis*(cos(a)*rx) + lateral*(sin(a)*ry))*rib
                shade = 1. + min(.085, .08*v.y/max(rx, ry)) + flute*(1 if k%2 else -.65)
                row.append(self.dot(c+v, base, shade))
            rows.append(row)
        self.shell(rows, material)

    def cusp(self, path, n=9, ivory=False):
        colors = ([ASH, DENTIN, CHALK, CREAM, RIM] if ivory else
                  [UMBER, BONE, RIM, ASH, UMBER])
        self.sweep(path, [colors[round(i*4/(len(path)-1))] for i in range(len(path))], n)

    def collar(self, p, axis, radius, width, inlaid=True):
        """Burnished binding: rolled gold rims, blackened waist, lozenge rivets."""
        t = V(axis).normalized()
        u = t.cross(V((1, 0, 0)) if abs(t.x)<.85 else V((0, 1, 0))).normalized()
        v = t.cross(u)
        rows = []
        for shift, scale, tint in [(-.60,.92,BRONZE),(-.51,1.0,GILT),(-.38,1.,BRASS),
                                   (-.30,.95,BRONZE),(.30,.95,BRONZE),(.38,1.,BRASS),
                                   (.51,1.,GILT),(.60,.92,BRONZE)]:
            c = V(p) + t*shift*width
            rows.append([self.dot(c+(u*cos(tau*k/16)+v*sin(tau*k/16))*radius*scale,tint)
                         for k in range(16)])
        self.shell(rows, 1)
        if not inlaid:
            return
        for k in range(8):
            a = tau*k/8
            out = u*cos(a)+v*sin(a)
            side = t.cross(out)
            center = V(p)+out*radius*.94
            back, front = [], []
            for d in [t*width*.40, side*radius*.28, -t*width*.40, -side*radius*.28]:
                back.append(self.dot(center+d-out*radius*.09, BRASS))
                front.append(self.dot(center+d*.72+out*radius*.065, GILT))
            self.shell([back, front], 1)

    def cracks(self, paths):
        """Press fine branching fissures flush against the exposed surfaces."""
        tree = BVHTree.FromPolygons(self.points, self.faces)
        for size, path in paths:
            samples = []
            for a, b in zip(path, path[1:]):
                start, end = V(a), V(b)
                count = max(1, round((start-end).length/1.7))
                samples.extend(start.lerp(end,k/count) for k in range(count))
            samples.append(V(path[-1]))
            stations = []
            for i, (x,y) in enumerate(samples):
                pos = tree.ray_cast(V((x,-60,y)), V((0,1,0)))[0]
                assert pos is not None, (x,y)
                width = size*(.17 + .83*sin(i*pi/(len(samples)-1)))
                stations.append((abs(x),y,-pos.y,width*.6,width))
            self.side = 1 if path[0][0]>0 else -1
            self.sweep(stations, UMBER, 5)
        self.side = 1

    def save(self, limit):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        geo = bpy.data.meshes.new(self.name)
        geo.from_pydata(self.points, [], self.faces)
        geo.update()
        assert not geo.validate()
        obj = bpy.data.objects.new(self.name, geo)
        bpy.context.collection.objects.link(obj)
        for name, rough, metal in [("Weathered ivory",.81,0.),("Molten brass",.34,.57),
                                   ("Soul fire",.15,0.)]:
            mat = bpy.data.materials.new(name)
            mat.use_nodes = True
            bs = mat.node_tree.nodes.get("Principled BSDF")
            bs.inputs["Metallic"].default_value = metal
            bs.inputs["Roughness"].default_value = rough
            if name == "Soul fire":
                bs.inputs["Emission Color"].default_value = (.027, .95, .82, 1.)
                bs.inputs["Emission Strength"].default_value = 3.25
            attr = mat.node_tree.nodes.new("ShaderNodeVertexColor")
            attr.layer_name = "Paint"
            mat.node_tree.links.new(attr.outputs["Color"], bs.inputs["Base Color"])
            geo.materials.append(mat)
        paint = geo.color_attributes.new(name="Paint", type="BYTE_COLOR", domain="POINT")
        for datum, tint in zip(paint.data, self.paint):
            datum.color_srgb = tint
        for face, mat_index in zip(geo.polygons, self.materials):
            face.material_index = mat_index
        bm = bmesh.new()
        bm.from_mesh(geo)
        assert all(e.is_manifold for e in bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(geo)
        bm.free()
        geo.calc_loop_triangles()
        assert len(geo.loop_triangles) < limit
        # Every triangle must lie completely beyond at least one aperture plane.
        bounds = [(round(min(a),2),round(max(a),2)) for a in zip(*[(x,y,-z) for x,z,y in self.points])]
        for tri in geo.loop_triangles:
            projected = [self.points[i] for i in tri.vertices]
            assert tri.area > .00001, projected
            assert any(min(p[k]*s for p in projected) >= d
                       for k,d in [(0,32.),(2,23.)] for s in (1,-1)), projected
        print("RELIC", self.name, len(geo.loop_triangles), "triangles", bounds, "aperture OK")
        OUT.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(OUT/(self.name+".glb")), export_format="GLB",
                                  export_yup=True, export_vertex_color="ACTIVE", export_animations=False,
                                  export_cameras=False, export_lights=False)


def gem(m, x, y, z, width, height, light=True):
    outline = [(x-width, y, z), (x, y-height, z), (x+width, y, z), (x, y+height, z)]
    m.relief(outline, [(1.,-2.,BRONZE), (1.,0.,BRASS), (.85,.9,GILT), (.66,1.,TEAL)], 1)
    m.relief(outline, [(.65,.7,JADE), (.56,1.5,JADE), (.18,2.3,FIRE)], 2 if light else 0)


def horns(m):
    # Spiral growth rings wind into the tips, their ridges continuing under the gilt cuffs.
    knots = [V(p) for p in [(32,64,-3),(45,75,-8),(59,85,-17),(68,99,-24),
                             (69,113,-29),(63,124,-35),(51,132,-44),(47,140,-53)]]
    radii = [12., 12.3, 10.7, 8.3, 6.6, 5., 2.65, .15]
    rings, tint = [], []
    for i, (p, q) in enumerate(zip(knots, knots[1:])):
        a = knots[max(0, i-1)]
        d = knots[min(len(knots)-1, i+2)]
        for j in range(6):
            t = j/6.
            point = p+.5*t*((q-a)+t*((2*a-5*p+4*q-d)+t*(3*(p-q)+d-a)))
            r = (radii[i]*(1.-t)+radii[i+1]*t)*[.92,1.025,1.][j%3]
            rings.append((*point,r,r*.92))
            tint.append((["69433E","E5BF88","BD875B"] if i < 3 else
                         ["422B31","A47355","7D5042"] if i < 5 else
                         ["302133","6A4144","4B2B34"])[j%3])
    m.sweep(rings+[(*knots[-1],.14)], tint+[BASALT], 20, twist=.113, flute=.045)
    for i, r, w in [(1,14.,7.6),(2,12.05,4.),(4,7.55,4.)]:
        m.collar(knots[i],knots[i+1]-knots[i-1],r,w,i!=2)
    m.cusp([(38,56,-7,8),(49,62,-13,7),(61,67,-22,5.6),(74,71,-27,2.7),(84,81,-36,.16)],12)
    # Horn bases have a flared, split bony socket.
    for i in range(4):
        x = 27+5.6*i
        m.cusp([(x,59,-3,6.4),(x+1,67,2,5.),(x+1.4,76-i*.68,4,2.05),
                (x+1.8,81-i,5,.14)],8)


def socket(m):
    # Slanted eye fenestra, thick bone rim, black hollow and recessed luminous iris.
    eye = [(11,48,21),(15,43,21),(24,40,20),(34,41,16),(42,46,11),
           (46,58,9),(44,64,10),(36,64,13),(24,58,17),(16,53,20)]
    eye_center = (28,50,16)
    m.relief(eye, [(1.18,-11.,UMBER),(1.22,.2,ASH),(1.07,3.,RIM),(1.,3.5,BONE),
                   (.93,2.,UMBER),(.87,.4,FISSURE),(.74,-2.,SOOT),(.5,-3.,SOOT)], origin=eye_center)
    iris = [(18,48.5,20),(25,45,18),(32,46,16),(38,51,14),(40,57,13),
            (32,54,16),(25,51,18)]
    m.relief(iris, [(1.14,-2.,SOOT),(1.,-.8,TEAL),(.82,.5,JADE),(.56,1.1,JADE)])
    m.relief(iris, [(.81,.1,JADE),(.71,1.,FIRE),(.42,1.56,"DBFFEE")], 2)
    m.relief([(27.9,50,20),(29.9,45.2,19.8),(31.2,50,19.2),(30.,54.5,19.8)],
             [(1.,-4.5,BASALT),(.87,.15,SOOT)])
    # Overhanging brow, fractured cheekbone and temporal notch.
    brow = [(7,51,24),(20,54,21.3),(37,62,15),(51,72,9),(42,71,8),
            (30,68,13),(20,62,19),(10,62,21)]
    m.relief(brow, [(.91,-9.,UMBER),(1.,0.,ASH),(.94,2.9,RIM),(.73,4.,BONE)])
    m.cusp([(38,64,10,4.8),(48,68,11,4.8),(59,77,8,2.7),(64,86,5,.14)])
    cheek = [(17,40,20),(34,40,16),(45,48,10),(52,58,5),(54,42,6),
             (50,32,9),(42,25,12),(34,27,17),(25,30,22)]
    m.relief(cheek, [(1.,-12.,UMBER),(1.,1.,ASH),(.86,3.6,BONE),(.51,5.5,CHALK)])
    for i, (y, span) in enumerate([(49,25),(43,23),(36,16)]):
        m.cusp([(44,y,2,5.8),(52,y+1,5,5.),(52+span*.6,y+4,-2,2.8),
                (52+span,y+9-i*3,-11,.14)])


def muzzle(m):
    # Elevated nasal cavity and the paired, swept-back nostrils in a short hooked snout.
    m.relief([(0,32,32),(13,32,30),(26,36,23),(24,43,23),(14,51,29),
              (0,54,31),(-14,51,29),(-24,43,23),(-26,36,23),(-13,32,30)],
             [(.91,-15.,UMBER),(1.,-3.,ASH),(.99,1.5,BONE),(.86,4.3,RIM),(.36,6.,BONE)])
    m.relief([(0,33,37),(3.3,40,37),(8,48,32),(14,55,22),(9,66,17),
              (0,73,14),(-9,66,17),(-14,55,22),(-8,48,32),(-3.3,40,37)],
             [(.95,-6.,UMBER),(1.,1.,ASH),(.84,3.,RIM),(.44,6.,BONE)],origin=(0,52,26))
    m.cusp([(0,47.5,34,6.), (0,54,36,5.4), (0,61,37,3.6), (0,68,34,1.7), (0,72,31,.15)],10)
    m.sweep([(-22,36,23,4.5),(-13,34,28,4.4),(0,33,30,4.6),
             (13,34,28,4.4),(22,36,23,4.5)],BONE)
    for side in (-1, 1):
        m.side = side
        nostril = [(4.3,40,37.6),(6,36.4,37.4),(12,37,35.3),(18.2,40.5,32.2),
                   (15,46.2,33),(8.,49.,35.)]
        m.relief(nostril, [(1.15,-5.,ASH),(1.06,.8,BONE),(.88,1.5,RIM),
                           (.8,1.,UMBER),(.65,.64,SOOT),(.29,.63,SOOT)])
        m.cusp([(15,47,28,3.1),(20,49.7,29,2.),(26.6,54.6,28,.1)])
    m.side = 1


def jaws(m):
    # Double yoke of the jaw ramus forms the bearing structure at either side of the route.
    m.sweep([(41,48,-10,11,12),(46,35,-12,12,11),(49,22,-14,10,11),
             (49,5,-11,10,9),(50,-8,-5,8,7),(47,-22,4,10,8),(40,-31,13,9,7)],
            [UMBER,ASH,BONE,ASH,UMBER,ASH,BONE],12)
    m.sweep([(43,36,7,8.4),(47,28,2,9.),(48,20,-5,7.),(49,15,-12,8.),
             (51,4,-19,6.),(53,-12,-22,4.7),(51,-28,-15,6.),(46,-34,-9,7.)],
            [BONE,RIM,ASH,UMBER,ASH,BONE,ASH,UMBER],10)
    m.cusp([(50,24,-6,8),(57,23,-10,5),(65,20,-21,2.8),(69,23,-32,.15)])
    m.cusp([(48,17,-10,6),(55,17,-9,4),(60,15,-14,2),(64,13,-23,.1)])
    # Socket beneath the zygomatic arch.
    m.relief([(38,29,17),(44,27,13),(50,34,8),(54,28,6),(49,21,8),(43,22,11)],
             [(1.,-10.,UMBER),(.96,.5,ASH),(.81,2.,BONE),(.71,1.,FISSURE),(.6,.5,SOOT)])
    # Canine and tusk hooks guard the outer edge of the mouth.
    m.sweep([(39,35,15,6.2),(40,31,17,6.1),(39,28,19,5.1),(38,25,20,4.2)],
            [ASH,RIM,BONE,UMBER],10)
    m.cusp([(38.6,30,19,5.1),(38,24,21,4.6),(37,17,22.5,3.8),
            (36,10,22,2.8),(35,2,19.3,1.4),(34,-3.,15.7,.14)],11,True)
    m.collar((38.,24.2,21),(-1,-6,1.7),5.05,2.,False)
    m.cusp([(43,28,10,4.1),(43,22,12,3.4),(42,15,12.5,2.1),(40,9,9,.16)],9,True)
    m.cusp([(39,-30,16,6.3),(41,-24,19,5.7),(41,-18,21,4.),
            (40,-11,21,2.5),(37,-4.,18,.16)],10,True)
    m.collar((41,-23,19.4),(.12,1.,.36),6.,2.,False)
    m.cusp([(48,-19,2,4.6),(52,-12,3,4.),(54,-5,0,2.),(54,-2,-6,.2)],9)
    for i, (x,y,z,l) in enumerate([(3,32,31,7.7),(9,32.6,30,6.3),(15,33,28,8.5),
                                    (20,34,25,6.8),(25,34,23.5,9.8),(31,33,21,8.5)]):
        m.cusp([(x,y+2,z,3.6),(x,y-1,z+.7,3.),(x-.3,y-l*.55,z+1.2,1.9),
                (x-.9,y-l,z-.1,.11)],8,True)
        h = 5.+(i%3)*.7
        m.cusp([(x,-33,25-.012*x*x,3.1),(x,-30.,26-.012*x*x,2.4),
                (x-.4,-30.+h*.6,26-.012*x*x,1.7),(x-1.,-30.+h,24-.012*x*x,.1)],7,True)
    # A dark groove between the outer and inner plates of the dentary.
    m.sweep([(4,-36,30,1.7,1.), (15,-35.6,30.,1.9,1.1), (27,-34.5,27.,2.,1.2),
             (39,-32.7,22.,1.9,1.2),(46,-29,16,1.2,.9)], UMBER, 7)
    m.sweep([(0,-37.,30.5,2.4,1.8),(15,-36.8,30.2,2.1,1.55),(27,-35.6,27.6,1.85,1.35),
             (38,-34.2,22.,1.9,1.5),(45,-30.,16.,1.45,1.2)],
            [ASH,BONE,CHALK,BONE,ASH], 7)
    m.sweep([(48,12,-5,5.8),(48,3,-1,5.),(49,-6,3,3.8),(48,-19,9,2.8),
             (44,-26,15,.4)],[ASH,CHALK,BONE,ASH,RUST],8)
    m.relief([(44,22,6),(48,24,6),(53,18,3),(56,12,1),(52,5,.5),(48,3,1),
              (43,9,2),(41,16,3)],[(1.,-10.,UMBER),(1.,-1.,ASH),(.85,1.,RIM),
                                    (.72,1.8,ASH),(.48,2.,BONE)])
    gem(m,48,14,6.,3.8,7.,False)
    # The socket-facing side of the cheekbone passes close enough to see its tendon ridge.
    m.sweep([(44,26,-11,5.),(43,16,-10,4.8),(43,7,-7,4.),(44,-4,-2,3.8),
             (44,-14,5,3.6),(42,-25,11,3.9)], [ASH,RIM,ASH,UMBER,ASH,BONE],9)
    m.collar((49,-2,-6),(.05,-1,.42),9.4,4.,True)


def palate(m):
    # Imbricated bone follows the vaulted underside. These are visible from within the maw.
    for i, z in enumerate((16.,6.,-4.,-14.)):
        h = 31. + (1. if i==0 else 0.)
        m.sweep([(-32,39,z-6,3.3,3.8),(-23,35.5,z-3,3.,3.4),(-14,32.8,z,2.6,2.9),
                 (0,h,z+2.,3.4,2.7),(14,32.8,z,2.6,2.9),(23,35.5,z-3,3.,3.4),
                 (32,39,z-6,3.3,3.8)], [UMBER,ASH,BONE,DENTIN,BONE,ASH,UMBER], 9)
    m.sweep([(0,32,25,2.6,3.8),(0,30,17,2.4,3.1),(0,29,6,2.,2.5),
             (0,29,-6,1.8,2.),(0,31,-17,1.6,1.8),(0,35,-24,.38,.36)],
            [ASH,BONE,CHALK,BONE,ASH,UMBER],8,(0,1,0))


def wyrm():
    m = Relic("wyrm")
    # Loft the whole cranium, narrower at the occiput and prow.
    m.sweep([(0,48,-28,10,15),(0,51,-24,17,30),(0,53,-12,22,44),
             (0,52,0,21,47),(0,52,9,19,34),(0,50,19,15,19),(0,44,28,9,15)],
            [UMBER,ASH,BONE,BONE,UMBER,ASH,CHALK],16,(0,1,0))
    m.sweep([(-47,-29,6,8,8),(-40,-32,14,8,7),(-31,-34,19,7,6.),
             (-19,-34.6,23,7.7,5.8),(0,-35,25,8,6.),(19,-34.6,23,7.7,5.8),
             (31,-34,19,7,6.),(40,-32,14,8,7),(47,-29,6,8,8)], BONE, 12)
    palate(m)
    # Diadem and the large back-swept central crest separate the two horns.
    m.cusp([(0,64,-1,10),(0,75,-1,10),(0,86,-6,6.6),(0,96,-14,4.),(0,104,-26,.16)],12)
    for side in (-1,1):
        m.side = side
        horns(m)
        jaws(m)
        socket(m)
        for i in range(2):
            x = 11.+10*i
            m.cusp([(x,65,-8,7),(x+2,75,-7,6.),(x+6,83-i*5,-15,3.2),
                    (x+9,92-i*7,-25,.22)],9)
        m.sweep([(5.7,69.6,21.2,1.2),(10.,68,22,1.4),(17,73,15,1.7),
                 (27,72,11,1.25),(31,67,9,1.)],GILT,7,material=1)
        m.relief([(5,67,20),(12,74,13),(22,75,8),(17,66,16),(9,57,22)],
                 [(1.,-6.,ASH),(1.,1.5,BONE),(.61,4.2,CHALK)])
    m.side = 1
    muzzle(m)
    gem(m,0,73.5,21,7.5,12.)
    m.cracks([
        (.47,[(40,47),(42,43),(41,42),(44,38),(43,34)]),
        (.27,[(41,42),(37,40),(37.5,38)]),
        (.52,[(-39,37),(-35,38),(-33,35),(-31,35.8),(-29,33)]),
        (.37,[(-44,64),(-40,62),(-37.5,64),(-34,61)]),
        (.44,[(21,57),(25,58),(26,60),(29,60.8),(31,64)]),
        (.39,[(-18,44),(-17,41),(-19,39)]),
        (.41,[(10,-31),(13,-33),(12.5,-35),(16,-38)]),
        (.53,[(-27,-30),(-26,-32),(-23,-32.2),(-24,-34.5),(-20,-37)]),
        (.32,[(-23,-32.2),(-21,-31.5),(-18,-32)]),
        (.43,[(44,-33),(42,-32),(41,-29),(38,-28)]),
        (.35,[(-48,-3),(-51,-5),(-49,-7),(-51,-12)]),
    ])
    m.save(38000)


def vertebra():
    m = Relic("vertebra")
    # Interlocking spinal column, with a rib pair at each intervertebral disc.
    m.sweep([(0,40,-19,6.,7.5),(0,40,-16.,6.5,7.),(0,40,-11,8.,11.),
             (0,40,-4,6.,8.),(0,40,0,5.,8.),(0,40,5,5.2,7.),
             (0,40,10,8.,11.),(0,40,16,6.4,8.),(0,40,19,6.,7.5)],
            [UMBER,ASH,BONE,ASH,UMBER,ASH,CHALK,ASH,UMBER],12,(0,1,0))
    for i,z in enumerate((-10,10)):
        m.side = 1
        m.cusp([(0,43,z,7.6),(0,52,z-3,6.5),(0,59,z-7,3.),
                (0,65-i*2,z-15,.14)],11)
        for side in (-1,1):
            m.side = side
            m.cusp([(5,42,z,5.),(16,46,z-1,4.9),(28,49,z-5,2.5),
                    (35,56-i*3,z-11,.13)])
            m.sweep([(3,40,z,6,6.5),(12,40,z,5.6,6.9),(24,39,z-1,5.,6.),
                     (36,34,z-3,4.8,5.9),(44,25,z-4,4.5,5.3),
                     (49,13,z-5,4.3,4.8),(51,-2,z-4,4.4,4.8),
                     (50,-16,z-2,4.2,4.2),(46,-29,z+1,3.6,3.9),
                     (40,-39,z+3,2.4,2.7),(35,-45,z+4,.35,.26)],
                    [UMBER,ASH,BONE,RIM,BONE,CHALK,BONE,ASH,DENTIN,UMBER,RUST],12,flute=.04)
            m.cusp([(45,23,z-5,4.5),(49,24,z-6,4.),(55,26,z-10,2.),
                    (61,27,z-19,.12)])
            m.collar((40,30.1,z-3.4),(8,-9,-1),6.35,4.,True)
            m.collar((49.4,10.7,z-4.8),(1,-6,.25),5.4,2.3,False)
            if i == 1:
                m.collar((17,39.5,z-.52),(10,-1,-1),7.,4.2,True)
                m.cusp([(50,-15,z-4,3.8),(54,-8,z-5,3.2),(56,-4,z-8,1.9),(57,-2,z-14,.16)])
        m.side = 1
        if i:
            m.relief([(0,31.8,19),(11,40,18),(0,50,18),(-11,40,18)],
                     [(1.,-5.,ASH),(.95,.1,CHALK),(.86,.7,ASH),(.71,1.,BONE)])
            gem(m,0,41.,20.,5.,7.2)
    m.cracks([(.44,[(50,19),(48,16),(46,16.5),(46.5,12)]),
              (.45,[(-27,41),(-30,38),(-27,36),(-28,34)]),
              (.35,[(-53,8),(-51,7),(-51,5),(-48,3)])])
    m.save(10000)


if __name__ == "__main__":
    wyrm()
    vertebra()
