"""Export the inhabited Eastbank precinct as a reusable, ground-centred GLB."""

import bmesh
import bpy
from mathutils import Vector


# Source-world Blender coordinates. Cut the valley below the rim so the
# leaning cliff strata remain visible under the freight landing.
BOUNDARIES = (
    ((13,0,0),(-1,0,0)), ((78,0,0),(1,0,0)),
    ((0,64,0),(0,-1,0)), ((0,107,0),(0,1,0)), ((0,0,-2.4),(0,0,-1)),
)


def close_ground(bm):
    # Close the original surface *before* slicing through the overhanging
    # ledges. Projecting the cut outline down would fold its inflections
    # into coincident faces on the exported cross-section.
    bottom = min(vert.co.z for vert in bm.verts)-4
    rim = [edge for edge in bm.edges if edge.is_boundary]
    apron = bmesh.ops.extrude_edge_only(bm, edges=rim)["geom"]
    for vert in apron:
        if isinstance(vert, bmesh.types.BMVert):
            vert.co.z = bottom
    base_edges = [edge for edge in bm.edges if edge.is_boundary
                  and all(abs(vert.co.z-bottom) < .0001 for vert in edge.verts)]
    bmesh.ops.holes_fill(bm, edges=base_edges)


def cap_cut(bm, cut, normal):
    edges = [elem for elem in cut if isinstance(elem,bmesh.types.BMEdge) and elem.is_boundary]
    caps = bmesh.ops.holes_fill(bm,edges=edges)["faces"]
    # BYTE_COLOR BMesh loop values are sRGB, matching the surrounding stone.
    paint = bm.loops.layers.color["CanyonColor"]
    for face in caps:
        face.normal_update()
        if face.normal.dot(Vector(normal)) < 0:
            face.normal_flip()
        for loop in face.loops:
            t = min(1,max(0,(loop.vert.co.z+2.4)/13))
            loop[paint] = (.285+.105*t,.271+.102*t,.305+.093*t,1)
    # Later slices may cross the same non-convex geological section.
    if caps:
        bmesh.ops.triangulate(bm,faces=caps,ngon_method="EAR_CLIP")


def cropped(source, name, ground):
    bm = bmesh.new()
    try:
        bm.from_mesh(source.data)
        bm.transform(source.matrix_world)
        if ground:
            bmesh.ops.triangulate(bm, faces=list(bm.faces), quad_method="FIXED")
            close_ground(bm)
        for point, normal in BOUNDARIES:
            cut = bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                                         plane_co=point,plane_no=normal,dist=.00001,clear_outer=True)
            if ground:
                cap_cut(bm,cut["geom_cut"],normal)
        if not bm.faces:
            return None
        if ground:
            # Intersecting an old cut almost exactly at a corner can leave a
            # collinear triangle. Clear those slivers before GLB tessellation.
            for _ in range(4):
                if all(face.calc_area() >= 1e-8 for face in bm.faces):
                    break
                bmesh.ops.dissolve_degenerate(bm,dist=.0001,edges=list(bm.edges))
            if any(edge.is_boundary or not edge.is_manifold for edge in bm.edges):
                raise ValueError("The village cut bank must be closed")
        data = bpy.data.meshes.new(name)
        bm.to_mesh(data)
        data.update()
    finally:
        bm.free()
    for material in source.data.materials:
        data.materials.append(material)
    paint = source.data.color_attributes.active_color
    if paint:
        data.color_attributes.active_color = data.color_attributes[paint.name]
    return bpy.data.objects.new(name, data)


def export_village(scene, path):
    """Export original building hierarchies with a native Blender collection instance."""
    terrain = scene.objects["Continuous canyon valley"]
    hit, datum, _, _ = terrain.ray_cast(Vector((46,85,200)),Vector((0,0,-1)))
    if not hit:
        raise ValueError("Missing village ground datum at (46,85)")
    roots = [scene.objects[name] for name in ("Mill landing","WindmillRotor","WindmillTower",
             "Dragon airmail posthouse","Posthouse site foundation","Mill threshold flagstones")]
    roots.extend(obj for obj in scene.objects if obj.name.startswith("Village "))
    precinct = bpy.data.collections.new("Eastbank precinct geometry")
    precinct.instance_offset = datum
    temporary = bpy.data.scenes.new("Eastbank Village")
    temporary.frame_start, temporary.frame_end = scene.frame_start, scene.frame_end
    temporary.render.fps, temporary.render.fps_base = scene.render.fps, scene.render.fps_base
    anchor = bpy.data.objects.new("Eastbank Village", None)
    temporary.collection.objects.link(anchor)
    root = bpy.data.objects.new("Eastbank site offset", None)
    temporary.collection.objects.link(root)
    root.parent = anchor
    root.instance_type, root.instance_collection = "COLLECTION", precinct
    anchor["license"] = "project-authored"
    anchor["source_origin_blender_m"] = list(datum)
    window = bpy.context.window
    previous = window.scene
    crops = []
    try:
        for obj in dict.fromkeys(child for obj in roots for child in (obj,*obj.children_recursive)):
            precinct.objects.link(obj)
        for obj, name in ((terrain,"Village cut bank"),
                (scene.objects["Windward broadleaf groves"],"Village windward grove"),
                (scene.objects["Cypresses on the valley slopes"],"Village cypresses")):
            cut = cropped(obj, name, obj == terrain)
            if cut:
                precinct.objects.link(cut)
                crops.append(cut)
        window.scene = temporary
        temporary.frame_set(scene.frame_start)
        result = bpy.ops.export_scene.gltf(filepath=str(path),use_active_scene=True,
            export_lights=False,export_cameras=False,export_extras=True,
            export_animation_mode="SCENE",export_frame_range=True,export_force_sampling=True)
        if result != {"FINISHED"}:
            raise RuntimeError(f"Village GLB export failed: {result}")
    finally:
        window.scene = previous
        bpy.data.objects.remove(root,do_unlink=True)
        bpy.data.objects.remove(anchor,do_unlink=True)
        bpy.data.scenes.remove(temporary)
        bpy.data.collections.remove(precinct)
        for cut in crops:
            data = cut.data
            bpy.data.objects.remove(cut,do_unlink=True)
            bpy.data.meshes.remove(data)
