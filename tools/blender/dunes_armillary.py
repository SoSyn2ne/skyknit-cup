"""The Stargazer's Gate. Original hand-drawn reliefs in Godot metres, Y up, +Z front.

Run tools/world_tour_blender.ps1 -Model dunes_armillary. The two GLBs have
identity transforms. Course placement supplies the inclination of each dial.
"""
from math import cos, sin, pi, tau, hypot, radians
from pathlib import Path
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, ROOT, material, tone

ART = ROOT / 'godot/art/dunes'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_armillary'
ENAMEL, BRASS, ICE, FIRE = range(4)
PATINA, EARTH, OCHRE, GOLD, SUN, PEARL = '542936', '904523', 'ca742d', 'ffa935', 'ffdb77', 'fff3c5'
INK, COBALT, AZURE, TEAL, JADE, MINT = '100f39', '172975', '2254b2', '084765', '057e91', '50f5ef'
WINE, OPAL, RUBY = '4a205a', 'd24699', 'fc2850'
SIDES = (-1, 1)


def arc(x, y, rx, ry, start, stop, n):
    return [(x+rx*cos(t), y+ry*sin(t)) for t in
            (radians(start+(stop-start)*i/n) for i in range(n+1))]


def polar(a, y, z):
    # y spans the distance between the two ellipses, measured at the crown.
    return V(((93.+22.*y/18.)*sin(a), (63.+y)*cos(a), z))


class Dial(Carving):
    backing = None

    def frame(self, angle, elevation=11.55):
        self.speed = hypot((93.+22.*elevation/18.)*cos(angle), (63.+elevation)*sin(angle))
        self.place = lambda xyz: polar(angle+xyz[0]/self.speed, elevation+xyz[1], xyz[2])

    def loop(self, rings, paint, mat, name):
        """Closed sweeps for the turned mouldings and pierced metalwork."""
        first, size = len(self.vertices), len(rings[0])
        self.piece(rings, paint, mat, name)
        del self.faces[-2:], self.materials[-2:]
        last = first + (len(rings)-1)*size
        for i in range(size):
            k = (i+1) % size
            self.faces.append((last+i, last+k, first+k, first+i))
            self.materials.append((mat, False))

    def rim(self, profile, mat=BRASS, n=240):
        self.place = lambda p: p
        # The innermost chord must be tangent to the clear ellipse. Inscribed
        # chords would each shave a few millimetres off the nominal opening.
        def point(a, y, z):
            if y == 0:
                p = polar(a+pi/n, 0., z)
                return V((p.x/cos(pi/n), p.y/cos(pi/n), z))
            return polar(a, y, z)
        rings = [[point(i*tau/n, y, z) for y, z, _ in profile] for i in range(n)]
        self.loop(rings, lambda j, i, p: profile[i][2], mat, 'turned bezel')

    def stroke(self, path, widths, z, tint=SUN, mat=BRASS, detail='chasing'):
        """Tapered, raised half-round wire, with a flat foot buried in the enamel."""
        rings = []
        for i, (x,y) in enumerate(path):
            a, b = path[max(i-1, 0)], path[min(i+1, len(path)-1)]
            u, v = b[1]-a[1], a[0]-b[0]
            w = widths[i] if isinstance(widths, list) else widths
            scale = w/hypot(u, v)
            rings.append([(x+u*scale*s, y+v*scale*s, self.backing if h < 0 and self.backing else z+w*h) for s,h in
                          ((-.92,-.64), (-1.,.13), (-.38,.84), (.42,.87), (1.,.08), (.9,-.64))])
        self.piece(rings, lambda j,i,p: tone(tint, (.38,.76,1.26,1.,.59,.35)[i]), mat, detail)

    def boss(self, x, y, rx, ry, z, h, tint=SUN, mat=BRASS, n=10, name='cabochon'):
        rings = [[(x+rx*r*cos(tau*i/n), y+ry*r*sin(tau*i/n), self.backing if dz < 0 and self.backing else z+dz*h) for i in range(n)]
                 for r,dz in ((.96,-.15), (1.,.26), (.76,.75), (.41,1.))]
        self.piece(rings, lambda j,i,p: tone(tint,(.37,.64,1.,1.35)[j]), mat, name)

    def relief(self, edge, back, front, tint=GOLD, mat=BRASS, name='repoussé'):
        self.piece([[(x,y,z) for x,y in edge] for z in (self.backing or back,front)],
                   lambda j,i,p: tone(tint,.45 if j == 0 else 1.), mat, name)

    def star(self, x, y, r, z, tint, mat=BRASS, points=4, aspect=1.):
        edge = []
        for k in range(2*points):
            a = k*pi/points
            d = r*(.28 if k%2 else .67 if k%4 and points == 8 else 1.)
            edge.append((x+d*cos(a)*aspect, y+d*sin(a)))
        self.relief(edge, z-.14, z+.13, tint, mat, 'star')

    def jewel(self, x, y, r, z, hot):
        self.boss(x,y,r*1.18,r*1.18,z,.54,GOLD,n=12,name='collet')
        self.boss(x,y,r,r,z+.39,.72,RUBY if hot else JADE,ENAMEL,n=9)
        self.boss(x-.13*r,y+.12*r,.52*r,.55*r,z+1.,.32,
                  SUN if hot else MINT,FIRE if hot else ICE,n=7,name='starlight')


def bezels(g, first):
    # The flight camera can see the inside barrel as well as the face and back.
    # The thin reflecting strips break up the dark underside during the pass.
    g.rim([(0,-5.54,OCHRE), (0,-3.46,GOLD), (.16,-3.14,PATINA), (.16,-2.91,EARTH),
           (0,-2.61,GOLD), (.38,-2.38,INK), (.38,2.38,INK), (0,2.6,EARTH),
           (.16,2.91,PATINA), (.16,3.14,OCHRE),
           (0,3.46,SUN), (0,5.54,GOLD), (.48,6.24,PEARL), (1.13,6.24,GOLD),
           (1.59,5.68,OCHRE), (1.59,-5.68,EARTH), (1.13,-6.24,GOLD), (.48,-6.24,SUN)])
    g.rim([(16.05,-6.36,EARTH), (16.05,6.36,OCHRE), (16.39,6.81,SUN),
           (16.59,6.81,PEARL), (16.81,6.53,EARTH), (17.38,6.53,GOLD),
           (17.55,7.,SUN), (17.81,7.,PEARL), (18.,6.45,GOLD),
           (18.,-5.7,EARTH), (17.75,-6.6,GOLD), (17.46,-7.,SUN),
           (16.61,-7.,GOLD), (16.33,-6.71,OCHRE)])
    g.rim([(6.27,-5.4,EARTH), (6.27,5.73,GOLD), (6.53,6.17,SUN),
           (6.95,6.17,PEARL), (7.23,5.83,GOLD), (7.23,-5.4,GOLD),
           (6.9,-6.,SUN), (6.57,-6.,OCHRE)])
    # Handset divisions of the outer circle, one larger index every five ticks.
    for i in range(240):
        g.frame(tau*i/240, 17.11)
        w = .46 if i%5 == 0 else .16
        g.relief([(-w,-.04), (.14-w,.34), (w,.08), (w-.14,-.35)],
                 6.48,6.84, (JADE if first else COBALT) if i%5 == 0 else SUN,
                 ENAMEL if i%5 == 0 else BRASS, 'calendar index')
    # The recessed soffit is only visible at the instant the rider passes
    # through the gate. Stars and chevrons sit entirely behind the clear lip.
    for i in range(72):
        a = tau*i/72
        g.frame(a, 0.)
        g.place = lambda p: polar(a+p[0]/g.speed, .4-p[2], p[1])
        w = g.speed*pi/72*.97
        g.relief([(-w,0),(-w*.61,-2.04),(w*.61,-2.04),(w,0),
                  (w*.61,2.04),(-w*.61,2.04)],-.11,.09,COBALT if first else JADE,
                 ENAMEL,'soffit')
        if i%3 == 0:
            g.star(0,0,1.86,.15,SUN if first else MINT,FIRE if first else ICE,8)
        else:
            for s in SIDES:
                g.relief([(s*.43,-1.65),(s*1.24,-1.65),(s*2.38,0),
                          (s*1.24,1.65),(s*.43,1.65),(s*1.59,0)],.06,.24,SUN)


def arcade(g):
    # Each pier blooms into half of the springing of the two neighbouring arches.
    for i in range(72):
        g.frame(tau*i/72, 0.)
        pitch = tau*g.speed/72
        sections = []
        for y, fraction, depth in ((1.26,.47,4.72), (1.69,.34,5.26), (2.2,.203,5.13),
                                   (3.05,.153,4.66), (4.1,.154,4.8), (4.86,.189,4.95),
                                   (5.53,.24,5.12), (6.,.358,5.32), (6.38,.51,5.39)):
            w = fraction*pitch
            sections.append([(w*x,y,depth*z) for x,z in
                             ((-1,-.86),(-.7,-1),(.7,-1),(1,-.86),(1,.86),(.7,1),(-.7,1),(-1,.86))])
        g.piece(sections, lambda j,k,p: (OCHRE,SUN,GOLD,EARTH,OCHRE,GOLD,SUN,EARTH)[k],
                BRASS,'ogee pier')
        g.relief([(0,1.55),(.56,3.82),(0,6.15),(-.56,3.82)],4.5,5.29,
                 COBALT if i%3 else TEAL,ENAMEL,'pier enamel')
        if i%3 == 0:
            g.star(0,3.83,.59,5.39,SUN,FIRE)


def eyes(g, x, y, z):
    for s in SIDES:
        g.boss(s*x,y,.4,.29,z,.17,INK,ENAMEL,8)
        g.boss(s*x,y+.08,.16,.14,z+.13,.12,MINT,ICE,6)


def aries(g):
    for s in SIDES:
        horn = arc(3.,1.24,2.03,2.04,177,-124,15)
        horn += [(2.32,.94),(3.05,1.52),(3.58,.92)]
        g.stroke([(s*x,y) for x,y in horn], [.86-.033*i for i in range(len(horn))], 5.16)
        for i in range(1,10,2):
            x,y = horn[i]
            g.stroke([(s*(x*.87+.39),y*.87+.16),(s*(x*1.19-.57),y*1.19-.23)],
                     .1,5.94-i*.026,OCHRE)
        g.relief([(s*1.1,.28),(s*3.,-.78),(s*2.36,-1.18),(s*.91,-.74)],4.64,5.36,GOLD)
    g.boss(0,.47,1.7,1.83,4.58,1.39,SUN)
    g.stroke([(0,.69),(0,-.74),(0,-2.38)], [1.15,1.29,.68],5.13,GOLD)
    g.boss(0,-2.46,.88,.61,5.37,.76,PEARL)
    g.star(0,1.12,.58,6.03,AZURE,ENAMEL)
    eyes(g,.84,-.51,5.93)


def taurus(g):
    for s in SIDES:
        g.stroke([(s*1.,1.),(s*2.4,1.7),(s*4.11,1.78),(s*5.38,2.62),(s*5.93,3.58)],
                 [.83,.84,.62,.38,.07],5.15,PEARL)
        g.relief([(s*1.42,.88),(s*4.07,1.04),(s*3.44,.14),(s*1.52,-.43)],4.55,5.51)
    g.relief([(-1.92,1.79),(0,2.39),(1.92,1.79),(2.15,.31),(1.18,-2.47),
              (-1.18,-2.47),(-2.15,.31)],4.52,5.61,OCHRE)
    g.boss(0,.45,1.98,1.78,5.22,1.02,GOLD)
    g.boss(0,-1.94,1.57,.87,5.17,.95,SUN)
    for s in SIDES:
        g.boss(s*.61,-2.,.27,.18,6.,.22,EARTH)
    eyes(g,1.04,.04,5.99)
    g.stroke(arc(0,-2.28,.63,.78,151,389,9),.15,6.19,PEARL)


def gemini(g):
    for s in SIDES:
        g.boss(s*1.9,2.58,.83,.95,4.63,1.1,PEARL)
        g.stroke([(s*2.,1.78),(s*1.74,.51),(s*1.96,-.67)], [.87,.77,.61],5.12,GOLD)
        g.stroke([(s*2.42,1.31),(s*3.42,.3),(s*3.79,-.67)], [.46,.29,.18],5.04,SUN)
        g.stroke([(s*1.46,1.4),(s*.73,.68),(0,.56)], [.39,.27,.24],5.14,PEARL)
        for k in SIDES:
            g.stroke([(s*1.91,-.54),(s*1.91+k*.45,-1.81),(s*1.91+k*.77,-3.1),
                      (s*1.9+k*1.16,-3.13)],[.57,.42,.28,.2],5.09,SUN)
        g.relief([(s*1.04,.03),(s*2.67,.03),(s*3.15,-1.63),(s*.74,-1.63)],
                 5.,5.77,GOLD)
        g.star(s*1.91,.45,.46,5.84,MINT,ICE)
    g.star(0,2.34,.73,4.81,SUN,FIRE)


def claws(g, s, x, y):
    g.stroke([(s*(x-1.79),y-.95),(s*x,y-.68),(s*(x+.52),y+.41),
              (s*x,y+1.29),(s*(x-.88),y+1.69)],[.3,.48,.63,.37,.09],5.12,GOLD)
    g.stroke([(s*(x+.32),y+.05),(s*(x-.44),y+.54),(s*(x-.76),y+1.12)],
             [.51,.31,.09],5.24,SUN)


def cancer(g):
    for s in SIDES:
        claws(g,s,4.16,1.41)
        for k in range(3):
            g.stroke([(s*1.75,.42-k*.53),(s*(3.93-.28*k),-.06-k*.68),
                      (s*(5.16-.36*k),-1.14-.86*k)], [.34,.25,.06],5.,SUN)
        g.boss(s*.94,1.01,.32,.45,5.21,.62,PEARL)
    g.boss(0,-.31,2.71,1.58,4.59,1.5,GOLD)
    g.stroke(arc(0,-.6,2.01,1.21,26,154,8),.16,5.96,SUN)
    g.star(0,-.65,.78,6.13,MINT,ICE)


def leo(g):
    g.stroke([(-2.3,-1.29),(-3.51,-2.68),(-5.27,-2.51),(-5.9,-1.17),
              (-5.41,.07),(-4.4,.61),(-4.34,1.55)], [.32,.21,.24,.21,.24,.28,.52],5.02,SUN)
    g.boss(-.71,-.41,3.48,1.44,4.63,1.14)
    g.boss(-2.48,-1.36,1.44,1.46,4.54,1.21,GOLD)
    for x in (-2.73,1.11,2.34):
        g.stroke([(x,-1.),(x+.12,-2.92),(x+1.,-3.06)], [.61,.42,.28],5.28,PEARL)
    for k in range(8):
        a = 1.+k*.59
        g.stroke([(2.35,1.22),(2.35+1.71*cos(a),1.33+1.59*sin(a)),
                  (2.63+2.5*cos(a+.41),.84+2.56*sin(a+.41))],[.75,.61,.12],
                 5.22+k*.028,OCHRE if k%2 else GOLD)
    g.boss(2.65,1.15,1.52,1.51,5.32,1.13,SUN)
    g.boss(3.96,.74,1.08,.59,5.54,.86,PEARL)
    g.boss(3.36,1.47,.31,.18,6.32,.17,INK,ENAMEL)


def virgo(g):
    # Winged harvest maiden holding the single ear of Spica.
    for k in range(5):
        g.stroke([(-.51,1.),(-2.35,1.48-k*.55),(-4.09,2.11-k*.73),
                  (-5.38+.48*k,3.5-k*.99)],[.54,.52,.38,.09],4.98+k*.034,PEARL)
    g.relief([(-.99,.31),(-.07,.47),(1.71,-2.6),(-1.46,-3.21),(-3.57,-2.81)],
             4.55,5.56,GOLD)
    for k in range(3):
        g.stroke([(-.42,0),(-.63+.44*k,-1.31),(-2.49+1.42*k,-2.74)],
                 [.15,.23,.06],5.61,SUN)
    g.boss(-.42,1.02,.95,1.12,4.71,1.08)
    g.boss(-.36,2.74,.81,.87,4.64,1.06,PEARL)
    g.stroke([(.11,1.53),(1.52,.29),(3.13,.6)],[.44,.27,.2],5.21,PEARL)
    g.stroke([(2.47,-2.73),(3.,.91),(3.71,3.34)],.16,5.07)
    for k in range(3):
        for s in SIDES:
            g.stroke([(3.04+k*.11,.67+k*.65),(3.41+k*.21+s*.82,1.79+k*.61)],
                     [.27,.07],5.19,GOLD)


def libra(g):
    g.stroke([(0,-2.63),(0,.86),(0,3.03)], [.42,.31,.21],5.06)
    g.stroke([(-4.96,1.71),(0,2.14),(4.96,1.71)],[.26,.39,.26],5.32,PEARL)
    g.star(0,2.35,1.17,5.77,SUN,FIRE)
    g.relief([(-.29,-2.24),(.29,-2.24),(2.09,-3.03),(-2.09,-3.03)],4.57,5.74)
    for s in SIDES:
        x = s*4.14
        g.stroke([(x-1.9,-1.13),(x,1.77),(x+1.9,-1.13)],.15,5.06,SUN)
        g.relief([(x-2.17,-1.06),(x+2.17,-1.06),(x+1.36,-1.87),
                  (x,-2.24),(x-1.36,-1.87)],4.59,5.72,GOLD)
        g.stroke([(x-2.07,-1.08),(x+2.07,-1.08)],.16,5.79,PEARL)
        g.boss(x,1.72,.39,.42,5.35,.49,SUN)


def scorpio(g):
    for s in SIDES:
        claws(g,s,4.51,1.17)
        for k in range(3):
            g.stroke([(s*.81,.78-.5*k),(s*(2.85-.19*k),.64-.61*k),
                      (s*(3.7-.23*k),-.03-.66*k)],[.22,.21,.08],5.13,SUN)
    for k in range(4):
        g.boss(0,1.08-.66*k,1.41-.14*k,.69,4.61,1.13+.13*k,GOLD)
    tail = [(-.25,-1.55),(-.07,-2.14),(.57,-2.57),(1.49,-2.83),(2.49,-2.84),
            (3.36,-2.65),(4.1,-2.31),(4.56,-1.71),(4.58,-1.06)]
    for i,(x,y) in enumerate(tail):
        g.boss(x,y,.63-i*.024,.47,4.73,.86,SUN,n=7)
    g.relief([(4.,-1.11),(4.49,-.31),(5.42,.1),(4.97,-1.22)],4.69,5.85,PEARL)


def sagittarius(g):
    g.stroke([(-4.64,2.03),(-1.88,2.56),(.22,1.61),(1.14,.62),
              (2.88,.07),(4.1,-1.07),(4.4,-3.03)], [.09,.36,.41,.52,.41,.36,.09],5.16,SUN)
    g.stroke([(-4.64,2.03),(-2.21,-1.47),(4.4,-3.03)],.129,5.12,PEARL)
    g.stroke([(-4.14,-2.64),(4.06,2.48)],.25,5.63,GOLD)
    g.relief([(2.79,2.61),(5.39,3.34),(4.19,1.13),(3.97,2.28)],4.63,5.94,PEARL)
    for j in range(3):
        for s in SIDES:
            x = -2.56-.52*j
            g.stroke([(x,x*.62),(x-1.08-s*.51,x*.62-.57+s*.65)],[.21,.11],5.72,SUN)


def capricorn(g):
    # Sea goat. Ribbed horns sweep backwards into a spiral fish tail.
    for j in range(2):
        horn = arc(-.08-.27*j,.63-.31*j,2.89-.42*j,2.72-.47*j,155,5,12)
        g.stroke(horn,[.55-.036*i for i in range(13)],5.03+.17*j,PEARL if j else GOLD)
    g.stroke([(-3.04,.94),(-2.04,-1.19),(-.39,-2.16),(1.72,-2.34),
              (3.54,-1.59),(4.16,-.36)],[1.11,1.42,1.22,.89,.55,.24],5.08,GOLD)
    g.boss(-3.11,.59,1.19,1.52,4.71,1.46,SUN)
    g.boss(-4.22,-.03,1.14,.61,4.64,1.27,PEARL)
    g.boss(-3.56,.71,.33,.22,6.03,.27,INK,ENAMEL)
    g.relief([(4.13,-.86),(3.11,.91),(3.39,1.72),(4.46,.36),(5.92,.63),
              (5.54,-.29)],4.58,5.79,SUN)
    for j in range(4):
        g.stroke(arc(.71*j-.42,-1.97,.44,.59,-101,111,6),.13,6.12-.12*j,PEARL)


def aquarius(g):
    g.stroke(arc(-3.64,1.14,1.44,1.09,40,322,12),.28,5.1,SUN)
    g.boss(-2.39,.39,1.95,2.13,4.59,1.38,GOLD)
    g.stroke([(-2.22,1.17),(-.77,2.23),(.57,2.53)],[1.04,.71,.84],5.08,SUN)
    g.stroke([(-.16,3.38),(.37,2.52),(.37,1.66)],.22,5.84,PEARL)
    for k in range(3):
        g.stroke([(.58,2.44),(1.45+k*.58,1.74+k*.31),(2.1+k*.78,-.51+k*.43),
                  (3.79+k*.76,-.74+k*.4),(4.08+k*.72,-.31+k*.39)],
                 [.24,.29,.18,.14,.06],5.1,MINT if k == 1 else SUN,ICE if k == 1 else BRASS)
    for k in range(2):
        g.stroke([(i*.69-4.83,-2.08-k*.83+.26*sin(i*pi/2)) for i in range(15)],
                 .16,5.04,SUN if k else MINT)
    g.star(-2.42,.11,.93,6.05,JADE,ENAMEL)


def pisces(g):
    for s in SIDES:
        g.boss(s*.76,s*1.41,3.51,1.11,4.64,1.31,SUN)
        g.relief([(s*2.78,s*1.38),(s*5.21,s*2.75),(s*4.76,s*1.38),(s*5.18,s*.31)],
                 4.61,5.67,GOLD)
        g.relief([(-s*.68,s*2.11),(s*.13,s*3.27),(s*2.22,s*2.21)],4.62,5.47,GOLD)
        for i in range(4):
            g.stroke(arc(s*(i*.78-.78),s*1.41,s*.39,.79,-74,74,7),
                     .12,5.92-.057*i,OCHRE)
        g.boss(-s*1.82,s*1.51,.29,.27,5.68,.26,INK,ENAMEL)


ZODIAC = (aries, taurus, gemini, cancer, leo, virgo, libra, scorpio,
          sagittarius, capricorn, aquarius, pisces)


def sky_chart(g, index, width):
    # Six individual asterisms, reflected into the second half of the almanac.
    maps = (
        [(-6,1),(-4,-.65),(-2.1,-.26),(.2,-2.1),(3,-1.3),(4.9,1.4),(2.4,2.1),(.2,-2.1)],
        [(-6,-2),(-3.2,.35),(-.4,-1.42),(3.1,2.35),(6,.59)],
        [(-5,-1.9),(-3,1.41),(.77,1.77),(2.23,-.72),(-1.55,-1.7),(-3,1.41)],
        [(-5,1.1),(-2.16,.31),(-.88,-1.87),(1.58,1.7),(3.51,-.37),(5.67,1.29)],
        [(-6,.47),(-4.66,1.96),(-2,1.51),(.23,-.41),(1.56,-1.94),(4.65,-1.21),(6,.73)],
        [(-5,.85),(-1.49,-.52),(.64,1.7),(3,-1.4),(5.87,-.87)],
    )
    points = [(x*width/7.9,y if index<6 else -y) for x,y in maps[index%6]]
    for k in range(3):
        g.stroke(arc(0,-8.+k*3.14,width*1.07,6.77,34,146,12),.063,4.67,JADE)
    g.stroke(points,.096,4.93,SUN)
    for k,(x,y) in enumerate(dict.fromkeys(points)):
        g.star(x,y,1.4 if k == 2 else .56,5.27,PEARL if k%2 else SUN,
               FIRE if k == 2 else BRASS,8 if k == 2 else 4)
    for k in range(5):
        g.star(width*(k*.38-.76),3.03*sin(4*k+index),.24,4.84,MINT if k%3 else SUN)


def zodiac():
    g = Dial('zodiac')
    bezels(g, True)
    arcade(g)
    g.rim([(6.83,-4.46,TEAL), (6.83,4.46,INK), (8.5,4.46,COBALT),
           (13.34,4.46,AZURE), (16.52,4.46,INK), (16.52,-4.46,COBALT)],ENAMEL)
    g.backing = 4.4
    for i in range(24):
        a = radians(-82.5+15*i)
        g.frame(a)
        width = .405*tau*g.speed/24
        if i < 12:
            g.boss(0,0,width,4.37,4.43,.33,INK if i%2 == 0 else COBALT,ENAMEL,32,'cameo')
            for s in SIDES:
                g.stroke(arc(0,0,width,4.22,6*s,174*s,19),.136,4.87,GOLD)
                g.star(s*(width-.71),.1,.73,4.94,SUN)
                g.star(s*.76*width,2.03,.27,4.89,MINT,ICE)
                g.star(s*.68*width,-2.54,.37,4.87,PEARL)
            # Fit the goldwork to the changing arc length of the oval.
            g.place = lambda p: polar(a+p[0]*width/(7.36*g.speed),11.55+p[1],p[2])
            ZODIAC[i](g)
            g.parts[ZODIAC[i].__name__] += 1
        else:
            sky_chart(g,i-12,width)
        g.frame(a+pi/24)
        if i < 12 or i%2:
            g.relief([(-1.87,0),(0,4.06),(1.87,0),(0,-4.06)],4.39,4.88,OCHRE)
            for s in SIDES:
                g.jewel(0,s*1.62,1.27,4.83,(i+s)%3 != 0)
        else:
            g.star(0,0,3.91,4.94,GOLD,points=8)
            g.star(0,0,2.63,5.24,PEARL)
            g.jewel(0,0,.95,5.31,False)
    return g


def pierced_star(g, index, w):
    # A continuous bevel wraps the throat of each eight-pointed opening.
    # Separate the rectangular castings with hairline slots for mounting pins.
    rings = []
    for k in range(32):
        a = k*tau/32
        c,s = cos(a),sin(a)
        u,v = c/max(abs(c),abs(s)), s/max(abs(c),abs(s))
        d = 1. if k%8 == 0 else .78 if k%4 == 0 else .43 if k%2 == 0 else .52
        x,y = 5.74*c*d,3.77*s*d
        rings.append([(u*w,v*4.71,-4.18), (u*w,v*4.71,4.28), (u*(w-.42),v*4.34,4.69),
                      (x*1.19,y*1.14,4.69), (x*1.12,y*1.1,5.22), (x,y,5.22),
                      (.94*x,.94*y,4.36), (.94*x,.94*y,-4.34), (1.06*x,1.06*y,-4.68)])
    sky = [TEAL,JADE,COBALT,TEAL,AZURE,WINE][index%6]
    g.loop(rings,lambda j,i,p: (INK,COBALT,sky,TEAL,JADE,TEAL,INK,INK,JADE)[i],
           ENAMEL,'openwork star tablet')
    lip = []
    for row in rings:
        x,y,z = row[5]
        lip.append([(x*.97,y*.97,4.93),(x*1.025,y*1.025,5.54),
                    (x*1.13,y*1.13,5.54),(x*1.17,y*1.17,4.95)])
    g.loop(lip,lambda j,i,p: (OCHRE,PEARL,GOLD,EARTH)[i],BRASS,'gilt star throat')
    # Longitude arcs and the bright points of the neighbouring star chart.
    g.backing = 4.51
    for s in SIDES:
        for v in SIDES:
            path = [(s*(w-.56),v*.61), (s*(w-1.),v*2.48), (s*(w-2.42),v*3.4),
                    (s*3.44,v*3.73),(s*1.98,v*3.43)]
            g.stroke(path,.112,4.88,SUN)
            g.star(s*(w-2.19),v*2.17,.73,5.04,MINT if v == s else PEARL,
                   ICE if index%3 == 1 and v == s else BRASS)
            g.star(s*(w-3.67),v*2.91,.29,4.97,SUN)
    g.backing = None


def tracery(g):
    # Countercurved brass tendrils alternate over and under the crossing.
    for i in range(48):
        g.frame(tau*i/48,3.94)
        half = g.speed*pi/48
        for s in SIDES:
            path = [(half*(k/6-1),s*2.36*cos(pi*k/12.)) for k in range(13)]
            width = [.24+.34*cos(pi*k/12.)**4 for k in range(13)]
            g.stroke(path,width,s*.59,PEARL if s == 1 else GOLD,detail='interlaced arabesque')
        for s in SIDES:
            g.relief([(0,s*2.82),(.68,s*1.69),(0,s*.34),(-.68,s*1.69)],-1.,1.47,
                     GOLD if s == 1 else SUN,BRASS,'lotus')
        g.boss(0,0,.89,1.03,-.41,2.41,GOLD,n=8,name='pivot')
        if i%2 == 0:
            g.jewel(0,0,.73,1.86,i%4 == 0)
        else:
            g.star(0,0,.74,2.08,PEARL)


def ecliptic():
    g = Dial('ecliptic')
    bezels(g,False)
    tracery(g)
    for i in range(24):
        a = i*tau/24
        g.frame(a)
        pierced_star(g,i,g.speed*pi/24-.078)
        g.frame(a+pi/24)
        # Stepped brass mullions clasp the two adjacent castings.
        g.relief([(0,4.91),(.86,3.81),(.48,2.42),(1.89,0),(.48,-2.42),
                  (.86,-3.81),(0,-4.91),(-.86,-3.81),(-.48,-2.42),(-1.89,0),
                  (-.48,2.42),(-.86,3.81)],-5.2,5.44,GOLD,BRASS,'clasp')
        g.jewel(0,0,1.39,5.56,i%3 == 0)
        for s in SIDES:
            g.star(0,s*3.34,.81,5.53,PEARL)
    return g


def clearance_squared(a,b,c):
    """Minimum squared distance from the origin to a projected GLB triangle.

    Input coordinates have already been divided by the ellipse radii. A
    vertex-only test could miss a chord across the opening, or a filled cap.
    """
    closest = float('inf')
    sides = []
    for (x,y),(u,v) in ((a,b),(b,c),(c,a)):
        dx,dy = u-x,v-y
        length = dx*dx+dy*dy
        t = max(0., min(1., -(x*dx+y*dy)/length)) if length else 0.
        closest = min(closest, (x+t*dx)**2+(y+t*dy)**2)
        sides.append(x*v-u*y)
    return 0. if min(sides)>0 or max(sides)<0 else closest


def audit(path, parts, expected_triangles):
    raw = path.read_bytes()
    magic,version,size,n,tag = struct.unpack_from('<4sIII4s',raw)
    assert (magic,version,size,tag) == (b'glTF',2,len(raw),b'JSON')
    doc = json.loads(raw[20:20+n])
    assert len(doc['meshes']) == len(doc['nodes']) == 1 and 'images' not in doc
    assert set(doc['nodes'][0]) == {'mesh','name'}
    primitives = doc['meshes'][0]['primitives']
    assert len(primitives) == len({p['material'] for p in primitives}) == 4

    def data(slot):
        acc = doc['accessors'][slot]
        view = doc['bufferViews'][acc['bufferView']]
        dim = {'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
        fmt = struct.Struct('<'+str(dim)+{5121:'B',5123:'H',5125:'I',5126:'f'}[acc['componentType']])
        start = 28+n+acc.get('byteOffset',0)+view.get('byteOffset',0)
        stride = view.get('byteStride',fmt.size)
        return (fmt.unpack_from(raw,start+i*stride) for i in range(acc['count']))

    lo, hi = [0.]*3, [0.]*3
    closest, smallest = float('inf'), float('inf')
    counts = {}
    for group in primitives:
        assert group.get('mode',4) == 4
        attrs = group['attributes']
        pos = list(data(attrs['POSITION']))
        assert len(pos) == doc['accessors'][attrs['COLOR_0']]['count']
        assert len(pos) == doc['accessors'][attrs['NORMAL']]['count']
        assert all(.999 < x*x+y*y+z*z < 1.001 for x,y,z in data(attrs['NORMAL']))
        assert all((x/115.)**2+(y/81.)**2 <= 1.000001 and abs(z) <= 7. for x,y,z in pos)
        for i in range(3):
            lo[i] = min(lo[i],min(p[i] for p in pos))
            hi[i] = max(hi[i],max(p[i] for p in pos))
        xy = [(x/93.,y/63.) for x,y,z in pos]
        indices = data(group['indices'])
        total = 0
        for (a,),(b,),(c,) in zip(indices,indices,indices,strict=True):
            closest = min(closest,clearance_squared(xy[a],xy[b],xy[c]))
            p,q,r = V(pos[a]),V(pos[b]),V(pos[c])
            smallest = min(smallest,(q-p).cross(r-p).length*.5)
            total += 1
        counts[doc['materials'][group['material']]['name']] = total
    triangles = sum(counts.values())
    print(path.name, triangles, 'triangles', len(counts), 'draws', lo, hi,
          'clear aperture ratio',closest**.5,'minimum area',smallest,flush=True)
    assert 0 < size < 16*1024*1024
    assert triangles == expected_triangles and triangles <= 135000
    assert smallest > 1.e-8 and .999999 <= closest**.5 <= 1.000001
    assert lo == [-115.,-81.,-7.] and hi == [115.,81.,7.]
    return dict(file=path.name,bytes=size,triangles=triangles,draws=len(counts),
                triangles_per_material=counts,bounds=list(zip(lo,hi)),minimum_area=smallest,
                aperture_radii=[93,63],minimum_aperture_ratio=closest**.5,parts=dict(parts))


def main():
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    materials = [material('Celestial enamel',.29,.08),
                 material('Lost wax brass',.34,.39),
                 material('Star sapphires',.19,.06,(.04,.68,1.)),
                 material('Sun opals',.24,.03,(1.,.42,.09))]
    summary = {}
    item = sys.argv[-1]
    stages = {'zodiac': (zodiac,), 'ecliptic': (ecliptic,)}
    for builder in stages.get(item, (zodiac,ecliptic)):
        dial = builder()
        obj = dial.finish(materials)
        parts, triangles = dial.parts, sum(len(f)-2 for f in dial.faces)
        del dial
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = ART / (obj.name+'.glb')
        result = bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',
                                            use_selection=True,export_yup=True,
                                            export_lights=False,export_cameras=False)
        assert result == {'FINISHED'}
        summary[obj.name] = audit(target,parts,triangles)
    # Each editor document is self-contained when running with a low commit limit.
    if item in stages:
        assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(item+'.blend'))) == {'FINISHED'}
        if item=='zodiac':
            (QA/'zodiac.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
            print('PASS first dial',summary[item]['triangles'],flush=True)
            return
        summary.update(json.loads((QA/'zodiac.json').read_text(encoding='utf8')))
    assert all(summary['zodiac']['parts'][figure.__name__] == 1 for figure in ZODIAC)
    assert summary['ecliptic']['parts']['openwork star tablet'] == 24
    (QA/'glb-audit.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    # Space out the dials in the editable source after exporting at the origin.
    if item not in stages:
        bpy.data.objects['ecliptic'].location.x = 246.
        assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_armillary.blend')) == {'FINISHED'}
    print('PASS Dunes armillary',sum(s['triangles'] for s in summary.values()),'triangles',flush=True)


if __name__ == '__main__':
    main()
