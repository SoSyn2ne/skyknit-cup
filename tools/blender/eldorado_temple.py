"""Original Sun Court for the El Dorado flight demo.

blender --background --factory-startup --python tools/blender/eldorado_temple.py
Model is in meters, Z up, processional stair facing -Y (Godot +Z).
"""

import math
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "godot/art/sun_temple.glb"
rng = Random(121523)
vertices, faces, colors = [], [], []
SUN = "F8B849"
GLINT = "FFE38C"
BRONZE = "AF5F21"
SHADE = "533C36"
MAZE = "0E5957"
JADE = "22968B"
STONE = ["C78450", "E3A96A", "D79856", "E9B578"]
ROSE = "C63724"
LEAVES = ["3E7044", "63983B", "85AA44", "295F47"]


def mesh(points, polygons, color):
    first = len(vertices)
    vertices.extend(points)
    for poly in polygons:
        faces.append(tuple(first + i for i in poly))
        colors.append(color)


def loft(a, b, color):
    n = len(a)
    sides = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    mesh(a + b, [tuple(reversed(range(n))), tuple(range(n, 2*n))] + sides, color)


def block(x, y, z, w, d, h, color, *, taper=0, cut=0, slope=0, stair_back=None):
    def outline(dz, shrink):
        a, b = w/2 - shrink, d/2 - shrink
        if cut:
            xy = [(-a+cut,-b), (a-cut,-b), (a,-b+cut), (a,b-cut),
                  (a-cut,b), (-a+cut,b), (-a,b-cut), (-a,-b+cut)]
        else:
            xy = [(-a,-b), (a,-b), (a,b), (-a,b)]
        if stair_back is not None:
            xy[1:1] = [(-8.7,-b),(-8.7,stair_back),(8.7,stair_back),(8.7,-b)]
        return [(x+u, y+v, z+dz+slope*v) for u,v in xy]
    loft(outline(0, 0), outline(h, taper), color)


def front(xz, y, depth, color):
    # Counterclockwise in X/Z. Extrude towards the river.
    loft([(x, y, z) for x,z in xz], [(x, y-depth, z) for x,z in xz], color)


def vine(x, y, z, length):
    # Separate overlapping lobes catch the low sunlight on terrace edges.
    for i in range(5):
        a = z - i*length*.19
        xx = x + rng.uniform(-.3, .3)
        r = (1 - i*.17)*rng.uniform(.7, 1.5)
        front([(xx-.8*r,a), (xx+.2*r,a-length*.43), (xx+r,a),
               (xx,a+.25*r)], y, .28+.07*i, rng.choice(LEAVES))
    for i in range(6):
        angle = i*math.tau/6
        length = rng.uniform(.7, 1.8)
        dx, dy = math.cos(angle), math.sin(angle)
        leaf = [(x,y,z-.3), (x+dx*.7-dy*.28,y+dy*.7+dx*.28,z+.6),
                (x+dx*length,y+dy*length,z+rng.uniform(.3, 1.2)),
                (x+dx*.7+dy*.28,y+dy*.7-dx*.28,z+.6), (x+dx*.6,y+dy*.6,z+.85)]
        for j in range(4):
            mesh([leaf[j], leaf[(j+1)%4], leaf[4]], [(2,1,0)], rng.choice(LEAVES))


def pennant(x, y, top, height, w):
    block(x,y,top,w+.5,.4,.33,SUN)
    for i in range(4):
        a, b = i/4, (i+1)/4
        # Fold in depth and drift to the right.
        def edge(t):
            return (x+w*(t-.5)+.45*t*t, y-.4*math.sin(t*5), top)
        def tail(t):
            u,v,z = edge(t)
            return (u+.95,v-.6,z-height+abs(t-.5)*w)
        points = [edge(a), tail(a), tail(b), edge(b)]
        mesh(points, [(0,1,2,3)], [ROSE,"EA5231","9D2521",ROSE][i])
        for t in (.15,.78):
            def border(u,v):
                pos = Vector(edge(u)).lerp(Vector(tail(u)),v)
                return pos.x, pos.y-.035, pos.z
            mesh([border(a,t),border(a,t+.04),border(b,t+.04),border(b,t)],[(0,1,2,3)],SUN)


def terraces():
    for k in range(5):
        z, w, d = k*6, 90-k*12, 76-k*11
        for zz, inset, height, taper, color in [
            (0,0,.65,.12,SHADE), (.65,.12,.4,.1,STONE[1]),
            (1.05,.22,2.8,1.6,STONE[(k+2)%4]), (3.85,1.82,.25,0,SHADE),
            (4.1,1.5,.32,0,SUN), (4.42,1.61,.94,0,MAZE),
            (5.36,1.4,.45,0,STONE[3]), (5.81,1.48,.19,0,GLINT)]:
            block(0,0,z+zz,w-2*inset,d-2*inset,height,color,taper=taper,cut=2.6,
                  stair_back=-d/2+6.2)
        for side in (-1,1):
            for i in range(11, int(w/2)-5, 3):
                x = side*i
                f = -d/2
                # Recessed ziggurat motif under the lip.
                front([(x-1.22,z+4.43),(x+1.22,z+4.43),(x+.48,z+5.25),
                       (x-.48,z+5.25)], f+1.61,.09, rng.choice([SUN,SUN,JADE]))
                if i%2 and rng.random()<.82:
                    block(x,f+1.05,z+.91,1.65,1.68,3.1,STONE[k%4],taper=.26)
            for i in range(-int(d/2)+6, int(d/2)-4, 5):
                block(side*(w/2-1.57),i,z+4.47,.19,2,.8,rng.choice([SUN,JADE]))
            for _ in range(1 + (4-k)//2):
                vine(side*rng.uniform(12,w/2-5),-d/2+1.39,z+6,rng.uniform(1.8,4.6))
        # Individual rough-cut terrace corner lintels.
        for sx in (-1,1):
            for sy in (-1,1):
                x,y = sx*(w/2-5), sy*(d/2-5)
                block(x,y,z+.6,7.1,7.1,5.2,STONE[0],taper=.7,cut=1)
                block(x,y,z+5.8,6.4,6.4,.52,SUN,cut=.7)
                block(x,y,z+6.32,5.1,5.1,.58,MAZE,cut=.63)
                block(x,y,z+6.9,4.7,4.7,.27,STONE[3],cut=.64)
                if sy<0:
                    block(x,y-3.22,z+1.55,3.4,.65,3.72,MAZE,cut=.22)
                    front([(x-1.54,z+3.4),(x,z+1.88),(x+1.54,z+3.4),
                           (x,z+4.92)], y-3.56,.33,SUN)
                    block(x,y-3.92,z+2.95,.9,.16,.9,JADE)
                    if k in (0,2,4):
                        vine(x+sx*1.8,y-2.68,z+7.17,3.25)


def stair():
    # A long central ribbon of stone, two balustrades, one narrow spine.
    run = 28.5
    rise = 31.87
    mid = -38 + run/2
    for i in range(80):
        block(0,-38+(i+.5)*run/80,0,15,run/80,rise*(i+1)/80, rng.choice(STONE[1:]))
    for side in (-1,1):
        x = side*8.25
        block(x,mid,rise/2,2.7,run,1.45,STONE[0],slope=rise/run)
        block(x,mid,rise/2+1.45,2.85,run,.45,SUN,slope=rise/run)
        block(x,mid,rise/2+1.9,1.22,run,.13,JADE,slope=rise/run)
        for i in range(5):
            y,z = -36+i*5.5, i*6
            block(x,y,z,3.78,4.08,4.2,MAZE,cut=.42)
            block(x,y,z+4.2,3.94,4.35,.5,SUN,cut=.5)
            block(x,y,z+4.7,2.55,3.04,1.56,STONE[1],taper=.46)
            block(x,y-2.03,z+1.15,1.45,.35,2.4,SUN)
    block(0,mid,rise/2,.74,run,.58,MAZE,slope=rise/run)
    block(0,mid,rise/2+.58,.49,run,.14,SUN,slope=rise/run)


def sanctuary():
    block(0,0,30,31,19,1.4,STONE[0],cut=1)
    block(0,0,31.4,30,18,.47,GLINT,cut=1)
    block(0,1,31.87,24,11,8,MAZE)
    block(0,-4.53,31.87,6.8,.15,7.8,"201C22")
    for x in (-13,-8,-4,4,8,13):
        for y in (-7,7):
            block(x,y,31.87,2.85,2.85,1.02,BRONZE,cut=.3)
            block(x,y,32.89,2.46,2.46,5.8,STONE[3],cut=.37)
            for dz in (33,37.85):
                block(x,y,dz,2.65,2.65,.57,SUN,cut=.24)
            block(x,y,38.69,3.08,3.08,1.31,SUN,cut=.28)
            if y<0:
                block(x,y-1.24,33.57,.85,.1,4.28,BRONZE)
                for j in range(3):
                    block(x,y-1.3,33.93+j*1.29,.61,.11,.84,JADE)
    for i,(w,d,h,c) in enumerate([(32,20,.6,SHADE),(33,21,.55,SUN),(32,20,1.76,MAZE),
                                   (34,22,.38,GLINT),(33,21,1.2,SUN),(30,18,1,BRONZE)]):
        bottom = [40,40.6,41.15,42.91,43.29,44.49][i]
        block(0,0,bottom,w,d,h,c,cut=1)
    for x in range(-14,15,2):
        block(x,-10,41.35,1.4,.36,1.37,JADE)
        block(x,-10.2,41.63,.69,.14,.79,SUN)
    for side in (-1,1):
        for j in range(3):
            x = side*(10+j*2.25)
            block(x,0,45.49,2.25,6,5-j*1.55,SUN,taper=.34)
        pennant(side*13,-11.25,43.6,13.7,3)
        pennant(side*8,-11.25,43.6,8,2.35)
        block(side*6,0,45.48,3.5,4.1,7,MAZE,taper=.5)


def crown():
    def ray(angle, rad, width=0):
        return (rad*math.cos(angle)-width*math.sin(angle),
                55+rad*math.sin(angle)+width*math.cos(angle))
    def disc(radius,y,depth,color):
        front([ray(i*math.tau/48,radius) for i in range(48)],y,depth,color)
    for i in range(32):
        a = i*math.tau/32
        r = [13,9.35,11,9.35][i%4]
        front([ray(a,7,-.69),ray(a,9,-.64),ray(a,r),
               ray(a,9,.64),ray(a,7,.69)],.47,1.28,SUN if i%2==0 else JADE)
        if i%2==0:
            front([ray(a,8,-.39),ray(a,r-.4),ray(a,8,.39)],-.82,.22,GLINT)
    disc(8.35,1.21,2.44,BRONZE)
    disc(8.1,-1.23,.33,GLINT)
    disc(7.55,-1.56,.26,MAZE)
    disc(5.76,-1.82,.36,SUN)
    disc(5.24,-2.18,.18,BRONZE)
    disc(4.97,-2.36,.22,GLINT)
    for i in range(24):
        a = i*math.tau/24
        front([ray(a,5.96,-.52),ray(a,7.28,-.64),ray(a,7.28,.64),
               ray(a,5.96,.52)],-1.82,.34,JADE if i%2 else SUN)
    for i in range(16):
        a = i*math.tau/16
        pts = [(x,-2.59,z) for x,z in [ray(a,4.91),ray(a+math.tau/16,4.91)]]
        mesh(pts+[(0,-4.35,55)],[(0,1,2)],SUN if i%4 else GLINT)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    terraces()
    stair()
    sanctuary()
    crown()
    geo = bpy.data.meshes.new("Temple of the First Sun")
    geo.from_pydata(vertices, [], faces)
    geo.update()
    assert not geo.validate()
    obj = bpy.data.objects.new("SunCourt",geo)
    bpy.context.collection.objects.link(obj)
    golds = {GLINT,SUN,BRONZE}
    for name, metal, roughness in [("Mineral",0,.86),("Hammered gold",.46,.34)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        pbr = mat.node_tree.nodes.get("Principled BSDF")
        pbr.inputs["Metallic"].default_value = metal
        pbr.inputs["Roughness"].default_value = roughness
        vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Tint"
        mat.node_tree.links.new(vc.outputs["Color"],pbr.inputs["Base Color"])
        geo.materials.append(mat)
    tint = geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,colors):
        poly.material_index = int(c in golds)
        rgb = [i/255 for i in bytes.fromhex(c)]
        for idx in poly.loop_indices:
            tint.data[idx].color_srgb = (*rgb,1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT),export_format="GLB",export_yup=True)
    print("EXPORTED",OUT,"meters",tuple(obj.dimensions),"triangles",len(geo.loop_triangles))


if __name__ == "__main__":
    build()
