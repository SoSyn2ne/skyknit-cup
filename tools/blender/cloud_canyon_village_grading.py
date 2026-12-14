"""Cut small level building pads into the village's upper meadow."""

import math

import bmesh
import bpy
from mathutils import Vector

from cloud_canyon_village import HOMES, SQUARE, STAIR_END, local_xy


def grade_village_sites(terrain):
    # Only the two houses above the stair occupy the sloping inland shelf.
    # Half extents include the front doorstep and the cottage's rain barrel.
    pads = []
    for kind,x,y,yaw,scale in HOMES:
        if x <= STAIR_END[0] or y >= SQUARE[1]:
            continue
        hit, point, _, _ = terrain.ray_cast(Vector((x,y,100)), Vector((0,0,-1)))
        if not hit:
            raise ValueError(f"Missing terrain under {kind} at ({x}, {y})")
        pads.append((x,y,math.radians(-yaw),scale*(3.05 if kind=="cottage" else 2.54),
                     scale*2.82,point.z))

    bm = bmesh.new()
    try:
        bm.from_mesh(terrain.data)
        # On the highland X spans are up to twelve metres, even where N/S
        # rows are close together. Subdivide only faces touching these pads.
        edges = set()
        for face in bm.faces:
            x0 = min(v.co.x for v in face.verts)
            x1 = max(v.co.x for v in face.verts)
            y0 = min(v.co.y for v in face.verts)
            y1 = max(v.co.y for v in face.verts)
            if any(x0<x+6.3 and x1>x-6.3 and y0<y+6.3 and y1>y-6.3 for x,y,*_ in pads):
                edges.update(edge for edge in face.edges
                             if abs(edge.verts[0].co.x-edge.verts[1].co.x) > 1.2)
        refined = bmesh.ops.subdivide_edges(bm,edges=list(edges),cuts=7,use_grid_fill=True)
        changed = set()
        for elem in refined["geom_inner"]+refined["geom_split"]:
            if isinstance(elem,bmesh.types.BMFace):
                changed.add(elem)
        for v in bm.verts:
            for x,y,angle,half_width,half_depth,level in pads:
                dx,dy = v.co.x-x,v.co.y-y
                if abs(dx)>6.3 or abs(dy)>6.3 or v.co.z < level-2.6:
                    continue
                u,w = local_xy(0,0,angle,dx,dy)
                outside = math.hypot(max(0,abs(u)-half_width),max(0,abs(w)-half_depth))
                # A 1.8 m feather runs back into the existing contours. The
                # vertical mask avoids moving lower rock faces beneath the lip.
                t = max(0,1-outside/1.8)
                cliff = min(1,max(0,(v.co.z-level+2.6)/.9))
                weight = t*t*(3-2*t)*cliff*cliff*(3-2*cliff)
                if weight:
                    v.co.z += (level-v.co.z)*weight
                    changed.update(v.link_faces)
        if changed:
            bmesh.ops.triangulate(bm, faces=list(changed),quad_method="FIXED")
        bm.normal_update()
        bm.to_mesh(terrain.data)
        terrain.data.update()
    finally:
        bm.free()
    bpy.context.view_layer.update()
