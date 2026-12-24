"""Sun market, 48 m repeat. Blender 4.5 --background -P tools/blender/lake_quay.py."""
from math import cos, sin, tau
from pathlib import Path
from random import Random
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from eldorado_temple import block, loft, front, mesh, vertices, faces, colors, vine

OUT = Path(__file__).resolve().parents[2] / "godot/art/lake_quay.glb"
rng = Random(808)
GOLD, GILT, LIGHT, BRASS = "EDAB39", "FFCD50", "FFE294", "AE6020"
JADE, TEAL, SHADOW = "027570", "22B5A5", "063E46"
CLOTH, RUBY, TERRA = "CF2330", "8C182D", "EB5133"
STONE = ["FFE2B8", "F3CC97", "EDC59C", "FFE4C1", "F9D6A4"]
JOINT, WOOD = "916643", "723B25"


def pot(x, y, z, a, b, h, color, n=8):
    def ring(r, height):
        return [(x+r*cos(i*tau/n), y+r*sin(i*tau/n), height) for i in range(n)]
    loft(ring(a, z), ring(b, z+h), color)


def panel(xz, depth, color):
    mesh([(x, depth, z) for x,z in xz], [tuple(range(len(xz)))], color)


def promenade():
    block(0, 12.19, -4, 48, 23.62, 6.43, JOINT)
    # Staggered ashlar courses with dark water-staining at the tide line.
    for row in range(6):
        for col in range(25):
            x = -24 + col*2 - row%2
            a, b = max(-24,x), min(24,x+2)
            if b <= a:
                continue
            c = rng.choice(STONE if row>1 else ["748058","82734F","9E8E63"])
            y = rng.uniform(.45,.49) if row<5 else .40
            block((a+b)/2,y,-1.1+row*.6,b-a-.022,.8,.582,c,cut=.04)
    for row in range(5):
        for i in range(24):
            x, y = -23+2*i, 1.6+1.6*row
            mesh([(x-1,y-.8,2.5), (x+.98,y-.8,2.5), (x+.98,y+.79,2.5), (x-1,y+.79,2.5)],
                 [(0,1,2,3)],rng.choice(STONE))
    block(0, 16.4, 2.43, 48, 15.2, .07, STONE[1])
    for y in [1.4,5.8]:
        block(0,y,2.5,48,.21,.013,JADE)
        block(0,y+.17,2.5,48,.085,.013,GOLD)


def arcade():
    block(0,18.5,2.5,48,11,10.3,"BA865D")
    block(0,15.5,12.8,48,17,2.95,STONE[1])
    for i in range(7):
        x = i*8-24
        mid = x if i not in (0,6) else x*.9785
        w = 2.06 if i not in (0,6) else 1.03
        block(mid,8.5,2.5,w,2.82,6.5,JOINT)
        for k in range(8):
            block(mid,8.46,2.5+.8125*k,w,2.98,.796,rng.choice(STONE),cut=.047)
        for z,h,c in [(2.5,.45,STONE[1]),(2.95,.14,GOLD),(8.46,.43,STONE[0]),
                      (8.7,.18,GOLD),(8.88,.12,LIGHT)]:
            block(mid,8.38,z,w+.18 if i not in (0,6) else w,3.36,h,c)
        if i==6:
            break
        # Dark double doors and lintels deep inside the colonnade.
        u = x+4
        block(u,12.9,2.5,4.1,.38,6.45,WOOD)
        for j in [-1,1]:
            block(u+j*.9,12.62,2.5,1.72,.22,6,SHADOW)
            block(u+j*.32,12.49,4.75,.15,.14,.7,GILT)
        block(u,12.6,8.6,4.8,.8,.33,GOLD)
        # Make the spandrels solid, leaving a deep arched reveal.
        def point(t,r):
            return (u+r*cos(t),9+r*sin(t))
        for j in range(15):
            a,b = j*tau/30, (j+1)*tau/30
            xa,za = point(a,3.55)
            xb,zb = point(b,3.55)
            front([(xb,zb),(xa,za),(xa,12.8),(xb,12.8)],13,6,rng.choice(STONE))
            inner = 2.82 if j==7 else 2.97
            front([point(a+.003,inner),point(a+.003,3.57),
                   point(b-.003,3.57),point(b-.003,inner)],10.2,3.48,
                  GILT if j==7 else rng.choice(STONE))
        for sign in [-1,1]:
            block(u+sign*3.775,10,9,.45,6,3.8,STONE[2])


def frieze():
    for z,h,y,c in [(12.8,.24,6.52,GOLD),(13.04,1.05,6.57,SHADOW),
                    (14.09,.22,6.44,LIGHT),(14.31,1.22,6.33,BRASS),
                    (15.53,.28,6.1,GILT),(15.81,.19,6.02,LIGHT)]:
        block(0,(24+y)*.5,z,48,24-y,h,c)
    # Ceramic tesserae beneath a continuous stepped gold meander.
    for i in range(60):
        x = -23.6+.8*i
        for j in range(2):
            block(x,6.55,13.06+j*.51,.776,.10,.486,rng.choice([JADE,TEAL,"168C86"]))
        if i%3==1:
            panel([(x-.48,13.56),(x,13.11),(x+.48,13.56),(x,14)],6.48,GILT)
    for i in range(20):
        for dx,z,w,h in [(0,0,1.65,.21),(0,.21,.21,.82),(.21,.82,1.99,.21),
                         (1.99,0,.21,.82),(.68,.4,.99,.21),(1.45,.18,.22,.22)]:
            block(-24+i*2.4+.1+dx+w/2,6.22,14.4+z,w,.28,h,GOLD if i%2 else GILT)


def tapestry(x,top,length,width):
    y, z = 5.91, top-length
    block(x,y+.11,top,width+.52,.32,.20,BRASS)
    for i,c in enumerate([RUBY,CLOTH,"BC1C2B","DA3037",CLOTH,"BF1726",RUBY]):
        block(x+(i-3)*width/7,y,z,width/7,.08,length,c)
    for side in [-1,1]:
        block(x+side*(width*.5-.2),y-.07,z,.104,.055,length,GOLD)
        for j in range(11):
            u,v=x+side*(width*.5-.2),z+.34+j*(length-.5)/11
            panel([(u-.148,v),(u,v-.182),(u+.148,v),(u,v+.182)],y-.12,LIGHT)
    for v in [z+.28,z+.63,top-.36]:
        block(x,y-.09,v,width-.22,.05,.125,LIGHT)
    for i in range(15):
        h=rng.uniform(.38,.75)
        block(x+(i-7)*width/15,y,z-h,width/20,.07,h,CLOTH if i%2 else RUBY)
    center = z+length*.49
    def p(i,r):
        return x+width*r*cos(i*tau/16),center+width*r*sin(i*tau/16)
    for j in range(16):
        panel([p(j-.28,.212),p(j-.31,.36 if j%2 else .43),
               p(j+.31,.36 if j%2 else .43),p(j+.28,.212)],y-.08,GILT)
    for r,depth,c in [(.185,.06,LIGHT),(.145,.07,RUBY),(.089,.08,GOLD)]:
        panel([p(j,r) for j in range(16)],y-depth,c)


def stall(x,c):
    for s in [-1,1]:
        block(x+s*2.61,3.86,2.5,.13,.13,3.22,WOOD)
    block(x,3.86,5.58,5.72,.17,.19,WOOD)
    for i in range(9):
        a=x+(i-4)*.64
        tint = GILT if i in (1,7) else c
        block(a,5.4,6.12,.64,3.66,.086,tint,slope=.29)
        front([(a-.32,5.6),(a-.32,5.26),(a,5.10),(a+.32,5.26),(a+.32,5.6)],3.62,.1,tint)
    block(x,4.56,2.5,4.48,1.15,.86,WOOD)
    block(x,4.56,3.36,4.64,1.27,.13,"D99043")
    for j in range(5):
        u=x+(j-2)*.82
        pot(u,4.5,3.48,.27,.4,.31,"C68639")
        for i in range(4):
            pot(u+.14*(i%2*2-1),4.51+.13*(i//2*2-1),3.78,.15,.11,.25,
                [TERRA,"A8BE40","F9B220",CLOTH,"EE7621"][j],6)


def local(x,y):
    # Distinct silhouettes with woven ponchos and broad straw hats.
    h = rng.uniform(.87,1.12)
    skin = rng.choice(["9F582F","BB7647","7F4026"])
    def layer(z,a,b,r,c):
        pot(x,y,2.5+z*h,a*h,b*h,r*h,c)
    for sign in (-1,1):
        pot(x+.11*sign,y,2.5,.078,.093,h*.59,skin,5)
    layer(.31,.32,.21,.71,rng.choice([TEAL,SHADOW,JADE]))
    layer(.91,.42,.21,.55,rng.choice([CLOTH,TERRA,RUBY,"1B8589"]))
    layer(.957,.419,.39,.062,GOLD)
    layer(1.44,.16,.18,.31,skin)
    layer(1.69,.22,.18,.16,"281C22")
    if rng.random()>.38:
        layer(1.72,.34,.14,.175,"F1B960")


def market():
    promenade()
    arcade()
    frieze()
    tapestry(-8,15.95,8.45,3.69)
    tapestry(16,15.95,8.45,3.69)
    tapestry(4,12.66,4.8,2.73)
    for x, c in [(-20,TERRA),(-4,CLOTH),(12,RUBY),(20,TERRA)]:
        stall(x,c)
    for x in [-16,-8,0,8,16]:
        pot(x,4.7,2.5,.42,.66,1.07,"A95531")
        pot(x,4.7,3.57,.72,.74,.14,GOLD)
        vine(x,4.7,3.85,1.36)
        vine(x,7.08,16.03,1.43)
        for i in range(5):
            pot(x+rng.uniform(-.78,.78),6.85,16.22,.13,.24,rng.uniform(.23,.58),CLOTH,5)
    for x,y in [(-22,1.55),(-18,2),(-17,2.35),(-13,4),(-12,4),(-9,1.3),(-5,2.73),
                (-3,2.86),(1,2.1),(2.32,1.85),(5.7,4.4),(10,2),(14,5.81),(17,1.5),(22,2.38)]:
        local(x,y)


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    market()
    geo = bpy.data.meshes.new("Quay")
    geo.from_pydata(vertices,[],faces)
    geo.update()
    assert not geo.validate()
    obj=bpy.data.objects.new("Sun arcade",geo)
    bpy.context.collection.objects.link(obj)
    for name,metal,rough in [("Ivory stone and cloth",0,.8),("Hammered gold",.56,.33)]:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        bs=mat.node_tree.nodes["Principled BSDF"]
        bs.inputs["Metallic"].default_value=metal
        bs.inputs["Roughness"].default_value=rough
        node=mat.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name="Quay paint"
        mat.node_tree.links.new(node.outputs["Color"],bs.inputs["Base Color"])
        geo.materials.append(mat)
    tint=geo.color_attributes.new(name="Quay paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,colors):
        poly.material_index=int(c in (GOLD,GILT,LIGHT,BRASS))
        rgba=tuple(v/255 for v in bytes.fromhex(c))+(1.,)
        for i in poly.loop_indices:
            tint.data[i].color_srgb=rgba
    bounds=[(min(axis),max(axis)) for axis in zip(*vertices)]
    print("Quay bounds",bounds,"triangles",len(geo.loop_triangles),flush=True)
    assert bounds[:2]==[(-24,24),(0,24)] and bounds[2][0]==-4
    assert len(geo.loop_triangles)<35000
    bpy.ops.export_scene.gltf(filepath=str(OUT),export_format="GLB",export_yup=True)


if __name__=="__main__":
    export()
