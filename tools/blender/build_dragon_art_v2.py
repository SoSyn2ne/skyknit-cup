"""Author the independent Art V2 dragon; never overwrite shipped assets.

Blender uses +Y forward / +Z up. The GLB export converts to -Z forward / +Y up.
All visible geometry and colors are project-authored, without external textures.
"""
from __future__ import annotations

import argparse
import gzip
import json
import math
import struct
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_dragon_blockout import clear_file, look_at, make_collection

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "artifacts/art-v2"
BLEND = ROOT / "assets/source/art-v2/dragon-v2.blend"
SCARLET = (0.35, 0.026, 0.043, 1.0)
SCALE = (0.43, 0.042, 0.050, 1.0)
GOLD = (0.82, 0.45, 0.105, 1.0)
CREAM = (0.86, 0.72, 0.44, 1.0)
DARK = (0.034, 0.012, 0.016, 1.0)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def catmull(values, t):
    f = max(0.0, min(0.999999, t)) * (len(values) - 1)
    i, u = int(f), f - int(f)
    a, b, c, d = [Vector(values[max(0, min(len(values) - 1, j))]) for j in (i - 1, i, i + 1, i + 2)]
    return (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u ** 3) * 0.5


def frame(points, t, lateral_axis=None):
    center = catmull(points, t)
    tangent = (catmull(points, min(1, t + 0.001)) - catmull(points, max(0, t - 0.001))).normalized()
    if tangent.length < 0.5:
        tangent = Vector((0, 1, 0))
    if lateral_axis is None:
        side = tangent.cross(Vector((0, 0, 1))).normalized()
    else:
        axis = Vector(lateral_axis)
        side = (axis - tangent * axis.dot(tangent)).normalized()
    if side.length < 0.5:
        side = Vector((1, 0, 0))
    up = side.cross(tangent).normalized()
    return center, tangent, side, up


class Mesh:
    """One compact runtime draw primitive per rigid articulation."""
    def __init__(self, name, pivot, collection, material):
        self.name, self.pivot, self.collection, self.material = name, pivot, collection, material
        self.vertices, self.faces, self.colors = [], [], []
        self.scale_count = 0

    def append(self, vertices, faces, color):
        offset = len(self.vertices)
        self.vertices.extend(tuple(v) for v in vertices)
        self.faces.extend(tuple(offset + j for j in face) for face in faces)
        self.colors.extend(color if isinstance(color[0], (float, int)) else color[i] for i in range(len(vertices)))

    def tube(self, points, radii, color, rings=24, sides=12, flatten=1.0,
             ventral=None, lateral_axis=None, root_color=None):
        vertices, colors, faces = [], [], []
        profile = [(r[0], r[1], 0) if isinstance(r, tuple) else (r, r * flatten, 0) for r in radii]
        for i in range(rings + 1):
            t = i / rings
            c, tangent, side, up = frame(points, t, lateral_axis)
            radius = catmull(profile, t)
            ring_color = mix(root_color, color, min(1, t / .24)) if root_color else color
            for j in range(sides):
                theta = math.tau * j / sides
                vertices.append(c + side * math.cos(theta) * max(0.001, radius.x) + up * math.sin(theta) * max(0.001, radius.y))
                shade = 0.92 + 0.08 * math.sin(theta)
                surface_color = mix(ring_color, ventral, min(1, max(0, (-math.sin(theta) - .32) / .14))) if ventral else ring_color
                colors.append(tuple(v * shade for v in surface_color[:3]) + (1.0,))
                if i < rings:
                    a = i * sides + j
                    b = i * sides + (j + 1) % sides
                    faces.append((a, a + sides, b + sides, b))
        faces.extend([tuple(reversed(range(sides))), tuple(rings * sides + j for j in range(sides))])
        self.append(vertices, faces, colors)

    def ellipsoid(self, center, radius, color, segments=16, rings=10):
        points, faces = [], []
        for i in range(rings + 1):
            phi = math.pi * i / rings
            for j in range(segments):
                theta = math.tau * j / segments
                points.append(Vector(center) + Vector((radius[0] * math.sin(phi) * math.cos(theta), radius[1] * math.sin(phi) * math.sin(theta), radius[2] * math.cos(phi))))
                if i < rings:
                    a, b = i * segments + j, i * segments + (j + 1) % segments
                    faces.append((a, b, b + segments, a + segments))
        self.append(points, faces, color)

    def plate(self, center, across, along, normal, width, length, color, height=0.045, curvature=None):
        c, u, v, n = map(Vector, (center, across, along, normal))
        outline = [(0, .53), (-.46, .34), (-.51, -.08), (-.30, -.40), (0, -.65), (.30, -.40), (.51, -.08), (.46, .34)]
        verts = [c + u * x * width + v * y * length + n * (height * .10 - ((x * width) ** 2 / (2 * curvature) if curvature else 0)) for x, y in outline]
        verts.append(c + n * height + v * length * .03)
        faces = [(i, (i + 1) % 8, 8) for i in range(8)]
        self.append(verts, faces, [mix(color, DARK, .14)] * 8 + [color])
        self.scale_count += 1

    def finish(self):
        data = bpy.data.meshes.new(self.name + "Geometry")
        inverse = self.pivot.matrix_world.inverted()
        data.from_pydata([inverse @ Vector(v) for v in self.vertices], [], self.faces)
        data.update()
        attr = data.color_attributes.new(name="DragonColor", type="FLOAT_COLOR", domain="POINT")
        for item, color in zip(attr.data, self.colors):
            item.color = color
        data.color_attributes.active_color = attr
        # Recalculate coherent shell normals while retaining open sculpted plates.
        bm = bmesh.new()
        bm.from_mesh(data)
        # Tube tips, eye poles and the wing fan converge at shared points.
        # Weld these coincident vertices so exported triangles never collapse.
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=1e-6)
        # Flat caps must not pull the shading of an adjoining tail section inward.
        for face in bm.faces:
            if len(face.verts) > 4:
                for edge in face.edges:
                    edge.smooth = False
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        collapsed = [face for face in bm.faces if face.calc_area() <= 1e-10]
        if collapsed:
            bmesh.ops.delete(bm, geom=collapsed, context="FACES_ONLY")
        unused = [vertex for vertex in bm.verts if not vertex.link_faces]
        if unused:
            bmesh.ops.delete(bm, geom=unused, context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(data)
        bm.free()
        for face in data.polygons:
            face.use_smooth = True
        obj = bpy.data.objects.new(self.name, data)
        self.collection.objects.link(obj)
        obj.parent = self.pivot
        data.materials.append(self.material)
        obj["authored_scale_plates"] = self.scale_count
        return obj


def pivot(name, position, parent, collection):
    obj = bpy.data.objects.new(name, None)
    collection.objects.link(obj)
    obj.empty_display_type = "PLAIN_AXES"
    obj.empty_display_size = .2
    obj.parent = parent
    bpy.context.view_layer.update()
    obj.matrix_world = Matrix.Translation(Vector(position))
    bpy.context.view_layer.update()
    return obj


def material(name, roughness):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (1, 1, 1, 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Roughness"].default_value = roughness
    vertex = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    vertex.layer_name = "DragonColor"
    mat.node_tree.links.new(vertex.outputs["Color"], shader.inputs["Base Color"])
    mat.use_backface_culling = False
    return mat


def body(mesh):
    points = [(0,-2.4,2.35), (0,-1.8,2.42), (0,-.65,2.55), (0,.45,2.85), (0,1.18,3.28), (0,1.7,3.98), (0,2.2,4.5), (0,2.7,4.58)]
    radii = [(.39,.38),(.77,.65),(.94,.87),(.85,.87),(.61,.74),(.42,.56),(.37,.43),(.34,.35)]
    # Form the edges of the belly shields in the body loft itself. All ventral
    # rings share vertices with the flanks, including during head articulation.
    radii_xyz = [(x, y, 0) for x, y in radii]
    vertices, faces, colors = [], [], []
    ring_samples = [(i + phase) / 11 for i in range(11) for phase in (0, .12, .80)] + [1]
    sides = 24
    for row, t in enumerate(ring_samples):
        for j in range(sides):
            angle = j * math.tau / sides
            under = max(0, -math.sin(angle))
            belly = min(1, max(0, (under - .33) * 5))
            # A shallow V bends each shield towards the chest centerline.
            u = t - .022 * under ** 3 * math.sin(math.pi * t)
            c, tangent, side, up = frame(points, u)
            r = catmull(radii_xyz, u)
            relief = (0, .019, .031)[row % 3] * belly
            vertices.append(c + side * ((r.x + relief) * math.cos(angle)) + up * ((r.y + relief) * math.sin(angle)))
            shield = mix(CREAM, GOLD, (.84, .58, .40)[row % 3])
            colors.append(mix(SCARLET, shield, belly))
            if row:
                a = (row - 1) * sides + j
                b = (row - 1) * sides + (j + 1) % sides
                faces.append((a, a + sides, b + sides, b))
    faces.extend([tuple(reversed(range(sides))), tuple(len(vertices) - sides + j for j in range(sides))])
    mesh.append(vertices, faces, colors)
    # Scale clusters follow the hip, shoulder and sides of the upper neck.
    for start, count in ((.13, 4), (.40, 3), (.66, 6)):
        for row in range(count):
            t = start + .034 * row
            c, tangent, side, up = frame(points, t)
            r = catmull(radii_xyz, t)
            for sign in (-1, 1):
                for j in range(3):
                    angle = .05 + .32 * (j + .45 * (row % 2))
                    n = (sign * side * math.cos(angle) / r.x + up * math.sin(angle) / r.y).normalized()
                    pos = c + sign * side * math.cos(angle) * r.x + up * math.sin(angle) * r.y
                    mesh.plate(pos, tangent.cross(n), tangent, n, .35 * r.y, .24, mix(SCALE, SCARLET, .48), .016, r.y)
    for i in range(11):
        t = .06 + i * .084
        c, tangent, side, up = frame(points, t)
        r = catmull(radii_xyz, t)
        p = c + up * (r.y - .06)
        crest = mix(SCARLET, DARK, .46)
        mesh.tube([p, p + up * .17 - tangent * .09, p + up * .30 - tangent * .28],
                  [(.12,.24), (.095,.17), (.006,.009)], crest, rings=6, sides=8)
    return points, radii


def ring_faces(segments, ring_count):
    """Connect equal-sized cross sections without duplicating the seam."""
    faces = []
    for row in range(ring_count - 1):
        for j in range(segments):
            a = row * segments + j
            b = row * segments + (j + 1) % segments
            faces.append((a, b, b + segments, a + segments))
    return faces


def make_eye(head, eye, side):
    # Local horizontal points toward the nose so both pupils look slightly forward.
    center = Vector((side * .531, 3.08, 4.82))
    normal = Vector((side * .94, .34, .04)).normalized()
    across = Vector((-side * .34, .94, 0)).normalized()
    up = Vector((0, 0, 1))
    segments = 32

    def surface(x, z, relief):
        return center + across * x + up * (.90 * z) + normal * (relief - .72 * x*x - 1.65 * z*z)

    # Pupil, honey iris, limbal rim and warm sclera share one convex optical surface.
    rings = [
        (.030, .045, .030, .103, DARK),
        (.078, .110, .028, .099, DARK),
        (.084, .116, .028, .096, (.26, .095, .023, 1)),
        (.126, .151, .024, .080, (.69, .32, .066, 1)),
        (.140, .158, .022, .071, (.19, .062, .022, 1)),
        (.148, .162, .021, .065, (.10, .038, .018, 1)),
        (.155, .164, .018, .061, (.76, .56, .32, 1)),
        (.227, .169, 0, .042, (.86, .71, .49, 1)),
        (.250, .175, 0, .027, (.29, .13, .085, 1)),
    ]
    vertices, colors = [], []
    for row, (width, height, offset, relief, color) in enumerate(rings):
        for j in range(segments):
            angle = math.tau * j / segments
            x = math.cos(angle)
            z = math.sin(angle)
            taper = 1 - (.19 if row >= 6 else .03) * x ** 2
            vertices.append(surface(offset + width * x, height * z * taper - .013 * x, relief))
            colors.append(mix(color, DARK, .28 * max(0, z)) if 2 <= row <= 5 else color)
    faces = ring_faces(segments, len(rings))
    faces.append(tuple(reversed(range(segments))))
    eye.append(vertices, faces, colors)
    highlight = surface(.064, .070, .104)
    eye.ellipsoid(highlight, (.015, .023, .027), (1, .95, .82, 1), segments=10, rings=6)

    # The eyelids stay on the skull, overlapping the eye rim at its neutral pose.
    vertices, colors = [], []
    lid_rows = ((.245,.168,.033,.027), (.259,.184,.052,.025),
                (.285,.218,.041,.012), (.319,.261,-.090,0))
    for row, (width, height, relief, hood) in enumerate(lid_rows):
        for j in range(segments):
            angle = math.tau * j / segments
            x, z = math.cos(angle), math.sin(angle)
            upper = max(0, z) ** 2
            vertices.append(surface(width * x, height * z * (1 - .19 * x*x) - .013 * x - hood * upper,
                                    relief + hood * upper))
            colors.append(mix(SCARLET, DARK, .55) if row == 0 else mix(SCALE, SCARLET, .65))
    head.append(vertices, ring_faces(segments, 4), colors)


def make_ear(mesh, side):
    # Folded pinna. The lower lip rolls in to form a warm recessed ear bowl.
    sections = [
        (.43, 2.57, 4.72, .12), (.57, 2.45, 4.78, .17),
        (.74, 2.28, 4.90, .15), (.88, 2.10, 5.02, .084),
        (.96, 1.98, 5.10, .007),
    ]
    profile = [(-.25, -1), (.31, -.76), (.06, -.34), (-.18, .30),
               (.22, .80), (.03, 1), (-.54, .55), (-.60, -.43)]
    ear_colors = [SCALE, GOLD, (.57, .23, .093, 1), (.32, .083, .040, 1),
                  GOLD, SCALE, SCARLET, SCARLET]
    vertices, colors = [], []
    for x, y, z, width in sections:
        for j, (relief, height) in enumerate(profile):
            vertices.append((side * (x + relief * width), y + relief * width, z + height * width))
            colors.append(ear_colors[j])
    faces = ring_faces(len(profile), len(sections))
    faces.extend([tuple(reversed(range(8))), tuple(range(len(vertices)-8, len(vertices)))])
    mesh.append(vertices, faces, colors)


def make_head(mesh, jaw, eyes):
    # One loft carries the forehead into a broad, softly rounded nose.
    points = [(0,2.32,4.57), (0,2.64,4.69), (0,2.93,4.73), (0,3.14,4.70),
              (0,3.39,4.57), (0,3.63,4.50), (0,3.84,4.50), (0,3.99,4.49),
              (0,4.07,4.47), (0,4.10,4.46)]
    radii = [(.34,.32), (.52,.46), (.58,.46), (.53,.41), (.44,.29),
             (.35,.23), (.34,.24), (.26,.20), (.13,.13), (.008,.01)]
    mesh.tube(points, radii, SCARLET, rings=32, sides=24)
    # A few shallow forehead shields leave the bridge and the brow readable.
    for t, angle in ((.19,1.08), (.19,2.06), (.28,1.29), (.28,1.85), (.37,1.57)):
        c, tangent, side, up = frame(points, t)
        r = catmull([(x, y, 0) for x, y in radii], t)
        normal = (side * math.cos(angle) / r.x + up * math.sin(angle) / r.y).normalized()
        pos = c + side * (r.x * math.cos(angle)) + up * (r.y * math.sin(angle))
        mesh.plate(pos - normal * .008, tangent.cross(normal), tangent, normal,
                   .16, .23, mix(SCALE, DARK, .12), .024, r.x)
    jaw.tube([(0,2.78,4.38), (0,3.09,4.31), (0,3.40,4.30), (0,3.71,4.31),
              (0,3.93,4.30), (0,4.035,4.36)],
             [(.37,.15), (.46,.17), (.40,.16), (.325,.14), (.246,.115), (.06,.045)],
             mix(SCARLET, CREAM, .035), rings=22, sides=16, ventral=mix(CREAM, GOLD, .25))
    for side, eye in zip((-1, 1), eyes):
        make_eye(mesh, eye, side)
        make_ear(mesh, side)
        # A single surface carries the darker root into the swept ivory tip.
        horn = [(side*.28,2.66,4.94), (side*.42,2.49,5.19), (side*.54,2.22,5.40),
                (side*.68,1.89,5.46), (side*.77,1.62,5.52), (side*.79,1.41,5.71)]
        mesh.tube(horn, [.23,.208,.165,.120,.072,.003], CREAM, rings=22, sides=14,
                  root_color=mix(GOLD, DARK, .49))
        for y, z, length in ((2.69, 4.51, .38), (2.55, 4.37, .23)):
            root = Vector((side*.34, y + .05, z))
            mesh.tube([root, root + Vector((side*.21, -.12, -.015)),
                       root + Vector((side*.34, -length, .025))],
                      [.104, .077, .003], mix(CREAM, GOLD, .39), rings=7, sides=8)
        # A shallow transverse opening sits in a raised rim on the sloping nose.
        nostril = Vector((side*.236, 3.91, 4.638))
        outward = Vector((side*.64, .32, .70)).normalized()
        horizontal = Vector((-side*.45, .89, 0)).normalized()
        vertical = outward.cross(horizontal).normalized() * side
        vertices, colors = [], []
        for width, height, lift, color in ((.033,.018,.016,DARK), (.071,.036,.018,DARK),
                                            (.084,.046,.028,mix(SCARLET,DARK,.22)),
                                            (.102,.064,-.016,SCARLET)):
            for j in range(16):
                angle = math.tau * j / 16
                vertices.append(nostril + horizontal * (width * math.cos(angle))
                                + vertical * (height * math.sin(angle)) + outward * lift)
                colors.append(color)
        faces = ring_faces(16, 4)
        faces.append(tuple(reversed(range(16))))
        mesh.append(vertices, faces, colors)


def wing(mesh, side):
    s=float(side)
    def p(x,y,z): return Vector((s*x,y,z))
    root, elbow, wrist = p(.28,.40,3.00), p(1.85,-.12,3.78), p(3.03,.47,4.95)
    arm = [root, p(.70,.40,3.14), p(1.23,.15,3.43), elbow, p(2.40,.01,4.42), wrist]
    tips=[p(6.45,1.22,5.32),p(6.43,-1.60,4.10),p(5.05,-3.12,3.18),p(2.90,-3.36,2.67),p(.70,-1.45,2.73)]
    # Carry the shoulder over the wrist to the first fingertip in one loft;
    # both membrane edges sample this exact spine on either side of the wrist.
    leading = arm + [wrist.lerp(tips[0],.28) + Vector((0,.23,.26)),
                     wrist.lerp(tips[0],.62) + Vector((0,.27,.42)), tips[0]]
    mesh.tube(leading, [.20,.36,.31,.235,.18,.165,.132,.087,.006],
              SCARLET, rings=44, sides=12)
    wrist_t = (len(arm) - 1) / (len(leading) - 1)
    curves = []
    for tip in tips[1:]:
        path = [wrist, wrist.lerp(tip,.55) + Vector((0,.35,.46)), tip]
        curves.append(path)
        mesh.tube(path,[.089,.079,.006],mix(SCARLET,DARK,.13),rings=16,sides=8)

    def membrane_spoke(index, t):
        if index == 0:
            return catmull(leading, wrist_t + (1 - wrist_t) * t)
        if index == len(tips):
            return catmull(leading, wrist_t * (1 - t))
        return catmull(curves[index - 1], t)

    # The innermost panel runs back along the forearm and anchors at the body.
    for panel in range(len(tips)):
        verts, faces, colors = [], [], []
        radial_steps, cross_steps = 9, 10
        for i in range(radial_steps + 1):
            u = i / radial_steps
            for j in range(cross_steps + 1):
                v = j / cross_steps
                arch = math.sin(math.pi * v)
                scallop = .03 if panel == 4 else .225
                r = u * (1 - scallop * arch ** .78)
                point = membrane_spoke(panel, r).lerp(membrane_spoke(panel + 1, r), v)
                point.z += .22 * math.sin(math.pi * u) * arch
                verts.append(point)
                gold = mix((.41,.12,.023,1), (.90,.46,.085,1), .18 + .48*r + .22*arch)
                colors.append(mix(gold, SCARLET, .40 if i == radial_steps else .0))
                if i < radial_steps and j < cross_steps:
                    k = i * (cross_steps + 1) + j
                    faces.append((k, k + 1, k + cross_steps + 2, k + cross_steps + 1))
        mesh.append(verts, faces, colors)
    mesh.tube([wrist,wrist+p(.095,.10,.19),wrist+p(.08,.23,.34)],[.08,.052,.004],
              CREAM,rings=8,sides=8)


def leg(mesh, side, hind):
    s=float(side)
    if hind:
        points = [(s*.25,-1.65,2.62), (s*.57,-1.57,2.44), (s*.79,-1.42,2.16),
                  (s*.90,-1.29,1.87), (s*.93,-1.33,1.65), (s*.95,-1.53,1.43),
                  (s*.96,-1.82,1.24), (s*.95,-2.00,1.09), (s*.94,-2.00,.95),
                  (s*.94,-1.85,.90), (s*.94,-1.76,.89)]
        radii = [(.23,.25), (.38,.44), (.38,.41), (.30,.32), (.22,.23), (.17,.18),
                 (.13,.135), (.115,.105), (.12,.092), (.18,.10), (.07,.052)]
    else:
        points = [(s*.29,.78,2.94), (s*.57,.78,2.70), (s*.75,.74,2.43),
                  (s*.83,.67,2.18), (s*.85,.65,1.96), (s*.85,.76,1.76),
                  (s*.85,1.01,1.51), (s*.85,1.29,1.33), (s*.85,1.44,1.28),
                  (s*.85,1.52,1.26)]
        radii = [(.18,.19), (.30,.33), (.27,.31), (.22,.25), (.19,.20),
                 (.157,.18), (.13,.15), (.135,.13), (.17,.10), (.07,.05)]
    mesh.tube(points,radii,SCARLET,rings=32,sides=14,lateral_axis=(1,0,0))
    foot=Vector(points[-1])
    for toe in (-1,0,1):
        start=foot+Vector((toe*.098,-.10,-.015))
        end=start+Vector((toe*.10,.40-.07*abs(toe),-.07))
        mesh.tube([start,start.lerp(end,.55)+Vector((0,0,.018)),end],[.105,.087,.048],SCARLET,rings=6,sides=7)
        mesh.tube([end,end+Vector((toe*.018,.12,-.014)),end+Vector((toe*.034,.19,-.10))],[.055,.032,.002],mix(DARK,CREAM,.27),rings=5,sides=7)


def tail_plume(mesh, root, tip, width, lateral):
    # Six points around each cross section give both faces a gold midrib,
    # with a continuous crimson edge around each leaf.
    path = [root, root.lerp(tip, .55) + Vector((0, .08, -.07)), tip]
    across = Vector((1, .16 * lateral, -.32 * lateral)).normalized()
    normal = (tip - root).cross(across).normalized()
    cross = [(-1, 0), (-.63, .34), (0, 1), (.63, .34), (1, 0), (0, -.55)]
    edge = mix(SCARLET, DARK, .23)
    gold = mix(GOLD, CREAM, .14)
    verts, faces, colors = [], [], []
    for row, (t, spread) in enumerate(((0,.045), (.22,.72), (.48,1), (.67,.78), (.84,.45), (.96,.13), (1,.012))):
        c = catmull(path, t)
        for j, (x, z) in enumerate(cross):
            verts.append(c + across * (width * spread * x) + normal * (width * spread * .29 * z))
            fill = min(1, max(0, (.93 - t) * 6))
            colors.append(mix(edge, gold, fill * (1 - abs(x)) ** .7))
            if row:
                a = (row - 1) * len(cross) + j
                b = (row - 1) * len(cross) + (j + 1) % len(cross)
                faces.append((a, b, b + len(cross), a + len(cross)))
    faces.extend([tuple(reversed(range(len(cross)))), tuple(range(len(verts) - len(cross), len(verts)))])
    mesh.append(verts, faces, colors)


def tail(meshes):
    points=[(0,-2.28,2.37),(0,-3.34,2.22),(.10,-4.46,2.05),(.25,-5.60,1.96),(.42,-6.72,2.14),(.48,-7.72,2.58)]
    radii=[.44,.32,.24,.175,.11,.035]
    for i,mesh in enumerate(meshes):
        ts=[(i+j/10)/5 for j in range(11)]
        section=[catmull(points,t) for t in ts]
        rs=[catmull([(r,r,0) for r in radii],t).x for t in ts]
        mesh.tube(section,rs,SCARLET,rings=10,sides=12,ventral=mix(CREAM,GOLD,.55))
        if i < 3:
            base=section[4]+Vector((0,0,rs[4]-.04))
            mesh.tube([base,base+Vector((0,-.10,.14)),base+Vector((0,-.27,.22-i*.04))],
                      [(.11,.16),(.073,.12),(.004,.004)],mix(SCARLET,DARK,.46),rings=6,sides=8)
    # The lateral leaves fan out in plan and rise in profile. Their roots
    # follow the final tail segment so the tuft bends with TailRig_5.
    end = Vector(points[-1])
    for lateral in (-1, 1):
        for y, x, length, rise, width in ((.66,.40,.03,.42,.19), (.44,.49,-.28,.67,.22), (.22,.34,-.58,.90,.19)):
            root = end + Vector((0, y, -.40 * y))
            tip = end + Vector((lateral * x, length, rise))
            tail_plume(meshes[-1], root, tip, width, lateral)
    tail_plume(meshes[-1], end + Vector((0,.18,-.08)), end + Vector((0,-.80,1.10)), .21, 0)


def studio(collection):
    scene=bpy.context.scene
    scene.render.engine="CYCLES"
    scene.cycles.device="CPU"
    scene.cycles.samples=24
    scene.cycles.use_denoising=True
    scene.render.threads_mode="FIXED"
    scene.render.threads=2
    scene.render.resolution_x=1500
    scene.render.resolution_y=1100
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.world.use_nodes=True
    background=scene.world.node_tree.nodes.get("Background")
    background.inputs["Color"].default_value=(.18,.25,.29,1)
    background.inputs["Strength"].default_value=.40
    scene.view_settings.look="AgX - Medium High Contrast"
    floor_mat=bpy.data.materials.new("Studio_Backdrop")
    floor_mat.diffuse_color=(.11,.16,.18,1)
    floor_mat.use_nodes=True
    floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(.11,.16,.18,1)
    floor_mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=.85
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0))
    floor=bpy.context.object
    floor.name="StudioFloor"
    floor.data.materials.append(floor_mat)
    for old in list(floor.users_collection): old.objects.unlink(floor)
    collection.objects.link(floor)
    for name,pos,power,color,size in [
        ("Key",(6,8,12),2200,(1,.82,.61),7),
        ("Fill",(-8,3,7),1600,(.54,.76,1),8),
        ("Rim",(2,-9,11),2600,(1,.68,.40),6),
    ]:
        data=bpy.data.lights.new(name,"AREA")
        data.energy=power;data.color=color;data.shape="DISK";data.size=size
        lamp=bpy.data.objects.new(name,data)
        collection.objects.link(lamp);lamp.location=pos
        look_at(lamp,Vector((0,0,2.8)))
    data=bpy.data.cameras.new("ArtV2Camera")
    data.type="ORTHO"
    camera=bpy.data.objects.new("ArtV2Camera",data)
    collection.objects.link(camera)
    scene.camera=camera
    return camera


def inspect_export(glb, expected_rigs):
    """Reload the exported artifact, not just the authoring scene."""
    raw = glb.read_bytes()
    json_size, chunk_type = struct.unpack_from("<II", raw, 12)
    assert chunk_type == 0x4E4F534A, "Missing glTF JSON chunk"
    document = json.loads(raw[20:20 + json_size])
    primitive_count = sum(len(mesh["primitives"]) for mesh in document["meshes"])
    assert primitive_count <= 24, f"Export primitive budget: {primitive_count}"
    source_scene = bpy.context.window.scene
    source_names = {obj: obj.name for obj in source_scene.objects}
    for obj, name in source_names.items():
        obj.name = "Authoring_" + name
    audit_scene = bpy.data.scenes.new("ART_V2_EXPORT_AUDIT")
    bpy.context.window.scene = audit_scene
    meshes_before = set(bpy.data.meshes)
    materials_before = set(bpy.data.materials)
    try:
        bpy.ops.import_scene.gltf(filepath=str(glb))
        bpy.context.view_layer.update()
        objects = list(audit_scene.objects)
        imported_meshes = [obj for obj in objects if obj.type == "MESH"]
        errors, invalid_geometry = [], []
        triangles = degenerate = 0
        for obj in imported_meshes:
            data = obj.data
            data.calc_loop_triangles()
            triangles += len(data.loop_triangles)
            finite_positions = all(math.isfinite(x) for vertex in data.vertices for x in vertex.co)
            finite_normals = all(math.isfinite(x) for vertex in data.vertices for x in vertex.normal)
            usable_normals = all(vertex.normal.length > .5 for vertex in data.vertices)
            collapsed = sum(triangle.area <= 1e-12 for triangle in data.loop_triangles)
            degenerate += collapsed
            if not (finite_positions and finite_normals and usable_normals) or collapsed:
                invalid_geometry.append({"mesh": obj.name, "finite_positions": finite_positions, "finite_normals": finite_normals, "usable_normals": usable_normals, "degenerate_triangles": collapsed})
        if invalid_geometry:
            errors.append("Exported geometry is invalid")
        if not 0 < triangles <= 60000:
            errors.append(f"Export triangle budget: {triangles}")
        semantic_rigs = {}
        for name, expected in expected_rigs.items():
            obj = audit_scene.objects.get(name)
            if obj is None or obj.type != "EMPTY":
                errors.append(f"Missing semantic rig: {name}")
                continue
            position = list(obj.matrix_world.translation)
            parent = obj.parent.name if obj.parent else None
            semantic_rigs[name] = {"position_blender": position, "parent": parent}
            if (Vector(position) - Vector(expected["position"])).length > 1e-4 or parent != expected["parent"]:
                errors.append(f"Semantic transform changed: {name}")
        result = {"method": "Blender glTF export reimport", "triangles": triangles, "mesh_primitives": primitive_count, "mesh_objects": len(imported_meshes), "materials": len(document.get("materials", [])), "degenerate_triangles": degenerate, "invalid_geometry_meshes": invalid_geometry, "semantic_rigs": semantic_rigs, "errors": errors}
        assert not errors, json.dumps(result)
        return result
    finally:
        bpy.context.window.scene = source_scene
        for obj in list(audit_scene.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        for obj, name in source_names.items():
            obj.name = name
        bpy.data.scenes.remove(audit_scene)
        for mesh in set(bpy.data.meshes) - meshes_before:
            bpy.data.meshes.remove(mesh)
        for mat in set(bpy.data.materials) - materials_before:
            bpy.data.materials.remove(mat)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--skip-renders",action="store_true")
    args=parser.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
    OUT.mkdir(parents=True,exist_ok=True);BLEND.parent.mkdir(parents=True,exist_ok=True)
    clear_file()
    bpy.context.preferences.filepaths.save_version=0
    collection=make_collection("DRAGON_ART_V2")
    environment=make_collection("ART_V2_STUDIO")
    root=pivot("DragonRoot",(0,0,0),None,collection)
    for key,value in {"asset_version":"art-v2.2","asset_license":"project-authored","runtime_rig":"rigid-art-v2-preview","forward_axis":"+Y","up_axis":"+Z","reference":"assets/source/art-v2/reference/dragon-v2-turnaround-sheet.png","anatomy":"four-legs-two-wings-continuous-neck-scalloped-membrane","game_compatibility":"preview-only-not-integrated"}.items(): root[key]=value
    skin=material("DragonV2_VertexPBR",.53)
    eye_mat=material("DragonV2_EyeGloss",.22)
    meshes=[]
    def group(name,rig,mat=skin):
        mesh=Mesh(name,rig,collection,mat);meshes.append(mesh);return mesh
    body(group("Dragon_Body",root))
    head_rig=pivot("HeadRig",(0,2.35,4.57),root,collection)
    jaw_rig=pivot("JawRig",(0,2.82,4.30),head_rig,collection)
    eye_rigs=[pivot(f"EyeRig_{label}",(s*.56,3.05,4.82),head_rig,collection) for label,s in (("L",-1),("R",1))]
    make_head(group("Dragon_Head",head_rig),group("Dragon_Jaw",jaw_rig),[group(f"Dragon_Eye_{label}",rig,eye_mat) for label,rig in zip(("L","R"),eye_rigs)])
    for label,s in (("L",-1),("R",1)):
        wing_rig=pivot(f"WingRig_{label}",(s*.68,.42,3.12),root,collection)
        wing(group(f"Dragon_Wing_{label}",wing_rig),s)
        for kind,hind in (("Fore",False),("Hind",True)):
            position=(s*.67,-1.55,2.46) if hind else (s*.68,.74,2.74)
            rig=pivot(f"LegRig_{kind}_{label}",position,root,collection)
            leg(group(f"Dragon_Leg_{kind}_{label}",rig),s,hind)
    parent=root;tail_meshes=[]
    for i,pos in enumerate([(0,-2.28,2.37),(0,-3.34,2.22),(.1,-4.46,2.05),(.25,-5.6,1.96),(.42,-6.72,2.14)],1):
        parent=pivot(f"TailRig_{i}",pos,parent,collection)
        tail_meshes.append(group(f"Dragon_Tail_{i}",parent))
    tail(tail_meshes)
    objects=[mesh.finish() for mesh in meshes]
    bpy.context.view_layer.update()
    triangles=0
    for obj in objects:
        obj.data.calc_loop_triangles();triangles+=len(obj.data.loop_triangles)
        assert all(math.isfinite(v) for vertex in obj.data.vertices for v in vertex.co)
        assert all(math.isfinite(v) for vertex in obj.data.vertices for v in vertex.normal)
    assert triangles <= 25000, f"Authored dragon exceeds the 25k triangle target: {triangles}"
    assert len(objects)<=24
    bpy.ops.object.select_all(action="DESELECT")
    root.select_set(True)
    for child in root.children_recursive: child.select_set(True)
    bpy.context.view_layer.objects.active=root
    glb=OUT/"dragon-v2.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb),export_format="GLB",use_selection=True,export_yup=True,export_materials="EXPORT",export_cameras=False,export_lights=False,export_animations=False,export_extras=True)
    expected_rigs = {obj.name: {"position": list(obj.matrix_world.translation), "parent": obj.parent.name if obj.parent else None} for obj in collection.objects if obj.type == "EMPTY"}
    export_audit = inspect_export(glb, expected_rigs)
    camera=studio(environment)
    views=[
        ("dragon-full",(14,12,15),(0,-1.55,3.0),15.9),
        ("dragon-face",(10,15,8),(0,2.1,4.4),5.6),
        ("dragon-wing",(11,-12,14),(1.5,-.5,3.7),13.5),
    ]
    for name,pos,target,scale in views:
        camera.location=pos;camera.data.ortho_scale=scale;look_at(camera,Vector(target))
        bpy.context.scene.render.filepath=str(OUT/(name+".png"))
        if not args.skip_renders: bpy.ops.render.render(write_still=True)
    name,pos,target,scale=views[0]
    camera.location=pos;camera.data.ortho_scale=scale;look_at(camera,Vector(target))
    bpy.context.scene.render.filepath = "//../../../artifacts/art-v2/dragon-full.png"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            space = area.spaces.active
            space.region_3d.view_perspective = "CAMERA"
            space.shading.color_type = "VERTEX"
            space.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND),check_existing=False)
    bounds=[obj.matrix_world@Vector(corner) for obj in objects for corner in obj.bound_box]
    report={"asset":"dragon-art-v2","blender":bpy.app.version_string,"license":"project-authored","triangles":triangles,"mesh_primitives":len(objects),"materials":2,"authored_scale_plates":sum(mesh.scale_count for mesh in meshes),"bytes":glb.stat().st_size,"gzip_bytes":len(gzip.compress(glb.read_bytes())),"bounds_blender":{"min":[min(p[i] for p in bounds) for i in range(3)],"max":[max(p[i] for p in bounds) for i in range(3)]},"rigs":[obj.name for obj in collection.objects if obj.type=="EMPTY"],"renders":[] if args.skip_renders else [name+".png" for name,*_ in views],"production_integrated":False}
    report["export_audit"] = export_audit
    report["source_tool"] = "Blender"
    report["asset_version"] = root["asset_version"]
    report["reference"] = root["reference"]
    (OUT/"dragon-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("DRAGON_ART_V2_REPORT="+json.dumps(report))


if __name__=="__main__":
    main()
