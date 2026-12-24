"""Blender 4.5 -b --factory-startup -P tools/blender/reed_boat.py."""
from math import sin, cos, pi, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import ROOT, vertices, faces, colors, mesh, block, loft

OUT = ROOT / "godot/art/reed_boat.glb"
GOLD, STRAW, WOOD, TEAL = "FFC758", "FFDB89", "78402B", "106269"
RED, ORANGE, DARK = "E23C21", "FC6528", "9B2D23"


def line(a, b, r, color, r2=None, n=6):
    axis = (Vector(b) - Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    def ring(p, radius):
        return [Vector(p) + (u*cos(tau*i/n)+v*sin(tau*i/n))*radius for i in range(n)]
    loft(ring(a,r), ring(b,r if r2 is None else r2), color)


def hull():
    # Paired reed pontoons sweep up and taper towards the bow and stern.
    for side in [-1, 1]:
        for tier, (offset, height, radius) in enumerate([(0.64,.06,.68),(.98,.63,.29),(.96,.98,.145)]):
            last = None
            for j in range(25):
                t = j/12-1
                k = 1-.89*t**4
                x = 5*t
                z = height + (1.48+.35*t)*t**4 + .64*t**10
                ring = [(x,side*offset*k+radius*cos(i*tau/8)*k,
                         z+radius*sin(i*tau/8)*(.35+.65*k)) for i in range(8)]
                if last:
                    for i in range(8):
                        c = ["C47A2D","E49F42","FBD580"][tier] if i < 5 else "9A5425"
                        if j%4==1: c = TEAL if tier == 1 else WOOD
                        mesh([last[i-1],last[i],ring[i],ring[i-1]],[(0,1,2,3)],c)
                else:
                    mesh(ring,[tuple(reversed(range(8)))],STRAW)
                last = ring
            mesh(last,[tuple(range(8))],GOLD)
    block(0,0,.36,6.45,1.68,.18,WOOD)
    for x in [-2.6,-1.25,0,1.25,2.6]:
        block(x,0,.75,.4,2.12,.15,"B96D34")


def sail():
    line((1,0,.39),(1.23,0,9.75),.11,WOOD,.062,10)
    line((1.23,0,9.74),(1.23,0,10),.105,GOLD)
    line((-4.31,0,2.63),(1.72,0,2.16),.08,WOOD)
    for end in [(-4.84,0,2.15),(4.45,0,1.88)]:
        line(end,(1.22,0,9.5),.027,STRAW, n=4)
    for side in [-1,1]:
        line((1.8,side,1),(1.18,0,7.63),.021,STRAW,n=4)

    def cloth(t,h,depth=0):
        return (1+.2*h-5.04*t*(1-.985*h),
                -(.9*sin(t*pi)+.092*sin(4*t*pi))*(1-h)**.74-depth,
                2.25+7.11*h+.39*t*(1-h))

    us = [0,.022,.035,.058]+[i/16 for i in range(1,16)]+[.962,.975,1]
    hs = [0,.023,.047,.067]+[i/12 for i in range(1,13)]
    for i,(a,b) in enumerate(zip(us,us[1:])):
        for j,(g,h) in enumerate(zip(hs,hs[1:])):
            c = [RED, "ED4821", "F75425", RED][(i//3)%4]
            if i in (0,20) or j==0: c=DARK
            elif i in (1,19) or j==1: c=GOLD
            elif i in (2,18) or j==2: c=ORANGE
            mesh([cloth(a,g),cloth(a,h),cloth(b,h),cloth(b,g)],[(0,1,2,3)],c)
    # A sun appliqué inset into both sides of the billowing fabric.
    for side in (-1,1):
        def ray(i, radius):
            angle = i*tau/24
            h = .315+radius*sin(angle)/7.11
            t = (1.64+radius*cos(angle))/(5.04*(1-.985*h))
            return cloth(t,h,side*.04)
        for i in range(24):
            mesh([ray(i,.5),ray(i+1,.5),ray(i+1,.635),ray(i,.635)],[(0,1,2,3)],GOLD)
            if i%2==0:
                mesh([ray(i,.665),ray(i+1,1.14),ray(i+2,.665)],[(0,1,2)],STRAW)
            mesh([ray(i,0),ray(i,.41),ray(i+1,.41)],[(0,1,2)],GOLD)
    mesh([(1.22,0,9.87),(-.5,.17,9.54),(1.22,0,9.33)],[(0,1,2)],TEAL)


def passengers():
    for x,y,cloth in [(-2.56,.02,TEAL),(-1.28,-.49,DARK),(2.56,-.08,ORANGE)]:
        line((x,y,.86),(x,y,1.55),.38,cloth,.21,8)
        line((x,y,1.13),(x,y,1.22),.353,GOLD,.32,8)
        line((x,y,1.51),(x,y,1.88),.175,"9B5230",.195,8)
        line((x,y,1.84),(x,y,1.93),.36,STRAW,.23,10)
        line((x,y,1.92),(x,y,2.04),.19,"CF892A",.16,8)
        for side in (-1,1):
            line((x,y+side*.2,1.43),(x+.33,y+side*.34,1.12),.104,cloth,.075)


bpy.ops.wm.read_factory_settings(use_empty=True)
hull()
sail()
passengers()
geo = bpy.data.meshes.new("Reed ferry")
geo.from_pydata(vertices,[],faces)
geo.update()
assert not geo.validate()
boat = bpy.data.objects.new("Reed ferry",geo)
bpy.context.collection.objects.link(boat)
mat = bpy.data.materials.new("Woven totora")
mat.use_nodes = True
mat.use_backface_culling = False
paint = mat.node_tree.nodes.new("ShaderNodeVertexColor")
paint.layer_name = "Tint"
pbr = mat.node_tree.nodes["Principled BSDF"]
pbr.inputs["Roughness"].default_value = .78
mat.node_tree.links.new(paint.outputs["Color"],pbr.inputs["Base Color"])
geo.materials.append(mat)
tint = geo.color_attributes.new(name="Tint", type="BYTE_COLOR", domain="CORNER")
for face, color in zip(geo.polygons, colors):
    rgb = tuple(v/255 for v in bytes.fromhex(color))
    for index in face.loop_indices:
        tint.data[index].color_srgb = (*rgb,1.)
geo.calc_loop_triangles()
print("REED BOAT",len(geo.loop_triangles),"triangles",tuple(boat.dimensions))
assert len(geo.loop_triangles) < 5000
bpy.ops.export_scene.gltf(filepath=str(OUT),export_format="GLB",export_yup=True)
