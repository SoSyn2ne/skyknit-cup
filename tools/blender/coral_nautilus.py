"""Twin nautilus portal and pearl lights of the Coral Palace.

Run python -B tools/world_tour_blender.py coral_nautilus. Measurements are in
game metres, +Y upward, +Z facing the approaching rider. All relief is solid.
"""
from math import cos, pi, sin, sqrt, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, Carving, blend, linear, material, tone
from tour_paint import painted_glb

ART = ROOT / 'godot/art/coral'
SHELL, METAL, PEARL = range(3)
BRONZE, OCHRE, GOLD, HONEY, FOIL = '994420', 'd87827', 'ffb032', 'ffcf66', 'fff0ae'
ROSE, LILAC, SALMON, CREAM, BLUSH = 'c47787', 'd7bce5', 'ffab91', 'ffefd2', 'ffd1c3'
DEEP, REEF, SKY = '23395b', '4a6289', 'a5adc5'


def bezier(controls, t):
    a, b, c, d = controls
    s = 1-t
    return a*s**3 + b*(3*s*s*t) + c*(3*s*t*t) + d*t**3


def curve(*controls):
    return tuple(V(v) for v in controls)


class Conch(Carving):
    def valve(self, columns, rows, surface):
        """Join both sides of a fluted shell with a curved wall at each lip."""
        def quad(a, b, c, d, smooth=True):
            self.faces.append((a, b, c, d))
            self.materials.append((SHELL, smooth))

        front = len(self.vertices)
        step = columns+1
        count = step*(rows+1)
        for side in (1, -1):
            start = len(self.vertices)
            for j in range(rows+1):
                for i in range(columns+1):
                    point, tint = surface(i/columns, j/rows, side)
                    x, y, z = self.place(point)
                    self.vertices.append((x, -z, y))
                    self.pigment.append((*linear(tint), 1.))
                    k = start + j*step+i
                    if j and i:
                        quad(k-step-1, k-step, k, k-1)
        # The end points of adjacent edges are shared, including along the
        # entire passage under the arch where a flat n-gon would cut corners.
        for start, stride, length in ((front, 1, columns), (front+rows*step, 1, columns),
                                      (front, step, rows), (front+columns, step, rows)):
            for i in range(length):
                a = start+i*stride
                b = a+stride
                quad(a, b, b+count, a+count, False)


def pearl(g, center, radius, n, rows):
    rings = []
    for j in range(rows+1):
        latitude = (j/rows-.5)*(pi-.10)
        rings.append([V(center)+radius*V((cos(latitude)*cos(a), sin(latitude),
                                          cos(latitude)*sin(a))) for a in (tau*i/n for i in range(n))])

    def iridescence(j, i, p):
        # Painted waterline, sky and sun catchlight under a polished clear surface.
        x, y, z = (rings[j][i]-V(center))/radius
        hue = blend('dc7ebd', '71d5fc', (.5+.5*sin(3.1*x-4*y))*.89)
        hue = blend(hue, 'ffcf83', min(1., max(0., -y+.17)))
        hue = blend(hue, 'fff9e9', .73*abs(y)**2+.15)
        highlight = max(0., -.42*x+.56*y+.713*abs(z))
        return blend(hue, 'ffffff', min(1., highlight**14*1.55))

    g.piece(rings, iridescence, PEARL, 'pearl', smooth=True)


# Each rib has its own curvature, from the whorl out to a horn of the lip.
# Consecutive horns are joined by concave, swept scallops rather than straight
# lines. The tallest one curls inward to form the wing beside the keystone.
RIBS = [
    curve((38.5,17.6), (32.8,31.1), (10.1,30.8), (12.6,48.0)),
    curve((40.0,19.4), (37.7,26.5), (28.1,31.8), (35.4,40.0)),
    curve((42.6,20.9), (42.6,27.4), (42.5,32.5), (47.7,36.5)),
    curve((45.7,21.6), (47.5,26.5), (54.5,31.1), (63.7,29.7)),
    curve((49.5,21.2), (54.4,25.4), (63.1,24.9), (69.4,20.6)),
    curve((53.3,18.9), (58.4,21.2), (66.2,16.8), (69.2,10.9)),
    curve((55.5,15.7), (62.3,15.6), (66.3,10.2), (65.7,3.3)),
    curve((55.9,11.7), (60.6,10.0), (62.4,4.0), (60.4,-1.2)),
    curve((54.6,7.8), (56.8,5.2), (56.0,1.3), (54.4,-2.0)),
    curve((51.1,4.8), (51.7,2.1), (49.8,-.2), (47.6,-1.4)),
    curve((47.5,4.2), (45.6,3.3), (43.2,2.6), (41.0,1.5)),
]
LIP_HANDLES = [
    ((13.9,32.4), (29.5,41.5)), ((38.1,34.7), (44.0,37.5)),
    ((50.1,31.0), (60.3,32.0)), ((62.0,25.6), (66.9,23.0)),
    ((66.0,18.2), (67.3,13.6)), ((66.1,10.1), (64.9,5.7)),
    ((63.0,3.3), (61.1,1.6)), ((57.3,.3), (56.3,-1.3)),
    ((51.8,-1.2), (49.3,-1.1)), ((46.2,.5), (43.4,1.4)),
]


def wing(u, v, side):
    lobes = len(LIP_HANDLES)
    k = min(lobes-1, int(u*lobes))
    f = u*lobes-k
    r, s = RIBS[k:k+2]
    edge = bezier((r[-1], *map(V, LIP_HANDLES[k]), s[-1]), f)
    controls = [r[i].lerp(s[i], f) for i in range(3)] + [edge]
    x, y = bezier(controls, v)
    # A steep fold, a softer counter-ridge, and a wide trough in each flute.
    phase = f*tau*(2 if k<3 else 1)
    crest = (.5-.5*cos(phase))**.60
    ridge = (.5+.5*cos(phase-.31))**6
    d = 5.9-4.45*v**1.4 + (crest*1.1+ridge*.32)*(.62+.38*sin(pi*v))
    d -= max(0., 1-u*10)*v
    tint = blend('be7082', 'd4bef0', .5+.46*cos(phase-2.35+.65*v))
    tint = blend(tint, CREAM, .10+.72*ridge+.19*crest+.08*sin(phase))
    tint = blend(tint, 'ffc8ad', .33*v**4+.16*sin(u*18.)**2)
    return V((x, y, side*d)), tone(tint, .88+.15*sin(v*pi)+.09*v)


def moulding(g, points, depths, widths, label):
    """Cast an arched, chamfered rail following an outline in the XY plane."""
    rails = []
    profile = [(-1,.82),(-.63,1.),(.40,1.),(1,.68),(1,-.68),(.40,-1.),(-.63,-1.),(-1,-.82)]
    for k, (p, depth, width) in enumerate(zip(points, depths, widths)):
        t = points[min(k+1,len(points)-1)]-points[max(0,k-1)]
        normal = V((-t.y, t.x, 0)).normalized()
        rails.append([p+normal*(width*x)+Z*(depth*z) for x, z in profile])
    tints = [OCHRE, HONEY, FOIL, GOLD, OCHRE, HONEY, FOIL, BRONZE]
    g.piece(rails, lambda j,i,p: tints[i], METAL, label)


def mantle(g):
    segments = len(LIP_HANDLES)*8
    g.valve(segments, 11, wing)
    for boundary, n, label in ((lambda t: wing(t, 1., 1), segments, 'horns'),
                               (lambda t: wing(0., t, 1), 21, 'swept lip')):
        points, depths, widths = [], [], []
        for j in range(n+1):
            t = j/n
            x, y, z = boundary(t)[0]
            points.append(V((x,y,0)))
            depths.append(z+.30)
            widths.append(.28+.41*min(1., t*18.) if n==segments else .78-.55*t**5)
        moulding(g, points, depths, widths, label)


def whorl(g):
    # Convex spiral relief continues around both faces, with the narrow
    # throat buried into the wing and wide shoulder riding over its folds.
    def point(t, angle, side):
        radial = .34+.66*t
        ridge = (.5+.5*cos(12*angle+8*t))**1.7
        z = 5.05+4.40*sqrt(max(0., 1.-t*t)) + .85*t*ridge
        x, y = 46.8+9.68*t*cos(angle), 12.8+9.9*t*sin(angle)
        hue = blend('cc8084', LILAC, .48+.38*sin(12*angle+8*t))
        hue = blend(hue, CREAM, .22+ridge*.72)
        return V((x,y,z*side)), tone(hue, radial*.29+.77)

    rings, colors = [], []
    for side in (-1, 1):
        for j in (range(11) if side<0 else reversed(range(11))):
            t = sin(.028 + (pi/2-.028)*j/10)
            section = [point(t, tau*i/70, side) for i in range(70)]
            rings.append([p for p, _ in section])
            colors.append([c for _, c in section])
    g.piece(rings, lambda j,i,p: colors[j][i], SHELL, 'fluted scroll', smooth=True)

    for side in (-1, 1):
        pts, radii = [], []
        for j in range(92):
            u = j/91
            t = .035+.94*u*u+.220*sin(pi*max(0., (u-.635)/.365))
            angle = 2.62-12.6*(1-u)
            p = point(t, angle, side)[0]
            p.z = side*(5.25+4.5*sqrt(1.-t*t)+.44*t)
            radius = .17+.50*u**1.55
            pts.append(p+Z*(side*radius*.27))
            radii.append(radius)

        def twist(j, i, p):
            # Bronze recesses alternate with bright facets on the spiral edge.
            k = .5+.5*cos(tau*i/8-.21*j)
            return blend(blend('853812', GOLD, .08+.89*k), HONEY, .52*k**4)

        g.tube(pts, radii, twist, METAL, 8, 'twisted gold', wide=1.11)
        g.disk((46.8,12.8,side*9.4), Z*side, .31,.31,.32, HONEY, METAL, n=10)
        # Return the lip around the shoulder and into the reef. Its relief
        # sits on the outside of the same whorl on the way out of the gate.
        rim, taper = [], []
        for j in range(15):
            a = 2.62+1.70*j/14
            p = point(.979,a,side)[0]
            p.z = side*(6.81-.48*j/14)
            rim.append(p)
            taper.append(.46-.28*j/14)
        g.tube(rim, taper, HONEY, METAL, 6, 'return')


def clasp(g):
    for controls, span, depth, label in [
        (curve((39.0,18.3,0),(33.3,33.3,0),(11.6,36.9,0),(3.2,33.25,0)),
         1.43, 4.1, 'lower arch'),
        (curve((17.,33.9,0),(12.8,34.6,0),(7.8,38.5,0),(3.20,41.1,0)),
         1.32, 3.2, 'pearl claw'),
    ]:
        points, depths, widths = [], [], []
        lower = label == 'lower arch'
        for j in range(-2 if lower else 0,23):
            t = j/22
            r = .06+.94*(1.-t**5)
            points.append(bezier(controls,t))
            widths.append(span*r*(.88+.20*cos(7*t))*(1. if lower else min(1., .05+5.*t)))
            depths.append(depth*r)
        moulding(g, points, depths, widths, label)
        for side in (-1, 1):
            g.tube([p+Z*(side*d) for p,d in zip(points,depths)],
                   [.22*w for w in widths], HONEY, METAL, 5, 'raised edge')

        if lower:
            # A recessed amber stripe is visible when crossing beneath the arch.
            inlay = []
            for k,p in enumerate(points):
                t = points[min(len(points)-1,k+1)]-points[max(0,k-1)]
                inlay.append(p+V((-t.y,t.x,0)).normalized()*widths[k])
            g.tube(inlay, [.19*w for w in widths], OCHRE, METAL, 6, 'inset', wide=2.4)

    # Chased backing web between the two talons, also linking the pearl seat.
    web = []
    for x, y, h, d in [(4.,37.1,2.95,1.9),(6.1,36.71,2.43,2.31),
                       (9.,35.76,1.63,2.48),(13.,34.92,.61,2.65),(16.,34.,.09,.18)]:
        web.append([V((x,y+dy*h,z*d)) for dy,z in
                    ((1,0),(.52,1),(0,.61),(-.52,1),(-1,0),(-.52,-1),(0,-.61),(.52,-1))])
    g.piece(web, lambda j,i,p: [BRONZE,GOLD,BRONZE,HONEY,OCHRE,GOLD,BRONZE,HONEY][i],
            METAL, 'clasp')


def foot(g):
    g.tiers([(51.5,-5,0,14.3,11.4),(52.,-1.2,0,13.2,10.8),(51.8,.9,0,12.,9.3),
             (51,1.5,0,10.4,8.4)], 13, [DEEP,REEF,REEF,SKY], rough=.09)
    for x, z, w, h in [(40.7,2.0,3.1,7.7), (43.5,7.9,3.85,4.8), (47.9,9.6,2.65,2.6),
                        (58.4,7.2,4.1,2.3), (63.1,2.5,3.3,3.8), (41.7,-6.8,3.7,5.4),
                        (46.6,-8.7,3.4,2.7), (60.2,-7.6,4.,2.6)]:
        g.tiers([(x,-3,z,w,w*.73),(x,h*.42,z,w*.83,w*.54),
                 (x+.41,h*.91,z-.18,w*.55,w*.49),(x+1.,h,z-.45,w*.21,w*.27)],
                6, [DEEP,'3b5277','75829e',SKY], phase=x*.71, rough=.14)


def nautilus():
    g = Conch('nautilus')
    for sign in (1, -1):
        g.place = lambda p: V((sign*p[0],p[1],p[2]))
        mantle(g)
        whorl(g)
        clasp(g)
        foot(g)
    g.place = V
    g.tube([(5.18*cos(a),37.1+5.18*sin(a),0) for a in (tau*j/44 for j in range(45))],
           .32, GOLD, METAL, 8, 'bezel', wide=2.4)
    pearl(g, (0,37.1,0), 5.32, 32, 20)
    return g


def pearl_post():
    g = Conch('pearl_post')
    g.tiers([(0,0,0,1.93,1.93),(0,.74,0,1.86,1.86),(0,1.12,0,1.48,1.48),
             (0,1.42,0,1.33,1.33)], 10, [DEEP,REEF,SKY,'d6e2ef'])
    g.tiers([(0,y,0,r,r) for y,r in [(1.1,1.57),(1.39,1.62),(1.56,1.25),(1.88,1.18),
                                     (2.23,.71),(5.96,.48),(6.67,.66),(7.31,1.19),
                                     (7.51,1.49),(7.85,1.57),(7.96,1.22)]],
            12, [BRONZE,HONEY,OCHRE,GOLD,BRONZE,GOLD,BRONZE,GOLD,FOIL,BRONZE,HONEY], METAL)
    for k in range(6):
        a = tau*k/6
        radial = V((cos(a),0,sin(a)))
        tangent = V((-sin(a),0,cos(a)))
        g.tube([V((0,y,0))+radial*r for r,y in [(.83,1.87),(.69,2.52),(.51,5.95),(.78,6.85)]],
               [.18,.15,.10,.16], CREAM, SHELL, 6, 'ivory inlay')
        rings = []
        for r,y,w,d in [(.55,6.59,.23,.12),(.92,7.47,.47,.20),(1.41,8.0,.67,.26),
                        (1.72,8.54,.40,.17),(1.94,8.79,.03,.03)]:
            center = radial*r+V((0,y,0))
            rings.append([center+tangent*(w*sin(t))+radial*(d*cos(t))
                          for t in (tau*i/6 for i in range(6))])
        g.piece(rings, lambda j,i,p: [HONEY,GOLD,OCHRE,BRONZE,GOLD,FOIL][i], METAL, 'lotus cup')
    pearl(g, (0,9.97,0), 1.97, 20, 12)
    return g


def jewel():
    g = Conch('jewel')
    g.tiers([(0,0,0,2.1,2.1),(0,.53,0,1.79,1.79),(0,.78,0,1.22,1.22)],
            9,[DEEP,REEF,SKY])
    g.tiers([(0,y,0,r,r) for y,r in [(.45,1.7),(.69,1.8),(.83,1.31),
                                      (1.21,1.06),(1.93,1.67),(2.17,1.6)]],
            10, [OCHRE,HONEY,BRONZE,GOLD,HONEY,BRONZE], METAL)

    def valve(u, v, side):
        a = (u-.5)*2.45
        rib = sin(pi*7*u)**2
        x = sin(a)*(.47+v*(3.07+.24*rib))
        h = v*(.83+.19*cos(2*a)+.06*rib)
        y = 1.56+h*(1.76 if lower else 4.91)
        z = -.64+h*(3.18 if lower else -1.22)
        relief = .12+.23*rib*v
        if lower:
            y -= side*relief
        else:
            z += side*relief
        tint = blend(ROSE, BLUSH if lower else SALMON, rib*.7+.28)
        return V((x,y,z)), blend(tint, CREAM, .58*v**2+.27*rib)

    for lower in (False, True):
        g.valve(28, 5, valve)
        pts = [valve(i/28, 1., -1 if lower else 1)[0] for i in range(29)]
        g.tube(pts, .119, HONEY, METAL, 6, 'scalloped lip')
    pearl(g, (0,4.02,.42), 1.55, 18, 11)
    return g


def build():
    ART.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [material('Coral · fluted nacre', .40, .07),
            material('Coral · honey gold', .29, .48),
            material('Coral · dawn pearl', .19, .10, (.065,.038,.046))]
    for builder, budget in [(nautilus, 32000), (pearl_post, 3000), (jewel, 3000)]:
        g = builder()
        obj = g.finish(mats, release_geometry=True)
        mesh = obj.data
        mesh.calc_loop_triangles()
        count = len(mesh.loop_triangles)
        print(g.name, count, 'triangles', flush=True)
        assert count <= budget
        painted_glb(obj, ART/(g.name+'.glb'))
        bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.meshes.remove(mesh)


if __name__ == '__main__':
    build()
