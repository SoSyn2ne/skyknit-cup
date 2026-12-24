"""Bake the far tiers from the three finished district GLBs. Blender 4.5 -b -P."""
import json
import struct
from pathlib import Path

import bmesh
import bpy

ART = Path(__file__).resolve().parents[2] / "godot/art"


def read_glb(path):
    with path.open("rb") as f:
        f.seek(12)
        size, kind = struct.unpack("<I4s", f.read(8))
        assert kind == b"JSON"
        data = json.loads(f.read(size))
    surfaces = data["meshes"][0]["primitives"]
    acc = data["accessors"]
    assert len(surfaces) == 2
    assert all("COLOR_0" in p["attributes"] for p in surfaces)
    mats = [data["materials"][p["material"]] for p in surfaces]
    assert [m["name"] for m in mats] == ["Ochre", "Electrum"]
    assert all("translation" not in node for node in data["nodes"])
    count = sum(acc[p["indices"]]["count"] // 3 for p in surfaces)
    pos = [acc[p["attributes"]["POSITION"]] for p in surfaces]
    bounds = [fn(a[key][i] for a in pos) for key, fn in (("min", min), ("max", max))
              for i in range(3)]
    return count, bounds


def components(bm, district):
    # Removing whole small details first avoids pinched tendrils and broken trim.
    available = set(bm.verts)
    for start in bm.verts:
        if start not in available:
            continue
        available.remove(start)
        group = [start]
        for v in group:
            for e in v.link_edges:
                w = e.other_vert(v)
                if w in available:
                    available.remove(w)
                    group.append(w)
        faces = {f for v in group for f in v.link_faces}
        if not faces:
            continue
        x, y, z = start.co
        score = sum(f.calc_area() for f in faces) / len(faces)**.6
        if district == "observatory":
            # Protect the armillary rings and suspension bridge against erosion.
            if z > 320 or (x < 0 and z > 246) or (x > 700 and z > 260):
                score *= 400
            if 240 < x < 286 and 1156 < y < 1425 and z > 212:
                score *= 90
        if district == "ruins" and 435 < x < 505 and 475 < y < 525:
            score *= 50
        # Keep the two sanctuary crowns and the cliff's carved sun in silhouette.
        if district == "ruins" and z > 83:
            score *= 150
        if district == "observatory" and x > 604 and x < 649 and 1060 < y < 1148 and z > 154:
            score *= 45
        yield score, len(faces), group


def proxy(name):
    src, dst = ART / (name + ".glb"), ART / (name + "_far.glb")
    count, bounds = read_glb(src)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(src))
    obj, = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.context.view_layer.objects.active = obj
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=.0001)
    keep = 0
    drop = []
    for score, cost, verts in sorted(components(bm, name), key=lambda x: -x[0]):
        if keep < count * .36:
            keep += cost
        else:
            drop.extend(verts)
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    mod = obj.modifiers.new("Distant contours", "DECIMATE")
    mod.ratio = .17 * count / len(obj.data.polygons)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    for p in obj.data.polygons:
        p.use_smooth = False
    bpy.ops.export_scene.gltf(filepath=str(dst), export_format="GLB", export_yup=True)
    actual, far = read_glb(dst)
    delta = [round(a-b, 2) for a, b in zip(far,bounds)]
    print("HLOD", name, count, actual, round(actual/count, 3), "bound changes", delta)
    assert .12 < actual/count < .20
    assert max(abs(d) for d in delta) < 5


for district in ("observatory", "bazaar", "ruins"):
    proxy(district)
