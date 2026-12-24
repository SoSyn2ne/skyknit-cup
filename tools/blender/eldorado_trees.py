"""Original El Dorado foliage. Run Blender 4.5 -b -P tools/blender/eldorado_trees.py."""
from math import cos, sin, tau
from pathlib import Path
from random import Random

import bpy
from mathutils import Vector


OUT = Path(__file__).resolve().parents[2] / 'godot' / 'art'
UP = Vector((0, 0, 1))


def radial(a):
    return Vector((cos(a), sin(a), 0))


def rgb(hex_value):
    return Vector(((c / 255 + .055) / 1.055) ** 2.4 for c in bytes.fromhex(hex_value))


class Tree:
    def __init__(self, seed):
        self.rng = Random(seed)
        self.vertices = []
        self.faces = []
        self.colors = []

    def point(self, position, tint):
        self.vertices.append(position)
        self.colors.append((*tint, 1))
        return len(self.vertices) - 1

    def strip(self, lower, upper):
        for i in range(len(lower)):
            self.faces.append((lower[i-1], lower[i], upper[i], upper[i-1]))

    def limb(self, sections, sides):
        """Fluted trunk or branch with continuous rings oriented along its growth."""
        last = None
        for j, (p, radius, tint) in enumerate(sections):
            axis = sections[min(len(sections)-1, j+1)][0] - sections[max(0, j-1)][0]
            rotation = UP.rotation_difference(axis.normalized()) if j else UP.rotation_difference(UP)
            ring = []
            for i in range(sides):
                length = radius * (1.15 if i % 2 else .88)
                v = rotation @ radial(tau * i / sides + j * .065)
                ring.append(self.point(p + v * length, rgb(tint) * (.78 + .2 * (i % 3))))
            if last:
                self.strip(last, ring)
            last = ring
        self.faces.append(tuple(last))

    def crown(self, center, size, height, angle, base, tip):
        """Stagger the lobes around two off-center rings for a scalloped silhouette."""
        r = self.rng.uniform
        low = self.point(center - UP * height * .66, rgb('103b37'))
        peak = self.point(center + UP * height + radial(angle) * size * .22, tip)
        rings = []
        for layer in range(2):
            ring = []
            for i in range(7):
                v = radial(angle + (i + layer * .48 + r(-.14, .14)) * tau / 7)
                v.x *= 1.08
                p = center + v * size * r(.86, 1.17) * (1 - .32 * layer)
                p.z += height * (layer * .68 + r(-.21, .17))
                tint = base.lerp(tip, r(.26, .58)) if layer else base
                ring.append(self.point(p, tint * r(.79, 1.12)))
            rings.append(ring)
        self.strip(*rings)
        for i in range(7):
            self.faces.append((low, rings[0][i], rings[0][i-1]))
            self.faces.append((peak, rings[1][i-1], rings[1][i]))

    def export(self, name):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        assert not mesh.validate()
        mesh.update()
        mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
        colors = mesh.color_attributes.new(name='Foliage', domain='POINT', type='FLOAT_COLOR')
        for v, color in zip(colors.data, self.colors):
            v.color = color
        mat = bpy.data.materials.new(name + '_pigment')
        mat.use_nodes = True
        mat.use_backface_culling = False
        nodes = mat.node_tree.nodes
        pigment = nodes.new('ShaderNodeVertexColor')
        pigment.layer_name = colors.name
        bsdf = nodes.get('Principled BSDF')
        bsdf.inputs['Roughness'].default_value = .88
        mat.node_tree.links.new(pigment.outputs['Color'], bsdf.inputs['Base Color'])
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.update()
        print(name, tuple(round(x, 2) for x in obj.dimensions), len(mesh.loop_triangles), 'triangles')
        bpy.ops.export_scene.gltf(filepath=str(OUT / (name + '.glb')), export_format='GLB',
                                  export_animations=False, export_yup=True, export_vertex_color='MATERIAL')


def canopy():
    t = Tree(714)
    r = t.rng.uniform
    fork = Vector((.31, -.32, 5.65))
    t.limb([(Vector(), 1.18, '393432'), (Vector((-.18, .06, 1.4)), .68, '6e5038'),
            (fork, .53, '60412d'), (Vector((.2, .34, 10.4)), .26, '342e27')], 8)
    for i in range(6):
        a = tau * i / 6 + r(-.18, .18)
        p = radial(a) * r(4.5, 5.35) + UP * r(8.1, 9.23)
        t.limb([(fork - UP * r(.1, 1), .36, '58372b'),
                (p * .62 + UP * 1.42, .23, '6a5034'), (p, .15, '48352d')], 3)
        t.crown(p, r(2.58, 3.19), r(1.36, 1.94), a, rgb('125346'),
                rgb(t.rng.choice(['50934a', '4a924f', '609e43'])))
    for i in range(5):
        a = .46 + tau * i / 5
        p = radial(a) * r(3.2, 4) + UP * r(9.4, 10.25)
        t.crown(p, r(2.8, 3.26), r(1.42, 2), a, rgb('1c6445'),
                rgb(t.rng.choice(['86b741', '71a94a', '8ebe51'])))
    for i in range(4):
        a = tau * i / 4 + .78
        p = radial(a) * r(1.53, 2.23) + UP * r(10.55, 11.33)
        t.crown(p, r(2.4, 2.98), r(1.65, 2.04), a, rgb('347940'),
                rgb(t.rng.choice(['92c552', 'baca57', '99bd45'])))
    t.export('canopy')


def palm():
    t = Tree(809)
    r = t.rng.uniform
    stem = []
    for j, tint in enumerate(['48392c','846344','986f4a','765034','a68155',
                              '83633b','9c804c','634932','574530','53612f','80a243']):
        u = j / 10
        p = Vector((1.73 * sin(u * 1.97), -.4 * u * u, u * 10.65))
        stem.append((p, .34 - u * .15 + (.26 if j == 0 else .12 if j == 9 else 0), tint))
    t.limb(stem, 6)
    top = stem[-1][0]
    for i in range(17):
        a = 2.39996 * i
        maturity = i / 16
        length = r(4.75, 5.42) * (1 - .56 * maturity ** 4)
        lift = r(1.55, 2.35) + 1.65 * maturity
        fall = 3.24 - 5.67 * maturity
        width = r(.64, .92)
        tint = rgb('236547').lerp(rgb('aabd44'), maturity)
        arc = radial(a + tau / 4) * r(-.57, .57)
        spine = []
        for j in range(8):
            u = j / 7
            middle = top + radial(a) * length * u + arc * u ** 2
            middle.z += (lift * 4 * u * (1 - u) - fall * u) * .73
            spine.append(t.point(middle, tint * (.52 + .9 * u)))
        for side in (-1, 1):
            for j in range(7):
                edges = []
                for k in (j, j+1):
                    u = k / 7
                    w = (.05 + sin(u * 3.14159) ** .72) * width * r(.85, 1.18)
                    v = radial(a + side * tau / 4) * w
                    v += radial(a) * w * (.71 if k == j else .5)
                    v.z -= w * r(.25, .58)
                    vertex = t.vertices[spine[k]] + v
                    edges.append(t.point(vertex, tint * r(.56, 1.1) * (.62 + .56 * u)))
                quad = (spine[j], spine[j+1], edges[1], edges[0])
                t.faces.append(quad if side > 0 else quad[::-1])
    t.export('palm')


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    canopy()
    palm()
