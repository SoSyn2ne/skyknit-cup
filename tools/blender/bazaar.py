"""Cacao exchange and ceremonial bridge. Blender 4.5 --background -P tools/blender/bazaar.py."""
import bpy,sys
from pathlib import Path
from math import pi,cos,sin
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parent))
from eldorado_temple import (vertices,faces,colors,block,loft,front,mesh,vine,pennant,
                             GLINT,SUN,JADE,MAZE,BRONZE,ROOT)
R = Random(1204)
LIME='EAB67B'
INK='183844'
WINE='BB3426'
HONEY='FF972E'
PLASTER=['D99157','F9CE89','DF7A48','EDB37D','D48D58']
WOOD='82442D'
CLOTH=[WINE,'167A80','D83F38','D97723','367484','AF324D']
# Quays: x, z, quarter turns; each occupies 44m frontage and 56m depth.
ROWS = ([(377,z,1) for z in range(-150,71,44)] +
        [(543,z,-1) for z in range(-150,71,44)] +
        [(x,111,0) for x in range(130,351,44)] +
        [(x,307,2) for x in range(109,374,44)] +
        [(401,263,2),(446,219,2),(490,175,2)])
def orient(start,x,z,t):
    c,s=round(cos(t*pi/2)),round(sin(t*pi/2))
    for j in range(start,len(vertices)):
        a,b,h=vertices[j]
        vertices[j]=(x+a*c-b*s,-z+a*s+b*c,h)

def awning(x,y,z,color):
    for i in range(7):
        u=x+i*1.8-5.4
        tint=color if i%2==0 else 'FFE08E'
        block(u,y,z,1.82,7,.28,tint,slope=.26)
        front([(u-.91,z-.86),(u,z-1.96),(u+.91,z-.86)],y-3.5,.19,tint)
    for side in [-1,1]:
        block(x+side*5.9,y-3.1,3,.38,.38,z-3.6,WOOD)
    block(x,y-1.8,3,12,2,1.55,WOOD)
    for i in range(5):
        block(x-4+i*2,y-1.8,4.55,1.8,1.7,.7,R.choice([HONEY,WINE,'95B841']),taper=.35)

def garland(a,b):
    # Strings hang over the stalls, well behind the flight corridor.
    def point(t):
        return Vector(a).lerp(Vector(b),t)-Vector((0,0,2.4*sin(t*pi)))
    for i in range(10):
        p,q=point(i/10),point((i+1)/10)
        tip=(p+q)*.5+Vector((.25,-.27,-1.65))
        mesh([p,q,tip],[(0,2,1) if b[0]>a[0] else (0,1,2)],(WINE,GLINT,JADE,HONEY)[i%4])


def roof(x,y,top,w,style):
    block(x,y,top,w+3,24,1,SUN,cut=1.5)
    block(x,y,top+1,w+2,23,1.8,MAZE)
    block(x,y,top+2.8,w+3,24,.55,GLINT)
    z=top+3.35
    if style==0:
        # Stepped, teal tile roof with gilded ridge.
        for i in range(3):
            block(x,y,z+2*i,w+2-5*i,24-5*i,2,'287679',taper=2.7)
        block(x,y,z+6,w-12,10,.8,SUN)
    elif style==1:
        # An open loggia makes sky visible through the top storey.
        for side in (-1,1):
            for u in (-.34,0,.34):
                block(x+u*w,y+side*6,z,2.2,2.2,6.8,LIME,taper=.45)
        block(x,y,z+6.8,w-1,17,1,SUN)
        block(x,y,z+7.8,w-1,17,4,'AB4B30',taper=4.8)
        block(x,y,z+11.8,w-10,8,.7,GLINT)
    elif style==2:
        # Asymmetrical watchtower and roof garden.
        u=x+.17*w
        block(u,y,z,14,16,9,MAZE,cut=1.6)
        block(u,y,z+9,16,18,1.2,SUN)
        block(u,y,z+10.2,15,17,6,BRONZE,taper=6)
        block(u,y,z+16.2,3,5,2,GLINT,taper=1.2)
        pennant(u,y-8.2,z+9,8,4)
    else:
        block(x,y,z,w,21,5,BRONZE,taper=6)
        block(x,y,z+5,w-11,10,.9,SUN)
    for side in (-1,1):
        u=x+side*(w*.5-1.4)
        if style in (0,3):
            pennant(u,y-11.6,top,11,2.4)
        else:
            for j in range(3):
                vine(u-side*j*1.6,y-12,z,R.uniform(3,7))


def tower(x,y,b,w,n):
    body=R.choice(PLASTER)
    style=R.randrange(4)
    top=b+9*n
    # Recess the dark gallery by two metres behind the masonry piers.
    block(x,y+1,b,w-2,19,n*9,body,cut=1.2)
    trim=R.choice([MAZE,'83422D','2E6069'])
    for side in (-1,1):
        block(x+side*(w*.5-1.4),y-9.5,b,2.8,3,n*9,LIME)
        for v in (-6,6):
            block(x+side*(w*.5-.9),y+v,b,1.5,1.5,n*9,body)
    for i in range(n):
        f=b+i*9
        block(x,y,f,w+1,22,.8,trim)
        block(x,y-8.5,f+.8,w-5,.3,6.5,INK)
        block(x,y-9.7,f+7.3,w-4,2.6,1.7,body)
        for side in (-1,1):
            # One deep side gallery per floor, visible on approach.
            block(x+side*(w*.5-1),y,f+1.6,.25,10,5,INK)
            block(x+side*(w*.5-.7),y,f+6.6,1.8,12,.7,SUN)
            block(x+side*(w*.5-.9),y,f+1.6,1,1,5,trim)
            u=x+side*w*.15
            block(u,y-9.6,f+.8,1.8,3,5.5,body,taper=.27)
            block(u,y-9.6,f+6.3,3.5,3.3,1,SUN)
        for u in (-.30,0,.30):
            xx=x+u*w
            block(xx,y-8.85,f+.8,.48,.5,6.5,trim)
            block(xx,y-11.1,f+7.3,w*.25,.9,.54,SUN)
            if not i:
                front([(xx-1.7,f+7.9),(xx,f+6.1),(xx+1.7,f+7.9),
                       (xx,f+8.9)],y-11.56,.22,JADE)
        if i%2:
            block(x,y-12,f,w-1,4.4,.68,LIME)
            block(x,y-14,f+2.3,w,.46,.45,SUN)
            for j in range(9):
                block(x+(j-4)*w/9,y-14,f+.5,.38,.38,1.8,MAZE)
            if i==1:
                for side in (-1,1):
                    vine(x+side*w*.32,y-14.1,f+2.45,4.2)
                    garland((x,y-14,f+2.55),(x+side*14,-16,10))
        else:
            block(x,y-10.6,f+.8,w-4,1.4,1.25,body)
            block(x,y-10.6,f+2.05,w-4,1.8,.4,LIME)
    roof(x,y,top,w,style)

def wharf():
    block(0,0,-3,44,56,5.5,'62504B',cut=2)
    block(0,0,2.5,44,56,.5,LIME)
    block(0,-28,1.65,43,.38,.84,MAZE)
    block(0,-28,2.38,43,.56,.18,SUN)
    for i in range(8):
        block(i*5.7-20,-28,-1,.75,.85,4.6,WOOD)
        block(i*5.7-20,-28,3.5,1,1,.4,SUN)
    tower(0,10,3,R.choice([28,32,36]),R.choice([2,3,4,5,6]))
    for side in (-1,1):
        awning(side*9,-14,10,R.choice(CLOTH))
        vine(side*18,-27.98,3,2.3)
    block(0,-4,3,38,7,1.2,MAZE)
    for j in range(5):
        block(0,-8-j*.58,3,13,.61,1.2-j*.22,LIME)

def span():
    # X is along the bridge, Y across its deck. Chamfered stepped soffit.
    for side in [-1,1]:
        for i in range(8):
            a=side*(29+i*2.9)
            h=27.9-i*i*.46
            block(a,0,h,3.05,17,34-h,LIME)
            block(a,0,h-.55,3.12,18,1.5,SUN)
            block(a,0,h+.95,3.12,17.5,1.3,JADE)
        block(side*63,0,-3,24,22,37,LIME,cut=2)
        block(side*63,0,-2,28,26,6,MAZE,cut=2)
        block(side*63,0,4,28,26,1.5,SUN,cut=2)
        for dz,color,depth in [(6,MAZE,1.3),(7.3,JADE,.7),(30,MAZE,2),(32,SUN,1)]:
            block(side*63,0,dz,26,24,depth,color,cut=2)
        for u in (-8,8):
            block(side*63+u,-11,8,3.5,3.5,22,BRONZE,taper=.7)
            block(side*63+u,-11,28,5,4,2,SUN)
        # Stacked inlay flanked by two tall corner buttresses.
        for radius,depth,color in [(7,11,MAZE),(5.7,11.65,SUN),(4.4,12.3,JADE),(2.2,12.95,GLINT)]:
            front([(side*63+radius*dx,19+1.5*radius*dz)
                   for dx,dz in [(-1,0),(0,-1),(1,0),(0,1)]],-depth,.7,color)
        for u in (-9,9):
            vine(side*63+u,-12,34,8)
        block(side*52,0,34,15,17,21,MAZE,taper=2.8,cut=1)
        block(side*52,0,55,14,16,2,SUN)
        block(side*52,0,57,12,14,12,BRONZE,taper=5)
        for x in [-5,5]:
            block(side*52+x,-8.45,34,1.6,1.5,21,SUN)
        pennant(side*52,-9,55,26,6)
        for j in range(6):
            u=side*(32+2.6*j)
            h=41+j*1.6
            block(u,0,37,2.6,2.5,h-37,SUN,taper=.68)
    block(0,0,28,55,17,6,LIME)
    block(0,0,27.5,55,18,.96,SUN)
    block(0,0,28.46,55,17.5,1.3,JADE)
    block(0,0,34,152,20,1,SUN)
    for j in range(-16,17):
        u=j*3.95
        front([(u-1.7,31.87),(u,30.1),(u+1.7,31.87),(u,33.58)],-8.56,.7,MAZE)
        front([(u-.95,31.87),(u,30.9),(u+.95,31.87),(u,32.8)],-9.27,.2,SUN)
        for side in [-1,1]:
            block(u,side*9,35,1.1,1.1,2.5,LIME)
    for side in [-1,1]:
        block(0,side*9,37.5,150,1.2,.6,BRONZE)
    for x in range(-24,25,8):
        vine(x,-9.6,35,3.)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    span()
    orient(0,252,208,1)
    for x,z,t in ROWS:
        start=len(vertices)
        wharf()
        orient(start,x,z,t)
    tree=BVHTree.FromPolygons(vertices,faces)
    knots=list(map(Vector,[(515,350,22),(440,180,16),(470,-40,17),(335,-190,15),
                           (165,-210,14),(36,-150,12),(0,-90,12)]))
    def handle(i):
        return ((knots[i]-knots[i-1]).normalized()+(knots[i+1]-knots[i]).normalized()).normalized()
    rays=0
    for i in range(1,5):
        a,b=knots[i:i+2]
        r=(b-a).length*.34
        c,d=a+handle(i)*r,b-handle(i+1)*r
        for k in range(60):
            t=k/60
            p=a*(1-t)**3+c*3*t*(1-t)**2+d*3*t*t*(1-t)+b*t**3
            for h in (-7,0,7):
                point=p+Vector((0,0,h))
                for j in range(16):
                    hit=tree.ray_cast(point,Vector((cos(j*pi/8),sin(j*pi/8),0)),26)[0]
                    assert hit is None,(point,hit)
                    rays+=1
    for y in range(-26,27):
        for h in (1,15,26,40,45):
            hit=tree.ray_cast(Vector((286,-208+y,h)),Vector((-1,0,0)),68)[0]
            assert hit is None,hit
            rays+=1
    print("BAZAAR PASS",rays,"clearance checks")
    geo=bpy.data.meshes.new("Cacao")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj=bpy.data.objects.new("Bazaar",geo)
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
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"godot/art/bazaar.glb"),export_format="GLB",export_yup=True)
    print("BAZAAR",len(geo.loop_triangles))


build()
