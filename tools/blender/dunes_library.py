"""The Meridian Archive, an original underground observatory for Star Dunes.

Run tools/world_tour_blender.ps1 -Model dunes_library. Local Y is up and
the player arrives from -Z. All measurements are in Godot metres.
"""
import json
from math import acos, cos, hypot, pi, radians, sin, tau
from pathlib import Path
from random import Random
import struct
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import Frame, face, join

OUT = geo.ROOT / 'godot/art/dunes'
QA = geo.ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_library'
F = Frame()
R = Random(71931)
INK, UMBER, OAK, COPPER = '211835', '431F32', '893737', 'BD5132'
SPICE, SAND, IVORY = 'E3884B', 'F7AC62', 'FFDDA0'
BRONZE, GILT, GOLD, LEMON = '9E4D23', 'DF832D', 'FFB53B', 'FFE498'
NAVY, LAPIS, BLUE, AZURE, TEAL = '0E2056', '18368A', '1543AE', '1473DA', '0BA7BC'
FLAME, LAMP, SKY, ICE = 'FFB42A', 'FFF4AD', '48E3FF', 'DFFFFB'
METALS = (BRONZE, GILT, GOLD, LEMON)
TILES = (NAVY, LAPIS, BLUE, AZURE, TEAL)
STEP = radians(14)
STARTS = [pi/2-4*STEP, -pi/2-4*STEP]


def polar(r, y, a):
    return F.v(r*sin(a), y, r*cos(a))


def trim(rows, a, b, steps):
    """Turn one shaped section around the room, with the finish facing in."""
    last = None
    for r, y, pigment in rows:
        rim = [polar(r, y, a+(b-a)*i/steps) for i in range(steps+1)]
        if last:
            for i in range(steps):
                colour = pigment[i % len(pigment)] if isinstance(pigment, tuple) else pigment
                face([rim[i], rim[i+1], last[i+1], last[i]], colour)
        last = rim


def rosette(at, x, y, rx, ry, light, dark, n=8):
    """Folded points, with long cardinal rays and short secondary rays."""
    centre = at(x, y)
    points = []
    for i in range(2*n):
        a = i*pi/n
        r = .30 if i%2 else (.68 if i%4 else 1.)
        points.append(at(x+rx*r*cos(a), y+ry*r*sin(a)))
    for i, p in enumerate(points):
        face([centre, points[i-1], p], light if i%2 else dark)


def clock_floor():
    # Hand-laid radials stop just inside both portal thresholds.
    for i in range(96):
        a, b = tau*i/96, tau*(i+1)/96
        def edge(t):
            return polar(min(104., 94./max(.01, abs(cos(t)))), -.22, t)
        face([polar(69, -.22, a), edge(a), edge(b), polar(69, -.22, b)],
             (OAK, COPPER, OAK, UMBER)[i%4])
    trim([(13., 1.67, None), (14, 1.45, GOLD), (19, 1.45, LAPIS),
          (19.5, 1.45, LEMON), (42, 1.45, (NAVY, LAPIS, NAVY, BLUE)),
          (42.45, 1.45, GOLD), (44, 1.45, TEAL), (44.33, 1.45, LEMON),
          (51.2, 1.45, NAVY), (51.8, 1.45, GOLD), (52, 1.12, BRONZE),
          (54, 1.12, IVORY), (54.3, .64, GILT), (55.7, .64, SAND),
          (56, .33, OAK), (64.8, .33, (OAK, SPICE)), (65, .33, LEMON),
          (67, .33, TEAL), (67.45, .33, GOLD), (69, -.22, SAND)], 0, tau, 128)
    F.lathe(48, (-1.8, 13.4), [(1.67, 13, BRONZE), (1.9, 11.3, GOLD),
                                  (2.12, 10.9, TEAL), (2.15, 10.7, LAPIS)])
    rosette(lambda x, z: F.v(x, 2.25, -z), 0, 0, 9.9, 9.9, LAMP, GOLD)
    for i in range(128):
        a = i*tau/128
        if i%8 == 0:
            reach = 41.8 if i%16 == 0 else 33.1
            for s in (-1, 1):
                face([polar(15, 1.59, a), polar(25, 1.59, a+s*.122), polar(reach, 1.59, a)],
                     LEMON if s < 0 else GILT)
            rosette(lambda x, z: polar(47.8+z, 1.57, a+x/48), 0, 0, 3.1, 3.1, GOLD, SKY, 4)
        else:
            end = 48.1 if i%4 == 0 else 50.2
            trim([(end, 1.52, None), (51.1, 1.52, LEMON if i%2 else GOLD)], a-.005, a+.005, 1)


# Each panel records one constellation. The paths on the azimuth charts are
# deliberately different, to keep the gallery legible on the return lap.
CHARTS = (
    ((-5, 3), (-3, -1), (-1, 1), (0, -3), (3, -2), (5, 3)),
    ((-4, -2), (-2, 2), (0, 1), (2, 4), (4, 3), (3, 0), (0, 1), (2, -4)),
    ((-5, -2), (-2, 0), (-1, 3), (2, 4), (4, 1), (2, -2), (0, -1)),
    ((-3, -4), (-4, 0), (-1, 2), (0, 4), (2, 1), (4, 0), (3, -3)),
    ((-4, 3), (0, 1), (4, 2), (1, -1), (0, -4), (-1, -1), (-4, 3)),
    ((-5, 2), (-2, 0), (1, -1), (4, -3), (2, 1), (3, 4), (0, 3), (-2, 0)),
)


def canopy():
    # The underside of an elliptical masonry dome, open all the way through
    # the drum. The relief follows its normal, including over the spring.
    sweep = acos(35.8 / 94.)
    def shell(a, t, inset=0.):
        s, c = sin(sweep*t), cos(sweep*t)
        d = inset/hypot(39*c, 94*s)
        return polar((94-39*d)*c, 88+(39-94*d)*s, a)

    for panel in range(24):
        a = panel*tau/24
        def tile(u, t, d=.4):
            return shell(a+u*pi/24, t, d)

        lower = [tile(i/4, 0, 0) for i in range(-4, 5)]
        for j in range(1, 21):
            upper = [tile(i/4, j/20, 0) for i in range(-4, 5)]
            for k in range(8):
                glaze = (NAVY, LAPIS, BLUE, BLUE) if 4 < j < 17 else (AZURE, BLUE, TEAL, LAPIS)
                shade = R.choice(glaze) if j not in (3, 18) else (GOLD if k%2 else GILT)
                face([upper[k], upper[k+1], lower[k+1], lower[k]], shade)
            lower = upper
        # Sculpted ribs rise from the cornice. A pair of thinner interlaced
        # lancets enclose the gilded star chart in each field between ribs.
        for j in range(20):
            t, h = j/20, (j+1)/20
            for x, w, p, q, col in [(-1.067, -.994, .09, 1.12, GOLD),
                                    (-.994, -.933, 1.12, .09, GILT)]:
                face([tile(x, t, p), tile(w, t, q), tile(w, h, q), tile(x, h, p)], col)
            for sign in (-1, 1):
                def knot(v):
                    return sign*(.84*sin(pi*v)**.81-.04)
                x0, x1 = knot(t), knot(h)
                face([tile(x0-.022, t), tile(x0+.022, t),
                      tile(x1+.022, h), tile(x1-.022, h)], LEMON)
        if panel%2:
            stars = [(x*.118, .49+y*.042) for x, y in CHARTS[(panel//2)%len(CHARTS)]]
            for (x, y), (u, v) in zip(stars, stars[1:]):
                dx, dy = u-x, (v-y)*6
                scale = .014/hypot(dx, dy)
                bx, by = dy*scale, -dx*scale/6
                face([tile(x-bx, y-by, .52), tile(u-bx, v-by, .52),
                      tile(u+bx, v+by, .52), tile(x+bx, y+by, .52)], GOLD)
            for x, y in set(stars):
                rosette(lambda p, q: tile(p, q, .63), x, y, .115, .018, ICE, SKY, 4)
        else:
            rosette(lambda u, t: tile(u, t, .8), 0, .49, .61, .115, LEMON, GOLD)
            rosette(lambda u, t: tile(u, t, .95), 0, .49, .22, .037, ICE, SKY, 4)
        for i in range(11):
            u = R.uniform(-.85, .85)
            v = R.choice((.21, .75)) + R.uniform(-.036, .042)
            rosette(tile, u, v, .047, .008, ICE, GOLD, 4)
    # Bronze oculus and relief below it; even the inscribed chords stay
    # outside the open r=34 shaft used by the scene's light columns.
    trim([(36.8, 124.55, None), (35., 123.4, GILT), (34.6, 124., GOLD),
          (34.6, 125.2, LEMON), (35., 125.7, COPPER), (35., 128.8, (BLUE, TEAL)),
          (34.7, 129.4, GOLD), (34.7, 130., SKY), (35., 130.4, GOLD),
          (35., 132., BRONZE), (36.4, 133., GOLD), (41., 133., SAND)], 0, tau, 96)
    trim([(95, 86.7, None), (91, 87.1, OAK), (90, 87.7, GOLD), (90, 88.4, TEAL),
          (91, 89., LEMON), (94, 89.8, BRONZE)], 0, tau, 144)


def bookcase(f, bay, level):
    # Deep, individually coloured spines. Exposed top edges and protruding
    # horizontal folios read better at a glancing angle than a flat atlas.
    f.box(0, 14.1, -.85, 25.6, 28.9, 2.1, UMBER, OAK)
    for x in (-11.92, 0., 11.92):
        f.box(x, 12.44, 1.78, .63, 24.72, 3.2, COPPER, OAK)
        f.glazing(x, 12.5, 3.41, .15, 24.7, SAND)
    covers = (COPPER, 'C45228', 'DC6551', 'A42746', 'FCC96F', '84404E',
              '11898D', '176894', 'DF893D', 'FDC067', '932D2B', 'D97126')
    for row in range(7):
        y = .8+row*3.61
        f.box(0, y-.2, 1.85, 24.5, .39, 3.53, OAK, COPPER)
        f.glazing(0, y-.11, 3.64, 24.51, .085, GILT)
        if row == 6:
            break
        for half in (-1, 1):
            x = half*5.94-5.51
            end = x+11
            if (bay+row*3+half+level)%7 == 0:
                for j in range(3):
                    w = R.uniform(2.5, 3.12)
                    f.box(x+1.58, y+.38+j*.77, 2., w, .73, 2.64, IVORY, R.choice(covers))
                    f.glazing(x+1.58, y+.14+j*.77, 3.34, w, .16, OAK)
                x += 3.3
            while x < end-.52:
                w = min(R.uniform(.74, 1.57), end-x)
                h = R.uniform(2.07, 3.19)
                d = R.uniform(2.59, 3.41)
                col = R.choice(covers)
                f.glazing(x+.5*w, y+h*.5, d, w-.048, h, col)
                face([f.v(x, y+h, d), f.v(x+w, y+h, d), f.v(x+w, y+h, .73),
                      f.v(x, y+h, .73)], SAND if row%3 else IVORY)
                if R.random() < .81:
                    f.glazing(x+.5*w, y+h*.78, d+.015, w-.09, .19, GOLD if w>1 else SAND)
                if w>1.22:
                    f.glazing(x+.5*w, y+.39, d+.015, w-.09, .15, IVORY)
                x += w
    if (bay+level)%2 == 0:
        ladder = f.offset(x=R.choice((-5.6, -3.2, 2.95, 5.1)))
        side = ladder.offset(yaw=pi/2)
        for x in (-1.32, 1.32):
            side.beam((-8.65, .05), (-3.54, 23.1), .36, x, .44, SAND, GILT)
            side.beam((-8.43, .05), (-3.32, 23.1), .19, x, .45, UMBER)
        for j in range(14):
            y = .98+j*1.55
            ladder.box(0, y, 8.64-.222*y, 2.96, .25, .45, GOLD if j in (0, 13) else SAND, OAK)


def pavilion(f):
    """Carved horseshoe reveals, lapis inlay, stepped springers and crown."""
    for side in (-1, 1):
        def jamb(t, dr, z):
            return f.v(side*(10.99-dr)*(1-t*t), 14.3+(11.8-dr)*t, z)
        for i in range(9):
            t, u = i/9, (i+1)/9
            face([jamb(t, 0, .35), jamb(u, 0, .35), f.v(side*10.99*(1-u*u), 28.45, .35),
                  f.v(side*10.99*(1-t*t), 28.45, .35)], OAK if i%2 else COPPER)
            for d, e, z, w, pigment in (
                (0., .45, .35, .78, GOLD),
                (.45, 1.55, .78, .78, BLUE if i%2 else LAPIS),
                (1.55, 2.13, .78, 1.22, LEMON if i%2 else GOLD),
                (2.13, 2.71, 1.22, 1.05, SPICE if i%2 else IVORY),
                (2.71, 2.71, 1.05, -4.67, GILT if i%2 else OAK),
            ):
                face([jamb(t, d, z), jamb(u, d, z), jamb(u, e, w), jamb(t, e, w)], pigment)
        rosette(lambda x, y: f.v(x, y, .51), 7.66*side, 24.92, 1.71, 1.91, GOLD, LEMON, 4)
    f.prism([(-.65, 27.63), (-1.31, 25.47), (0, 22.15), (1.31, 25.47), (.65, 27.63)],
            -.2, 1.55, GOLD, BRONZE)
    f.prism([(-.76, 25.55), (0, 23.43), (.76, 25.55), (0, 26.93)], 1.5, 1.8, SKY, TEAL)


def pier(f):
    f.lathe(12, (-.23, 2.53), [(.96, 2.44, OAK), (1.28, 2.52, GOLD), (1.89, 2.17, SAND),
            (2.46, 2.05, LAPIS), (2.74, 1.87, GOLD), (3.31, 1.51, IVORY),
            (11.5, 1.39, (SPICE, SAND, IVORY)), (11.77, 1.62, GOLD), (12.64, 1.73, TEAL),
            (13.81, 2.51, (GILT, GOLD)), (14.21, 2.9, LEMON), (15.03, 2.94, COPPER),
            (15.47, 2.46, GILT)])
    f.prism([(-1.32, 13.65), (0, 11.83), (1.32, 13.65), (0, 14.28)], 1.3, 2.68, BLUE, GOLD)
    f.prism([(-.67, 13.48), (0, 12.46), (.67, 13.48), (0, 13.91)], 2.63, 2.75, LEMON)


def suspended_lamp(f, drop):
    f.lathe(8, (-6.95, .08), [(-5.46, .71, GOLD), (-4.85, .45, GILT), (-4.4, 1.18, TEAL),
            (-3.91, 1.38, LEMON), (-2.05, 2.15, FLAME), (1.36, 2.01, LAMP),
            (3.44, 1.08, FLAME), (3.78, 1.56, GOLD), (4.28, 1.59, BRONZE),
            (5.71, .46, TEAL), (6.02, .79, GOLD), (6.51, .16, BRONZE), (drop, .125, GOLD)])
    for i in range(8):
        side = f.offset(yaw=tau*i/8)
        a = side.offset(yaw=pi/2)
        a.beam((-1.18, -4), (-2.2, -2.09), .14, 0., .17, GILT)
        a.beam((-2.2, -2.1), (-2.03, 1.43), .16, 0., .18, BRONZE)
        a.beam((-2.03, 1.42), (-1.06, 3.61), .16, 0., .17, GOLD)


def galleries():
    for wall, a in enumerate(STARTS):
        b = a+8*STEP
        # Continuous corbelled walks and coving behind the bookcases.
        trim([(105., -.96, None), (105., 88., UMBER), (93., 88., OAK),
              (92.2, 87.8, GOLD), (92.2, 85.3, COPPER)], a, b, 32)
        for j in range(4):
            h = j*28.5
            r = 84.2 if j in (1, 2) else 86.6
            trim([(104, h-3.15, None), (90., h-3.15, UMBER), (r+1.2, h-2.62, COPPER),
                  (r+.44, h-2.28, GOLD), (r+.32, h-1.81, BRONZE), (r, h-1.56, LEMON),
                  (r, h-.59, (BLUE, TEAL)), (r-.18, h-.38, GOLD), (r-.18, h, GILT),
                  (103, h, SAND)], a, b, 40)
            if j in (1, 2):
                trim([(r+.2, h+2.45, None), (r+.2, h+2.87, GOLD),
                      (r+.72, h+2.87, LEMON), (r+.72, h+2.42, UMBER)], a, b, 40)
                for i in range(41):
                    p = F.offset(yaw=pi+a+STEP*i/5).offset(z=-r-.45, y=h)
                    p.lathe(6, (0, .52), [(.47, .5, COPPER), (1.24, .26, GOLD),
                             (2.03, .44, TEAL), (2.6, .39, GOLD)])
            if j == 3:
                continue
            for i in range(9):
                angle = a+STEP*i
                p = F.offset(y=h, yaw=pi+angle)
                pier(p.offset(z=-90))
                if i == 8:
                    continue
                bay = p.offset(yaw=STEP/2)
                bookcase(bay.offset(z=-101.35), i+wall*8, j)
                pavilion(bay.offset(z=-89.31))
        for i in (0, 1, 3, 5, 7, 8):
            p = F.offset(yaw=pi+a+STEP*i)
            r = 80 if i in (0, 8) else 77
            h = (43, 65, 57, 72, 47, 59)[(5-i if wall else i)%6]
            suspended_lamp(p.offset(z=-r, y=h), 112-h)
        for angle, side in ((a, 1), (b, -1)):
            end = F.offset(yaw=pi+angle).offset(z=-97, yaw=side*pi/2)
            end.box(0, 43., -.67, 16., 87., 1.4, COPPER, OAK)
            for level in range(3):
                niche = end.offset(y=14.+level*28.5)
                niche.prism([(-4., -11.), (4., -11.), (5., 6.), (0., 11.), (-5., 6.)],
                            .02, .48, GILT, BRONZE)
                niche.prism([(-3.6, -10.), (3.6, -10.), (4.31, 5.6), (0., 10.), (-4.31, 5.6)],
                            .43, .59, LAPIS, GOLD)
                rosette(lambda x, y: niche.v(x, y, .65), 0, 0, 3.8, 7.8, GOLD, LEMON)


def pennants():
    # Four long tail-cut standards carry the archive seal in folded silk.
    for angle in (44, -44, 129, -129):
        f = F.offset(yaw=pi+radians(angle)).offset(z=-78, y=84)
        for side in (-1, 1):
            f.box(side*5.32, .18, -4.32, .39, .44, 9.8, GILT)
        f.box(0., 0., 0., 13.4, .74, .83, GOLD, GILT)
        length = 28.7 if abs(angle) == 44 else 21.8
        def silk(x, t, offset=0.):
            y = -length*t-6.3*max(0., 5*t-4)*(1.-abs(x))
            z = .67*sin(x*8+t*3.)+1.5*t+.7*sin(t*5.)+offset
            return f.v(x*5.34, y, z)
        for j in range(20):
            for i in range(-8, 8):
                c = (TEAL, '038896', '007384', '008F9E')[i%4]
                if i in (-8, 7) or j in (1, 17, 19):
                    c = GOLD if i%2 else LEMON
                elif j == 18:
                    c = BLUE
                face([silk(i/8, j/20), silk(i/8, (j+1)/20),
                      silk((i+1)/8, (j+1)/20), silk((i+1)/8, j/20)], c)
        rosette(lambda u, t: silk(u, t, .73), 0, .5, .8, .29, LEMON, GOLD)
        rosette(lambda u, t: silk(u, t, .96), 0, .5, .37, .087, BLUE, SKY, 4)


UP = np.array((0., 1., 0.))


def unit(v):
    return v/np.linalg.norm(v)


def frame(axis):
    u = unit(np.cross(axis, UP if abs(axis[1]) < .95 else (0, 0, 1)))
    return u, np.cross(axis, u)


def spindle(o, axis, rows, n=16):
    """Turn a succession of sections about an inclined instrument axis."""
    u, v = frame(axis)
    directions = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
    last = None
    for h, r, colour in rows:
        rim = [F.v(*(o+axis*h+r*t)) for t in directions]
        if last:
            join(last, rim, colour)
        else:
            face(rim[::-1], BRONZE)
        last = rim
    face(rim, colour[0] if isinstance(colour, tuple) else colour)


def rod(p, q, r, colour=GOLD, n=8):
    spindle(p, unit(q-p), [(0, r, None), (np.linalg.norm(q-p), r, colour)], n)


def wheel(o, u, v, r, w, n, graduated=False):
    """A bevelled brass meridian with etched degree markings on both faces."""
    normal = np.cross(u, v)
    def circ(a, radius, z):
        return F.v(*(o+radius*(cos(a)*u+sin(a)*v)+normal*z))
    last = None
    for dr, z, colour in [(-1., -.55, None), (-1., .55, GILT), (-.71, .81, LEMON),
                          (.71, .81, LAPIS if graduated else GOLD), (1., .55, GOLD),
                          (1., -.55, BRONZE), (.71, -.81, GILT),
                          (-.71, -.81, LAPIS if graduated else LEMON), (-1., -.55, GOLD)]:
        circle = [circ(i*tau/n, r+w*dr, w*z) for i in range(n)]
        if last:
            join(last, circle, colour)
        last = circle
    if graduated:
        for i in range(n):
            a = i*tau/n
            length = 1.3 if i%4 == 0 else .71
            for s in (-1, 1):
                face([circ(a+d, r+w*k, s*.85*w)
                      for d, k in [(-.007, -.63), (.007, -.63), (.007, length-.63),
                                   (-.007, length-.63)]], LEMON if i%4 else SKY)


def refractor():
    # The suspended objective looks toward the arriving player from the
    # east alcove. Its two bearings sit on a separate graduated meridian.
    p = np.array((69., 42., 21.))
    axis = unit(np.array((-.47, .606, -.635)))
    u, v = frame(axis)
    spindle(p, axis, [
        (-32, 1.41, None), (-31.44, 1.87, GOLD), (-30.72, 1.9, BRONZE),
        (-30.31, 1.29, LEMON), (-26, 1.29, (GILT, GOLD)), (-25.65, 2.88, COPPER),
        (-24.5, 3.14, GOLD), (-23.83, 2.8, LEMON), (-18., 3.35, (UMBER, OAK, COPPER)),
        (-17.42, 4.29, BRONZE), (-16.78, 4.64, GOLD), (-16.23, 4.58, LEMON),
        (-15.93, 4.27, GOLD), (-11., 4.6, (GILT, GOLD, GOLD, GILT)),
        (-10.4, 5.26, LEMON), (-9.51, 5.32, BRONZE), (-9.17, 5., GOLD),
        (-3., 5.4, LAPIS), (-2.63, 5.97, LEMON), (2.63, 6.08, (GOLD, GILT)),
        (3.05, 5.86, LEMON), (14.8, 6.68, (BLUE, LAPIS, NAVY, LAPIS)),
        (15.31, 7.39, GOLD), (16.07, 7.45, GILT), (16.43, 7.11, LEMON),
        (18.5, 7.42, TEAL), (19.19, 7.86, LEMON), (21.8, 7.94, (GILT, GOLD)),
        (22.13, 8.36, BRONZE), (22.77, 8.54, LEMON), (26.2, 9.13, (GOLD, GILT, GOLD)),
        (26.69, 9.84, BRONZE), (27.73, 10.02, GOLD), (28., 9.56, LEMON),
        (28., 8.71, TEAL), (28.21, 8.51, GOLD), (28.21, 7.6, BRONZE),
        (27.34, 7.41, INK), (27.38, 6.82, SKY), (27.7, 5.71, AZURE),
        (27.95, 4.13, BLUE), (28.07, 1.9, LAPIS), (28.11, .45, NAVY)], 40)
    # Crescent glints on the blue convex glass.
    for j in range(9):
        a = .35+.21*j
        def glint(t, r):
            return F.v(*(p+axis*28.33+(u*cos(t)+v*sin(t))*r))
        face([glint(a, 5.74), glint(a+.21, 5.74), glint(a+.21, 5.32-.67*sin((j+1)*pi/9)),
              glint(a, 5.32-.67*sin(j*pi/9))], ICE)
    for i in range(16):
        a = tau*i/16
        def brass(t, h):
            return F.v(*(p+axis*h+(u*cos(t)+v*sin(t))*(5.86+.071*(h-3)+.16)))
        for side in (-1, 1):
            face([brass(a, 3.27), brass(a+side*.16, 9), brass(a, 14.43)],
                 GOLD if side < 0 else GILT)
        a0 = u*cos(a)+v*sin(a)
        rod(p+axis*(-9.15)+a0*5., p+axis*(-3.03)+a0*5.4, .15, GOLD, 6)
    wheel(p, axis, v, 17.55, 1.18, 96, True)
    spindle(p, u, [(-11, 1.4, None), (-10.61, 2., SKY), (-9.8, 3.3, GOLD),
                   (-8.91, 3.3, GILT), (-8.3, 2.29, LEMON), (8.3, 2.29, BRONZE),
                   (8.91, 3.3, LEMON), (9.8, 3.3, GILT), (10.61, 2., GOLD),
                   (11, 1.4, SKY)], 24)
    for side in (-1, 1):
        bearing = p+side*9*u
        for s in (-1, 1):
            foot = p+v*s*17.6
            rod(bearing, foot, .75, BRONZE)
            rod(bearing+u*side*.6, foot, .31, LEMON)
        crown = bearing+UP*21
        rod(bearing, crown, .93, GILT, 12)
        spindle(crown, UP, [(-2, 1.41, None), (-.96, 2.37, GOLD), (.34, 2.3, BLUE),
                             (1.11, 1.88, LEMON), (2, 1.01, GILT)])
        for s in (-1, 1):
            rod(crown, crown+np.array((s*7, 50, s*8)), .29, GOLD)
        weight = bearing-UP*19
        rod(bearing, weight, .48, BRONZE)
        spindle(weight, UP, [(-5.92, .15, None), (-3.21, 2.45, GILT), (-2.36, 2.47, GOLD),
                             (.42, 1.76, TEAL), (1.21, 2.23, LEMON), (2.11, .6, BRONZE)])
    # The smaller finder scope is offset from the main objective.
    finder = p-v*8.6
    for h in (-8, 4):
        rod(p+axis*h, finder+axis*h, .41)
    spindle(finder, axis, [(-13., .81, None), (-11., .85, LEMON), (-10., 1.39, GOLD),
                          (-4., 1.62, OAK), (-3., 1.73, LEMON), (6., 1.81, GILT),
                          (7., 2.03, GOLD), (7.55, 2.04, LEMON), (7.58, 1.66, SKY)])


def globe(p, r, colours):
    rows = []
    for i in range(13):
        a = (i-6)*pi/12.7
        rows.append((r*sin(a), r*cos(a), colours[i%len(colours)]))
    spindle(p, UP, rows, 24)


def orrery():
    # A planetarium counterbalances the telescope in the western book bay.
    p = np.array((-68., 40., 31.))
    spindle(p, UP, [(-25, .16, None), (-21, 1.89, GOLD), (-18.7, .5, GILT),
                     (20., .49, GOLD), (21., 3.5, GILT), (21.66, 3.51, LEMON),
                     (23.16, 1.95, BLUE), (24., 2.24, GOLD), (27., .32, BRONZE), (72., .22, GOLD)])
    globe(p, 6.15, (FLAME, GOLD, LAMP, FLAME))
    for i in range(16):
        a = tau*i/16
        direction = np.array((cos(a), sin(a), 0.))
        spindle(p, direction, [(5.6, 1.37, None), (7., 1.04, GOLD),
                                (8.3 if i%2 else 10.6, .05, LEMON)], 6)
    for j, (r, tilt, phase, radius, colours) in enumerate((
        (11.8, .57, 2.48, 2.05, (BLUE, TEAL, AZURE)),
        (16., -.35, -.59, 3.14, ('B74156', COPPER, IVORY, OAK, SPICE)),
        (20.7, .22, -2.6, 3.95, (TEAL, SKY, AZURE, LAPIS, BLUE, AZURE)),
        (23.7, -.49, 1.26, 1.8, (BLUE, TEAL, SKY)))):
        u = np.array((1., 0., 0.))
        v = np.array((0., sin(tilt), cos(tilt)))
        wheel(p, u, v, r, .34, 64)
        planet = p+r*(u*cos(phase)+v*sin(phase))
        globe(planet, radius, colours)
        if j == 2:
            wheel(planet, u, v, radius*1.47, .41, 36)
        for s in (-1, 1):
            rod(p+u*s*r, p+UP*21, .115, GILT, 5)
            rod(p+v*s*r, p-UP*19, .115, GOLD, 5)


def sculpt():
    geo.points.clear()
    geo.colors.clear()
    geo.faces.clear()
    R.seed(71931)
    counts = {}
    for part in (clock_floor, canopy, galleries, pennants, refractor, orrery):
        start = len(geo.faces)
        part()
        counts[part.__name__] = sum(len(f)-2 for f in geo.faces[start:])
    assert len(geo.faces) == len(geo.colors)
    assert sum(counts.values()) <= 200000, counts
    return counts


def clearance(triangles):
    # Conservative per-triangle tests. In the shaft, the radial projection
    # onto each triangle's mean direction bounds *all* points of the face,
    # including the chords of the narrowest lip, not just its corners.
    x0, y0, _ = triangles.min(axis=1).T
    x1, y1, _ = triangles.max(axis=1).T
    corridor = (y1 >= 6) & (y0 <= 86)
    half_span = np.maximum(x0, -x1)[corridor].min(initial=1000.)
    high = triangles[y1 >= 115][:, :, [0, 2]]
    axis = high.mean(axis=1)
    axis /= np.maximum(1.e-8, np.linalg.norm(axis, axis=1, keepdims=True))
    radius = (high*axis[:, None, :]).sum(axis=2).min(initial=1000.)
    normals = np.cross(triangles[:, 1]-triangles[:, 0], triangles[:, 2]-triangles[:, 0])
    area = np.linalg.norm(normals, axis=1).min()*.5
    assert half_span >= 38. and radius >= 34. and area > 1.e-7, (half_span, radius, area)
    return float(half_span), float(radius), float(area)


def audit(path, parts):
    data = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from('<4sIII4s', data)
    assert magic == b'glTF' and version == 2 and size == len(data) and kind == b'JSON'
    meta = json.loads(data[20:20+length])
    assert len(meta['meshes']) == len(meta['nodes']) == 1 and 'images' not in meta
    assert set(meta['nodes'][0]) == {'mesh', 'name'}

    def unpack(index):
        acc = meta['accessors'][index]
        view = meta['bufferViews'][acc['bufferView']]
        offset = 28+length+view.get('byteOffset', 0)+acc.get('byteOffset', 0)
        dtype = {5126: '<f4', 5123: '<u2', 5125: '<u4', 5121: 'u1'}[acc['componentType']]
        n = {'VEC3': 3, 'SCALAR': 1}[acc['type']]
        stride = np.dtype(dtype).itemsize
        return np.ndarray((acc['count'], n), dtype, data, offset,
                          strides=(view.get('byteStride', stride*n), stride))

    lower, upper = np.full(3, np.inf), np.full(3, -np.inf)
    width = shaft = area = 1000.
    draws = []
    for primitive in meta['meshes'][0]['primitives']:
        attrs = primitive['attributes']
        assert {'POSITION', 'NORMAL', 'COLOR_0'} <= set(attrs)
        p = unpack(attrs['POSITION'])
        idx = unpack(primitive['indices']).reshape(-1, 3)
        assert np.isfinite(p).all() and idx.max() < len(p)
        assert np.allclose(np.linalg.norm(unpack(attrs['NORMAL']), axis=1), 1., atol=.0001)
        lower = np.minimum(lower, p.min(axis=0))
        upper = np.maximum(upper, p.max(axis=0))
        draws.append(len(idx))
        for i in range(0, len(idx), 8192):
            w, s, a = clearance(p[idx[i:i+8192]])
            width, shaft, area = min(width, w), min(shaft, s), min(area, a)
    assert np.all(lower >= (-111, -5, -96)) and np.all(upper <= (111, 134, 96))
    assert len(draws) == 5 and sum(draws) == sum(parts.values()) <= 200000
    return dict(file=path.name, bytes=size, draws=len(draws), triangles=sum(draws),
                triangles_by_draw=draws, parts=parts, min=lower.tolist(), max=upper.tolist(),
                min_triangle_area=area, min_half_width_y6_to_86=width,
                shaft_radius_lower_bound_y115_to_235=shaft)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    OUT.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    parts = sculpt()
    mesh = bpy.data.meshes.new('Meridian Archive')
    mesh.from_pydata(geo.points, [], geo.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    for name, glow, roughness, metal in [
        ('Cedar and amber sandstone', (.034, .008, .003), .78, 0.),
        ('Celadon and cobalt mosaic', (.003, .016, .073), .36, .04),
        ('Chased brass', (.076, .025, .004), .31, .31),
        ('Honey lanterns', (1., .39, .064), .22, 0.),
        ('Star glass', (.063, .64, 1.), .18, .04)]:
        mat = geo.paint(name, glow)
        mat.use_backface_culling = False
        shader = mat.node_tree.nodes['Principled BSDF']
        shader.inputs['Roughness'].default_value = roughness
        shader.inputs['Metallic'].default_value = metal
        mesh.materials.append(mat)
    paint = mesh.color_attributes.new(name='Paint', type='BYTE_COLOR', domain='CORNER')
    palette = {}
    for code in set(geo.colors):
        group = (1 if code in TILES else 2 if code in METALS else 3 if code in (FLAME, LAMP)
                 else 4 if code in (SKY, ICE) else 0)
        palette[code] = group, (*(c/255 for c in bytes.fromhex(code)), 1.)
    for poly, code in zip(mesh.polygons, geo.colors):
        poly.material_index, rgba = palette[code]
        for idx in poly.loop_indices:
            paint.data[idx].color_srgb = rgba
    for buffer in (geo.points, geo.colors, geo.faces):
        buffer.clear()
    obj = bpy.data.objects.new('Meridian Archive', mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = OUT/'library.glb'
    from tour_paint import painted_glb
    painted_glb(obj, path)
    summary = audit(path, parts)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_library.blend')) == {'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print('PASS Meridian Archive', summary, flush=True)


if __name__ == '__main__':
    build()
