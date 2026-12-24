"""Check embedded Blender geometry independently of Godot resource importing."""
from pathlib import Path
import ast
import json
import math
import struct
import sys

REPO=Path(__file__).resolve().parents[1]
QA=REPO/"artifacts/grand-prix/world-tour/qa"


def inspect_glb(path):
    with path.open("rb") as stream:
        magic, version, size, count, kind=struct.unpack("<4sIII4s",stream.read(20))
        assert (magic, version, size, kind)==(b"glTF",2,path.stat().st_size,b"JSON"),path
        gltf=json.loads(stream.read(count))
        length, kind=struct.unpack("<I4s",stream.read(8))
        assert kind==b"BIN\x00" and 28+count+length==size,path
    for resource in gltf.get("buffers",[])+gltf.get("images",[]):
        assert "uri" not in resource or resource["uri"].startswith("data:"),path
    primitives=0
    triangles=0
    for mesh in gltf["meshes"]:
        for part in mesh["primitives"]:
            attrs=gltf["accessors"][part["attributes"]["POSITION"]]
            assert attrs["type"]=="VEC3" and attrs["count"]>=3,path
            for limit in ("min","max"):
                assert all(math.isfinite(e) for e in attrs[limit]),path
            assert part.get("mode",4)==4,path
            n=gltf["accessors"][part["indices"]]["count"] if "indices" in part else attrs["count"]
            assert n>0 and n%3==0,path
            triangles+=n//3
            primitives+=1
    assert triangles>0,path
    return {"bytes":size,"triangles":triangles,"primitives":primitives}


def measurements(data):
    if isinstance(data,dict):
        if isinstance(data.get("file"),str):
            yield data
        else:
            for item in data.values():
                yield from measurements(item)
    elif isinstance(data,list):
        for item in data:
            yield from measurements(item)


def check(id_):
    assert id_.isalpha()
    files=sorted((REPO/"godot/art"/id_).glob("*.glb"))
    scripts=sorted((REPO/"tools/blender").glob(id_+"_*.py"))
    for script in scripts:
        ast.parse(script.read_text(encoding="utf-8-sig"),filename=str(script))
    rows={f.name:inspect_glb(f) for f in files}
    verified=set()
    for audit in sorted(QA.glob(id_+"_*/glb-audit.json")):
        data=json.loads(audit.read_text(encoding="utf-8-sig"))
        for asset in measurements(data):
            key=Path(asset["file"]).name
            if key not in rows:continue
            for field in ["bytes","triangles"]:
                if field in asset:assert rows[key][field]==asset[field], (audit, key,field)
            verified.add(key)
    total=sum(row["triangles"] for row in rows.values())
    stats={"id":id_,"source_count":len(scripts),"models":rows,"triangles":total,
           "blender_audit":sorted(verified),"geometry_only":sorted(set(rows)-verified)}
    assert rows and scripts
    (QA/("art-"+id_+".json")).write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS",id_,len(scripts),"scripts",len(rows),"embedded models",total,"triangles",
          len(verified),"measurements",stats["geometry_only"][:3])


if __name__=="__main__":
    for arg in sys.argv[1:]:
        check(arg)
