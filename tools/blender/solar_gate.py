"""Blender 4.5 export of the Baku stone leaves created by solar_gate.js."""
import bpy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "artifacts/grand-prix/baku"
data = json.loads((WORK / "solar_gate.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)

materials = []
for name, metal in [("Carved basalt and jade", 0.), ("Gold leaf", .54)]:
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = .36 if metal else .81
    tint = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "Tint"
    mat.node_tree.links.new(tint.outputs["Color"],shader.inputs["Base Color"])
    materials.append(mat)

for door in data["doors"]:
    coords = door["coordinates"]
    faces = []
    start = 0
    for n in door["sizes"]:
        faces.append(door["indices"][start:start+n])
        start += n
    assert start == len(door["indices"])
    geo = bpy.data.meshes.new(door["name"])
    geo.from_pydata(list(zip(*[iter(coords)]*3)),[],faces)
    geo.update()
    assert not geo.validate()
    obj = bpy.data.objects.new(door["name"],geo)
    bpy.context.collection.objects.link(obj)
    obj.location.x = door["x"]
    for material in materials:
        geo.materials.append(material)
    tint = geo.color_attributes.new(name="Tint",type="BYTE_COLOR",domain="CORNER")
    for poly, color in zip(geo.polygons,door["paint"],strict=True):
        poly.material_index = int(color in (3,4,5))
        rgba = tuple(v/255 for v in bytes.fromhex(data["palette"][color])) + (1.,)
        for i in poly.loop_indices:
            tint.data[i].color_srgb = rgba
    assert tuple(obj.dimensions) == (27.,3.,49.)
    print("SOLAR", obj.name, door["x"], tuple(obj.dimensions), len(geo.loop_triangles))

bpy.ops.export_scene.gltf(filepath=str(ROOT/"godot/art/solar_gate.glb"),export_format="GLB",export_yup=True)
