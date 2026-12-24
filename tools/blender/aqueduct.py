"""Twin-arcade spillway for El Dorado. Run with Blender 4.5 --background --python."""
from math import cos, sin, pi
from pathlib import Path
from random import Random

import bpy

OUT = Path(__file__).resolve().parents[2] / "godot/art/aqueduct.glb"
rng = Random(4517)
verts, faces, paints = [], [], []
STONE = ["455455", "495859", "566462", "4A595A", "5D665F", "69716A", "535A54"]
TILES = ["167576", "197470", "388F80", "298780", "29645D"]
GREEN = ["4A7527", "6C8B27", "739938", "475D29", "355439", "9BAD39"]
BASE, DARK = "37423F", "252E2F"
GOLD, BRONZE, LIT = "EDAC38", "B77624", "FFCA60"


def face(points, color):
    first = len(verts)
    verts.extend((x, -z, h) for x, h, z in points)
    faces.append(tuple(range(first, len(verts))))
    paints.append(color)


def prism(points, near, far, color):
    # Counterclockwise in (horizontal, height) when viewed from the lake.
    front = [(x, y, near) for x, y in points]
    back = [(x, y, far) for x, y in points]
    face(front, color)
    face(back[::-1], color)
    for i in range(len(points)):
        face([front[i], front[i-1], back[i-1], back[i]], color)


def block(x, h, w, height, near, far, color):
    a, b = x-w/2, x+w/2
    prism([(a, h), (b, h), (b, h+height), (a, h+height)], near, far, color)


def diamond(x, h, w, r, z, paint):
    prism([(x-w, h), (x, h-r), (x+w, h), (x, h+r)], z, z-.23, paint)


def arch(x, base, depth, radius):
    spring = base+11.5
    # The soffit is made from solid voussoirs. Above them the spandrel closes
    # up to the deck, without a plane across the actual opening.
    for i in range(19):
        a, b = pi*i/19, pi*(i+1)/19

        def p(t, r):
            return x+r*cos(t), spring+r*sin(t)

        prism([p(a, radius+.07), p(a, 11.25), p(b, 11.25), p(b, radius+.07)],
              depth-.08, -depth+.09, BASE)
        qa, qb = p(a, 11.25), p(b, 11.25)
        prism([qb, qa, (qa[0], base+24), (qb[0], base+24)],
              depth-.08, -depth+.09, rng.choice(STONE))
        for r, width, c, lip in [
            (radius, 1.74, rng.choice(STONE[2:]), .32),
            (radius+1.76, .26, GOLD if i % 4 == 1 else BRONZE, .37),
            (radius+2.06, .64, rng.choice(TILES), .21),
        ]:
            prism([p(a+.002, r), p(a+.002, r+width),
                   p(b-.002, r+width), p(b-.002, r)], depth+lip, -depth, c)
        if i == 9:
            prism([p(a, radius-.51), p(a, radius+2.8), p(b, radius+2.8),
                   p(b, radius-.51)], depth+.56, depth, GOLD)
            diamond(x, spring+radius+1, .69, .9, depth+.7, TILES[1])
    for side in (-1, 1):
        anchor = x+side*12
        width = 12-radius
        block(anchor-side*width/2, base, width, 11.5, depth-.1, -depth, DARK)
        block(anchor-side*.41, spring, .82, 12.5, depth-.12, -depth, BASE)
        for row in range(7):
            step = 11.5/7
            block(anchor-side*width/2, base+row*step, width-.045, step-.042,
                  depth+rng.uniform(.04, .2), -depth, rng.choice(STONE))
        for level, size, c in [(0, 1.5, BASE), (1.5, .33, BRONZE),
                                (10.35, .83, STONE[3]), (11.18, .32, GOLD)]:
            block(anchor-side*(width+.44)/2, base+level, width+.44, size,
                  depth+.58, -depth-.16, c)


def frond(x, h, z, length, angle, tint):
    # Bent two-tone leaves, with a raised central rib.
    dx, dy = cos(angle)*length, sin(angle)*length
    root = (x, h, z)
    tip = (x+dx, h+dy, z+.39*length)
    mid = (x+dx*.47, h+dy*.47+.08*length, z+.44*length)
    for side in (1, -1):
        edge = (mid[0]-side*dy*.16, mid[1]+side*dx*.16, z+.23*length)
        shade = tint if side == 1 else GREEN[0]
        face([root, mid, edge][::side], shade)
        face([mid, tip, edge][::side], shade)


def garden(x, y, z):
    for _ in range(13):
        frond(x, y, z, rng.uniform(.65, 2.35), rng.uniform(.18, 3), rng.choice(GREEN))
    for i in range(rng.randint(2, 4)):
        start = x+rng.uniform(-.95, .95)
        for j in range(rng.randint(5, 14)):
            xx = start+.14*sin(j*.56+i)
            frond(xx, y-.46*j, z+.1, rng.uniform(.7, 1.25),
                  -pi/2+(-1)**j*.44, rng.choice(GREEN))
    if rng.random() < .5:
        for i in range(6):
            frond(x, y+.48, z+.06, 1.27, pi*.23+i*.29, rng.choice(["E84627", "EC8360"]))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for tier, depth in [(0, 7.31), (26, 6.68)]:
        for x in (-12, 12):
            arch(x, tier, depth, 8.32 if not tier else 8.02)
        for offset, h, d, c in [(23.3, .5, 7.35, BASE), (23.8, .24, 7.61, GOLD),
                                (24.04, 1.36, 7.5, DARK), (25.4, .6, 8, STONE[5])]:
            block(0, tier+offset, 48, h, d, -d, c)
        for i in range(32):
            x = -23.25+i*1.5
            block(x, tier+24.085, 1.45, 1.26, 7.6, 7.46, rng.choice(TILES))
            if i % 4 in (1, 2):
                diamond(x, tier+24.70, .62, .58, 7.73, GOLD)
            else:
                block(x, tier+24.55, 1.5, .27, 7.72, 7.56, BRONZE)
        block(0, tier+1.85, 4.6, 8.38, depth+.34, depth-.1, BASE)
        block(0, tier+2.2, 3.81, 7.7, depth+.41, depth+.3, TILES[0])
        for i in range(3):
            diamond(0, tier+3.6+i*2.38, 1.32, 1.25, depth+.59, GOLD)
            diamond(0, tier+3.6+i*2.38, .76, .72, depth+.68, DARK)
        for x in (-21, -17, -9, -4, 2, 7, 16, 21):
            if tier == 0 or abs(x) > 8:
                garden(x, tier+25.85, 8.02)
        for x in (-21, -.8, 2, 21):
            garden(x, tier+11.44, depth+.58)
    for side in (-1, 1):
        for i in range(4):
            block(side*(4.16+.29*i), 46+i, 1.75, 1, 8.2+.66*i, 6, STONE[5-i])
    block(0, 49.9, 12, 2.1, 10.7, 5, TILES[0])
    block(0, 51.55, 12, .45, 11, 6, GOLD)
    block(0, 49.75, 12, .33, 10.91, 7, BRONZE)
    for i in range(8):
        x = (i-3.5)*1.5
        diamond(x, 50.82, .74, .71, 10.86, GOLD)
        diamond(x, 50.82, .42, .41, 10.95, TILES[2])

    mesh = bpy.data.meshes.new("TwinArcade")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    assert not mesh.validate()
    ob = bpy.data.objects.new("Aqueduct", mesh)
    bpy.context.collection.objects.link(ob)
    for name, metal, roughness in [("Weathered stone", 0, .79), ("Sun inlay", .54, .32)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        pbr = mat.node_tree.nodes.get("Principled BSDF")
        pbr.inputs["Metallic"].default_value = metal
        pbr.inputs["Roughness"].default_value = roughness
        node = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Tint"
        mat.node_tree.links.new(node.outputs["Color"], pbr.inputs["Base Color"])
        mesh.materials.append(mat)
    layer = mesh.color_attributes.new(name="Tint", type="BYTE_COLOR", domain="CORNER")
    for poly, c in zip(mesh.polygons, paints):
        poly.material_index = int(c in [GOLD, BRONZE, LIT])
        rgb = tuple(v/255 for v in bytes.fromhex(c))
        for idx in poly.loop_indices:
            layer.data[idx].color_srgb = (*rgb, 1.)
    bounds = [(min(axis), max(axis)) for axis in zip(*verts)]
    assert bounds[0] == (-24, 24) and bounds[1] == (-11, 8)
    assert bounds[2][0] == 0 and bounds[2][1] < 55
    print("Aqueduct bounds XYZ (Blender)", bounds, "triangles", len(mesh.loop_triangles))
    bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True,
                              export_vertex_color="ACTIVE", export_animations=False)


if __name__ == "__main__":
    build()
