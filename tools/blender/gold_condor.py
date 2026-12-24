"""Build the river guardians. Blender 4.5 -b -P tools/blender/gold_condor.py"""
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import (ROOT, block, colors, faces, front, loft, mesh, vertices,
                            BRONZE, GLINT, JADE, MAZE, STONE, SUN)

OUT = ROOT / "godot/art/gold_condor.glb"
EMBER, OCHRE, LIME, TEAL, DARK = "693514", "E48A18", "FFE9AC", "4FE5CB", "102C34"


def pedestal():
    height = 0
    for w, d, h, taper, col in [
        (14, 13, 1.15, .38, STONE[0]), (13.6, 12.6, .32, 0, SUN),
        (12.4, 11.4, 1.3, .55, STONE[3]), (11.9, 10.9, .44, 0, MAZE),
        (11.6, 10.6, .26, 0, GLINT), (10, 9, 5, .72, STONE[1]),
        (9.6, 8.6, .36, 0, BRONZE), (10, 9, .32, 0, GLINT),
        (9.6, 8.6, 1.42, 0, MAZE), (10.2, 9.2, .42, 0, SUN),
        (10.6, 9.6, .3, 0, GLINT), (9, 8, .84, .44, OCHRE),
    ]:
        block(0, 0, height, w, d, h, col, cut=.62, taper=taper)
        height += h
    for side in (-1, 1):
        for x in (-3.25, 3.25):
            block(x, 4*side, 3.46, 1.02, 1.46, 5, SUN, cut=.18)
            block(x, 4.72*side, 3.91, .52, .16, 4.16, BRONZE)
        for x in range(-3, 4):
            block(x*1.08, 4.31*side, 9.35, .83, .23, .91, JADE)
            block(x*1.08, 4.43*side, 9.56, .47, .1, .5, SUN)
            block(4.81*side, x*.99, 9.35, .23, .68, .91, GLINT)
        block(0, side*4.26, 3.46, 4.8, .6, 5, MAZE, cut=.18)
        for dx in (-1, 1):
            block(4.52*side, 2.55*dx, 3.46, 1.1, .84, 5, BRONZE)
            block(4.62*side, 2.55*dx, 3.89, 1.18, .48, 4.09, SUN)
        for size, y, col in [(2.14, 4.59, SUN), (1.64, 4.83, DARK),
                             (1.25, 5.01, JADE), (.63, 5.2, TEAL)]:
            front([(0, 6-size), (size, 6), (0, 6+size), (-size, 6)],
                  side*y+.16, .32, col)


def shield(points, depth, rise, palette):
    """Fold a convex XZ outline into hammered facets, mirrored on both sides."""
    if sum(a*d-b*c for (a,b),(c,d) in zip(points,points[1:]+points[:1])) < 0:
        points = points[::-1]
    n = len(points)
    front(points, depth+.32, .32, EMBER)
    center = sum((Vector((x, depth-rise, z)) for x,z in points), Vector())/n
    for i, (x,z) in enumerate(points):
        u,v = points[(i+1)%n]
        mesh([(x,depth,z), (u,depth,v), center], [(0,1,2)], palette[i%len(palette)])


def wing(side):
    # Individual primary feathers fan upward from a dark shoulder joint.
    def feather(points, y, ridge, palette):
        shield([(side*x,z) for x,z in points], y, ridge, palette)
    feather([(1,16),(1,22.5),(7,24.5),(13,21.8),(8,18.4),(3,16)],
            .55, .6, [EMBER, BRONZE])
    for i in range(9):
        x, z = 5.4 + 1.346*i, 14.3 + i*1.75
        ax, az = 1.6+i*.43, 17.6+i*.59
        dx, dz = x-ax, z-az
        normal = Vector((-dz,dx)).normalized()
        def at(t, width):
            return (ax+dx*t+normal.x*width,az+dz*t+normal.y*width)
        feather([at(0,-.52),at(.70,-.8),at(1,0),at(.79,.8),at(0,.61)],
                -.03, .72, [BRONZE, OCHRE, SUN, GLINT, OCHRE])
        feather([at(.1,-.49), at(.6,-.53), at(.73,0), at(.6,.54), at(.1,.49)],
                -.69, .35, [OCHRE, SUN, GLINT, SUN, BRONZE])
        feather([at(.7,-.16), at(.9,0), at(.7,.15)], -.47,.16,[LIME, SUN])
    feather([(1,18.2),(1.3,23.45),(5.8,25.45),(9,25.1),(10,24.25),
             (7.2,20.22),(2.4,17.6)], -1.05, .71, [BRONZE, OCHRE, SUN, GLINT])
    feather([(1.1,20.9),(1,22.92),(5.87,24.96),(8.71,24.76),(7.41,23.05),
             (4.4,21.68)], -1.68, .35, [MAZE, JADE])
    for i in range(4):
        x, z = 2.85+i*1.33, 22.22+i*.51
        feather([(x-.65,z),(x+.13,z-.38),(x+.72,z+.61),(x-.07,z+.95)],
                -2.04, .22, [OCHRE, SUN, GLINT, SUN])
    for i in range(5):
        x, z = 3.1+i*1.08, 16.6+i*.89
        feather([(x-1.91,z+3.45),(x-.85,z+3.89),(x+.34,z+1.21),
                 (x+.33,z),(x-.8,z+.63)], -1.29, .91, [BRONZE, OCHRE, GLINT, SUN])


def body():
    def ring(rx, ry, y, z):
        return [(rx*math.cos(a*math.tau/12), y+ry*math.sin(a*math.tau/12), z)
                for a in range(12)]
    layers = [(1.49,1.3,0,12.1), (2.55,2.27,0,16), (3.2,2.91,0,20.6),
              (2.85,2.75,0,22.4), (2.4,2.56,-.4,23.2),
              (2.1,2.27,-1.14,25.87), (1.41,1.73,-1.2,26.63)]
    for a,b,c in zip(layers,layers[1:],[BRONZE,OCHRE,SUN,LIME,SUN,GLINT]):
        loft(ring(*a),ring(*b),c)
    for side in (-1,1):
        wing(side)
        for j in range(3):
            x = (1.13+j*.64)*side
            block(x,-1.54,12.1,.56,2.68,.91,GLINT,taper=.14,cut=.12)
            block(x,-2.8,11.81,.42,.65,.82,BRONZE,taper=.1,cut=.1)
        for i in range(3):
            z = 13.+i*1.65
            shield([(0,z), (side*2.32,z+1.5), (side*2.4,z+2.75), (0,z+1.23)],
                   -2.12-i*.23,.69,[SUN,BRONZE,GLINT,OCHRE])
        # Angular orbital ridge, inset turquoise eye, obsidian iris.
        def mirror(points):
            return [(x*side,z) for x,z in points]
        shield(mirror([(.23,24.6),(2.2,25.67),(1.8,23.65),(.83,23.29)]),
               -3.42,.12,[DARK])
        shield(mirror([(.63,24.66),(1.94,25.24),(1.68,24.09),(1,23.91)]),
               -3.56,.08,[TEAL, JADE])
        shield(mirror([(.99,24.62),(1.55,24.86),(1.47,24.33),(1.21,24.19)]),
               -3.68,.07,[DARK])
        shield(mirror([(.12,24.6),(2.42,25.61),(2.91,26.7),(.35,25.89)]),
               -3.62,.41,[OCHRE,GLINT,LIME,SUN])
    for size, offset, col in [(2.94,3.04,BRONZE),(2.7,3.34,GLINT),(2.28,3.66,MAZE),
                              (1.87,3.97,SUN),(1.42,4.26,JADE)]:
        shield([(0,19.5-size),(size*.83,19.5),(0,19.5+size),(-size*.83,19.5)],
               -offset,.85 if col==JADE else .27,[col,TEAL if col==JADE else col])
    # A hooked, three-dimensional beak with a pronounced ridge.
    root = [(0,-3.33,25.2),(-1.04,-3.3,24.1),(-.68,-3.3,23.21),
            (0,-3.3,22.75),(.68,-3.3,23.21),(1.04,-3.3,24.1)]
    mid = [(0,-4.79,24.47),(-.71,-4.75,23.95),(-.64,-4.75,23.61),
           (0,-4.75,23.26),(.64,-4.75,23.61),(.71,-4.75,23.95)]
    loft(root,mid,OCHRE)
    for i,c in enumerate([GLINT,SUN,BRONZE,BRONZE,OCHRE,SUN]):
        mesh([mid[i],mid[(i+1)%6],(0,-5.41,22.21)],[(0,1,2)],c)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    pedestal()
    body()
    geo = bpy.data.meshes.new("Guardian")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    statue = bpy.data.objects.new("GoldenCondor",geo)
    bpy.context.collection.objects.link(statue)
    for name, metallic in [("Jade and limestone",0.), ("Sun gold",.45)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        pbr = mat.node_tree.nodes["Principled BSDF"]
        pbr.inputs["Metallic"].default_value = metallic
        pbr.inputs["Roughness"].default_value = .32 if metallic else .76
        vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vc.layer_name = "Tint"
        mat.node_tree.links.new(vc.outputs["Color"],pbr.inputs["Base Color"])
        geo.materials.append(mat)
    tint = geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for face, col in zip(geo.polygons,colors):
        face.material_index = int(col in (GLINT,SUN,OCHRE,BRONZE,LIME))
        val = tuple(x/255 for x in bytes.fromhex(col))
        for idx in face.loop_indices:
            tint.data[idx].color_srgb = (*val,1.)
    bpy.ops.export_scene.gltf(filepath=str(OUT),export_format='GLB',export_yup=True)
    print("CONDOR",tuple(statue.dimensions),len(geo.loop_triangles))


if __name__ == "__main__":
    build()
