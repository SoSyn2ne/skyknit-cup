"""Highland gardens. Blender 4.5 --background --python tools/blender/observatory.py"""
import sys
from pathlib import Path
from math import pi, tau, cos, sin
from random import Random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import (block, mesh, loft, vine, vertices, faces, colors,
                             SUN, GLINT, MAZE, JADE, BRONZE, ROOT)

R = Random(7881)
OCHRE, CORAL, NIGHT = "CB8641", "CA3927", "283643"
STONE = ["704D44","624B4C","825C49","805350","62444B","A06747"]


def tube(a, b, radius, color, end=None, n=6):
    axis = (Vector(b)-Vector(a)).normalized()
    u = axis.orthogonal().normalized()
    v = axis.cross(u)
    ring = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    loft([Vector(a)+p*radius for p in ring],
         [Vector(b)+p*(end or radius) for p in ring], color)


def cylinder(x,y,z,r,h,c,taper=0,n=24):
    tube((x,y,z),(x,y,z+h),r,c,r-taper,n)


def mountain(x,y,h,r):
    # Volcanic columns with offset, fractured ledges and sunlit strata.
    cylinder(x,y,-12,r*1.1,h+10,STONE[0],r*.23,17)
    for i in range(25):
        a = i*tau/25
        radius = R.uniform(.13,.24)*r
        bx,by = x+cos(a)*r*.82,y+sin(a)*r*.82
        top = h-R.uniform(5,39)
        escarpment(bx,by,79,radius,radius,top-79,int(x*10+i))
    for j in range(3):
        radius = r*(.92-j*.16)
        base = h-17+10*j
        cylinder(x,y,base,radius,12,OCHRE,2)
        cylinder(x,y,base+10,radius+.4,1,MAZE)
        cylinder(x,y,base+11,radius+1,1,SUN)
        cylinder(x,y,base+12,radius+1,.9,["799333","A1AD39","C19736"][j])
        for k in range(37):
            a = k*tau/37
            bx,by=x+cos(a)*radius,y+sin(a)*radius
            block(bx,by,base+1,3,3.2,13,"E4AC6E",cut=.5)
            block(bx,by,base+13,3.6,3.6,1,SUN)
            if k%3==0:
                vine(bx,by,base+13,R.uniform(5,16))


def observatory(x,y,h,scale):
    start = len(vertices)
    for z,r,d,c in [(0,46,6,OCHRE),(6,44,2,MAZE),(8,45,2,GLINT),(10,34,20,NIGHT),
                     (30,44,3,SUN),(33,45,2,JADE),(35,46,2,GLINT),(37,43,4,MAZE)]:
        cylinder(0,0,z,r,d,c,0,32)
    for i in range(32):
        a=i*tau/32
        bx,by=cos(a)*40,sin(a)*40
        cylinder(bx,by,10,2,20,"F1C885",.4,8)
        for z in (10,27,40):
            cylinder(bx,by,z,2.4,3,SUN,.1,8)
    # Two armillary circles with a tilted orbital plane and a needle gnomon.
    for k in range(2):
        def orbit(a):
            return (sin(a)*26*(1-.76*k),sin(a)*k*27,64+cos(a)*27)
        for i in range(48):
            a=i*tau/48
            tube(orbit(a),orbit(a+tau/48),1.45,SUN if k else GLINT)
            if i%2==0:
                tube(orbit(a),Vector(orbit(a)).lerp(Vector((0,0,64)),-.19),.64,GLINT)
    tube((-25,0,41),(53,0,104),5,GLINT,.23,12)
    tube((0,-2,64),(0,2,64),9,SUN,9,24)
    for i in range(start,len(vertices)):
        u,v,w=vertices[i]
        vertices[i]=(x+scale*(u*.78+v*.626),y+scale*(v*.78-u*.626),h+scale*w)


def bridge():
    # Deck sags between the two mountain gardens. The racing line crosses above it.
    def deck(y):
        return 215+23*((y-1290)/132)**2
    for i in range(66):
        y=1160+i*4
        block(265,y,deck(y),23,4.16,2,"92592E",slope=(deck(y+2)-deck(y-2))/4)
    for side in (-1,1):
        x=265+side*10
        for j in range(44):
            y=1158+j*6
            def rope(t):
                return x,t,deck(t)+6+19*((t-1290)/132)**2
            tube(rope(y),rope(y+6),.8,SUN)
            tube((x,y,deck(y)),rope(y),.4,BRONZE)
            tube((x,y,deck(y)),(x,y+6,deck(y+6)),1.3,OCHRE)
        for y in (1158,1422):
            block(x,y,209,10,9,60,MAZE,taper=3)
            block(x,y,265,6,6,14,GLINT,taper=2.8)
        # Paired gold feather vanes read edge-on as the rider passes through.
        y=1290+side*46
        block(265,y,deck(y),27,18,23,NIGHT,taper=3,cut=2)
        for dz,c in [(9,JADE),(19,GLINT),(22,MAZE)]:
            block(265,y,deck(y)+dz,25,19,2.4,c,cut=2)
        def panel(points,x,color):
            loft([(x,y+side*u,241+v) for u,v in points],
                 [(530-x,y+side*u,241+v) for u,v in points], color)
        panel([(-7,-1),(9,-1),(17,31),(-19,60),(-6,32)],261,NIGHT)
        for j in range(9):
            a=j/9
            u=9-27*a*a
            v=9+46*a
            panel([(-6,1+24*a),(u+2,v-6),(u,v),(-6,4+24*a)],259.8,JADE if j%2 else SUN)
            tube((259,y-side*6,243+24*a),(259,y+side*u,241+v),.55,GLINT,.16)
        for x in (258,272):
            for r,c in [(7.,BRONZE),(5.8,SUN),(4.4,MAZE),(2.4,GLINT)]:
                tube((x-r*.17,y,253),(x+r*.17,y,253),r,c,n=12)
                x += -1 if x < 265 else 1
        block(265,y-9*side,242,13,3,16,MAZE)
        for x in (254,276):
            block(x,y,199,1,10,20,CORAL)
            block(x,y,201,1.1,10.3,1,SUN)


def escarpment(x, y, z, rx, ry, height, seed, green=True):
    # A continuous eroded face with offset bedding planes and a broken outer lip.
    rng = Random(seed)
    n = 12
    outline = []
    for i in range(n):
        a = (i + rng.uniform(-.23, .23))*tau/n
        f = rng.uniform(.85, 1.11)
        outline.append((cos(a)*rx*f, sin(a)*ry*f))
    levels = max(2, round(height / 15))
    rings = []
    for j in range(levels+1):
        t = j/levels
        top = j == levels
        depth = t*height
        offset = .065*sin(t*9+seed)
        r = 1.08 - .20*t + .08*cos(j*2+seed)
        ring = []
        for k,(u,v) in enumerate(outline):
            s = r+rng.uniform(-.09,.09)
            dz = 0 if top else min(height/levels*.23,4)*sin(t*6+k*.53+seed)
            ring.append((x+u*s+rx*offset,y+v*s,z+depth+dz))
        if j:
            rings.append([(x+(a-x)*.94,y+(b-y)*.94,c-min(1.6,height/levels*.2)) for a,b,c in ring])
        rings.append(ring)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        palette = ["53423E","5D4840","684C3E"] if j%2 else STONE
        for k in range(n):
            color = rng.choice(palette)
            mesh([a[k-1],a[k],b[k],b[k-1]],[(0,1,2),(0,2,3)],color)
    if green:
        turf = [(x+(a-x)*1.02,y+(b-y)*1.02,c+.9) for a,b,c in rings[-1]]
        loft(rings[-1],turf,rng.choice(["54703B","627638","718D37"]))
        for a,b,c in turf[::3]:
            if rng.random() < .64:
                vine(a,b,c,min(height*.5,rng.uniform(5,23)))
    else:
        mesh(rings[-1],[tuple(range(n))],STONE[2])


def sun_idol(x,y,z,scale):
    # A carved sun facing the bend. Local axes are across, away and up.
    start = len(vertices)
    for r,depth,tint in [(26,0,MAZE),(24,-1,BRONZE),(22,-2,SUN),(20,-3,NIGHT),(16,-4,JADE)]:
        tube((0,depth,0),(0,depth+6,0),r,tint,n=48)
    for i in range(32):
        a = i*tau/32
        u,v = sin(a),cos(a)
        reach = [39,29,34,29][i%4]
        def ray(r,w,d):
            return (r*u+w*v,d,r*v-w*u)
        outline = [(23,-2.1),(reach-3,-1.8),(reach,0),(reach-3,1.8),(23,2.1)]
        loft([ray(r,w,-1.2) for r,w in outline],[ray(r,w,2.) for r,w in outline],SUN if i%2 else OCHRE)
        tube(ray(18,0,-3.6),ray(18,0,-2.5),1.27,GLINT if i%2 else CORAL,n=4)
        if i%2 == 0:
            tube(ray(25,0,-1.5),ray(reach-3,0,-1.5),.68,JADE,.13)
    block(0,-4,-11,24,5,23,"D48337",cut=2)
    block(0,-6,-9,20,4,20,SUN,cut=1)
    for s in (-1,1):
        block(6*s,-8,0,7,2,4,NIGHT,cut=.45)
        block(6*s,-9,1,4.5,1,1.2,JADE)
        tube((s*1,-10,3.4),(s*10,-10,6),1.45,MAZE,1.9)
        tube((s*12,-8,-4),(s*12,-2,-4),3.7,BRONZE,n=12)
        tube((s*12,-8.6,-4),(s*12,-7,-4),2.4,GLINT,n=12)
        block(12*s,-6,-18,2.5,2,11,JADE)
        block(12*s,-6,-18,2.9,2.3,2.4,SUN)
    block(0,-9,-3,5,5,8,"E19237",taper=1.6,cut=.5)
    block(0,-8,-7,10,2,2.4,MAZE)
    block(0,-7,9,26,4,3,GLINT)
    for i in range(-3,4):
        block(i*3.3,-6,12,3,3,8-abs(i)*1.7,JADE if i%2 else SUN,taper=.55)
    for i in range(start,len(vertices)):
        a,b,c = vertices[i]
        vertices[i] = (x+scale*(-a*.45+b*.893),y+scale*(-a*.893-b*.45),z+c*scale)


def cliff():
    for j,(y,h,w) in enumerate([(912,176,53),(1040,225,81),(1168,201,36)]):
        # The ledge at x=648 is shared with the moving Godot waterfalls.
        block(773,y,-8,245,132,h+8,STONE[2])
        block(771,y,h-3,244,132,4,"57753B")
        block(693,y,h+1,90,w+.6,.52,"31868C")
        for side in (-1,1):
            bank = y+side*(w*.5+7)
            for k in range(6):
                xx = 653+k*16
                yy = bank+side*(1+sin(k*1.3)*3)
                crest = h+R.uniform(2,6)
                escarpment(xx,yy,h-17,13,9,crest-h+17,j*100+side*22+k)
            for k in range(5):
                yy = bank + side*(6+R.uniform(-4,11))
                xx = 651+R.uniform(-1,6)
                top = h * (.24+.166*k)
                escarpment(xx,yy,-6,13+R.random()*6,12+R.random()*9,top+6,j*40+side*9+k)
            # The stepped headrace delivers water under a line of sun pillars.
            block(717,bank,h+2,32,10,8,MAZE,cut=2)
            for k in range(3):
                bx = 705+k*12
                block(bx,bank,h+9,7,8,15,"DCA25C",taper=.9,cut=.8)
                block(bx,bank,h+21,8,9,3,SUN,cut=.6)
                block(bx,bank,h+24,6,7,6,MAZE,taper=2)
            block(717,bank,h+10,34,11,2,SUN,cut=2)
        if j == 0:
            for k in range(9):
                escarpment(666+k*28,852,-8,24,26,h*R.uniform(.52,1.)+8,k+700)
        if j == 2:
            for k in range(7):
                escarpment(665+k*33,1228,-8,31,28,h*R.uniform(.78,1.12)+8,k+900)
        for k in range(8):
            yy = y+R.uniform(-55,55)
            escarpment(654,yy,-5,R.uniform(9,16),R.uniform(10,19),R.uniform(14,69),j*10+k)
    # The two headlands hide the joints between spillways.
    for idx,(y,h) in enumerate([(973,191),(1104,215)]):
        for k in range(4):
            escarpment(652+k*16,y,-10,20,20,h+R.uniform(2,23),122+idx*20+k)
        for k in range(4):
            bx = 665+k*21
            block(bx,y,h+10,25,31,6,"C88756",cut=3)
            block(bx,y,h+15,26,32,2,MAZE,cut=3)
            block(bx,y,h+17,26,33,1,SUN,cut=3)
        for k in (-1,1):
            cylinder(662,y+11*k,h+18,4,16,MAZE,1,8)
            cylinder(662,y+11*k,h+33,4,3,SUN,0,8)
            cylinder(662,y+11*k,h+36,3,9,"CF5532",2.8,8)
    sun_idol(638,1104,193,1.03)
    sun_idol(637,973,135,.62)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for x,y,h,r in [(-132,1195,199,85),(265,1115,222,101),(265,1465,222,104),
                    (472,1430,265,110),(88,1430,231,84),(459,1070,154,67)]:
        mountain(x,y,h,r)
    observatory(472,1430,281,1.26)
    observatory(-132,1195,215,.76)
    observatory(777,1040,226,.85)
    bridge()
    cliff()
    tree = BVHTree.FromPolygons(vertices,faces)
    path=[(0,1010,196),(0,1110,215),(100,1240,245),(280,1290,260),
          (470,1240,250),(590,1090,230),(580,900,105),(485,705,70)]
    for dx in range(-10,11,2):
        for dy in range(-10,11,2):
            for dz in (-8,0,8):
                points=[Vector((x+dx,y+dy,z+dz)) for x,y,z in path]
                for a,b in zip(points,points[1:]):
                    hit=tree.ray_cast(a,b-a,(b-a).length)[0]
                    assert hit is None,hit
    print("PASS highland corridor")
    geo=bpy.data.meshes.new("Meridian")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj=bpy.data.objects.new("Highlands",geo)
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
    bpy.ops.export_scene.gltf(filepath=str(ROOT/"godot/art/observatory.glb"),export_format="GLB",export_yup=True)
    print("OBSERVATORY",len(geo.loop_triangles))


build()
