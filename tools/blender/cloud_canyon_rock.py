"""Reusable, project-authored cloud canyon stonework. Blender coordinates, +Z up."""

import math
import random

import bpy


# Linear vertex colors. Both modules draw from the same strata and upland meadow.
SLATE = (.117, .142, .238)
DEEP_SLATE = (.048, .063, .13)
LIMESTONE = (.315, .272, .301)
SANDSTONE = (.47, .281, .191)
MOSS = (.080, .229, .173)
TURF = (.154, .315, .198)
PINE = (.040, .140, .119)


def mix(a, b, amount):
    return tuple(x + (y - x) * amount for x, y in zip(a, b))


def tone(color, strength):
    return tuple(min(1., value * strength) for value in color)


class RockMesh:
    def __init__(self):
        self.vertices = []
        self.faces = []
        self.colors = []

    def ring(self, points):
        offset = len(self.vertices)
        self.vertices.extend(points)
        return list(range(offset, len(self.vertices)))

    def face(self, indices, color):
        self.faces.append(indices)
        self.colors.append((*color, 1.))

    def bridge(self, top, bottom, colors):
        for i, a in enumerate(top):
            j = (i + 1) % len(top)
            self.face((a, bottom[i], bottom[j], top[j]), colors[i])

    def finish(self, name):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.update()
        paint = mesh.color_attributes.new(name="CanyonColor", type="BYTE_COLOR", domain="CORNER")
        for polygon, color in zip(mesh.polygons, self.colors):
            for corner in polygon.loop_indices:
                paint.data[corner].color = color
        mesh.color_attributes.active_color = paint
        mat = bpy.data.materials.get("Canyon_AlpineStone")
        if mat is None:
            mat = bpy.data.materials.new("Canyon_AlpineStone")
            mat.diffuse_color = (*SLATE, 1.)
            mat.use_nodes = True
            shader = mat.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Roughness"].default_value = .91
            vertex_color = mat.node_tree.nodes.new("ShaderNodeVertexColor")
            vertex_color.layer_name = paint.name
            mat.node_tree.links.new(vertex_color.outputs["Color"], shader.inputs["Base Color"])
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


# Chipped corners and two major re-entrants break the outline of the cliff.
# Its broad north and south facets let a scenic instance read from either side.
CLIFF_OUTLINE = [
    (11.4, 1.2), (10.1, 4.8), (7.6, 5.5), (6.2, 7.6), (2.6, 8.5),
    (.1, 7.6), (-2.0, 8.3), (-6.2, 7.0), (-7.3, 5.2), (-10.4, 4.4),
    (-11.9, 2.7), (-11.6, -.3), (-10.0, -2.0), (-10.8, -3.9),
    (-8.3, -5.4), (-7.0, -7.0), (-3.8, -8.1), (-2.8, -7.3),
    (.9, -8.3), (4.7, -7.4), (5.6, -5.9), (8.8, -5.2), (11.4, -2.6),
]
ROOT_OUTLINE = [
    (11.6, .8), (10.4, 3.8), (8.4, 4.5), (6.7, 6.7), (2.2, 7.8),
    (-.5, 7.2), (-4.1, 8.5), (-7.7, 7.1), (-9.4, 4.4), (-11.0, 3.8),
    (-11.8, .6), (-10.7, -3.4), (-8.4, -5.1), (-6.9, -7.3),
    (-3.5, -8.5), (-.5, -7.5), (1.7, -8.6), (5.5, -7.8),
    (7.0, -5.8), (9.6, -5.1), (10.1, -3.3), (11.7, -2.2),
]


def bluff(mesh, outline, layers, axis, seed):
    """Bedding dips across the cliff; vertical fault planes persist between beds."""
    rng = random.Random(seed)
    n = len(outline)
    phases = [rng.uniform(-1., 1.) for _ in outline]
    clefts = [rng.uniform(.75, 1.12) for _ in outline]
    # Build the cap towards its rim, retaining a level patch at its center.
    cx, cy = axis
    center = mesh.ring([(cx, cy, .035)])[0]
    inner = mesh.ring([(.57*x + .43*cx, .57*y + .43*cy, .02 + .025*p)
                       for (x, y), p in zip(outline, phases)])
    previous = mesh.ring([(x*.97, y*.97, -.12 + .16*p) for (x,y),p in zip(outline,phases)])
    for i in range(n):
        j = (i+1) % n
        mesh.face((center,inner[i],inner[j]), tone(TURF,.98+.025*phases[i]))
        mesh.face((inner[i],previous[i],previous[j],inner[j]), mix(TURF,MOSS,.32+.3*phases[i]))
    for depth, width, shift_x, shift_y, shade in layers:
        next_ring, colors = [], []
        for i, (x,y) in enumerate(outline):
            p = phases[i]
            dip = .077*x - .085*y + .42 * math.sin(.36*x + .7)
            onset = min(1., depth / 3)
            radial = width + .026 * onset * p + .021 * math.sin(i*1.7 + depth*.29) * onset
            next_ring.append((cx + (x-cx)*radial + shift_x,
                              cy + (y-cy)*radial + shift_y,
                              -depth + onset*dip + (.14 + .024*min(depth,14))*p))
            # Oxide is locally exposed by a fracture, not a ring on every side.
            local = mix(shade,SANDSTONE,.14*max(0.,math.cos(i*.75+1.1)))
            colors.append(tone(local,clefts[i]*(.99+.035*math.sin(depth*.4+i))))
        bottom = mesh.ring(next_ring)
        mesh.bridge(previous,bottom,colors)
        previous = bottom
    mesh.face(tuple(reversed(previous)), DEEP_SLATE)


def shard(mesh, x, y, z, rx, ry, length, lean, stone, seed):
    """A fractured rock blade: broad broken shoulder and an eccentric chisel tip."""
    rng = random.Random(seed)
    angular = [(.98,.17),(.57,.84),(-.38,1.),(-1.,.32),(-.84,-.47),(-.07,-.81),(.68,-.69)]
    stretch = [rng.uniform(.87,1.12) for _ in angular]
    profile = ((0,.57),(.05,.95),(.21,1.),(.47,.80),(.52,.85),(.77,.51),(.96,.16),(1,.042))
    if length < 1:
        profile = ((0,.5),(.24,1.),(1,.65))
    previous = None
    for t, width in profile:
        vertices = []
        for i,(a,b) in enumerate(angular):
            f = width * stretch[i] * (1 + .06*math.sin(i*.9+t*5))
            descent = -length*t + ry * (.14*b+.08*a)*width
            vertices.append((x+rx*a*f+lean[0]*t, y+ry*b*f+lean[1]*t, z+descent))
        current = mesh.ring(vertices)
        if previous is None:
            mesh.face(tuple(current),tone(stone,1.13))
        else:
            color = mix(stone,DEEP_SLATE,t*.52)
            mesh.bridge(previous,current,[tone(color,(.79 + .23*stretch[i]) *
                        (.89 if t == .52 else 1.)) for i in range(len(angular))])
        previous = current
    mesh.face(tuple(reversed(previous)),DEEP_SLATE)


def upland(mesh, outline, seed):
    """Short, loose groups of wind-swept conifers, tufts and fallen scree for scale."""
    rng = random.Random(seed)
    for i in (2, 6, 11, 16, 19):
        edge_x, edge_y = outline[i]
        cx, cy = .77*edge_x, .77*edge_y
        for _ in range(3):
            x = cx+rng.uniform(-.8,.8)
            y = cy+rng.uniform(-.7,.7)
            h = rng.uniform(.44,1.48)
            radius = h*.26
            for t,spread in ((.19,1.),(.50,.72)):
                skirt = mesh.ring([(x+radius*spread*math.cos(j*math.tau/5),
                                    y+radius*spread*math.sin(j*math.tau/5),
                                    h*t+rng.uniform(-.045,.045)) for j in range(5)])
                tip = mesh.ring([(x+.17*h*spread,y-.03*h,h*(t+.50))])[0]
                for j,a in enumerate(skirt):
                    mesh.face((a,skirt[(j+1)%5],tip),tone(PINE,rng.uniform(.83,1.14)+t*.24))
                mesh.face(tuple(reversed(skirt)),PINE)
            # A short dark trunk connects the crown to the meadow.
            shard(mesh,x,y,.25*h,.055*h,.055*h,.30*h,(-.035,0),(.21,.15,.085),i)
        for j in range(3):
            x, y = cx+rng.uniform(-1.5,1.5), cy+rng.uniform(-1.3,1.3)
            shard(mesh,x,y,rng.uniform(.09,.24),.24,.18,.26,(.045,.03),LIMESTONE,seed+i+j)


def build_cliff():
    mesh = RockMesh()
    layers = [
        (.55,1.015,0,0,MOSS), (1.07,.985,0,0,mix(MOSS,SLATE,.64)),
        (2.55,1.02,-.08,0,LIMESTONE), (3.25,.955,-.12,0,mix(LIMESTONE,SANDSTONE,.57)),
        (3.54,.895,-.05,.12,SLATE), (5.8,.91,-.16,.20,mix(LIMESTONE,SLATE,.42)),
        (8.65,.86,-.10,.35,SLATE), (9.2,.88,-.18,.32,mix(SLATE,SANDSTONE,.41)),
        (9.75,.788,-.22,.45,DEEP_SLATE), (12.4,.79,-.32,.50,SLATE),
        (16.4,.63,-.5,.75,mix(SLATE,DEEP_SLATE,.35)), (18.6,.48,-.8,.6,DEEP_SLATE),
    ]
    bluff(mesh,CLIFF_OUTLINE,layers,(-1.4,1.1),73)
    # Large detached fracture planes flank the central sheer wall; one undercut
    # overlaps the next, giving different skylines to the opposite approach.
    fins = [
        (-8.8,-3.3,-3.9,2.6,2.5,11.4,1.1,1.2), (-5.3,-5.8,-7.1,2.9,1.8,12.9,.7,1.6),
        (1.1,-6.9,-3.8,2.3,1.85,13.1,-1.6,1.8), (5.,-5.3,-8.2,2.2,2.3,11.8,-1.4,.9),
        (9.0,-2.9,-3.4,2.2,2.2,10.1,-1.4,.3), (7.4,3.4,-5.5,2.8,2.,13.4,-1.2,-1.2),
        (.9,6.9,-3.8,2.6,1.7,11.3,-.4,-.6), (-5.2,5.7,-6.9,2.2,2.3,13.8,1.,-.8),
        (-2.7,-.3,-12.4,4.1,3.9,12.6,-.8,.7), (3.2,1.4,-13.8,3.4,2.5,8.2,.6,-.5),
    ]
    for i, (x,y,z,rx,ry,length,dx,dy) in enumerate(fins):
        shard(mesh,x,y,z,rx,ry,length,(dx,dy),mix(SLATE,LIMESTONE,.19+.12*(i%3)),80+i)
    upland(mesh,CLIFF_OUTLINE,76)
    return mesh.finish("Canyon_CliffWall")


def build_undercroft():
    mesh = RockMesh()
    layers = [
        (.55,1.01,0,0,MOSS), (1.37,1.025,.06,0,mix(LIMESTONE,MOSS,.20)),
        (2.65,.96,.12,0,LIMESTONE), (3.00,.87,.12,-.03,mix(SLATE,SANDSTONE,.43)),
        (4.8,.90,.06,-.12,SLATE), (7.5,.79,.20,-.32,mix(LIMESTONE,SLATE,.63)),
        (8.1,.69,.18,-.37,DEEP_SLATE), (9.65,.66,.21,-.51,SLATE),
        (13.5,.51,.0,-.70,SLATE), (16.7,.38,-.32,-.92,DEEP_SLATE),
    ]
    bluff(mesh,ROOT_OUTLINE,layers,(1.05,-.35),142)
    # An offset central keel and two satellite needles leave large negative
    # spaces underneath the shelf. Their broken tips sit at different heights.
    roots = [
        (1.3,-.95,-8.6,4.7,4.2,25.0,-1.7,-.65), (-5.7,-2.8,-5.6,3.25,3.0,17.5,-1.65,.2),
        (7.2,2.0,-5.4,2.7,3.0,15.8,1.2,1.8), (-4.7,5.4,-4.9,2.35,2.25,12.4,-.7,1.45),
        (.5,5.9,-7.1,2.7,2.1,15.4,-.6,1.2), (4.5,-5.4,-4.9,2.6,2.2,13.3,.7,-.7),
        (-8.9,1.4,-3.3,2.45,2.65,10.4,.2,-.3), (8.5,-2.2,-3.2,2.2,2.25,10.1,-1.4,-.6),
        (-1.9,-6.3,-4.2,2.2,1.7,10.7,-1.1,.3), (3.3,.3,-17.1,1.7,1.7,10.4,1.,-.7),
    ]
    for i,(x,y,z,rx,ry,length,dx,dy) in enumerate(roots):
        shard(mesh,x,y,z,rx,ry,length,(dx,dy),mix(SLATE,LIMESTONE,.08+.12*(i%3)),150+i)
    upland(mesh,ROOT_OUTLINE,148)
    return mesh.finish("Canyon_IslandUndercroft")
