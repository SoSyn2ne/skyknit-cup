"""The Pearl Exchange, one seafront landmark for the Pearl Coast.

Run python -B tools/world_tour_blender.py coral_market in the project root.
Local Godot metres, sea level Y=0, docks extend towards the dragon on +Z.
"""
import json
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend
from meadow_bakery import Mason
from tour_paint import painted_glb
from coral_sails import (SHELL, GILT, LAMP, CREAM, LILAC, BISQUE, BRASS, GOLD, FOIL,
                         SIDES, circle, lathe, orb)

OUT = ROOT / 'godot/art/coral/market.glb'
QA = ROOT / 'artifacts/expedition/art/market'
DARK, INK, TEAL, REEF = '08223a','073757','007c80','24d1bc'
RED, ROSE, SALMON, LIGHT = 'b82846','ed394f','ff8a6a','fff2af'
CEDAR, TAR, OAK, HONEY = '925238','492b32','b96c38','dc9c56'


def shore(g):
    # Slightly curved wharf, with cut stone breakwaters. Leave water under
    # the projecting fingers so the boats still read as tied up alongside.
    coast = [(-91,-21,12),(-85,-32,16),(-62,-37,16),(-46,-37,11),
             (-28,-37,9),(-22,-37,12),(9,-37,12),(19,-37,6),
             (40,-37,7),(58,-36,11),(75,-31,13),(90,-24,7),(91,-16,2)]
    def face(x,rear,front):
        return [(x,y,z) for y,z in [(-3,rear),(-3,front+1.),(.68,front+.08),
                (1.3,front-.41),(3.94,front-.54),(4.19,front+.31),(5.08,front+.31),
                (5.08,rear)]]
    g.piece([face(*p) for p in coast],lambda j,i,p:
            [INK,INK,'487787',LILAC,'ddaa94',BISQUE,CREAM,CREAM][i],SHELL,'seawall')
    for x,z,width,length,yaw in [(-68,9.2,20,25.9,-.14),(-34,5.6,12.5,17.2,.18),
                                (-5,9.,22,18.4,.03),(34,4.,15,32.2,-.095),
                                (66,9.,24,16.5,.15)]:
        with g.at(x,0,z,yaw):
            steps = round(length/2.4)
            for side in SIDES:
                g.block(side*width*.43,3.88,length*.5,1.38,1.48,length+.8,TAR,'jetty brace')
            for j in range(steps):
                g.block(0,4.74,(j+.5)*length/steps,width+.23*cos(2.1*j),.74,
                        length/steps-.08,[OAK,CEDAR,'ac5d33','ce8048'][j%4],'board')
            for k in (0.,.48,1.):
                for side in SIDES:
                    xx,zz = (width/2-.29)*side,1.27+k*(length-2.33)
                    g.roll(xx,-1.84,zz,.87,8.79,TAR,'mooring',n=6)
                    g.roll(xx,5.94,zz,.99,.51,HONEY,'hawser',n=6)
                    if k==1.:
                        g.roll(xx,6.69,zz,.96,.39,GOLD,'bollard cap',GILT,6)
    for x,z,r in [(-86,10,3.31),(-52,11.45,2.9),(-26,7.95,3.4),
                  (15,7.1,3.71),(48,7.1,3.28),(82,8.3,3.88)]:
        with g.at(x,0,z):
            lathe(g,[(-2,r,INK),(1.5,r*.92,LILAC),(3.52,r*.82,BISQUE),
                     (4.22,r*1.12,CREAM),(5.28,r*1.12,CREAM)],8,'quay cap')
            lathe(g,[(3.78,r*1.1,BRASS),(4.19,r*1.15,FOIL)],8,'quay braid',GILT)
    for a,b in zip(coast,coast[1:]):
        if b[0]-a[0]<10:
            continue
        for i in range(5):
            t = (i+.5)/5
            x,z = a[0]*(1-t)+b[0]*t,a[2]*(1-t)+b[2]*t
            g.block(x,2.39,z-.21,(b[0]-a[0])*.19,2.89,.58,
                    (BISQUE,'deae9c','edbda6')[i%3],'seawall block')


def pennant(g,x,y,z,size,paint):
    # Two swallowtails flutter in the same westerly wind.
    for side in SIDES:
        offsets = [(0,0,0,1.3),(3.8,.64,1.1,1.31),(7.8,.26,1.28,1.06),
                   (10.5,-.84,.25,.68),(14.,-.91,-.41,.09)]
        rings = []
        for i,(u,h,w,d) in enumerate(offsets):
            center = h + side*(1.19+.06*i*i)
            rings.append([(x+u*size,y+(center+dy*d)*size,z+(w+dz*.16)*size)
                          for dy,dz in ((1,1),(-1,1),(-1,-1),(1,-1))])
        g.piece(rings,lambda j,i,p:blend(paint,FOIL,.72 if j==0 else .04),SHELL,'forked pennant')


def port(g,width,high,shops):
    """Bow the fishmongers' street toward the piers, including tile courses."""
    def bow(x):
        return 3.48*(2*x/width)**2
    def crown(x):
        return high+3.21*(2*x/width)**4
    sections = [width*(k/12-.5) for k in range(13)]
    g.piece([[(x,y,bow(x)+z) for y,z in [(5,-17),(5,.65),(6.34,.81),(7.32,0),
              (high-.9,0),(high,-1),(high,-17)]] for x in sections],
            lambda j,i,p:[LILAC,LILAC,CREAM,BISQUE,CREAM,BISQUE,LILAC][i],SHELL,'curved shopfront')
    for rel_y,depth,thick,paint in [(14.43,1.29,1.38,BISQUE),(15.56,1.74,.55,GOLD),
                                   (high-.7,1.24,1.19,CREAM)]:
        g.piece([[(x,rel_y+j*thick,bow(x)+z) for j,z in [(0,-1),(0,depth),(1,depth),(1,-1)]]
                 for x in sections],paint,GILT if paint==GOLD else SHELL,'plaster moulding')
    bay = width/shops
    for j in range(shops):
        x = -width/2+(j+.5)*bay
        with g.at(x,0,bow(x),-27.84*x/width**2):
            h = high-17.
            opening = [(-2.45,6.88),(-2.45,11.12),(-1.86,12.97),(0,14.52),
                       (1.86,12.97),(2.45,11.12),(2.45,6.88)]
            g.relief(opening,-.21,.58,DARK,'open shop')
            g.tube([(u,v,.62) for u,v in opening],.31,FOIL,GILT,4,'stone reveal')
            g.block(0,8.05,1.1,5.71,2.08,2.3,CEDAR,'counter')
            g.block(0,9.25,1.08,5.95,.51,2.96,OAK,'counter top')
            for side in SIDES:
                xw = 1.49*side
                g.relief([(xw-1,16.54),(xw-1,16+h*.76),(xw,16.18+h*.94),
                          (xw+1,16+h*.76),(xw+1,16.54)],-.31,.52,INK,'shutter')
                g.block(xw,16.43+h*.36,.59,.15,h*.68,.19,GOLD,'mullion',GILT)
            # Alternating scalloped fabric awnings hang off the front beam.
            for k in range(4):
                left = (k/4-.5)*bay
                color = (TEAL if j%2 else ROSE) if k%2 else CREAM
                g.piece([[(u,14.82,.52),(u,13.34,3.69),(u,12.68-v,3.71),
                          (u,12.64-v,3.53),(u,13.17,3.5),(u,14.59,.52)]
                         for u,v in ((left,0),(left+bay/8,.48),(left+bay/4,0))],
                        color,SHELL,'striped awning')
    # Lap the courses like overlapping blue-green scales. The longitudinal
    # edges sweep up at both ends to meet the roof horns.
    for k in range(5):
        a = k/5
        b = (k+1)/5
        def course(t):
            return (3.9-13.5*t,9.18*t**1.36-.2)
        za,ya = course(a)
        zb,yb = course(b)
        g.piece([[(x*1.1,crown(x)+v,bow(x)+z)
                  for z,v in [(za+.41,ya-.57),(za+.49,ya),(zb,yb),(zb-.3,yb-.88)]]
                 for x in sections],
                lambda j,i,p: [INK,REEF,TEAL,INK][i] if j%2 else [DARK,TEAL,'0ca4a0',DARK][i],
                SHELL,'fish scale tiles')
    g.piece([[(x*1.1,crown(x)+y,bow(x)+z) for y,z in [(8.81,-9.4),(0,-18.61),
              (-1.71,-18.63),(-1.71,2.21),(-.77,2.21)]] for x in sections],
            lambda j,i,p:[TEAL,REEF,INK,CEDAR,DARK][i],SHELL,'ridge')
    for z,y,r in ((3.93,-.49,.51),(-9.68,9.,.61)):
        g.tube([(x*1.1,crown(x)+y,bow(x)+z) for x in sections],r,GOLD,GILT,5,'roof edge')
    for side in SIDES:
        x = side*width*.55
        g.tube([(x-.4*side,high+3.1,7.44),(x,high+5.02,3.61),
                (x,high+8.04,-.19),(x,high+12.04,-6.31),
                (x+side*1.43,high+15.07,-7.51)],[.61,.66,.66,.86,.11],
               GOLD,GILT,6,'roof horn')
    for x in sections[1:-1]:
        # Raised tile ribs deliberately break up each long sweep of roof.
        g.tube([(x*1.1,crown(x)+course(j/5)[1]+.12,bow(x)+course(j/5)[0])
                for j in range(6)],.22,'15b9ac',SHELL,4,'tile rib')
    # A brass sign on the exposed west end of the row.
    if shops==6:
        with g.at(-width/2,17.86,-5.4,-pi/2):
            g.disk((0,0,.11),Z,6.84,6.84,.61,GOLD,GILT,'chandlery rim',16)
            g.disk((0,0,.77),Z,6.06,6.06,.37,INK,SHELL,'chandlery sign',16)
            g.relief([(-4.51,.31),(-2.88,1.84),(-.18,2.16),(2.26,.55),(4.39,2.4),
                      (3.68,.05),(4.37,-2.58),(2.36,-.92),(-.49,-1.83),(-2.49,-1.4)],
                     1.09,1.41,FOIL,'flying fish',GILT)
            g.relief([(-1.61,1.14),(-.42,2.66),(2.47,3.62),(.86,1.11)],
                     1.09,1.46,ROSE,'fin')
            g.disk((-2.51,.59,1.45),Z,.49,.49,.26,DARK,SHELL,'eye',6)
            for side in SIDES:
                g.block(side*7.61,-1.,.24,.84,23.03,1.08,BISQUE,'cornerstone')


def counting_house(g):
    # The harbour bell punctuates the far end of the roof line.
    lathe(g,[(4.8,13.2,LILAC),(6.9,13.1,CREAM),(9.1,11.37,BISQUE),
             (26.1,10.93,CREAM),(27.2,12.6,BISQUE),(28.4,12.6,CREAM),
             (29.5,10.65,BISQUE),(34.25,10.4,CREAM),(35.86,12.83,CREAM)],
          16,'bell tower')
    lathe(g,[(26.86,12.67,BRASS),(27.21,13,FOIL),(27.62,12.78,GOLD)],16,'belfry braid',GILT)
    for j in range(8):
        with g.at(0,0,0,tau*j/8):
            g.relief([(-2.19,11.54),(-2.19,20.18),(-1.57,21.93),(0,23.41),
                      (1.57,21.93),(2.19,20.18),(2.19,11.54)],10.32,11.52,INK,'lancet')
            g.block(0,16.82,11.61,.32,10.56,.33,GOLD,'grille',GILT)
            g.block(0,19.91,11.63,4.4,.44,.34,FOIL,'grille',GILT)
            g.tube([(x,y,11.57) for x,y in [(-2.31,11.41),(-2.31,20.18),
                    (-1.61,22.06),(0,23.66),(1.61,22.06),(2.31,20.18),(2.31,11.41)]],
                   .28,GOLD,GILT,4,'window sill')
            g.relief([(-2.44,30),(-2.35,32.89),(0,34.01),(2.35,32.89),(2.44,30)],
                     9.75,10.88,TEAL,'balcony')
            g.tiers([(0,36.21,9.66,4.71,3.2),(0,39.18,9.32,3.63,3.36),
                     (0,41.02,8.97,2.67,3.11),(0,44.09,8.26,.29,.74)],
                    6,[RED,ROSE,SALMON,FOIL],SHELL,'coral petal')
            g.tube([(0,40.26,10.71),(0,43.94,8.22),(0,46.12,5.21),(0,47.69,1.21)],
                   .27,GOLD,GILT,4,'cupola seam')
    lathe(g,[(35.36,13.84,BRASS),(36.14,14.21,GOLD),(36.62,12.38,FOIL)],16,'cupola lip',GILT)
    lathe(g,[(36.44,11.5,INK),(39.86,10.81,TEAL),(43.71,8.21,'16b8ab'),
             (45.81,5.42,REEF),(47.56,1.32,TEAL)],24,'cupola',smooth=True,ripple=.084)
    lathe(g,[(46.82,3.22,BRASS),(47.64,2.59,GOLD),(48.27,.64,FOIL),
             (49.22,1.51,GOLD),(50.61,.64,GOLD),(57.3,.19,FOIL)],8,'bell crown',GILT)
    pennant(g,0,54.1,0,.93,ROSE)


def oyster(g):
    # Two skins on a folded fan, with fluted red shadows on the inside
    # and a pale lip curling towards the jewel. Its outline is legible at sea.
    ribs = 11
    def valve(t,k,depth):
        a = (k/ribs-.5)*pi*.92
        crease = cos(k*tau)
        lobe = 1.-.042*t*crease
        return V((t*29.2*sin(a)*lobe,30.18+t*28.62*cos(a)*lobe,
                  -.98-5.63*t+6.1*t*sin(a)**2+1.13*t*crease+depth))

    steps = [k/6 for k in range(6*ribs+1)]
    radial = [.055,.35,.65,.86,1.]
    fan = [[valve(t,k,.38) for t in radial]+[valve(t,k,-.53) for t in radial[::-1]]
           for k in steps]
    def paint(j,i,p):
        rgb = [CREAM,BISQUE,SALMON,ROSE,SALMON,BISQUE][j%6]
        return blend(rgb,CREAM,(i/4)**2*.35) if i<len(radial) else RED
    g.piece(fan,paint,SHELL,'fluted auction shell')
    g.tube([valve(1,k,0) for k in steps],.59,GOLD,GILT,5,'shell lip')
    for k in range(ribs+1):
        g.tube([valve(t,k,.49) for t in (.05,.37,.75,1)],.23,FOIL,GILT,4,'flute edge')
    # Central mast and banner stand behind the pearl.
    with g.at(0,0,-6):
        lathe(g,[(26,1.21,BRASS),(55,.67,GOLD),(60.65,1.01,FOIL),
                 (62.02,.44,GOLD),(67.95,.17,FOIL)],8,'auction mast',GILT)
        pennant(g,0,64.78,0,1.1,TEAL)
    pearl = []
    for j in range(13):
        a = (j/12-.5)*pi*.98
        pearl.append([V((0,43.35,9.62))+7.18*(Y*sin(a)+circle(i*tau/24)*cos(a))
                      for i in range(24)])
    def nacre(j,i,p):
        tint = ['da7087','fa997f','ffd28d','fff7cc','ffe1cd','f5c6c5','e6b8cf',
                'd0beed','c6e2ed','f2efff','fff9f1','f5d8ce','ffb0bf'][j]
        tint = blend(tint,'fff5cc',.48*max(0.,(p.x/7.18))**2)
        highlight = max(0.,1.-(p-V((-3,46.2,15.5))).length/4.71)
        return blend(tint,'ffffff',highlight)
    g.piece(pearl,nacre,SHELL,'prize pearl',smooth=True)
    orb(g,(-3.04,46.81,15.),1.18,'fffdee',LAMP,8,'pearl gleam')
    lathe(g,[(28,7.91,INK),(31,7.92,TEAL),(33.05,4.28,REEF)],16,'dais')
    with g.at(0,0,9.15):
        lathe(g,[(28.88,5.41,BRASS),(32.04,5.23,GOLD),(34.,3.71,BRASS),
                 (36.52,6.11,GOLD),(37.36,6.79,FOIL)],16,'pearl cup',GILT)
        for i in range(9):
            with g.at(0,0,0,tau*i/9):
                g.tiers([(0,34.18,3.5,1.48,.89),(0,36.42,5.81,1.87,1.05),
                         (0,38.15,6.41,1.21,.69),(0,40.33,6.87,.12,.14)],
                        5,[BRASS,GOLD,FOIL,GOLD],GILT,'lotus tooth')
    for sign in SIDES:
        g.tube([(sign*x,y,z) for x,y,z in [(1,31,9.68),(7,33.42,11.42),
                (12.61,36.1,11),(16.71,39.57,8.91),(19.71,44.41,5.82)]],
               [1.9,2.06,1.37,.92,.09],GOLD,GILT,6,'wave scroll')
        g.tube([(x*sign,y,z) for x,y,z in [(5,31.91,9),(12.44,32.43,11.38),
                (16.19,33.93,9.1),(19.21,36.16,8.64),(23.29,37.41,5.27)]],
               [1.04,1.2,1.65,1.18,.06],REEF,SHELL,6,'wave crest')
        for x,y,r in ((17.61,36.89,.63),(20.14,38.11,1.),(21.08,40.16,.36)):
            orb(g,(x*sign,y,7.63),r,'fff5d7',SHELL,5,'sea foam')


def exchange(g):
    # The auction room opens toward the boats and boarding steps.
    lathe(g,[(4.84,23.39,BISQUE),(6,23.42,CREAM),(6.74,21.74,LILAC),
             (7.6,21.81,BISQUE),(8.12,20.36,CREAM)],24,'auction steps')
    for j in range(5):
        g.block(0,5.46+j*.59,23.2-j*1.36,14.7-j*.61,.76,2.05,CREAM,'landing')
    lathe(g,[(8.08,8.28,CEDAR),(10.21,8.3,OAK),(10.4,8.68,GOLD),
             (11.21,8.7,HONEY),(11.51,8.22,TAR)],16,'bid counter')
    orb(g,(0,14.15,0),3.28,'fff8d4',LAMP,12,'auctioned pearl')
    for i in range(8):
        with g.at(0,0,0,tau*i/8):
            g.tiers([(0,11.22,2.62,1.54,1.16),(0,12.84,3.1,.94,.76),
                     (0,14.39,3.36,.15,.12)],5,[BRASS,GOLD,FOIL],GILT,'coronet')
    for j in range(12):
        with g.at(0,0,0,tau*(j+.5)/12):
            with g.at(0,0,18.35):
                lathe(g,[(7.94,1.84,BISQUE),(9.28,1.94,CREAM),(10.17,1.21,LILAC),
                         (20.14,.86,CREAM),(21.38,1.76,BISQUE),(22.41,2.1,CREAM)],
                      8,'arcade pier')
                lathe(g,[(19.93,1.34,BRASS),(20.59,1.63,FOIL)],8,'pier collar',GILT)
            # A small openwork railing between the lateral piers.
            if j not in (0,10,11):
                with g.at(0,0,0,pi/12):
                    g.block(0,9.87,17.68,9.72,.67,.76,GOLD,'railing',GILT)
                    g.block(0,9,17.68,1.09,2,.88,CREAM,'baluster')
        with g.at(0,0,0,tau*j/12):
            arch = [(-4.86,21.24),(-3.83,21.24),(-3.13,22.81),(-1.64,23.81),
                    (0,24.33),(1.64,23.81),(3.13,22.81),(3.83,21.24),(4.86,21.24)]
            g.relief(arch+[(5.22,26.08),(-5.22,26.08)],16.08,18.98,CREAM,'architrave')
            g.tube([(x,y,19.06) for x,y in arch[1:-1]],.28,GOLD,GILT,4,'arch bead')
            g.relief([(-1.,25.5),(0,24.18),(1.,25.5)],18.82,19.37,TEAL,'keystone')
    lathe(g,[(25.6,20.32,BISQUE),(26.32,22.2,CREAM),(26.66,23.64,CREAM),
             (27.9,24.06,INK),(29.49,21.83,TEAL),(32.1,16.77,REEF),
             (33.08,9.72,TEAL)],36,'auction roof',ripple=.033)
    lathe(g,[(26.74,23.72,BRASS),(27.1,24.81,FOIL),(27.61,24.63,GOLD)],24,'auction eaves',GILT)
    for j in range(18):
        with g.at(0,0,0,tau*(j+.5)/18):
            g.tube([(0,27.27,24.21),(0,28.16,23.78),(0,29.76,21.71),
                    (0,32.31,16.54),(0,33.21,9.7)],
                   [.32,.31,.26,.21,.14],GOLD,GILT,4,'canopy rib')
            g.relief([(-1.,27.72),(0,25.68),(1.,27.72)],
                     23.44,24.12,FOIL,'hanging leaf',GILT)
    # A gilded anchor projects from the entrance. Its curved flukes can be
    # picked out under the stand from either side of the course.
    g.disk((0,24.04,20.73),Z,4.54,4.54,.48,TEAL,SHELL,'harbour seal',16)
    g.tube([(0,26.84,21.31),(0,21.23,21.31)],.39,FOIL,GILT,5,'shank')
    g.tube([(-2,25.24,21.32),(2,25.24,21.32)],.34,FOIL,GILT,5,'stock')
    g.tube([(-3.22,23.44,21.38),(-1.94,21.72,21.38),(0,21.23,21.38),
            (1.94,21.72,21.38),(3.22,23.44,21.38)],.44,GOLD,GILT,5,'flukes')
    oyster(g)


def stall(g,red,petals):
    warm,mid,tip = (RED,ROSE,'ffae77') if red else (INK,TEAL,REEF)
    for a in SIDES:
        for b in SIDES:
            g.roll(a*4.93,4.97,b*3.69,.41,8.38,CEDAR,'canopy pole',n=5)
    g.block(0,6.39,.16,11.49,2.64,7.62,CEDAR,'stand')
    g.block(0,7.92,.24,12.14,.55,8.4,HONEY,'sale board')
    for j in range(5):
        g.relief([(-5.64+j*2.26,7.74),(-4.51+j*2.26,5.97),(-3.38+j*2.26,7.74)],
                 3.79,4.23,mid if j%2 else CREAM,'fringe')
    for x in (-4.,-.3,3.61):
        g.tiers([(x,8.16,2.22,1.09,1.05),(x,8.91,2.22,1.38,1.2),
                 (x,9.24,2.22,1.35,1.18)],6,[OAK,HONEY,GOLD],SHELL,'tray')
        orb(g,(x,9.25,2.22),.95,'fce7d4',SHELL,5,'shells')
    # A closed scalloped canopy sweep descends into a pleated valance.
    # Uneven radial factors give each one a windswept, living silhouette.
    rings = []
    high = {6:1.31,7:.72,8:1.,9:1.22}[petals]
    lean = {6:.59,7:-.46,8:.22,9:-.18}[petals]
    def center(y):
        return V((lean*(y-14),12.81+high*(y-12.81),0))
    for y,r,fall in [(11.45,8.01,2.18),(12.81,8.59,1.77),(14.11,7.93,1.32),
                     (15.83,6.71,.81),(17.24,4.53,.63),(18.78,1.51,.21),(19.72,.46,.02)]:
        ring = []
        for k in range(petals*4):
            a = tau*k/(petals*4)
            pleat = cos(a*petals)
            radius = r*(1+.074*pleat+.038*sin(a*2))
            rise = .54*fall*pleat + (.16 if red else .67)*fall*sin(a*2)
            ring.append(center(y)+V((1.13*radius*cos(a),rise,radius*sin(a))))
        rings.append(ring)
    g.piece(rings,lambda j,i,p:[warm,mid,tip,mid,mid,warm,tip][j]
            if i%4 else [FOIL,tip,CREAM,tip,CREAM,tip,FOIL][j],SHELL,'flower canopy',True)
    g.tube(rings[0]+rings[0][:1],.192,FOIL,GILT,4,'petal edge')
    top = center(19.72)
    g.tube([top-Y,top+3.42*Y],[.31,.14],GOLD,GILT,5,'stall mast')
    pennant(g,top.x,top.y+1.72,0,.53,TEAL if red else ROSE)
    for i in range(0,petals*4,4):
        g.tube([row[i]+Y*.1 for row in rings[1:]],.146,GOLD,GILT,4,'petal rib')


def cargo(g,pearl):
    # Nested wicker tubs on the timber fingers.
    for x,y,z,r in ((-1.3,5.08,0,1.48),(1.67,5.08,-.21,1.51),(.38,6.86,-.11,1.32)):
        with g.at(x,y,z):
            lathe(g,[(0,r*.74,CEDAR),(.34,r*.92,HONEY),(1.46,r,OAK),
                     (1.88,r*1.08,HONEY)],7,'fish basket')
            lathe(g,[(1.21,r*1.05,TAR),(1.41,r*1.08,CEDAR)],7,'wicker strap')
    if pearl:
        for j in range(3):
            orb(g,(.29+.73*cos(j*tau/3),9.07,.79*sin(j*tau/3)),.64,CREAM,SHELL,5,'pearl lot')
    else:
        g.tiers([(.3,8.6,0,1.33,1.28),(.3,9.12,0,1.18,1.),(.32,9.83,0,.36,.43)],
                6,[RED,ROSE,SALMON],SHELL,'crimson lot')


def bunting(g,line):
    for j,(x,y,z) in enumerate(line):
        g.tube([(x,-1.,z),(x,y+1.1,z)],[.59,.31],TAR,SHELL,6,'hemp mast')
        g.roll(x,.1,z,.85,6.11,CEDAR,'rope pier',n=6)
        g.roll(x,5.63,z,.93,.71,HONEY,'pier braid',n=6)
        g.tube([(x,y-.51,z),(x,y+.49,z),(x,y+1.89,z)],[.54,.73,.11],GOLD,GILT,5,'mast tip')
        if j==0:
            continue
        a,b = V(line[j-1]),V(line[j])
        def point(t):
            return a.lerp(b,t)-Y*(9.04*t*(1.-t))
        g.tube([point(k/8) for k in range(9)],.123,TAR,SHELL,4,'line')
        for k in range(1,8):
            t = k/8
            p = point(t)
            if k%3==2:
                lat = p-Y*1.48
                g.tiers([(*p,.52,.52),(*(p-.59*Y),1.11,1.11),(*lat,1.23,1.23),
                         (*(p-2.51*Y),.51,.51)],6,['fd7142',LIGHT,LIGHT,'ff7544'],
                        LAMP,'lantern')
                g.tube([p-2.33*Y,p-3.31*Y],[.41,.17],RED,SHELL,4,'tassel')
            else:
                g.piece([[point(t-.047)+Z*r,point(t+.047)+Z*r,
                          p+X*.47-Y*(2.67+.59*(k%2))+Z*r] for r in (-.077,.077)],
                        [ROSE,TEAL,FOIL,CREAM][(k+j)%4],SHELL,'bunting')


def hoist(g):
    # A curved jib with two rope runs lowers a wicker cradle onto the left pier.
    lathe(g,[(4.9,3.21,TAR),(6.25,3.46,CEDAR),(6.46,2.89,BRASS),
             (7.57,2.74,HONEY),(8.14,2.31,TAR)],8,'capstan')
    for side in SIDES:
        g.tube([(side*2.23,6.34,0),(0,17.94,0)],[1.31,.94],CEDAR,SHELL,5,'mast leg')
    g.tube([(0,17.63,0),(0,31.73,0)],[1.,.71],CEDAR,SHELL,7,'crane mast')
    g.tube([(4.11,17.16,0),(-5.01,20.71,0),(-11.21,24.13,0),
            (-14.36,26.79,0),(-15.51,29.13,0)],[1.58,1.15,.97,.76,.11],
           OAK,SHELL,6,'crane jib')
    g.tube([(.66,10.74,0),(-8.11,22.41,0)],[.93,.71],CEDAR,SHELL,5,'jib knee')
    for y in (9.1,17.62,19.96,30.78):
        g.roll(0,y,0,1.46 if y<22 else .95,.78,GOLD,'crane ring',GILT,7)
    for side in SIDES:
        g.tube([(-14.03,26.89,side*.37),(0,30.94,side*.48),(4.2,16.81,side*.63)],
               .16,TAR,SHELL,4,'jib guy')
        g.tube([(-13.51,25.83,side*.86),(-13.48,17.62,side*.46),
                (-13.45,13.28,side*2.04)],.17,TAR,SHELL,4,'fall')
    g.disk((-13.58,25.73,0),Z,1.74,1.74,.99,BRASS,GILT,'block',10)
    g.disk((-13.58,25.73,.97),Z,1.11,1.11,.41,FOIL,GILT,'sheave',8)
    g.disk((.11,12.58,1.14),Z,2.3,2.3,.66,TAR,SHELL,'wheel',10)
    g.disk((.11,12.58,1.93),Z,1.99,1.99,.63,GOLD,GILT,'windlass',10)
    for a in range(8):
        v = V((cos(a*tau/8),sin(a*tau/8),0))
        p = V((.11,12.58,2.68))
        g.tube([p+.5*v,p+2.93*v],[.19,.24],HONEY,SHELL,4,'handle')
    with g.at(-13.46,0,0):
        lathe(g,[(9.74,1.85,CEDAR),(10.56,2.47,OAK),(12.03,2.63,HONEY),
                 (12.73,2.81,OAK),(13.42,2.8,HONEY)],8,'fish cradle')
        for y in (10.44,12.1):
            lathe(g,[(y,2.68,TAR),(y+.46,2.72,TAR)],8,'cradle band')
        for i in range(4):
            orb(g,(1.38*cos(i*pi/2),13.57,1.32*sin(i*pi/2)),.99,
                (CREAM,ROSE,FOIL,BISQUE)[i],SHELL,6,'shell catch')
    pennant(g,0,29.04,0,.81,ROSE)


def aisle_lamp(g):
    lathe(g,[(5,1.03,TAR),(5.96,1.13,CEDAR),(6.59,.63,HONEY),
             (14.7,.33,TAR),(15.46,.91,BRASS)],6,'lamp standard')
    lathe(g,[(14.92,.77,BRASS),(15.52,1.52,FOIL),(15.77,1.68,GOLD)],
          8,'lamp bowl',GILT)
    orb(g,(0,16.69,0),1.42,'ffebb6',LAMP,7,'lamp')
    lathe(g,[(17.66,1.82,BRASS),(18.42,1.07,GOLD),(19.82,.09,FOIL)],
          7,'lamp roof',GILT)


def market():
    g = Mason('Pearl Exchange')
    shore(g)
    with g.at(-58,0,-11.9,.154):
        port(g,49.21,25.81,6)
    with g.at(39,0,-11.8,-.166):
        port(g,39.65,22.76,5)
    with g.at(72.,0,-10.66):
        counting_house(g)
    with g.at(-7.,0,-10.7):
        exchange(g)
    for x,z,yaw,scale,red,petals in [(-69.,4.3,.12,1.22,True,8),(-39.,5.8,-.32,.96,False,6),
                                     (30.,4.9,.27,1.03,True,7),(63.,3.81,-.16,1.14,False,9)]:
        with g.at(x,5.07*(1.-scale),z,yaw,scale):
            stall(g,red,petals)
    for j,(x,z) in enumerate([(-76,24),(-71,29),(-65,20),(-35,14),(-12,22.21),
                              (1.,19.42),(30.,21.5),(35.39,29.1),(62,20),(70.9,16.41)]):
        with g.at(x,0,z,.71*j):
            cargo(g,j%2==0)
    with g.at(-71.2,0,20.63,-.37):
        hoist(g)
    for x,z in [(-89,6.),(-26,7.95),(15,7.1),(82,8.3)]:
        with g.at(x,0,z):
            aisle_lamp(g)
    bunting(g,[(-63.,16.11,18.34),(-45.,13.76,16.24),(-28.,16.42,15.83)])
    bunting(g,[(24.,16.91,17.85),(46.,14.62,17.65),(79.,18.46,16.57)])
    return g


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    OUT.parent.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g = market()
    mats = [material('Salt glazed clay',.67),material('Gilded brass',.34,.31),
            material('Oyster light',.33,0,(.39,.24,.11))]
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()
    painted_glb(obj,OUT)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'market.blend')) == {'FINISHED'}
    xyz = [(x,z,-y) for x,y,z in obj.bound_box]
    stats = {'file':OUT.name,'bytes':OUT.stat().st_size,'triangles':len(obj.data.loop_triangles),
             'draws':len(mats),'parts':dict(g.parts),'min':list(map(min,zip(*xyz))),
             'max':list(map(max,zip(*xyz)))}
    assert stats['triangles'] <= 38000
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print(stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)


if __name__ == '__main__':
    main()
