"""El Dorado's jade aqueduct keystone. Run with Blender 4.5, --background --python."""
from math import cos, sin, pi, sqrt
from pathlib import Path
from random import Random

import bpy

OUT = Path(__file__).resolve().parents[2] / "godot/art/jaguar_gate.glb"
rng = Random(117)

# Coordinates are (x, height, relief). The temple looks toward -Y in Blender.
POINTS, FACES, TINTS = [], [], []
GOLD, SUN, DARK_GOLD, COPPER = "F5B443", "FFDA75", "AC6323", "CF8639"
GLASS = "FFCE50"
JADE = ["167979", "289088", "23A18F", "3FAD92", "117878"]
BLOCK = ["314948", "344E4D", "385252", "384647", "394943", "2A4245", "405959"]
GREEN, LIGHT, SHADOW, BLACK = "275251", "477673", "1A3439", "101D24"
METAL = [GOLD, SUN, DARK_GOLD, COPPER]


def facet(indices, color, value=1.):
    FACES.append(indices)
    TINTS.append((color, value))


def panel(poly, back, front, color, bevel=.05, lip=.12):
    """Dressed solid with a bevel on the display side and deeper, darker returns."""
    n = len(poly)
    if sum(poly[i-1][0]*p[1]-poly[i-1][1]*p[0] for i,p in enumerate(poly)) < 0:
        poly = list(reversed(poly))
    x, y = [sum(p[axis] for p in poly)/n for axis in [0,1]]
    base = len(POINTS)
    for d, f in [(back,0),(max(back+.01,front-lip),0),(front,bevel)]:
        POINTS.extend([(u+(x-u)*f, -d, v+(y-v)*f) for u,v in poly])
    facet(list(reversed(range(base,base+n))), color, .89)
    facet(list(range(base+2*n,base+3*n)), color)
    for i in range(n):
        j = (i+1)%n
        for off, value in [(0,.74),(n,1.10 if poly[j][0]<poly[i][0] else .87)]:
            a, b = base+off+i, base+off+j
            facet((a,b,b+n,a+n),color,value)


def rect(x0,x1,y0,y1,back,front,c,bev=.04):
    panel([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],back,front,c,bev)


def ribbon(points, width, back, front, color):
    for (x,y),(u,v) in zip(points,points[1:]):
        l = sqrt((u-x)**2+(v-y)**2)
        a, b = (v-y)*width/(2*l), (x-u)*width/(2*l)
        panel([(x-a,y-b),(u-a,v-b),(u+a,v+b),(x+a,y+b)],back,front,color,.08)


def ring_point(a,r):
    return (r*cos(a),25+r*sin(a))


def arc(a,b,r,s,back,front,c,bev=.04):
    panel([ring_point(a,r),ring_point(b,r),ring_point(b,s),ring_point(a,s)],
          back,front,c,bev)


def vault():
    # Curved voussoirs and three running courses line the underside of the arch.
    for i in range(48):
        a,b = i*pi/48,(i+1)*pi/48
        arc(a,b,22.1,28.75,-6,5.06,SHADOW,.01)
        for j in range(4):
            d = -6+j*2.75
            arc(a+.001,b-.001,22.04,22.48,d,d+2.71,rng.choice(BLOCK),.02)
        for r,s,c,face in [(22.12,23.19,GOLD,5.94),(23.23,23.53,DARK_GOLD,5.61),
                           (23.57,25.08,rng.choice(JADE),5.53),(25.12,26.73,rng.choice(JADE),5.59),
                           (26.8,27.87,GOLD,6.03),(27.9,28.5,COPPER,5.65)]:
            arc(a+.001,b-.001,r,s,4.98,face,c,.063)
        if i%4 in (1,2):
            arc(a+.002,b-.002,24.62,25.63,5.41,5.76,GOLD)
            if i%4==1:
                arc(a+.002,b-.002,25.57,26.76,5.39,5.73,GOLD)
            else:
                arc(a+.002,b-.002,23.48,24.70,5.39,5.73,GOLD)
    for s in (-1,1):
        # Staggered block joints follow the arch rather than a square cutout.
        for row in range(22):
            y0,y1 = row*2.5,(row+1)*2.5
            def limit(y):
                return sqrt(max(0.,28.35**2-max(0,y-25)**2)) if y>25 else 22.08
            l0,l1 = limit(y0),limit(y1)
            panel([(s*l0,y0),(s*41.95,y0),(s*41.95,y1),(s*l1,y1)],-6,4.05,SHADOW,.011)
            cur = max(l0,l1) + rng.uniform(2.3,5.6)
            while True:
                if cur > 40.55: cur = 42
                panel([(s*(l0+.024),y0+.03),(s*(cur-.024),y0+.03),
                       (s*(cur-.024),y1-.03),(s*(l1+.024),y1-.03)],
                      3.97,rng.uniform(4.52,4.88),rng.choice(BLOCK),.045,.17)
                if cur==42: break
                l1=l0=cur
                cur += rng.uniform(4.4,6.2)
        for i in range(10):
            y = 2.5*i
            for x,w,c in [(22.1,1.16,GOLD),(23.33,1.75,rng.choice(JADE)),(25.13,1.52,rng.choice(JADE)),
                          (26.75,1.18,GOLD),(28,.47,COPPER),(38.4,1.15,DARK_GOLD)]:
                rect(s*x,s*(x+w),y+.03,y+2.47,4.4,5.64 if c in JADE else 6,c)
            for j in range(4):
                rect(s*22.06,s*22.63,y+.02,y+2.48,2.6*j-6,2.6*j-3.44,rng.choice(BLOCK))
        for h in [0,5.6,24.9,52.6]:
            x = 22.1 if h<25 else 13.
            for a,b,c,depth in [(0,.9,GREEN,6.08),(.9,1.28,GOLD,6.46),(1.28,2.,LIGHT,6.19)]:
                rect(s*x,s*42,h+a,h+b,3.9,depth,c,.026)
        for y in (13.2,20.7):
            chain = [(30.2,y-3.5),(30.2,y+2.8),(36.65,y+2.8),(36.65,y-2.05),
                     (32.45,y-2.05),(32.45,y+.76),(34.6,y+.76)]
            ribbon([(s*x,v) for x,v in chain],.85,4.26,5.2,COPPER)
        for v in (0,1,2):
            h = 54.67+v*1.64
            rect(0,s*(37-v*3),h,h+1.65,-5.95,4.29,rng.choice(BLOCK))


def face():
    for s in (-1,1):
        def relief(points, back, front, color, edge=.06, lip=.3):
            panel([(s*x,z) for x,z in points],back,front,color,edge,lip)

        def path(points,w,d,c):
            ribbon([(s*x,y) for x,y in points],w,d-.46,d,c)

        # Inner pinna, rim, and cut planes of the cheek.
        ear = [(13,61),(15.9,69.8),(22.6,73.1),(27.8,71),(29.2,66),(25.2,58)]
        relief(ear,-4.2,3.64,GREEN,.15,.9)
        relief([(16.6,64),(19,69),(23,71.1),(26.4,69.6),(27.5,66),(23.5,62)],
               3.2,4.13,COPPER,.13)
        relief([(18,64),(20.4,68.3),(23,69.4),(25.3,68.6),(26,66),(23.4,63)],
               3.8,4.36,SHADOW,.19)
        relief([(0,52),(10,49.8),(17.6,48.2),(25.8,54),(24.4,63.1),(16,68),(7,71),
                (0,71.3)],-5,5.8,GREEN,.05,.64)
        relief([(15.4,48.8),(18.3,45.45),(26.4,49.3),(28.62,55.16),(22,61.4)],
               3.22,5.59,SHADOW,.14,.44)
        # Gold scroll on the wall flowing towards the arch.
        path([(16.6,47.25),(24.6,48.8),(27.16,52.1),(35.1,52.1),(38.38,48.18),
              (37.9,42.1),(31.4,42.1),(30.3,46.92),(34.32,46.92),(34.32,44.16)],1.29,5.98,GOLD)
        relief([(4,53),(16,49.2),(21.74,54.45),(23.41,64.8),(14,65.85),(3,60.55)],
               5.31,6.6,SHADOW,.083,.56)
        relief([(5,55),(12.9,51.7),(16.6,52.31),(21.01,60.24),(12,57.69)],
               6.16,6.86,LIGHT,.08)
        # Deep almond eye, inset sunstone and feline pupil.
        socket = [(4.55,58.09),(9.75,54.54),(13.42,53.7),(16.9,55.18),(21.03,62.58),
                  (14.6,62.62),(8.38,60.75)]
        relief(socket,6.1,7.04,GOLD,.09,.24)
        relief([(5.94,58.26),(10.1,55.07),(13.32,54.48),(16.2,55.68),(20.1,62.42),
                (14.3,62.82),(8.75,60.68)],6.8,7.21,BLACK)
        relief([(7.12,58.18),(10.14,55.85),(13.05,55.36),(15.62,56.29),
                (18.42,61.33),(14.34,61.95),(9.64,60.49)],7.09,7.69,GLASS,.27,.32)
        relief([(12.02,55.56),(11.41,58.32),(12.02,61.27),(12.61,58.62)],7.59,7.83,BLACK)
        relief([(10.27,58.48),(10.58,57.87),(11.05,58.64),(10.58,59.52)],7.57,7.87,SUN)
        # Pronounced frown and forehead ridge.
        relief([(1.19,61.66),(4.84,56.97),(8.27,59.13),(16.96,61.56),(24.95,60.86),
                (19.48,66.8),(11.92,66.62),(7.73,65.66)],5.59,8.29,GREEN,.12,.77)
        path([(4.84,57.3),(8.42,59.46),(16.9,61.93),(23.9,61.43)],.55,8.52,GOLD)
        relief([(3.49,64.26),(9.72,67.49),(15.79,68.54),(14.08,70.62),(5.24,71.92)],
               4.4,6.87,LIGHT,.14,.53)
        relief([(0,53.9),(5.91,55.37),(5.11,60.65),(0,64.52)],5.68,8.3,LIGHT,.14,.64)
        # Projecting muzzle, whisker pits, stone nostrils and two golden tusks.
        relief([(0,48.36),(8.9,47.84),(14.98,44.72),(17.28,46.14),
                (14.28,52.93),(7.5,55),(0,53.3)],5.08,9.12,GREEN,.086,.63)
        for x,y in [(8.18,51.98),(11.17,50.64),(7.46,49.87),(13.5,48.47)]:
            relief([(x-.8,y),(x-.31,y-.54),(x+.84,y-.24),(x+.57,y+.46),(x-.4,y+.59)],
                   9,9.21,SHADOW)
        relief([(0,48.49),(5.94,53.37),(6.45,56.24),(2.42,58.83),(0,58.88)],
               7.9,10.8,SHADOW,.18,.69)
        relief([(1.17,51.64),(2.08,54.83),(4.27,55.38),(5.12,54.57),(4.86,53.44)],
               10.18,10.87,BLACK,.19)
        relief([(11.9,46.37),(16.48,44.44),(15.99,41.68),(14.89,41.92),(12.34,44.56)],
               6.38,8.61,GOLD,.24,.74)
        relief([(12.02,46.38),(16.5,44.52),(16.58,45.71),(11.72,47.63)],
               6.9,8.95,COPPER)
    panel([(-4.76,72.36),(4.76,72.36),(3.08,62.88),(0,60.45),(-3.08,62.88)],
          3.66,7.91,GOLD,.068,.42)
    for row in range(4):
        for j in range(3):
            w = 2.0 + .25*row
            y = 63.36+2.05*row
            rect((j-1.5)*w+.034,(j-.5)*w-.034,y,y+1.96,7.65,8.04,rng.choice(JADE))
    for i in range(-2,3):
        x = i*1.82
        rect(x-.88,x+.88,72.16,75-abs(i)*.85,-2.6,7.11,GOLD)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    vault()
    face()
    mesh = bpy.data.meshes.new("Sunstone")
    mesh.from_pydata(POINTS,[],FACES)
    mesh.update()
    assert not mesh.validate()
    obj = bpy.data.objects.new("Rain Jaguar",mesh)
    bpy.context.collection.objects.link(obj)
    for name,rough,metal in [("Jade stone",.63,0),("Burnished bronze",.32,.48),("Sunstone",.25,.28)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        bs = mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value = metal
        bs.inputs["Roughness"].default_value = rough
        if name == "Sunstone":
            bs.inputs["Emission Color"].default_value = (1,.46,.047,1)
            bs.inputs["Emission Strength"].default_value = 1.85
        attr = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        attr.layer_name = "Tint"
        mat.node_tree.links.new(attr.outputs["Color"],bs.inputs["Base Color"])
        mesh.materials.append(mat)
    tint = mesh.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for poly,(color,value) in zip(mesh.polygons,TINTS):
        poly.material_index = 2 if color==GLASS else int(color in METAL)
        rgb = tuple(min(1,v*value/255) for v in bytes.fromhex(color))
        for i in poly.loop_indices:
            tint.data[i].color_srgb = (*rgb,1)
    mesh.calc_loop_triangles()
    # Confirm every triangular face lies outside the player's flight corridor.
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri
    center = Vector((0,25,0))
    screen = [Vector((x,max(z,25),0)) for x,_,z in POINTS]
    clearance = min((center-closest_point_on_tri(center,*(screen[i] for i in tri.vertices))).length
                    for tri in mesh.loop_triangles)
    print("Jaguar dimensions",tuple(obj.dimensions),"clearance",clearance,"triangles",len(mesh.loop_triangles))
    assert clearance >= 22 and len(mesh.loop_triangles)<70000
    bpy.ops.export_scene.gltf(filepath=str(OUT),export_format="GLB",export_yup=True)


if __name__ == "__main__":
    build()
