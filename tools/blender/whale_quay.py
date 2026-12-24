"""Sun court of the homecoming race.

Original ceremonial landing under the belly of the sky whale. Godot metres.
Place on the unrotated twentieth isle, Y=0 on the turf. A rider approaches
from +X and banks over the inlaid flight compass toward -Z.
Run tools/world_tour_blender.ps1 -Model whale_quay.
"""
import json
from math import sin, cos, cosh, tau, pi, hypot
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, material, tone
from whale_gate import (Dawn, LIME, BRASS, ENAMEL, MARBLE, LIGHT, SILK,
                        INK, DEEP, LAPIS, SEA, TIDE, LAKE, TEAL, JADE, FOAM,
                        SAND, BLUSH, SHELL, IVORY, BARK, BRONZE, COPPER, AMBER,
                        GOLD, SUN, FLARE, STAR, OCHRE, FIRE, RED)
from tour_paint import painted_glb

ART = ROOT / 'godot/art/whale'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/whale_quay'
SIDES = (-1,1)
VINE, MOSS, GRASS = '19533f','479239','9acc43'
RUBY, CHERRY, ORANGE, PEACH = 'b41f39','ea422a','ff861a','ffbe54'
APRICOT, CHAMPAGNE, ROSE = 'ffa23e','fff3cb','fd8370'


def arc(a,r,h):
    return V((cos(a)*r,h,.889*r*sin(a)))


def pavement(g):
    # Individual concentric keystones expose real joints on the oblique pass.
    profile = [(-1.31,54.,SAND),(.32,54.,IVORY),(.42,52.45,BLUSH),
               (.95,52.29,SHELL),(1.,50.1,GOLD),(1.51,50.1,IVORY),
               (1.64,48.11,PEACH),(2.11,47.92,SHELL),(2.21,44.61,BLUSH)]
    g.tiers([(0.,y,0.,r,.889*r) for y,r,c in profile],80,
            [c for y,r,c in profile],LIME,'travertine terrace')
    for k,(lo,hi,n) in enumerate(((28.,34.,40),(34.,41.,48),(41.,47.81,54))):
        for j in range(n):
            a = (j+k*.51)*tau/n
            g.piece([[arc(a+t*tau/n,r,y) for r,y in
                      ((lo+.069,1.94),(hi-.061,1.94),(hi-.08,2.31),(lo+.1,2.31))]
                     for t in (.007,.5,.993)],
                    (IVORY,CHAMPAGNE,BLUSH,SHELL,SHELL)[(j+3*k)%5],MARBLE,'paving')
    for r,h,w,c,m in ((52.55,.49,.24,GOLD,BRASS),(50.01,1.,.28,TEAL,ENAMEL),
                      (47.6,2.34,.32,AMBER,BRASS),(41.,2.34,.21,LAKE,ENAMEL)):
        g.tube([arc(i*tau/72,r,h) for i in range(73)],w,c,m,5,'paving inlay')
    # Raised pedestal. The angled lip catches the sun along the descent.
    raised = [(2.12,29.71,SEA),(2.91,29.66,JADE),(3.13,28.64,GOLD),
              (3.44,28.64,CHAMPAGNE),(3.58,27.5,TEAL),(3.91,27.4,IVORY),
              (4.,26.84,GOLD),(4.08,25.7,LAPIS)]
    g.tiers([(0.,y,0.,r,.889*r) for y,r,c in raised],72,
            [c for y,r,c in raised],MARBLE,'flight compass')
    g.tube([(0.,4.02,0.),(0.,4.17,0.)],21.69,TIDE,ENAMEL,72,'lapis field')
    for r,h,w,c,m in ((27.4,3.92,.22,GOLD,BRASS),(25.11,4.21,.33,TEAL,ENAMEL),
                      (22.45,4.24,.22,SUN,BRASS),(12.26,4.42,.19,FLARE,LIGHT)):
        g.tube([arc(i*tau/68,r,h) for i in range(69)],w,c,m,6,'compass ring')
    for j in range(32):
        a = j*tau/32.
        # An alternating field of shell and brass sunbeams in the enamel.
        points = [arc(a-.091,9.8,4.22),arc(a-.042,14.7,4.29),
                  arc(a,22.2 if j%2==0 else 18.34,4.39),
                  arc(a+.055,14.7,4.33),arc(a+.091,9.8,4.22),arc(a,6.84,4.25)]
        g.piece([points,[p+Y*.29 for p in points]],SUN if j%2 else IVORY,
                BRASS if j%2 else MARBLE,'ray')
        g.disk(arc(a,23.77,4.27),Y,.63,.63,.23,
               CHERRY if j%2 else FOAM,ENAMEL if j%2 else LIGHT,'tessera',6)
    for j in range(12):
        a = tau*j/12.
        p = [arc(a+t,r,4.71) for t,r in
             ((0.,13.9),(.131,8.46),(0.,3.81),(-.131,8.46))]
        g.piece([p,[q+Y*.22 for q in p]],CHERRY if j%2 else PEACH,SILK,'corolla')
    g.tube([(0.,4.06,0.),(0.,4.91,0.)],6.7,GOLD,BRASS,32,'podium')
    g.tube([(0.,4.78,0.),(0.,5.1,0.)],6.21,IVORY,MARBLE,32,'podium cap')


def stairs(g):
    # The carpet travels up four steps and continues on the upper landing.
    for x1,x2,h in ((53.,55.47,.52),(50.,53.,1.14),(47.,50.,1.83),
                    (29.7,47.,2.49),(28.,29.7,3.13),(26.1,28.,3.77),
                    (24.,26.1,4.33)):
        width = 15.66 if x2>29.7 else 12.41
        u = (x1+x2)/2.
        g.box(u,h*.5-.32,0.,x2-x1,h+.64,width,IVORY,MARBLE,'landing stair')
        g.box(u,h+.16,0.,x2-x1,.32,width*.73,RUBY,SILK,'carpet')
        g.box(u,h+.27,0.,x2-x1,.21,width*.63,CHERRY,SILK,'velvet')
        for face in SIDES:
            g.box(u,h+.39,width*.338*face,x2-x1,.14,.27,SUN,BRASS,'carpet braid')
            g.box(x2,h-.12,width*.392*face,.13,.15,width*.19,GOLD,BRASS)
    for x in (32.,36.,40.,44.):
        for face in SIDES:
            g.bar((x,2.95,face*3.47),(x-1.52,2.95,0.),.29,.31,PEACH,BRASS)
            g.disk((x,2.89,face*4.13),Y,.47,.47,.22,GOLD,BRASS,'tassel',6)
    for s in SIDES:
        g.box(39.8,2.78,s*8.3,22.,1.07,1.22,TEAL,ENAMEL)
        for i in range(9):
            x = 30.+i*2.41
            g.turned(x,s*8.3,[(2.81,.41,SAND),(3.48,.62,IVORY),
                              (4.68,.33,IVORY),(5.1,.45,GOLD)],7,MARBLE,'baluster')
        g.box(39.8,5.21,s*8.31,21.1,.44,.73,GOLD,BRASS,'rail')
        for x in (28.98,50.45):
            g.octagonal(x,s*8.29,[(1.31,1.12,1.12,SEA),(2.92,1.11,1.11,SHELL),
                         (5.61,.95,.95,IVORY),(5.99,1.07,1.07,GOLD)],MARBLE)
            g.disk((x,6.,s*8.29),Y,.88,.88,1.17,FLARE,LIGHT,'post light',8)


def emblem(g,p,scale,back=False):
    # Build an upright laurel. Rotate the carving toward the approach.
    x,y,z = p
    def transform(q):
        u,h,d = q
        return V((x+d*scale,y+h*scale,z+u*scale*(-1 if back else 1)))
    g.place = transform
    for sign in SIDES:
        ring = [V((sign*4.68*sin(i*2.84/14.),-4.18*cos(i*2.84/14.),0.))
                for i in range(15)]
        g.tube(ring,.26,GOLD,BRASS,6,'victory wreath')
        for i in range(2,14):
            n = (ring[i]-ring[i-1]).normalized()
            q = n.cross(Z)
            for k in SIDES:
                a = ring[i]-.41*n
                b = ring[i]+n*1.36+k*q*1.14
                c = SUN if i%3 else MOSS
                g.leaf(a,b,.42,.24,c,BRASS if i%3 else ENAMEL,'laurel',k*.27)
        for i in range(1,12,3):
            g.disk(ring[i]+Z*.25,Z,.39,.39,.36,CHERRY,ENAMEL,'berry',6)
        g.leaf((0.,-4.,0.),(sign*3.33,-5.91,.51),.73,.26,
               CHERRY,SILK,'ribbon',.48*sign)
    g.disk((0.,-4.,.32),Z,.92,.92,.58,GOLD,BRASS,'ribbon clasp',8)
    g.place = V


def victory_cup(g):
    # A flared gilded bowl with a real inner wall and enamel godet foot.
    g.turned(0.,0.,[(5.,4.41,TIDE),(5.28,4.38,TEAL),(5.53,4.22,SUN),
                     (5.76,3.47,SAND),(5.98,3.02,IVORY),(6.28,2.43,GOLD),
                     (6.67,2.11,TEAL),(7.11,1.23,DEEP),(7.76,.98,SEA),
                     (8.21,1.38,JADE),(8.68,1.51,GOLD),(9.18,2.61,AMBER),
                     (10.15,3.41,GOLD),(11.81,3.85,AMBER),(12.26,4.02,COPPER),
                     (12.52,4.21,GOLD),(12.86,4.28,FLARE),(12.98,3.91,SUN),
                     (12.41,3.68,COPPER),(10.06,2.93,BRONZE),(9.09,.71,BARK)],
             36,BRASS,'champions cup')
    for j in range(18):
        a = j*tau/18.
        n = X*cos(a)+Z*sin(a)
        g.tube([p*n+h*Y for p,h in ((1.63,8.64),(2.43,9.11),(3.63,10.69),
                                     (3.97,12.23))],[.08,.27,.23,.16],SUN,BRASS,6,'flute')
        g.disk(n*4.09+Y*12.49,n,.19,.18,.17,TEAL,ENAMEL,'cabochon',6)
    for s in SIDES:
        hand = bez((0.,12.26,s*4.),(0.,14.21,s*8.41),
                   (0.,8.78,s*8.56),(0.,8.52,s*2.36),16)
        g.tube(hand,[.48-.21*sin(i*pi/16.) for i in range(17)],GOLD,BRASS,8,'handle')
        for j in range(3):
            a = hand[5+2*j]
            b = V((.06,14.63-j*1.33,(11.46-j*1.48)*s))
            path = bez(a,a+Z*1.67*s,b-Y*.6,b,6)
            widths = [.2,.67,.82,.77,.58,.29,.047]
            g.tube(path,widths,IVORY,MARBLE,6,'wing grip',wide=.58)
        g.tube([Y*11.7+X*.26+Z*.88*s,Y*15.18+Z*.77*s],
               [.27,.15],GOLD,BRASS,6,'crown wire')
    g.disk((0.,14.6,0.),X,1.87,1.87,1.16,LAKE,ENAMEL,'rising tide',12)
    for j in range(8):
        a = tau*j/8.
        n = Y*cos(a)+Z*sin(a)
        g.tube([Y*14.6+X*1.11+n*.28,Y*14.6+X*1.11+n*1.33],
               [.26,.041],SUN,BRASS,4,'star of victory')
    g.disk((1.17,14.64,0.),X,.51,.51,.24,FOAM,LIGHT,'star',8)


def candle(g,p,r):
    x,y,z = p
    g.turned(x,z,[(y+h*r,w*r,c) for h,w,c in
             ((0.,1.47,TEAL),(.18,1.56,SUN),(.46,1.44,IVORY),(.94,.91,SAND),
              (1.61,.74,IVORY),(2.73,.54,SHELL),(3.18,.68,TEAL),
              (3.64,1.02,SEA),(3.83,1.39,AMBER),(4.16,1.51,GOLD))],
             10,MARBLE,'lamp pedestal')
    g.turned(x,z,[(y+h*r,w*r,c) for h,w,c in
             ((4.,.78,CHERRY),(4.79,1.21,PEACH),(5.63,.92,FLARE),
              (6.27,.31,IVORY),(6.73,.28,PEACH))],9,LIGHT,'lantern')
    for j in range(6):
        a = j*pi/3.
        n = X*cos(a)+Z*sin(a)
        g.tube([p+r*(n*w+Y*h) for w,h in
               ((1.42,4.),(1.38,4.92),(.91,5.99),(.18,6.62))],
               .095*r,GOLD,BRASS,5,'lamp cage')
    g.disk((x,y+6.53*r,z),Y,.49*r,.49*r,.71*r,GOLD,BRASS,'lamp finial',7)


def garden(g):
    # The rear is low where the whale passes. Flower pots follow the arc
    # of the landing with upright wreaths at the edge of the two canopies.
    for z in SIDES:
        for x in (-27.,31.):
            c = V((x,2.11,z*23.24))
            g.octagonal(c.x,c.z,[(2.,3.49,4.21,SAND),(3.,3.77,4.41,IVORY),
                       (3.64,3.33,4.02,TEAL),(4.,2.91,3.99,SUN)],MARBLE)
            g.box(x,4.6,c.z,3.41,1.42,5.14,IVORY,MARBLE)
            g.box(x,5.86,c.z,2.29,2.,3.88,TEAL,ENAMEL)
            emblem(g,c+Y*(8.72 if x>0 else 7.32),1.08 if x>0 else .84,x<0.)
        for x in (-35.,25.,42.):
            candle(g,V((x,2.2,z*(14.61 if x!=25. else 11.44))),1.14 if x==42. else .82)
    for i in range(9):
        a = pi-.69+i*.1725
        p = arc(a,44.7,2.1)
        r = 2.11 if i%2 else 2.79
        g.turned(p.x,p.z,[(2.12,r*.71,SHELL),(2.44,r*.91,BLUSH),
                 (3.6,r*.99,IVORY),(4.04,r*1.03,SUN),(4.26,r*.78,TEAL)],
                 10,MARBLE,'orange grove')
        for j in range(7):
            a = j*tau/7.
            n = X*cos(a)+Z*sin(a)
            q = p+Y*(3.24+.54*sin(j*1.5))+n*r*.66
            g.tube([p+Y*2.,q,q+n*1.32+Y*.18],
                   [.25,.94,.14],GRASS if j%2 else MOSS,ENAMEL,5,'leaves')
            g.disk(q+Y*.44,Y,.72,.72,.84,ORANGE if j%3 else CHERRY,
                   SILK,'citrus',7)


def catenary(t):
    return (cosh(1.34*t)-1.)/(cosh(1.34)-1.)


def canopy(g,s):
    # The high paired sails drape between four anchors each. One ridge
    # falls gently toward the stands. The other rises above the cup.
    u0 = 3.
    def cloth(t,v):
        x = u0+t*18.
        z = s*(33.8+v*7.11)
        ridge = ((2.8 if s>0 else 3.97)*(1.-abs(v)**1.23)*(1.-t*t))
        droop = 2.7*(1.-catenary(t))+.63*(1.-catenary(v))
        corner = (.61 if s<0 else -.61)*t*v
        h = 14.96+corner-droop+ridge+.14*sin(15.*t+.71*v)*(.4+abs(v))
        return V((x,h,z))

    for t in SIDES:
        for v in SIDES:
            p = cloth(t,v)
            x,z = p.x,p.z
            g.turned(x,z,[(1.96,1.07,SEA),(2.51,1.21,TEAL),(3.49,.94,IVORY),
                          (4.87,.73,JADE),(5.1,.54,SUN),(5.41,.38,BRONZE),
                          (14.57,.36,BRONZE),(15.53,.67,GOLD),(15.91,.76,FLARE),
                          (16.49,.41,SUN),(16.78,.42,TEAL)],10,BRASS,'sail stanchion')
            g.disk((x,16.69,z),Y,.63,.63,.89,PEACH,BRASS,'pole finial',8)
            g.tube([(x,15.45,z),(x+t*3.81,2.22,z+s*v*1.16)],.11,IVORY,MARBLE,5,'guy')
            g.tube([(x+t*3.81,2.,z+s*v*1.16),(x+t*3.81,3.09,z+s*v*1.16)],
                   .38,AMBER,BRASS,6,'bollard')
            # Small wind flags, all streaming the same way.
            ribs = []
            for i in range(8):
                w = i/7.
                p = V((x+.46+4.81*w,16.64-.61*w,z+.54*sin(w*tau+s)))
                ribs.append([p+Y*((1.-w*.87)*q)+Z*d for q,d in
                             ((.03,-.08),(-1.62,-.08),(-1.62,.08),(.03,.08))])
            g.piece(ribs,CHERRY if v==s else GOLD,SILK,'pennon')
    colors = ((CHERRY,ORANGE,IVORY,CHERRY,PEACH,IVORY) if s>0 else
              (TEAL,FOAM,IVORY,JADE,CHAMPAGNE,LAKE))
    for i in range(12):
        left = i/6.-1.
        rows = []
        for k in range(6):
            t = left+k/30.
            top = [cloth(t,j*.2) for j in range(-5,6)]
            rows.append(top+[p-Y*.131 for p in reversed(top)])
        g.piece(rows,lambda j,k,p: tone(colors[i%6],
                (.91+.11*sin(pi*j/5.))*(1. if k<11 else .71)),
                SILK if colors[i%6] not in (JADE,FOAM,TEAL,LAKE) else ENAMEL,
                'awning panel',True)
        g.tube([cloth(left,j/5.)+Y*.07 for j in range(-5,6)],
               .117,SUN,BRASS,5,'awning braid')
        for v in SIDES:
            u = left+1./12.
            hem = []
            for j in range(7):
                f = j/6.
                q = cloth(left+f/6.,v)
                h = .41+1.01*sin(pi*f)
                hem.append([q+Y*y+Z*d for y,d in
                            ((0.,-.071),(-h,-.071),(-h,.071),(0.,.071))])
            g.piece(hem,colors[(i+2)%6],SILK,'scallop')
            g.tube([row[2] for row in hem],.093,GOLD,BRASS,4,'piping')
            tip = cloth(u,v)-Y*1.42
            g.tube([tip,tip-Y*.61],[.12,.22],CHERRY,SILK,5,'tassel')
    for v in (-1.,0.,1.):
        g.tube([cloth(k/24.,v) for k in range(-24,25)],
               .19,AMBER,BRASS,6,'ridge cable')
    for t in SIDES:
        g.tube([cloth(t,k/8.) for k in range(-8,9)],.21,SUN,BRASS,5,'gilt rafter')
    # Gilded sun and a pair of wings quilted into the centre of each sail.
    for j in range(12):
        a = tau*j/12
        rows = []
        for u,w in ((.21,.12),(.44,.17),(.73,.11),(1.,.008)):
            p = [cloth(.257*u*cos(a+k*w),.657*u*sin(a+k*w))+Y*.19 for k in SIDES]
            rows.append(p+[q-Y*.12 for q in reversed(p)])
        g.piece(rows,GOLD,BRASS,'sun stitch')


def feast(g,s):
    # An uninterrupted tabletop below each canopy. Chamfered bench edges,
    # individual placemats and fruit dishes make an inviting landing.
    z = s*33.81
    for q in (-12.,0.,12.,19.):
        g.box(q,3.37,z,1.67,2.77,4.54,SEA,ENAMEL)
        g.box(q,4.53,z,2.71,.56,6.11,SUN,BRASS)
    g.box(3.,4.67,z,33.13,.41,6.62,AMBER,BRASS,'feast')
    g.box(3.,4.94,z,33.64,.27,6.91,IVORY,MARBLE)
    g.box(3.,5.14,z,33.76,.19,2.17,CHERRY if s>0 else TEAL,SILK,'table strip')
    for q in SIDES:
        g.box(3.,3.71,z+4.59*q,32.11,.41,1.41,COPPER,BRASS,'banquet bench')
        g.box(3.,3.96,z+4.59*q,32.21,.21,1.41,
              PEACH if s>0 else TEAL,SILK,'cushion')
        for x in (-11.,-2.,7.,16.):
            g.box(x,2.98,z+4.59*q,1.31,1.42,1.,SHELL,MARBLE)
        for x in (-10.,-6.,-2.,2.,6.,10.,14.,18.):
            g.box(x,5.13,z+2.27*q,2.7,.094,1.98,
                  FOAM if q*s<0 else PEACH,ENAMEL,'placemat')
            g.tube([(x,5.17,z+2.31*q),(x,5.34,z+2.31*q)],
                   [.69,.89],GOLD,BRASS,8,'setting')
            g.disk((x,5.39,z+2.31*q),Y,.71,.71,.11,CHAMPAGNE,MARBLE,'platter',8)
            g.turned(x+1.18,z+2.13*q,[(5.16,.29,BRONZE),(5.27,.11,GOLD),
                     (5.55,.11,BRONZE),(5.69,.29,GOLD),(5.94,.34,AMBER)],
                     6,BRASS,'goblet')
    for j in range(6):
        x = -10.+j*5.31
        g.turned(x,z,[(5.17,.58,GOLD),(5.47,.41,BRONZE),
                       (5.76,.66,GOLD),(6.14,1.24,SUN)],8,BRASS,'offering')
        for k in range(5):
            a = k*tau/5.
            g.disk((x+.67*cos(a),6.32,z+.67*sin(a)),Y,.42,.42,.54,
                   ORANGE if (j+k)%3 else CHERRY,SILK,'orange',6)
        g.disk((x,6.71,z),Y,.61,.63,.68,SUN if j%2 else PEACH,SILK,'pear',6)


def festoons(g):
    for side in SIDES:
        # Catenary deformations are evaluated along the two actual chords,
        # one descending toward the landing rail and one turning toward home.
        a = V((21.,15.,side*40.91))
        b = V((39.,11.44,side*25.))
        c = V((51.,8.23,side*11.))
        for p in (b,c):
            g.turned(p.x,p.z,[(1.3,1.11,IVORY),(2.41,1.42,SUN),(3.62,1.34,CHERRY),
                        (4.02,.71,SHELL),(p.y-.72,.32,GOLD),(p.y,.52,SUN)],
                     9,BRASS,'signal mast')
            g.disk(p,Y,.76,.74,.97,FLARE,LIGHT,'masthead',8)
        for start,end,n in ((a,b,8),(b,c,6)):
            def sag(t):
                return start.lerp(end,t)-Y*(1.-catenary(t*2.-1.))*2.68
            g.tube([sag(i/20.) for i in range(21)],.141,AMBER,BRASS,5,'festoon')
            for i in range(n):
                left = sag((i+.03)/n)
                right = sag((i+.97)/n)
                drop = left.lerp(right,.5)+V((.23,-2.42 if i%2 else -3.21,side*.61))
                g.piece([[left+X*off,right+X*off,drop+X*off] for off in (-.08,.08)],
                        [CHERRY,IVORY,TEAL,FIRE][i%4],SILK,'flag')
                g.tube([left,drop,right],.069,PEACH,BRASS,4,'pennant edge')
                g.disk(drop,Y,.28,.28,.32,STAR,LIGHT,'lamp drop',6)
        # The outer balcony is sculpted into a low, tapering fan. It gives
        # the sunlit face a strong profile without rising into the whale.
        for j in range(7):
            tip = V((-.61+5.91*j,8.27+3.27*sin(j*pi/6.),side*(46.-.18*j*j)))
            root = tip*.87-Y*4.06
            root.y = 2.22
            rib = bez(root,root+Y*2.33,tip-Y*2.43-X*2.74,tip,7)
            g.tube(rib,[.71,.97,1.31,1.23,1.02,.73,.52,.06],
                   IVORY if j%2 else TEAL,MARBLE if j%2 else ENAMEL,6,'flying wing')
            g.tube([q+X*.61 for q in rib],.13,GOLD,BRASS,4,'sun spur')


def sculpt(g):
    total = 0
    sections = {}
    for name,make in [('dais',pavement),('landing',stairs),('cup',victory_cup),
                      ('garden',garden),('festoons',festoons)]:
        make(g)
        now = sum(len(f)-2 for f in g.faces)
        sections[name] = now-total
        total = now
    for side in SIDES:
        canopy(g,side)
        feast(g,side)
        now = sum(len(f)-2 for f in g.faces)
        sections['coral' if side>0 else 'jade'] = now-total
        total = now
    return sections


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Dawn('Festival of the returning tide')
    sections = sculpt(g)
    count = sum(sections.values())
    edge = max(hypot(x/76.,z/68.) for x,z,_ in g.vertices)
    left = max(y for x,z,y in g.vertices if x<=-34.)
    print('Quay',count,'elliptical radius',edge,'port side height',left,flush=True)
    assert count<=85000 and edge<=.77,(count,edge)
    mats = [material('Travertine',.78),material('Gold and copper',.31,.42,(.062,.023,.002)),
            material('Turquoise',.31,.04,(.002,.026,.022)),
            material('Champagne marble',.51,.041,(.024,.019,.009)),
            material('Crystal lamps',.28,.03,(.38,.67,.52)),
            material('Coral brocade',.63,0.,(.104,.018,.001))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    obj['island_semi_axes'] = [76.,68.]
    obj['normalised_radius'] = edge
    path = ART/'quay.glb'
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(length))
    draws = doc['meshes'][0]['primitives']
    acc = doc['accessors']
    assert len(draws)==len(mats)
    assert sum(acc[d['indices']]['count'] for d in draws)==count*3
    pts = [acc[d['attributes']['POSITION']] for d in draws]
    lo = [min(p['min'][i] for p in pts) for i in range(3)]
    hi = [max(p['max'][i] for p in pts) for i in range(3)]
    assert hi[1]<=18. and lo[1]>=-1.4,(lo,hi)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_quay.blend'))=={'FINISHED'}
    report = dict(file=path.name,bytes=size,min=lo,max=hi,normalised_radius=edge,
                  left_height=left,draws=len(draws),triangles=count,parts=dict(g.parts),
                  sections=sections)
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS quay',count,lo,hi,'elliptical radius',edge,flush=True)


if __name__ == '__main__':
    main()
