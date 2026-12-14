"""Ship two playable LODs of the windmill village. Run in Blender background mode."""

import gzip
import json
import math
import struct
import sys
import tempfile
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from cloud_canyon_carpentry import WOOD, block, timber
from cloud_canyon_rock import RockMesh, tone


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "assets/source/art-v2/cloud-canyon.blend"
DEST = ROOT / "public/assets/models/world"
DATUM = Vector((46, 85, 11.985275))


def wharf():
    mesh = RockMesh()
    top = 12.585275
    # Boards meet the south edge of the original freight deck at y=74.75.
    for i in range(19):
        block(mesh, 17.4, 69.02+i*.315, top-.22, 7.35, .302, .22, tone(WOOD,1.05+.09*math.sin(3*i)))
    for x in (14.2,17.35,20.55):
        timber(mesh,(x,68.79,top-.37),(x,75.05,top-.37),.27,.30)
        for y in (69.72,73.83):
            block(mesh,x,y,top-8.6,.36,.36,8.35,tone(WOOD,.84))
        timber(mesh,(x,69.84,top-3.48),(x,73.68,top-.46),.22,.22)
    # Light inset bands mark the centre of the launch without a floating UI sign.
    for x in (14.14,20.65):
        block(mesh,x,71.75,top+.006,.12,4.80,.022,(.53,.35,.16))
    obj = mesh.finish("Windmill village launch wharf")
    obj.location = -DATUM
    obj.data.color_attributes.active_color.name = "Color"


def add_eastbank():
    # Use the same sculpt as the film, including the stretch between the village
    # and waterfall. A polygonal crop surrounds the populated terraces and river.
    bpy.data.objects.remove(bpy.context.scene.objects["Village cut bank"],do_unlink=True)
    with bpy.data.libraries.load(str(SOURCE)) as (_, data):
        data.objects=["Continuous canyon valley","Eastbank falls"]
    obj,falls=data.objects
    for item in (obj,falls):
        bpy.context.scene.collection.objects.link(item)
        item.location -= DATUM
    obj.name="Village east bank"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    outline=((11,57),(31,49),(70,48),(84,57),(94,80),(96,118),(89,150),(72,163),
             (43,159),(22,144),(10,111),(5,86))
    for (x,y),(u,v) in zip(outline,outline[1:]+outline[:1]):
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                               plane_co=(x,y,0),plane_no=(v-y,x-u,0),clear_outer=True,dist=.0001)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                           plane_co=(0,0,-32),plane_no=(0,0,-1),clear_outer=True,dist=.0001)
    rim = [edge for edge in bm.edges if edge.is_boundary]
    colors = bm.loops.layers.color.active or bm.loops.layers.float_color.active
    for level,(spread,drop) in enumerate(((3.2,2.6),(6.8,9.8),(2.6,18.),(-3.,25.))):
        result = bmesh.ops.extrude_edge_only(bm,edges=rim)["geom"]
        for v in (element for element in result if isinstance(element,bmesh.types.BMVert)):
            dx,dy=v.co.x-50,v.co.y-102
            length=max(1.,math.hypot(dx,dy))
            angle=math.atan2(dy,dx)
            fracture = .64 + .36*math.sin(8*angle+level*.55)*math.cos(15*angle-level*.24)
            v.co.x += spread*fracture*dx/length
            v.co.y += spread*fracture*dy/length
            v.co.z -= drop*(.84+.16*math.sin(8*angle+level*.2))
        for face in (element for element in result if isinstance(element,bmesh.types.BMFace)):
            if colors:
                x,y,z=face.calc_center_median()
                tint=.97+.07*math.sin(x*.21+y*.13)
                base=(.43,.54,.40) if level==0 and z>9 else (.48,.43,.43) if level<2 else (.35,.35,.40)
                for loop in face.loops:
                    loop[colors]=(*[c*tint for c in base],1)
        rim = [edge for edge in result if isinstance(edge,bmesh.types.BMEdge) and edge.is_boundary]
    bmesh.ops.holes_fill(bm,edges=rim)
    bm.normal_update()
    bm.to_mesh(obj.data)
    bm.free()
    bpy.context.view_layer.update()
    return obj


def write_ground(obj):
    # Signed, decimetre heights sampled from the sculpt. Null is reserved for
    # points outside the footprint so the flight floor does not span open air.
    width,rows,spacing=34,39,4
    min_x,min_z=443,-677
    inverse=obj.matrix_world.inverted()
    grid=[]
    for row in range(rows):
        for col in range(width):
            x,z=min_x+col*spacing,min_z+row*spacing
            start=inverse @ Vector((x-500, -(z+582),160))
            hit,position,normal,_=obj.ray_cast(start,Vector((0,0,-1)))
            grid.append(round(((obj.matrix_world @ position).z+14)*10) if hit and normal.z>.05 else None)
    profile={"minX":min_x,"minZ":min_z,"spacing":spacing,"width":width,"rows":rows,"heights":grid}
    target=ROOT/"src/game/world/windmillVillageGround.json"
    target.write_text(json.dumps(profile,separators=(",",":"))+"\n",encoding="utf-8")


def merge_static(objects):
    # The nine houses keep their three shared meshes. Everything else in the
    # yard is stationary and can use one batch per material.
    combined = bpy.data.objects.new("Village streets and workshops",bpy.data.meshes.new("Village static batch"))
    bpy.context.collection.objects.link(combined)
    for obj in objects:
        for child in list(obj.children):
            transform = child.matrix_world.copy()
            child.parent = None
            child.matrix_world = transform
    bpy.ops.object.select_all(action="DESELECT")
    for obj in [combined,*objects]:
        obj.select_set(True)
    bpy.context.view_layer.objects.active=combined
    bpy.ops.object.join()
    combined.data.validate(clean_customdata=False)
    colors=combined.data.color_attributes
    colors.active_color=colors["Color"]
    for material in combined.data.materials:
        for node in material.node_tree.nodes:
            if node.type=="VERTEX_COLOR" and not node.layer_name:
                node.layer_name="Color"


def simplify(obj, ratio):
    old = obj.data
    instances = [item for item in bpy.context.scene.objects if item.type=="MESH" and item.data==old]
    modifier=obj.modifiers.new("Flight distance LOD","DECIMATE")
    modifier.ratio=ratio
    depsgraph=bpy.context.evaluated_depsgraph_get()
    replacement=bpy.data.meshes.new_from_object(obj.evaluated_get(depsgraph),depsgraph=depsgraph)
    obj.modifiers.remove(modifier)
    name=old.name
    for instance in instances:
        instance.data=replacement
    bpy.data.meshes.remove(old)
    replacement.name=name


def pack_model(raw, step):
    # Quantize only fixed mesh positions and normals; leave morph displacements,
    # keyframes, water UVs and sparse accessors in their original representation.
    length=struct.unpack_from("<I",raw,12)[0]
    doc=json.loads(raw[20:20+length])
    for material in doc["materials"]:
        if material["name"] == "Eastbank honey glass":
            # The flight camera is directly beside the wharf lantern. Keep its
            # warm glaze without blooming over the mill, especially on phones.
            material["extensions"]["KHR_materials_emissive_strength"]["emissiveStrength"] = .38
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            name=doc["materials"][prim["material"]]["name"]
            if name.startswith(("Canyon_AlpineStone","M_HubV2_Surface","Eastbank aerated water")):
                assert "COLOR_0" in prim["attributes"], f"Missing art colors on {mesh['name']}: {name}"
    binary=raw[28+length:]
    chunks=[binary[v.get("byteOffset",0):v.get("byteOffset",0)+v["byteLength"]] for v in doc["bufferViews"]]
    attrs={(semantic,index) for mesh in doc["meshes"] for prim in mesh["primitives"]
           for semantic,index in prim["attributes"].items() if semantic in {"POSITION","NORMAL","COLOR_0"}}
    for semantic,index in sorted(attrs):
        attr=doc["accessors"][index]
        view=attr["bufferView"]
        assert not attr.get("byteOffset") and not doc["bufferViews"][view].get("byteStride")
        if semantic=="COLOR_0":
            if attr["componentType"]==5123:
                assert attr["type"]=="VEC4"
                chunks[view]=np.rint(np.frombuffer(chunks[view],dtype="<u2")/257).astype("u1").tobytes()
                attr["componentType"]=5121
            continue
        values=np.frombuffer(chunks[view],dtype="<f4").reshape(-1,3)
        if semantic=="POSITION":
            positions=np.rint(values*step)/step
            chunks[view]=positions.tobytes()
            attr["min"]=positions.min(axis=0).tolist()
            attr["max"]=positions.max(axis=0).tolist()
        else:
            packed=np.zeros((len(values),4),dtype="i1")
            packed[:,:3]=np.rint(np.clip(values,-1,1)*127).astype("i1")
            chunks[view]=packed.tobytes()
            attr.update(componentType=5120,normalized=True)
            doc["bufferViews"][view]["byteStride"]=4
    for field in ("extensionsUsed","extensionsRequired"):
        doc.setdefault(field,[]).append("KHR_mesh_quantization")
    data=bytearray()
    for view,chunk in zip(doc["bufferViews"],chunks):
        view.update(byteOffset=len(data),byteLength=len(chunk))
        data.extend(chunk)
        data.extend(bytes((-len(data))%4))
    doc["buffers"][0]["byteLength"]=len(data)
    header=json.dumps(doc,separators=(",",":")).encode()
    header+=b" "*((-len(header))%4)
    return (struct.pack("<4sIII4s",b"glTF",2,28+len(header)+len(data),len(header),b"JSON")
            +header+struct.pack("<I4s",len(data),b"BIN\0")+data)


def ship(kit, tier):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(kit),merge_vertices=True)
    scene=bpy.context.scene
    wharf()
    bank=add_eastbank()
    if tier=="high":
        write_ground(bank)
    bpy.context.view_layer.update()
    if tier=="low":
        for name in ("Granary flour cart","Post freight · sealed letters and saddle mail","Mill threshold flagstones"):
            bpy.data.objects.remove(scene.objects[name],do_unlink=True)
    processed=set()
    for obj in list(scene.objects):
        if obj.type!="MESH" or obj.data.name in processed or obj.data.shape_keys:
            continue
        processed.add(obj.data.name)
        if len(obj.data.polygons)<100:
            continue
        ratio=.65 if tier=="high" else .22
        if "grove" in obj.name.lower() or obj.name=="Village terrace stair and kitchen gardens":
            ratio=.52 if tier=="high" else .10
        if obj.name=="Village east bank":
            ratio=.71 if tier=="high" else .30
        if obj.name=="Eastbank falls":
            ratio=.38 if tier=="high" else .09
        simplify(obj,ratio)
    keep = {"Village east bank","Eastbank falls","WindmillRotor","Eastbank wind-knot rotor","Post freight · swallowtail windsock"}
    merge_static([obj for obj in scene.objects if obj.type=="MESH" and obj.name not in keep
                  and not obj.name.startswith("Village house ")])
    # Imported NLA actions are the original rotor rotation and fabric morph.
    scene.frame_start,scene.frame_end,scene.render.fps=0,240,24
    stage=kit.with_name(f"flight-{tier}.glb")
    bpy.ops.export_scene.gltf(filepath=str(stage),export_animations=True,export_animation_mode="ACTIONS",
                              export_yup=True,export_cameras=False,export_lights=False,
                              export_vertex_color="MATERIAL",export_all_vertex_colors=False,export_extras=False)
    packed=pack_model(stage.read_bytes(),512 if tier=="high" else 128)
    payload=gzip.compress(packed,compresslevel=9,mtime=0)
    (DEST/f"windmill-village-{tier}.glb.gz").write_bytes(payload)
    print(f"PLAYABLE {tier}: {len(packed)} bytes, {len(payload)} bytes gzipped")


if __name__=="__main__":
    from cloud_canyon_village_export import export_village

    staging = ROOT / "artifacts/art-v2"
    staging.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=staging) as work:
        kit = Path(work)/"village.glb"
        bpy.ops.wm.open_mainfile(filepath=str(SOURCE))
        export_village(bpy.context.scene,kit)
        for quality in ("high","low"):
            ship(kit,quality)
