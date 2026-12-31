"""Pearl Coast. Build with python -B tools/world_tour_blender.py coral_sails.

All coordinates are local Godot metres, +Y up. Moonwake and the shell skiff
travel toward -Z. Keep the ray at the origin for its in-game wing deformation.
"""
import json
from math import cos, sin, pi, tau, exp
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend
from meadow_bakery import Mason
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/coral'
QA = ROOT / 'artifacts/expedition/art/sails'
SHELL, GILT, LAMP = range(3)
CREAM, LILAC, BISQUE, ROSE = 'fff5dd', 'bba8c6', 'f9ccae', 'ee8192'
BRASS, GOLD, FOIL = 'b66726', 'f4a936', 'ffe797'
MINT, JADE, ABYSS = '75efde', '128180', '0d3a51'
SIDES = (-1, 1)


def circle(a):
    return X*cos(a) + Z*sin(a)


def lathe(g, rows, steps, name, mat=SHELL, smooth=False, ripple=0.):
    rings = [[Y*y + circle(tau*i/steps) * r * (1.-ripple*(i%2)) for i in range(steps)]
             for y, r, _ in rows]
    g.piece(rings, lambda j,i,p: rows[j][2], mat, name, smooth)


def orb(g, center, radius, rgb, mat=LAMP, n=8, name='pearl'):
    g.tiers([(center[0],center[1]+radius*y,center[2],radius*r,radius*r)
             for y,r in [(-.96,.28),(-.58,.84),(0,1),(.58,.84),(.96,.28)]],
            n, rgb, mat, name, smooth=True)


def ray():
    g = Mason('Moonwake')
    # An elliptical foil at each station, pinched on the trailing edge.
    # Narrow leading lobes sweep back into the long outer crescents.
    sections = [
        # x, leading Z, trailing Z, beam height, half thickness
        (0,-8.7,10.7,0,2.18), (1,-8.7,10.1,0,2.09), (2.5,-8.65,8.5,0,1.92),
        (3.6,-8.56,7.45,.03,1.69), (4.4,-8.03,6.9,.08,1.47),
        (5.2,-6.86,6.57,.10,1.22), (6.6,-5.64,6.1,.09,.96),
        (8.4,-4.59,5.59,.13,.78), (10.6,-3.86,5.1,.32,.67),
        (13,-3.28,4.77,.73,.56), (15.4,-2.86,4.58,1.36,.47),
        (17.7,-2.5,4.53,2.17,.41), (20,-2.,4.55,3.03,.35),
        (22,-1.44,4.7,3.61,.30), (24,-.67,4.97,3.95,.26),
        (25.5,.28,5.23,4.03,.22), (26.8,1.65,5.54,3.85,.18),
        (27.7,3.05,5.83,3.59,.14), (28.26,4.64,6.08,3.28,.09),
        (28.5,6.18,6.31,3.04,.026)]
    foil = 22

    def skin(station, a):
        x, nose, rear, h, r = station
        chord = (1.-cos(a))*.5
        return V((x,h+r*sin(a)*(1.0+.32*cos(a))-.33*chord**3,nose+(rear-nose)*chord))

    def pigment(j,i,p):
        distance = abs(p.x)/28.5
        a = i*tau/foil
        light = exp(-.08*p.x**2)*max(0,-sin(a))
        if i in (0, foil//2):
            return blend('15265d','3c96d1',distance)
        base = blend('0b1845','15459a',distance**1.6)
        if i < foil//2:
            return blend(base,'284f9f',.46*sin(a)**2)
        return blend(blend(base,'145189',.32), 'e9f9ff', light**1.4)

    signed = [(-x,*row) for x,*row in sections[:0:-1]] + sections
    g.piece([[skin(st,k*tau/foil) for k in range(foil)] for st in signed],
            pigment, SHELL, 'swept wing and breast', True)
    navy, azure, ice = '0d1c4b', '235db1', '34ffff'
    # Bioluminescent markings sit into the skin and follow the same vertex
    # displacement as the fin. The second material is isolated for animation.
    for sign in SIDES:
        def spot(station, index, radius):
            st = sections[station]
            theta = index*tau/foil
            point = skin(st,theta)
            span = skin(sections[station+1],theta) - skin(sections[station-1],theta)
            chord = skin(st,theta+.1)-skin(st,theta-.1)
            normal = chord.cross(span).normalized()
            span.normalize()
            chord = span.cross(normal)
            rings = []
            for y, r in ((-.34,.94),(.19,1.)):
                ring = []
                for i in range(6):
                    a = i*tau/6
                    p = point+radius*(y*normal+r*(span*cos(a)*1.32+chord*sin(a)*.88))
                    ring.append((p.x*sign,p.y,p.z))
                rings.append(ring)
            g.piece(rings,ice,1,'lagoon freckles',True)

        for j in range(5,18):
            spot(j,-3-(j%3),(.27,.31,.43,.22)[j%4]*(.69 if j>=16 else 1.))
            spot(j,4+(j%2),.18+.08*(j%3))
            if j in (7,9,10,12,13,14,15):
                spot(j,-7,.12+.047*(j%4))
            if 9 <= j < 17:
                spot(j,-2,.145+.041*(j%3))
                spot(j,7,.14+.064*(j%3))
        for j,i in ((2,-3),(3,-5),(4,-4),(5,-6),(4,4),(2,3)):
            spot(j,i,.155)
        # Rolled cephalic fins and a glimmer under each raised brow.
        curled = [(sign*x,y,z) for x,y,z in
                  [(3.5,.14,-6.37),(4.09,.07,-7.6),(4.61,.03,-8.9),
                   (4.81,.12,-10.11),(4.59,.46,-11.13),(4.08,1.08,-11.97),
                   (3.48,1.95,-12.38)]]
        g.tube(curled,[1.08,1.06,.79,.54,.38,.23,.035],
               lambda j,i,p: blend(navy,azure,j/9),SHELL,8,'horn',.82)
        orb(g,(sign*4.69,-.45,-8.04),.54,'090e29',SHELL,6,'eye')
        orb(g,(sign*4.94,-.72,-8.38),.235,ice,1,5,'iris')
        for j in range(4):
            p = skin(sections[1],(-4.-.83*j)*tau/foil)
            q = skin(sections[2],(-4.3-.83*j)*tau/foil)
            g.tube([(p.x*sign,p.y-.05,p.z),((p.x+q.x)*.5*sign,q.y-.19,q.z-.25),
                    (q.x*sign,q.y,q.z)],[.048,.116,.025],navy,SHELL,4,'gill')
    g.tube([(0.,.38,7.),(0,.24,9.),(.1,.05,11.),(.59,-.46,14.),(1.2,-1.19,17.8),
            (1.43,-1.7,21.),(.91,-1.8,24.),(-.17,-1.55,27.),(-1.9,-.72,30.)],
           [.99,.75,.50,.36,.27,.205,.14,.083,.024],navy,SHELL,8,'whip tail')
    g.tiers([(0,.35,7.6,.67,2.43),(0,1.65,7.9,.38,1.36),(0,2.66,8.7,.19,.79),
             (0,3.24,9.66,.037,.12)],8,[navy,navy,azure,azure],SHELL,'dorsal',smooth=True)
    return g


def rotunda():
    g = Mason('Tide observatory')
    lathe(g,[(0,8.64,LILAC),(.7,9,BISQUE),(1,9,CREAM),(1.24,8.31,LILAC),
             (1.64,8.19,BISQUE),(1.88,8.49,CREAM),(2.28,8.49,CREAM),
             (2.53,7.98,CREAM)],16,'octagonal plinth')
    lathe(g,[(1.12,8.51,BRASS),(1.35,8.55,GOLD)],16,'wave line',GILT)
    bays = 8
    radius = 6.65
    half = radius*sin(pi/bays)
    for i in range(bays):
        a = tau*i/bays
        with g.at(radius*sin(a),0,radius*cos(a),a):
            lathe(g,[(2.49,1.1,BISQUE),(2.94,1.1,CREAM),(3.31,.66,CREAM),
                     (4.05,.59,LILAC),(8.57,.46,CREAM),(9.32,.74,CREAM),
                     (9.68,1.08,BISQUE),(10.07,1.08,CREAM)],8,'pearl colonnade')
            for y,r in ((3.19,.85),(9.04,.75)):
                lathe(g,[(y,r,BRASS),(y+.22,r,FOIL)],8,'cuff',GILT)
        mid = a+pi/bays
        reach = radius*cos(pi/bays)
        with g.at(reach*sin(mid),0,reach*cos(mid),mid):
            # Arches point toward the finial and open to the lagoon on all sides.
            edge = [(-half,9.61),(-2.06,9.61),(-1.95,10.48),(-1.63,11.11),
                    (-1.06,11.62),(0,12.29)]
            arch = edge+[(-x,y) for x,y in edge[-2::-1]]
            g.relief(arch+[(half+.24,13.17),(-half-.24,13.17)],-.62,.62,CREAM,'arcade')
            g.tube([(x,y,.67) for x,y in arch[1:-1]],.128,GOLD,GILT,4,'ogive')
            g.relief([(-.34,12.74),(0,12.16),(.34,12.74),(0,13.06)],
                     .59,.86,GOLD,'keystone',GILT)
    lathe(g,[(12.93,7.77,BISQUE),(13.25,8.34,CREAM),(13.38,8.61,CREAM),
             (13.78,8.73,BISQUE),(14.26,8.13,CREAM)],24,'cornice')
    lathe(g,[(13.46,8.7,BRASS),(13.69,8.91,GOLD),(13.88,8.84,FOIL),
             (14.04,7.06,GOLD)],24,'gold eaves',GILT)
    lathe(g,[(13.92,6.13,ROSE),(14.63,6.75,BISQUE),(15.9,7.05,CREAM),
             (17.4,6.47,CREAM),(18.64,5.19,'ffdfdf'),(19.52,3.55,CREAM),
             (20.31,1.74,'ffecdb'),(21.03,.68,CREAM)],32,'pearl cupola',
          smooth=True,ripple=.043)
    for i in range(bays):
        a = tau*i/bays
        with g.at(0,0,0,a):
            g.tiers([(0,14.01,6.77,1.83,.55),(0,14.78,7.38,1.51,.69),
                     (0,15.52,7.77,.84,.53),(0,16.51,7.89,.06,.08)],
                    6,[BISQUE,'ffe8da',CREAM,'fff9ee'],SHELL,'lotus petal',smooth=True)
            g.tube([(0,y,z) for y,z in [(15.4,7.03),(17.44,6.51),(18.7,5.23),
                                        (19.59,3.59),(20.38,1.8),(21,.74)]],
                   [.12,.105,.105,.108,.144,.21],FOIL,GILT,4,'dome seam')
    lathe(g,[(20.13,2.24,BRASS),(20.46,2.13,GOLD),(20.63,1.19,FOIL),
             (21,.59,GOLD),(21.44,.62,BRASS),(21.89,1.03,GOLD),
             (22.46,.83,FOIL),(22.91,.26,GOLD),(24,.045,FOIL)],12,'finial',GILT)
    return g


def bridge():
    g = Mason('Pearl causeway')
    for j in range(6):
        center = -100.+40*j
        # Half-width abutments allow adjacent spans to meet flush.
        def pier(width, depth, y):
            lo, hi = max(-100.,center-width), min(100.,center+width)
            return [(x,y,z) for x,z in ((lo,-depth),(hi,-depth),(hi,depth),(lo,depth))]

        g.piece([pier(*row) for row in [(6.8,6.,0),(6.7,6,2.5),(5.2,5.1,3.7),
                                        (4.1,4.7,10.2),(4,5.1,11.6),(4,5.1,13.1)]],
                lambda k,i,p:[LILAC,BISQUE,CREAM,LILAC,BISQUE,CREAM][k],
                SHELL,'flared buttress')
        g.piece([pier(4.97,5.41,11.7),pier(4.99,5.46,12.46)],GOLD,GILT,'impost')
        if 0 < j < 5:
            for side in SIDES:
                g.tiers([(center,10.7,side*4.2,1.39,1.3),(center,26.,side*4.3,1.,.95),
                         (center,30.4,side*4.7,2.28,1.2),(center,34.91,side*4.8,2.44,1.29)],
                        6,[BISQUE,CREAM,BISQUE,CREAM],SHELL,'corbel')
                g.relief([(center,25.47),(center-.93,30.28),(center,33.76),
                          (center+.93,30.28)],5.61*side,6.25*side,GOLD,'pendant',GILT)
    for j in range(5):
        with g.at(40*j-80,0,0):
            def curve(k,r):
                a = pi*k/13
                return (r*cos(a),13+sin(a)*(r+2.))
            outline = [(20,13)] + [curve(k,16.) for k in range(14)]
            g.relief(outline+[(-20,13),(-20,34.8),(20,34.8)],-4.51,4.51,
                     CREAM,'vault')
            for k in range(13):
                outer = 19.44 if k==6 else 18.16
                poly = [curve(k,15.91),curve(k+1,15.91),
                        curve(k+1,outer),curve(k,outer)]
                g.relief(poly,-4.97,4.97,GOLD if k==6 else (BISQUE if k%2 else CREAM),
                         'voussoir',GILT if k==6 else SHELL)
            for side in SIDES:
                g.tube([(*curve(k,18.29),5.01*side) for k in range(14)],
                       .26,GOLD,GILT,4,'arch crown')
    g.block(0,35.08,0,200,1.,10.67,BISQUE,'string course')
    g.block(0,35.79,0,200,.51,11.23,GOLD,'deck inlay',GILT)
    g.block(0,36.49,0,200,1.02,11.74,CREAM,'promenade')
    for side in SIDES:
        z = side*5.18
        g.block(0,39.06,z,200,.48,.64,CREAM,'handrail')
        g.block(0,39.43,z,200,.31,.79,GOLD,'bronze cap',GILT)
        for j in range(41):
            x = (j-20)*4.93
            if j%4 == 0:
                g.roll(x,36.93,z,.86,3.13,CREAM,'rail pier',n=5)
                g.tiers([(x,39.78,z,.64,.64),(x,40.48,z,.83,.83),(x,42.03,z,.09,.09)],
                        5,[BRASS,GOLD,FOIL],GILT,'spire')
            else:
                g.tiers([(x,36.98,z,.61,.61),(x,37.8,z,.33,.33),(x,39.1,z,.49,.49)],
                        3,[BISQUE,'d58c45',FOIL],GILT,'baluster')
    return g


def beacon():
    g = Mason('The Whelk')
    lathe(g,[(0,17.66,LILAC),(.91,18.68,CREAM),(1.78,18.76,BISQUE),
             (2.4,16.63,LILAC),(3.5,16.2,CREAM),(4,16.73,CREAM),(5,16.69,BISQUE),
             (5.67,15,LILAC),(7,13.7,BISQUE),(14.2,12.3,CREAM),
             (15.05,13.87,BISQUE),(16.34,14.94,CREAM),(17.44,13.4,BISQUE)],
          24,'storm plinth')
    for y,r in ((1.61,18.84),(4.73,16.82),(14.98,14.32)):
        lathe(g,[(y,r,BRASS),(y+.31,r+.12,FOIL),(y+.55,r-.2,GOLD)],24,'girdle',GILT)
    for j in range(12):
        a = j*tau/12
        with g.at(12.85*sin(a),0,12.85*cos(a),a):
            shape = [(-1.15,6.35),(-1.15,10.9),(-.81,11.92),(0,12.74),
                     (.81,11.92),(1.15,10.9),(1.15,6.35)]
            g.relief(shape,-1.24,1.11,JADE,'lancet')
            g.tube([(x,y,1.21) for x,y in shape],.30,GOLD,GILT,5,'window reveal')
            g.block(0,9.41,1.24,.15,5.61,.17,FOIL,'mullion',GILT)
            g.tiers([(3.25,5.1,1.6,1.28,1.62),(3.25,7.1,.8,1.07,1.34),
                     (3.25,13.8,.16,.51,.85),(3.25,15.,.45,.91,1.27)],6,
                    [CREAM,BISQUE,LILAC,CREAM],SHELL,'pier')

    # A leaning spindle supports the overlapping whorls. Each rib grows away
    # from the preceding lip, with the richest rose paint in the recesses.
    def axis(t):
        return V((1.9*sin(4.5*t)-.83*t,17+39*t,1.26*sin(3*t)))

    def whorl(t, angle):
        a = t*tau*2.7+.74
        growth = 1.-.68*t
        growth *= 1.-.68*(max(0.,-t,t-.93)/.21)**2
        flare = (1.+.046*sin(a*13+angle*.82))*growth
        bulk = (11.17+5.59*cos(angle)+1.27*sin(angle))*flare
        p = axis(t) + bulk*circle(a) + Y*((10.-.3*t)*sin(angle))
        if p.y < 18:
            p.y = 14.+4.*exp((p.y-18.)/4.)
        if p.y > 51:
            p.y = 57.-6.*exp((51.-p.y)/6.)
        return p

    g.tiers([(*axis(k/12),7.94-.41*k,7.94-.41*k) for k in range(13)],
            20,'ffb0a7',SHELL,'shell spindle',smooth=True)
    slices = 132
    path = [1.32*j/slices-.20 for j in range(slices+1)]
    colors = ['ffa6a2','ffc8b6','ffcdb2','ffd7bb','ffeed6','fff2dc','ffdabe',
              'ee867d','db6073','ad425c','c54f6a','e6727f','f49596','ffa3a5',
              'ffbeb6','efd7e4','fff1e3','ffd9d4']
    g.piece([[whorl(t,i*tau/len(colors)) for i in range(len(colors))] for t in path],
            lambda j,i,p:tone(colors[i],.93+.10*sin(39*tau*path[j]+i*.29)),
            SHELL,'opalescent whorl',True)
    g.tube([whorl(t,.64) for t in path],
           [.42-.22*j/slices for j in range(slices+1)],GOLD,GILT,6,'gilded lip')

    # The outside gallery climbs with the shell, including a tapered ramp at
    # the entrance and a low rail just beyond the outer bead of the deck.
    def walk(t,rise=0.,offset=0.):
        a = t*tau*2.7+.74
        return axis(t)+(19.38-11.72*t+offset)*circle(a)+Y*(rise+.3)

    count = 42
    path = [.435*j/count for j in range(count+1)]
    g.piece([[walk(t,h,r) for h,r in [(0,-6.2),(.06,0),(-.6,.21),(-1.6,-.8),(-1.9,-5.9)]]
             for t in path],
            lambda j,i,p:[BISQUE,CREAM,GOLD,BISQUE,LILAC][i],SHELL,'climbing gallery')
    for y in (.04,1.93):
        g.tube([walk(t,y) for t in path],.18,FOIL,GILT,5,'balcony rail')
    for j,t in enumerate(path):
        g.tube([walk(t),walk(t,2.)],[.18,.13],GOLD,GILT,4,'stanchion')
        if j%6==0:
            orb(g,walk(t,2.33),.53,'fff4d4',LAMP,6)
            g.tube([walk(t,-.8,-.19),walk(t,-3.8,-5.7)],[.63,.45],BRASS,GILT,5,'gallery knee')

    with g.at(*axis(1)):
        lathe(g,[(-4.1,5.79,ROSE),(-2.18,4.81,BISQUE),(-1.02,5.27,CREAM),
                 (.59,7.71,CREAM),(1.27,8.42,BISQUE),(1.92,8.62,CREAM),(2.65,7.81,CREAM)],
              20,'beacon balcony')
        lathe(g,[(1.,8.42,BRASS),(1.44,8.93,FOIL),(1.74,8.8,GOLD)],20,'crown band',GILT)
        lathe(g,[(2.57,5.27,BRASS),(3.38,4.32,GOLD),(4.64,4.77,FOIL)],
              16,'pearl cup',GILT)
        orb(g,(0,8.33,0),4.28,'fff7e7',LAMP,24,'tide light')
        for j in range(8):
            with g.at(0,0,0,tau*j/8):
                g.tiers([(0,2.42,6.52,.91,.99),(0,4.1,6.85,.52,.62),
                         (0,9.88,6.52,.31,.48),(0,12.16,5.8,.58,.71),
                         (0,13.1,4.88,.83,.99)],6,
                        [BRASS,GOLD,FOIL,GOLD,BRASS],GILT,'lamp cage')
                g.tiers([(0,2.59,3.97,1.93,1.),(0,4.41,4.11,1.22,.89),
                         (0,6.22,4.51,.07,.28)],6,[BRASS,FOIL,GOLD],GILT,'cup petal')
                g.tube([(0,11.99,7.73),(0,13.57,6.84),(0,15.03,4.71),
                        (0,16.19,2.06),(0,16.92,.45)],.18,FOIL,GILT,5,'canopy rib')
        lathe(g,[(11.96,7.93,BRASS),(12.35,7.87,FOIL),(12.56,7.15,GOLD)],
              24,'canopy edge',GILT)
        lathe(g,[(12.45,7.52,ABYSS),(13.42,6.93,JADE),(14.95,4.73,'49bbaf'),
                 (16.2,2.07,MINT),(16.84,.9,JADE)],32,'verdigris canopy',smooth=True,ripple=.052)
        lathe(g,[(16.12,2.26,BRASS),(16.68,1.6,GOLD),(16.93,.71,FOIL),
                 (17.7,.96,BRASS),(18.11,.68,FOIL),(20,.051,GOLD)],12,'lantern spear',GILT)
    return g


def skiff():
    g = Mason('Scallop cutter')
    # A shallow emerald hull, both sheer lines sweeping up to the lamps.
    stations = [(-6.5,.08,2.91),(-6.17,.39,2.22),(-5.3,1.05,1.94),(-4,1.63,1.63),
                (-2.1,2.13,1.33),(0,2.34,1.25),(1.8,2.28,1.3),(3.76,1.78,1.63),
                (5.2,1.11,1.93),(6.17,.48,2.18),(6.5,.14,2.66)]
    hull = [(-1,1,JADE),(-.97,.74,'128e83'),(-.79,.28,JADE),(-.45,.02,ABYSS),
            (0,-.09,ABYSS),(.45,.02,ABYSS),(.79,.28,JADE),(.97,.74,'128e83'),
            (1,1,JADE),(.91,1.,'bd6e2f'),(0,.98,'dcb374'),(-.91,1.,'bd6e2f')]
    g.piece([[(r*x,(y+.31)*h-.31,z) for x,h,_ in hull] for z,r,y in stations],
            lambda j,i,p: hull[i][2],SHELL,'lacquered hull')
    for z in (-2.78,2.66):
        g.block(0,1.42,z,3.61,.21,.39,'99522d','thwart')
    for sign in SIDES:
        g.tube([(sign*r,y,z) for z,r,y in stations],.116,GOLD,GILT,6,'gunwale')
        g.tube([(sign*r*.95,y*.68,z) for z,r,y in stations],.061,FOIL,GILT,5,'plimsoll')
        for j in range(4):
            x,y,z = 2.2*sign,.77,j*1.44-2.22
            g.tiers([(x*.97,y-.31,z,.07,.07),(x,y,z,.14,.22),(x*.98,y+.32,z+.22,.06,.07)],
                    5,[BRASS,FOIL,GOLD],GILT,'hull scale')
        x,z = sign*.79,sign*5.67
        g.tube([(x*.81,2.05,z),(x*1.3,2.66,z),(x,3.03,z)],[.16,.12,.18],GOLD,GILT,6,'lantern crook')
        orb(g,(x,3.36,z),.39,'fff3ad',LAMP,8,'pilot light')
        g.tiers([(x,3.61,z,.44,.44),(x,3.77,z,.32,.32),(x,4.06,z,.05,.05)],
                8,[BRASS,GOLD,FOIL],GILT,'lamp cap')
    g.tube([(0,1.11,.51),(.03,7.1,-.45),(.29,12.,-1.)],[.2,.116,.043],
           GOLD,GILT,6,'raked mast')
    for z in (-6.,6.):
        g.tube([(0,2.03,z),(.08,8.19,-.55),(.29,11.83,-1.)],.039,BISQUE,SHELL,4,'rigging')
    # The two sides of a sewn fan billow together. The scallops along the hem
    # and the pleats meet at each gilded spoke without a transparent material.
    spokes = 9

    def fan(t, position, thickness=0.):
        r = pi*(position/spokes-.5)*.79
        seam = cos(position*tau)
        scale = t*(1.-.039*seam*t)
        width = sin(r)*scale*5.99
        high = cos(r)*scale*8.56
        curve = (-1.98*sin(pi*t)-1.47*t + t*(.29*seam+1.45*sin(r)**2))
        return V((.8*width+.6*curve,1.98+high,.58*width-.8*curve-.63))+Z*thickness

    pleats = [CREAM,'ffe3d2','f5b9ae','f89188','f5b9ae','ffe3d2']
    grid = [j/6 for j in range(spokes*6+1)]
    rings = []
    for j in range(9):
        t = .054+.946*j/8
        rings.append([fan(t,k,.045) for k in grid]+[fan(t,k,-.045) for k in grid[::-1]])
    def paint(j,i,p):
        k = min(i,len(rings[0])-i-1)
        return blend(pleats[k%6],CREAM,(.13 if i<len(grid) else .43)*j/8)
    g.piece(rings,paint,SHELL,'folded silk')
    for j in range(spokes+1):
        g.tube([fan(.054+.946*k/8,j) for k in range(9)],.081 if j in (0,spokes) else .06,
               FOIL,GILT,5,'sail rib')
    g.tube([fan(1,k) for k in grid],.104,GOLD,GILT,5,'hem')
    orb(g,(0,2.06,-.52),.58,'fff3c8',LAMP,8,'sail clasp')
    g.tube([(0,1.26,.48),(0,1.97,-.52)],[.29,.21],BRASS,GILT,8,'boom')
    g.piece([[(x-.036,y,z),(x+.036,y,z),(x+.036,y-h,z),(x-.036,y-h,z)]
             for x,y,z,h in [(.26,11.85,-1.,.87),(.64,11.92,.07,.95),(.77,11.73,.99,.71),
                             (.52,11.54,1.77,.43),(.21,11.66,2.49,.038)]],
            ROSE,SHELL,'swallow pennon')
    return g


def export(make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    key = make.__name__
    g = make()
    if make is ray:
        mats = [material('Midnight velvet',.62),
                material('Lagoon freckles',.34,0,(.008,.39,.42))]
    else:
        mats = [material('Mother of pearl',.65),material('Leaf gold',.36,.34)]
        if make in (beacon,skiff):
            mats.append(material('Pearl lamp',.29,0,(.41,.26,.16)))
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()
    path = OUT / (key+'.glb')
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(key+'.blend'))) == {'FINISHED'}
    xyz = [(x,z,-y) for x,y,z in obj.bound_box]
    stats = {'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
             'draws':len(mats),'parts':dict(g.parts),'min':list(map(min,zip(*xyz))),
             'max':list(map(max,zip(*xyz)))}
    print(key,stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    return stats


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    report = [export(make) for make in (ray,rotunda,bridge,beacon,skiff)]
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
