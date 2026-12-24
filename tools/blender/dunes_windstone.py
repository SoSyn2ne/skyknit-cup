"""Original sandstone for Star Dunes. Godot metres, looking down -Z.

The bridge follows its own soffit, spring and bedding lines. Its walls carry
deep tafoni under the two hard beds, including on the return face. The other
outcrops share the mineral colours but have different erosion profiles.
"""
import json
from math import cos, exp, pi, sin, tau
from pathlib import Path
from random import Random
from struct import unpack_from

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'godot/art/dunes'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_windstone'
# Full width, depth, buried toe, height above ground and triangle budget.
SPECS = {
    'arch': (286, 94, -22, 207, 112000),
    'stack': (122, 93, -14, 234, 25000),
    'fin': (74, 88, -11, 173, 25000),
    'ochre': (28, 21, -3, 24, 2000),
}


def pigment(code):
    return tuple(((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(code))


PLUM, IRON, BRICK, RED, CLAY, PEACH, DUST, MAUVE = map(pigment, (
    '633549', '8d3d3e', 'ac4c40', 'c75e43', 'dc7951', 'eb9364', 'efa36f', 'a55459'))

# Height fraction, profile radius and mineral. Paired, closely spaced levels
# cut sharp shelves into the softer sandstone. The neck under the widest lip
# is sampled more closely to carry the alveoli.
TABLE = [
    (0, 1.12, PLUM), (.084, 1, IRON), (.15, .94, CLAY), (.161, .91, PEACH),
    (.17, .82, MAUVE), (.21, .80, RED), (.31, .72, BRICK), (.36, .74, CLAY),
    (.372, .72, RED), (.39, .65, IRON), (.48, .70, CLAY), (.502, .67, MAUVE),
    (.52, .57, IRON), (.59, .59, RED), (.65, .62, CLAY), (.657, .67, PEACH),
    (.678, .68, BRICK), (.69, .61, MAUVE), (.714, .60, BRICK), (.74, .63, RED),
    (.756, .64, BRICK), (.768, .66, RED), (.781, .67, RED), (.795, .70, BRICK),
    (.81, .72, MAUVE), (.821, .76, IRON), (.83, .81, IRON), (.849, .94, CLAY),
    (.865, .95, PEACH), (.875, .92, RED), (.887, .88, MAUVE), (.895, .85, IRON),
    (.91, .88, RED), (.927, .89, CLAY), (.943, .84, PEACH), (.956, .71, MAUVE),
    (.965, .64, CLAY), (.977, .63, RED), (.991, .57, CLAY), (1, .41, PEACH)]

BLADE = [
    (0, 1.15, IRON), (.075, 1, BRICK), (.145, .88, MAUVE), (.19, .88, CLAY),
    (.21, .78, RED), (.232, .72, IRON), (.29, .69, BRICK), (.37, .61, CLAY),
    (.383, .60, PEACH), (.41, .52, RED), (.44, .46, MAUVE), (.58, .46, BRICK),
    (.593, .52, CLAY), (.616, .55, PEACH), (.638, .53, IRON), (.661, .46, MAUVE),
    (.71, .45, RED), (.759, .42, BRICK), (.79, .38, IRON), (.805, .4, CLAY),
    (.82, .39, PEACH), (.835, .34, RED), (.86, .31, BRICK), (.92, .3, CLAY),
    (.93, .32, PEACH), (.952, .31, RED), (.98, .24, CLAY), (1, .15, DUST)]

SHARD = [
    (0, 1, IRON), (.25, 1, BRICK), (.38, .87, RED), (.48, .8, MAUVE),
    (.59, .83, CLAY), (.64, .8, PEACH), (.71, .65, BRICK), (.83, .6, RED),
    (.92, .56, CLAY), (1, .29, PEACH)]


def mix(a, b, t):
    return a + (b - a) * t


def surface(x, knots):
    """Softened straight segments keep breaks in the cliff silhouette."""
    for (x0, a), (x1, b) in zip(knots, knots[1:]):
        if x < x1:
            u = max(0., (x - x0) / (x1 - x0))
            return mix(a, b, mix(u, u*u*(3 - 2*u), .36))
    return knots[-1][1]


class Rock:
    def __init__(self, name):
        self.name = name
        self.points, self.faces, self.colors = [], [], []

    def point(self, x, y, z, mineral, value=1., shade=0.):
        i = len(self.points)
        self.points.append((x, y, z))
        # Deep cuts lose the orange skylight and retain a little violet bounce.
        self.colors.append(tuple(min(1., max(.004, value * mix(c, p, shade)))
                                 for c, p in zip(mineral, PLUM)) + (1.,))
        return i

    def strip(self, a, b):
        for i in range(len(a)):
            j = i - 1
            self.faces.extend(((a[j], a[i], b[i]), (a[j], b[i], b[j])))

    def cap(self, row, center):
        for i in range(len(row)):
            self.faces.append((row[i-1], row[i], center))

    def fit(self):
        width, depth, toe, height, budget = SPECS[self.name]
        assert len(self.faces) <= budget, (self.name, len(self.faces))
        # Separate slopes about zero keep the origin at the flight line and
        # preserve the ground plane despite the asymmetrical crowns.
        scales = [(low/min(a), high/max(a)) for a, low, high in
                  zip(zip(*self.points), (-width/2, toe, -depth/2), (width/2, height, depth/2))]
        self.points = [tuple(v * scale[v > 0] for v, scale in zip(p, scales)) for p in self.points]


def cavity(dx, dy):
    """A steep-walled scoop with a jagged undercut at the upper rim."""
    rr = dx*dx + dy*dy*(1.18 if dy < 0 else .88)
    return max(0., 1. - rr**1.6) ** 1.3


def outcrop(rock, seed, profile, n, origin, size, lean, yaw, grade):
    """Loft an angular, fissured buttress. Size gives two radii and height."""
    cx, root, cz = origin
    rx, height, rz = size
    rng = Random(seed)
    phase, twist = rng.uniform(0, tau), rng.uniform(-.17, .17)
    facets = rng.uniform(2.65, 4.6)
    # A discontinuous, inclined seam of holes follows the underside of the
    # upper shelf. Cells are sized in angle around the neck and height fraction.
    hollows = []
    if profile is TABLE:
        angle = -pi + rng.uniform(.05, .35)
        while angle < pi:
            r = rng.uniform(.06, .22)
            if rng.random() > .21:
                hollows.append((angle, rng.uniform(.775, .801), r, rng.uniform(.014, .036)))
            angle += r*1.7 + .058
    prev = []
    for t, radius, mineral in profile:
        row = []
        x0 = cx + lean[0]*t + rx*.053*sin(phase + t*6)
        z0 = cz + lean[1]*t + rz*.042*cos(phase - t*8)
        for i in range(n):
            a = -pi + tau*i/n
            u, v = cos(a), -sin(a)
            # Uneven fracture lines continue down adjacent beds, breaking
            # into isolated notches rather than grooves of constant depth.
            vein = a + .036*sin(11*t+phase) + .052*t
            split = max(0., cos(5*vein + phase))**24 * (.48 + .5*sin(6*t+3*a+phase))
            split += .57*max(0., cos(9*vein-phase))**21
            pit = 0.
            if .73 < t < .84:
                for c, h, w, d in hollows:
                    if abs(a-c) < w:
                        pit = max(pit, cavity((a-c)/w, (t-h)/d))
            chip = max(0., sin(12*a + phase + 2*t))**9
            flake = rng.uniform(-1., 1.)
            weather = .076*sin(3*a+phase+2*t) + .037*cos(8*a-3*t) + .016*flake
            weather -= .15*split + .23*pit + .046*chip
            f = radius * (1. + weather) / (abs(u)**facets + abs(v)**facets)**(1./facets)
            angle = yaw + twist*t
            x = x0 + f*(rx*u*cos(angle) - rz*v*sin(angle))
            z = z0 + f*(rz*v*cos(angle) + rx*u*sin(angle))
            warp = grade*u + .009*sin(a*4+phase+t*6) + .006*cos(7*a+5*t)
            y = root + height*(t + min(1., t*7)*warp - .027*chip*t**12)
            value = .99 + .08*flake + .089*sin(7*a+phase+t) - .28*split - .53*pit
            row.append(rock.point(x, y, z, mineral, value, .23*split + .59*pit))
        if prev:
            rock.strip(prev, row)
        else:
            rock.cap(row[::-1], rock.point(x0, root, z0, IRON))
        prev = row
    rock.cap(prev, rock.point(x0, root+height*1.008, z0, DUST))


# Surveyed in the front elevation. The spring rises towards the broken eastern
# pinnacle. The soffit flattens out above the open passage, then dives into
# the haunches well outside the racing corridor.
SOFFIT = [(-112, 54), (-82, 66), (-71, 87), (-61, 105), (-51, 121), (-36, 130),
          (-18, 136), (7, 138), (26, 135), (44, 129), (57, 117), (69, 99),
          (81, 77), (112, 66)]
SPRING = [(-112, 139), (-81, 142), (-37, 146), (-9, 151), (22, 152),
          (60, 158), (91, 157), (112, 163)]
# Absolute heights above the spring and shelf projections in metres.
BEDS = [
    (0, 1, RED), (1.1, 2.5, CLAY), (2.3, 4.4, PEACH), (4, 4.8, RED),
    (5.5, 4.2, MAUVE), (6.5, 2.3, BRICK), (7.3, .1, IRON), (9.4, -.7, RED),
    (11.3, -1, RED), (13.1, -1.2, BRICK), (14.7, -1, BRICK), (16.4, -.4, MAUVE),
    (17.8, .2, BRICK), (19.4, 1, IRON), (20.2, 2.6, IRON), (21, 4.5, BRICK),
    (22, 6.4, CLAY), (23.6, 7.7, PEACH), (24.8, 7.3, CLAY), (26, 6.8, RED),
    (27.5, 5.5, MAUVE), (28, 3, IRON), (29.6, 2.4, RED), (30.9, 2, BRICK),
    (32, 2.4, MAUVE), (33.5, 3.1, RED), (34.5, 4.5, CLAY), (36, 4.8, PEACH),
    (37.1, 3.7, RED), (38.7, 1.5, MAUVE), (39.6, -2, BRICK), (42, -3, RED),
    (43.2, -3.6, CLAY), (44.5, -5, PEACH), (46, -9, CLAY), (47.2, -13, DUST)]


def fault_map(seed):
    rng = Random(seed)
    cells = []
    for low, high, bed in [(-108, -55, 13), (-43, 23, 13), (46, 91, 13),
                           (-85, -29, 30.8), (12, 44, 30.8), (74, 111, 30.8)]:
        x = low
        while x < high:
            radius = rng.uniform(1.6, 5.8) if bed == 13 else rng.uniform(1.3, 3.)
            cells.append((x, bed + rng.uniform(-1., 1.), radius, .6 + radius*.85))
            x += radius*2 + rng.uniform(.35, 2.)
    return cells


def span(rock):
    """Closed cross-sections swept from the west pier to the east one."""
    cells = {1: fault_map(416), -1: fault_map(846)}
    rng = Random(611)
    prev = []
    for k in range(181):
        x = -112 + 224*k/180
        sill, bed = surface(x, SOFFIT), surface(x, SPRING)
        crest = 2.1*sin(.076*x) + 1.5*sin(.173*x) - 3*max(0., cos(.29*x))**5
        path = []
        for side in (1, -1):
            wall = []
            depth = 27 + 2.3*sin(.045*x+side) + 1.75*cos(.11*x-side) + 2.8*abs(x/112)
            # The flared edge turns under the roof into darker laminae.
            layers = [(mix(sill-bed, 0, t), lip, tone) for t, lip, tone in [
                (0, -10, BRICK), (.04, -7.4, RED), (.105, -5.7, CLAY), (.17, -4.8, IRON),
                (.21, -6.3, BRICK), (.28, -5.8, RED), (.37, -4, RED), (.42, -3.6, BRICK),
                (.47, -4.5, IRON), (.56, -3, MAUVE), (.66, -2.8, RED), (.71, -2, CLAY),
                (.79, -1.8, RED), (.9, -2.3, BRICK), (.95, -1.2, IRON)]]
            for h, lip, mineral in layers + BEDS:
                rise = max(0., h / 47.2)
                wave = .82*sin(.14*x + .055*h) + .44*sin(.38*x - .04*h)
                y = bed + h + wave + side*1.2 + rise**3 * crest
                u = x + 1.3*sin(.076*h + .061*x) + .6*sin(.27*x + .09*h)
                joint = .86*max(0., cos(.258*u+side))**39 + .53*max(0., sin(.56*u-side))**19
                joint *= .62 + .35*sin(.033*x + .15*h)
                scoop = 0.
                if 6 < h < 35:
                    for xc, yc, rx, ry in cells[side]:
                        if abs(x-xc) < rx:
                            scoop = max(scoop, cavity((x-xc)/rx, (h-yc)/ry))
                flake = rng.uniform(-1., 1.)
                relief = 1.4*wave + .48*flake + .57*cos(.7*x+.09*h)
                z = side*(depth + lip + relief - 5.7*joint - 7.6*scoop)
                value = 1 + .071*flake - .32*joint - .55*scoop + .052*wave
                wall.append(rock.point(u, y, z, mineral, value, .19*joint + .63*scoop))
            path.append(wall)
        front, back = path

        def traverse(start, end, n, roof):
            result = []
            for j in range(1, n):
                t = j/n
                px, py, pz = (mix(a, b, t) for a, b in zip(rock.points[start], rock.points[end]))
                ridge = sin(t*pi)
                chisel = sin(x*.19 + pz*.16) + .39*sin(x*.53 - .5*pz)
                cut = max(0., cos(.31*x + .24*chisel))**10
                py += ridge*((1.7 if roof else 4.2) + chisel + 1.2*cut)
                color = PEACH if roof else RED
                value = 1. + .13*chisel - .35*cut - (.14 if not roof else 0)
                result.append(rock.point(px, py, pz, color, value, .35*cut))
            return result

        row = front + traverse(front[-1], back[-1], 11, True)
        row += back[::-1] + traverse(back[0], front[0], 22, False)
        if prev:
            rock.strip(row, prev)
        center = (x, (sill+bed+42)/2, 0, RED)
        if k == 0:
            rock.cap(row, rock.point(*center))
        elif k == 180:
            rock.cap(row[::-1], rock.point(*center))
        prev = row


def sculpt(name):
    r = Rock(name)
    if name == 'arch':
        span(r)
        # Left abutment, split eastern face and overlapping fluted spurs.
        outcrop(r, 33, TABLE, 96, (-94, -22, -2), (34, 201, 33), (-3, 2), -.04, .018)
        outcrop(r, 81, TABLE, 100, (95, -22, 3), (32, 224, 32), (4, -6), .16, .024)
        outcrop(r, 126, BLADE, 60, (-117, -14, 11), (20, 159, 28), (-4, 5), -.24, .028)
        outcrop(r, 29, BLADE, 56, (115, -18, 17), (20, 198, 22), (9, 1), -.12, .049)
        outcrop(r, 87, TABLE, 68, (119, -19, -16), (19, 220, 21), (5, 2), .32, .025)
        outcrop(r, 31, BLADE, 44, (-85, -17, -23), (18, 151, 19), (-5, 0), .16, -.03)
        for i, (x, z, w, h, d, lean) in enumerate([
                (-93, 27, 18, 133, 12, 7), (-80, 30, 11, 81, 14, 3),
                (-72, 13, 12, 62, 16, -2), (-123, -13, 14, 96, 24, -4),
                (91, 28, 15, 116, 14, -9), (77, 22, 11, 75, 15, -5),
                (100, -27, 23, 86, 15, 3), (87, -32, 18, 57, 12, 6)]):
            outcrop(r, i+55, BLADE, 32, (x, -13, z), (w, h, d), (lean, 1), i*.39, .044)
    elif name == 'stack':
        # A hoodoo with a projecting western cap and a narrow subsidiary tooth.
        outcrop(r, 77, TABLE, 86, (9, -14, 1), (39, 245, 33), (-26, -6), -.27, -.037)
        outcrop(r, 44, BLADE, 59, (36, -13, -11), (24, 171, 24), (-8, 5), -.31, -.044)
        outcrop(r, 21, TABLE, 48, (-11, -12, 21), (24, 135, 23), (-10, -7), .24, .021)
        outcrop(r, 45, BLADE, 40, (19, -11, 22), (19, 106, 15), (5, 2), -.39, .033)
        outcrop(r, 14, BLADE, 40, (-26, -11, -15), (17, 98, 16), (-8, -4), .14, -.027)
        outcrop(r, 38, SHARD, 29, (30, -9, -22), (24, 47, 17), (5, 2), .25, -.081)
    elif name == 'fin':
        # Narrow windswept prow, cleft nearly to the base, with a sloping lee.
        outcrop(r, 13, BLADE, 80, (-9, -11, 3), (23, 184, 27), (31, -14), -.16, .067)
        outcrop(r, 85, BLADE, 64, (-16, -9, -17), (17, 151, 20), (21, -11), .32, .052)
        outcrop(r, 34, TABLE, 56, (5, -11, 18), (17, 105, 21), (14, -4), .65, .064)
        outcrop(r, 39, BLADE, 46, (-17, -10, 21), (14, 88, 17), (8, 6), -.44, -.072)
        outcrop(r, 24, SHARD, 32, (17, -8, -17), (17, 54, 24), (7, -4), .19, .092)
    else:
        outcrop(r, 29, SHARD, 27, (-4, -3, -2), (8, 26, 7), (-2, 2), .1, .12)
        outcrop(r, 31, SHARD, 22, (6, -3, 2), (7, 19, 6), (1, -2), .41, -.087)
        outcrop(r, 92, SHARD, 18, (-2, -2, 6), (6, 10, 4), (2, 1), .31, -.054)
        outcrop(r, 71, SHARD, 16, (5, -2, -6), (6, 8, 4), (1, -1), .24, .06)
    r.fit()
    return r


def measure(name, xyz, faces):
    import numpy as np

    w, d, y0, y1, limit = SPECS[name]
    bounds = np.array([xyz.min(axis=0), xyz.max(axis=0)])
    assert np.allclose(bounds, [[-w/2, y0, -d/2], [w/2, y1, d/2]], atol=.001)
    assert 0 < len(faces) <= limit and faces.min() >= 0 and faces.max() < len(xyz)
    triangles = xyz[faces]
    a, b, c = triangles.transpose(1, 0, 2)
    area = np.linalg.norm(np.cross(b-a, c-a), axis=1) * .5
    assert area.min() > 1.e-7, (name, area.min())
    info = dict(bounds=bounds.tolist(), triangles=len(faces), limit=limit,
                minimum_area=float(area.min()), vertices=len(xyz))
    if name == 'arch':
        # A conservative check of every triangle's projection along the whole
        # flight axis, including lateral overhangs between neighbouring samples.
        left, low, _ = triangles.min(axis=1).T
        right, high, _ = triangles.max(axis=1).T
        gap = np.maximum(left, -right)
        width = gap[(low <= 110) & (high >= 4)].min()
        roof = low[gap <= 46].min()
        assert width > 46 and roof > 110, (width, roof)
        info.update(minimum_half_width=float(width), minimum_roof=float(roof))
    return info


def audit(path, count):
    """Read positions and triangles from the exported GLB in engine axes."""
    import numpy as np

    data = path.read_bytes()
    magic, version, size, length, kind = unpack_from('<4sIII4s', data)
    assert magic == b'glTF' and version == 2 and size == len(data) and kind == b'JSON'
    doc = json.loads(data[20:20+length])
    assert len(doc['nodes']) == len(doc['meshes']) == 1
    assert not {'translation', 'rotation', 'scale', 'matrix'}.intersection(doc['nodes'][0])
    assert not doc.get('images')
    part, = doc['meshes'][0]['primitives']
    attrs = part['attributes']
    assert {'POSITION', 'NORMAL', 'COLOR_0'} <= attrs.keys()

    def unpack(index):
        acc = doc['accessors'][index]
        view = doc['bufferViews'][acc['bufferView']]
        offset = 28 + length + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
        dtype = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2', 5121: 'u1'}[acc['componentType']])
        n = {'VEC3': 3, 'SCALAR': 1}[acc['type']]
        return np.ndarray((acc['count'], n), dtype, data, offset,
                          strides=(view.get('byteStride', dtype.itemsize*n), dtype.itemsize))

    xyz = unpack(attrs['POSITION'])
    faces = unpack(part['indices']).reshape(-1, 3)
    assert len(faces) == count
    info = measure(path.stem, xyz, faces)
    return dict(info, bytes=size, surfaces=1, vertex_color=True)


def export(rock, material):
    import bpy
    import numpy as np

    mesh = bpy.data.meshes.new(rock.name)
    mesh.from_pydata([(x, -z, y) for x, y, z in rock.points], [], rock.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    paint = mesh.color_attributes.new(name='Iron', type='BYTE_COLOR', domain='POINT')
    paint.data.foreach_set('color', np.asarray(rock.colors, dtype=np.float32).ravel())
    mesh.polygons.foreach_set('use_smooth', np.ones(len(rock.faces), dtype=np.bool_))
    mesh.set_sharp_from_angle(angle=.81)
    mesh.materials.append(material)
    obj = bpy.data.objects.new(rock.name, mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART / (rock.name + '.glb')
    status = bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
                                      use_selection=True, export_yup=True,
                                      export_lights=False, export_cameras=False)
    assert 'FINISHED' in status
    return obj, audit(path, len(rock.faces))


def main():
    import bpy

    ART.mkdir(exist_ok=True, parents=True)
    QA.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    material = bpy.data.materials.new('Sienna and ironstone')
    material.use_nodes = True
    material.use_backface_culling = True
    tree = material.node_tree
    vertex = tree.nodes.new('ShaderNodeVertexColor')
    vertex.layer_name = 'Iron'
    surface_node = tree.nodes['Principled BSDF']
    surface_node.inputs['Roughness'].default_value = .88
    tree.links.new(vertex.outputs['Color'], surface_node.inputs['Base Color'])
    report = {}
    for name, x in zip(SPECS, (0, 229, 345, 416)):
        obj, report[name] = export(sculpt(name), material)
        # Space the source sculptures apart only after their individual export.
        obj.location.x = x
        print('PASS', name, report[name], flush=True)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_windstone.blend'))
    (QA/'glb-audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
