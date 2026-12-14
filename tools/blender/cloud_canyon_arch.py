"""Project-authored sandstone wind arch. Blender coordinates, portal facing -Y."""

import math
import random

import bmesh
import bpy


SAND = (.64, .47, .30)
PALE = (.78, .62, .42)
WORN = (.46, .35, .245)
SHALE = (.23, .28, .26)
OXIDE = (.19, .31, .27)
MOSS = (.26, .35, .13)


def tone(color, factor):
    return tuple(c * factor for c in color)


class Masonry:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.colors = []
        self.rng = random.Random(7943)

    def face(self, indices, color):
        self.faces.append(indices)
        self.colors.append((*color, 1))

    def prism(self, outline, depth, color, y=0, bevel=.09, chips=.09):
        """Chamfer and chip a masonry profile before extruding it along Y."""
        edges = []
        for i, (x, z) in enumerate(outline):
            if len(outline) == 4 and i in (0, 2):
                edges.append((x, z))
                continue
            neighbors = (outline[i - 1], outline[(i + 1) % len(outline)])
            for nx, nz in neighbors:
                length = math.hypot(nx - x, nz - z)
                cut = min(.16, chips * self.rng.uniform(.55, 1.55) / length)
                edges.append((x + (nx - x) * cut, z + (nz - z) * cut))
        cx = sum(x for x, z in edges) / len(edges)
        cz = sum(z for x, z in edges) / len(edges)
        rx = max(abs(x - cx) for x, z in edges)
        rz = max(abs(z - cz) for x, z in edges)
        count, start = len(edges), len(self.vertices)
        for inset, offset in ((True, -depth/2), (False, -depth/2 + bevel),
                              (False, depth/2 - bevel), (True, depth/2)):
            for x, z in edges:
                dx = (cx - x) * min(.20, bevel/rx) if inset else 0
                dz = (cz - z) * min(.20, bevel/rz) if inset else 0
                self.vertices.append((x + dx, y + offset, z + dz))
        self.face(tuple(start+i for i in range(count)), color)
        self.face(tuple(start+3*count+i for i in reversed(range(count))), color)
        for row, shade in enumerate((1.04, .91, 1.02)):
            for i in range(count):
                a = start + row*count + i
                b = start + row*count + (i+1) % count
                self.face((a,b,b+count,a+count), tone(color, shade))

    def block(self, x, base, width, height, depth, color, *, y=0, taper=0):
        half = width/2
        self.prism([(x-half,base), (x+half,base),
                    (x+half-taper,base+height), (x-half+taper,base+height)],
                   depth, color, y=y, bevel=min(.11,height*.12), chips=min(.20,height*.15))

    def ribbon(self, points, width, y, color):
        """A strip on the masonry face, used for metalwork and creeping vines."""
        start = len(self.vertices)
        for i, (x, z) in enumerate(points):
            prev, nxt = points[max(0,i-1)], points[min(len(points)-1,i+1)]
            dx, dz = nxt[0]-prev[0], nxt[1]-prev[1]
            scale = width / (2 * math.hypot(dx,dz))
            self.vertices.extend(((x-scale*dz,y,z+scale*dx), (x+scale*dz,y,z-scale*dx)))
            if i:
                k = start + 2*i
                self.face((k-2,k-1,k+1,k), color)

    def finish(self):
        mesh = bpy.data.meshes.new("CloudCanyonArchStonework")
        mesh.from_pydata(self.vertices, [], self.faces)
        colors = mesh.color_attributes.new(name="Sandstone", type="BYTE_COLOR", domain="CORNER")
        for face, color in zip(mesh.polygons, self.colors):
            for corner in face.loop_indices:
                colors.data[corner].color = color
        mesh.color_attributes.active_color = colors
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bmesh.ops.triangulate(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        mat = bpy.data.materials.new("CanyonArch_SandstoneAndPatina")
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        vertex_color = mat.node_tree.nodes.new("ShaderNodeVertexColor")
        vertex_color.layer_name = "Sandstone"
        mat.node_tree.links.new(vertex_color.outputs["Color"], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = .88
        mesh.materials.append(mat)
        obj = bpy.data.objects.new("Canyon_RuinedWindArch", mesh)
        bpy.context.collection.objects.link(obj)
        obj["asset_license"] = "project-authored"
        return obj


def pier(stone, side):
    x = side * 8.05
    stone.block(x, 0, 6.30, .83, 5.60, SHALE)
    stone.block(x, .78, 5.82, .69, 5.26, WORN, taper=.19)
    z = 1.43
    for row, height in enumerate((1.52,1.70,1.94,1.58,1.74,1.56)):
        width = 4.20 - .09*row
        split = x + (.45 if row % 2 else -.60)
        low, high = x-width/2, x+width/2
        for a,b in ((low,split-.018),(split+.018,high)):
            stone.block((a+b)/2, z, b-a, height-.025, 3.80 + .08*(row%2),
                        tone(SAND,stone.rng.uniform(.85,1.08)))
        z += height
    stone.block(x, z-.04, 4.21, .52, 4.17, SHALE)
    stone.block(x, z+.43, 4.69, .57, 4.58, PALE, taper=.11)
    # Raked, three-stage buttress. Side faces remain visible at an oblique approach.
    for z, ox, w, h, d in ((.58,2.61,2.68,3.7,4.5), (4.18,2.22,2.09,3.35,4.06),
                            (7.46,1.80,1.65,2.55,3.0)):
        c = x + side*ox
        shape = [(c-w/2,z), (c+w/2,z), (c+w/2-side*.42,z+h), (c-w/2-side*.42,z+h)]
        stone.prism(shape,d,tone(WORN,1.10),chips=.20)
    # Narrow engaged pilasters carry the projecting impost, with a shadow slot between.
    for face in (-1,1):
        for dx in (-.67,.67):
            stone.block(x+dx,1.44,.86,8.87,.78,tone(PALE,.91),y=face*1.84,taper=.08)
        stone.block(x,1.35,2.64,.58,1.04,PALE,y=face*1.78)
        stone.block(x,10.12,2.38,.49,.92,PALE,y=face*1.78)


def ring_point(angle, outer=False):
    rx, rz = (9.55,9.63) if outer else (6.48,7.93)
    return rx * math.cos(angle), 12.35 + rz * math.sin(angle)


def build_arch():
    """Return one unparented editable mesh, with the feet on the XY plane."""
    stone = Masonry()
    for side in (-1,1):
        pier(stone,side)

    count = 15
    for i in range(count):
        a = math.pi*i/count + .002
        b = math.pi*(i+1)/count - .002
        middle = (a+b)/2
        outline = [ring_point(a), ring_point(a,True), ring_point(middle,True),
                   ring_point(b,True), ring_point(b), ring_point(middle)]
        if i == count//2:
            outline[2] = (0,22.88)
            outline[-1] = (0,19.88)
        shade = tone(PALE,stone.rng.uniform(.85,1.07))
        depth = 4.65 if i == count//2 else stone.rng.uniform(3.87,4.01)
        stone.prism(outline,depth,shade,bevel=.13,chips=.105)

    # Behind the projecting architrave a battered spandrel carries only the left attic.
    for side, heights in ((-1, (22.15,22.60,23.56,23.64,22.80)),
                          (1, (22.15,22.00,21.07,19.56,17.00))):
        xs = (.66,2.90,5.40,7.56,9.37)
        for bay, (a,b) in enumerate(zip(xs,xs[1:])):
            top_a, top_b = heights[bay], heights[bay+1]
            foot_a = 12.35 + 9.63 * math.sqrt(1-(a/9.55)**2) - .16
            foot_b = 12.35 + 9.63 * math.sqrt(1-(b/9.55)**2) - .16
            layers = 1 if bay == 0 else bay+1
            for row in range(layers):
                t, u = row/layers, (row+1)/layers
                block = [(side*a,foot_a+(top_a-foot_a)*t),
                         (side*b,foot_b+(top_b-foot_b)*t),
                         (side*b,foot_b+(top_b-foot_b)*u-.026),
                         (side*a,foot_a+(top_a-foot_a)*u-.026)]
                stone.prism(block,3.62,tone(SAND,stone.rng.uniform(.85,1.04)),chips=.13)

    for x,z,w in ((-8.65,22.85,1.00),(-7.29,23.44,1.65),(-5.52,23.45,1.90),
                  (-3.82,23.07,1.57),(6.95,19.22,1.60)):
        stone.block(x,z,w,.52,3.99,tone(PALE,.97))
    # Two broken fins and a jagged parapet make the surviving left crown unmistakable.
    stone.prism([(-8.12,23.73),(-6.66,23.73),(-6.65,25.67),(-7.09,25.43),
                 (-7.52,26.96),(-7.98,26.54)],2.80,SAND,chips=.14)
    stone.prism([(-6.64,23.72),(-4.60,23.72),(-4.94,24.95),
                 (-5.42,24.75),(-5.72,25.40),(-6.50,25.22)],2.68,WORN,chips=.12)

    for side in (-1,1):
        surface = side*2.338
        # Oxidized bronze feather over the keystone.
        for points in ([(-.69,21.24),(-.15,21.39),(.23,21.72),(.56,21.77)],
                       [(-.49,20.99),(-.01,21.12),(.33,21.40),(.66,21.48)]):
            stone.ribbon(points,.095,surface,OXIDE)
        for x,z,length in ((-6.76,23.79,4.17),(-6.34,23.82,2.68),(-7.27,23.76,2.9),
                           (8.56,12.16,2.12)):
            points = [(x+.22*math.sin(i*1.32),z-i*length/6) for i in range(7)]
            vine_y = side*2.06 if z>20 else side*2.32
            stone.ribbon(points,.067,vine_y,tone(MOSS,.66))
            for i in (1,2,3,4,5):
                vx,vz = points[i]
                dx = .24 if i%2 else -.27
                start = len(stone.vertices)
                stone.vertices.extend(((vx,vine_y,vz), (vx+dx,vine_y-.035*side,vz+.10),
                                       (vx+1.45*dx,vine_y,vz-.20),
                                       (vx+.45*dx,vine_y+.035*side,vz-.13)))
                stone.face((start,start+1,start+2,start+3),tone(MOSS,.76+.06*i))
    return stone.finish()
