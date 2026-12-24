"""Festival ferry of the Frost Citadel, handmade for Dragon Sky Race.

Blender 4.5 background script. Origin at the aerostat envelope centre.
Coordinates are in Godot metres with the show face toward +Z and Y up.
"""
from math import sin, cos, pi, tau, ceil, hypot
from pathlib import Path
import json
import struct

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
GLB = ROOT / "godot/art/frost/balloon.glb"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_balloon"
WINE, BERRY, RED, ROSE = "730B2C", "A80A32", "CC1638", "E53847"
INK, NAVY, LAPIS = "171845", "28316B", "3B5198"
GOLD, LEMON, BRASS, CORD = "FDAE32", "FFE06F", "AE6226", "73432D"
OAK, PLANK, WALNUT, SNOW = "AC552C", "D07836", "572938", "FFECD4"
GLOW, AMBER = "FFEEA1", "FFB439"
PROFILE = [
    (-25., 4.8), (-23., 6.1), (-20., 8.8), (-17., 12.1), (-14., 15.),
    (-10., 17.85), (-6., 19.7), (-2., 20.74), (2., 21.), (6., 20.77),
    (10., 19.5), (14., 17.04), (17., 13.6), (19., 10.3),
    (21., 6.32), (21.6, 3.25), (21.89, .76)]
GORES = 16
STEP = tau/GORES
VERTICES, FACES, COLORS = [], [], []


def vertex(p):
    x, y, z = p
    VERTICES.append((x, -z, y))
    return len(VERTICES)-1


def face(idx, paint):
    FACES.append(idx)
    COLORS.append(paint)


def quad(points, color):
    face([vertex(p) for p in points], color)


def revolve(x, z, rows, n=8, ratio=1.):
    """Stack radial profiles for brass fittings, cabin sills and planking."""
    last = None
    for y, r, color in rows:
        ring = [vertex((x+r*sin(tau*(i-.5)/n), y, z+ratio*r*cos(tau*(i-.5)/n))) for i in range(n)]
        if last:
            for i in range(n):
                face([last[i-1], last[i], ring[i], ring[i-1]], color)
        else:
            face(ring[::-1], color)
        last = ring
    face(last, rows[-1][2])


def rod(a, b, radius, color, sides=5):
    direction = (Vector(b)-Vector(a)).normalized()
    u = direction.orthogonal().normalized()
    v = direction.cross(u)
    section = [radius*(u*cos(i*tau/sides)+v*sin(i*tau/sides)) for i in range(sides)]
    bottom, top = [[vertex(Vector(p)+q) for q in section] for p in [a, b]]
    for i in range(sides):
        face([bottom[i-1], bottom[i], top[i], top[i-1]], color)
    face(bottom[::-1], color)
    face(top, color)


def hull(angle, y, lift=0.):
    """Lobed silk surface, shared by the stitched motifs and golden edging."""
    radius = PROFILE[-1][1]
    for (a, lo), (b, hi) in zip(PROFILE, PROFILE[1:]):
        if y <= b:
            radius = lo+(hi-lo)*(y-a)/(b-a)
            break
    bulge = .984+.016*cos(GORES*angle)
    r = radius*bulge+lift
    return (r*sin(angle), y, r*cos(angle))


def flourish(azimuth):
    """Gold snowflake embroidery wrapped around the individual silk lobes."""
    def point(u, v, lift=.31):
        return hull(azimuth+u/20., .48+v, lift)

    def stroke(p, q, width, color, lift):
        dx, dy = q[0]-p[0], q[1]-p[1]
        length = hypot(dx, dy)
        hx = -dy*width*.5/length
        hy = dx*width*.5/length
        count = ceil(length/.94)
        last = None
        for i in range(count+1):
            x, y = p[0]+dx*i/count, p[1]+dy*i/count
            pair = [point(x-hx, y-hy, lift), point(x+hx, y+hy, lift)]
            if last:
                quad([last[0], pair[0], pair[1], last[1]], color)
            last = pair

    for i in range(6):
        a = tau*i/6

        def xy(p, q):
            return (p*cos(a)+q*sin(a), q*cos(a)-p*sin(a))

        stroke(xy(0., .5), xy(0., 8.13), .81, GOLD, .29)
        stroke(xy(-.11, .5), xy(-.11, 8.13), .31, LEMON, .334)
        for side in [-1, 1]:
            stroke(xy(0., 4.), xy(side*2.08, 6.3), .57, LEMON, .327)
            stroke(xy(0., 5.9), xy(side*1.18, 7.17), .41, GOLD, .32)
        stroke(xy(0., 2.8), xy(2.42, 1.4), .38, LEMON, .38)
        quad([point(*xy(0., 7.22), .4), point(*xy(.78, 8.06), .4),
              point(*xy(0., 9.31), .4), point(*xy(-.78, 8.06), .4)], LEMON)
    quad([point(0., -1.29, .48), point(1.19, 0., .48), point(0., 1.29, .48),
          point(-1.19, 0., .48)], SNOW)


def silk():
    for gore in range(GORES):
        start = (gore-.5)*STEP
        crimson = gore % 4 != 2
        reds = [BERRY, RED, RED, BERRY] if gore % 2 == 0 else [WINE, BERRY, BERRY, WINE]
        blues = [INK, NAVY, LAPIS, INK]
        for j in range(4):
            a = start+STEP*j/4
            b = a+STEP/4
            for (y, _), (h, _) in zip(PROFILE, PROFILE[1:]):
                tint = (reds if crimson else blues)[j]
                if h <= -17 or y >= 14:
                    tint = blues[j] if crimson else reds[j]
                quad([hull(a, y), hull(b, y), hull(b, h), hull(a, h)], tint)
            # Two rows of scalloped gold valance sweeping down from the crown
            # and mirrored at the throat. Same tessellation as the fabric.
            for seam in [-1, 1]:
                def petal(angle, k):
                    fold = (1.+cos(GORES*angle))*.5
                    edge = 14.-fold*3.17 if seam == 1 else -17.+fold*4.6
                    return hull(angle, edge+seam*k, .19)
                for low, high, color in [(-.56, .27, GOLD), (.27, .63, LEMON), (.63, 1.25, BRASS)]:
                    p = [petal(a, low), petal(b, low), petal(b, high), petal(a, high)]
                    quad(p if seam > 0 else p[::-1], color)
                edge_y = 14. if seam > 0 else -17.
                # Braid caps never collapse at the top of a fixed point.
                if j in [1, 2]:
                    qa = hull(a, edge_y+seam*.32, .094)
                    qb = hull(b, edge_y+seam*.32, .094)
                    q = [petal(a, .29), petal(b, .29), qb, qa]
                    quad(q if seam > 0 else q[::-1], NAVY if crimson else RED)
        # A fine seam across each raised silk section.
        for (y, _), (h, _) in zip(PROFILE, PROFILE[1:]):
            delta = .0095
            quad([hull(start-delta, y, .16), hull(start+delta, y, .16),
                  hull(start+delta, h, .16), hull(start-delta, h, .16)], GOLD)
    for i in range(4):
        flourish(tau*i/4)
    revolve(0., 0., [(21.41, 4.57, BRASS), (21.87, 4.62, GOLD), (22.09, 3.76, LEMON),
                      (22.97, 1.46, NAVY), (23.21, 1.31, BRASS), (24.13, 1.03, GOLD),
                      (24.99, .334, LEMON), (26.21, .081, GOLD)], 16)
    revolve(0., 0., [(-26.74, 4.39, BRASS), (-26.34, 4.93, GOLD), (-25.4, 4.83, NAVY),
                      (-25.1, 5.09, GOLD), (-24.44, 5.19, LEMON)], 16)
    revolve(0., 0., [(-27.7, 2.4, GLOW), (-26.61, 3.31, AMBER)], 12)


def streamer(x, y, z, length, width, handedness):
    """A long forked swallowtail caught in the same breeze as the bridge."""
    last = None
    for i in range(10):
        t = i/9
        row = []
        for u in [-1., -.78, 0., .78, 1.]:
            row.append((x+length*(.14*sin(7.*t)+.77*t)+.45*width*t*u,
                        y-length*(.74*t+.061*sin(9*t))+u*width+2.*(1.-abs(u))*t**5,
                        z+handedness*(.29*sin(11*t+u*.8)+t*length*.26)))
        if last:
            for j in range(4):
                quad([last[j], row[j], row[j+1], last[j+1]], [GOLD, BERRY, RED, GOLD][j])
        last = row


def lantern(x, z, y):
    revolve(x, z, [(y, .32, BRASS), (y+.28, .46, GOLD), (y+1.56, .69, GLOW),
                    (y+1.82, .77, BRASS), (y+2.16, .17, GOLD)], 6)


def ferry():
    # The carved walnut hull and swept prow reach beyond the blue roof.
    revolve(0., 0., [(-43.67, 2.67, WALNUT), (-43.13, 4.72, OAK), (-42.87, 5.22, BRASS),
                      (-42.53, 5.69, GOLD), (-42.2, 6.1, OAK), (-41.99, 6.34, PLANK),
                      (-41.64, 6.81, OAK), (-41.35, 7.19, PLANK), (-40.53, 7.93, WALNUT),
                      (-40.12, 8.1, GOLD), (-39.91, 8.07, PLANK)], 12, .699)
    revolve(0., 0., [(-40., 5.32, WALNUT), (-39.74, 5.42, BRASS), (-39.54, 5.16, OAK),
                      (-36.1, 5.16, AMBER), (-35.72, 5.57, WALNUT), (-35.23, 6.09, NAVY),
                      (-34.81, 6.02, GOLD), (-33.87, 3.81, NAVY), (-33.38, 2.41, LAPIS),
                      (-33.04, 1.96, GOLD)], 8, .72)
    revolve(0., 0., [(-45.86, .17, GOLD), (-45.07, 1.44, AMBER),
                      (-44.18, 1.17, GOLD), (-43.1, .76, BRASS)], 8)
    for j in range(8):
        a = tau*(j-.5)/8
        x, z = 5.15*sin(a), 3.71*cos(a)
        rod((x, -40., z), (x, -35.55, z), .39, WALNUT, 6)
        rod((x, -39.46, z), (x, -38.88, z), .45, GOLD, 6)
        k = j*tau/8
        u, v = 4.83*sin(k), 3.5*cos(k)
        rod((u, -39.9, v), (u, -35.77, v), .136, OAK)
        u, v = 7.36*sin(a), 5.03*cos(a)
        # Shared attachment points at the lantern posts and lower truss.
        rod((u, -39.98, v), (u, -37.21, v), .21, BRASS)
        rod((u, -37.48, v), (4.79*sin(a), -25.32, 4.79*cos(a)), .12, CORD, 4)
        rod((4.79*sin(a), -25.32, 4.79*cos(a)), (16.8*sin(a), -11.28, 16.8*cos(a)), .123, GOLD, 4)
        if j % 2 == 1:
            lantern(u, v, -37.72)
    for j in range(16):
        a, b = tau*(j-1.)/16, tau*j/16
        x, z = 7.36*sin(a), 5.03*cos(a)
        nx, nz = 7.36*sin(b), 5.03*cos(b)
        rod((x, -40., z), (x, -37.76, z), .122, OAK, 4)
        for y, r, tint in [(-38.94, .084, BRASS), (-37.74, .132, GOLD)]:
            rod((x, y, z), (nx, y, nz), r, tint, 5)
    for side in [-1, 1]:
        streamer(side*6.69, -37.82, side*1.91, 9.2, .82, side)
        streamer(4.56, -25.52, side*1.89, 10.63, .79, side)
        for j in range(4):
            a = pi*(j-1.5)/6
            x, z = 11.93*sin(a), 11.93*cos(a)*side
            rod((x, -17., z), (x, -19.2, z), .117, BRASS)
            for u in [-1., 1.]:
                quad([(x, -19.14, z), (x+u*.97, -19.14, z),
                      (x+u*.81, -21.33, z), (x, -22.4, z)], GOLD if u > 0 else LEMON)


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    silk()
    ferry()
    geo = bpy.data.meshes.new("Winter embassy ferry")
    geo.from_pydata(VERTICES, [], FACES)
    geo.update()
    assert not geo.validate(verbose=True)
    obj = bpy.data.objects.new("Aurora aerostat", geo)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    groups = [("Silk", .68, .041), ("Gilding", .4, .38), ("Walnut", .77, .01), ("Firelight", .29, .04)]
    for title, rough, metal in groups:
        paint = bpy.data.materials.new("Aurora · " + title)
        paint.use_nodes = True
        # The gold hem of each pennant is visible from below and above.
        paint.use_backface_culling = title not in ["Silk", "Gilding"]
        tree = paint.node_tree
        surface = tree.nodes["Principled BSDF"]
        surface.inputs["Roughness"].default_value = rough
        surface.inputs["Metallic"].default_value = metal
        if title == "Firelight":
            surface.inputs["Emission Color"].default_value = (1., .393, .033, 1.)
            surface.inputs["Emission Strength"].default_value = 2.4
        tint = tree.nodes.new("ShaderNodeVertexColor")
        tint.layer_name = "Paint"
        tree.links.new(tint.outputs["Color"], surface.inputs["Base Color"])
        geo.materials.append(paint)
    layer = geo.color_attributes.new(name="Paint", type="BYTE_COLOR", domain="CORNER")
    for poly, tint in zip(geo.polygons, COLORS):
        if tint in [GOLD, LEMON, BRASS]:
            poly.material_index = 1
        elif tint in [OAK, WALNUT, PLANK, CORD]:
            poly.material_index = 2
        elif tint in [GLOW, AMBER]:
            poly.material_index = 3
        c = tuple(v/255. for v in bytes.fromhex(tint))
        for i in poly.loop_indices:
            layer.data[i].color_srgb = (*c, 1.)
    geo.calc_loop_triangles()
    for tri in geo.loop_triangles:
        assert tri.area > 1e-7, ("degenerate", [VERTICES[i] for i in tri.vertices])
    assert len(geo.loop_triangles) < 18000
    QA.mkdir(parents=True, exist_ok=True)
    GLB.parent.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"frost_balloon.blend"), compress=True)
    result = bpy.ops.export_scene.gltf(filepath=str(GLB), export_format="GLB", export_yup=True,
                                       export_cameras=False, export_lights=False)
    assert result == {"FINISHED"}


def verify():
    data = GLB.read_bytes()
    signature, version, size, n = struct.unpack_from("<4sIII", data)
    assert signature == b"glTF" and version == 2 and len(data) == size
    gltf = json.loads(data[20:20+n])
    assert len(gltf["nodes"]) == len(gltf["meshes"]) == 1
    assert not ({"matrix", "scale", "translation", "rotation"} & set(gltf["nodes"][0]))
    primitives = gltf["meshes"][0]["primitives"]
    assert len(gltf["materials"]) == len(primitives) == 4
    assert gltf["materials"][3].get("emissiveFactor", [0])[0] > .8
    triangles = 0
    vertices = []
    for p in primitives:
        a = gltf["accessors"][p["attributes"]["POSITION"]]
        v = gltf["bufferViews"][a["bufferView"]]
        assert a["componentType"] == 5126 and a["type"] == "VEC3"
        assert "COLOR_0" in p["attributes"] and p.get("mode", 4) == 4
        offset = 28+n+v.get("byteOffset", 0)+a.get("byteOffset", 0)
        for i in range(a["count"]):
            vertices.append(struct.unpack_from("<fff", data, offset+i*v.get("byteStride", 12)))
        triangles += gltf["accessors"][p["indices"]]["count"]//3
    bounds = [[round(min(d), 3), round(max(d), 3)] for d in zip(*vertices)]
    assert 70. < bounds[1][1]-bounds[1][0] < 74.
    assert 41. < bounds[0][1]-bounds[0][0] < 44.
    assert 41. < bounds[2][1]-bounds[2][0] < 44.
    assert triangles < 18000
    result = dict(bytes=size, triangles=triangles, draws=len(primitives), bounds_xyz=bounds)
    (QA/"geometry.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print("VERIFIED", result, flush=True)


if __name__ == "__main__":
    export()
    verify()
