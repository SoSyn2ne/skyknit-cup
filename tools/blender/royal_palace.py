"""Build El Dorado's stepped royal court. Blender 4.5 -b -P tools/blender/royal_palace.py."""
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import (block, front, mesh, vertices, faces, colors, vine, loft,
                             SUN, BRONZE, GLINT, MAZE, JADE, STONE, ROOT)
from royal_sun import sun_mask

IVORY, BISCUIT, CLIFF, DARK = "FFDF9C", "DDA464", "AA5A29", "132734"
VERMILION, WINE, MINT = "C93321", "781931", "39C0B1"
OUT = ROOT / "godot/art/royal_palace.glb"


def diamond(x,y,z,r,c):
    front([(x-r,z),(x,z-r),(x+r,z),(x,z+r)],y,.42,c)


def banner(x,y,z,w,h):
    # Fold the cloth around its pole so that light picks up the vertical pleats.
    block(x,y,z,w+1.7,1.4,1.2,GLINT)
    def pos(u,v,dy=0):
        fall = h - abs(u-.5)*w*.75
        fold = math.cos(4*math.pi*u)*w*.06
        return (x+(u-.5)*w,y+fold-v*1.2+dy,z-v*fall)
    for j in range(10):
        a,b = j/10,(j+1)/10
        for start,end,c in [(0.,1.,VERMILION if j%5<3 else WINE),(.06,.102,SUN),(.85,.90,SUN)]:
            v = -.25 if start else 0
            mesh([pos(a,start,v),pos(a,end,v),pos(b,end,v),pos(b,start,v)],[(0,1,2,3)],c)
    diamond(x,y-w*.103-1,z-.53*h,w*.41,SUN)
    diamond(x,y-w*.103-1.5,z-.53*h,w*.23,WINE)


def cornice(x, y, z, w, d, h):
    for dz, size, spread, c in [(0,.15,0,DARK),(.15,.18,1.2,SUN),(.33,.39,1,MAZE),
                                (.72,.17,2.3,SUN),(.89,.11,2.6,GLINT)]:
        block(x,y,z+h*dz,w+spread,d+spread,h*size,c,cut=1.8)
    count = max(3,int(w/(h*.87)))
    for i in range(count):
        u = x+(i+.5-count*.5)*((w-5)/count)
        diamond(u,y-d*.5-.54,z+h*.525,h*.19,GLINT if i%2 else MINT)


def colonnade(x,y,z,w,d,h,n):
    # Deep open shade behind freestanding paired square columns.
    block(x,y+4,z,w-3,d-9,h,DARK,cut=1)
    for i in range(n+1):
        col = x+w*(i/n-.5)*.94
        t = w/n*.39
        for f,thickness,height,c in [(0,1.34,.09,BRONZE),(.09,1.24,.08,GLINT),
                    (.17,.93,.65,IVORY),(.82,1.05,.09,JADE),(.91,1.31,.09,SUN)]:
            block(col,y-d*.5+1,z+h*f,t*thickness,t*thickness,h*height,c,cut=.5)
        block(col,y-d*.5+.9-t*.47,z+h*.21,t*.41,.54,h*.57,SUN)
        if i<n:
            block(col+w*.47/n,y-d*.5+8,z+h*.11,w/n*.49,2,h*.61,MAZE)
    cornice(x,y,z+h,w+1,d+2,min(8,h*.32))


def stairs(y,z,run,rise,w):
    n = 23
    for i in range(n):
        block(0,y+run*(i+.5)/n,z,w,run/n+.03,rise*(i+1)/n,IVORY if i%4 else STONE[3])
    for s in [-1,1]:
        for dx,ww,hh,c in [(1,4,2.2,BRONZE),(1,4.3,2.9,SUN),(-1,1.,3.,GLINT)]:
            block(s*(w*.5+dx),y+run*.5,z+rise*.5,ww,run,hh,c,slope=rise/run)
        for dx,width,c in [(8.6,.85,SUN),(7.3,.32,GLINT),(9.44,.33,BRONZE)]:
            block(s*dx,y+run*.5,z+rise*.5+.49,width,run,.61,c,slope=rise/run)
    block(0,y+run*.5,z+rise*.5+.31,16.5,run,.67,VERMILION,slope=rise/run)


def terraces():
    block(0,-75,-9,668,500,21,CLIFF,cut=42)
    cornice(0,-75,6,668,500,6)
    # Processional stairs lead up through seven landscaped courts.
    for level in range(7):
        z = 12+21*level
        y = -323+34*level
        w = 621-55*level
        d = 130-y
        # Leave a notch for the steps; an unbroken block would hide the entire flight.
        block(0,y+(d+34)*.5,z,w,d-34,21,BISCUIT,cut=6)
        wide = 39+level*1.8
        stairs(y,z,34,21,wide)
        for s in [-1,1]:
            half = (w-wide)/2
            x = s*(wide+half)*.5
            block(x,y+20,z,half,36,15,STONE[3],taper=2.6,cut=3)
            cornice(x,y+20,z+15,half,35,6)
            for j in range(0,int(half-7),15):
                xx = s*(j+wide*.5+6)
                block(xx,y+3,z,7.4,7.5,15,IVORY,cut=.65,taper=1.1)
                block(xx,y-.5,z+3,4,1.25,10,MAZE)
                diamond(xx,y-1.2,z+8,1.92,SUN)
                block(xx,y+2,z+14,8.6,8,2.1,SUN,cut=.8)
                if (level+j)%4 == 1:
                    vine(xx,y-1,z+16,6.2)
            block(s*(wide*.5+6),y+3,z+16,9.2,9.,6,MAZE,cut=.75)
            block(s*(wide*.5+6),y+3,z+22,9.4,9.1,2.,GLINT,cut=.81)


def pinnacle(x,y,z,w,h):
    # Fluted taper with a split gold finial, visible across the lake.
    for i in range(4):
        side = w*(1.-i*.151)
        block(x,y,z+h*i*.18,side,side,h*.18,SUN if i%2 else BRONZE,cut=side*.17,taper=side*.082)
        block(x,y,z+h*(i*.18+.14),side,side,h*.044,GLINT,cut=side*.19)
    block(x,y,z+h*.72,w*.38,w*.38,h*.28,SUN,taper=w*.18)
    for s in [-1,1]:
        xx = x+s*w*.45
        block(xx,y,z,w*.17,w*.21,h*.59,MAZE,taper=w*.062)
        block(xx,y,z+h*.59,w*.092,w*.13,h*.12,GLINT,taper=w*.04)


def feather_column(x,y):
    # Carved drum with fluted sun rays and a flared lotus capital.
    def pos(angle,r,z):
        return (x+math.cos(angle)*r,y+math.sin(angle)*r,z)
    def ring(r,z):
        return [pos(i*math.tau/24,r,z) for i in range(24)]
    profile = [(173,7,BRONZE),(175,7,SUN),(176,6,MAZE),(178,6,GLINT),
               (179,5.4,JADE),(182,5.4,SUN),(183,5,BRONZE),(209,4.7,GLINT),
               (210,5,MAZE),(213,5,SUN),(217,7,JADE),(219,7,SUN),(222,7,GLINT)]
    for (z,r,c),(h,t,_) in zip(profile,profile[1:]):
        loft(ring(r,z),ring(t,h),c)
    for i in range(12):
        a = i*math.tau/12
        loft([pos(a+u,r,183) for u,r in [(-.14,4.9),(0,5.42),(.14,4.9)]],
             [pos(a+u,r,209) for u,r in [(-.14,4.6),(0,5.1),(.14,4.6)]],SUN)
        for h,dz,r in [(213,4,7),(178,4,5.4)]:
            mesh([pos(a-.24,r+.05,h+dz*.5),pos(a,r+.1,h),
                  pos(a+.24,r+.05,h+dz*.5),pos(a,r+.1,h+dz),
                  pos(a,r+.35,h+dz*.5)],[(j,(j+1)%4,4) for j in range(4)],GLINT)


def guardian(x,y,z):
    # Winged solar deity, seated with jade gorget, stepped headdress and mask.
    block(x,y,z,18,14,3,MAZE,cut=2)
    block(x,y,z+3,17,13,1.3,GLINT,cut=1)
    block(x,y,z+4,12,9,11,BRONZE,cut=1,taper=1)
    block(x,y,z+14,15,9,4,SUN,cut=1.4)
    block(x,y,z+18,11,9,9,SUN,cut=2)
    block(x,y-5,z+20,2,3,5,GLINT,taper=.6)
    block(x,y-4.6,z+19,4,.6,.68,WINE)
    block(x,y,z+26,14,11,2,JADE,cut=1)
    diamond(x,y-5.7,z+27,2.2,GLINT)
    diamond(x,y-5.2,z+14,4,SUN)
    diamond(x,y-5.7,z+14,2.7,MINT)
    for s in (-1,1):
        block(x+s*3,y-4.6,z+22,3.5,.6,1.74,DARK)
        block(x+s*2.6,y-5,z+22.3,1.25,.5,1,MINT)
        block(x+s*6,y-3,z+20,2,3,4,BRONZE,cut=.5)
        block(x+s*6,y-4,z+8,3,5,7,SUN,cut=.8)
        block(x+s*6,y-4,z+9,3.2,5.3,1.3,JADE,cut=.7)
        block(x+s*3,y-5,z+4,5,6,4,SUN,cut=.75)
        for i in range(4):
            block(x+s*(1+i*2.3),y,z+28,2,4,8-i*1.8,SUN,taper=.86)
            block(x+s*(7.5+i),y+2,z+12+3*i,2.1,3,5+i,GLINT,cut=.4)


def throne():
    x = 42
    for i in range(6):
        block(x,126+i,173+i,25-1.36*i,24-2*i,1,SUN if i%2 else BRONZE,cut=2)
    block(x,134,179,20,4,31,BRONZE,cut=1)
    block(x,131,179,17,3,30,VERMILION)
    for s in (-1,1):
        block(x+s*10,125,179,3,18,7,SUN,cut=.9)
        block(x+s*10,134,179,4,5,32,GLINT,cut=1)
        pinnacle(x+s*10,134,211,4,6)
    guardian(x,125,179)


def floor_sun(x,y):
    def point(a,r,z):
        return (x+r*math.cos(a),y+r*math.sin(a),z)
    for i in range(32):
        a,b = i*math.tau/32,(i+1)*math.tau/32
        for r,t,c in [(0,5,MINT),(5,7,GLINT),(7,13,MAZE),(13,14,SUN),(14,16,JADE)]:
            if r == 0:
                mesh([point(a,0,173.4),point(a,t,173.4),point(b,t,173.4)],[(0,1,2)],c)
            else:
                mesh([point(a,r,173.4),point(a,t,173.4),point(b,t,173.4),point(b,r,173.4)],
                     [(0,1,2,3)],c)
        mesh([point(a,7,173.45),point((a+b)/2,12 if i%2 else 15,173.45),
              point(b,7,173.45)],[(0,1,2)],GLINT)


def court_gardens():
    for i in range(7):
        y,z = -307+i*34,33+i*21
        for s in (-1,1):
            if i in (1,4,6):
                guardian(s*38,y,z)
                continue
            block(s*41,y,z,25,20,3,MAZE,cut=2)
            block(s*41,y,z+3,26,21,1,GLINT,cut=2)
            for k in range(5):
                x = s*(32+k*4.5)
                for j in range(11):
                    a = j*2.4+k
                    def leaf(r,h,da=0):
                        return (x+r*math.cos(a+da),y+r*math.sin(a+da),z+4+h)
                    mesh([leaf(0,0),leaf(4,6,-.44),leaf(6+j%4,5+j%6),
                          leaf(4,6,.44),leaf(4,7)],[(j,(j+1)%4,4) for j in range(4)],
                         ["267855","65A443","A7C749"][j%3])
                vine(x,y-10,z+4,7)
            banner(s*55,y-7,z+22,10,24)
            block(s*55,y-7,z,1,1,24,SUN)


def audience_hall():
    # Local +Y runs away from the lake. The portals are 54 m wide and 49 m high.
    # A notch in the lower platform exposes the last flight of stairs.
    block(0,48,159,222,226,14,CLIFF,cut=8)
    cornice(0,48,165,223,226,8)
    stairs(-85,159,20,14,53)
    for side in (-1,1):
        block(side*70,-75,159,80,20,14,BISCUIT,cut=2)
        block(side*70,-75,171,81,20,2,SUN,cut=2)
        block(side*78,44,173,30,224,49,DARK)
        for y in (-61,149):
            block(side*60,y,173,66,12,49,MAZE,cut=1)
            block(side*32,y,173,10,18,49,SUN,cut=1)
            for z in (180,193,206):
                diamond(side*32,y-9.1,z,4,JADE)
        for x in (46,61,76,90):
            block(side*x,-69,173,6,7,49,IVORY,cut=.6)
            block(side*x,-69,173,8,9,6,BRONZE,cut=.8)
            block(side*x,-69,216,8,9,6,SUN,cut=.8)
        for y in range(-32,140,34):
            feather_column(side*55,y)
            banner(side*48,y,218,8,27)
            # Sidewall relief of the sky serpent coiling around the sun.
            block(side*62,y-14,176,2.3,28,42,MAZE)
            for j in range(13):
                block(side*60.5,y-26+j*2,192+6*math.sin(j*.68),1.5,2,6,SUN)
                block(side*59.65,y-26+j*2,194+6*math.sin(j*.68),.5,1.6,2,MINT)
            for z in (180,210):
                block(side*60,y-14,z,2,30,2,GLINT)
        for x,w,c in [(46,2,SUN),(43,3,JADE),(40,1,BRONZE),(20,2,GLINT),(18,.5,SUN)]:
            block(side*x,44,173,w,218,.21,c)
    block(0,44,173,35,218,.17,WINE)
    for y in (-28,36,105):
        floor_sun(0,y)
    for y in (-49,-16,17,50,76,113,148):
        block(0,y,219,125,5,4,MAZE)
        block(0,y,218,125,6,1,GLINT)
        for x in range(-40,41,10):
            diamond(x,y-2.6,221,2,SUN)
    feather_column(9,-6)
    feather_column(-9,80)
    throne()
    cornice(0,-9,222,191,130,8)
    # The gaps between the rear roof spans admit daylight.
    for y in (73,110,147):
        block(0,y,222,186,28,7,BISCUIT,cut=2)
        block(0,y-12,222,188,4,7,SUN)


def palace():
    terraces()
    court_gardens()
    for s in (-1,1):
        # Two lower flanking palaces with open balconies and raised crowns.
        for x,y,z,w,h in [(238,-124,75,76,43),(155,-92,117,84,52)]:
            x *= s
            block(x,y,z,w,78,h*.87,MAZE,cut=7,taper=4.6)
            cornice(x,y,z+h*.64,w,78,7.)
            colonnade(x,y,z+h*.64+7,w-5,72,h*.59,6)
            roof = z+h*1.23+15
            block(x,y,roof-1,w-8,69,13,SUN,cut=5,taper=11)
            pinnacle(x,y,roof+12,29,h*.79)
            for side in (-1,1):
                banner(x+side*w*.33,y-43,roof-2,9,h*1.26)
                pinnacle(x+side*w*.40,y-29,roof,10,21)
        for j in range(3):
            xx = s*(73+44*j)
            yy = -228+34*j
            zz = 75+j*21
            colonnade(xx,yy,zz,39,29,14,4)
            block(xx,yy,zz+18,42,32,7,SUN,taper=6,cut=1)
            for side in (-1,1):
                banner(xx+side*14,yy-18,zz+15,5.8,21)
    audience_hall()
    for s in (-1,1):
        for j in range(3):
            x = s*(47+j*19)
            banner(x,-75,227,11,51+j*8)
        for j in range(4):
            x = s*(62+j*10)
            block(x,-5,230,15,64,26-j*5,SUN,taper=2.,cut=2)
        pinnacle(s*100,-37,158,27,111)
        block(s*103,-38,158,22,29,62,MAZE,cut=2,taper=3)
        banner(s*103,-55,220,14,66)
    block(0,-1,229,131,100,11,GLINT,taper=5,cut=6)
    block(0,-3,240,89,65,20,MAZE,taper=10,cut=5)
    sun_mask(0,-60,279)


def check_passage():
    # Probe the real mesh, including the stair landings, before writing the GLB.
    tree = BVHTree.FromPolygons(vertices, faces)
    path = [(8,28,-497),(0,48,-546),(0,183,-750),(0,196,-782),
            (-18,196,-842),(18,196,-928),(0,196,-1000),(0,215,-1110)]
    rays = 0
    for dx in range(-7,8):
        for dz in range(-5,6):
            points = [Vector((x+dx,-848-z,h+dz)) for x,h,z in path]
            for a,b in zip(points, points[1:]):
                hit = tree.ray_cast(a,b-a,(b-a).length)[0]
                assert hit is None, f"Blocked flight path at {hit}"
                rays += 1
    print("PALACE clearance rays passed:", rays)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    palace()
    check_passage()
    geo = bpy.data.meshes.new("El Dorado")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj = bpy.data.objects.new("RoyalPalace",geo)
    bpy.context.collection.objects.link(obj)
    for name,metal in [("Ivory terraces",0.),("Sun leaf",.54)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        shader = mat.node_tree.nodes.get("Principled BSDF")
        shader.inputs["Metallic"].default_value = metal
        shader.inputs["Roughness"].default_value = .34 if metal else .84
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
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True)
    print("PALACE",tuple(obj.dimensions),len(geo.loop_triangles))


if __name__ == "__main__":
    build()
