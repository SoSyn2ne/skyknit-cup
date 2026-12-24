"""Glass Garden, a desert moonflower opening around a solar conservatory.

Original coloured solids, authored in Godot metres (+Y up, +Z towards the
approach). Build with tools/world_tour_blender.ps1 -Model dunes_garden.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, V, Y, bez, blend, bpy, inspect, material, tone,
                          SLATE as STONE, METAL, LIGHT as HONEY)

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_garden'
GLB = ROOT / 'godot/art/dunes/garden.glb'
GLASS, WATER = 3, 4
GOLD, SUN, COPPER, AMBER = 'e9a338', 'ffdc81', 'a95332', 'ffe19a'
LIME, JADE, LEAF = 'c3da46', '057567', '68ae38'
WALL, CREAM, SHADE = 'de956c', 'ffe1ac', '874756'
INK, IRIS, AZURE, TEAL, MINT = '151947', '433882', '165bba', '00acbd', '8dffed'


def radial(a):
    return V((sin(a), 0, cos(a)))


def turn(g, base, profile, colours, mat, part, sides=28):
    g.tiers([(base.x, base.y+h, base.z, r, r) for r, h in profile],
            sides, colours, mat, part)


def rim(g, base, radius, thickness, colour=SUN, mat=METAL, sides=28):
    g.tube([base+radial(i*tau/sides)*radius for i in range(sides+1)],
           thickness, colour, mat, n=5, detail='rolled lip')


def rose(g, centre, normal, size):
    """Eight-point inlay with four long rays and a luminous centre stone."""
    right = Y.cross(normal).normalized()
    up = normal.cross(right)
    rays = [(up*cos(i*pi/8)+right*sin(i*pi/8)) *
            (size*(1., .26, .64, .26)[i%4]) for i in range(16)]
    g.piece([[centre+normal*d+r*w for r in rays]
             for d, w in [(-.16, 1.), (.27, .91)]], SUN, METAL, 'compass inlay')
    g.disk(centre+.29*normal, normal, .22*size, .22*size, .5, MINT, WATER,
           'star opal', n=6)


def seed(g, base, width, height, cool=False):
    """Hanging lanterns and the apex use the same blown teardrop profile."""
    shape = [(.08, 0), (.76, .18), (1., .42), (.81, .64), (.21, .94), (.06, 1.)]
    ribs = 3 if width < 2 else 5
    turn(g, base, [(r*width, h*height) for r, h in shape],
         MINT if cool else AMBER, WATER if cool else HONEY, 'light seed', 2*ribs)
    for i in range(ribs):
        path = [base+Y*(h*height)+radial(i*tau/ribs+h*.56)*(r*width) for r, h in shape]
        g.tube(path, .093*width, GOLD, n=4, detail='seed ribs')
    turn(g, base, [(width*.42, -.035*height), (width*.6, .115*height),
                   (width*.21, .16*height)], [COPPER, GOLD, SUN], METAL, 'seed calyx', 8)


def petal(g, index, inner):
    # On the near side the two skirts part over the fountain. In profile
    # the tall, steep inner sepals show above the flatter outstretched ones.
    if inner:
        azimuth = tau*(index+.31)/5
        lift = (3., -5., 1., 5., -3.)[index]
    else:
        azimuth = tau*(index+.5)/7
        lift = (-4., 5., -6., 3., 7., -2., -7.)[index]

    def frame(t):
        if inner:
            radius, dr = 17+18*t+23*t*t-8*t**3, 18+46*t-24*t*t
            y, dy = 98+112*t+(lift-24)*t*t, 112+2*(lift-24)*t
            width = min(.52*radius, 7-6.2*t+17*sin(t*pi))
        else:
            radius, dr = 22+7*t+54*t*t-2*t**3, 7+108*t-6*t*t
            y, dy = 66+108*t+(lift-7)*t*t-24*t**3, 108+2*(lift-7)*t-72*t*t
            width = min(.416*radius, 6-5.1*t+(12+7*t)*sin(t*pi))
        out = radial(azimuth+(-.118 if inner else .086)*t*t)
        normal = (out*dy-Y*dr).normalized()
        return out*radius+Y*y, Y.cross(out)*width, normal

    def pane(t, u, depth=0.):
        c, span, n = frame(t)
        return c+span*u+n*(depth-span.length*(.14*abs(u)+.12*u*u))

    # Actual cut diamonds. A shared lattice locks the edges together as the
    # leaf folds on both axes. The reverse side reflects a warmer horizon.
    rows, cols = 14, 4
    for j in range(rows+1):
        for i in range(-cols, cols+1):
            if (i+j)%2 == 0:
                continue
            corners = [(v/rows, u/cols) for u, v in
                       ((i-1, j), (i, j-1), (i+1, j), (i, j+1))
                       if abs(u) <= cols and 0 <= v <= rows]
            t = j/rows
            glass = blend(INK if inner else IRIS, AZURE, .28+.51*t)
            glass = blend(glass, TEAL, (.16+.57*t)*(.66 if inner else 1.))
            highlight = max(0., cos(1.74*i+.63*j+index*1.8))**6
            glass = blend(glass, '84e9fe', .29*highlight*(.36+t*.64))
            def paint(side, k, p):
                c = glass if side else blend(glass, 'f9808e', .12)
                return tone(c, (1.13, .49, .82, 1.36)[k])
            g.piece([[pane(v, u, d) for v, u in corners] for d in (-.44, .44)],
                    paint, GLASS, 'cut blue crystal')
    # Gold came follows the diagonal seams; the wider arches cross the
    # diamonds, carrying the upper deck like the veins of a leaf.
    for sign in (-1, 1):
        for start in range(-cols-rows, cols, 4):
            path = [pane(j/rows, sign*(j+start)/cols, .46)
                    for j in range(rows+1) if abs(j+start) <= cols]
            if len(path) > 1:
                g.tube(path, .22, GOLD, n=4, detail='brass came')
        edge = [pane(j/rows, sign) for j in range(rows+1)]
        g.tube(edge, [1.35-.70*j/rows for j in range(rows+1)],
               GOLD, n=7, detail='rolled petal edge')
        g.tube([pane(j/rows, sign, .79) for j in range(rows+1)],
               .28, SUN, n=4, detail='edge highlight')
        for side in (-1, 1):
            tracery = [pane(.07+.84*t, sign*.79*sin(pi*t)**.82, side*.69)
                       for t in (j/16 for j in range(17))]
            g.tube(tracery, .52, SUN, n=5, detail='lotus arch')
        # Small hooked offshoots of the main vein rise to the tip.
        for t0 in (.13, .36, .59):
            path = [pane(t0+.227*t, sign*(1-(1-t)**1.78), .69)
                    for t in (k/6 for k in range(7))]
            g.tube(path, [.78, .63, .55, .44, .39, .3, .23],
                   GOLD, n=5, detail='branch vein')
    for side in (-1, 1):
        g.tube([pane(j/rows, 0., side*.61) for j in range(rows+1)],
               [1.43-.94*j/rows for j in range(rows+1)], GOLD, n=6, detail='midrib')
        c, span, n = frame(.68)
        rose(g, c+n*(side*1.36), n*side, min(6., span.length*.54))
    g.tube([pane(.86+j*.014, 0., 1.26) for j in range(11)],
           [.32+.39*sin(pi*j/10) for j in range(11)], AMBER, HONEY,
           n=5, detail='tip reflection')


def conservatory(g):
    # Sunset light shines between the tall petals from this fluted onion roof.
    loft = [(16, 75), (21, 99), (18, 116), (20, 124), (25, 137),
            (24, 145), (21, 153), (13, 162), (7, 170), (3, 179)]
    turn(g, Y*0, loft, [INK, TEAL, INK, IRIS, AZURE, '814380', 'ad4e71',
                        'ee895a', GOLD, SUN], GLASS, 'sunhouse', 48)
    for j in range(12):
        a = j*tau/12
        g.tube([radial(a)*r+Y*h for r, h in loft], 1.06, GOLD, n=7, detail='dome seam')
        for sign in (-1, 1):
            path = [radial(a+sign*tau/24*sin(pi*k/6))*(r+.84)+Y*h
                    for k, (r, h) in enumerate(loft[2:9])]
            g.tube(path, .53, AMBER, HONEY, n=5, detail='sunlit lattice')
        rose(g, radial(a+pi/12)*25.36+Y*137, radial(a+pi/12), 5.25)
    for r, h in [(21, 99), (18, 116), (20, 124), (7, 170)]:
        rim(g, Y*h, r, 1., GOLD, sides=48)
    turn(g, Y*174, [(4., 0), (7., 4), (8., 5), (4., 7)],
         [COPPER, GOLD, SUN, COPPER], METAL, 'summit cup')
    seed(g, Y*180, 6.7, 20.)
    turn(g, Y*198, [(1.1, 0), (2., 1.4), (.21, 11.)],
         [GOLD, SUN, SUN], METAL, 'sundial needle', 8)
    for j in range(5):
        petal(g, j, True)
    for j in range(7):
        petal(g, j, False)


def frond(g, root, a, length, rise, fall, colour):
    """Each ridged leaf opens, folds back on itself, then drops at its tip."""
    out = radial(a)
    right = Y.cross(out)
    rings = []
    for j, width in enumerate((.21, .79, 1., .66, .061)):
        t = j*.25
        p = root+out*(length*t)+Y*(rise*t-fall*t*t)
        normal = (out*(2*t*fall-rise)+Y*length).normalized()
        w = length*width*.195
        rings.append([p+normal*w*.37, p+right*w, p-normal*.106*w, p-right*w])
    def paint(j, i, p):
        return blend(JADE, colour, (.33+.15*j)*(.56 if i == 2 else 1.))
    g.piece(rings, paint, STONE, 'folded leaves')


def palm(g, root, a, h):
    crown = root+Y*h+radial(a)*h*.15
    trunk = bez(root, root+Y*h*.49, crown-radial(a)*h*.19-Y*h*.23, crown, n=5)
    g.tube(trunk, [h*f for f in (.09, .064, .053, .048, .05, .086)],
           '9e613e', STONE, n=7, detail='date palm')
    for j in range(12):
        high = j >= 7
        length = h*((.47 if high else .69)+.075*sin(j*4.74))
        frond(g, crown, a+j*2.399, length, length*(1.95 if high else 1.17),
              length*(1.49+.18*sin(3.*j)), (LEAF, LIME, '319449', '78ac34')[j%4])


def vine(g, base, a, length):
    path = [base-Y*(length*t)+radial(a)*(2.3*sin(t*pi))
            +radial(a+pi/2)*(1.43*sin(8*t)) for t in (j/8 for j in range(9))]
    g.tube(path, [.63-j*.06 for j in range(9)], JADE, STONE, n=5, detail='hanging vine')
    for j, p in enumerate(path[1:-1]):
        frond(g, p, a+(-1)**j*1.29, 4.15-.23*j, 1.2, 3.5, LIME if j%2 else LEAF)
    seed(g, path[-1]-Y*3.3, 1.03, 3.55, cool=True)


def terraces(g):
    # Three setbacks with inlaid chevron walks. The outermost walk receives
    # the waterfalls, the other two carry the stems of the hanging gardens.
    for level, (radius, base, h) in enumerate(((84, -20, 13), (65, 12, 30), (46, 29, 48))):
        turn(g, Y*0, [(radius-3, base), (radius-4, h-14), (radius-2, h-12),
                      (radius-2, h-2.2), (radius, h-1.4), (radius, h-.48), (radius-.6, h)],
             [SHADE, WALL, CREAM, WALL, SHADE, CREAM, CREAM], STONE, 'sandstone courses', 84)
        turn(g, Y*0, [(radius-1.73, h-11), (radius-1.73, h-3.13)],
             [INK, IRIS if level%2 else AZURE], GLASS, 'tiled frieze', 84)
        rim(g, Y*(h-2.7), radius-1.94, .59, GOLD, sides=84)
        rim(g, Y*(h-11), radius-1.89, .54, GOLD, sides=84)
        rim(g, Y*(h+.3), radius-1., .61, SUN, sides=84)
        for i in range(21):
            a = tau*i/21
            out = radial(a)
            centre = out*(radius-1.58)+Y*(h-7.)
            rose(g, centre, out, 3.76)
            # Opposing tips on each tile give the bands a woven edge.
            for sign in (-1, 1):
                path = [radial(a+sign*t*pi/21)*(radius-1.47)+Y*(h-7+offset)
                        for t, offset in ((.09, -3.72), (.62, -2.1), (1., 0),
                                          (.62, 2.1), (.09, 3.72))]
                g.tube(path, .25, GOLD, n=4, detail='woven frieze')
        for i in range(42):
            a = tau*i/42+pi/42
            loop = [(a-pi/42, radius-8), (a, radius-2.), (a+pi/42, radius-8),
                    (a, radius-16.)]
            g.piece([[radial(angle)*r+Y*(h+d) for angle, r in loop] for d in (-.23, .14)],
                    TEAL if i%3 else IRIS, GLASS, 'mosaic lozenge')
    for i in range(7):
        a = tau*i/7
        deck = radial(a)*76+Y*13
        turn(g, deck, [(10.5, -.5), (11.7, 1.2), (11.3, 2.6), (10.8, 2.8)],
             [WALL, CREAM, SHADE, GOLD], STONE, 'catch basin')
        turn(g, deck, [(10.3, 2.74), (10.3, 3.04)], TEAL, GLASS, 'reflecting pool')
        for r in (4.6, 8.9):
            rim(g, deck+Y*3.14, r, .17, MINT, WATER, 20)
        for j in range(2):
            palm(g, radial(a+.31+j*.27)*72+Y*13, a+j, 15+3*sin(7.6*i+j))
            palm(g, radial(a+.17+j*.51)*53+Y*30, a+2*j, 17-2*cos(3.32*i+j))
    turn(g, Y*0, [(31, 47), (32, 50), (25, 54), (19, 65), (18, 72),
                  (21, 81), (26, 89), (21, 93)], [INK, GOLD, IRIS, INK, AZURE, TEAL, IRIS, INK],
         GLASS, 'fluted pedestal', 56)
    for i in range(14):
        out = radial(tau*i/14)
        path = [out*r+Y*y for r, y in ((32, 49), (26, 55), (20, 65), (19, 72), (22, 81), (26, 89))]
        g.tube(path, [1.7, 1.27, .78, .86, 1.34, 1.63], GOLD, n=6, detail='pedestal flutes')


def balcony(g, index):
    """The seven cup gardens stand between the outer petals on paired arches."""
    a = tau*index/7
    out, right = radial(a), radial(a+pi/2)
    height = (92, 83, 89, 79, 96, 86, 81)[index]
    deck = out*63+Y*height
    for sign in (-1, 1):
        root = radial(a+sign*.28)*32+Y*45
        anchor = deck+right*sign*3-Y*7
        path = bez(root, root+out*4+Y*22, anchor-out*26-Y*2, anchor)
        g.tube(path, [5.1, 4.7, 4.2, 3.8, 3.2, 3., 3.1, 3.2, 3.4, 3.7, 3.8, 4., 4.6],
               WALL, STONE, n=8, detail='arched buttress')
        g.tube([p+right*(sign*3.13) for p in path], .72, GOLD, detail='arch piping')
        g.tube(bez(out*20+Y*66, root+Y*31, anchor-Y*4, deck-Y*12),
               1.3, COPPER, detail='gallery brace')
    turn(g, deck, [(3, -16), (7, -11.7), (12, -9), (15.2, -7), (17., -4),
                   (17., -1.8), (18., -1.4), (17.8, 0.)],
         [SHADE, WALL, CREAM, WALL, SHADE, WALL, CREAM, CREAM], STONE, 'garden shell')
    turn(g, deck, [(15.55, -7.1), (17.5, -3.95), (17.5, -2.)],
         [TEAL, INK, AZURE], GLASS, 'garden tiles')
    rim(g, deck-Y*7, 15.5, .52, GOLD)
    rim(g, deck-Y*1.6, 18., .62)
    rim(g, deck+Y*.4, 17.5, .47, GOLD)
    for j in range(9):
        normal = radial(a+(j-4)*tau/14)
        rose(g, deck+normal*17.75-Y*3.95, normal, 2.28)
    # The high jets appear through the open collar, then spill down over
    # the lips into the lower pools in narrow blue ribbons.
    turn(g, deck, [(10.1, -.1), (10.9, .88), (10.3, 1.5)],
         [INK, GOLD, SUN], METAL, 'fountain bowl')
    turn(g, deck, [(9.9, 1.4), (9.9, 1.7)], TEAL, GLASS, 'upper pool')
    rim(g, deck+Y*1.83, 8.3, .23, MINT, WATER, 24)
    for sign in (-1, 1):
        jet = []
        for j in range(17):
            t = j/16
            p = deck+out*(6*t)+right*(sign*(2+3*t))
            jet.append(p+Y*(1.42+4*(19+index%3*3)*t*(1-t)))
        g.tube(jet, [.75-.46*sin(pi*j/16) for j in range(17)], MINT, WATER,
               n=5, detail='fountain jet')
        start = deck+out*16.8+right*(sign*2.37)+Y*.83
        g.tube([deck+out*9+right*(sign*2.37)+Y*1.57, start],
               .77, TEAL, GLASS, n=6, detail='overflow channel')
        end = out*77+right*(sign*2.5)+Y*15.91
        fall = bez(start, start+out*6+Y*.34, end+out*5+Y*24, end, n=13)
        g.tube(fall, [1.15-.65*sin(pi*j/13) for j in range(14)], TEAL, GLASS,
               n=6, detail='spillway')
        g.tube([p+out*.60 for p in fall], .24, MINT, WATER, n=4, detail='chute glint')
        palm(g, deck+right*(sign*12.5)-out*4, a+sign*1.61, 14+2.6*sin(index*7.3+sign))
        vine(g, deck+radial(a+sign*.46)*17.7, a+sign*.58, 19+sign*3.6+3*cos(index))
        for j in range(2):
            plant = deck+radial(a+sign*(.65+j*.59))*14.5
            for k in range(7):
                frond(g, plant, a+k*tau/7, 3.7+sin(k*3.19), 9.+sin(k), 6.,
                      (JADE, LEAF, LIME)[k%3])
            seed(g, plant+Y*1.4, 1.35, 5.5, cool=(j == 1))


def blades(g):
    # Swept brass sepals bridge each fountain. A narrow, gilded almond
    # surrounds the warm lantern suspended from the two converging tips.
    for index in range(7):
        a = tau*index/7
        out, right = radial(a), radial(a+pi/2)
        high = (156, 139, 161, 142, 157, 146, 152)[index]
        tip = out*69+Y*high
        for sign in (-1, 1):
            root = radial(a+sign*.21)*18+Y*74
            curve = bez(root, root+out*38+right*sign*6+Y*20,
                        tip+out*5+right*(20*sign)-Y*15, tip, n=16)
            rings = []
            for j, p in enumerate(curve):
                direction = (curve[min(16, j+1)]-curve[max(0, j-1)]).normalized()
                normal = right.cross(direction).normalized()
                width = 1.46+1.06*cos(j*.39)
                rings.append([p+normal*width*1.2, p+right*width,
                              p-normal*width, p-right*width])
            g.piece(rings, lambda j, i, p: (SUN, GOLD, COPPER, 'e58835')[i],
                    METAL, 'curved blade')
            g.tube([r[0] for r in rings], .28, AMBER, HONEY, n=4, detail='blade edge')
            lower = tip-Y*30
            hook = bez(tip, tip+right*(sign*12)-Y*12, lower+right*(sign*11)+Y*8,
                       lower, n=10)
            g.tube(hook, .67, SUN, n=6, detail='pendant cage')
        seed(g, tip-Y*24, 4.36, 17.)
        g.tube([tip-Y*8, tip+Y*1], .54, GOLD, n=5, detail='pendant chain')
        turn(g, tip, [(1.45, -1), (2.38, 1), (.19, 10)],
             [COPPER, GOLD, SUN], METAL, 'blade finial', 8)


def build(g):
    sections = {}
    for sculpt in (terraces, conservatory, blades, balcony):
        start = len(g.faces)
        if sculpt is balcony:
            for i in range(7):
                balcony(g, i)
        else:
            sculpt(g)
        sections[sculpt.__name__] = sum(len(f)-2 for f in g.faces[start:])
    return sections


def main():
    QA.mkdir(parents=True, exist_ok=True)
    GLB.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    mats = [material('Moonflower · pink sandstone and date leaves', .74),
            material('Moonflower · chased brass', .31, .43),
            material('Moonflower · honey lamps', .26, .06, (1., .403, .064)),
            material('Moonflower · cut cobalt and turquoise', .16, .18),
            material('Moonflower · aqua opals', .21, .08, (.019, .55, .79))]
    g = Carving('garden')
    sections = build(g)
    assert sum(sections.values()) <= 175000, sections
    obj = g.finish(mats, release_geometry=True)
    parts = g.parts
    del g
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Glass Garden.blend'))
    from tour_paint import painted_glb
    painted_glb(obj, GLB)
    audit = inspect(GLB, parts)
    audit['sections'] = sections
    audit['materials'] = [mat.name for mat in mats]
    audit['bounds_contract'] = dict(min_y=-20, max_y=210, radius=89)
    (QA/'glb-audit.json').write_text(json.dumps(audit, indent=2), encoding='utf8')
    assert audit['bounds'][1][0] == -20 and audit['bounds'][1][1] <= 210
    assert audit['max_radius'] <= 89.
    assert audit['primitives'] == len(mats) == 5
    assert audit['triangles'] == sum(sections.values())
    print('PASS garden', audit['triangles'], 'triangles,', audit['primitives'], 'draws')


if __name__ == '__main__':
    main()
