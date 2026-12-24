"""River-facing El Dorado blocks. Blender 4.5 -b -P tools/blender/gold_quarters.py."""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eldorado_temple as temple
from eldorado_temple import block, mesh, pennant, SUN, GLINT, BRONZE, JADE, MAZE, ROSE

OUT = Path(__file__).resolve().parents[2] / "godot/art"
CHALK, OCHRE, DEEP, INK = "FFDE98", "D89B55", "A5622B", "1F3435"
GILT, APRICOT = "F49C18", "FFBF63"


def quay():
    # The central staircase is recessed into the quay. Sea level is -4.
    block(0, 3, -6, 44, 30, 5.68, DEEP)
    block(0, 3, -.32, 44, 30, .32, OCHRE)
    for sign in (-1, 1):
        x = sign * 14
        block(x, -15, -6, 16, 6, 5.75, DEEP)
        block(x, -15, -.25, 16, 6, .25, CHALK)
        block(x, -17.6, 0, 16, .65, .68, MAZE)
        block(x, -17.6, .68, 16, .77, .2, SUN)
        block(x, -17.6, -2, 16, .77, .44, SUN)
        for i in range(5):
            u = sign * (6.9 + i * 3.55)
            block(u, -17.25, -5.7, 1.36, 1.48, 7, OCHRE, taper=.22)
            block(u, -17.25, 1.3, 1.22, 1.25, .52, SUN, taper=.16)
        block(sign*21.45, 0, 0, .8, 34, .7, DEEP)
        block(sign*21.45, 0, .7, 1, 34, .22, GILT)
        block(sign*5.62, -15, -2.25, .76, 6, .75, SUN, slope=.75)
    for i in range(12):
        block(0, -17.75 + .5*i, -6, 12, .5, 1.875 + .375*i, CHALK if i%3 == 2 else OCHRE)
    block(0, 17.55, 0, 42, .8, .8, DEEP)
    for x in (-5, 5):
        block(x, -6, 0, .36, 12, .05, MAZE)
        block(x*.92, -6, 0, .16, 12, .05, GLINT)


def hall(x, y, z, w, d, h, bays):
    # Recessed colonnades, recessed dark side windows, jewel-frieze entablature.
    face = y - d/2
    block(x, y, z, w+.6, d+.6, .64, OCHRE, taper=.14)
    block(x, y, z+.64, w, d, h-1.24, CHALK, cut=.35)
    block(x, face-.02, z+.66, w-1, .08, h-1.76, INK)
    pitch = (w-1.58) / bays
    for i in range(bays+1):
        u = x-w/2+.79+pitch*i
        block(u, face-.34, z+.65, .85, .85, h-1.45, OCHRE)
        block(u, face-.84, z+.82, .43, .16, h-2.1, SUN)
        block(u, face-.31, z+h-1.34, 1.24, 1.24, .48, GILT)
    for sign in [-1, 1]:
        for i in range(max(2, int(d/3))):
            u = x+sign*w/2
            v = face + (i+.5)*d/max(2, int(d/3))
            block(u, v, z+1.5, .09, 1.32, h-3, INK)
            block(u, v, z+h-1.52, .45, 1.87, .31, SUN)
    block(x, y-.24, z+h-1, w+1.12, d+1.84, .8, MAZE)
    block(x, y-.24, z+h-.23, w+1.36, d+2.03, .23, GLINT)
    for i in range(bays*2+1):
        u = x - w/2 + w*i/(bays*2)
        v = face - 1.17
        t = z + h - .63
        mesh([(u-.44,v,t), (u,v,t-.29), (u+.44,v,t), (u,v,t+.29)], [(0,1,2,3)], JADE if i%2 else SUN)


def roof(x, y, z, w, d, rise):
    # Sloped plates edged with bright bands and a comb along the summit.
    taper = min(w,d)*.34
    for i in range(3):
        a = taper*i/3
        base = z+i*rise/3
        block(x,y,base,w-2*a,d-2*a,.18,GLINT,cut=.26)
        block(x,y,base+.18,w-2*a,d-2*a,rise/3-.18,[GILT,SUN,GILT][i],taper=taper/3,cut=.26)
    top = z+rise
    length = w-2*taper
    block(x,y,top,length+.27,d-2*taper+.27,.54,SUN)
    block(x,y,top+.54,length,.83,.62,BRONZE)
    for i in range(5):
        block(x+length*(i-2)/5,y,top+1.16,length*.19,.89,1.35-.32*abs(2-i),SUN,taper=.16)


def market():
    hall(-10, 9, 0, 19, 12, 6.6, 6)
    hall(-9, 9, 6.6, 12, 8, 5.7, 3)
    roof(-9, 9, 12.3, 14, 10, 4.2)
    hall(10.5, 9, 0, 16, 11, 5.6, 4)
    roof(10.5, 9, 5.6, 18, 13, 3.8)
    for sign in (-1,1):
        x = sign*14
        hall(x, -3, 0, 10, 7, 5.3, 3)
        roof(x, -3, 5.3, 12, 9, 2.7)
        for i in range(4):
            block(x-5.4+i*3.6,-12,0,.21,.21,3.3,DEEP)
        block(x,-12,2.76,11.6,.31,.21,SUN)
        for i in range(9):
            u = x+(i-4)*1.27
            c = [ROSE, "EA5830", APRICOT][i%3]
            block(u,-9.85,3.47,1.27,5.15,.13,c,slope=.24)
            block(u,-12.38,2.47,1.27,.1,.48,c)
        pennant(sign*4.7,1.73,5.65,4.8,1.88)
    # Stone-lined basin in the market.
    block(0,-3,0,6.7,5,.62,MAZE)
    block(0,-3,.62,6.45,4.8,.13,SUN)
    block(0,-3,.75,5.72,4,.04,JADE)
    block(0,-3,.79,2,1.9,1.83,GLINT,taper=.58)


def palace():
    block(0,6,0,39,21,2.7,OCHRE,taper=.75,cut=1)
    block(0,6,2.7,38.2,20.4,.4,SUN)
    for i in range(8):
        block(0,-8.25+i*.5,0,9,.55,(i+1)*.3875,CHALK)
    hall(0,6,3.1,20,16,7.1,6)
    hall(0,6,10.2,14,11,6.5,4)
    roof(0,6,16.7,16.7,13.4,5.7)
    for sign in (-1,1):
        x = sign*14.3
        hall(x,5,3.1,7.7,14,6.1,2)
        roof(x,5,9.2,9.2,16,3.5)
        hall(x,-9,0,9,7,6.0,3)
        roof(x,-9,6.0,10.7,9,2.8)
        pennant(sign*6, -.91,16.32,7,2.2)
        # Pair of turquoise obelisks with a flared golden cap.
        x = sign*7.4
        block(x,-10.5,0,3.1,3.1,1.9,DEEP,taper=.32)
        block(x,-10.5,1.9,2.51,2.51,8.7,MAZE,taper=.56)
        block(x,-10.5,10.6,2.05,2.05,.62,SUN)
        block(x,-10.5,11.22,1.72,1.72,2.53,GLINT,taper=.81)


def export(name, variant):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    temple.vertices.clear()
    temple.faces.clear()
    temple.colors.clear()
    quay()
    variant()
    geo = bpy.data.meshes.new(name)
    geo.from_pydata(temple.vertices, [], temple.faces)
    geo.update()
    assert not geo.validate()
    obj = bpy.data.objects.new(name,geo)
    bpy.context.collection.objects.link(obj)
    for label,metal,rough in [("Travertine",0,.83),("Gold leaf",.42,.32)]:
        mat = bpy.data.materials.new(label)
        mat.use_nodes = True
        pbr = mat.node_tree.nodes.get("Principled BSDF")
        pbr.inputs["Metallic"].default_value = metal
        pbr.inputs["Roughness"].default_value = rough
        vertex = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vertex.layer_name = "Tint"
        mat.node_tree.links.new(vertex.outputs["Color"],pbr.inputs["Base Color"])
        geo.materials.append(mat)
    tint = geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for polygon,hexcode in zip(geo.polygons,temple.colors):
        polygon.material_index = int(hexcode in {GLINT, SUN, GILT, BRONZE})
        rgb = [v/255 for v in bytes.fromhex(hexcode)]
        for idx in polygon.loop_indices:
            tint.data[idx].color_srgb = (*rgb,1)
    OUT.mkdir(parents=True,exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+".glb")),export_format="GLB",export_yup=True)
    print("EXPORTED",name,"meters",tuple(obj.dimensions),"triangles",len(geo.loop_triangles))


if __name__ == "__main__":
    export("quarter_a",market)
    export("quarter_b",palace)
