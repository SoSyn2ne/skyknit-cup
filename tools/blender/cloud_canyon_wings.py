"""Canyon-only, additive bending of the appended dragon's authored wing fans."""

import math

import bmesh
from mathutils.kdtree import KDTree


def eased(start, end, value):
    t = min(1., max(0., (value - start) / (end - start)))
    return t*t*(3. - 2.*t)


def wing_surfaces(data):
    # The five sewn panels are one open fan. The four ribs, leading spar and
    # wrist claw are closed lofts in the same mesh. Follow the surface itself
    # so a change in vertex order or a mirrored side does not change the mask.
    bm = bmesh.new()
    try:
        bm.from_mesh(data)
        rim = {v for v in bm.verts if v.is_boundary}
        if not rim:
            raise ValueError(f"{data.name} has no open wing membrane")
        web = set(rim)
        stack = list(rim)
        while stack:
            v = stack.pop()
            for edge in v.link_edges:
                neighbor = edge.other_vert(v)
                if neighbor not in web:
                    web.add(neighbor)
                    stack.append(neighbor)
        ribs = set(bm.verts) - web
        if not ribs:
            raise ValueError(f"{data.name} has no wing spars")

        def point_index(vertices):
            index = KDTree(len(vertices))
            for v in vertices:
                index.insert(v.co, v.index)
            index.balance()
            return index

        return {v.index for v in web}, point_index(ribs), point_index(rim)
    finally:
        bm.free()


def prepare_wing_flex(objects):
    """Create two relative, rig-local shape keys on each appended wing."""
    controls = []
    for side, sign in (("L", -1.), ("R", 1.)):
        wing = objects["Dragon_Wing_" + side]
        if wing.data.users > 1:
            wing.data = wing.data.copy()
        if wing.data.shape_keys is None:
            wing.shape_key_add(name="Basis")
        tuck = wing.shape_key_add(name="Recovering handwing", from_mix=False)
        load = wing.shape_key_add(name="Air-filled membrane", from_mix=False)
        web, ribs, perimeter = wing_surfaces(wing.data)
        paint = wing.data.color_attributes.get("DragonColor")
        # Original wrist in dragon-local axes. The mesh origin sits at the
        # shoulder, so subtract its authored neutral position for each side.
        wrist_x = 3.03 - sign * wing.parent.location.x
        wrist_y = .47 - wing.parent.location.y
        wrist_z = 4.95 - wing.parent.location.z

        for point in wing.data.vertices:
            x, y, z = point.co
            span = sign * x
            trail = max(0., wrist_y - y)
            # Sweep and fold the outer hand about its wrist as two rotations.
            # The distributed hinge covers the carpal joint and keeps the
            # leading edge continuous through it. The shoulder stays fixed.
            hinge = eased(1.16, 3.33, span + .17 * trail)
            sweep = -.36 * hinge
            bend = -.34 * hinge
            u, v, h = span - wrist_x, y - wrist_y, z - wrist_z
            ux = math.cos(bend)*u - math.sin(bend)*h
            hz = math.sin(bend)*u + math.cos(bend)*h
            tucked_x = wrist_x + math.cos(sweep)*ux - math.sin(sweep)*v
            tucked_y = wrist_y + math.sin(sweep)*ux + math.cos(sweep)*v
            tuck.data[point.index].co = (sign * tucked_x, tucked_y, wrist_z + hz)

            # Aerodynamic washout lifts the trailing ribs and skin together.
            # Extra camber exists only between the actual spars, fading out
            # before the membrane reaches their tubular surfaces at the seams.
            shoulder = eased(.29, 2.20, span)
            twist = .145 * shoulder * trail
            camber = 0.
            if point.index in web:
                clearance = ribs.find(point.co)[2]
                edge_distance = perimeter.find(point.co)[2]
                free_web = eased(.29, .85, clearance)
                camber = .34 * shoulder * free_web * (.70 + .30 * eased(.03, .85, edge_distance))
                if paint and paint.domain == 'POINT':
                    r, g, b, a = paint.data[point.index].color
                    hem = (1. - eased(.06, .73, edge_distance)) * eased(.0, .72, trail)
                    paint.data[point.index].color = (r * (1. + .040 * free_web - .135 * hem),
                                                     g * (1. + .065 * free_web - .21 * hem),
                                                     b * (1. - .18 * hem), a)
            load.data[point.index].co = (x, y + twist * .15, z + twist + camber)
        controls.append((tuck, load))
    return controls


def animate_wing_flex(controls, frame, phase, drive):
    """Phase zero is the raised shoulder, pi the bottom of the power stroke."""
    # Wrist folds just behind the climbing shoulder. Air loads the skin
    # mid-downstroke, with light positive camber even while gliding.
    recovery = (.5 + .5 * math.cos(phase - 1.58 * math.pi))**1.55
    pressure = (.5 + .5 * math.cos(phase - .61 * math.pi))**1.35
    for tuck, load in controls:
        tuck.value = drive * recovery
        load.value = .09 + .91 * drive * pressure
        tuck.keyframe_insert(data_path="value", frame=frame)
        load.keyframe_insert(data_path="value", frame=frame)
