"""The Moon Scribes' descent and the Hall of Mirrors, original Star Dunes art.

In Godot metres the flight is along +Z, through the rotunda at the origin.
Each end is modelled facing outwards. Build via world_tour_blender.ps1 -Model dunes_portal.
"""
import json
import struct
import sys
from math import cos, sin, pi, tau, sqrt
from pathlib import Path
from random import Random

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import Frame, face, join

ART = geo.ROOT / "godot/art/dunes"
QA = geo.ROOT / "artifacts/grand-prix/world-tour/qa/dunes_portal"
R = Random(77012)
CLAY, HONEY, SAND, CREAM, IVORY = 'AD5734', 'E3884B', 'F3B970', 'FFDDA0', 'FFF0CF'
SHADOW, DARK, WALNUT, OAK, CHERRY = '29172C', '431F32', '6E302B', '9B502B', 'AB3A2A'
COPPER, BRASS, GOLD, LIGHT = '994E2C', 'DB8629', 'FFB53B', 'FFE498'
NIGHT, LAPIS, AZURE, TEAL, TURQ, AQUA = '101B4D', '1543AE', '1776C8', '04697F', '0BA7BC', '67E4DC'
FLAME, ICE = 'FFCE56', '6BFCFF'
METALS = {COPPER, BRASS, GOLD, LIGHT}
ENAMELS = {NIGHT, LAPIS, AZURE, TEAL, TURQ, AQUA}
ROCK = ['673043', '853745', 'A34640', 'B6503A', 'C85F3D', 'D76E41', 'DF8050', 'FA9E59']
SPRING = 73.
SEAM = 82.


def disk(f, x, y, radius, z, depth, color, edge=BRASS, n=24):
    f.prism([(x+radius*cos(tau*i/n), y+radius*sin(tau*i/n)) for i in range(n)],
            z, z+depth, color, edge)


def star(f, x, y, radius, z, points=4, tint=GOLD, angle=0.):
    """Folded repousse compass rose with individually lit facets."""
    ring = []
    for i in range(points*2):
        a = angle+pi*i/points
        r = radius*(.3 if i % 2 else .68 if points == 8 and i % 4 else 1.)
        ring.append(f.v(x+r*cos(a), y+r*sin(a), z))
    apex = f.v(x, y, z+radius*.27)
    for i, v in enumerate(ring):
        face([ring[i-1], v, apex], tint if i % 2 else LIGHT)


def arc(f, x, y, rx, ry, width, z, depth, palette, edge, n=36, a=0., b=pi, gap=0.):
    for i in range(n):
        p, q = a+(b-a)*i/n+gap, a+(b-a)*(i+1)/n-gap
        f.prism([(x+(rx+r)*cos(t), y+(ry+r)*sin(t))
                 for t, r in ((p, 0), (p, width), (q, width), (q, 0))],
                z-depth, z, palette[i % len(palette)], edge)


def formation(f, x, z, rx, rz, height, lean, steps, n=22, foot=0.):
    """A cracked sandstone fin. Bedding seams follow the tilt of each outcrop."""
    phase = R.random()*tau
    groove = [R.uniform(.86, 1.) for _ in range(n)]
    rim = []
    for j, (h, width, tone) in enumerate(steps):
        row = []
        for i in range(n):
            a = i*tau/n+phase
            lobe = sin(3*a+.93*h)*.053+sin(5*a-.6*h)*.038
            r = width*(groove[i]+lobe+R.uniform(-.022, .022))
            rise = (.025*sin(2*a+1.2*h)+.032*cos(a+phase)+.009*cos(a*4+h))*h
            row.append(f.v(x+lean*h+r*rx*sin(a), foot+(h+rise)*height,
                           z+r*rz*cos(a)+.054*rz*sin(h*4.8)))
        if j:
            for i in range(n):
                k = tone+int(1.25*cos(i*3+phase))-(1 if groove[i] < .88 else 0)
                face([rim[i-1], rim[i], row[i], row[i-1]], ROCK[max(0, min(7, k))])
        else:
            face(row[::-1], ROCK[1])
        rim = row
    tip = f.v(x+lean, foot+height*1.04, z)
    for i in range(n):
        face([rim[i-1], rim[i], tip], ROCK[5+i % 3])


# Distinct profiles for the highest chimney, wind-cut shoulders and fallen flakes.
SPIRE = [(0, 1, 2), (.10, .95, 4), (.24, .81, 3), (.27, .86, 5), (.285, .91, 6),
         (.34, .77, 4), (.46, .71, 2), (.48, .84, 5), (.5, .83, 6),
         (.51, .76, 4), (.62, .79, 3), (.68, .67, 2), (.69, .65, 1), (.72, .85, 3),
         (.75, .89, 5), (.77, .84, 6), (.78, .86, 7), (.86, .78, 4), (.9, .72, 3),
         (.92, .84, 4), (.94, .86, 6), (.97, .8, 5), (1., .63, 6)]
SHELF = [(0, 1., 3), (.13, .94, 4), (.31, .83, 3), (.33, .9, 5), (.4, .85, 4),
         (.45, .73, 3), (.61, .75, 2), (.65, .94, 3), (.69, .93, 5), (.72, .86, 6),
         (.73, .83, 7), (.8, .72, 3), (.91, .7, 4), (.935, .78, 5), (.96, .75, 6), (1, .55, 5)]
FLAKE = [(0, 1., 3), (.37, .95, 4), (.65, .77, 4), (.88, .71, 5), (1., .48, 6)]


def massif(f, mouth, moon):
    # Setback on one side exposes the coloured jamb all the way to the lintel.
    for x, z, rx, rz, h, lean, profile in [
            (-85, 113, 29, 27, 161, -4, SHELF), (87, 113, 30, 27, 151, 4, SHELF),
            (-94, mouth-22, 25, 24, 192 if moon else 136, -2, SPIRE),
            (92, mouth-17, 27, 25, 132 if moon else 177, 3, SPIRE),
            (-84, mouth-1, 16, 19, 122 if moon else 82, 3, SHELF),
            (92, mouth+4, 20, 16, 85, -7, SHELF), (107, mouth-4, 13, 15, 106, -3, SPIRE),
            (-105, mouth-2, 15, 17, 87, 2, SHELF), (-75, mouth+8, 12, 12, 57, -3, SHELF),
            (78, mouth+10, 14, 11, 49, 4, SHELF)]:
        formation(f, x, z, rx, rz, h, lean, profile)
    for sign in (-1, 1):
        for _ in range(19):
            radius = R.uniform(2., 8.)
            formation(f, sign*R.uniform(65., 109.), mouth+R.uniform(7, 14), radius,
                      radius*.71, radius*R.uniform(.9, 3.7), sign*R.uniform(-2., 2.), FLAKE, 8)

    # A continuous hanging brow carved by the same arch as the tunnel.
    # The lip advances, recedes and fractures across the span, leaving deep seams.
    rings = []
    for j, (u, offset, shade) in enumerate([
            (0, -4, 1), (.05, -1, 2), (.16, -2, 3), (.21, -5, 2), (.3, -3, 1),
            (.38, 3, 2), (.47, 6, 4), (.52, 7, 5), (.545, 5, 6), (.56, 3, 7),
            (.64, 2, 4), (.68, 1, 3), (.72, -4, 2), (.79, -3, 4), (.85, -2, 5),
            (.875, 1, 5), (.91, 1, 6), (.965, -3, 5), (1., -6, 7)]):
        row = []
        for i in range(47):
            x = (i-23)*3.7
            low = 78+48*sqrt(max(0., 1.-(x/85.5)**2))
            high = (171 if moon else 157)+6*cos(x*.072)+8*sin(.032*x+1.9)+.082*x
            y = low+(high-low)*u+2*sin(.14*x+4*u)+.7*cos(x*.44+u)
            z = mouth-8+offset+4*sin(x*.083+.6*u)+1.5*sin(x*.4+u)+R.uniform(-1., 1.)
            row.append((f.v(x, y, z), f.v(x, y+2.8, SEAM)))
        if j:
            for i in range(1, len(row)):
                a0, a1 = rings[-1][i-1], rings[-1][i]
                b0, b1 = row[i-1], row[i]
                face([a0[0], a1[0], b1[0], b0[0]], ROCK[max(0, shade-(i % 5 == 3))])
                face([a0[1], b0[1], b1[1], a1[1]], ROCK[shade])
            for k in (0, -1):
                face([*rings[-1][k], *row[k][::-1]], ROCK[shade])
        rings.append(row)
    for row, shade in ((rings[0], 1), (rings[-1], 6)):
        for a, b in zip(row, row[1:]):
            quad = [a[0], b[0], b[1], a[1]]
            face(quad if shade == 6 else quad[::-1], ROCK[shade])


def lantern(f):
    """A perforated brass cage around an eight-sided amber lantern."""
    f.lathe(8, (0., 1.53), [(.36, 1.7, BRASS), (.63, 1.4, GOLD), (1.2, 1., COPPER),
            (1.37, 1.33, LIGHT), (4.7, 1.33, FLAME), (4.93, 1.52, GOLD), (5.1, 1.41, COPPER),
            (5.81, .48, BRASS), (6.25, .34, LIGHT), (6.86, .06, GOLD)])
    for k in range(4):
        g = f.offset(yaw=k*pi/2)
        for s in (-1, 1):
            g.beam((0, 1.24), (s*1.24, 3.08), .16, 1.29, .18, BRASS)
            g.beam((s*1.24, 3.08), (0, 4.89), .16, 1.29, .18, BRASS)


def pier(f, height, outer):
    """Fluted turquoise shaft with a stepped lotus capital and brass collar."""
    flare = 1.27 if outer else 1.
    f.lathe(16, (0., 3.67*flare),
            [(3., 3.67*flare, CLAY), (3.36, 3.82*flare, SAND), (5., 3.47*flare, CREAM),
             (6., 3.04*flare, BRASS), (6.5, 3.12*flare, GOLD), (8., 2.95*flare, COPPER),
             (9., 2.57*flare, CREAM), (10., 2.3*flare, GOLD),
             (height-12, 2.18*flare, [TEAL, TURQ, LAPIS, AZURE] if outer else [OAK, HONEY, WALNUT, BRASS]),
             (height-11.3, 2.63*flare, LIGHT), (height-10.1, 2.58*flare, BRASS),
             (height-9.4, 2.86*flare, GOLD), (height-8.6, 2.61*flare, TEAL),
             (height-4.8, 3.59*flare, [TURQ, TEAL, LAPIS, AZURE]), (height-4., 3.78*flare, BRASS),
             (height-3.5, 3.65*flare, LIGHT), (height-1., 3.76*flare, CREAM),
             (height, 4.*flare, HONEY)])
    for i in range(8):
        g = f.offset(yaw=i*pi/4)
        g.prism([(-.53, 14), (0, 11.2), (.53, 14), (.32, height-16),
                 (0, height-13), (-.32, height-16)], 2.04*flare, 2.36*flare, GOLD, COPPER)
        h = height-4.34
        g.prism([(0, h-5), (1., h-1.6), (0, h), (-1., h-1.6)],
                2.34*flare, 3.45*flare, AQUA if outer else GOLD, BRASS)


def stacks(f, width, start, index):
    """Leaning atlases, receding into the walnut lining of each library bay."""
    f.box(0, 37, -1, width, 74, 3, DARK)
    palette = [OAK, CHERRY, WALNUT, 'CB6A2A', 'CF913A', '7E3640', 'B05221', TEAL, '7F3F29']
    for level in range(7):
        y = start+level*7.5
        f.box(0, y, 2., width-.4, .88, 4.45, OAK, WALNUT)
        f.box(0, y+.24, 4.26, width, .24, .28, GOLD if level % 3 == 0 else BRASS)
        f.glazing(0, y+6.27, .61, width-1., 1.84, 'F3902D')
        # Unequal bindings, gilt bands and labels. Some volumes lean against a neighbour.
        x = -width*.5+1.24
        while x < width*.5-2.35:
            w, h = R.uniform(.76, 2.36), R.uniform(4., 6.45)
            lean = R.uniform(.55, 1.35) if R.random() < .15 else .02
            dz = R.uniform(2.87, 3.79)
            v = f.offset(x, y+.47)
            v.prism([(0, 0), (w, 0), (w+lean, h), (lean, h)], .72, dz,
                    R.choice(palette), WALNUT)
            for t in (.19, .86):
                v.glazing(w*.5+lean*t, h*t, dz+.035, w*.91, .146, GOLD)
            if w > 1.26:
                v.glazing(.51*w+.52*lean, h*.53, dz+.05, .56*w, h*.31, SAND if level % 2 else BRASS)
            x += w+.09+lean
    h = start+52.55
    f.box(0, h, 2.2, width, 1., 4.78, GOLD, COPPER)
    f.box(0, (h+73.)/2., 1.9, width, 73.-h, 3.41, TEAL if index % 2 else NIGHT)
    for i in range(-2, 3):
        star(f, i*width*.16, (h+73.)/2., 1.69 if i else 2.8, 3.65, 8 if not i else 4)
    for s in (-1, 1):
        f.box(s*(width*.5-.54), 36., 2.25, 1.15, 72, 4.5, OAK, WALNUT)
        f.box(s*(width*.5-.54), 36., 4.55, .34, 70, .31, BRASS)
    # A descending reading ledge follows the strata above the ground storey.
    for dy, depth, thick, c in [(-2.1, 9., 1.9, WALNUT), (-1., 10., .48, BRASS), (-.36, 9.7, .75, HONEY)]:
        f.box(0, start+dy, depth/2., width, thick, depth, c)
    f.box(0, start+2.66, 9.26, width, .47, .68, GOLD, BRASS)
    for i in range(11):
        f.box((i-5)*width*.095, start+1.28, 9.27, .34, 2.64, .42, BRASS)
    lantern(f.offset(x=-width*.23, y=start, z=6.76))


def vault(f, z0, z1, moon):
    """Coffered blue intrados with an ivory reveal beneath each stepped moulding."""
    def at(t, z, depth):
        return f.v((57.+depth)*cos(t), SPRING+(43.+depth)*sin(t), z)

    for i in range(24):
        for j in range(3):
            rows = []
            for inset, depth in ((0., 0.), (.044, -.83), (.108, -.95), (.143, -.34), (.177, -.13)):
                a, b = pi*(i+inset)/24, pi*(i+1.-inset)/24
                z, w = z0+(z1-z0)*(j+inset)/3, z0+(z1-z0)*(j+1.-inset)/3
                rows.append([at(a, z, depth), at(a, w, depth), at(b, w, depth), at(b, z, depth)])
            for k, tint in enumerate((COPPER, GOLD if (i+j) % 3 == 0 else BRASS, SAND, DARK)):
                join(rows[k], rows[k+1], tint)
            face(rows[-1], (LAPIS if moon else CHERRY) if (i+j) % 2 else NIGHT)
            t, z = (i+.5)*pi/24, z0+(z1-z0)*(j+.5)/3
            loop = [at(t-.034, z, -.21), at(t, z+2.04, -.21), at(t+.034, z, -.21), at(t, z-2.04, -.21)]
            center = at(t, z, -1.4)
            for k, c in enumerate((BRASS, GOLD, ICE if moon and i % 4 == 2 else LIGHT, GOLD)):
                face([loop[k-1], loop[k], center], c)


def chamber(f, mouth, moon):
    # The rotunda collar is shared with the central library at each z = ±82.
    bays = (88., 113., 138., mouth-3) if moon else (88., 108., 128., mouth-3)
    for sign in (-1, 1):
        f.box(sign*71.3, SPRING/2, (mouth+SEAM)*.5, 26.4, SPRING, mouth-SEAM, CLAY, WALNUT)
    arc(f, 0, SPRING, 57.3, 43.3, 28., mouth, mouth-SEAM, [HONEY, SAND, CLAY], WALNUT, n=44)
    for i, (a, b) in enumerate(zip(bays, bays[1:])):
        vault(f, a, b, moon)
        for sign in (-1, 1):
            g = f.offset(x=sign*59.7, z=(a+b)/2, yaw=-sign*pi/2)
            stacks(g, b-a, 7.5+2.49*i, i)
    for z in bays:
        for s in (-1, 1):
            pier(f.offset(x=s*53.9, z=z), SPRING, False)
        arc(f, 0, SPRING, 54.1, 41.9, 5.8, z+2.34, 4.68, [SAND, HONEY, CREAM], OAK, n=36)
        # Incoming light picks out the narrow brass mouldings on both faces.
        for g in (f.offset(z=z), f.offset(z=z, yaw=pi)):
            for r, w, palette in [(0., .74, [LIGHT, GOLD]), (.74, 2., [TEAL, LAPIS] if moon else [CHERRY, BRASS]),
                                  (2.74, .58, [GOLD])]:
                arc(g, 0, SPRING, 54.1+r, 41.9+r, w, 2.64, .42, palette, COPPER, n=32)


def stair(f, mouth):
    """A descending stair on each wall, with a clear gap between the parapets."""
    for s in (-1, 1):
        g = f.offset(x=s*47.2)
        # Flat landings level with the three archive galleries.
        landings = [(84., .57), (88., .57), (mouth-65., 7.5), (mouth-59., 7.5),
                    (mouth-42., 9.99), (mouth-36., 9.99), (mouth-17., 12.48),
                    (mouth-9., 12.48), (mouth+6., 4.19)]
        if mouth == 150.:
            landings[2:4] = [(99., 7.5), (104., 7.5)]
        for (z, y), (w, h) in zip(landings, landings[1:]):
            n = max(1, int(abs(h-y)*2.1))
            run = (w-z)/n
            for i in range(n):
                level = y+(h-y)*(i+1)/n
                v = z+run*(i+.5)
                g.box(0, level*.5, v, 4.72, level, run, WALNUT, OAK)
                g.box(0, level, v, 4.91, .17, run, CREAM, BRASS)
                g.box(0, level-.11, v+run*.5, 4.95, .16, .18, GOLD)
            rail = g.offset(x=-s*2.23, yaw=-pi/2)
            rail.beam((z, y+2.54), (w, h+2.54), .39, 0., .62, LIGHT, BRASS)
            rail.beam((z, y+.4), (w, h+.4), .78, 0., .58, COPPER, BRASS)
            for i in range(max(1, n//2)):
                t = i/max(1, n//2)
                rail.box(z+(w-z)*t, y+(h-y)*t+1.36, 0., .42, 2.31, .48, BRASS)
            if y == h and h > 2:
                lantern(g.offset(x=-s*1.72, y=y+.16, z=(z+w)/2))


def pavement(f, mouth, moon):
    """A shallow ramp and its mosaic, below the entire protected volume."""
    end = mouth+23.
    mid = (end+SEAM)*.5

    def at(x, z, lift=0.):
        return f.v(x, .14+3.3*(z-SEAM)/(end-SEAM)+lift, z)

    for i in range(29):
        z, w = (SEAM+(end-SEAM)*k/29 for k in (i, i+1))
        for j in range(14):
            x, u = -56+8*j, -48+8*j
            tint = R.choice([OAK, 'B45D3B', 'AA5536', 'C37648', 'A45134'])
            face([at(x, w), at(u, w), at(u, z), at(x, z)], tint)
        for s in (-1, 1):
            for a, b, color in [(23., 23.65, GOLD), (23.65, 26.2, TEAL), (26.2, 27.4, SAND),
                                (38.3, 39.1, GOLD), (39.1, 43.5, NIGHT), (43.5, 44.6, BRASS)]:
                face([at(x*s, y, .12) for x, y in [(a, w), (b, w), (b, z), (a, z)]][::s], color)
            for x, depth, col in [(24.9, .98, LIGHT), (41.3, 1.51, ICE if moon else FLAME)]:
                face([at((x+dx)*s, (w+z)*.5+dz, .22)
                      for dx, dz in [(0, depth), (depth, 0), (0, -depth), (-depth, 0)]][::s], col)
    # Inlaid wind rose under the pilot, visible during the dive.
    def polar(a, r, lift=.18):
        return at(r*cos(a), mid+r*sin(a), lift)

    for i in range(64):
        a, b = tau*i/64, tau*(i+1)/64
        for lo, hi, col in [(2., 14.7, NIGHT), (14.7, 15.35, BRASS), (15.35, 18.5, TEAL if moon else CHERRY),
                            (18.5, 19.1, LIGHT), (19.1, 21.9, LAPIS if i % 2 else TURQ), (21.9, 22.6, GOLD)]:
            face([polar(a, lo), polar(b, lo), polar(b, hi), polar(a, hi)], col)
        face([polar(a+.015, 15.65, .27), polar(b-.015, 15.65, .27),
              polar(b-.015, 18.25 if i % 4 == 0 else 17.1, .27), polar(a+.015, 17.1, .27)], GOLD)
    for i in range(16):
        a = i*tau/16
        tip = polar(a, 18.8 if i % 4 == 0 else 13.7 if i % 2 == 0 else 9.5, .31)
        for s in (-1, 1):
            face([at(0, mid, .35), tip, polar(a+s*pi/16, 4., .31)][::-s], LIGHT if s == 1 else BRASS)


def crescent(f, y, z, r):
    """Hammered crescent with two tapering horns and a suspended north star."""
    previous = None
    for i in range(33):
        t = -.5*pi+.01+(pi-.02)*i/32
        x = sin(t)*r
        low = y+r*(.19-1.19*cos(t))
        high = low+.48*r*cos(t)**1.4
        row = [f.v(x, low, z), f.v(x, low, z+.65), f.v(x, .38*low+.62*high, z+1.82),
               f.v(x, high, z+.71), f.v(x, high, z)]
        if previous:
            join(previous, row, [BRASS, COPPER, GOLD, LIGHT, GOLD])
        previous = row
    star(f, 0, y+.1*r, r*.62, z+.36, 8, FLAME)
    disk(f, 0, y+.1*r, r*.127, z+1.73, .63, LIGHT, GOLD, 12)


def sun_mirror(f, x, y, z, r):
    """Polished convex mirror, scalloped bezel and a split, two-tone sunburst."""
    disk(f, x, y, .81*r, z-.78, 1.07, COPPER, GOLD, 40)
    for i in range(32):
        a = tau*i/32
        def point(delta, span):
            return x+span*r*cos(a+delta), y+span*r*sin(a+delta)
        length = 1.39 if i % 4 == 0 else 1.21 if i % 2 == 0 else 1.06
        f.prism([point(0, .61), point(.092, .84), point(0, length), point(-.092, .84)],
                z, z+.38, GOLD if i % 2 else LIGHT, BRASS)
        edge = [f.v(*point(t, s), z+.42) for t, s in ((0, .68), (.057, .85), (0, length-.068), (-.057, .85))]
        peak = f.v(*point(0, .89), z+r*.184)
        for j in range(4):
            face([edge[j], edge[j-1], peak], (COPPER, BRASS, LIGHT, GOLD)[j])
    arc(f, x, y, r*.62, r*.62, r*.135, z+.94, 1., [GOLD, LIGHT], COPPER, 48, b=tau)
    rim = []
    for k, (span, depth) in enumerate([(.65, .06), (.54, .147), (.38, .202), (.19, .24)]):
        row = [f.v(x+span*r*cos(i*tau/32), y+span*r*sin(i*tau/32), z+.38+depth*r)
               for i in range(32)]
        if k:
            join(rim, row, [(AQUA, TURQ, AZURE)[k-1] if i % 16 < 10 else (IVORY, LIGHT, AQUA)[k-1]
                            for i in range(32)])
        rim = row
    face(rim, LIGHT)
    star(f, x, y, r*.43, z+.48+r*.24, 8, FLAME)


def chart(f, mouth, moon):
    """Stone voussoirs, individual enamel tesserae and gilt orbits in the lunette."""
    for r, width, front, color in [(0., .83, 3.85, [LIGHT]), (.83, 1.6, 3.41, [GOLD, BRASS]),
            (2.43, 2.7, 2.88, [CREAM, SAND, CREAM]), (5.13, .71, 3., [GOLD]),
            (5.84, 2.3, 2.53, [AZURE, TEAL, TURQ]), (8.14, .64, 3.24, [LIGHT]),
            (26.4, .67, 2.33, [LIGHT]), (27.07, 2.51, 2., [SAND, CREAM]), (29.58, .9, 2.25, [GOLD])]:
        arc(f, 0, SPRING, 54.6+r, 42.3+r, width, mouth+front, front+.8, color, COPPER, n=48)
    for i in range(24):
        t = (i+.5)*pi/24
        star(f, 61.58*cos(t), SPRING+49.28*sin(t), 1.08, mouth+2.67, 4, GOLD, t)
    colors = [LAPIS, NIGHT, AZURE, TEAL] if moon else [CHERRY, WALNUT, 'CB562E', 'A1382D']
    for j in range(6):
        for i in range(48):
            a, b = pi*i/48+.0007, pi*(i+1)/48-.0007
            lo, hi = 8.78+j*2.93, 8.78+(j+1)*2.93-.095
            c = colors[(i//3+j//2) % 4] if (i+j) % 5 == 0 else (NIGHT if moon else CHERRY)
            f.prism([((54.6+r)*cos(t), SPRING+(42.3+r)*sin(t))
                     for t, r in [(a, lo), (a, hi), (b, hi), (b, lo)]], mouth-.1, mouth+1.29, c, TEAL)
    # The radial chart is a working relief, visible edge-on during banking.
    for j, r in enumerate((11., 15.5, 19.7, 23.7)):
        arc(f, 0, SPRING, 54.6+r, 42.3+r, .29, mouth+1.71, .57, [GOLD, LIGHT], BRASS, n=52)
        for i in range(23):
            t = pi*(i+.5)/23
            x, y = (54.6+r)*cos(t), SPRING+(42.3+r)*sin(t)
            if abs(x) < 13:
                continue
            if (i+2*j) % 5 == 0:
                star(f, x, y, 2.65 if j in (1, 2) else 1.97, mouth+1.89, 8, LIGHT, t)
            else:
                disk(f, x, y, .42, mouth+1.64, .25, LIGHT if i % 4 else ICE, BRASS, 7)
    for i in range(15):
        t = (i+1)*pi/16
        if abs(cos(t)) < .14:
            continue
        f.beam((63.4*cos(t), SPRING+51.1*sin(t)), (81*cos(t), SPRING+68.7*sin(t)),
               .36, mouth+1.59, .46, BRASS)
    height = SPRING+59.33
    disk(f, 0, height, 12.17, mouth+1.28, 1., NIGHT, GOLD, 56)
    arc(f, 0, height, 11.39, 11.39, .91, mouth+2.7, 1.22, [LIGHT, GOLD], BRASS, n=48, b=tau)
    if moon:
        crescent(f, height+.9, mouth+2.41, 10.1)
    else:
        sun_mirror(f, 0, height, mouth+2.48, 9.73)


def scribe_niche(f, moon):
    """The side chapels have pointed recesses with an amber, pierced screen."""
    def outline(w, base, shoulder):
        return [(-w, base), (w, base), (w, shoulder), (.88*w, shoulder+4),
                (.57*w, shoulder+8), (0, shoulder+13), (-.57*w, shoulder+8),
                (-.88*w, shoulder+4), (-w, shoulder)]

    f.box(0, 36.5, .32, 17.2, 73., 4.8, SAND, HONEY)
    for i, (w, y, c) in enumerate([(7.45, 54., BRASS), (6.86, 53.2, CREAM), (6.23, 52.5, GOLD),
                                   (5.7, 51.8, NIGHT), (4.67, 50.6, TURQ if moon else CHERRY),
                                   (4.21, 49.9, DARK), (3.25, 48.7, FLAME)]):
        f.prism(outline(w, 6.+.63*i, y), 2.58+i*.245, 2.97+i*.245, c, COPPER)
    for k in range(5):
        y = 10.+7.8*k
        for s in (-1, 1):
            f.beam((0, y), (s*3.42, y+3.9), .5, 4.58, .51, BRASS)
            f.beam((s*3.42, y+3.9), (0, y+7.8), .5, 4.58, .51, GOLD)
        star(f, 0, y+3.9, 1.76, 4.67, 4, TURQ if moon else CHERRY)
    for side in (-1, 1):
        for j in range(10):
            g = f.offset(x=side*6.91, y=9.+j*4.67)
            g.prism([(-1., 0), (0, -2.16), (1., 0), (0, 2.16)], 2.85, 3.81,
                    AZURE if j % 2 else TEAL, BRASS)
            star(g, 0, 0, .85, 3.9, 4, GOLD)
    for y, width, h, c in [(3., 17.6, 6., HONEY), (6.2, 18., .56, GOLD), (68.2, 17.6, 1., GOLD),
                            (70., 18., 2.6, TEAL), (72.19, 18.72, 1.74, LIGHT)]:
        f.box(0, y, 2.5, width, h, 4.27, c, COPPER)
    star(f, 0, 52.2, 3.58, 4.7, 8)


def portal(f, mouth, moon):
    chart(f, mouth, moon)
    for s in (-1, 1):
        scribe_niche(f.offset(x=s*65.8, z=mouth), moon)
        pier(f.offset(x=s*56.7, z=mouth+3.17), SPRING, True)
        # A pair of brass torches remains outside the arch footprint.
        h = f.offset(x=s*51.4, z=mouth+10.)
        h.lathe(12, (0, 4.14), [(4., 4.5, HONEY), (4.56, 4.72, GOLD), (5.4, 4.07, SAND),
            (9., 3.53, CREAM), (9.77, 3.74, BRASS), (10.24, 3.71, LIGHT), (11.3, 3.04, TEAL),
            (13.2, 2.15, TURQ), (14.4, 2.41, BRASS), (15., 2.12, GOLD), (24.3, 1.6, COPPER),
            (25., 1.84, BRASS), (25.33, 2., LIGHT), (27.17, 3.19, GOLD), (27.64, 3.14, COPPER),
            (28.2, 3.34, GOLD), (37.1, 2.76, FLAME), (37.68, 3.04, GOLD), (38.12, 3.08, BRASS),
            (39., 2.51, COPPER), (41.12, .87, GOLD), (42.68, .71, BRASS), (44.44, .12, LIGHT)])
        for i in range(8):
            p = h.offset(yaw=i*pi/4)
            p.beam((-1.24, 28.), (-1.04, 37.3), .34, 2.87, .51, COPPER)
            p.prism([(-1.31, 32.64), (0, 29.37), (1.31, 32.64), (0, 35.91)],
                    2.63, 3.24, GOLD, BRASS)
            star(p, 0, 32.64, 1.2, 3.32, 4, TEAL if moon else CHERRY)
            p.prism([(-.84, 18.9), (0, 15.4), (.84, 18.9), (0, 23.84)], 1.87, 2.25, TEAL, BRASS)


def mirrors(f, mouth):
    """A solar fan seen from inside the rotunda. The centre is clear sky."""
    g = f.offset(z=mouth-35., yaw=pi)
    def uv(t, h=0.):
        return ((51.+h*7.)*cos(t), SPRING+(31.+h*13.)*sin(t)*(1.+.78*(1.-h)*cos(t)**2))

    for i in range(48):
        a, b = pi*i/48, pi*(i+1)/48
        for lo, hi, depth, c in [(0., .095, 1.6, LIGHT), (.095, .22, 1., BRASS), (.22, .9, .84, CHERRY),
                                 (.9, 1., 1.46, GOLD)]:
            g.prism([uv(a, lo), uv(a, hi), uv(b, hi), uv(b, lo)], -2., depth, c, COPPER)
        rim = [g.v(*uv(t, r), 1.27) for t, r in ((a, .43), ((a+b)/2, .16), (b, .43),
                                                     ((a+b)/2, .98 if i % 2 else .74))]
        peak = g.v(*uv((a+b)/2, .51), 2.99)
        for k, c in enumerate([GOLD, LIGHT, IVORY, BRASS]):
            face([rim[k-1], rim[k], peak], c)
    sun_mirror(g, 0, 107.43, 2.21, 8.4)
    for s in (-1, 1):
        h = g.offset(x=s*51.9)
        h.box(0, SPRING*.5, -.79, 8.2, SPRING, 4.1, WALNUT, BRASS)
        for j in range(7):
            k = h.offset(y=5.27+j*10.42)
            k.prism([(-3.6, -4.9), (3.6, -4.9), (3.6, 4.9), (-3.6, 4.9)],
                    1.13, 1.58, TEAL if j % 2 else CHERRY, BRASS)
            star(k, 0, 0, 3.52, 1.74, 8)
        for y in (26.1, 58.36):
            sun_mirror(h, 0, y, 2.04, 5.86)


def audit(path):
    """Check exported Godot-space triangles, including faces spanning the flight box."""
    import numpy as np
    data = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from('<4sIII4s', data)
    assert (magic, version, size, kind) == (b'glTF', 2, len(data), b'JSON')
    meta = json.loads(data[20:20+length])
    assert len(meta['nodes']) == len(meta['meshes']) == 1
    assert set(meta['nodes'][0]) == {'mesh', 'name'}

    def read(index):
        access = meta['accessors'][index]
        view = meta['bufferViews'][access['bufferView']]
        offset = 28+length+view.get('byteOffset', 0)+access.get('byteOffset', 0)
        dtype = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[access['componentType']])
        n = {'VEC3': 3, 'SCALAR': 1}[access['type']]
        stride = (view.get('byteStride', n*dtype.itemsize), dtype.itemsize)
        return np.ndarray((access['count'], n), dtype, buffer=data, offset=offset, strides=stride)

    parts = meta['meshes'][0]['primitives']
    lo, hi = np.full(3, np.inf), np.full(3, -np.inf)
    ceiling, floor, width, smallest = 500., 0., 500., 500.
    counts = []
    for part in parts:
        attrs = part['attributes']
        assert 'COLOR_0' in attrs
        xyz, normals = read(attrs['POSITION']), read(attrs['NORMAL'])
        assert np.isfinite(xyz).all() and np.isfinite(normals).all()
        assert np.linalg.norm(normals, axis=1).min() > .99
        lo, hi = np.minimum(lo, xyz.min(0)), np.maximum(hi, xyz.max(0))
        ids = read(part['indices']).reshape(-1, 3)
        assert ids.max() < len(xyz)
        counts.append(len(ids))
        pts = xyz[ids]
        area = np.linalg.norm(np.cross(pts[:, 1]-pts[:, 0], pts[:, 2]-pts[:, 0]), axis=1)*.5
        smallest = min(float(area.min()), smallest)
        x0, y0, z0 = pts.min(axis=1).T
        x1, y1, z1 = pts.max(axis=1).T
        assert ((z1 <= -SEAM) | (z0 >= SEAM)).all()
        lane = (x0 <= 43.) & (x1 >= -43.)
        body = (y0 <= 94.) & (y1 >= 6.)
        assert not (lane & body).any(), pts[lane & body][:2]
        ceiling = min(ceiling, float(y0[lane & (y0 > 94.)].min(initial=500.)))
        floor = max(floor, float(y1[lane & (y1 < 6.)].max(initial=0.)))
        width = min(width, float(np.maximum(x0[body], -x1[body]).min(initial=500.)))
    result = dict(name=path.stem, triangles=sum(counts), draws=len(parts), bytes=size,
                  triangles_by_draw=counts, min=lo.round(4).tolist(), max=hi.round(4).tolist(),
                  min_triangle_area=smallest, max_floor_abs_x43=floor, min_ceiling_abs_x43=ceiling,
                  min_half_width_y6_to_94=width, corridor_intersections=0)
    print("AUDIT", result, flush=True)
    assert (lo >= [-125., 0., -190.]).all() and (hi <= [125., 210., 175.]).all()
    assert smallest > 1.e-7 and 43. < width < 57. and 94. < ceiling < 118. and 0. < floor < 6.
    assert len(parts) == 5 and sum(counts) <= 215000
    assert sum(bool(m.get('emissiveFactor')) for m in meta['materials']) == 2
    return result


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True, parents=True)
    QA.mkdir(exist_ok=True, parents=True)
    for buffer in (geo.points, geo.colors, geo.faces):
        buffer.clear()
    R.seed(77012)
    stages = {}
    for moon, mouth, label in [(True, 166., 'Moon'), (False, 150., 'Sun')]:
        f = Frame(yaw=pi if moon else 0.)
        for fn in (massif, chamber, stair, pavement, portal, mirrors):
            if fn == mirrors and moon:
                continue
            start = len(geo.faces)
            if fn in (mirrors, stair):
                fn(f, mouth)
            else:
                fn(f, mouth, moon)
            stages[label+' '+fn.__name__] = sum(len(q)-2 for q in geo.faces[start:])
    print('STAGES', stages, sum(stages.values()), flush=True)
    assert sum(stages.values()) <= 215000
    mesh = bpy.data.meshes.new('Houses of the Moon and Sun')
    mesh.from_pydata(geo.points, [], geo.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    tiny = [t.polygon_index for t in mesh.loop_triangles if t.area < 1.e-7]
    assert not tiny, [(geo.colors[i], [geo.points[k] for k in geo.faces[i]]) for i in tiny[:3]]
    for label, roughness, metal, glow in [
            ('Wind-cut ochre and walnut', .78, 0., None),
            ('Chased brass', .34, .43, None),
            ('Lapis and turquoise faience', .33, .13, None),
            ('Saffron lantern glass', .38, .0, (1., .36, .044)),
            ('Blue navigators glass', .31, .0, (.055, .67, .95))]:
        mat = geo.paint(label, glow)
        mat.use_backface_culling = False
        bsdf = mat.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Metallic'].default_value = metal
        bsdf.inputs['Roughness'].default_value = roughness
        mesh.materials.append(mat)
    paint = mesh.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='CORNER')
    tints = {c: (*(v/255. for v in bytes.fromhex(c)), 1.) for c in set(geo.colors)}
    assert len(mesh.polygons) == len(geo.colors)
    for poly, c in zip(mesh.polygons, geo.colors):
        poly.material_index = 1 if c in METALS else 2 if c in ENAMELS else 3 if c == FLAME else 4 if c == ICE else 0
        for loop in poly.loop_indices:
            paint.data[loop].color_srgb = tints[c]
    for buffer in (geo.points, geo.colors, geo.faces):
        buffer.clear()
    obj = bpy.data.objects.new('Descent to the star archives', mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/'portal.glb'
    from tour_paint import painted_glb
    painted_glb(obj, path)
    report = audit(path)
    report['parts'] = stages
    assert report['triangles'] == sum(stages.values())
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_portal.blend'))
    (QA/'glb-audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print('PASS portal', report['triangles'], report['draws'])


if __name__ == '__main__':
    build()
