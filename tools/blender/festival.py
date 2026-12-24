"""Original El Dorado harbour stands and ceremonial finish pylons."""
import sys
from math import tau, cos, sin
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import (ROOT, block, loft, front, mesh, vertices, faces, colors,
                             SUN, GLINT, JADE, MAZE, BRONZE, ROSE)

CREAM, RED, WOOD, DARK = "FFDEA5", "9E1729", "98432A", "402C35"


def spar(a, b, r, paint):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    ring = [(u*cos(tau*i/7)+v*sin(tau*i/7))*r for i in range(7)]
    loft([Vector(a)+p for p in ring], [Vector(b)+p for p in ring], paint)


def sun(x, y, h, r):
    for i in range(16):
        a = tau*i/16
        tip = 1.49 if i % 2 else 1.8
        front([(x+r*cos(a-.16), h+r*sin(a-.16)),
               (x+r*tip*cos(a), h+r*tip*sin(a)),
               (x+r*cos(a+.16), h+r*sin(a+.16))],y,.4,GLINT if i%2 else SUN)
    for j,(scale,tint) in enumerate([(1.08,BRONZE),(1.,GLINT),(.83,RED),(.69,SUN),(.41,JADE)]):
        front([(x+r*scale*cos(tau*i/24),h+r*scale*sin(tau*i/24)) for i in range(24)],
              y-j*.17,.25,tint)


def pylon(s):
    x = s*34
    block(x,0,-2,15,15,6,DARK,cut=2,taper=1)
    block(x,0,4,14,14,1,SUN,cut=2)
    block(x,0,5,12,12,21,MAZE,cut=1,taper=2)
    for i in range(6):
        w = 12-i*.68
        block(x,0,5+i*3.5,w+.3,w+.3,.42,SUN,cut=1)
    for a in (-1,1):
        spar((x+a*5,-5.35,4),(x+a*3.5,-3.66,27),.52,GLINT)
        block(x+a*4,0,26,1,1,6,SUN,cut=.24,taper=.2)
    block(x,0,25,10,10,1.3,SUN,cut=1)
    block(x,0,26.3,8,8,4,JADE,cut=1,taper=2.6)
    front([(x-3,26),(x-3,11),(x,7),(x+3,11),(x+3,26)],-6.1,.22,RED)
    for a in (-1,1):
        block(x+a*2.78,-6.36,11,.26,.15,15,SUN)
    sun(x,-6.4,19,2.1)
    for i in range(7):
        anchor = x+s*(.85*i-1)
        top = 42-i*2.15
        tip = x+s*(7+i*1.94)
        shape = [(anchor,26.4),(tip,top),(tip+s*2.3,top+.6),(anchor+s*1.65,26.4)]
        front(shape,-1.2-i*.27,.65,GLINT if i%2 else SUN)
    sun(x,-3.7,31,2.75)
    for i in range(2):
        a = x+s*(1+4*i)
        h = 39+6*i
        spar((a,1,18),(a,1,h),.24,BRONZE)
        for j in range(12):
            def line(k):
                return (a+s*k, 1+sin(k*.78), h-.6-.06*k)
            p,q = line(j),line(j+1)
            def low(v,k):
                return (v[0],v[1],v[2]-3.8+k*.31)
            mesh([p,q,low(q,j+1),low(p,j)],[(0,1,2,3)],ROSE if i else JADE)


def stands(s):
    for i in range(4):
        x = s*(38+3*i)
        block(x,-40,-2,3.2,72,5+1.4*i,WOOD,cut=.14)
        block(x,-40,3+1.4*i,3.4,72,.35,CREAM)
    for j in range(8):
        z = 6+j*9.7
        for dx in [36.7,49]:
            block(s*dx,-z,0,.73,.73,5 if dx<40 else 15,BRONZE,cut=.1)
        if j == 7: break
        for k in range(6):
            d = z+k*1.62
            c = (RED if j%2 else JADE) if k%2 else CREAM
            mesh([(s*50,-d,15),(s*50,-d-1.62,15),(s*42,-d-1.62,12.5),
                  (s*42,-d,12.5),(s*42,-d-.81,11.45)],[(0,1,2,3),(3,2,4)],c)
        block(s*36.7,-z-4.85,4.4,.32,9.7,.29,SUN)
    block(s*36.8,-31,0,2.1,2.1,34,MAZE,cut=.33)
    block(s*36.8,-31,32,3.2,3.2,3,SUN,cut=.33,taper=1.1)


def bunting():
    def span(x):
        return (x,-31,26+6*(x/36.8)**2)
    for i in range(32):
        x = (i-16)*2.3
        a,b = span(x),span(x+2.3)
        spar(a,b,.105,BRONZE)
        c = (ROSE,CREAM,JADE,SUN)[i%4]
        mesh([a,b,(x+1.3,-30.4,a[2]-2.8)],[(0,1,2)],c)
    sun(0,-31.2,26,2.)


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for side in (-1,1):
        pylon(side)
        stands(side)
    bunting()
    tree = BVHTree.FromPolygons(vertices,faces)
    for dx in range(-25,26):
        for dz in range(-8,9):
            path = [Vector((x+dx,y,12+dz)) for x,y in [(36,-150),(0,-90),(0,0),(0,25)]]
            for a,b in zip(path,path[1:]):
                hit = tree.ray_cast(a,b-a,(b-a).length)[0]
                assert hit is None,hit
    print("CLEAR 2601 finish probes")
    geo = bpy.data.meshes.new("Harbour")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj = bpy.data.objects.new("Harbour",geo)
    bpy.context.collection.objects.link(obj)
    for name,metal in [("Textiles",0.),("Gold leaf",.54)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value = metal
        tint = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        tint.layer_name = "Tint"
        mat.node_tree.links.new(tint.outputs["Color"],shader.inputs["Base Color"])
        geo.materials.append(mat)
    paint = geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,colors):
        poly.material_index = int(c in (GLINT,SUN,BRONZE))
        val = tuple(t/255 for t in bytes.fromhex(c))+(1.,)
        for idx in poly.loop_indices:
            paint.data[idx].color_srgb = val
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"godot/art/festival.glb"),export_format="GLB",export_yup=True)
    print("FESTIVAL",len(geo.loop_triangles))


export()
