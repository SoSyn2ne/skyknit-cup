"""The mill of the red sheaf. Original architecture, cloth and reliefs.

Coordinates are in local Godot metres. The stone tower stands on Y=0, looking
along +Z. The windshaft ends at (0,91,37). The sweeps use their own origin.
Run tools/world_tour_blender.ps1 -Model meadow_mill.
"""
import json
from math import sin, cos, pi, tau, hypot, radians
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, material, tone, X, Y, Z
from tour_paint import painted_glb

ART = ROOT / 'godot/art/meadow'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_mill'
STONE, BRASS, PAINT, CLOTH, TILE, GLASS = range(6)
CREAM, WHITE, BLUSH, CLAY, ROCK, SHADE = 'ffe6bd', 'fff8db', 'edc18b', 'bc744b', 'ad8868', '805046'
BEAM, OAK, HONEY, BARK, IRON = '673633', '99512b', 'cf8446', '422636', '30263a'
RED, ROSE, WINE, SILK, BERRY = '963044', 'c44946', '591c37', 'ffe6b1', 'a41846'
INK, BLUE, SKY, JADE, TEAL = '122745', '1265ad', '3899dc', '3ca49c', '126369'
SUN, GILT, LIGHT = 'ffcd49', 'c77624', 'ffea80'
GREEN, LEAF, POPPY = '2e6d35', '71b735', 'fc3934'
SIDES = (-1, 1)
HUB = (0.,91.,37.)
WALL_SLOPE = .096


def radius(y):
    return 27.6-y*WALL_SLOPE


class Joinery(Carving):
    def radial(self, a, r, y=0., follow_wall=False):
        def place(p):
            x,h,d = p
            if follow_wall:
                b = a+x/r
                return V((sin(b)*(r+d-h*WALL_SLOPE), y+h, cos(b)*(r+d-h*WALL_SLOPE)))
            return V((cos(a)*x+sin(a)*(r+d), y+h, cos(a)*(r+d)-sin(a)*x))
        self.place = place

    def panel(self, outline, back, front, tint, mat=PAINT, name='carved board'):
        self.piece([[(x,y,z) for x,y in outline] for z in (back,front)],
                   lambda j,i,p: tone(tint,1. if j else .56),mat,name)

    def box(self, x,y,z, w,h,d, tint, mat=PAINT, name='joinery'):
        self.panel([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],
                   z-d/2,z+d/2,tint,mat,name)

    def beam(self, a, b, width, depth, tint, mat=PAINT, name='brace'):
        a,b = V(a),V(b)
        axis = (b-a).normalized()
        u = axis.cross(X if abs(axis.z)>.95 else Z).normalized()
        v = axis.cross(u)
        self.piece([[p+u*x*width+v*y*depth for x,y in
                     ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for p in (a,b)],
                   lambda j,i,p: tone(tint,(.74,.95,1.1,.89)[i]),mat,name)

    def turned(self, profile, n=48, mat=PAINT, name='moulding', smooth=False):
        self.tiers([(0,y,0,r,r) for y,r,c in profile],n,[c for y,r,c in profile],
                   mat,name,smooth=smooth)

    def arch(self, x, y, r, rise, w, back, front, color, n=16):
        rings = []
        for i in range(n+1):
            t = i*pi/n
            rings.append([(x+(r+e)*cos(t), y+(rise+e)*sin(t), z) for e,z in
                          ((0,back),(w,back),(w,front-.13),(.87*w,front),
                           (.17*w,front),(0,front-.13))])
        self.piece(rings,lambda j,i,p: tone(color,(.54,.64,.95,1.23,.91,.57)[i]),
                   PAINT,'chamfered arch')

    def grain(self, a, b, w, z, tint, mat=BRASS):
        x,y = a
        dx,dy = b[0]-x,b[1]-y
        s = w/hypot(dx,dy)
        rows = []
        for t,k in ((0,.16),(.49,1.),(.83,.57),(1.,.07)):
            rows.append([(x+t*dx-dy*s*u*k,y+t*dy+dx*s*u*k,z+w*v*k)
                         for u,v in ((-1,0),(0,1.),(1,0),(0,-.29))])
        self.piece(rows,tint,mat,'kernel' if mat==BRASS else 'petal')

    def wheat(self, x, y, z, h, tint=SUN, mat=BRASS):
        self.beam((x,y,z),(x,y+.83*h,z),h*.049,.15,tint,mat,'wheat stem')
        for s in SIDES:
            for k in range(4):
                a = (.2+.147*k)*h+y
                self.grain((x+s*.01*h,a),(x+s*(.179-.012*k)*h,a+.218*h),h*.05,z,tint,mat)
        self.grain((x,.73*h+y),(x,y+h),h*.045,z,tint,mat)


def masonry(g):
    # Pigment bands at the roof line and at the base model rain and limewash.
    levels = [(0,ROCK),(4.6,ROCK),(5.1,CLAY),(9.,BLUSH),(15.,CREAM),(21.,BLUSH),
              (24.,CLAY),(28.,CREAM),(38.,WHITE),(51.,CREAM),(65.,WHITE),
              (74.,CREAM),(81.,BLUSH),(85.,CLAY)]
    g.tiers([(0,y,0,radius(y),radius(y)) for y,_ in levels],72,[c for y,c in levels],
            STONE,'plaster',rough=.004,smooth=True)
    g.turned([(-1.5,29.22,SHADE),(.2,29.33,ROCK),(1.,28.61,CLAY),(5.2,27.66,SHADE)],64,STONE)
    for j in range(3):
        for k in range(32):
            y = .62+1.49*j
            g.radial((k+j*.5)*tau/32,28.6-.22*y,y,True)
            g.box(0,.71,0,5.44,1.4,1.12,(BLUSH,ROCK,'d0996c','e9b479')[(5*k+j)%4],
                  STONE,'ashlar')
    g.place = V
    g.turned([(4.79,28.26,ROCK),(5.06,28.47,BLUSH),(5.67,27.69,CREAM)],64,STONE)
    # Small islands of exposed brick follow the curve of the worn stucco.
    for k,(angle,h) in enumerate(((-28,14),(48,17),(92,9),(151,11),(-56,32),(7,34),
                                  (71,39),(129,52),(-103,53),(33,56),(-27,62),(4,72),
                                  (101,73),(168,78),(-76,78),(48,81),(-14,82))):
        g.radial(radians(angle),radius(h),h,True)
        for i in range(3+k%3):
            x,y = ((i%2)*1.87-(i//2)*.94),i//2*.88
            g.panel([(x,y+.1),(x+.18,y),(x+1.7,y+.08),(x+1.78,y+.71),
                     (x+.4,y+.8),(x-.12,y+.62)],-.19,.16,
                    (BLUSH,'d48c5d','e8ab74')[(k+i)%3],STONE,'exposed brick')
        g.tube([(-.15,.09,.11),(-.66,-.82,.13),(-.46,-1.4,.11),(-1.1,-2.28,.12)],
               [.115,.087,.054,.025],CLAY,STONE,4,'weathering')
    g.place = V


def door(g):
    g.radial(0,radius(0),0,True)
    g.box(0,4.57,.64,10.5,9.24,1.34,BARK)
    g.panel([(5.25*cos(i*pi/18),9.15+4.51*sin(i*pi/18)) for i in range(19)],
            -.4,1.41,INK,GLASS,'fanlight')
    g.arch(0,9.,5.14,4.44,.97,-.2,1.99,RED)
    for k in range(10):
        g.box((k-4.5)*.98,4.65,1.43,.95,9.11,.38,OAK if k%2 else HONEY)
    for s in SIDES:
        g.box(s*5.52,4.55,1.,1.02,9.2,2.,RED)
        g.box(s*2.42,9.11,1.78,4.88,.59,.51,ROSE)
        g.beam((s*.46,1.,1.79),(s*4.52,8.6,1.79),.49,.39,BEAM)
        for y in (1.35,7.56):
            g.box(s*3.65,y,1.97,3.26,.45,.39,IRON)
            g.disk((s*2.43,y,2.19),Z,.21,.21,.11,GILT,BRASS,n=7)
        g.disk((s*.83,4.61,1.84),Z,.38,.43,.26,SUN,BRASS,n=9)
    for i in range(1,6):
        a = pi*i/6
        g.beam((0,9.23,1.53),(5.18*cos(a),9.11+4.52*sin(a),1.53),.19,.36,HONEY)
    g.disk((0,9.22,1.75),Z,.77,.77,.56,SUN,BRASS,n=12)
    g.place = V


def swallowtail(g, color, motif):
    # The split hem and the embroidered wheat stand proud of the corbel.
    z = 2.04
    g.tube([(-3.24,21.56,z),(3.24,21.56,z)],.181,SUN,BRASS,8,'banner rod')
    for s in SIDES:
        g.tube([(s*2.43,21.54,z),(s*.4,23.72,.78)],.09,GILT,BRASS,5,'tassel')
    edge = [(-2.76,21.54),(2.76,21.54),(2.63,14.3),(2.89,9.53),
            (.27,12.23),(-2.58,9.16),(-2.76,14.67)]
    g.panel(edge,z-.07,z+.1,color,CLOTH,'forked pennant')
    for s in SIDES:
        g.tube([(s*2.54,21.48,z+.15),(s*2.45,14.4,z+.15),
                (s*2.39+.17,10.36,z+.15),(.26,12.71,z+.15)],
               .079,GILT,BRASS,5,'gold braid')
    g.wheat(0,13.15,z+.17,7.42,motif,CLOTH if motif==BERRY else BRASS)


def festoon(g, side, color):
    rows = []
    for i in range(15):
        t = i/14
        x = side*(.09+8.41*t)
        y = 21.87-1.82*sin(pi*t)
        z = 1.91+.76*sin(pi*t)
        d = .33+1.26*sin(pi*t)
        rows.append([(x,y+d*v,z+f) for v,f in
                     ((0,-.12),(0,.11),(-.21,.28),(-.44,.17),(-.72,.42),(-1.,.29),(-1.,.06))])
    g.piece(rows,lambda j,i,p: tone(color,(.4,.92,1.21,.64,1.19,.8,.55)[i]),
            CLOTH,'swag')
    g.tube([row[-2] for row in rows],.076,GILT,BRASS,4,'swag piping')


def gallery(g):
    g.turned([(19.86,33.34,BEAM),(20.23,34.96,RED),(20.76,35.12,ROSE),
              (21.,34.63,WINE),(21.82,34.77,RED),(22.16,35.23,ROSE),
              (22.53,35.23,OAK),(22.81,34.87,HONEY)],72,name='gallery')
    column_radius = 33.68
    half = column_radius*sin(pi/12)
    for k in range(12):
        a = k*tau/12
        g.radial(a,column_radius*cos(pi/12))
        g.arch(0,11.,half-.95,7.42,1.13,-1.08,1.1,RED,20)
        path = [((half-.62)*cos(t),11.+7.71*sin(t),1.17) for t in (i*pi/18 for i in range(19))]
        g.tube(path,.119,ROSE,PAINT,5,'wood bead')
        for i in (2,5,9,13,16):
            g.disk(path[i],Z,.19,.19,.16,SUN,BRASS,n=6,detail='arch stud')
        for s in SIDES:
            g.beam((s*(half-.1),13.37,0),(s*3.95,20.37,0),.74,1.27,RED)
            g.beam((s*6.35,14.,-.3),(s*6.35,20.42,-.3),.58,.97,ROSE)
            g.beam((s*.21,18.66,.03),(s*3.69,20.28,.03),.58,.91,RED)
            g.beam((s*.24,23.,.17),(s*(half-.26),26.81,.17),.47,.45,ROSE)
            g.beam((s*.24,26.81,-.14),(s*(half-.26),23.,-.14),.47,.45,RED)
        g.box(0,19.29,.44,.78,1.72,1.41,ROSE)
        g.box(0,24.13,.1,.9,6.31,.82,RED)
        g.box(0,26.96,.04,2.*half+.53,.6,1.11,RED)
        g.box(0,27.31,.04,2.*half+.53,.18,1.2,ROSE)
        g.disk((0,26.92,.64),Z,.21,.21,.13,SUN,BRASS,n=7)
        if k in (0,1,4,7,9,11):
            festoon(g,-1,RED if k%2 else SILK)
            festoon(g,1,SILK if k%2 else BERRY)
            g.disk((0,21.81,2.09),Z,.44,.44,.31,SUN,BRASS,n=8)
        g.radial(a+pi/12,column_radius)
        g.turned([(-1.,1.87,ROCK),(1.,1.86,BLUSH),(1.62,1.49,CLAY),
                  (2.07,1.47,ROCK)],8,STONE,'post base')
        g.box(0,10.65,0,1.74,18.78,1.82,RED)
        for s in SIDES:
            g.box(s*.67,6.49,.94,.14,8.35,.22,ROSE)
        for y in (2.1,10.46,11.28,20.03,22.58):
            g.box(0,y,0,2.31,.53,2.36,WINE)
            g.box(0,y+.27,0,2.16,.25,2.18,ROSE)
            g.disk((0,y,1.21),Z,.177,.177,.12,SUN,BRASS,n=6)
        g.beam((0,11.1,-.16),(0,20.09,-8.14),.97,.94,BEAM)
        g.panel([(-2.78,19.99),(2.78,19.99),(.81,12.32),(0,11.69),(-.81,12.32)],
                -.76,1.21,RED)
        g.box(0,24.6,.12,1.1,6.44,1.14,RED)
        g.box(0,27.68,.12,1.36,.51,1.38,ROSE)
        g.turned([(27.81,.48,GILT),(28.34,.81,SUN),(28.83,.67,LIGHT),
                  (29.65,.13,SUN)],8,BRASS,'acorn finial')
        if k in (1,5,8,11):
            swallowtail(g,SILK if k in (1,11) else BERRY,BERRY if k in (1,11) else SUN)
        else:
            g.wheat(0,12.32,1.32,7.18)
    g.place = V


def flowers(g, seed):
    for i in range(7):
        x = (i-3)*.88+.14*sin(seed+i)
        y = .12+.41*sin(i*.72+seed)
        z = 1.89+(.46 if i%2 else .21)
        for s in SIDES:
            g.grain((x,-.52),(x+s*.94,y+.54*sin(i+s)+.38),.34,z-.31,
                    GREEN if s==1 else LEAF,PAINT)
        color = WHITE if (i+seed)%4 else POPPY
        for j in range(5):
            a = tau*j/5+seed*.17
            g.grain((x,y),(x+.57*cos(a),y+.51*sin(a)),.178,z,color,PAINT)
        g.disk((x,y,z+.11),Z,.198,.196,.13,SUN,BRASS,detail='flower heart',n=6)


def windows(g):
    for k,(angle,h) in enumerate(((7,33.4), (62,35.), (125,35.), (184,34.), (238,33.), (304,34.),
                                  (22,57.), (88,59.), (153,59.), (216,57.), (283,57.), (338,59.))):
        g.radial(radians(angle),radius(h),h,True)
        opening = [(-3.28,0),(3.28,0)]+[(3.28*cos(t),6.53+2.97*sin(t))
                                       for t in (pi*i/12 for i in range(13))]
        g.panel(opening,-.37,.38,INK)
        g.panel([(x*.88,y*.91+.39) for x,y in opening],.3,.51,
                '3a6389' if k%3 else '679bc1',GLASS,'arched glass')
        g.arch(0,6.47,3.07,2.8,.71,.03,.94,OAK,12)
        g.box(0,4.67,.73,.36,9.,.36,HONEY)
        g.box(0,4.99,.73,6.43,.35,.36,HONEY)
        for s in SIDES:
            g.box(s*3.29,3.24,.39,.58,6.54,1.07,OAK)
            # A stepped crown follows the upper curve of the shutter.
            for i in range(3):
                sh = 8.47-i*.28-i*i*.14
                g.box(s*(3.97+1.03*i),sh*.5,.49,1.014,sh,.76,
                      BLUE if i!=1 else '227ec6',PAINT,'shutter')
            for y in (1.42,5.81):
                g.box(s*4.96,y,.97,3.01,.43,.29,SKY)
                g.box(s*3.87,y,1.15,1.07,.27,.24,IRON)
                g.disk((s*4.13,y,1.23),Z,.12,.12,.11,SUN,BRASS,n=6)
            g.box(s*2.28,-2.,.86,.57,1.97,1.22,BEAM)
        g.box(0,-.12,.48,7.64,.54,1.47,CLAY,STONE)
        g.box(0,-1.09,1.39,6.97,1.51,2.13,BEAM)
        for y in (-1.52,-.71):
            g.box(0,y,2.46,7.21,.52,.32,HONEY if y< -1 else OAK)
        flowers(g,k)
    g.place = V


def hoist(g):
    # The miller raises sacks on the side nearest the racing line. The jib
    # projects clear of the gallery and never enters the running sails.
    g.radial(radians(77),0.)
    g.box(0,45.,23.4,1.91,14.1,2.18,BEAM)
    g.box(0,51.33,31.35,1.9,1.77,21.53,OAK)
    g.box(0,52.27,31.7,2.1,.31,21.18,HONEY)
    g.beam((0,39.88,23.63),(0,50.54,36.64),1.39,1.35,BEAM)
    for s in SIDES:
        g.beam((s*5.08,44.,22.22),(s*.52,50.46,35.32),.83,.89,RED)
        g.disk((s*1.04,51.4,24.41),X*s,.36,.36,.32,SUN,BRASS,n=8)
    for z in (25.44,32.1,36.44,41.58):
        g.box(0,51.41,z,2.13,2.02,.53,WINE)
    g.tube([(-.94,50.78,39.27),(.94,50.78,39.27)],1.38,BEAM,PAINT,16,'sheave')
    for s in SIDES:
        g.disk((s*.95,50.78,39.27),X*s,1.38,1.38,.31,GILT,BRASS,n=16)
    for z,y in ((40.53,40.04),(38.02,38.58)):
        g.tube([(0,50.88,z),(0,y,39.3)],.151,HONEY,CLOTH,6,'hoist rope')
    g.tiers([(0,30.11,39.23,1.81,1.77),(.22,30.63,39.18,2.85,2.75),
             (.34,32.27,39.13,3.07,2.83),(.27,35.77,39.2,2.62,2.25),
             (0,38.44,39.3,.76,.69),(.03,38.78,39.3,.68,.59),
             (-.26,39.79,39.4,1.34,.98)],14,
            [ROCK,BLUSH,SILK,WHITE,BLUSH,ROCK,CREAM],CLOTH,'sack',rough=.09,smooth=True)
    for y in (38.38,38.71):
        g.tube([(0,y-.18,39.27),(0,y+.18,39.27)],.84,RED,CLOTH,12,'knotted cord')
    g.wheat(.27,31.63,42.02,3.99,RED,PAINT)
    g.place = V


def roof(g):
    # Two eaves, timber corbels and individual overlapping copper fish scales.
    g.turned([(80.45,19.89,BEAM),(81.3,20.11,OAK),(81.65,21.57,HONEY),
              (82.31,23.1,BEAM),(82.77,23.34,HONEY),(83.15,23.17,BARK),
              (83.41,22.7,INK)],64,name='eave')
    for i in range(32):
        g.radial(tau*i/32,19.56)
        g.panel([(-.54,77.69),(.54,77.69),(.84,81.89),(-.84,81.89)],-.32,.84,OAK)
        g.beam((0,78.96,.52),(0,82.1,2.75),.86,.95,BEAM)
        g.disk((0,78.74,.88),Z,.22,.23,.19,SUN,BRASS,n=6)
    g.place = V
    profile = [(83.,22.73,52),(85.45,22.11,52),(87.91,21.45,52),
               (90.45,20.64,48),(93.1,19.45,48),(95.77,18.03,44),
               (98.28,16.42,40),(100.67,14.52,36),(102.76,12.47,32),
               (104.61,10.28,28),(106.05,7.95,22),(107.38,5.74,18),
               (109.14,3.94,14),(111.67,2.89,11),(114.18,1.84,10)]
    g.turned([(y,r,INK) for y,r,_ in profile],64,TILE,'roof bed',True)
    scales = ('0e696e','17797c','38968a','257e79','2c8881','276e77','15817f')
    for row,((y,r,n),(h,R,_)) in enumerate(zip(profile,profile[1:])):
        for i in range(n):
            a = (i+.5*(row%2))*tau/n
            shape = []
            for f in (0.,1.):
                ring = []
                # Each bottom lip is bevelled and held above the row below.
                for u,t in ((-.988,.15),(-.81,.013),(0.,-.16),(.81,.013),(.988,.15),
                            (.988,1.03),(.0,1.08),(-.988,1.03)):
                    b = a+pi/n*u
                    d = r+(R-r)*t+(f-.36)*(.79-.42*t)+.16*(1.-u*u)
                    ring.append((d*sin(b),y+(h-y)*t,d*cos(b)))
                shape.append(ring)
            tint = scales[(3*row+5*i+i//4)%len(scales)]
            g.piece(shape,lambda j,k,p: tone(tint,(1.17 if k<5 else .8) if j else .44),
                    TILE,'verdigris scale')
    for i in range(8):
        a = tau*i/8+pi/8
        g.tube([((r+.53)*sin(a),y,(r+.53)*cos(a)) for y,r,_ in profile],
               .189,'65c2ae',TILE,6,'cap rib')
    g.turned([(113.24,2.92,GILT),(114.19,2.68,SUN),(114.66,1.64,LIGHT),
              (115.44,1.2,GILT),(116.85,2.12,SUN),(118.,1.86,LIGHT),
              (119.57,.48,GILT),(124.77,.4,SUN),(127.63,.073,LIGHT)],16,BRASS,'spire')
    # A forked swallow weather vane, silhouetted against the cumulus.
    g.radial(radians(-24),0.,121.49)
    g.box(.2,0,0,15.3,.4,.48,GILT,BRASS)
    g.panel([(7.,-1.25),(10.46,.2),(7.,1.51),(7.81,.19)],-.37,.37,SUN,BRASS,'arrow')
    vane = [(-9.66,-2.15),(-6.,-.74),(-3.15,-1.36),(-.2,-.74),(2.88,.84),
            (4.84,.91),(3.16,1.65),(1.99,1.38),(.73,.86),(-2.47,4.45),
            (-6.71,5.26),(-3.26,1.34),(-2.81,.35),(-5.55,.27),(-10.88,2.11),(-7.,-.28)]
    g.panel(vane,-.31,.31,SUN,BRASS,'swallow')
    g.disk((2.65,1.17,.35),Z,.18,.18,.12,INK,PAINT,n=6)
    g.place = V


def spindle(g):
    # Oak bearing house extending from the roof, with a curved rain hood.
    g.radial(0.,18.,84.)
    g.box(0,3.1,1.36,11.89,7.92,8.12,OAK)
    g.panel([(5.89*cos(pi*i/20),7.+5.8*sin(pi*i/20)) for i in range(21)],
            -3.6,5.41,BEAM)
    g.arch(0,7.,5.73,5.54,1.,-3.8,6.17,TEAL)
    for s in SIDES:
        g.box(s*5.55,3.2,5.66,.66,8.01,.77,HONEY)
        g.beam((s*5.45,-.3,1.57),(s*3.02,5.68,8.91),1.05,1.3,BARK)
    for z0,z1,r,c,m in ((5.3,6.16,4.51,IRON,PAINT),(6.12,6.61,4.03,GILT,BRASS),
                        (6.5,17.27,2.88,BEAM,PAINT),(8.11,8.88,3.21,HONEY,PAINT),
                        (12.33,13.37,3.21,IRON,PAINT),(15.45,16.05,3.25,SUN,BRASS)):
        g.tube([(0,7,z0),(0,7,z1)],r,c,m,24,'bearing')
    g.place = V


def mill(g):
    masonry(g)
    door(g)
    gallery(g)
    windows(g)
    hoist(g)
    roof(g)
    spindle(g)


def sail(g):
    # Local X follows the width of the sail; Y measures distance from the
    # spindle. The lattice has a pitch that unwinds towards the tip. Every
    # spar has a physical section, visible from above and from the back.
    def loom(t,u):
        width = 8.44+6.86*t
        x,y = width*(u-.342),8.27+49.31*t
        return V((x,y,(u-.36)*(2.47-1.37*t)))

    g.beam((0,2.41,-.74),(0,57.48,-.64),1.63,1.14,BEAM)
    g.beam((-.23,4.21,-.27),(-.23,57.41,-.21),.68,.48,HONEY)
    for f in (0,.2,.342,.53,.71,.875,1.):
        half = .29 if f in (0,1.) else .16
        for j in range(5):
            a,b = loom(j/5,f),loom((j+1)/5,f)
            g.beam(a,b,half*2.,half*1.6,HONEY if f in (.2,.71) else OAK,PAINT,'spar')
    for i in range(19):
        t = i/18
        a,b = loom(t,-.026),loom(t,1.016)
        g.beam(a,b,.32,.36,OAK if i%3 else HONEY,PAINT,'slat')
        for u in (0.,1.):
            knot = loom(t,u)
            g.beam(knot-V((0,.43,0)),knot+V((0,.43,0)),.66,.59,BEAM,
                   PAINT,'lattice joint')
            if i%2==0:
                g.disk(knot+Z*.32,Z,.162,.165,.18,SUN,BRASS,'rivet',6)
    for y in (6.09,7.39,12.36,21.,29.82,52.78,57.09):
        g.box(0,y,-.61,1.86,.47,1.5,GILT if y<8. else IRON,BRASS,'binding')
    for f in (0.,1.):
        g.beam((0,4.,-.68),loom(.068,f),.52,.68,BEAM)

    def linen(t,u):
        q = loom(t,.135+.708*u)
        billow = sin(pi*u)*(.91+.27*sin(6.*pi*t))+.12*sin(18*pi*t+.67*u)
        q.z += .58+billow
        q.y += .31*sin(pi*u)*sin(3.*pi*t)
        return q

    # Two cream fields separated by a broad wine-red sash. The wrap is
    # closed around the edge so the opposing face doesn't disappear in turns.
    for start,end,c in ((.031,.12,RED),(.12,.36,SILK),(.36,.592,BERRY),
                        (.592,.89,WHITE),(.89,.942,RED)):
        length = 1+round((end-start)*44)
        rows = []
        for i in range(length+1):
            t = start+(end-start)*i/length
            face = [linen(t,k/8) for k in range(9)]
            rows.append(face+[p-Z*.141 for p in reversed(face)])
        g.piece(rows,lambda j,k,p:tone(c,(.78+.2*sin(pi*(k%9)/8.))*(1. if k<9 else .81)),
                CLOTH,'sailcloth',smooth=True)
        for t in (start,end):
            g.tube([linen(t,k/10)+Z*.067 for k in range(11)],.099,
                   GILT,BRASS,5,'brass piping')
    for u in (0.,.37,.71,1.):
        g.tube([linen(.031+.911*j/46,u)+Z*.063 for j in range(47)],
               .091 if u in (0.,1.) else .064,BLUSH,CLOTH,5,'sewn hem')
    for i in range(1,17):
        for u in (0.,1.):
            t = i/18
            a = linen(t,u)
            b = loom(t,u)
            g.tube([a,a.lerp(b,.47)+Z*.21,b],.066,BLUSH,CLOTH,4,'reef line')


def sweeps(g):
    for i in range(4):
        a = pi/4+i*pi/2
        g.place = lambda p: V((p[0]*cos(a)-p[1]*sin(a),p[0]*sin(a)+p[1]*cos(a),p[2]))
        sail(g)
    g.place = V
    # Copper spindle cap with eight filleted points and a raised amber centre.
    for near,far,r,c,m in ((-3.84,-.71,4.31,BEAM,PAINT),(-2.8,-2.41,4.66,GILT,BRASS),
                           (-1.81,.48,5.21,HONEY,PAINT),(.36,.85,5.24,BARK,PAINT),
                           (.81,1.57,5.11,SUN,BRASS),(1.51,1.71,4.72,GILT,BRASS),
                           (1.66,1.94,4.37,'9b4d27',BRASS)):
        g.tube([(0,0,near),(0,0,far)],r,c,m,40,'windshaft')
    for j in range(8):
        a = j*pi/4
        r = 4.34 if not j%2 else 3.35
        g.grain((.4*cos(a),.4*sin(a)),(r*cos(a),r*sin(a)),.76,2.07,
                LIGHT if not j%2 else SUN)
        g.disk((4.67*cos(a),4.67*sin(a),1.81),Z,.167,.167,.184,LIGHT,BRASS,n=6)
    g.disk((0,0,2.26),Z,1.22,1.22,1.38,SUN,BRASS,n=16)


def export(name, sculpt, materials):
    g = Joinery(name)
    sculpt(g)
    # The sails use only timber, copper and linen. Drop unused draws.
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    triangles = sum(len(face)-2 for face in g.faces)
    radius_max = max(hypot(x,y if name=='mill' else z) for x,y,z in g.vertices)
    obj = g.finish([materials[i] for i in used],release_geometry=True)
    g.pigment.clear()
    path = ART / (name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,typ = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,typ)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(f.read(length))
    pieces = scene['meshes'][0]['primitives']
    assert len(pieces)==len(used)
    assert sum(scene['accessors'][p['indices']]['count'] for p in pieces)==3*triangles
    pts = [scene['accessors'][p['attributes']['POSITION']] for p in pieces]
    low = [min(q['min'][i] for q in pts) for i in range(3)]
    high = [max(q['max'][i] for q in pts) for i in range(3)]
    if name=='mill':
        assert radius_max<=43. and 122.<=high[1]<=139.
    else:
        assert 58.<=radius_max<=59. and low[2]>=-4. and high[2]<=4.
    print('PASS',name,triangles,'triangles, radius',radius_max,low,high,flush=True)
    return obj,dict(file=path.name,bytes=size,triangles=triangles,draws=len(used),
                    min=low,max=high,radius=radius_max,parts=dict(g.parts))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    materials = [material('Chalk and ochre',.84),material('Milled brass',.32,.48),
                 material('Painted joinery',.61),material('Unbleached linen',.82),
                 material('Copper scales',.43,.15),material('Canal blue glass',.21,.05,(.006,.018,.044))]
    tower,a = export('mill',mill,materials)
    wheel,b = export('sweeps',sweeps,materials)
    # The editable Blender scene is assembled after each independent export.
    wheel.location = HUB[0],-HUB[2],HUB[1]
    tower['hub_y_up'] = HUB
    bpy.context.view_layer.objects.active = tower
    tower.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meadow_mill.blend'))=={'FINISHED'}
    audit = {'mill':a,'sweeps':b,'hub_y_up':HUB,'axis':'Z'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('PASS red sheaf windmill',a['triangles']+b['triangles'],'triangles',flush=True)


if __name__ == '__main__':
    main()
