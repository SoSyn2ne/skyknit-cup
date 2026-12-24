"""The Drowned Twins, in flight coordinates (east, north, altitude). Blender 4.5."""
import sys
from pathlib import Path
from math import cos, sin, tau
from random import Random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import (ROOT, GLINT, SUN, BRONZE, JADE, MAZE, LEAVES,
                            vertices, colors, faces, block, loft, vine)

R = Random(2410)
STONE = ["66706A","797863","515555","A0815B","514F43","3B5049"]
BARK = ["493127","6B4130","573427","613523","4C3324"]
ASHLAR = ["AD7348","BB8553","D4A363","996944"]


def segment(a,b,r,s,c,n=7):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    rim = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([Vector(a)+d*r for d in rim],[Vector(b)+d*s for d in rim],c)


def banyan(x,y,h):
    segment((x,y,h),(x+3,y,h+38),9,5,BARK[0],12)
    for i in range(16):
        a = i*tau/16
        u,v = cos(a),sin(a)
        c = R.choice(BARK)
        d = R.uniform(25,42)
        path = [(x+3+3*u,y+3*v,h+33),(x+5*u,y+5*v,h+13),
                (x+16*u-5*v,y+16*v+5*u,h+6),(x+24*u,y+24*v,h+1),
                (x+d*u+4*v,y+d*v-4*u,h*.52),(x+(d+6)*u,y+(d+6)*v,-1)]
        sizes = [2.2,4.4,3.3,2.7,1.6,.43]
        for j,(a,b) in enumerate(zip(path,path[1:])):
            segment(a,Vector(a).lerp(Vector(b),1.09),sizes[j],sizes[j+1],c)
        if i%2:
            segment((x,y,h+23),(x+u*18,y+v*18,h+37),3,1.3,c)
            for j in range(5):
                vine(x+u*15+j-2,y+v*15,h+34,R.uniform(6,19))


def island(x,y,h,r):
    # Low, flooded drums of eroded rock spill out from behind the retaining walls.
    segment((x,y,-7),(x,y,h),r,r*.79,STONE[4],15)
    for i in range(29):
        a = tau*i/29
        u,v=x+r*.76*cos(a),y+r*.76*sin(a)
        t = R.uniform(1,h+.5)
        w = R.uniform(.13,.26)*r
        segment((u,v,-4),(u,v,t),w*1.3,w,R.choice(STONE))
        segment((u,v,t-.4),(u,v,t+1),w*1.06,w*.92,R.choice(LEAVES))
    segment((x,y,h-1),(x,y,h+.3),r*.83,r*.8,"64843F",15)
    for i in range(42):
        a = tau*i/42
        block(x+r*.82*cos(a), y+r*.82*sin(a), -2, R.uniform(5,14), R.uniform(5,13),
              R.uniform(3,7),R.choice(STONE),cut=1,taper=1.2)


def colonnade(x,y,z):
    for j in range(-2,3):
        u = x+j*13
        h = R.randint(2,6) if j<=0 else 8
        for i in range(h):
            block(u+.14*sin(i),y,z+i*4,8,9,3.95,R.choice(STONE),cut=1.2)
            if i%3==0:
                block(u,y,z+i*4,8.5,9.6,.86,MAZE)
                block(u,y,z+i*4+.78,8.6,9.8,.25,SUN)
        block(u,y,z+4*h,10,11,1.5,R.choice(LEAVES),cut=1)
        for i in range(5):
            vine(u+R.uniform(-4,4),y-5.5,z+4*h+1,R.uniform(3,13))
    block(x+19,y,z+33,26,13,5,STONE[3],cut=1)
    block(x+19,y,z+37,27,14,1.7,SUN,cut=.6)
    block(x+19,y,z+38,28,15,2.2,LEAVES[1],cut=.5)


def sun_stone(x,y,z,r):
    # A gilded, recessed calendar facing north towards the plunge.
    for depth,scale,color in [(0,1,BRONZE),(.8,.95,SUN),(1.5,.87,MAZE),
                              (2,.65,GLINT),(2.4,.57,"B64A27"),(3,.35,SUN)]:
        segment((x,y+depth-.1,z),(x,y+depth+.9,z),r*scale,r*scale*.98,color,24)
    for i in range(20):
        a = tau*i/20
        u,v = cos(a),sin(a)
        segment((x+r*.7*u,y+2.5,z+r*.7*v),(x+r*.85*u,y+2.5,z+r*.85*v),
                .49,.28,GLINT if i%2 else JADE,4)
    for sign in (-1,1):
        block(x+sign*r*.17,y+3.96,z,r*.19,.41,r*.1,MAZE)
    block(x,y+4,z-r*.21,r*.29,.42,r*.065,BRONZE)


def shrine(x,y,z,broken):
    # A stepped tower rising from one end of the roofless colonnade.
    for j in range(5):
        w,d = 28-j*2.6,23-j*2.1
        h = z+11*j
        block(x,y,h,w,d,10,R.choice(ASHLAR),cut=2,taper=1.8)
        for dz,inset,t,c in [(8,2,1,BRONZE),(9,1,2,MAZE),(10.6,0,.6,SUN)]:
            block(x,y,h+dz,w-inset,d-inset,t,c,cut=1.5)
        for side in (-1,1):
            block(x+side*(w*.5-4),y,h,3,d+1,9,STONE[3],taper=.8)
            block(x,y+side*(d*.5-.27),h,5,1.6,8,MAZE)
            for k in (-1,1):
                block(x+side*(w*.5-1),y+k*3,h+1,2,2.6,6,MAZE)
        if j>1:
            for k in range(3):
                vine(x+R.uniform(-w*.43,w*.43),y+d*.5+.36,h+11,R.uniform(6,14))
    for side in (-1,1):
        u = x+side*5
        height = 5 if broken and side==1 else 12
        block(u,y,z+55,4,11,height,ASHLAR[1],cut=.52)
        block(u,y,z+54+height,5,12,2,MAZE)
        block(u,y,z+56+height,5.5,13,.6,SUN)
    if not broken:
        for j,c in enumerate([ASHLAR[1],MAZE,SUN,ASHLAR[2]]):
            block(x,y,z+68+j*2,19-j*3,16-j*3,2,c,taper=.68)
        sun_stone(x,y+7,z+69,5.8)
    else:
        for j in range(4):
            block(x-6+j*.31,y,z+68+j*1.7,8-j,14-j,1.8,R.choice(ASHLAR),cut=.9)


def landing(x,y,h,r):
    # The processional stair faces the channel. Flooded retaining walls
    # and fallen piers interrupt the otherwise circular shoreline.
    side = 1 if x<450 else -1
    for j in range(3):
        floor = h*j/3
        width = r*(.31-j*.035)
        u = x+side*(r*(.93-j*.07)-width*.5)
        block(u,y,floor-1,width,r*1.12,h/3+1,R.choice(ASHLAR),cut=2)
        block(u,y,floor+h/3-.9,width+.6,r*1.12+.6,1,MAZE,cut=2)
        block(u,y,floor+h/3,width+1,r*1.12+1,.5,SUN,cut=2)
        for k in [-3,-2,2,3]:
            block(u+side*width*.5,y+k*.15*r,floor,3,4,h/3+.8,STONE[3],taper=.63)
    for j in range(16):
        block(x+side*r*(.98-.019*j),y,h*(j-1)/16,r*.046,15,h*.13,R.choice(ASHLAR))
    for k in [-2,-1,1,2]:
        u,v = x+side*(r-3.5),y+r*k*.33
        t = R.uniform(.21,.81)*h
        block(u,v,-3,6,6,t+3,R.choice(STONE),cut=.6)
        block(u,v,t,6.7,6.7,.8,BRONZE)
        block(u,v,t+.79,6.5,6.5,.6,R.choice(LEAVES))
        vine(u+side*3,v,t+1.4,t*.8)


def shortcut():
    block(470,500,-5,55,25,30,STONE[5],cut=3,taper=2)
    block(470,500,23,54,25,2.8,SUN,cut=1)
    for side in (-1,1):
        u = 470+side*19
        for j in range(6):
            block(u,500,25+j*4,14,19,4,R.choice(STONE),cut=1)
            for k in (-1,1):
                block(u,500+k*9.8,25+j*4,8,.9,4,MAZE)
                block(u,500+k*10.5,25+j*4,3,.6,4,GLINT,taper=.43)
        for h in (25,46.5):
            block(u,500,h,15,22,2.5,SUN,cut=.9)
    for h,w,c in [(49,54,SUN),(51,55,MAZE),(56,58,BRONZE),(57,57,GLINT),(58,55,LEAVES[1])]:
        block(470,500,h,w,24,5 if h==51 else 2,c,cut=1)
    for j in range(-12,13):
        block(470+j*2,500,51.3,1.57,24.6,4.4,JADE if j%2 else SUN,taper=.46)
        vine(470+j*2,488,60,R.uniform(2,8))
        if abs(j)>6:
            vine(470+j*2,512.5,60,R.uniform(2,11))
    for k in (-1,1):
        # Turquoise serpent eyes flanking the keystone.
        for side in (-1,1):
            for i in range(5):
                block(470+side*(3+3*i),500+k*13,57+i*1.4,3.6,3,10-1.1*i,MAZE,taper=1)
                block(470+side*(3+3*i),500+k*14.7,58+i*1.4,2,1.6,8-1.1*i,SUN,taper=.77)
            block(470+side*5,500+k*14,54,8,4,6,BRONZE,cut=.7)
            block(470+side*5,500+k*16,55,7,2,3.5,GLINT,cut=.62)
            block(470+side*5,500+k*17,55,2,1,3.5,MAZE)
        block(470,500+k*14,50,5,6,13,SUN,taper=1.25,cut=.7)
    # Frame the two spillways with masonry in the splash zone.
    for side in (-1,1):
        for j in range(6):
            x = 470+side*(5+4*j)
            block(x,500,1,3.9,25.5,21,R.choice(ASHLAR),taper=.42)
            block(x,500,4,2.2,26,14,MAZE)
            block(x,500,8,1.1,26.3,8,SUN)
        for j in range(4):
            x = 470+side*(12+4*j)
            block(x,500,56+j*1.4,4.1,29,7,MAZE,taper=.6)
            block(x,500,57+j*1.4,2.3,29.6,5,BRONZE,taper=.24)
            block(x,500,63+j*1.4,4.2,30,.65,SUN)
        for j in range(3):
            vine(470+side*(12+j*5),515,62+j*1.65,7+j*1.4)
    sun_stone(470,513,58.7,8.6)


def check():
    tree=BVHTree.FromPolygons(vertices,faces)
    nodes=[Vector(p) for p in [(580,900,105),(485,705,70),(410,500,38),
                                 (515,350,22),(440,180,16),(470,-40,17)]]
    course=[]
    for i in range(1,4):
        a,b=nodes[i:i+2]
        def tangent(j):
            return ((nodes[j]-nodes[j-1]).normalized()+(nodes[j+1]-nodes[j]).normalized()).normalized()
        m=(b-a).length*.34
        p,q=a+tangent(i)*m,b-tangent(i+1)*m
        for j in range(101):
            t=j/100
            course.append(a*(1-t)**3+p*(3*t*(1-t)**2)+q*(3*t*t*(1-t))+b*t**3)
    gap=min(tree.find_nearest(p)[3] for p in course)
    print("MAIN GAP",gap)
    assert gap > 27
    for x in range(-8,9):
        for z in range(-7,8):
            pts=[Vector((u+x,v,w+z)) for u,v,w in [(485,705,70),(470,500,38),(515,350,22)]]
            for a,b in zip(pts,pts[1:]):
                hit=tree.ray_cast(a,b-a,(b-a).length)[0]
                assert hit is None,hit
    print("SHORTCUT PASS 510")


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    banks = [(329,629,27,63),(612,618,11,77),(323,398,12,59),
             (626,357,19,70),(369,282,8,49),(569,229,6,38)]
    for x,y,h,r in banks:
        island(x,y,h,r)
        if r>50:
            colonnade(x-13,y+19,h)
            banyan(x,y,h)
    shortcut()
    for x,y,h,r in banks:
        landing(x,y,h,r)
        if x in (329,626):
            shrine(x-30,y,h,x==329)
    check()
    geo=bpy.data.meshes.new("Drowned Twins")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj=bpy.data.objects.new("Ruins",geo)
    bpy.context.collection.objects.link(obj)
    for name,metal in [("Ochre",0.),("Electrum",.54)]:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        shader=mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value=metal
        tint=mat.node_tree.nodes.new("ShaderNodeVertexColor")
        tint.layer_name="Tint"
        mat.node_tree.links.new(tint.outputs["Color"],shader.inputs["Base Color"])
        geo.materials.append(mat)
    paint=geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,colors):
        poly.material_index=int(c in (GLINT,SUN,BRONZE))
        val=tuple(t/255 for t in bytes.fromhex(c))+(1.,)
        for idx in poly.loop_indices:
            paint.data[idx].color_srgb=val
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"godot/art/ruins.glb"),export_format="GLB",export_yup=True)
    print("RUINS",len(geo.loop_triangles))


build()
