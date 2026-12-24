"""Blender transfer for painted, gridded landscapes and matching game heights."""
from pathlib import Path
import struct
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0., 1.)
    return t*t*(3.-2.*t)


def tint(a, b, t):
    w = np.asarray(t)[..., None]
    return np.asarray(a)*(1.-w) + np.asarray(b)*w


def coordinates(bounds, step):
    x, z, xx, zz = bounds
    return np.meshgrid(np.arange(x, xx+.01, step), np.arange(z, zz+.01, step))


def relief(course, name, bounds, step, heights, colors, floor=-30., smooth_faces=True, streamed=False):
    art = ROOT / 'godot/art' / course
    qa = ROOT / 'artifacts/grand-prix/world-tour/qa' / (course+'_'+name)
    art.mkdir(exist_ok=True, parents=True)
    qa.mkdir(exist_ok=True, parents=True)
    x, z = coordinates(bounds, step)
    rows, cols = heights.shape
    assert x.shape == (rows, cols) and np.all(np.isfinite(heights))
    assert colors.shape == (rows, cols, 3) and np.all(np.isfinite(colors))
    with (art/(name+'.bin')).open('wb') as data:
        data.write(struct.pack('<2I3f', cols, rows, bounds[0], bounds[1], step))
        data.write(heights.astype('<f4').tobytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    points = np.stack([x, -z, heights], axis=-1).reshape(-1, 3)
    ix = np.arange(points.shape[0],dtype=np.int32).reshape(rows, cols)[:-1, :-1].ravel()
    a = np.stack([ix, ix+cols, ix+1], 1)
    b = np.stack([ix+cols, ix+cols+1, ix+1], 1)
    # Adjacent cells must stay together in the bounded export batches. Keeping
    # the two halves of a cell separate would duplicate every grid vertex.
    faces = np.stack([a,b],axis=1).reshape(-1,3) if streamed else np.concatenate([a,b])
    del a, b
    faces = faces[np.max(heights.ravel()[faces],axis=1) > floor]
    # Dense grid with a few possible holes. A prefix table maps old vertex
    # IDs to compacted ones without sorting three copies of all face indices.
    live = np.zeros(len(points), dtype=np.bool_)
    live[faces] = True
    unique = np.flatnonzero(live)
    indices = (np.cumsum(live,dtype=np.int32)-1)[faces]
    del live, x, z
    mesh = bpy.data.meshes.new(name)
    # Direct packed arrays keep close ridgelines and per-vertex height
    # precision without making a second, Python-object copy of the grid.
    mesh.vertices.add(len(unique))
    mesh.vertices.foreach_set('co',np.asarray(points[unique],dtype=np.float32).ravel())
    mesh.loops.add(faces.size)
    mesh.polygons.add(len(faces))
    mesh.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype=np.int32))
    mesh.polygons.foreach_set('vertices',np.asarray(indices,dtype=np.int32).ravel())
    mesh.update(calc_edges=True)
    count = len(faces)
    del indices, points, ix, faces
    assert not mesh.validate()
    paint = mesh.color_attributes.new(name="Terrain", type='BYTE_COLOR', domain='POINT')
    rgba = np.ones((len(unique), 4), dtype=np.float32)
    rgba[:, :3] = colors.reshape(-1,3)[unique].clip(0.,1.)
    paint.data.foreach_set("color",rgba.ravel())
    mesh.polygons.foreach_set('use_smooth',np.full(count,smooth_faces,dtype=np.bool_))
    mesh.set_sharp_from_angle(angle=.855)
    del rgba
    material = bpy.data.materials.new(name.title())
    material.use_nodes = True
    material.use_backface_culling = True
    net = material.node_tree
    paint_node = net.nodes.new('ShaderNodeVertexColor')
    paint_node.layer_name = 'Terrain'
    surface = net.nodes.get('Principled BSDF')
    surface.inputs['Roughness'].default_value = .9
    net.links.new(paint_node.outputs['Color'],surface.inputs['Base Color'])
    mesh.materials.append(material)
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(qa/(name+'.blend')))
    target = art/(name+'.glb')
    if streamed:
        from tour_paint import painted_glb
        painted_glb(obj, target)
    else:
        result = bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',export_yup=True,
                                           export_lights=False,export_cameras=False)
        assert 'FINISHED' in result
    with target.open('rb') as file:
        assert file.read(4)==b'glTF'
    print(f"PASS {course}/{name}, {count} triangles, {len(unique)} points, {heights.min():.1f} to {heights.max():.1f} m")
