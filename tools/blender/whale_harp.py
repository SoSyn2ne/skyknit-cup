"""Harp of the Stratosphere, the first and last beacon of the whale islands.

Original shell sculpture in local game metres, +Y up and +Z towards launch.
Run tools/world_tour_blender.ps1 -Model whale_harp. Only the harp is exported.
"""
import json
from math import sin, cos, pi, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, material, tone, blend, X, Y, Z
from tour_paint import painted_glb

ART = ROOT/'godot/art/whale'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_harp'
STONE, BRASS, IVORY, ENAMEL, SILK, STRING = range(6)
PEARL, ALBA, BLUSH, MELON, SHALE = 'fff9de','ffecc7','f2d7bb','e4b595','a99298'
MARBLE, CLOUD, GREY, WARM = 'fff2d6','fffcf1','a297a0','dcbaa2'
LIGHT, SUN, GILT, GINGER, RUST = 'fffadb','ffe678','f3b33c','c17622','82492c'
LAKE, ICE, JADE, REEF, OCEAN = '0c8688','aaf2db','30c4ac','066972','093451'
FLAME, PEACH, ORANGE, RED, BERRY = 'ffad22','ffd25a','ff711b','d73515','8b2530'
SIDES = (-1,1)

# Elevation, inner and outer silhouette, half-depth and lateral camber.
# The two unequal shells curl past the tuning bar at their separate tips.
LEFT = [(32.,20.,56.,17.,-1.),(43.,23.,57.,16.,-1.4),(53.,29.,61.,15.,-2.3),
        (63.,36.,64.,14.,-2.7),(73.,40.,62.6,12.,-2.),(82.,40.,57.,10.,-.8),
        (92.,36.,49.9,8.93,.2),(101.,32.3,42.1,7.6,1.16),(110.,29.2,36.2,5.4,1.42),
        (118.,28.4,33.2,3.94,.48),(126.,29.1,32.38,2.61,-.81),
        (134.,31.27,31.96,.49,-1.36)]
RIGHT = [(32.,19.3,67.,20.7,-.32),(44.,23.6,64.1,19.6,-.77),
         (57.,28.8,63.24,18.21,-1.72),(69.,34.,65.9,17.3,-2.92),
         (81.,40.22,70.3,16.6,-3.33),(94.,45.46,72.24,15.97,-2.91),
         (106.,48.33,71.47,14.2,-1.91),(119.,49.12,68.8,12.41,-.41),
         (131.,46.66,63.27,11.03,1.11),(143.,42.,56.14,9.76,1.29),
         (154.,36.49,47.84,7.43,1.09),(164.,30.49,38.76,5.07,.61),
         (172.,25.,29.93,3.17,-.09),(178.96,18.67,19.71,.61,-1.34)]


class Sculpture(Carving):
    def front(self,x,y,z):
        self.place = lambda p:V((x+p[0],y+p[1],z+p[2]))

    def box(self,x,y,z,w,h,d,c,mat=IVORY,part='block'):
        self.panel([(x+a*w,y+b*h) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],
                   z,d,c,mat,part)

    def panel(self,outline,z,d,c,mat=IVORY,part='relief'):
        self.piece([[(x,y,t) for x,y in outline] for t in (z-.5*d,z+.5*d)],
                   lambda j,i,p:tone(c,1. if j else .73),mat,part)

    def beam(self,a,b,w,d,c,mat=IVORY,part='strut'):
        axis = (V(b)-V(a)).normalized()
        u = axis.cross(X if abs(axis.z)>.93 else Z).normalized()
        v = axis.cross(u)
        self.piece([[V(p)+i*w*u+j*d*v for i,j in
                    ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))] for p in (a,b)],
                   lambda j,i,p:tone(c,(.76,.91,1.12,.89)[i]),mat,part)

    def turn(self,x,z,profile,n,slot,part):
        self.tiers([(x,y,z,r,r) for y,r,c in profile],n,[c for y,r,c in profile],slot,part)

    def leaf(self,a,b,w,d,c=GILT,mat=BRASS,normal=Z,part='gilt leaf'):
        a,b = V(a),V(b)
        side = normal.cross(b-a).normalized()
        rows = []
        for f,k in ((0.,.14),(.38,1.),(.77,.61),(1.,.06)):
            rows.append([a.lerp(b,f)+k*(w*u*side+d*v*normal)
                         for u,v in ((-1.,0.),(0.,1.),(1.,0.),(0.,-.42))])
        self.piece(rows,lambda j,i,p:tone(c,(.73,1.15,1.,.8)[i]),mat,part)


def cubic(profile,t):
    q = min(1.,max(0.,t))*(len(profile)-1)
    i = min(len(profile)-2,int(q))
    a,b,c,d = (profile[max(0,min(len(profile)-1,i+k))] for k in (-1,0,1,2))
    f = q-i
    return tuple(v+.5*f*((w-u)+f*((2*u-5*v+4*w-x)+f*(-u+3*v-3*w+x)))
                 for u,v,w,x in zip(a,b,c,d))


def shell(s,t,u,k,offset=0.):
    y,inner,outer,r,camber = cubic(LEFT if s<0 else RIGHT,t)
    # A shallow twist moves the highlight from front to back as the horn
    # narrows. The cross-section is fluted, with a fine central ivory ridge.
    h = max(0.,sin(pi*u))**.66
    vein = .018*sin(7*pi*u+t*6.)+.021*cos(3*pi*u-4.*t)
    depth = r*(.086+.91*h+vein)
    x = s*(inner+(outer-inner)*u)
    z = camber+r*(u-.5)*.31*sin(5.*t)+k*(depth+offset)
    return V((x,y,z))


def blade(g,s):
    count = 16
    edges = [(j/count,1) for j in range(count+1)]+[(j/count,-1) for j in reversed(range(count+1))]
    rings = [[shell(s,i/66,u,k) for u,k in edges] for i in range(67)]
    def nacre(j,i,p):
        u,k = edges[i]
        pigment = blend(BLUSH,PEARL,.47+.38*cos(3.71*u+3.4*j/66.))
        return tone(pigment,.96+.054*cos(3.47*i+.3*j)+.04*sin(.93*j-.19*i))
    g.piece(rings,nacre,IVORY,'nacre blade',smooth=True)
    for k in SIDES:
        # Thick leading lip, engraved meridians and a line of golden studs.
        for u,c,r,slot in ((.046,GILT,.49,BRASS),(.119,CLOUD,.47,IVORY),(.945,GILT,.35,BRASS)):
            path = [shell(s,j/49,u,k,.08) for j in range(50)]
            g.tube(path,[r*(1.-.74*(j/49)**3) for j in range(50)],
                   c,slot,5,'rolled edge')
        for i in range(3):
            path = []
            for j in range(32):
                t = .37+.6*j/31
                u = .24+i*.244+.091*sin(6.1*t+i*.44)
                path.append(shell(s,t,u,k,.07))
            g.tube(path,[.166-.1*j/31 for j in range(32)],MELON,IVORY,4,'flute')
        for j in range(9):
            v = .38+.061*j
            path = [shell(s,v+.029*sin(i*pi/8)+.031*i/8,.1+.83*i/8,k,.09)
                    for i in range(9)]
            g.tube(path,.092 if j%3 else .154,MELON if j%3 else GINGER,
                   IVORY if j%3 else BRASS,4,'segment')
            if j%2==0:
                g.disk(path[3]+Z*k*.11,Z*k,.33,.47,.18,GILT,BRASS,'rivet',6)
        inlay(g,s,k)
        sound_ports(g,s,k)


def sound_ports(g,s,k):
    # Seven-lobed window crowns underneath the enamel. The lower edge
    # follows the changing camber instead of lying on an upright plane.
    for i in range(5):
        a = .135+.182*i
        points = [(a-.061,.022),(a-.061,.041)]
        points += [(a-.061*cos(j*pi/6),.041+.016*sin(j*pi/6)) for j in range(1,7)]
        points.append((a+.061,.022))
        cap = [shell(s,t,u,k,.24) for u,t in points]
        g.piece([[p-Z*k*.59 for p in cap],cap],OCEAN,ENAMEL,'sound port')
        g.tube([p+Z*k*.24 for p in cap],.24,GILT,BRASS,5,'sound port surround')
        g.leaf(shell(s,.029,a,k,.72),shell(s,.052,a,k,.69),.51,.19,
               SUN,BRASS,Z*k,'port feather')


def inlay(g,s,k):
    # Tapered enamel inlet in the actual shell coordinates. The gold
    # mouldings and both acanthus curls follow the curved enamel bed.
    def point(u,v,z=0.):
        w = .1+.802*u
        base = .059+.036*sin(pi*w)
        height = .034+.262*sin(pi*u)**.72+.111*u
        return shell(s,base+height*v,w,k,.37+z)
    rows = []
    for i in range(23):
        face = [point(i/22,j/12) for j in range(13)]
        rows.append(face+[p-Z*k*.54 for p in reversed(face)])
    g.piece(rows,lambda j,i,p:tone((REEF,LAKE,JADE)[min(2,i//5)],
                                   .82+.17*sin(j*.29+i*.21)),ENAMEL,'enamel inlet',True)
    for e in (0.,1.):
        g.tube([point(j/36,e,.34) for j in range(37)],.74,GILT,BRASS,7,'floral frame')
        g.tube([point(e,j/9,.34) for j in range(10)],.61,SUN,BRASS,6,'floral frame')
    for j,r in ((0,.34),(1,.26)):
        path = []
        for i in range(33):
            t = i/32
            a = -.81*pi+t*2.6*pi if not j else .66*pi-t*2.48*pi
            u = (.55 if not j else .4)+cos(a)*r*(1.07-.89*t)
            v = (.39 if not j else .65)+sin(a)*.29*(1.07-.87*t)
            path.append(point(u,v,.41))
        g.tube(path,[.58-.39*i/32 for i in range(33)],GILT,BRASS,5,'volute')
        for i in (4,9,14,19):
            p,q = path[i],path[i+3]
            wing = Z.cross(q-p).normalized()
            g.leaf(p,q+wing*(1.92 if j else -2.14),.83,.39,SUN,BRASS,k*Z,'acanthus')
    for i in range(3):
        u,v = .22+i*.28,.46-.12*sin(i*2.)
        p = point(u,v,.51)
        g.disk(p,Z*k,.82,1.12,.48,SUN,BRASS,'eye',8)
        g.disk(p+Z*k*.39,Z*k,.47,.83,.43,ICE,ENAMEL,'cabochon',7)


def strings(g):
    def crown(x):
        t = (x+31.)/65.
        return 115.7+14.21*t+32.39*t*t
    def foot(x):
        return 36.24+3.63*(x/25.)**2
    path = [V((x,crown(x),1.23)) for x in (-31.+65.*i/42 for i in range(43))]
    g.tube(path,2.11,GINGER,BRASS,10,'neck')
    for k in SIDES:
        g.tube([p+Z*k*1.85 for p in path],.74,REEF,ENAMEL,6,'neck enamel')
        for s in SIDES:
            g.tube([p+Z*k*1.93+s*Y*.81 for p in path],.32,SUN,BRASS,5,'rolled fillet')
    foot_path = [V((x,foot(x),1.23)) for x in (-27.+54.*i/23 for i in range(24))]
    g.tube(foot_path,2.17,GINGER,BRASS,9,'soundboard')
    for k in SIDES:
        g.tube([p+Z*2.08*k for p in foot_path],.5,SUN,BRASS,6,'bridge edging')
    for i in range(15):
        x = (i-7)*3.34
        low,high = foot(x),crown(x)
        r = .39-.117*i/14
        g.tube([(x,low,1.23),(x,high,1.23)],r,LIGHT,STRING,8,'gold string')
        g.turn(x,1.23,[(low+1.28,.92,GINGER),(low+2.84,.98,SUN),
                        (low+3.27,1.21,GILT),(low+4.62,.62,GINGER)],
               8,BRASS,'bridge pin')
        g.turn(x,1.23,[(high-6.74,.54,GINGER),(high-4.82,.63,GILT),
                        (high-4.44,1.28,SUN),(high-3.74,1.16,GINGER),
                        (high-3.32,.81,GILT),(high-1.37,1.11,SUN)],
               8,BRASS,'ferrule')
        for k in SIDES:
            p = V((x,high,1.23+2.21*k))
            g.disk(p,k*Z,.91,1.11,.84,GILT,BRASS,'tuner',8)
            g.disk(p+k*Z*.81,k*Z,.44,.56,.31,ICE,ENAMEL,'pearl',6)
    for x in (-30.48,33.41):
        for k in SIDES:
            c = V((x,crown(x),1.23+5.1*k))
            g.disk(c,k*Z,2.71,3.23,1.16,GILT,BRASS,'scroll pin',12)
            g.disk(c+k*Z*1.07,k*Z,1.91,2.34,1.17,JADE,ENAMEL,'crown jewel',12)


def plinth(g):
    # A sheltered walk below the instrument. The outer shell is supported
    # on eighteen arched bays. Open side aisles allow the sun to shine in.
    def layers(levels,n,part,slot):
        g.tiers([(0,h,0,w,d) for h,w,d,c in levels],n,
                [c for h,w,d,c in levels],slot,part)
    layers([(-23.54,52.,22.,SHALE),(-17.8,58.4,24.72,GREY),(-3.,62.1,28.57,WARM),
            (-2.14,66.87,32.24,SHALE),(-1.39,67.12,33.31,ALBA),(1.82,65.18,31.88,WARM),
            (2.57,65.9,32.54,MARBLE),(3.09,65.16,32.03,CLOUD)],54,'podium foot',STONE)
    layers([(3.06,35.,13.,SHALE),(4.81,33.12,12.87,WARM),(5.24,32.71,12.26,MARBLE),
            (18.,28.,9.61,ALBA),(19.1,31.,11.8,GREY),(22.,32.2,12.74,WARM),
            (28.4,38.12,15.71,CLOUD),(30.97,42.,16.74,GREY)],36,'vault drum',STONE)
    layers([(29.14,60.,28.3,PEARL),(30.61,63.,31.72,BLUSH),(31.13,65.32,32.71,SHALE),
            (32.68,67.,33.12,ALBA),(34.07,67.1,33.69,CLOUD),(34.64,66.31,33.11,MARBLE)],
           64,'concert terrace',IVORY)
    for h,w,d in ((3.14,64.87,31.44),(32.67,67.1,33.14),(34.12,67.1,33.68)):
        layers([(h-.21,w,d,GINGER),(h,w+.27,d+.24,SUN),(h+.28,w,d,GILT)],
               64,'balcony ribbon',BRASS)
    for i in range(18):
        a = tau*(i+.5)/18
        x,z = 60.24*sin(a),28.22*cos(a)
        g.turn(x,z,[(2.75,4.23,SHALE),(3.46,4.47,MARBLE),(4.17,3.82,WARM),
                    (4.65,3.51,CLOUD),(6.91,2.04,ALBA),(9.36,1.92,PEARL),
                    (18.32,1.53,ALBA),(21.01,1.78,PEARL),(22.44,2.97,BLUSH),
                    (23.11,3.26,CLOUD),(24.41,2.91,SHALE),(29.97,2.76,MARBLE)],
               10,STONE,'colonnade')
        for h,r in ((6.31,2.38),(21.72,2.52)):
            g.turn(x,z,[(h-.43,r,GILT),(h-.19,r+.24,SUN),
                        (h+.11,r+.07,GINGER),(h+.26,r,GILT)],10,BRASS,'capital')
        if i%3!=1:
            for j in range(5):
                b = tau*j/5+a
                outward = V((sin(b),0,cos(b)))
                p = V((x,19.24,z))+outward*1.66
                g.leaf(p,p+Y*2.63+outward*.86,.72,.31,GILT,BRASS,outward,'lotus capital')
    for i in range(18):
        a = tau*i/18
        u = V((60.24*cos(a),0,-28.22*sin(a)))
        normal = u.normalized().cross(Y)
        center = V((60.24*sin(a),0,28.22*cos(a)))*cos(pi/18)
        width = u.length*sin(pi/18)
        along = u.normalized()
        g.place = lambda p:center+along*p[0]+Y*p[1]+normal*p[2]
        arcade(g,width,i)
    g.place = V


def arcade(g,r,i):
    # The soffit and spandrels are one continuous vault extruded across the
    # depth of the walkway. The profile tapers up into each keystone.
    rings = []
    for j in range(15):
        a = j*pi/14
        x = r*cos(a)
        h = 21.76+6.72*sin(a)
        rings.append([(x,y,z) for y,z in ((h,-3.46),(h,2.12),(h+.46,2.61),(h+.83,2.68),
                                          (30.74,2.33),(30.88,-3.46))])
    g.piece(rings,lambda j,k,p:(SHALE,ALBA,PEARL,WARM,MARBLE,WARM)[k],STONE,'arch')
    path = [(r*cos(j*pi/20),22.14+6.72*sin(j*pi/20),2.79) for j in range(21)]
    g.tube(path,.34,GILT,BRASS,5,'arch fillet')
    for s in SIDES:
        g.panel([(r*s*.16,30.41),(r*s*.91,30.41),(r*s*.91,26.73),
                 (r*s*.64,28.62),(r*s*.44,29.27)],2.57,.38,LAKE,ENAMEL,'spandrel')
        g.leaf((s*r*.36,29.93,2.79),(s*r*.82,28.37,2.94),.39,.22,
               SUN,BRASS,Z,'spandrel leaf')
    g.disk((0,29.72,2.78),Z,.91,.97,.3,GILT,BRASS,'arch boss',7)
    g.disk((0,29.72,3.06),Z,.49,.56,.25,ICE,ENAMEL,'arch pearl',6)
    if i==0:
        return
    # The centre bay opens onto the two lateral stairways.
    g.beam((-r-.74,38.97,1.26),(r+.74,38.97,1.26),.81,.78,ALBA,IVORY,'handrail')
    g.beam((-r-.74,39.44,1.26),(r+.74,39.44,1.26),.23,.81,SUN,BRASS,'gold top')
    count = 5 if r>7 else 3
    for j in range(count):
        x = (2.*j/count-1.)*r
        if j==0:
            g.turn(x,1.26,[(34.49,.86,WARM),(35.41,.79,PEARL),(37.43,.57,MARBLE),
                           (39.32,.94,ALBA),(39.68,.77,GILT),(40.81,.09,SUN)],
                   6,IVORY,'railing pier')
        else:
            g.turn(x,1.26,[(34.45,.57,ALBA),(35.12,.59,PEARL),
                           (36.61,.26,WARM),(38.93,.45,CLOUD)],6,IVORY,'baluster')


def steps(g,s):
    # The two open stairs follow elliptical arcs of opposite handedness and
    # meet in a broad landing directly underneath the fourteen intervals.
    def stair(t,r,h=0.):
        a = 1.182-1.024*t
        return V((s*(68.07+r)*sin(a),-1.34+35.98*t+h,(43.51+r)*cos(a)))
    for j in range(24):
        t,u = j/24,(j+1)/24
        top = stair(u,0.).y
        rings = []
        for a in (t,u):
            row = [stair(a,r,h) for r,h in ((-7.,-2.16),(7.,-2.16),
                                             (7.,.07),(6.59,.26),(-6.59,.26),(-7.,.07))]
            for i in (2,3,4,5):
                row[i].y = top+(.07 if i in (2,5) else .26)
            rings.append(row)
        g.piece(rings,lambda j,i,p:(SHALE,MELON,BLUSH,ALBA,CLOUD,BLUSH)[i],
                STONE,'spiralling stone stair')
        g.beam(stair(t,-6.73,1.52),stair(t,6.73,1.52),.13,.36,
               GINGER if j%3 else SUN,BRASS,'nosing')
    for side in SIDES:
        r = side*6.59
        for h,w,c,m in ((-.91,.84,ALBA,STONE),(.28,.36,GILT,BRASS),
                        (5.03,.55,MARBLE,IVORY),(5.64,.18,SUN,BRASS)):
            g.tube([stair(i/36,r,h) for i in range(37)],w,c,m,6,'stair rail')
        for j in range(17):
            t = j/16
            p = stair(t,r,.73)
            h = p.y
            g.turn(p.x,p.z,[(h-.32,.77,WARM),(h+.41,.61,ALBA),(h+2.07,.34,MARBLE),
                            (h+3.89,.52,PEARL),(h+4.26,.74,ALBA)],6,STONE,'pier')
            if not j%4:
                g.turn(p.x,p.z,[(h+4.42,.39,GINGER),(h+4.89,.93,SUN),
                                (h+5.42,.67,GILT),(h+6.4,.081,LIGHT)],
                       7,BRASS,'acorn')
    # Arched buttresses sit under the outer rail, exposing the colonnade
    # behind them through the full height of the staircase.
    levels = (.22,.42,.61,.8,1.)
    for t in levels:
        p = stair(t,3.18)
        g.turn(p.x,p.z,[(-6.01,2.08,GREY),(-1.06,2.41,ALBA),
                        (p.y-4.16,1.31,PEARL),(p.y-2.64,2.11,MARBLE),
                        (p.y-1.69,2.16,WARM)],8,STONE,'stair buttress')
    for a,b in zip(levels,levels[1:]):
        rings = []
        for i in range(15):
            q = pi*i/14
            t = a+(b-a)*(.5-.5*cos(q))
            h = -7.06+4.47*sin(q)
            rings.append([stair(t,r,d) for r,d in
                          ((.91,h),(5.31,h),(5.76,h+.41),(5.76,-1.73),(.91,-1.73))])
        g.piece(rings,lambda j,i,p:(GREY,MARBLE,PEARL,LAKE,SHALE)[i],
                IVORY,'stair vault')
        g.tube([p[2] for p in rings],.21,GILT,BRASS,5,'vault edge')


def landing(g):
    steps(g,-1)
    steps(g,1)
    g.box(0,33.42,39.1,22.32,2.42,20.43,PEARL,STONE,'landing')
    g.box(0,32.34,39.12,22.61,.61,20.91,GILT,BRASS,'landing cornice')
    for s in SIDES:
        for z in (35.31,46.71):
            g.turn(8.64*s,z,[(-6.31,2.63,SHALE),(1.67,2.69,MARBLE),(3.4,2.18,BLUSH),
                            (6.7,1.72,ALBA),(21.4,1.49,PEARL),(24.71,1.79,CLOUD),
                            (25.1,2.16,GILT),(26.34,2.36,ALBA),(32.2,2.3,BLUSH)],
                   10,STONE,'landing pier')
    g.front(0,1.61,46.17)
    arcade(g,8.62,0)
    g.place = V
    for h,c in ((35.21,GILT),(38.81,ALBA),(39.24,SUN)):
        g.box(0,h,48.27,22.32,.44,.76,c,IVORY,'landing rail')
    for j in range(-4,5):
        g.turn(j*2.61,48.27,[(34.47,.61,BLUSH),(35.94,.51,ALBA),(37.51,.29,MARBLE),
                             (38.94,.56,CLOUD)],6,STONE,'landing baluster')


def pennant(g,s,k):
    x,z = s*47.14,k*21.31
    h = 62.17 if k==s else 56.12
    g.turn(x,z,[(34.42,1.63,WARM),(36.51,1.74,ALBA),(37.94,1.17,GINGER),
                (40.71,.67,SUN),(h-.48,.38,GINGER),(h+.17,.84,GILT),
                (h+.91,.56,SUN),(h+1.71,1.37,GINGER),(h+2.93,.72,SUN),
                (h+4.49,.092,LIGHT)],10,BRASS,'standard')
    def silk(t,u):
        # Bending, twisting sections; the two ends split beyond the band.
        a = 9.87*t+.41*k
        dx = 27.38*t
        y = h-.94-3.6*t+1.59*sin(a)+1.9*t**3-.31*sin(13.*t+.81*u)
        dz = 9.76*t+2.71*sin(.71*a+.36*u)
        return V((x+s*dx,y-(7.37-1.89*t)*u,z+k*dz))
    # Soft silk, closed at the hem with two independently twisting tails.
    for a,b,start,end in ((0.,1.,0.,.61),(0.,.49,.61,.99),(.52,1.,.61,.91)):
        rings = []
        for i in range(17):
            t = start+(end-start)*i/16
            u0 = a if not start else a+.16*(i/16)**2
            u1 = b if not start else b-.22*(i/16)**2
            u0 += .14*(i/16)**2 if a else 0.
            u1 += .14*(i/16)**2 if a else 0.
            face = [silk(t,u0+(u1-u0)*j/4) for j in range(5)]
            rings.append(face+[p-k*Z*.16 for p in reversed(face)])
        g.piece(rings,lambda j,i,p:tone((PEACH,FLAME,ORANGE,RED,ORANGE)[min(i,9-i)],
                                        .94+.12*sin(j*.43)),SILK,'silk')
        for idx in (0,4):
            g.tube([row[idx]+Z*k*.066 for row in rings],.094,GILT,BRASS,4,'hem')
    for i in range(3):
        p = silk(.051,.24+.26*i)
        g.tube([V((x,p.y+.41,z)),p],.169,GILT,BRASS,5,'tie')
    path = [silk(.16+.13*cos(tau*i/21),.49+.34*sin(tau*i/21))+k*Z*.19 for i in range(22)]
    g.tube(path,.18,PEARL,SILK,5,'festival seal')


def banners(g):
    for k in SIDES:
        for s in SIDES:
            pennant(g,s,k)


def audit(path,total,counts,parts):
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(f.read(length))
    assert len(scene['meshes'])==len(scene['nodes'])==1
    draws = scene['meshes'][0]['primitives']
    assert len(draws)==6 and 'images' not in scene
    assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in draws)
    tris = [scene['accessors'][p['indices']]['count']//3 for p in draws]
    assert sum(tris)==total and total<=110000
    coords = [scene['accessors'][p['attributes']['POSITION']] for p in draws]
    low = [min(p['min'][i] for p in coords) for i in range(3)]
    high = [max(p['max'][i] for p in coords) for i in range(3)]
    print('Y-up bounds',low,high,flush=True)
    assert max(abs(low[0]),abs(high[0]))<79.
    assert max(abs(low[2]),abs(high[2]))<55.
    assert low[1]>=-24. and 178.<high[1]<=180.
    assert parts['gold string']==15 and parts['silk']==12
    return dict(file=path.name,bytes=size,min=low,max=high,triangles=total,
                draws=len(draws),triangles_by_draw=tris,sections=counts,parts=dict(parts))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Sculpture('Harp of the Stratosphere')
    counts,total = {},0
    for name,sculpt in [('treble',lambda g:blade(g,-1)),('bass',lambda g:blade(g,1)),
                        ('strings',strings),('vault',plinth),('stairs',landing),('standards',banners)]:
        first = len(g.faces)
        sculpt(g)
        counts[name] = sum(len(face)-2 for face in g.faces[first:])
        total += counts[name]
        print(name,counts[name],'cumulative',total,flush=True)
    assert total<=110000
    mats = [material('Sunlit limestone',.76),material('Burnished gold',.31,.46,(.076,.021,.004)),
            material('Pearl shell',.4,.07,(.026,.015,.007)),
            material('Turquoise enamel',.27,.18,(.001,.029,.026)),
            material('Saffron silk',.7,.015,(.141,.019,.002)),
            material('Harp strings',.22,.38,(.63,.307,.042))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/'harp.glb'
    painted_glb(obj,path)
    report = audit(path,total,counts,g.parts)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_harp.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS stratosphere harp',total,'triangles',flush=True)


if __name__ == '__main__':
    main()
