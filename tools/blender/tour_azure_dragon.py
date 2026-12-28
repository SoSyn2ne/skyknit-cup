"""Starlight Azure Dragon, the 4th World Tour guardian. Build with Blender 4.5 -b -P.

Authored in metres in Godot flight coordinates (+Y up, -Z forward, +X right).
Uses pure project-authored geometry, three shared PBR vertex-color materials,
and preserves every articulated rig pivot and accessory socket required by
guardian.gd, regalia.gd, and starwings.gdshader.
"""
from functools import lru_cache
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
from mathutils import Euler, Vector as V


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "godot/art/guardians/azure_dragon.glb"
BLEND_OUT = ROOT / "assets/source/characters/starlight-azure-dragon.blend"
bpy.ops.wm.read_factory_settings(use_empty=True)


def make_surface(name, roughness, metallic=0.0, specular=0.32):
    mat = bpy.data.materials.new("M_Dragon_" + name)
    mat.use_nodes = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Specular IOR Level"].default_value = specular
    vc = tree.nodes.new("ShaderNodeVertexColor")
    vc.layer_name = "Paint"
    tree.links.new(vc.outputs["Color"], bsdf.inputs["Base Color"])
    return mat


SCALES = make_surface("Scale", 0.48, 0.06, 0.34)
FIN_MEMBRANE = make_surface("Membrane", 0.36, 0.14, 0.42)
# Keep eyes glossy and non-emissive so vertex-painted iris + catchlights read
# crisply in both Forward+ and WebGL 2 without additive washout.
EYE_GLASS = make_surface("Glow", 0.18, 0.0, 0.62)

# Celestial jade, sapphire, pearl and starlight gold palette (luminous for night & daylight courses)
DEEP = "153A75"
SAPPHIRE = "2164B5"
AZURE = "258CD4"
CERULEAN = "32B4E8"
JADE = "2FDCC5"
AQUA = "7CF7EA"
MIST = "CCF7FC"
PEARL = "F2FCFF"
AMBER = "E09226"
GOLD = "FFCC52"
STAR = "FFF4B2"
INK = "0E142E"
IRIS_DARK = "124685"
IRIS_BRIGHT = "27D3E3"
IRIS_GLOW = "A4FFF7"
BLUSH = "FF8DA8"
MOUTH = "6E2447"
WHITE = "FFFDF8"
SIDES = [(-1, "L"), (1, "R")]
parts = []


@lru_cache(None)
def rgb(hex_color):
    return tuple(c / 255.0 for c in bytes.fromhex(hex_color))


def fade(a, b, t):
    t = max(0.0, min(1.0, t))
    ca = rgb(a) if isinstance(a, str) else a
    cb = rgb(b) if isinstance(b, str) else b
    return tuple(x + (y - x) * t for x, y in zip(ca, cb))


def xyz(p):
    return (p[0], -p[2], p[1])


def bezier(points, t):
    a, b, c, d = points
    r = 1.0 - t
    return a * (r ** 3) + b * (3.0 * t * r * r) + c * (3.0 * t * t * r) + d * (t ** 3)


class Part:
    def __init__(self, name, pivot=(0.0, 0.0, 0.0), parent=None, surface=SCALES):
        self.name = name
        self.pivot = V(pivot)
        self.parent = parent
        self.surface = surface
        self.nodes = []
        self.faces = []
        self.colors = []
        parts.append(self)

    def vertex(self, p, col, light=1.0):
        self.nodes.append(xyz(V(p) - self.pivot))
        c = rgb(col) if isinstance(col, str) else col
        self.colors.append(tuple(min(1.0, x * light) for x in c) + (1.0,))
        return len(self.nodes) - 1

    def join(self, a, b):
        if len(a) == 1:
            for i in range(len(b)):
                self.faces.append((a[0], b[i], b[i - 1]))
        elif len(b) == 1:
            for i in range(len(a)):
                self.faces.append((a[i - 1], a[i], b[0]))
        else:
            for i in range(len(a)):
                self.faces.append((a[i - 1], a[i], b[i], b[i - 1]))

    def oval(self, center, size, col, rot=(0.0, 0.0, 0.0), n=16):
        c, r, m = V(center), V(size), Euler(rot).to_matrix()
        end = n // 2
        last = []
        for j in range(end + 1):
            theta = pi * (j / end - 0.5)
            row = []
            for k in range(n if 0 < j < end else 1):
                a = tau * k / n
                v = V((cos(a) * cos(theta), sin(theta), -sin(a) * cos(theta)))
                color = col(v) if callable(col) else col
                row.append(self.vertex(c + m @ (v * r), color, 0.955 + 0.045 * v.y))
            if last:
                self.join(last, row)
            last = row

    def loft(self, points, radii, paint, n=12, width=(1.0, 0.0, 0.0)):
        path = [V(p) for p in points]
        w_ref = V(width)
        last = []
        for i, (p, r) in enumerate(zip(path, radii)):
            tangent = (path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]).normalized()
            ref = w_ref
            if abs(tangent.dot(ref.normalized())) > 0.94:
                ref = V((0.0, 1.0, 0.0)) if abs(tangent.y) < 0.8 else V((1.0, 0.0, 0.0))
            across = tangent.cross(ref).normalized()
            along = across.cross(tangent).normalized()
            w, h = r if isinstance(r, tuple) else (r, r)
            ring = []
            for k in range(n if (w and h) else 1):
                a = tau * k / n
                ca, sa = cos(a), sin(a)
                pt = p + along * (w * ca) + across * (h * sa)
                color = paint(i, ca, sa) if callable(paint) else paint
                ring.append(self.vertex(pt, color))
            if last:
                self.join(last, ring)
            last = ring

    def vane(self, points, scale, palette, axis=(1.0, 0.0, 0.0), thickness=0.28, n=10):
        """Sculpted cloud-fin / celestial vane with graceful curved profile."""
        stops = (0.0, 0.08, 0.24, 0.45, 0.66, 0.83, 0.94, 1.0)
        section = (0.0, 0.52, 0.92, 1.0, 0.86, 0.56, 0.24, 0.0)
        path = [bezier(tuple(map(V, points)), t) for t in stops]
        radii = [(scale * d, scale * thickness * d) for d in section]
        root_c, mid_c, tip_c = palette

        def color(j, u, v):
            t = stops[j]
            base = fade(root_c, mid_c, min(1.0, t * 1.85)) if t < 0.62 else fade(mid_c, tip_c, (t - 0.62) / 0.38)
            return tuple(c * (1.04 - 0.13 * abs(u)) for c in base)

        self.loft(path, radii, color, n, axis)

    def build(self):
        mesh = None
        if self.nodes:
            mesh = bpy.data.meshes.new(self.name)
            mesh.from_pydata(self.nodes, [], self.faces)
            assert not mesh.validate(verbose=True), self.name
            mesh.update()
            mesh.materials.append(self.surface)
            attr = mesh.color_attributes.new(name="Paint", type="BYTE_COLOR", domain="POINT")
            for d, c in zip(attr.data, self.colors):
                d.color_srgb = c
            for face in mesh.polygons:
                face.use_smooth = True
        self.obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(self.obj)
        self.obj["source"] = "project-authored"
        self.obj["guardian"] = "azure-dragon"
        if self.parent:
            self.obj.parent = self.parent.obj
        self.obj.location = xyz(self.pivot - (self.parent.pivot if self.parent else V()))


# ---------------------------------------------------------------------------
# 1. Body (DragonRoot) - Sinuous, sleek Eastern celestial dragon torso
# ---------------------------------------------------------------------------
body = Part("DragonRoot")


def body_paint(j, u, v):
    # Note: along=(+X), across=(-Y/+Y depending on tangent). Tangent points -Z,
    # so cross((-Z), (+X)) = (0, -1, 0): v > 0 is belly (-Y), v < 0 is dorsal (+Y).
    if v > 0.42:
        # Ribbed pale pearl-jade belly plates
        band = 0.08 * sin(j * 2.15)
        return fade(MIST, PEARL, min(1.0, (v - 0.42) * 2.2 + band))
    if v < -0.58:
        return fade(SAPPHIRE, DEEP, min(1.0, (-v - 0.58) * 2.4))
    return fade(SAPPHIRE, CERULEAN, (v + 0.58) / 1.0)


body.loft(
    [
        (0.0, -0.06, 1.98),
        (0.0, -0.02, 1.58),
        (0.0, 0.03, 1.08),
        (0.0, 0.04, 0.52),
        (0.0, 0.02, -0.08),
        (0.0, 0.09, -0.62),
        (0.0, 0.28, -1.04),
        (0.0, 0.56, -1.24),
        (0.0, 0.85, -1.30),
        (0.0, 1.08, -1.33),
    ],
    [
        0.0,
        (0.46, 0.48),
        (0.76, 0.78),
        (0.92, 0.96),
        (0.96, 1.02),
        (0.92, 0.96),
        (0.80, 0.82),
        (0.70, 0.68),
        (0.60, 0.56),
        0.0,
    ],
    body_paint,
    n=28,
)

# Celestial throat mane ruff & luminous gold star-pearl medallion
for i in range(-3, 4):
    x = i * 0.25
    body.vane(
        [
            (x * 0.62, 0.80, -1.30),
            (x * 0.95, 0.34, -1.66 + abs(x) * 0.12),
            (x * 1.12, -0.34, -1.78 + abs(x) * 0.24),
            (x * 1.04, -0.84 + abs(x) * 0.42, -1.16 + abs(x) * 0.22),
        ],
        0.24,
        (JADE, AQUA, PEARL),
        thickness=0.62,
        n=10,
    )

# Star-pearl throat amulet (focal detail in front menu pose)
body.oval((0.0, 0.02, -1.72), (0.30, 0.30, 0.13), GOLD, n=18)
body.oval((0.0, 0.02, -1.80), (0.19, 0.19, 0.10), AQUA, n=16)
body.oval((0.0, 0.06, -1.87), (0.08, 0.08, 0.04), STAR, n=10)

# Flowing dorsal ridge fins firmly rooted into the spine along neck and back
dorsal_specs = [
    (-0.76, 0.72, 0.25, 0.62),
    (-0.34, 0.86, 0.29, 0.74),
    (0.14, 0.90, 0.31, 0.82),
    (0.64, 0.84, 0.28, 0.76),
    (1.12, 0.70, 0.24, 0.68),
    (1.52, 0.52, 0.20, 0.60),
]
for z0, y0, sc, reach in dorsal_specs:
    body.vane(
        [
            (0.0, y0 - 0.20, z0 - 0.14),
            (0.0, y0 + 0.12, z0 + 0.08),
            (0.0, y0 + 0.34, z0 + reach * 0.56),
            (0.0, y0 + 0.18, z0 + reach),
        ],
        sc,
        (SAPPHIRE, JADE, GOLD),
        axis=(1.0, 0.0, 0.0),
        thickness=0.32,
        n=10,
    )

# Back accessory socket (Festival Silk Ribbon mounts cleanly between shoulders)
Part("AccessorySocket_Back", (0.0, 1.16, 0.24), body)

# ---------------------------------------------------------------------------
# 2. HeadRig, JawRig, Eyes, Antlers, Ear Fins, Celestial Whiskers (Scarf_0/1)
# ---------------------------------------------------------------------------
head = Part("HeadRig", (0.0, 0.82, -1.08), body)
Part("AccessorySocket_Head", (0.0, 1.88, -2.42), head)

# Cranium & sleek Eastern dragon muzzle
head.oval(
    (0.0, 1.26, -1.36),
    (1.42, 1.22, 1.28),
    lambda p: fade(CERULEAN, SAPPHIRE, 0.38 + 0.48 * p.y),
    n=36,
)
head.oval(
    (0.0, 0.88, -1.56),
    (1.38, 0.80, 1.12),
    lambda p: fade(MIST, CERULEAN, 0.52 + 0.38 * p.y),
    n=30,
)
# Noble, expressive dragon snout (longer than sun drake, soft rounded nose tip)
head.loft(
    [
        (0.0, 0.98, -1.90),
        (0.0, 0.96, -2.26),
        (0.0, 0.93, -2.62),
        (0.0, 0.94, -2.92),
        (0.0, 0.92, -3.14),
        (0.0, 0.88, -3.24),
    ],
    [
        0.0,
        (0.92, 0.56),
        (0.76, 0.46),
        (0.62, 0.40),
        (0.42, 0.30),
        0.0,
    ],
    lambda j, u, v: fade(AZURE, AQUA, max(0.0, 0.55 - v * 0.42)) if v < 0.25 else fade(MIST, PEARL, min(1.0, (v - 0.25) * 1.8)),
    n=24,
)
# Cute upturned nose bridge crest & flared pearl nostrils
head.oval((0.0, 1.18, -2.86), (0.34, 0.16, 0.36), JADE, (0.22, 0.0, 0.0), n=16)
for s, _side in SIDES:
    head.oval((s * 0.30, 1.07, -3.02), (0.10, 0.07, 0.09), DEEP, (0.28, -s * 0.35, 0.0), n=12)
    head.oval((s * 0.36, 1.09, -2.96), (0.15, 0.11, 0.16), AQUA, (0.15, -s * 0.28, 0.0), n=14)
    # Soft rosy cheek blush + twin starlight freckles
    head.oval((s * 1.06, 0.86, -2.22), (0.26, 0.12, 0.09), BLUSH, (0.0, -s * 0.58, 0.0), n=14)
    head.oval((s * 0.96, 0.89, -2.35), (0.036, 0.036, 0.036), STAR, n=8)
    head.oval((s * 1.10, 0.85, -2.26), (0.030, 0.030, 0.030), STAR, n=8)

# Starlight forehead diamond jewel (signature motif readable in front portrait)
head.oval((0.0, 1.72, -2.42), (0.22, 0.30, 0.10), GOLD, (-0.34, 0.0, 0.0), n=16)
head.oval((0.0, 1.72, -2.48), (0.13, 0.19, 0.06), STAR, (-0.34, 0.0, 0.0), n=12)

# Crown cloud mane tufts swept back behind the antlers
head.vane(
    [(0.0, 2.18, -1.26), (0.0, 2.52, -0.82), (0.0, 2.38, -0.22), (0.0, 1.98, 0.24)],
    0.34,
    (JADE, AQUA, STAR),
    thickness=0.42,
    n=12,
)
for s, _side in SIDES:
    head.vane(
        [(s * 0.44, 2.08, -1.16), (s * 0.62, 2.32, -0.72), (s * 0.68, 2.12, -0.16), (s * 0.52, 1.74, 0.24)],
        0.24,
        (CERULEAN, JADE, AQUA),
        thickness=0.44,
        n=10,
    )

# Independent smiling lower jaw (JawRig) + gentle smile line
jaw = Part("JawRig", (0.0, 0.68, -2.14), head)
jaw.oval((0.0, 0.76, -2.56), (0.42, 0.06, 0.34), MOUTH, (-0.10, 0.0, 0.0), n=16)
jaw.loft(
    [
        (0.0, 0.68, -2.06),
        (0.0, 0.63, -2.38),
        (0.0, 0.63, -2.72),
        (0.0, 0.67, -2.96),
        (0.0, 0.72, -3.10),
    ],
    [0.0, (0.62, 0.21), (0.52, 0.18), (0.36, 0.14), 0.0],
    lambda j, u, v: fade(MIST, PEARL, 0.50 + 0.35 * abs(u)),
    n=18,
)
# Crisp cheerful smile curve along the upper lip seam
head.loft(
    [
        (x, 0.735 + 0.075 * (x / 0.56) ** 2, -3.145 + 0.24 * (x / 0.56) ** 2)
        for x in [i * 0.056 for i in range(-10, 11)]
    ],
    [0.022] * 21,
    DEEP,
    n=8,
    width=(0.0, 1.0, 0.0),
)
# Chin beard tuft (classic Eastern dragon silhouette)
jaw.vane(
    [(0.0, 0.58, -2.74), (0.0, 0.38, -2.66), (0.0, 0.22, -2.36), (0.0, 0.18, -2.02)],
    0.20,
    (JADE, AQUA, STAR),
    thickness=0.46,
    n=10,
)

for idx_s, (s, side) in enumerate(SIDES):
    # Pearl-jade antler collar + branched celestial golden antlers
    head.oval((s * 0.58, 1.98, -1.12), (0.28, 0.15, 0.28), AQUA, (0.22, 0.0, -s * 0.24), n=14)
    # Main sweeping beam
    head.loft(
        [
            (s * 0.58, 1.98, -1.12),
            (s * 0.86, 2.48, -0.94),
            (s * 1.18, 2.98, -0.60),
            (s * 1.38, 3.36, -0.18),
            (s * 1.44, 3.66, 0.22),
            (s * 1.38, 3.82, 0.46),
        ],
        [0.24, 0.21, 0.17, 0.13, 0.08, 0.0],
        lambda j, u, v: fade(AMBER, STAR, j / 5.0),
        n=16,
    )
    # Forward-upward brow tine
    head.loft(
        [
            (s * 0.84, 2.44, -0.94),
            (s * 1.00, 2.74, -1.12),
            (s * 1.08, 3.04, -1.14),
            (s * 1.06, 3.22, -1.04),
        ],
        [0.14, 0.11, 0.07, 0.0],
        lambda j, u, v: fade(GOLD, STAR, j / 3.0),
        n=10,
    )
    # Rear royal fork tine
    head.loft(
        [
            (s * 1.18, 2.96, -0.58),
            (s * 1.46, 3.16, -0.44),
            (s * 1.66, 3.38, -0.24),
            (s * 1.72, 3.52, -0.10),
        ],
        [0.12, 0.095, 0.06, 0.0],
        lambda j, u, v: fade(GOLD, STAR, j / 3.0),
        n=10,
    )

    # Swept translucent jade-gold ear fins (Ear_L / Ear_R)
    ear = Part("Ear_" + side, (s * 1.12, 1.44, -1.06), head, FIN_MEMBRANE)
    ear.vane(
        [
            (s * 1.06, 1.44, -1.08),
            (s * 1.66, 1.78, -0.84),
            (s * 2.16, 1.96, -0.34),
            (s * 2.38, 1.90, 0.18),
        ],
        0.38,
        (SAPPHIRE, JADE, STAR),
        axis=(0.0, 1.0, 0.0),
        thickness=0.22,
        n=12,
    )
    ear.vane(
        [
            (s * 1.08, 1.24, -1.02),
            (s * 1.56, 1.36, -0.78),
            (s * 1.94, 1.44, -0.36),
            (s * 2.08, 1.38, 0.04),
        ],
        0.26,
        (AZURE, AQUA, PEARL),
        axis=(0.0, 1.0, 0.0),
        thickness=0.22,
        n=10,
    )

    # Expressive arched golden eyebrows
    head.vane(
        [
            (s * 0.44, 1.88, -2.28),
            (s * 0.66, 2.04, -2.20),
            (s * 1.02, 2.02, -1.96),
            (s * 1.18, 1.78, -1.72),
        ],
        0.115,
        (GOLD, STAR, AQUA),
        axis=(0.0, 1.0, 0.0),
        thickness=0.82,
        n=10,
    )

    # Large luminous starry eyes (EyeRig_L/R -> Eye_L/R, non-emissive glossy glass)
    eye_rig = Part("EyeRig_" + side, (s * 0.74, 1.30, -2.42), head)
    eye = Part("Eye_" + side, eye_rig.pivot, eye_rig, EYE_GLASS)
    local = Euler((0.0, -s * 0.39, 0.0)).to_matrix()

    def ocular(x, y, d):
        return eye.pivot + local @ V((x, y, -d))

    last = []
    for w, h, d, px, py, c0, c1 in [
        (0.0, 0.0, -0.06, 0.0, 0.0, INK, INK),
        (0.43, 0.49, -0.025, 0.0, 0.0, INK, INK),
        (0.445, 0.515, 0.06, 0.0, 0.0, DEEP, INK),
        (0.418, 0.482, 0.098, 0.0, 0.0, INK, INK),
        (0.40, 0.464, 0.118, 0.0, -0.008, MIST, WHITE),
        (0.368, 0.442, 0.136, -0.015, -0.008, PEARL, WHITE),
        (0.348, 0.422, 0.156, -0.036, -0.008, IRIS_DARK, INK),
        (0.328, 0.400, 0.180, -0.044, -0.012, IRIS_BRIGHT, IRIS_DARK),
        (0.312, 0.382, 0.200, -0.048, -0.014, IRIS_GLOW, IRIS_DARK),
        (0.284, 0.342, 0.220, -0.052, 0.020, IRIS_BRIGHT, IRIS_DARK),
        (0.264, 0.326, 0.232, -0.054, 0.024, INK, INK),
        (0.194, 0.242, 0.260, -0.056, 0.034, INK, INK),
        (0.0, 0.0, 0.286, -0.044, 0.024, INK, INK),
    ]:
        ring = []
        for j in range(32 if w else 1):
            a = tau * j / 32.0
            ring.append(eye.vertex(ocular(s * px + w * cos(a), py - h * sin(a), d), fade(c0, c1, 0.5 - 0.5 * sin(a))))
        if last:
            eye.join(last, ring)
        last = ring
    # Crisp twin starlight catchlights + tiny star glint
    eye.oval(ocular(-s * 0.05 + 0.084, 0.180, 0.268), (0.114, 0.124, 0.044), WHITE, (0.0, -s * 0.39, 0.0), n=14)
    eye.oval(ocular(-s * 0.05 - 0.100, -0.098, 0.269), (0.052, 0.056, 0.028), STAR, (0.0, -s * 0.39, 0.0), n=10)

    # Flowing golden celestial whiskers (named Scarf_0 / Scarf_1 so guardian.gd
    # animates them smoothly with flight phase and banking!)
    whisker = Part("Scarf_" + str(idx_s), (s * 0.62, 0.84, -2.72), head, FIN_MEMBRANE)
    whisker_pts = []
    whisker_r = []
    for k in range(17):
        u = k / 16.0
        wx = s * (0.62 + 1.55 * u + 0.28 * sin(pi * u * 1.4))
        wy = 0.84 - 0.26 * sin(pi * u) + 0.42 * (u ** 1.6)
        wz = -2.72 + u * 3.15
        whisker_pts.append((wx, wy, wz))
        whisker_r.append((0.068 * (1.0 - 0.72 * u) + 0.012, 0.042 * (1.0 - 0.72 * u) + 0.010))
    whisker_r[-1] = 0.0
    whisker.loft(
        whisker_pts,
        whisker_r,
        lambda j, u, v: fade(GOLD, STAR, min(1.0, j / 12.0)),
        n=8,
        width=(0.0, 1.0, 0.0),
    )

# ---------------------------------------------------------------------------
# 3. Forelegs & Hindlegs (Arm_L/R, Paw_L/R) with jade ankle fins & gold claws
# ---------------------------------------------------------------------------
for s, side in SIDES:
    arm = Part("Arm_" + side, (s * 0.72, -0.18, -0.78), body)
    arm.loft(
        [
            (s * 0.68, -0.14, -0.78),
            (s * 0.84, -0.44, -0.82),
            (s * 0.94, -0.72, -0.88),
            (s * 0.96, -0.88, -0.96),
            (s * 0.96, -0.94, -1.04),
        ],
        [0.0, (0.28, 0.26), (0.24, 0.22), (0.23, 0.20), 0.0],
        lambda j, u, v: fade(AZURE, CERULEAN, j / 4.0),
        n=12,
    )
    # Wrist cloud-fin flare
    arm.vane(
        [
            (s * 0.92, -0.68, -0.84),
            (s * 1.06, -0.62, -0.56),
            (s * 1.12, -0.52, -0.34),
            (s * 1.06, -0.46, -0.16),
        ],
        0.15,
        (JADE, AQUA, STAR),
        axis=(0.0, 1.0, 0.0),
        thickness=0.30,
        n=8,
    )
    for k in (-1, 0, 1):
        arm.oval((s * 0.96 + k * 0.125, -0.95, -1.10 + abs(k) * 0.04), (0.06, 0.075, 0.115), STAR, (0.25, 0.0, 0.0), n=10)

    leg = Part("Paw_" + side, (s * 0.64, -0.28, 0.94), body)
    leg.loft(
        [
            (s * 0.58, -0.22, 0.90),
            (s * 0.72, -0.50, 1.10),
            (s * 0.80, -0.70, 1.38),
            (s * 0.82, -0.76, 1.62),
            (s * 0.82, -0.76, 1.74),
        ],
        [0.0, (0.34, 0.34), (0.26, 0.25), (0.24, 0.21), 0.0],
        lambda j, u, v: fade(SAPPHIRE, CERULEAN, j / 4.0),
        n=12,
    )
    leg.vane(
        [
            (s * 0.78, -0.64, 1.32),
            (s * 0.94, -0.56, 1.56),
            (s * 1.00, -0.46, 1.82),
            (s * 0.94, -0.40, 2.02),
        ],
        0.16,
        (JADE, AQUA, STAR),
        axis=(0.0, 1.0, 0.0),
        thickness=0.30,
        n=8,
    )
    for k in (-1, 0, 1):
        leg.oval((s * 0.82 + k * 0.135, -0.77, 1.80 - abs(k) * 0.045), (0.064, 0.08, 0.12), STAR, (-0.18, 0.0, 0.0), n=10)

# ---------------------------------------------------------------------------
# 4. Celestial Cloud-Fin / Wave-Vane Wings (WingRig_L/R + WingTip_L/R)
#    Single MeshInstance3D per wing so starwings.gdshader maps cleanly across
#    all vanes! Silhouette: sweeping arched jade-gold fin spines with fanned
#    translucent aqua wave-vanes and shoulder cloud scrolls.
# ---------------------------------------------------------------------------
for s, side in SIDES:
    wing = Part("WingRig_" + side, (s * 0.82, 0.30, 0.06), body, FIN_MEMBRANE)

    def wp(p):
        return (s * p[0], p[1], p[2])

    # Arched sapphire-to-gold leading wing spine (elegant celestial fin rib)
    wing.loft(
        [
            wp(p)
            for p in [
                (0.56, 0.28, 0.18),
                (1.12, 0.56, 0.06),
                (1.88, 0.96, -0.14),
                (2.74, 1.30, -0.30),
                (3.64, 1.48, -0.26),
                (4.56, 1.54, -0.06),
                (5.38, 1.52, 0.16),
                (5.84, 1.46, 0.34),
            ]
        ],
        [
            0.0,
            (0.32, 0.22),
            (0.36, 0.21),
            (0.34, 0.18),
            (0.28, 0.15),
            (0.21, 0.12),
            (0.14, 0.08),
            0.0,
        ],
        lambda j, u, v: fade(SAPPHIRE, GOLD, max(0.0, (j - 1.5) / 5.5)) if v < 0.1 else fade(AZURE, AQUA, j / 7.0),
        n=14,
        width=(0.0, 0.0, 1.0),
    )

    # Outer wave-fin vanes radiating smoothly from the arched spine (8 primary vanes)
    primary_vanes = [
        ((3.20, 1.36, -0.26), (4.24, 1.56, -0.24), (5.20, 1.54, 0.02), (5.88, 1.46, 0.34), 0.44),
        ((2.82, 1.28, -0.24), (3.94, 1.38, 0.16), (4.94, 1.24, 0.56), (5.56, 1.18, 1.02), 0.52),
        ((2.46, 1.16, -0.18), (3.54, 1.14, 0.54), (4.54, 0.92, 1.12), (5.04, 0.88, 1.68), 0.56),
        ((2.10, 1.02, -0.12), (3.06, 0.92, 0.86), (3.96, 0.64, 1.58), (4.36, 0.62, 2.22), 0.56),
        ((1.72, 0.84, -0.06), (2.52, 0.72, 1.04), (3.28, 0.44, 1.84), (3.60, 0.46, 2.48), 0.54),
        ((1.36, 0.66, 0.02), (1.96, 0.54, 1.12), (2.56, 0.30, 1.92), (2.82, 0.36, 2.46), 0.50),
        ((1.04, 0.50, 0.10), (1.46, 0.38, 1.06), (1.88, 0.20, 1.76), (2.10, 0.28, 2.20), 0.44),
        ((0.76, 0.38, 0.18), (1.06, 0.26, 0.92), (1.30, 0.16, 1.48), (1.44, 0.24, 1.84), 0.38),
    ]
    for i, (p0, p1, p2, p3, w) in enumerate(primary_vanes):
        axis = (-s * (i / 7.0), 0.0, 1.0 - (i / 7.0))
        pal = (DEEP, JADE if i % 2 == 0 else CERULEAN, STAR if i in (0, 2, 4) else AQUA)
        wing.vane([wp(p) for p in (p0, p1, p2, p3)], w, pal, axis=axis, thickness=0.22, n=12)

    # Upper starlight-jade secondary wave layer elevated cleanly above primary vanes (zero clipping)
    secondary_vanes = [
        ((2.58, 1.46, -0.26), (3.54, 1.72, -0.06), (4.38, 1.66, 0.24), (4.98, 1.56, 0.56), 0.34),
        ((2.14, 1.30, -0.18), (3.04, 1.48, 0.24), (3.82, 1.34, 0.74), (4.30, 1.24, 1.18), 0.40),
        ((1.72, 1.10, -0.12), (2.50, 1.22, 0.46), (3.16, 1.06, 1.04), (3.54, 0.96, 1.50), 0.40),
        ((1.32, 0.88, -0.04), (1.92, 0.98, 0.56), (2.42, 0.82, 1.14), (2.72, 0.74, 1.58), 0.36),
        ((0.96, 0.68, 0.04), (1.38, 0.76, 0.58), (1.76, 0.64, 1.10), (1.96, 0.58, 1.44), 0.32),
    ]
    for i, (p0, p1, p2, p3, w) in enumerate(secondary_vanes):
        axis = (-s * (i / 4.5), 0.0, 1.0 - (i / 4.5))
        wing.vane([wp(p) for p in (p0, p1, p2, p3)], w, (AZURE, AQUA, GOLD), axis=axis, thickness=0.22, n=10)

    # Shoulder cloud-scroll fin + luminous golden star beads at wing crook
    wing.vane(
        [
            wp((0.76, 0.42, 0.04)),
            wp((1.16, 0.92, -0.16)),
            wp((1.84, 1.24, -0.34)),
            wp((2.56, 1.44, -0.44)),
        ],
        0.34,
        (CERULEAN, GOLD, STAR),
        axis=(0.0, 0.0, 1.0),
        thickness=0.38,
        n=10,
    )
    for j in range(3):
        wing.oval(wp((1.22 + j * 0.22, 0.86 + j * 0.14, -0.24 - j * 0.06)), (0.085, 0.08, 0.075), STAR, n=8)

    # WingTip marker right on the outermost shimmering vane tip for flight ribbons
    Part("WingTip_" + side, wp(primary_vanes[0][3]), wing)

# ---------------------------------------------------------------------------
# 5. Serpentine 5-segment Tail (TailRig_1..5) with Cloud-Wave Tail Fan
# ---------------------------------------------------------------------------
parent = body
tail_z = [1.46, 2.22, 2.98, 3.74, 4.48]
tail_y = [-0.04, -0.06, -0.04, 0.02, 0.08]
tail_r = [0.54, 0.44, 0.35, 0.26, 0.19]

for i in range(5):
    z0 = tail_z[i]
    y0 = tail_y[i]
    r0 = tail_r[i]
    r1 = tail_r[i + 1] if i < 4 else 0.10
    z1 = tail_z[i + 1] if i < 4 else z0 + 0.78
    y1 = tail_y[i + 1] if i < 4 else y0 + 0.06

    tail = Part("TailRig_" + str(i + 1), (0.0, y0, z0), parent, SCALES)
    if i == 2:
        Part("AccessorySocket_Tail", (0.0, y0 + r0 + 0.08, z0), tail)

    # Smooth overlapping scale segment. Tail loft goes toward +Z, so across = (+Z)x(+X) = +Y:
    # v > 0 is dorsal (+Y sapphire/deep), v < 0 is ventral (-Y pearl belly)!
    seg_pts = [(0.0, y0 + (y1 - y0) * (k / 5.0), z0 - 0.14 + (z1 - z0 + 0.26) * (k / 5.0)) for k in range(6)]
    seg_rad = [r0 * 0.94] + [r0 + (r1 - r0) * (k / 4.0) for k in range(1, 5)] + [r1 * 0.92]
    tail.loft(
        seg_pts,
        seg_rad,
        lambda j, u, v: fade(MIST, PEARL, min(1.0, (-v - 0.38) * 2.1))
        if v < -0.38
        else (fade(SAPPHIRE, DEEP, min(1.0, (v - 0.50) * 2.2)) if v > 0.50 else fade(CERULEAN, SAPPHIRE, (v + 0.38) / 0.88)),
        n=18,
    )
    tail.oval(
        (0.0, y0, z0),
        (r0 * 1.01, r0 * 1.01, r0 * 0.94),
        lambda p: fade(MIST, PEARL, min(1.0, (-p.y - 0.35) * 2.1))
        if p.y < -0.35
        else fade(CERULEAN, DEEP, (p.y + 0.35) / 1.35),
        n=14,
    )

    # Sculpted dorsal wave fin firmly embedded along the top of every tail joint
    tail.vane(
        [
            (0.0, y0 + r0 * 0.42, z0 - 0.08),
            (0.0, y0 + r0 * 0.96, z0 + 0.18),
            (0.0, y1 + r1 + 0.22, z0 + 0.52),
            (0.0, y1 + r1 + 0.08, z1 + 0.16),
        ],
        0.19 - i * 0.014,
        (SAPPHIRE, JADE, GOLD),
        thickness=0.30,
        n=10,
    )

    if i == 4:
        # Lush celestial cloud-wave tail plume + glowing star pearl
        tail.vane(
            [
                (0.0, y0, z0 + 0.20),
                (0.0, y1 + 0.28, z1 + 0.38),
                (0.0, y1 + 0.58, z1 + 1.18),
                (0.0, y1 + 0.22, z1 + 1.88),
            ],
            0.46,
            (SAPPHIRE, JADE, STAR),
            thickness=0.28,
            n=14,
        )
        for s, _side in SIDES:
            tail.vane(
                [
                    (s * 0.08, y0, z0 + 0.22),
                    (s * 0.46, y1 + 0.06, z1 + 0.34),
                    (s * 0.96, y1 + 0.22, z1 + 1.02),
                    (s * 1.12, y1 - 0.04, z1 + 1.62),
                ],
                0.36,
                (AZURE, AQUA, GOLD),
                axis=(0.0, 1.0, 0.0),
                thickness=0.24,
                n=12,
            )
            tail.vane(
                [
                    (s * 0.06, y0 - 0.04, z0 + 0.32),
                    (s * 0.32, y1 - 0.18, z1 + 0.44),
                    (s * 0.62, y1 - 0.14, z1 + 0.96),
                    (s * 0.68, y1 - 0.24, z1 + 1.34),
                ],
                0.24,
                (DEEP, JADE, PEARL),
                axis=(0.0, 1.0, 0.0),
                thickness=0.26,
                n=10,
            )
        # Star pearl heart nestled in the tail plume
        tail.oval((0.0, y1 + 0.34, z1 + 0.86), (0.18, 0.12, 0.26), GOLD, (-0.18, 0.0, 0.0), n=14)
        tail.oval((0.0, y1 + 0.40, z1 + 0.90), (0.11, 0.07, 0.16), STAR, (-0.18, 0.0, 0.0), n=12)

    parent = tail

for part in parts:
    part.build()

BLEND_OUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_OUT))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT),
    export_format="GLB",
    export_yup=True,
    export_vertex_color="ACTIVE",
    export_animations=False,
    export_extras=True,
    export_cameras=False,
    export_lights=False,
)

tri_count = sum(len(p.obj.data.loop_triangles) for p in parts if p.nodes)
vert_count = sum(len(p.nodes) for p in parts)
print(f"AzureDragon parts={len(parts)} vertices={vert_count} triangles={tri_count} glb={OUTPUT}")
