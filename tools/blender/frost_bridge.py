"""Royal crossing of Frost Citadel. Run in Blender 4.5 background with --python.

Metres, Godot axes. Flight passes north under the striped arch, returns west
along the snowy gallery. All stone, carved details and fabric are geometry.
"""
from math import cos, sin, pi, tau, hypot
from pathlib import Path
from random import Random
import json
import struct

import bpy

ROOT = Path(__file__).resolve().parents[2]
GLB = ROOT / "godot/art/frost/bridge.glb"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_bridge"
rng = Random(333)

# Author in sRGB, store in Blender's corner attribute, export linear COLOR_0.
SNOW, ICE, FROST = "FBFFFF", "B4D7F8", "D6E7FA"
IVORY, PEARL, LIMESTONE = "FFEDD5", "F9E6CB", "E7CFB8"
SHADE, ASH, MORTAR = "AD9FA5", "8C89A4", "776E89"
BLUE, NIGHT, SLATE, LAPIS = "29346F", "19244A", "4C649E", "374D8F"
BRONZE, GOLD, LIGHT, DARK = "B56A2C", "F7AB32", "FFDD77", "795029"
CRIMSON, CHERRY, WINE = "B60835", "D4173E", "78082A"
PANE, FLAME = "FFAA34", "FFE588"
STONE = [IVORY, PEARL, "EEDCCB", "FAE5D2", "E9D3C3", "F8E1CB"]

verts, faces, pigment = [], [], []


def vertex(x, y, z):
    verts.append((x, -z, y))
    return len(verts) - 1


def face(indices, color):
    faces.append(indices)
    pigment.append(color)


def panel(poly, z0, z1, color, rim=None, front=True):
    """Extrude a vertical cut stone or relief on either face of the bridge."""
    if z0 > z1:
        z0, z1 = z1, z0
    if sum(x*poly[i-1][1] - y*poly[i-1][0] for i, (x, y) in enumerate(poly)) > 0:
        poly = poly[::-1]
    a = [vertex(x, y, z0) for x, y in poly]
    b = [vertex(x, y, z1) for x, y in poly]
    if front or z1 < 0:
        face(a[::-1], color)
    if front or z0 > 0:
        face(b, color)
    for i in range(len(poly)):
        face([a[i-1], a[i], b[i], b[i-1]], rim or color)


def line(a, b, w, z, color, thickness=.24):
    dx, dy = b[0]-a[0], b[1]-a[1]
    u = w*.5/hypot(dx, dy)
    bx, by = -dy*u, dx*u
    panel([(x+bx, y+by) for x, y in (a, b)] + [(x-bx, y-by) for x, y in (b, a)],
          z - (thickness if z > 0 else -thickness), z, color, front=False)


def gemstone(x, y, z, w, h, color):
    # A folded diamond with a raised centre.
    cycle = [vertex(x-u, y+v, z) for u, v in [(0, h), (w, 0), (0, -h), (-w, 0)]]
    tip = vertex(x, y, z + (.45 if z > 0 else -.45))
    if z < 0:
        cycle.reverse()
    for i in range(4):
        face([cycle[i-1], cycle[i], tip], color)


def turn(x, z, start, levels, n=8, yaw=0):
    """Stepped tower profile with cold indirect color below the ledges."""
    angles = [yaw + (i-.5)*tau/n for i in range(n)]

    def ring(y, radius):
        return [vertex(x+sin(a)*radius, y, z+cos(a)*radius) for a in angles]

    bottom = ring(*start)
    face(bottom[::-1], ASH)
    for y, radius, color in levels:
        top = ring(y, radius)
        for i in range(n):
            face([bottom[i-1], bottom[i], top[i], top[i-1]],
                 color[(i-1) % len(color)] if isinstance(color, (tuple, list)) else color)
        bottom = top
    face(bottom, color[0] if isinstance(color, (tuple, list)) else color)


def flake(x, y, z, r, tint=LIGHT, thickness=.24):
    """Six chiselled branches. The fork tips and stem are separate bevels."""
    for i in range(6):
        a = tau*i/6

        def xy(u, v):
            return x+r*(u*cos(a)+v*sin(a)), y+r*(v*cos(a)-u*sin(a))

        line(xy(0, .03), xy(0, 1), r*.084, z, tint, thickness)
        for side in [-1, 1]:
            line(xy(0, .48), xy(.26*side, .73), r*.072, z, tint, thickness)
        line(xy(0, .34), xy(.294, .17), r*.07, z, GOLD, thickness)
    gemstone(x, y, z, .16*r, .21*r, IVORY)


def lantern(x, y, z, scale=1.):
    turn(x, z, (y-.12, .53*scale),
         [(y+dy*scale, r*scale, m) for dy, r, m in [
             (.28, .6, GOLD), (.6, .31, DARK), (1.5, .25, BRONZE),
             (1.86, .83, DARK), (2.12, .89, GOLD), (3.9, 1.09, FLAME),
             (4.15, 1.32, BRONZE), (4.29, 1.29, GOLD), (4.55, 1.25, SNOW),
             (5.02, .39, BLUE), (5.56, .08, GOLD)]], 6)
    for j in range(6):
        a = tau*(j+.5)/6
        turn(x+cos(a)*scale*.99, z+sin(a)*scale*.99,
             (y+1.92*scale, .10*scale), [(y+4.1*scale, .095*scale, DARK)], 4)


def banner(x, sign, z, y, w, h):
    """Deeply pleated pennant, forked hem lifted away from the pier in the wind."""
    def sheet(u, t):
        # A calm field behind the stitched snowflake, increasing folds below it.
        start = t*t
        wave = .3*cos(6.5*u+4*t) + .19*sin(10*u-6*t)
        return (x+w*u - 2.1*start - 1.45*t**4 + .55*t*sin(9*t),
                y-h*t + 7*(1-abs(u))*t**5 - .68*(1-u*u) + .57*u*t,
                sign*(z+1.+wave*(.5+2.9*start)+start*(1.85+2.45*t**2)))

    # Two-sided woven cloth keeps the fluttering tips readable from below.
    us = [-1., -.899, -.84, -.78, -.64, -.46, -.32, -.17, 0, .2, .37, .51, .69, .78, .84, .899, 1.]
    bands = [0., .12, .22, .35, .46, .58, .68, .79, .87, .93, .946, .989, 1.]
    prior = None
    for t in bands:
        rim = [vertex(*sheet(u, t)) for u in us]
        if prior:
            for i in range(1, len(rim)):
                if t == .989 or i in [1, len(rim)-1]:
                    color = "FFB83C"
                elif t == 1 or i in [2, len(rim)-2]:
                    color = WINE
                elif i in [3, len(rim)-3]:
                    color = CHERRY
                elif i in [4, len(rim)-4]:
                    color = CRIMSON
                else:
                    color = "B90934"
                quad = [prior[i-1], rim[i-1], rim[i], prior[i]]
                face(quad if sign > 0 else quad[::-1], color)
        prior = rim
    line((x-w-1., y+.18), (x+w+1., y+.18), .6, sign*(z+1.68), GOLD, 1.6)
    for side in [-1, 1]:
        gemstone(x+side*(w+1.25), y+.21, sign*(z+1.74), 1.18, .85, LIGHT)
        for k in [.45, .87]:
            line((x+side*w*k, y+.6), (x+side*w*k, y-.93), .46, sign*(z+1.95), BRONZE, .62)
    flake(x-.1, y-h*.268-.57, sign*(z+1.89), w*.73, LIGHT, .55)


# Keel of the central portal deliberately broad at y=48. The camera sees the
# blue nave and inner ribs while passing between the lower lantern galleries.
ARCH = [(0, 65), (6, 62.9), (12, 60.9), (18, 58.6), (24, 56.3), (30, 53.6),
        (35.4, 50), (38.7, 46), (41.6, 41), (44, 35), (45, 27), (45.5, 17), (45.6, -4)]


def deck(x):
    return 69.2 + max(0., 1.-abs(x)/55.)*10.7


def half_arch(center, side, middle):
    width, height, pier = (1., 1., 55) if middle else (.91, .82, 51)
    curve = [(center+side*x*width, y*height) for x, y in ARCH]
    outside = center+side*pier

    def offset(i, d):
        x, y = curve[i]
        if i == 0:
            return x, y+d*1.07
        if i == len(curve)-1:
            return x+side*d, y
        dx = abs(curve[i+1][0]-curve[i-1][0])
        dy = curve[i-1][1]-curve[i+1][1]
        length = hypot(dx, dy)
        return x+side*dy*d/length, y+dx*d/length

    def slab(i, lo, hi):
        return [offset(i, lo), offset(i+1, lo), offset(i+1, hi), offset(i, hi)]

    for i, (a, b) in enumerate(zip(curve, curve[1:])):
        color = STONE[(i+side) % len(STONE)]
        # Above the arch, the horizontal masonry courses meet a custom sloping deck.
        panel([a, b, (b[0], deck(b[0])), (a[0], deck(a[0]))], -9.8, 9.8, color, ASH)
        panel(slab(i, .02, .57), -9.97, 9.97, SHADE, MORTAR)
        # The close fly-through reveals alternating shallow ribs under the bridge.
        for k in [-7.7, 0., 7.7]:
            panel(slab(i, -.42, .81), k-.48, k+.48, IVORY, LIMESTONE)
            panel(slab(i, -.64, -.17), k-.19, k+.19, GOLD, BRONZE)
        for sign in [-1, 1]:
            for lo, hi, depth, col, edge in [
                (-.33, .92, 10.86, GOLD, BRONZE), (.87, 1.6, 10.5, PEARL, SHADE),
                (1.55, 2.2, 10.36, SHADE, MORTAR),
                (2.17, 8.05, 10.73, [IVORY, BLUE, PEARL, LAPIS][i % 4], LIMESTONE),
                (8.02, 8.61, 10.88, GOLD, BRONZE), (8.58, 9.02, 10.46, SNOW, ICE)]:
                panel(slab(i, lo, hi), sign*9.56, sign*depth, col, edge, front=False)
            if i:
                line(offset(i, 2.19), offset(i, 8.04), .106, sign*10.79, MORTAR, .15)
            if i in [1, 3, 5, 7]:
                u, v = offset(i, 5.18)
                j, k = offset(i+1, 5.18)
                gemstone((u+j)*.5, (v+k)*.5, sign*10.76, .49, .84, GOLD)
    x, y = curve[-1]
    panel([(x, y), (outside, y), (outside, deck(outside)), (x, deck(x))], -9.79, 9.79, PEARL)
    for sign in [-1, 1]:
        # The right and left spandrels each support two carved cusps.
        xp, yp = (34.8, 63.5) if middle else (31.5, 57.5)
        flake(center+side*xp, yp, sign*10.96, 3.5 if middle else 3.85, GOLD, 1.28)
        for j in range(2):
            x0 = center+side*(21.8+j*14.3)
            x1 = x0+side*14.3
            middle_x = (x0+x1)*.5
            sections = [(x0, deck(x0)-5.4), (x0+side*1.4, deck(x0)-3.1),
                        (middle_x, deck(middle_x)-1.25), (x1-side*1.4, deck(x1)-3.1),
                        (x1, deck(x1)-5.4)]
            for a, b in zip(sections, sections[1:]):
                line(a, b, .65, sign*10.36, GOLD, .67)
            gemstone(x1, deck(x1)-5.5, sign*10.36, .69, 1.18, LIGHT)


def walkway(a, b, bays):
    """Cut-through pointed arcade, alternating torch piers and gold finials."""
    ya, yb = deck(a), deck(b)
    for low, high, z, color, edge in [(-.8, .2, 10.3, SHADE, ASH), (.17, .82, 10.9, GOLD, BRONZE),
                                      (.78, 1.7, 11.4, IVORY, LIMESTONE), (1.66, 2.03, 11.6, SNOW, FROST)]:
        panel([(a, ya+low), (b, yb+low), (b, yb+high), (a, ya+high)], -z, z, color, edge)
    # Inlaid blue path spans the bridge on the flight's return leg.
    for z0, z1, color in [(-4.4, 4.4, BLUE), (4.4, 4.8, GOLD), (-4.8, -4.4, GOLD)]:
        panel([(a, ya+1.98), (b, yb+1.98), (b, yb+2.17), (a, ya+2.17)], z0, z1, color, color)
    span = (b-a)/bays
    for sign in (-1, 1):
        for i in range(bays):
            x = a+span*i
            u = x+span*.5
            v = x+span

            def top(x, h):
                return x, deck(x)+h

            # Open Gothic balustrade, visible as a scalloped silhouette against the sky.
            for foot in [x, v]:
                outer = foot + (.46 if foot < u else -.46)
                start = foot + (.92 if foot < u else -.92)
                panel([top(foot, 1.95), top(outer, 1.95), top(outer, 4.22),
                       top(start, 5.02), top(u, 6.), top(u, 6.76), top(foot, 6.76)],
                      9.22*sign, 10.55*sign, IVORY, LIMESTONE)
                line(top(outer, 4.13), top(u, 5.92), .25, 10.71*sign, GOLD, .38)
            if i % 3 == 0:
                turn(x, 10.*sign, (deck(x)+1.95, 1.04), [
                    (deck(x)+6.86, .83, PEARL), (deck(x)+7.24, 1.01, GOLD),
                    (deck(x)+7.66, .92, SNOW), (deck(x)+8.44, .33, BLUE),
                    (deck(x)+9.25, .57, GOLD), (deck(x)+10.04, .061, LIGHT)], 5)
                if i % 6 == 0:
                    lantern(x, deck(x)+2.1, sign*7.77, .86)
            if i % 2 == 0:
                for _ in range(3):
                    xp = x+rng.uniform(.32*span, .91*span)
                    turn(xp, sign*11.32, (deck(xp)-rng.uniform(.9, 2.9), .024), [
                        (deck(xp)+1.96, rng.uniform(.16, .4), ICE)], 4)
        for lo, hi, z, material in [(6.52, 6.85, 10.73, GOLD), (6.84, 7.35, 10.84, SNOW)]:
            panel([(a, ya+lo), (b, yb+lo), (b, yb+hi), (a, ya+hi)],
                  sign*9.05, sign*z, material, FROST if material == SNOW else BRONZE)


def inlays():
    """Gold inlaid paving on the westward return, flush with the deck's slope."""
    def tile(points, color, height=2.205):
        ids = [vertex(x, deck(x)+height, z) for x, z in points]
        if sum(x*points[i-1][1]-z*points[i-1][0] for i, (x, z) in enumerate(points)) < 0:
            ids.reverse()
        face(ids, color)

    for x in [-159, -132, -106, -81, -54, -27, 0, 27, 54, 81, 106, 132, 159]:
        for side in (-1, 1):
            tile([(x, 3.96), (x+side*11., 0.), (x, -3.96), (x+side*12., 0.)], GOLD)
            tile([(x+side*3., 0.), (x+side*6., 1.), (x+side*8., 0.), (x+side*6., -1.)], LIGHT)
        for i in range(8):
            a = tau*i/8
            radius = 3.51 if i % 2 == 0 else 2.83

            def polar(d, b):
                return x+d*cos(a+b), d*sin(a+b)

            tile([polar(.73, 0), polar(1.28, -.386), polar(radius, 0), polar(1.28, .386)],
                 LIGHT if i % 2 == 0 else GOLD)
        tile([(x+1., 0), (x, .81), (x-1., 0), (x, -.81)], SNOW, 2.24)


def vault():
    """Offset the joints between the two rows of coffers in the main portal."""
    for side in [-1, 1]:
        for j in range(1, 10):
            x, y = ARCH[j]
            dx, dy = ARCH[j+1][0]-ARCH[j-1][0], ARCH[j+1][1]-ARCH[j-1][1]
            span = hypot(dx, dy)
            u, v = -dy*side/span, dx/span
            x *= side
            panel([(x-.2*side*v, y+.2*side*u), (x+.2*side*v, y-.2*side*u),
                   (x+.2*side*v-u*.17, y-.2*side*u-v*.17),
                   (x-.2*side*v-u*.17, y+.2*side*u-v*.17)], -9.55, 9.55,
                  ASH if j % 2 else LIMESTONE, LIMESTONE)
            if j % 2:
                for z in [-3.94, 3.94]:
                    # The boss points inward, catching reflected light from the lake.
                    tip = vertex(x-u*.96, y-v*.96, z)
                    ids = [vertex(x-.16*u+t*side*v, y-.16*v-t*side*u, z+k)
                           for t, k in [(0., -1.51), (1.04, 0.), (0., 1.51), (-1.04, 0.)]]
                    if side < 0:
                        ids.reverse()
                    for i in range(4):
                        face([ids[i-1], ids[i], tip], [BRONZE, GOLD, LIGHT, GOLD][i])
        # Two lamps hung well clear of the rider under the centre rib.
        x = side*18.
        turn(x, 0., (56.5, .23), [(58.3, .19, DARK), (58.6, .83, GOLD)], 6)
        lantern(x, 50.25, 0., 1.16)


def gallery():
    for center in [-106, 0, 106]:
        for side in [-1, 1]:
            half_arch(center, side, center == 0)
        h = 65. if center == 0 else 65.*.82
        for sign in (-1, 1):
            # Deep blue keystone in a chamfered gold setting.
            poly = [(center-2.65, h+9.9), (center+2.65, h+9.9),
                    (center+1., h+1.06), (center, h-.48), (center-1., h+1.06)]
            panel(poly, 9.7*sign, 11.22*sign, GOLD, BRONZE)
            gemstone(center, h+5.4, 11.23*sign, 1.47, 3.81, BLUE)
            gemstone(center, h+5.4, 11.71*sign, .57, 1.55, LIGHT)
            if center == 0:
                turn(0, 10.*sign, (81, 1.3), [
                    (87.6, 1.1, GOLD), (88., 1.33, LIGHT), (89.9, .45, BLUE), (92.3, .081, GOLD)], 6)
                flake(0, 90.2, 11.34*sign, 3., LIGHT, .7)
    for side in [-1, 1]:
        a, b = side*157., side*210.
        panel([(a, -4.), (b, -4.), (b, 69.2), (a, 69.2)], -9.8, 9.8, LIMESTONE)
        for sign in [-1, 1]:
            for i in range(3):
                x = side*(174.+14.4*i)
                panel([(x-6., -.5), (x+6., -.5), (x+6., 53.), (x, 60.5), (x-6., 53.)],
                      9.77*sign, 10.15*sign, ASH, SHADE)
                for d in [-1, 1]:
                    line((x+6*d, 53.), (x, 61.), .73, 10.96*sign, IVORY, .87)
                    line((x+6*d, .7), (x+6*d, 53.), 1.53, 10.96*sign, IVORY, .87)
                flake(x, 47., 10.71*sign, 3.8, LIGHT, .65)
    for a, b, n in [(-210, -157, 7), (-157, -55, 14), (-55, 0, 7),
                    (0, 55, 7), (55, 157, 14), (157, 210, 7)]:
        walkway(a, b, n)
    inlays()
    vault()


def window(x, y, z, a, w, h):
    """A gabled dormer with leaded lancet glass and a snow-covered cap."""
    start = len(verts)

    def lancet(r, b, t):
        return [(-r, b), (r, b), (r, t-r*1.56), (r*.57, t-r*.56), (0., t),
                (-r*.57, t-r*.56), (-r, t-r*1.56)]

    panel(lancet(1., 0., h/w), -.42, .19, IVORY, LIMESTONE)
    panel(lancet(.76, .23, h/w-.33), .14, .29, GOLD, BRONZE)
    panel(lancet(.639, .36, h/w-.51), .28, .32, NIGHT)
    panel(lancet(.53, .47, h/w-.76), .295, .36, PANE)
    for side in (-1, 1):
        line((side*1.2, h/w-1.59), (0., h/w+.13), .273, .45, SLATE, 1.21)
        line((side*1.2, h/w-1.51), (0., h/w+.24), .203, .46, SNOW, 1.3)
        line((side*.53, h/w-2.1), (0., h/w-1.37), .072, .421, BRONZE, .066)
    line((0., .32), (0., h/w-.71), .099, .409, DARK, .08)
    line((-.69, .99), (.69, .99), .091, .406, BRONZE, .083)
    line((-.98, .14), (.98, .14), .23, .49, SNOW, .55)
    gemstone(0., h/w-2.12, .444, .208, .33, FLAME)
    for i in range(start, len(verts)):
        u, back, v = verts[i]
        verts[i] = (x+w*(u*cos(a)-back*sin(a)), -z+w*(u*sin(a)+back*cos(a)), y+w*v)


def tower(x, sign, outer):
    z = 9.6*sign
    r = 9.7 if outer else 7.74
    band = 61.5 if outer else 49.75
    cap = 87. if outer else 84.
    top = 114.2 if outer else 105.7
    glass = (PEARL, IVORY, "EDD9C9", "FFEBD4")
    turn(x, z, (-4., r+3.8), [
        (1., r+3.8, ASH), (1.6, r+3.76, FROST), (2.1, r+3.06, SNOW),
        (8.3, r+2.5, STONE), (8.69, r+2.51, SHADE),
        (9.16, r+2.94, PEARL), (9.4, r+3.1, GOLD), (10.85, r+3.28, IVORY),
        (11.73, r+3.04, SNOW), (12.13, r+1.32, SNOW), (13.46, r+.66, LIMESTONE),
        (16., r+.42, glass), (16.35, r+.68, GOLD), (16.64, r+.71, LIGHT),
        (band-12., r+.01, STONE), (band-11.62, r+.3, LIMESTONE),
        (band-11.05, r+.64, PEARL), (band-10.72, r+.63, SNOW),
        (band-10.5, r, SNOW), (band-.6, r, glass),
        (band, r+.41, SHADE), (band+.42, r+.76, PEARL),
        (band+.77, r+.81, GOLD), (band+1.39, r+.89, SNOW),
        (band+1.73, r-.39, SNOW), (cap-1.9, r-.4, glass),
        (cap-1.58, r-.13, SHADE), (cap-.66, r+.45, IVORY),
        (cap, r+.78, GOLD), (cap+.47, r+.82, LIGHT),
        (cap+.81, r+.86, BLUE), (cap+1.27, r+1.1, SNOW)])
    # Slightly proud mortar joints frame the pale faceted masonry in the foreground.
    for foot, ceiling, r0, r1, rows in [(2.1, 8.3, r+3.06, r+2.5, 3),
                                        (16.64, band-12., r+.71, r+.01, 6 if outer else 4)]:
        for i in range(rows):
            t = i/rows
            level = foot+(ceiling-foot)*t
            r_start = r0+(r1-r0)*t+.031
            r_end = r_start+(r1-r0)/rows
            turn(x, z, (level, r_start), [(level+.086, r_start-.006, SHADE)])
            for j in [-2, -1, 0, 1, 2]:
                a = j*tau/8 + (pi if sign < 0 else 0.)
                u, v = sin(a), cos(a)
                shift = (-.186 if i % 2 else .146)*r_start
                seam = []
                for rad, h in [(r_start, level), (r_end, level+(ceiling-foot)/rows)]:
                    d = rad*cos(pi/8)
                    for q in [-.059, .059]:
                        seam.append(vertex(x+u*d+(shift+q)*v, h, z+v*d-(shift+q)*u))
                face([seam[0], seam[1], seam[3], seam[2]], SHADE)
    # Courses of slate break the tower silhouette, snow cakes the curled eaves.
    slate = [SLATE, BLUE, LAPIS, BLUE, SLATE, BLUE, LAPIS, BLUE]
    turn(x, z, (cap+.9, r+1.34), [
        (cap+1.66, r+1.49, SNOW), (cap+2., r+.95, SNOW),
        (cap+4.67, r-.42, slate), (cap+4.97, r-.34, NIGHT),
        (cap+9., r-2.68, slate), (cap+9.28, r-2.62, BLUE),
        (cap+14., r-4.69, slate), (cap+14.24, r-4.58, NIGHT),
        (top-3.12, 1.05, slate), (top-2.42, 1.39, GOLD),
        (top-1.8, 1.28, LIGHT), (top, .361, BRONZE),
        (top+1.34, 1.38, GOLD), (top+2.69, .538, LIGHT),
        (top+6.42, .117, GOLD)])
    for i in range(8):
        a = i*tau/8 + (pi if sign < 0 else 0.)
        a0 = a-pi/8
        sx, sz = sin(a), cos(a)

        def on(rad):
            return x+sin(a0)*rad, z+cos(a0)*rad

        # Narrow rising gold hips on the slate spire.
        edge = [(r+1.34, cap+1.65), (r-2.46, cap+9.33), (r-4.48, cap+14.23), (1., top-3.)]
        for (r1, y1), (r2, y2) in zip(edge, edge[1:]):
            lx, lz = on(r1+.15)
            hx, hz = on(r2+.13)
            u, v = cos(a0)*.141, -sin(a0)*.141
            face([vertex(lx-u, y1, lz-v), vertex(lx+u, y1, lz+v),
                  vertex(hx+u, y2, hz+v), vertex(hx-u, y2, hz-v)], GOLD if i % 2 else LIGHT)
        if i in [0, 1, 2, 6, 7]:
            radius = (r-.41)*cos(pi/8)
            window(x+sx*radius, cap-11.2, z+sz*radius, a, r*.272, 13.2)
            if i in [0, 1, 7] and not outer:
                window(x+sx*radius, band+1.91, z+sz*radius, a, r*.304, 12.8)
            if i in [1, 7]:
                turn(x+sx*(r+1.28), z+sz*(r+1.28), (10., 1.51),
                     [(12.48, 1.49, GOLD), (12.94, 1.66, SNOW)], 6)
                lantern(x+sx*(r+1.28), 12.93, z+sz*(r+1.28), 1.21)
        if i in [0, 1, 2, 7]:
            ux, uz = on(r)
            turn(ux, uz, (12., 1.), [
                (16.64, 1., IVORY), (17.31, .8, LIMESTONE), (band-1.5, .61, PEARL),
                (band+1., .81, GOLD), (band+1.7, .92, SNOW), (cap-2., .53, PEARL),
                (cap-.6, .78, IVORY), (cap+.78, .73, GOLD)], 5)
            for rad, y0 in [(r+3.1, 11.41), (r+.76, band+1.08), (r+1.32, cap+1.42)]:
                for j in [-.4, 0, .61]:
                    u, v = on(rad)
                    turn(u+cos(a0)*j, v-sin(a0)*j, (y0-rng.uniform(1.6, 5.5), .025),
                         [(y0+.02, rng.uniform(.137, .4), ICE)], 5)
    banner(x, sign, 9.6 + r*cos(pi/8) + .37, band+.36, r*.55, band-17.11)
    if not outer:
        flake(x, top+3., z+sign*1.36, 2.9, LIGHT, .7)


def build():
    gallery()
    for x in [-157, -55, 55, 157]:
        outer = abs(x) > 100.
        span = 11.5 if outer else 9.67
        panel([(x-span, -4), (x+span, -4), (x+span+1.27, 10.32), (x+span-.71, 20.3),
               (x+span-.76, 67.53), (x-span+.76, 67.53), (x-span+.71, 20.3),
               (x-span-1.27, 10.32)], -9.7, 9.7, PEARL, LIMESTONE)
        for sign in [-1, 1]:
            tower(x, sign, outer)
            # Carved ice breaking around the gatehouse foundation.
            for k in range(10):
                a = (k/9.-.5)*pi
                dx = (span+1.7)*sin(a)
                z = sign*(9.5+(span+1.3)*cos(a))
                r = rng.uniform(1.3, 3.45)
                h = rng.uniform(.78, 2.9)
                turn(x+dx, z, (-.6, r), [(h*.59, r*.93, SLATE), (h*.78, r*.87, FROST),
                                          (h, r*.54, SNOW)], rng.choice([5, 6]), a)


def material(name, roughness, metallic, glow=None):
    paint = bpy.data.materials.new("Royal bridge · " + name)
    paint.use_nodes = True
    paint.use_backface_culling = name != "Pennants"
    tree = paint.node_tree
    surface = tree.nodes["Principled BSDF"]
    surface.inputs["Roughness"].default_value = roughness
    surface.inputs["Metallic"].default_value = metallic
    if glow:
        surface.inputs["Emission Color"].default_value = (*glow, 1.)
        surface.inputs["Emission Strength"].default_value = 2.34
    tint = tree.nodes.new("ShaderNodeVertexColor")
    tint.layer_name = "Paint"
    tree.links.new(tint.outputs["Color"], surface.inputs["Base Color"])
    return paint


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    geo = bpy.data.meshes.new("Crossing of the Snow Rose")
    geo.from_pydata(verts, [], faces)
    geo.update()
    assert not geo.validate(verbose=True)
    obj = bpy.data.objects.new("Crossing of the Snow Rose", geo)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    for args in [("Glacier marble", .74, .025), ("Burnished gold", .37, .32),
                 ("Lanterns", .26, .04, (1., .43, .041)), ("Pennants", .61, .01)]:
        geo.materials.append(material(*args))
    tint = geo.color_attributes.new(name="Paint", type="BYTE_COLOR", domain="CORNER")
    for poly, color in zip(geo.polygons, pigment):
        if color in [GOLD, LIGHT, DARK, BRONZE]:
            poly.material_index = 1
        elif color in [PANE, FLAME]:
            poly.material_index = 2
        elif color in [CRIMSON, CHERRY, WINE, "B90934", "FFB83C"]:
            poly.material_index = 3
        rough = .99+.01*sin(poly.index*41.72)
        c = [v*rough/255. for v in bytes.fromhex(color)]
        for i in poly.loop_indices:
            y = verts[geo.loops[i].vertex_index][2]
            # Subtle cold blue lake bounce in the lower storeys.
            ref = max(0., min(1., 1.-y/19.)) if poly.material_index == 0 else 0.
            tint.data[i].color_srgb = (c[0]*(1.-.24*ref), c[1]*(1.-.09*ref), min(1., c[2]+.09*ref), 1.)
    geo.calc_loop_triangles()
    print("TRIANGLES", len(geo.loop_triangles), "POLYGONS", len(geo.polygons), flush=True)
    for tri in geo.loop_triangles:
        assert tri.area > 1e-7, ("degenerate", [verts[i] for i in tri.vertices])
    GLB.parent.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"frost_bridge.blend"), compress=True)
    result = bpy.ops.export_scene.gltf(filepath=str(GLB), export_format="GLB", export_yup=True,
                                       export_cameras=False, export_lights=False)
    assert result == {"FINISHED"}


def validate():
    """Independently verify exported binary positions and triangle indices."""
    data = GLB.read_bytes()
    magic, version, size, n = struct.unpack_from("<4sIII", data)
    assert magic == b"glTF" and version == 2 and len(data) == size
    gltf = json.loads(data[20:20+n])
    payload = memoryview(data)[28+n:]

    def read(idx):
        a = gltf["accessors"][idx]
        view = gltf["bufferViews"][a["bufferView"]]
        fmt = "<" + {5121: "B", 5123: "H", 5125: "I", 5126: "fff"}[a["componentType"]]
        offset = view.get("byteOffset", 0)+a.get("byteOffset", 0)
        step = view.get("byteStride", struct.calcsize(fmt))
        return [struct.unpack_from(fmt, payload, offset+step*i) for i in range(a["count"])]

    assert len(gltf["meshes"]) == len(gltf["nodes"]) == 1
    assert not ({"matrix", "scale", "translation", "rotation"} & set(gltf["nodes"][0]))
    primitives = gltf["meshes"][0]["primitives"]
    assert len(primitives) < 12
    triangles = 0
    points = []
    clear = 122.
    for p in primitives:
        assert p.get("mode", 4) == 4 and "COLOR_0" in p["attributes"]
        vertices = read(p["attributes"]["POSITION"])
        points.extend(vertices)
        indices = read(p["indices"])
        triangles += len(indices)//3
        for i in range(0, len(indices), 3):
            xs, ys, _ = zip(*(vertices[j] for j, in indices[i:i+3]))
            if min(xs) > 35 or max(xs) < -35:
                continue
            # Intersect triangle edges with the two vertical clearance planes.
            # An endpoint outside the opening can be lower than the vault itself.
            heights = [y for x, y in zip(xs, ys) if abs(x) <= 35]
            for j, x in enumerate(xs):
                start = xs[j-1]
                for edge in [-35., 35.]:
                    if min(x, start) < edge < max(x, start):
                        heights.append(ys[j-1] + (edge-start)*(ys[j]-ys[j-1])/(x-start))
            clear = min(clear, min(heights))
            assert clear >= 48, ("flight volume", xs, ys)
    bounds = [[round(min(d), 3), round(max(d), 3)] for d in zip(*points)]
    assert bounds[1][1] <= 122. and triangles < 130000
    verdict = dict(glb_bytes=size, triangles=triangles, materials=len(gltf["materials"]),
                   draws=len(primitives), bounds_xyz=bounds, flight_clearance_m=round(clear, 3))
    (QA/"geometry.json").write_text(json.dumps(verdict, indent=2), encoding="utf8")
    print("VERIFIED", verdict, flush=True)


if __name__ == "__main__":
    export()
    validate()
