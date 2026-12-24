"""Aerie of the Tide Clock, the observatory at the storm's outer wall.

Game metres, Y up, +Z seaward. The clock is turned west to greet the ascent.
Run tools/world_tour_blender.ps1 -Model whale_citadel.
"""
from math import sin, cos, pi, tau
from pathlib import Path
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, material, tone, X, Y, Z
from whale_harp import Sculpture, STONE, BRASS, IVORY, ENAMEL, SILK, STRING as LAMP
from tour_paint import painted_glb

ART = ROOT/'godot/art/whale'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_citadel'
MOON, CREAM, MAUVE, SAND, GREY = 'fffde8','fff2d6','b59595','dca87e','726785'
LIGHT, GILT, HONEY, ORANGE, BRONZE = 'fff694','ffd65e','e49923','ff802c','985026'
AZURE, TEAL, JADE, TURQUOISE = '117895','0f566d','088585','2ebbb5'
PALE, INDIGO, LAPIS, NIGHT = '94e6d7','202952','1e437b','111b38'
RUBY, FLAME, MANGO, WINE = 'b82633','ff4d13','ffab26','681634'
SIDES = (-1,1)
CLOCK = V((-41.56,86.79,12.8))
BEARING = -.876


class Court(Sculpture):
    def wall(self,p,a):
        mid = V(p)
        normal = V((sin(a),0,cos(a)))
        east = Y.cross(normal)
        self.place = lambda q:mid+east*q[0]+Y*q[1]+normal*q[2]

    def torc(self,p,u,v,r,d,c,m,n=36,part='brass ring'):
        rings = []
        normal = u.cross(v).normalized()
        for i in range(n+1):
            a = (tau-.002)*i/n
            b = u*cos(a)+v*sin(a)
            rings.append([V(p)+(r+d*x)*b+normal*d*z for x,z in
                          ((-.94,-.78),(.94,-.78),(1.,.36),(.63,.91),(-.41,.93),(-1.,.5))])
        self.piece(rings,lambda j,i,p:tone(c,(.56,.67,.97,1.22,.87,.72)[i]),m,part)

    def arrow(self,x,y,z,r,c,slot):
        self.panel([(x+u*r,y+v*r) for u,v in ((1.,0.),(.27,.23),(0.,1.38),(-.27,.23),
                                                (-1.,0.),(-.27,-.23),(0.,-1.38),(.27,-.23))],
                   z,.31,c,slot,'star')

    def moon(self,x,y,z,r,tilt):
        # The same crescent as the pointer on the clock, now rising above
        # the dome. Offset curves give it two distinct horns and a thick heel.
        self.wall((x,y,z),tilt)
        rings = []
        for i in range(32):
            t = i/31
            a = -.24*pi+1.48*pi*t
            u = V((-cos(a),-sin(a),0.))
            h = r*(.024+.47*sin(pi*t)**1.28)
            rings.append([u*(r+h*k)+w*h*Z for k,w in
                          ((-.99,-.16),(-.71,-.49),(.21,-.46),(.36,.14),(-.04,.57),(-.92,.28))])
        self.piece(rings,lambda j,i,p:(BRONZE,HONEY,GILT,LIGHT,GILT,HONEY)[i],BRASS,'moon')
        self.arrow(0.,.53*r,0.,.28*r,LIGHT,LAMP)
        self.place = V


def basin(g):
    def ledge(levels,n,mat,part):
        g.tiers([(0,y,-4.,x,z) for y,x,z,c in levels],n,
                [c for y,x,z,c in levels],mat,part,phase=pi/n)
    ledge([(-42.61,48.,26.,GREY),(-29.91,64.,35.01,MAUVE),(-13.72,87.31,46.34,GREY),
           (-6.6,95.,53.21,SAND),(-2.3,99.7,55.97,CREAM),(6.41,95.87,54.52,MAUVE),
           (14.38,92.52,52.04,CREAM),(17.76,94.66,54.78,MOON),(20.01,101.14,59.53,GREY),
           (21.72,102.36,60.32,SAND),(23.01,102.91,60.68,CREAM)],36,STONE,'flying island')
    ledge([(23.,82.,37.31,GREY),(26.11,79.,36.79,MAUVE),(43.91,77.,35.84,CREAM),
           (46.8,84.,39.79,SAND)],32,STONE,'heart')
    ledge([(43.98,91.3,51.81,GREY),(46.3,96.1,55.7,SAND),(47.51,101.9,61.1,MOON),
           (48.42,102.14,61.64,TEAL),(49.27,101.91,61.4,HONEY),(50.48,101.3,60.9,CREAM)],
          36,IVORY,'crown gallery')
    for y,w,d in ((-.72,99.7,56.5),(20.8,102.94,60.82),(47.77,102.73,62.13)):
        ledge([(y-.32,w,d,BRONZE),(y,w+.32,d+.42,GILT),(y+.38,w,d,HONEY)],
              36,BRASS,'gilded belt')
    for j in range(18):
        a = tau*(j+.5)/18
        x,z = 96.12*sin(a),55.09*cos(a)-4.
        g.turn(x,z,[(22.51,4.22,SAND),(23.64,4.44,CREAM),(24.12,3.92,HONEY),
                    (26.21,2.83,MOON),(32.58,2.19,CREAM),(36.84,2.42,MOON),
                    (38.66,3.11,SAND),(39.94,3.84,CREAM),(45.8,4.21,GREY)],
               9,STONE,'pillar')
        for h,r in ((25.89,3.1),(37.38,2.78)):
            g.turn(x,z,[(h-.62,r,HONEY),(h-.27,r+.22,GILT),(h+.11,r+.12,BRONZE),
                        (h+.32,r+.03,HONEY)],9,BRASS,'drum moulding')
        if j in (1,3,5,7,10,12,14,16):
            # The long ivory cutwaters curl inward beneath the arcade.
            u = V((sin(a),0,cos(a)))
            v = Y.cross(u)
            profile = [(x*.71,-26.,z*.64),(x*.89,-12.1,z*.88),
                       (x*1.04,1.3,z*1.03),(x*1.04,18.11,z*1.04),(x,23.4,z)]
            rings = []
            for i,p in enumerate(profile):
                w = (.97,4.43,6.71,3.11,4.35)[i]
                rings.append([V(p)+w*(u*h+v*k) for h,k in
                              ((-1.,-.6),(.61,-1.),(1.34,0.),(.61,1.),(-1.,.6))])
            g.piece(rings,lambda j,i,p:(GREY,MOON,SAND,CREAM,MAUVE)[i],IVORY,'cutwater')
            g.tube([r[2] for r in rings],.56,GILT,BRASS,6,'cutwater keel')
    for i in range(18):
        a = tau*i/18
        tangent = V((96.12*cos(a),0,-55.09*sin(a)))
        normal = tangent.normalized().cross(Y)
        c = V((96.12*sin(a),0,55.09*cos(a)))*cos(pi/18)-4.*Z
        g.place = lambda p:c+tangent.normalized()*p[0]+Y*p[1]+normal*p[2]
        arcade(g,tangent.length*sin(pi/18),i)
    g.place = V


def arcade(g,r,idx):
    # A full depth vault with a coffer and raised moulding in each bay.
    rows = []
    for j in range(15):
        a = pi*j/14
        h = 34.93+9.15*sin(a)
        x = r*cos(a)
        rows.append([(x,h,-4.6),(x,h,.19),(x,h+.55,1.14),(x,h+.51,2.11),
                     (x,h,2.64),(x,h+.36,3.1),(x,47.04,3.41),(x,47.08,-4.81)])
    g.piece(rows,lambda j,i,p:(GREY,CREAM,MAUVE,TEAL,CREAM,MOON,SAND,MAUVE)[i],
            IVORY,'coffered arch')
    g.tube([r[5] for r in rows],.39,HONEY,BRASS,5,'vault bead')
    for s in SIDES:
        g.panel([(s*r*.38,46.64),(s*r*.93,46.64),(s*r*.93,40.44),
                 (s*r*.69,43.43),(s*r*.49,44.73)],3.14,.55,TEAL,ENAMEL,'spandrel')
        g.leaf((s*r*.49,46.22,3.46),(s*r*.86,42.49,3.51),.84,.42,GILT)
    g.arrow(0.,45.57,3.67,1.51,GILT if idx%2 else LIGHT,BRASS)
    g.beam((-r-.61,54.14,1.56),(r+.61,54.14,1.56),.76,.81,MOON,STONE,'rail')
    g.beam((-r-.61,54.61,1.56),(r+.61,54.61,1.56),.27,.49,GILT,BRASS,'rail top')
    for j in range(5):
        x = r*(.4*j-1.)
        g.turn(x,1.56,[(50.42,.73,SAND),(51.23,.63,MOON),(53.81,.49,CREAM),
                       (54.31,.68,MOON)],5,STONE,'baluster')


def lancets(g,x,z,r,bottom,h,n,phase=0.,omit=()):
    # Paired mullions, individual plaster reveals, and amber glass set back
    # from the outer arch. The pointed crowns meet in a wide stone impost.
    for i in range(n):
        if i in omit:
            continue
        a = phase+tau*i/n
        width = r*sin(pi/n)*.62
        g.wall((x+r*cos(pi/n)*sin(a),bottom,z+r*cos(pi/n)*cos(a)),a)
        w = width
        arc = [(-w,0.),(-w,h*.69),(-.78*w,h*.82),(-.38*w,h*.91),
               (0.,h),(.38*w,h*.91),(.78*w,h*.82),(w,h*.69),(w,0.)]
        g.panel(arc,.33,.91,MANGO if i%4 else LIGHT,LAMP,'lantern glass')
        g.tube([(u,t,.96) for u,t in arc],.57,BRONZE,BRASS,4,'window arch')
        g.box(0,h*.48,1.02,.43,h*.92,.39,TEAL,ENAMEL,'mullion')
        g.box(0,h*.61,.97,2.*w,.51,.43,HONEY,BRASS,'transom')
        g.box(0,.28,.86,2.*w+1.37,.91,1.72,CREAM,STONE,'sill')
        g.box(-w*1.43,h*.54,.67,.91,1.16*h,1.03,SAND,STONE,'half column')
        g.place = V


def dome(g,x,y,z,r,h,n):
    profile = ((0.,.94,INDIGO),(.06,1.,TEAL),(.19,1.01,AZURE),(.43,.91,JADE),
               (.61,.76,TEAL),(.72,.57,TURQUOISE),(.84,.32,TEAL),(.96,.13,JADE),(1.,.08,GILT))
    rings = []
    for t,q,c in profile:
        row = []
        for i in range(n*3):
            a = i*tau/(n*3)
            f = r*q*(1.-.025*cos(a*n))
            row.append((x+f*sin(a),y+t*h,z+f*cos(a)))
        rings.append(row)
    g.piece(rings,lambda j,i,p:tone(profile[j][2],.89+.16*sin(i*2.11)),ENAMEL,'fluted dome',True)
    for i in range(n):
        g.tube([row[i*3] for row in rings],
               [r*(.027-.017*t) for t,q,c in profile],GILT if i%3==0 else PALE,
               BRASS if i%3==0 else IVORY,5,'meridian')
    g.turn(x,z,[(y-1.4,r*.93,BRONZE),(y-.5,r*1.01,HONEY),(y+.06,r*1.03,GILT),
                (y+.43,r*.99,LIGHT)],n*2,BRASS,'dome rim')


def keep(g):
    # The clock barrel broadens below the roof. Set back a second lantern
    # and a high crescent, then step the two smaller domes down to the east.
    x,z = -10.,-13.
    g.turn(x,z,[(44.6,46.,MAUVE),(52.1,45.31,MOON),(54.,43.81,CREAM),
                (57.21,40.03,SAND),(110.03,40.,MOON),(111.87,42.47,MAUVE),
                (113.61,43.64,CREAM),(116.04,40.31,SAND),(129.31,40.,MOON),
                (130.92,44.32,SAND),(132.62,44.41,CREAM)],20,STONE,'royal drum')
    lancets(g,x,z,40.,64.41,35.8,20,pi/20,(15,16,17,18,19))
    lancets(g,x,z,40.,116.69,11.52,20,pi/20)
    for h,r in ((52.16,45.31),(112.64,43.91),(130.74,44.1)):
        g.turn(x,z,[(h-.61,r,BRONZE),(h-.23,r+1.12,HONEY),
                    (h+.39,r+1.21,GILT),(h+.67,r,LIGHT)],32,BRASS,'keep casing')
    dome(g,x,132.39,z,45.01,47.03,20)
    g.turn(x,z,[(168.01,17.16,SAND),(173.74,17.6,MOON),(176.11,15.46,HONEY),
                (177.04,16.42,GILT),(178.71,14.1,CREAM),(193.41,13.42,MOON),
                (194.19,15.1,BRONZE)],12,IVORY,'lantern base')
    lancets(g,x,z,13.94,179.46,12.81,12,pi/12)
    dome(g,x,194.41,z,15.4,12.9,10)
    g.turn(x,z,[(205.54,3.31,BRONZE),(206.83,2.63,LIGHT),(208.29,1.31,GILT),
                (210.47,.64,HONEY)],10,BRASS,'socket')
    g.moon(x,216.37,z,7.24,-.45)
    for x,z,r,y,n in ((53.,-21.,30.46,98.7,14),(29.71,28.41,23.47,75.14,10)):
        g.turn(x,z,[(44.83,r*1.13,GREY),(52.3,r*1.1,SAND),(56.62,r,MOON),
                    (y-5.59,r,CREAM),(y-4.31,r*1.09,MAUVE),(y-2.09,r*1.06,MOON),
                    (y,r*1.04,SAND)],n,IVORY,'twin observatory')
        lancets(g,x,z,r,57.93,y-65.2,n,pi/n)
        dome(g,x,y,z,r*1.13,r*1.04,n)
        h = y+r*1.04
        g.turn(x,z,[(h-3.19,r*.35,BRONZE),(h,r*.34,GILT),(h+.77,r*.28,MOON),
                    (h+5.61,r*.27,CREAM)],12,STONE,'cupola base')
        dome(g,x,h+5.72,z,r*.34,r*.37,8)
        g.moon(x,h+6.04+r*.37+4.81,z,4.63,-.74)


def conch(g,x,y,z,r,h,s):
    # Flared lip and tapering corkscrew shell. The centre of each whorl
    # migrates independently towards the tip rather than sharing a cone axis.
    def p(t,a):
        shift = .39*t*t*s
        wave = .051*sin(3*a+.73+t*3.6)-.037*cos(8*a-.85)
        taper = (1.-t)**.86+.046+.096*sin(t*6.*pi+.3)*(1.-t)
        d = r*(1.+wave)*taper
        return V((x+r*shift+cos(a)*d,y+t*h,z+r*.16*t+sin(a)*d))
    rings = [[p(j/22,tau*i/22) for i in range(22)] for j in range(23)]
    palette = (PALE,CREAM,MOON,SAND,CREAM,MOON)
    g.piece(rings,lambda j,i,q:tone(palette[(i+j*2)%6],.93+.07*cos(i+.4*j)),
            IVORY,'conch shell',True)
    for j in range(3):
        spiral = [p(i/55.,tau*j/3.+s*5.*pi*i/55.) for i in range(56)]
        g.tube(spiral,[.27+r*.051*(1.-i/55.) for i in range(56)],
               GILT if not j else TEAL,BRASS if not j else ENAMEL,5,'nautilus seam')
    for j in range(7):
        a = tau*j/7
        g.tube([p(i/14.,a+s*.74*i/14.) for i in range(12)],
               [.51-.026*i for i in range(12)],HONEY,BRASS,4,'rib')
    g.turn(x,z,[(y-2.,r*.9,BRONZE),(y,r*1.13,TEAL),(y+.77,r*1.14,GILT),
                (y+1.06,r*1.09,LIGHT)],20,ENAMEL,'conch lip')


def turrets(g):
    # The three observatories project beyond the island. Their tapering
    # brackets reach down and in toward the terraces, leaving air below.
    for i,(x,z,r,y,h,ax,az) in enumerate(((-99.6,-21.11,20.47,57.62,39.83,-68.,-9.),
                                          (-53.63,-56.37,17.93,131.17,43.92,-37.,-31.),
                                          (98.61,19.47,22.41,96.38,46.32,65.42,11.51))):
        s = 1 if x>0 else -1
        base = y-(51.2 if i==1 else 37.31)
        a,b = V((ax,base-40.71,az)),V((x,base,z))
        q = V((x-ax,0,z-az)).normalized()
        v = Y.cross(q)
        g.tiers([(*a,r*.23,r*.21),(*a.lerp(b,.46),r*.51,r*.46),
                 (*a.lerp(b,.79),r*.79,r*.71),(*b,r*.98,r*.94)],
                11,[GREY,MAUVE,SAND,CREAM],STONE,'bracket')
        for k in (-1,0,1):
            reach = b+q*r*.69+v*k*r*.53
            path = [a+q*r*.29,a.lerp(b,.31)+q*r*.61+v*k*r*.21,
                    b-Y*8.9+q*r*.54+v*k*r*.39,reach]
            g.tube(path,[1.63,2.87,3.18,2.66],CREAM,IVORY,6,'flying brace')
            g.tube([p+q*2.94 for p in path],.51,GILT,BRASS,4,'brace gilding')
        g.turn(x,z,[(base-1.06,r*.98,MAUVE),(base+1.86,r*1.05,CREAM),
                    (base+4.14,r*.94,SAND),(base+6.12,r*.81,MOON),
                    (y-9.27,r*.81,CREAM),(y-6.7,r*.89,MAUVE),
                    (y-4.46,r*.96,TEAL),(y-1.37,r,MOON),(y,r,SAND)],
               10,IVORY,'conch gallery')
        lancets(g,x,z,r*.81,base+9.1,y-base-19.82,10,pi/10)
        conch(g,x,y,z,r,h,s)


def clock(g):
    g.wall(CLOCK,BEARING)
    # The bronze drum is inset far enough that the outer moulding meets the
    # round wall. The deep indigo clock face carries two independent scales.
    g.tube([(0,0,-16.1),(0,0,-2.1),(0,0,-.37)],[28.84,32.03,31.68],
           BRONZE,BRASS,48,'clock drum')
    g.tube([(0,0,-.54),(0,0,.05)],30.47,NIGHT,ENAMEL,56,'dial')
    for r,d,c,slot in ((31.27,1.72,GILT,BRASS),(29.46,.47,TEAL,ENAMEL),
                       (28.64,.37,LIGHT,LAMP),(23.13,.39,HONEY,BRASS),
                       (21.34,.63,TURQUOISE,ENAMEL),(17.37,.27,PALE,ENAMEL),
                       (9.67,.41,HONEY,BRASS)):
        g.torc((0,0,.4),X,Y,r,d,c,slot,52,'tide dial')
    for i in range(60):
        a = tau*i/60.
        v = V((cos(a),sin(a),0.))
        if i%5:
            g.beam(v*25.83+Z*.71,v*27.59+Z*.71,.44,.66,HONEY,BRASS,'tick')
        else:
            g.leaf(v*22.94+Z*.85,v*27.94+Z*.85,1.48,.53,GILT,BRASS,Z,'hour')
            g.disk(v*31.17+Z*1.44,Z,1.42,1.42,.93,BRONZE,BRASS,'hour bezel',8)
            g.disk(v*31.17+Z*2.18,Z,.93,.93,.63,LIGHT,LAMP,'hour light',7)
            g.leaf(v*10.1+Z*.22,v*20.11+Z*.34,1.22,.38,AZURE,ENAMEL,Z,'wind rose')
    for s in SIDES:
        for i in range(12):
            a = .24+i*.47
            r = 13.86+s*4.71*cos(i*3.73)
            g.arrow(r*sin(a),r*cos(a),.94,.44+.29*sin(1.84*i+s),LIGHT,LAMP)
    # Feathered hands and counterweights, held off the dial on two planes.
    for a,length,h in ((.81,24.21,2.13),(2.74,18.71,3.81)):
        v = V((cos(a),sin(a),0.))
        u = Z.cross(v)
        p = Z*h
        g.beam(p-v*7.91,p+v*length*.76,1.29,1.11,GILT,BRASS,'hand')
        g.leaf(p+v*4.14,p+v*length,2.01,.91,LIGHT,BRASS,Z,'gold pointer')
        g.leaf(p+v*7.14+Z*.96,p+v*length*.89+Z*.39,.8,.52,TEAL,ENAMEL,Z,'inlaid point')
        g.disk(p-v*7.76,Z,2.04,2.04,.84,HONEY,BRASS,'hand weight',10)
        for s in SIDES:
            for j in range(3):
                t = 6.07+2.11*j
                g.leaf(p+v*t,p+v*(t-3.62)+s*u*(4.16-j*.39),.71,.37,GILT)
    for j in range(12):
        v = V((cos(tau*j/12),sin(tau*j/12),0))
        g.leaf(Z*4.1,Z*4.6+v*6.64,1.02,.57,HONEY if j%2 else GILT)
    g.disk(Z*4.7,Z,4.2,4.2,1.61,BRONZE,BRASS,'hub',16)
    g.disk(Z*5.92,Z,3.01,3.01,1.66,LIGHT,LAMP,'second sun',16)
    for s in SIDES:
        # Outward swept gold feathers and small blue crescents support the
        # dial at its waist without interrupting the legible outer silhouette.
        for j in range(5):
            p = V((s*(29.91-j*.58),1.61-3.21*j,1.41))
            q = V((s*(43.49-2.41*j),11.74-5.93*j,-4.42))
            g.leaf(p,q,2.19,1.57,CREAM,IVORY,Z,'dial wing')
            g.tube([p+Z*1.61,q+Z*.29],[.56,.11],GILT,BRASS,6,'quill')
        arc = []
        for j in range(18):
            a = j*.52
            r = 6.41-.286*j
            arc.append((s*(28.43+r*sin(a)),-16.18-r*cos(a),.97))
        g.tube(arc,[.91-.034*j for j in range(18)],GILT,BRASS,6,'scroll')
    g.place = V


def prow(g):
    # The curved beak extends past the green ledge. Its deep flared ribs
    # and carved underside are deliberately visible before the steep climb.
    g.wall((-18.,0.,38.17),-.58)
    # Longitudinal station, beam, upper edge, keel.
    plan = [(-17.,23.7,21.4,-31.4),(-8.41,26.8,22.21,-40.6),
            (1.01,26.33,22.29,-46.21),(7.84,25.91,22.57,-41.3),
            (14.17,24.07,22.93,-31.22),(20.31,21.41,23.21,-19.19),
            (26.62,18.38,23.76,-7.03),(31.63,14.67,24.56,4.71),
            (37.12,11.31,25.23,13.72),(42.37,8.27,26.83,19.45),
            (47.91,5.18,29.87,24.91),(51.71,1.87,34.45,30.03)]
    hull = []
    for z,w,h,k in plan:
        hull.append([(u*w,k+t*(h-k),z) for u,t in
                    ((0.,0.),(.46,.19),(.73,.49),(.94,.81),(1.,.94),(.98,1.),
                     (-.98,1.),(-1.,.94),(-.94,.81),(-.73,.49),(-.46,.19))])
    paint = (MAUVE,CREAM,TEAL,JADE,HONEY,MOON,MOON,HONEY,JADE,TEAL,CREAM)
    g.piece(hull,lambda j,i,p:paint[i],IVORY,'swept prow')
    for s in SIDES:
        for i,r,c,slot in ((1,.87,MOON,IVORY),(2,.91,GILT,BRASS),(3,.46,GILT,BRASS),
                            (4,1.1,BRONZE,BRASS),(5,.58,LIGHT,BRASS)):
            g.tube([row[s*i] for row in hull],[r*(1.-j*.036) for j in range(len(plan))],
                   c,slot,7,'keel chine')
        for j in range(2,10):
            z,w,h,k = plan[j]
            a = V(hull[j][s*2])
            b = V(hull[j][s*4])
            c = V(hull[j+1][s*3])
            g.tube([a,(a+c)*.5+s*X*1.07,c,b],[.41,.72,.64,.19],
                   HONEY,BRASS,6,'cheek filigree')
            g.leaf(a+Y*1.36,c+X*s*.57,1.59,.91,PALE,ENAMEL,X*s,'scale')
            # Giant cut-stone braces follow the keel up the front of the hull.
            row = [V(hull[j][s*t])+X*s*.17 for t in (0,1,2)]
            g.tube(row,[1.41,1.91,1.2],MOON,IVORY,7,'hull rib')
        for j in range(2,8):
            z,w,h,k = plan[j]
            x = s*w*.93
            g.turn(x,z,[(h-.46,.73,SAND),(h+.84,.92,CREAM),(h+3.7,.43,MOON),
                        (h+4.66,.81,GILT),(h+6.27,.09,LIGHT)],8,IVORY,'prow rail')
        g.tube([(s*w*.93,h+4.09,z) for z,w,h,k in plan[2:10]],.46,GILT,BRASS,6,'hand rail')
        # A hooded falcon peers over the amber stem head.
        g.disk((s*8.94,26.87,39.77),s*X,2.67,2.21,1.16,BRONZE,BRASS,'figurehead',10)
        g.disk((s*9.64,26.97,39.94),s*X,1.59,1.29,.74,LIGHT,LAMP,'figurehead eye',8)
        g.disk((s*10.23,26.97,40.31),s*X,.71,.83,.37,NIGHT,ENAMEL,'eye centre',8)
        g.tube([(s*15.36,23.31,31.24),(s*10.43,29.21,38.77),
                (s*5.71,29.64,44.61),(s*1.1,34.21,51.39)],
               [1.44,1.11,.84,.46],GILT,BRASS,6,'brow')
        for j in range(4):
            p = (s*(8.07+j*1.23),25.41-j*2.27,41.37-j*2.3)
            q = (s*(18.61+j*1.82),27.33-j*3.91,27.61-j*4.32)
            g.leaf(p,q,2.16,1.23,MOON,IVORY,X*s,'flight feather')
    g.tube([(0.,31.11,44.92),(0.,34.63,49.36),(0.,35.7,52.16),(0.,33.71,54.17)],
           [2.33,1.76,1.23,.21],GILT,BRASS,9,'hook')
    g.place = V


def pennon(g,p,a,w,h,seed):
    g.wall(p,a)
    g.tube([(-w*1.34,0.,0.),(w*1.34,0.,0.)],.54,HONEY,BRASS,7,'banner rod')
    for s in SIDES:
        g.disk((s*w*1.27,0.,.06),s*X,1.37,1.37,.86,GILT,BRASS,'pike almond',7)
        g.tube([(s*w,0.,.17),(s*.3*w,3.14,-3.71)],.26,BRONZE,BRASS,5,'rope')
    def surface(t,u):
        f = sin(pi*t)
        x = w*(u+.16*f*sin(7.54*t+seed)+.49*t**3)
        y = -h*t+.13*h*(1.-abs(u))*t**9
        z = f*(3.91+1.47*sin(3.*pi*t))+.73*sin(u*pi*1.76+t*5.31+seed)+2.7*t**3
        return V((x,y,z))
    rings = []
    for i in range(22):
        face = [surface(i/21,j*.25-1.) for j in range(9)]
        rings.append(face+[q-Z*.3 for q in reversed(face)])
    color = (GILT,MANGO,ORANGE,FLAME,RUBY,FLAME,ORANGE,MANGO,GILT)
    g.piece(rings,lambda j,i,q:tone(color[min(i,17-i)],.87+.15*cos(j*.71+seed)),
            SILK,'storm banner')
    for s in SIDES:
        g.tube([surface(j/21,s)+Z*.09 for j in range(22)],.18,GILT,BRASS,5,'banner hem')
    # The gold crescent and embroidered star follow the folded banner.
    points = []
    for j in range(20):
        t = -.22*pi+j*1.44*pi/19
        points.append(surface(.38+.08*sin(t),.68*cos(t))+Z*.31)
    g.tube(points,[.19+.63*sin(j*pi/19) for j in range(20)],LIGHT,SILK,5,'moon thread')
    x,y,z = surface(.34,0.)
    g.arrow(x,y,z+.61,w*.38,LIGHT,SILK)
    g.place = V


def standards(g):
    for i,a in enumerate((-1.86,.09,2.23,3.53)):
        pennon(g,(-10.+44.91*sin(a),128.71,-13.+44.91*cos(a)),a,5.91,69.64,1.31*i)
    for x,z,a in ((-81.,32.,-.81),(69.3,41.91,.51),(14.71,-63.43,2.89)):
        pennon(g,(x,46.74,z),a,6.29,57.71,a*.73)


def flying_arms(g):
    # Long winged buttresses rise from the lower tier. The gilded inner
    # curves separate from the wall, leaving slices of sky between the ribs.
    for a in (-2.14,-1.94,.19,.74,1.67,2.58):
        u = V((sin(a),0,cos(a)))
        v = Y.cross(u)
        mid = V((-10.,0.,-13.))
        path = ((50.37,66.31,6.9),(62.72,63.2,5.41),(77.61,57.31,4.41),
                (86.91,52.37,3.82),(95.42,46.17,3.91),(107.12,40.21,2.72))
        rings = []
        for y,r,w in path:
            rings.append([mid+Y*y+u*(r+w*t)+v*(k*w) for t,k in
                          ((-.96,-.44),(-.32,-.79),(.81,-.53),(1.41,.0),
                           (.81,.53),(-.32,.79),(-.96,.44))])
        g.piece(rings,lambda i,j,p:(MAUVE,TEAL,CREAM,MOON,CREAM,TEAL,MAUVE)[j],
                IVORY,'great brace')
        for j in (1,3,5):
            g.tube([row[j] for row in rings],.47,GILT,BRASS,5,'wing spar')
        for k in range(5):
            p = rings[k][3]
            q = rings[k+1][3]+u*(9.64-1.41*k)+Y*7.19
            g.leaf(p,q,2.54,1.46,CREAM,IVORY,v,'quill')
            g.tube([p+1.12*v,q],[.47,.13],HONEY,BRASS,5,'gold tip')


def lamps(g):
    # Suspended between the stone pillars, these warm points of light break
    # up the otherwise dark underside as the rider climbs out of the cloud.
    for i in range(18):
        if i in (7,8,9,10,11):
            continue
        a = tau*i/18
        x,z = 92.11*sin(a),52.31*cos(a)-4.
        g.turn(x,z,[(29.31,.24,BRONZE),(30.31,1.02,GILT),(31.41,1.64,HONEY),
                    (32.1,1.61,LIGHT),(35.41,1.02,HONEY),(36.01,.33,GILT),
                    (46.87,.19,BRONZE)],8,BRASS,'lantern hook')
        g.turn(x,z,[(31.87,1.13,MANGO),(32.31,1.71,ORANGE),(33.62,2.04,LIGHT),
                    (35.31,1.56,LIGHT),(35.64,1.02,MANGO)],8,LAMP,'hanging fire')


def audit(path,total,sections,parts):
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(f.read(length))
    assert len(scene['meshes'])==len(scene['nodes'])==1
    draws = scene['meshes'][0]['primitives']
    assert len(draws)==6 and 'images' not in scene
    assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in draws)
    tris = [scene['accessors'][p['indices']]['count']//3 for p in draws]
    assert sum(tris)==total<=106000
    coords = [scene['accessors'][p['attributes']['POSITION']] for p in draws]
    low = [min(p['min'][i] for p in coords) for i in range(3)]
    high = [max(p['max'][i] for p in coords) for i in range(3)]
    print('Y-up bounds',low,high,flush=True)
    assert max(abs(low[0]),abs(high[0]))<=134.
    assert max(abs(low[2]),abs(high[2]))<=86.
    assert low[1]>=-48. and 222.<=high[1]<=224.
    assert parts['conch shell']==3 and parts['storm banner']==7
    return dict(file=path.name,bytes=size,min=low,max=high,triangles=total,
                draws=len(draws),triangles_by_draw=tris,sections=sections,parts=dict(parts),
                clock_center=list(CLOCK),clock_normal=[sin(BEARING),0.,cos(BEARING)])


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Court('Aerie of the Tide Clock')
    sections,total = {},0
    for sculpt in (basin,keep,turrets,clock,prow,standards,flying_arms,lamps):
        first = len(g.faces)
        sculpt(g)
        sections[sculpt.__name__] = sum(len(face)-2 for face in g.faces[first:])
        total += sections[sculpt.__name__]
        print(sculpt.__name__,sections[sculpt.__name__],'cumulative',total,flush=True)
    assert total<=106000
    mats = [material('Storm limestone',.77,.0,(.014,.011,.016)),
            material('Celestial brass',.27,.47,(.083,.026,.003)),
            material('Carved mother of pearl',.44,.069,(.026,.016,.011)),
            material('Maritime enamel',.32,.13,(.001,.011,.027)),
            material('Storm silk',.67,.019,(.087,.013,.003)),
            material('Tidal lamps',.3,.0,(1.22,.41,.073))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/'citadel.glb'
    painted_glb(obj,path)
    report = audit(path,total,sections,g.parts)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_citadel.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS Aerie of the Tide Clock',total,'triangles',flush=True)


if __name__ == '__main__':
    main()
