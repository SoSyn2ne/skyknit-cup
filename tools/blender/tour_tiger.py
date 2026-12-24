"""Storm cub for Dragon Race. Build with Blender 4.5 in background mode.

All parts, colours and feather patterns are authored here, in metres in
Godot coordinates (Y up, nose toward -Z). Pivots carry only translations.
"""
from math import cos, sin, pi, tau, exp
from pathlib import Path

import bpy
from mathutils import Euler, Vector


OUT = Path(__file__).resolve().parents[2] / "godot/art/guardians/tiger.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)

SNOW = "F9FCFF"
PEARL = "F5F7F9"
CREAM = "FFFAEC"
MIST = "DAEAF5"
SILVER = "AEC8E2"
STEEL = "6783A9"
INK = "16213C"
INDIGO = "30456B"
COBALT = "326393"
DUSK = "274E7A"
AZURE = "3AACD2"
CYAN = "38E1EA"
ICE = "B4FFFC"
GOLD = "FFBD4D"
HONEY = "F3933F"
ROSE = "E47B8E"
PINK = "FFA8AA"
RUBY = "A54F6D"


def material(label, rough, metal):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    graph = mat.node_tree
    surface = graph.nodes.get("Principled BSDF")
    surface.inputs["Roughness"].default_value = rough
    surface.inputs["Metallic"].default_value = metal
    paint = graph.nodes.new("ShaderNodeVertexColor")
    paint.layer_name = "Coat"
    graph.links.new(paint.outputs["Color"], surface.inputs["Base Color"])
    return mat


fur = material("M_Dragon_Scale", .59, .0)
plume = material("M_Dragon_Membrane", .4, .12)
glow = material("M_Dragon_Glow", .29, .05)
lamp = glow.node_tree.nodes.get("Principled BSDF")
lamp.inputs["Emission Color"].default_value = (.035, .55, .68, 1.)
lamp.inputs["Emission Strength"].default_value = .42


def to_blender(point):
    x, y, z = point
    return Vector((x, -z, y))


def rgb(color):
    return tuple(c / 255 for c in bytes.fromhex(color)) if isinstance(color, str) else color


def mix(a, b, t):
    t = min(max(t, 0.), 1.)
    return tuple(x + t * (y - x) for x, y in zip(rgb(a), rgb(b)))


def shade(color, factor):
    return tuple(min(max(c * factor, 0.), 1.) for c in rgb(color))


def profile(keys, position):
    """Piecewise Hermite interpolation of a measured cross-section."""
    for i, right in enumerate(keys[1:], 1):
        left = keys[i - 1]
        if right[0] < position and i < len(keys) - 1:
            continue
        before = keys[max(0, i - 2)]
        after = keys[min(i + 1, len(keys) - 1)]
        d = right[0] - left[0]
        t = max(0., min(1., (position - left[0]) / d))
        blend = t*t*(3. - 2.*t)
        return tuple(
            a + (b - a)*blend
            + d*t*(1. - t) * ((1. - t)*(b - p)/(right[0] - before[0])
                              - t*(q - a)/(after[0] - left[0]))
            for p, a, b, q in zip(before[1:], left[1:], right[1:], after[1:])
        )


parts = []


class Part:
    def __init__(self, name, origin, parent=None, surface=fur):
        self.origin = Vector(origin)
        self.name = name
        self.parent = parent
        self.surface = surface
        self.vertices = []
        self.faces = []
        self.colors = []
        self.materials = []
        self.slots = [surface]
        if parent:
            parent.children.append(self)
        self.children = []
        parts.append(self)

    def vertex(self, p, color):
        self.vertices.append(to_blender(Vector(p) - self.origin))
        self.colors.append((*rgb(color), 1.))
        return len(self.vertices) - 1

    def polygon(self, *vertices):
        self.faces.append(vertices)
        if self.surface not in self.slots:
            self.slots.append(self.surface)
        self.materials.append(self.slots.index(self.surface))

    def bridge(self, aa, bb):
        """Join two consistently oriented cross-sections, including end caps."""
        for i in range(max(len(aa), len(bb))):
            if len(aa) == 1:
                self.polygon(aa[0], bb[i], bb[i-1])
            elif len(bb) == 1:
                self.polygon(aa[i-1], aa[i], bb[0])
            else:
                self.polygon(aa[i-1], aa[i], bb[i], bb[i-1])

    def egg(self, center, radii, color, rot=(0., 0., 0.), n=12, stacks=None):
        orientation = Euler(rot).to_matrix()
        center = Vector(center)
        size = Vector(radii)
        rows = stacks or n//2
        previous = None
        for j in range(rows+1):
            angle = pi*(j/rows - .5)
            h = sin(angle)
            radial = cos(angle)
            row = []
            for i in range(1 if j in (0, rows) else n):
                a = tau*i/n
                unit = Vector((sin(a)*radial, h, cos(a)*radial))
                tint = color(unit) if callable(color) else shade(color, .974 + .026*h)
                row.append(self.vertex(center + orientation @ (unit * size), tint))
            if previous:
                self.bridge(previous, row)
            previous = row

    def sweep(self, path, radii, colors, sides=10, width=(1., 0., 0.), flat=1.):
        """Sweep a closed tapered form, transporting the previous section frame."""
        p = list(map(Vector, path))
        axis = Vector(width)
        previous = None
        for i, (point, radius) in enumerate(zip(p, radii)):
            tangent = (p[min(len(p)-1, i+1)] - p[max(i-1, 0)]).normalized()
            across = tangent.cross(axis).normalized()
            axis = across.cross(tangent).normalized()
            spread = flat[i] if isinstance(flat, list) else flat
            color = colors[i] if isinstance(colors, list) else colors
            row = []
            for k in range(1 if radius == 0 else sides):
                a = tau*k/sides
                ray = axis*cos(a) + across*sin(a)*spread
                tint = color(i, ray) if callable(color) else shade(color, .965 + .035*ray.y)
                row.append(self.vertex(point + ray*radius, tint))
            if previous:
                self.bridge(previous, row)
            elif radius:
                self.polygon(*reversed(row))
            previous = row
        if radii[-1]:
            self.polygon(*row)

    def bake(self):
        mesh = None
        if self.faces:
            mesh = bpy.data.meshes.new(self.name)
            mesh.from_pydata(self.vertices, [], self.faces)
            mesh.update()
            assert not mesh.validate(verbose=True), self.name
            for entry in self.slots:
                mesh.materials.append(entry)
            paint = mesh.color_attributes.new(name="Coat", type="BYTE_COLOR", domain="POINT")
            for vert, tint in zip(paint.data, self.colors):
                vert.color_srgb = tint
            for poly, slot in zip(mesh.polygons, self.materials):
                poly.material_index = slot
                poly.use_smooth = True
        self.obj = bpy.data.objects.new(self.name, mesh)
        self.obj["source"] = "project-authored"
        self.obj["guardian"] = "storm-white-tiger"
        if self.parent:
            self.obj.parent = self.parent.obj
        self.obj.location = to_blender(self.origin - (self.parent.origin if self.parent else Vector()))
        bpy.context.collection.objects.link(self.obj)


root = Part("DragonRoot", (0, 0, 0))
body = Part("StormCub", (0, 0, 0), root)

# Cervical arch, rib cage, tucked waist and rounded haunches. The dark coat bands
# are part of the surface itself. Extra stations follow the edge of each stripe.
body_rows = [
    (-1.76, .31, .36, .4), (-1.48, .24, .72, .82), (-1.16, .17, .91, 1.),
    (-.77, .08, 1.02, 1.12), (-.27, .024, 1.04, 1.12), (.15, .015, .93, 1.01),
    (.66, .064, .84, .9), (1.15, .052, .91, .895), (1.48, .045, .91, .83),
    (1.8, .039, .745, .685), (2.11, .064, .45, .415), (2.245, .105, .18, .17),
]
bands = [(-.76, .125, 1.68), (-.27, .088, 1.15), (.153, .13, 1.86),
         (.59, .092, 1.35), (1., .128, 1.88), (1.48, .096, 1.42), (1.84, .08, 1.71)]
stations = [(-1.76, 0, 0, 0), (-1.48, 0, 0, 0), (-1.17, 0, 0, 0)]
for z, w, fall in bands:
    for strip in [-1.2, -1., .04, 1., 1.2]:
        stations.append((z, w, fall, strip))
stations += [(2.11, 0, 0, 0), (2.245, 0, 0, 0)]
previous = [body.vertex((0, .31, -1.79), SNOW)]
for z, width, fall, strip in stations:
    row = []
    for k in range(32):
        a = tau*k/32.
        side = abs(sin(.5*a)) * 2.
        t = min(1., side/fall) if width else 1.
        along = z + width*strip*(1. - .81*t*t)
        if width:
            along += .118*sin(3.*side + z*.58)*sin(a*.5) - .066*side
        middle, rx, ry = profile(body_rows, along)
        point = (-sin(a)*rx, middle + cos(a)*ry, along)
        color = mix(MIST, CREAM, side*.7)
        if abs(strip) <= 1. and width:
            color = mix(mix(INK, INDIGO, t), color, (t - .88)/.12)
        row.append(body.vertex(point, color))
    body.bridge(previous, row)
    previous = row
body.bridge(previous, [body.vertex((0, .11, 2.28), SNOW)])

# The head is sculpted from an oval muzzle, wide cheekbones and a low brow.
head = Part("HeadRig", (0, .74, -1.02), body)
head_rows = [
    (-.119, -1.63, .24, .35), (-.07, -1.63, .61, .64), (.04, -1.626, .94, .84),
    (.28, -1.57, 1.32, 1.085), (.52, -1.47, 1.51, 1.217), (.79, -1.386, 1.588, 1.296),
    (1.108, -1.338, 1.56, 1.335), (1.52, -1.315, 1.495, 1.26),
    (1.86, -1.286, 1.362, 1.11), (2.15, -1.27, 1.132, .908),
    (2.34, -1.287, .82, .672), (2.461, -1.302, .46, .377), (2.49, -1.31, .225, .185),
]


def dome(a, h, gap=0.):
    offset, width, depth = profile(head_rows, h)
    return Vector((sin(a)*(width + gap), h, offset + cos(a)*(depth + gap)))


previous = [head.vertex((0, -.13, -1.61), CREAM)]
heights = [x[0] for x in head_rows]
for y in sorted(heights + [(a + b)*.5 for a, b in zip(heights, heights[1:])]):
    row = []
    for k in range(44):
        a = tau*k/44
        point = dome(a, y)
        side = abs(sin(a))
        belly = mix(CREAM, MIST, (y - .46 - .25*side)/.74)
        coat = mix(belly, SNOW, .47*max(0., -cos(a)))
        row.append(head.vertex(point, coat))
    head.bridge(previous, row)
    previous = row
head.bridge(previous, [head.vertex((0, 2.503, -1.31), MIST)])


def ink_patch(coords, color=INDIGO, gap=.023):
    """Patch at precise head latitudes, ordered from low to high."""
    previous = None
    for a, h, width in coords:
        row = [head.vertex(dome(a + width*j, h, gap), color) for j in (-1., 0., 1.)]
        if previous:
            for k in (0, 1):
                head.polygon(previous[k], previous[k+1], row[k+1], row[k])
        previous = row


# Crown and nape stripes wrap around a continuous skull, including the rear view.
ink_patch([(pi, 1.70, .01), (pi, 1.80, .066), (pi, 1.925, .084), (pi, 2.06, .10),
           (pi, 2.20, .125), (pi, 2.31, .145), (pi, 2.40, .175), (pi, 2.47, .23),
           (pi, 2.49, .23)], INK)
ink_patch([(0., 1.18, .008), (0., 1.37, .09), (0., 1.62, .125), (0., 1.85, .099),
           (0., 2., .078), (0., 2.155, .078), (0., 2.3, .084), (0., 2.42, .069),
           (0., 2.46, .015)], INK)

def mirrored(side, coords):
    return [(a*side, y, width) for a, y, width in coords]


for s, side in [(-1, "L"), (1, "R")]:
    # Distinct forehead "king" markings and sharply tapered nape stripes.
    for base in [1.92, 2.205]:
        ink_patch(mirrored(s, [(pi-.09, base-.06, .055), (pi-.145, base-.03, .133),
                               (pi-.24, base+.011, .192), (pi-.337, base+.061, .137),
                               (pi-.512, base+.14, .015)]), INK)
    for alpha, top in [(1.33, 1.68), (1.13, 2.08), (.88, 2.36)]:
        ink_patch(mirrored(s, [(alpha, top-.605, .013), (alpha-.112, top-.42, .065),
                               (alpha-.28, top-.246, .135), (alpha-.48, top-.159, .144),
                               (alpha-.609, top-.108, .108), (alpha-.654, top-.03, .059),
                               (alpha-.677, top, .013)]))
    # A small ruff in staggered locks, under a round fur-edged ear.
    for j in range(3):
        y = .985 - .242*j
        wide = 1.95 - .122*j
        head.sweep([(s*1.07, y+.15, -1.27), (s*1.392, y+.058, -1.286),
                    (s*(wide-.306), y, -1.352), (s*(wide-.135), y+.039, -1.24),
                    (s*wide, y+.115, -1.078)], [.42, .34, .224, .108, .0],
                   [MIST, SNOW, CREAM, CREAM, SNOW], 12, width=(0., 1., .0), flat=1.56)
    for base, delta in [(1.47, .0), (1.145, .07), (.799, .121)]:
        ink_patch(mirrored(s, [(2.106+delta, base-.19, .011), (2.011+delta, base-.117, .094),
                               (1.931+delta, base-.07, .147), (1.794+delta, base-.025, .192),
                               (1.673+delta, base+.04, .227), (1.57+delta, base+.126, .151),
                               (1.492+delta, base+.172, .024)]), INK, .031)
    ear = Part("Ear_"+side, (s*1.027, 1.88, -1.055), head)
    ear.egg((s*1.262, 2.201, -1.0), (.528, .641, .302), INK, (0., -s*.42, -s*.58), 18)
    ear.egg((s*1.305, 2.222, -1.223), (.421, .521, .161), PEARL, (0., -s*.423, -s*.58), 18)
    ear.egg((s*1.336, 2.238, -1.312), (.318, .417, .112), ROSE, (0., -s*.43, -s*.58), 16)
    ear.egg((s*1.355, 2.228, -1.362), (.257, .308, .08), PINK, (0., -s*.43, -s*.58), 14)
    ear.egg((s*1.155, 2.272, -.743), (.275, .341, .045), SNOW, (0., -s*.41, -s*.58), 16)
    for j in range(2):
        ear.sweep([(s*1.152, 1.955, -1.306), (s*(1.216+.106*j), 2.084, -1.384),
                   (s*(1.174+.222*j), 2.281-.076*j, -1.485)],
                  [.13, .117, .0], CREAM, 8, width=(1., 0., 0.), flat=.923)

    # One continuous corneal shell. The iris and pupil have distinct centres
    # but share a convex surface. No intersecting colour masks as the eye turns.
    pivot = Vector((s*.815, 1.192, -2.453))
    eye = Part("Eye_"+side, pivot, Part("EyeRig_"+side, pivot, head))
    basis = Euler((0., -s*.403, 0.)).to_matrix()
    def lens(x, y, gap=0.):
        h = max(0., 1. - (x/.44)**2 - ((y-.016)/.506)**2)**.5
        return pivot + basis @ Vector((x, y, -.041-.317*h-gap))

    rings = [
        (.0, .016, .44, .506, INK),
        (.0, .016, .429, .495, INK),
        (.0, .01, .401, .454, INK),
        (.0, .008, .392, .441, SNOW),
        (-s*.03, .022, .357, .421, SNOW),
        (-s*.031, .022, .35, .414, "153F65"),
        (-s*.035, .031, .343, .399, AZURE),
        (-s*.037, .046, .327, .374, CYAN),
        (-s*.041, .072, .311, .326, CYAN),
        (-s*.042, .077, .303, .319, "0A1429"),
        (-s*.04, .075, .207, .217, "101831"),
        (-s*.038, .072, .108, .105, "0D152F"),
    ]
    previous = [eye.vertex(pivot + basis @ Vector((0., .016, .29)), INK)]
    for cx, cy, width, height, color in rings:
        row = []
        for i in range(32):
            angle = tau*i/32.
            x = cx + width*sin(angle)
            y = cy + height*cos(angle)
            pigment = mix("103462", color, -.04 - 3.31*y) if color in (AZURE, CYAN) else color
            if color == SNOW:
                pigment = mix("F4FCFF", INK, (.055 + y)*5.4)
            row.append(eye.vertex(lens(x, y), pigment))
        eye.bridge(previous, row)
        previous = row
    eye.bridge(previous, [eye.vertex(lens(-s*.038, .072), "101831")])
    for x, y, rx, ry, hue in [(-s*.066-.095, .211, .111, .114, "FFFFFF"),
                              (-s*.037+.123, -.084, .049, .055, "FFFFFF"),
                              (-s*.053-.121, -.241, .048, .024, ICE)]:
        outer = [eye.vertex(lens(x+rx*sin(tau*j/18.), y+ry*cos(tau*j/18.), .009), hue)
                 for j in range(18)]
        eye.bridge(outer, [eye.vertex(lens(x, y, .014), hue)])

    head.sweep([(s*.531, 1.763, -2.372), (s*.628, 1.837, -2.312),
                (s*.735, 1.856, -2.268), (s*.843, 1.852, -2.215),
                (s*.965, 1.814, -2.132), (s*1.044, 1.735, -2.089)],
               [.0, .039, .067, .071, .052, .0], INDIGO, 10, (0., 1., 0.))

    # Broad cream whisker pads with rosy cheeks and curved, dark tapering whiskers.
    head.egg((s*.317, .57, -2.612), (.439, .365, .355), CREAM, (0., -s*.18, .0), 20)
    head.egg((s*1.085, .663, -2.276), (.273, .103, .061), PINK, (.0, -s*.681, .0), 14)
    for x, y in [(.37, .606), (.469, .544), (.574, .625)]:
        z = -2.612 - .355*max(0., 1.-((x-.317)/.439)**2 - ((y-.57)/.365)**2)**.5
        head.egg((s*x, y, z-.009), (.029, .03, .024), STEEL, n=8)
    for j in range(3):
        path = []
        for k in range(8):
            t = k/7
            x = .561+t*(1.275 - j*.156)
            y = .571 - .077*j + t*(.225-.168*j) + .064*sin(pi*t)
            z = -2.843 + j*.026 + .589*t*t
            path.append((s*x, y, z))
        head.sweep(path, [.019, .019, .018, .017, .014, .01, .006, 0.], INDIGO,
                   sides=6, width=(0., 1., 0.))
    # Arcs of the soft kitten smile follow both whisker pads.
    path = []
    for k in range(11):
        u = k/10
        x = .023 + .389*u
        y = .518 - .144*sin(u*pi*.91) - .052*u
        z = -2.61 - .355*max(0., 1.-((x-.317)/.439)**2 - ((y-.57)/.365)**2)**.5 - .007
        path.append((s*x, y, z))
    head.sweep(path, [.025]*9 + [.019, .0], INK, 7, (0., 1., 0.))

jaw = Part("JawRig", (0, .368, -2.355), head)
# Keep the jaw shell in the head batch. The empty pivot is also useful for FX.
head.egg((0, .348, -2.51), (.475, .341, .373), CREAM, n=16)
head.sweep([(0., .745, -2.925), (0., .629, -2.93), (0., .532, -2.882), (0., .475, -2.829)],
           [.029, .034, .03, .019], INK, 8)
head.sweep([(0., .594, -2.925), (0., .628, -2.94), (0., .743, -2.937),
            (0., .808, -2.917), (0., .835, -2.901)], [.026, .091, .198, .169, .053],
           [RUBY, RUBY, ROSE, PINK, PINK], sides=16, flat=.764)
head.egg((-.037, .791, -3.036), (.068, .019, .017), "FFE3D7", n=10)
Part("AccessorySocket_Head", (0, 2.375, -1.823), head)
Part("AccessorySocket_Back", (0, 1.072, .117), body)

# Wrist and elbow loops, compact four-toed snow paws, and rear hocks with pale
# pink pads. Their origins let the forelegs reach ahead and the hindlegs fold.
for s, side in [(-1, "L"), (1, "R")]:
    arm = Part("Arm_"+side, (s*.776, -.047, -.685), body)
    arm.sweep([(s*x, y, z) for x, y, z in [
        (.664, .335, -.794), (.764, .06, -.701), (.866, -.243, -.6),
        (.937, -.34, -.589), (.973, -.388, -.623), (1.019, -.48, -.72),
        (1.047, -.52, -.777), (1.085, -.627, -.9), (1.122, -.725, -1.075),
        (1.112, -.87, -1.282), (1.084, -.957, -1.421)]],
        [.248, .407, .391, .386, .38, .38, .367, .338, .29, .316, .204],
        [MIST, SNOW, SILVER, INK, INDIGO, INDIGO, MIST, PEARL, MIST, SNOW, SNOW], 14)
    arm.egg((s*1.122, -.927, -1.412), (.394, .347, .378), SNOW, n=14)
    for i in range(4):
        offset = (i - 1.5)
        arm.egg((s*(1.122+.178*offset), -1.012+.034*abs(offset), -1.67+.065*abs(offset)),
                (.147, .177, .158), CREAM, (.12, -s*offset*.18, 0.), 10)
    arm.egg((s*1.122, -1.254, -1.413), (.205, .045, .152), ROSE, n=10)

    hind = Part("Paw_"+side, (s*.672, -.181, 1.042), body)
    hind.sweep([(s*x, y, z) for x, y, z in [
        (.525, .141, .699), (.646, .04, 1.), (.828, -.126, 1.23), (.857, -.216, 1.313),
        (.925, -.346, 1.474), (.944, -.416, 1.526), (.966, -.512, 1.651),
        (.996, -.604, 1.792), (1.036, -.664, 1.892), (1.058, -.686, 1.935),
        (1.071, -.756, 2.09), (1.057, -.793, 2.262)]],
        [.296, .485, .519, .512, .488, .461, .41, .354, .312, .311, .328, .243],
        [SNOW, MIST, MIST, INDIGO, INK, SILVER, MIST, MIST, INDIGO, INK, MIST, SNOW], 14)
    hind.egg((s*1.05, -.811, 2.288), (.395, .417, .296), PEARL, n=16)
    hind.egg((s*1.05, -.903, 2.547), (.218, .146, .044), ROSE, n=12)
    for i in range(4):
        offset = i - 1.5
        toe = Vector((s*(1.051 + .162*offset), -.58-.054*abs(offset), 2.432-.049*abs(offset)))
        hind.egg(toe, (.122, .164, .151), SNOW, n=10)
        hind.egg(toe + Vector((0., .005, .126)), (.081, .094, .035), PINK, n=10)

# Kingfisher blue band and hammered gold medallion.
body.egg((0, .282, -.973), (1.102, 1.047, .625), DUSK, (.597, 0., 0.), 28)
body.egg((0, .315, -1.033), (1.119, 1.008, .641), AZURE, (.597, 0., 0.), 28)
body.egg((0, -.471, -1.689), (.286, .286, .134), HONEY, n=18)
body.egg((0, -.471, -1.754), (.263, .268, .116), GOLD, n=18)
body.egg((0, -.471, -1.833), (.186, .189, .061), INDIGO, n=16)
body.surface = glow
body.egg((0, -.471, -1.886), (.116, .127, .036), CYAN, n=10)
body.surface = fur

# Five articulated arcs form the ringed tail. Segment ends overlap at the joints
# so a sharp bank never opens the seam. The final section curls upward.
def tail_curve(t):
    return Vector((.196*sin(pi*2.05*t) + .71*t*t,
                   .09 - .652*sin(pi*t*.865) + .494*t**4,
                   1.74 + 3.85*t - .311*t**5))


def radius(t):
    return .247 - .044*t + .067*exp(-((t-.892)/.11)**2)


parent = body
for i in range(5):
    start = i/5
    tip = (i+1)/5
    tail = Part(f"TailRig_{i+1}", tail_curve(start), parent)
    ticks = [start + f*.2 for f in (-.072, .048, .276, .345, .662, .735, 1., 1.07)]
    colors = [PEARL, PEARL, MIST, INDIGO, INK, MIST, PEARL, PEARL]
    sizes = [radius(t) for t in ticks]
    if i == 4:
        colors[-3:] = [INK, INK, INDIGO]
        sizes[-2:] = [.146, .0]
    tail.sweep([tail_curve(t) for t in ticks], sizes, colors, 14)
    parent = tail
Part("AccessorySocket_Tail", tail_curve(.834) + Vector((0, .221, 0)), parent)

# A raised wrist carries the long outer flight feathers. Each curved lance is
# closed around its shaft; the silver facets, ink bands and electric flash
# wrap right around the leading edge and can be seen from above and below.
for s, side in [(-1, "L"), (1, "R")]:
    def p(x, y, z):
        return Vector((s*x, y, z))

    wing = Part("WingRig_"+side, p(.758, .445, -.029), body, plume)
    wing.sweep([p(.66, .418, -.027), p(1.02, .731, -.073), p(1.396, .95, -.07),
                p(1.84, 1.178, -.122), p(2.28, 1.428, -.177), p(2.693, 1.631, -.243),
                p(3.082, 1.806, -.276), p(3.511, 1.858, -.213), p(4.021, 1.886, -.083),
                p(4.38, 1.862, .001), p(4.752, 1.786, .19)],
               [.266, .413, .479, .454, .399, .332, .277, .241, .177, .088, .0],
               [INDIGO, STEEL, SILVER, SNOW, SNOW, MIST, SILVER, SNOW, SNOW, ICE, ICE],
               14, (0., 1., 0.), flat=1.38)

    def feather(base, bend, tip, width, layer, tilt, tone, flare=0.):
        if layer == 0:
            steps = [.0, .175, .345, .46, .57+flare, .605+flare, .678+flare,
                     .704+flare, .808, .914, 1.]
            colors = [STEEL, SILVER, PEARL, SNOW, MIST, INDIGO, DUSK, CYAN, ICE, SNOW, SNOW]
            radii = [.35, .719, .913, 1., 1., .998, .901, .873, .704, .37, .0]
        elif layer == 1:
            steps = [0., .186, .336, .493, .605, .718, .812, .92, 1.]
            colors = [MIST, SNOW, SILVER, STEEL, INDIGO, COBALT, AZURE, CYAN, ICE]
            radii = [.33, .691, .91, 1., .945, .818, .65, .347, .0]
        else:
            steps = [.0, .224, .419, .65, .791, .931, 1.]
            colors = [STEEL, SILVER, MIST, PEARL, SNOW, CREAM, SNOW]
            radii = [.33, .79, 1., .945, .732, .379, .0]
        previous = None
        for index, (u, ratio, color) in enumerate(zip(steps, radii, colors)):
            centre = base*(1.-u)**2 + 2.*u*(1.-u)*bend + tip*(u*u)
            tangent = ((bend-base)*(1.-u) + (tip-bend)*u).normalized()
            spread = Vector((-s*tangent.z, tilt, s*tangent.x)).normalized()
            normal = tangent.cross(spread).normalized()
            spread = normal.cross(tangent)
            row = []
            for k in range(8 if ratio else 1):
                a = tau*k/8
                w = width*ratio
                d = (1. + .116*cos(a))*w*cos(a)
                h = sin(a)*w*(.4 if layer else .26)
                tint = shade(color, tone*(.907 + .094*abs(sin(a))))
                if k in (2, 6):
                    tint = mix(tint, SNOW, .167)
                row.append(wing.vertex(centre + spread*d + normal*h, tint))
            if previous:
                wing.bridge(previous, row)
            else:
                wing.polygon(*reversed(row))
            previous = row

    flight_feathers = [
        ((3.118, 1.69, -.173), (4.875, 2.025, -.1), (5.869, 1.755, .324), .396, -.23),
        ((2.98, 1.651, -.061), (4.906, 1.89, .226), (5.878, 1.192, .918), .436, -.36),
        ((2.758, 1.536, .028), (4.58, 1.797, .576), (5.576, .757, 1.645), .475, -.43),
        ((2.606, 1.47, .152), (4.243, 1.548, 1.07), (5.132, .415, 2.291), .482, -.41),
        ((2.235, 1.339, .173), (3.756, 1.253, 1.41), (4.444, .239, 2.771), .512, -.37),
        ((2.033, 1.242, .083), (3.067, 1.074, 1.687), (3.678, .121, 3.036), .531, -.25),
        ((1.731, 1.045, .069), (2.504, .865, 1.752), (2.834, .053, 3.087), .505, -.167),
        ((1.489, .954, .119), (1.886, .671, 1.673), (2.116, .021, 2.816), .51, -.19),
        ((1.076, .667, .167), (1.331, .55, 1.272), (1.509, -.038, 2.357), .498, -.15),
    ]
    for i, (a, b, c, width, slope) in enumerate(flight_feathers):
        feather(p(*a), p(*b), p(*c), width, 0, slope, 1. - (i%2)*.047,
                .034 if i in (0, 2, 5, 7) else -.035)
    for i, (a, b, c, width, slope) in enumerate(flight_feathers):
        start, knee, end = p(*a), p(*b), p(*c)
        rise = p(0, .21-.007*i, -.02)
        second = start.lerp(end, .59) + rise
        second.y += .136 if i < 5 else .044
        feather(start + rise*.29, start.lerp(knee, .636) + rise*1.25,
                second, width*.814, 1, slope-.09, 1. - (i%2)*.045)
        shorter = start.lerp(end, .382) + rise*1.532
        shorter.y += .086 if i < 4 else .066
        feather(start + rise*1.17, start.lerp(knee, .347) + rise*2.311,
                shorter, width*.71, 2, slope, 1.)
    for i in range(3):
        factor = 1.-i*.145
        feather(p(.697, .689, -.182+i*.18), p(1.256, 1.346-i*.126, -.132+i*.17),
                p(2.081*factor, 1.461-i*.346, .016+i*.537), .282, 2, -.245, 1.)
    # Inlaid storm flash follows the leading edge of the upper coverts.
    wing.surface = glow
    wing.sweep([p(1.186, .956, -.606), p(1.428, 1.072, -.66), p(1.785, 1.268, -.661),
                p(2.193, 1.489, -.674), p(2.546, 1.646, -.676), p(2.793, 1.742, -.644)],
               [.0, .024, .053, .047, .034, .0], [AZURE, CYAN, ICE, ICE, CYAN, AZURE],
               sides=8, width=(0., 1., 0.), flat=1.08)
    Part("WingTip_"+side, p(*flight_feathers[0][2]), wing)


for segment in parts:
    segment.bake()

OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True,
                          export_vertex_color="ACTIVE", export_animations=False, export_extras=True,
                          export_cameras=False, export_lights=False)
print("EXPORTED", OUT, "parts", len(parts), "vertices", sum(len(p.vertices) for p in parts))
