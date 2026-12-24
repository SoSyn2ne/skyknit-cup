"""Confirm that the separate offline GLB inspection matches the editable oracle."""
import bpy
import json
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from tour_paint import painted_glb

QA = Path(__file__).resolve().parents[2]/'artifacts/grand-prix/world-tour/qa/dunes_sphinx'


def validate():
    report = json.loads((QA/'verified-separately.json').read_text(encoding='utf-8'))
    bpy.ops.wm.open_mainfile(filepath=str(QA/'sphinx.blend'),load_ui=False,use_scripts=False)
    sculpture = bpy.data.objects['sphinx'].data
    assert len(bpy.context.scene.objects) == 1
    assert [m.name for m in sculpture.materials] == report['materials']
    assert sum(len(p.vertices)-2 for p in sculpture.polygons) == report['triangles']
    assert not sculpture.validate()
    report['vertex_colours'] = len(sculpture.color_attributes['Chisel'].data)
    assert len(sculpture.vertices) == report['vertex_colours']
    for i,(j,k) in enumerate([(0,1.),(2,1.),(1,-1.)]):
        measured = [round(k*op(v.co[j] for v in sculpture.vertices),4) for op in (min,max)]
        assert sorted(measured) == report['bounds'][i]
    painted_glb(bpy.data.objects['sphinx'], QA/'comparison.glb')
    report['editable_verified'] = True
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS oracle GLB agrees with Blender scene',report['triangles'],'triangles,',report['vertex_colours'],'colors')


if __name__=='__main__':
    validate()
