"""Stream one painted, static Blender mesh to a Y-up GLB with limited RAM.

Only for the tour's untransformed, single-mesh architectural sculptures.
Blender supplies triangulation, face winding, sharp edges and corner normals.
Keep colors in scene-linear float, use the same PBR and emission data as the
editable scene and split vertices at normals and paint seams. No dependencies
outside Blender's NumPy. Animation, UVs and the characters use the stock exporter.
"""
import json
from pathlib import Path
import shutil
import struct
from tempfile import TemporaryFile
import numpy as np

LIGHT = "KHR_materials_emissive_strength"


def surface(material):
    bsdf = material.node_tree.nodes.get("Principled BSDF").inputs
    assert bsdf["Base Color"].is_linked and not bsdf["Normal"].is_linked
    assert bsdf["Base Color"].links[0].from_node.type == 'VERTEX_COLOR'
    info = {"name":material.name,
            "pbrMetallicRoughness":{"metallicFactor":bsdf["Metallic"].default_value,
                                    "roughnessFactor":bsdf["Roughness"].default_value}}
    if not material.use_backface_culling:
        info["doubleSided"] = True
    strength = bsdf["Emission Strength"].default_value
    glow = [v*strength for v in bsdf["Emission Color"].default_value[:3]]
    if max(glow)>0.:
        scale = max(1., max(glow))
        info["emissiveFactor"] = [v/scale for v in glow]
        if scale>1.:
            info["extensions"] = {LIGHT:{"emissiveStrength":scale}}
    return info


def column(rows, name, components, dtype="<i4"):
    data = np.empty((len(rows),components),dtype=dtype)
    rows.foreach_get(name,data.ravel())
    return data


def yup(vectors):
    # Blender (+X,+Y,+Z) to Godot (+X,+Z,-Y).
    y = vectors[:,1].copy()
    vectors[:,1] = vectors[:,2]
    vectors[:,2] = -y
    return vectors


def serialize(source, target):
    assert not source.modifiers and not source.parent and not source.animation_data
    assert source.matrix_basis.is_identity
    mesh = source.data
    mesh.calc_loop_triangles()
    assert len(mesh.uv_layers)==0 and len(mesh.color_attributes)==1
    pigment = mesh.color_attributes[0]
    assert pigment.domain in ("POINT","CORNER")
    rgb = column(pigment.data,"color",4,"<f4")
    assert np.min(rgb[:,3])==1.
    positions = yup(column(mesh.vertices,"co",3,"<f4"))
    normals = yup(column(mesh.corner_normals,"vector",3,"<f4"))
    assert len(normals)==len(mesh.loops)
    corners = column(mesh.loops,"vertex_index",1).ravel()
    faces = mesh.loop_triangles
    slots = column(faces,"material_index",1).ravel()
    tri = column(faces,"loops",3)
    surfaces = [surface(m) for m in mesh.materials]
    assert slots.min()==0 and slots.max()<len(surfaces)
    parts, views, accessors = [], [], []
    doc = {"asset":{"version":"2.0","generator":"Dragon Race / Blender vertex paint"},
           "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"name":source.name,"mesh":0}],
           "meshes":[{"name":mesh.name,"primitives":parts}],"materials":surfaces,
           "bufferViews":views,"accessors":accessors}
    if any('extensions' in m for m in surfaces):
        doc["extensionsUsed"] = [LIGHT]
    for slot in range(len(surfaces)):
        selection = np.flatnonzero(slots==slot)
        assert len(selection)
        lo, hi = np.full(3,np.inf), np.full(3,-np.inf)
        base = 0
        with TemporaryFile() as xyz, TemporaryFile() as nrm, TemporaryFile() as color, TemporaryFile() as elements:
            for start in range(0,len(selection),8192):
                loops = tri[selection[start:start+8192]].ravel()
                points = corners[loops]
                palette = loops if pigment.domain=="CORNER" else points
                packed = np.concatenate((positions[points],normals[loops],rgb[palette,:3]),axis=1)
                _, first, ids = np.unique(packed.view('V36').ravel(),return_index=True,return_inverse=True)
                verts = packed[first]
                lo = np.minimum(lo,verts[:,:3].min(0))
                hi = np.maximum(hi,verts[:,:3].max(0))
                for file, i in [(xyz,0),(nrm,3),(color,6)]:
                    file.write(verts[:,i:i+3].tobytes())
                elements.write((ids+base).astype('<u4').tobytes())
                base += len(first)
            attrs = {}
            for file, key in [(xyz,"POSITION"),(nrm,"NORMAL"),(color,"COLOR_0"),(elements,None)]:
                count = base if key else len(selection)*3
                assert file.tell()==count*(12 if key else 4)
                item = {"count":count,"bufferView":len(views),
                        "componentType":5126 if key else 5125,"type":"VEC3" if key else "SCALAR"}
                if key=="POSITION":
                    item.update(min=lo.tolist(),max=hi.tolist())
                if key:
                    attrs[key]=len(accessors)
                else:
                    parts.append(dict(attributes=attrs,indices=len(accessors),material=slot))
                views.append(dict(buffer=0,byteOffset=target.tell(),byteLength=file.tell(),
                                  target=34962 if key else 34963))
                accessors.append(item)
                file.seek(0)
                shutil.copyfileobj(file,target,length=262144)
    doc["buffers"]=[{"byteLength":target.tell()}]
    return json.dumps(doc,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')


def painted_glb(source,path):
    path = Path(path)
    with TemporaryFile() as binary:
        header = serialize(source,binary)
        header += b" "*(-len(header)%4)
        size = binary.tell()
        assert not size%4
        with path.open('wb') as stream:
            stream.write(struct.pack("<4sIII4s",b'glTF',2,28+len(header)+size,len(header),b'JSON'))
            stream.write(header)
            stream.write(struct.pack('<I4s',size,b'BIN\0'))
            binary.seek(0)
            shutil.copyfileobj(binary,stream,length=262144)
    assert path.stat().st_size==28+len(header)+size
    print("Exported",path.name,"with Blender corner normals and vertex paint",flush=True)
