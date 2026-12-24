"""Pavilion of the three reflected lotuses.

Original models and painted relief for the first water gate of Moonlit City.
Local game axes are +Y up, +Z towards the incoming camera. The long eaves
run east to west. Run tools/world_tour_blender.ps1 -Model lantern_hall.
"""
import json
from math import pi, tau, cos, sin, hypot
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, material, tone, X, Y, Z
from tour_paint import painted_glb

ART = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_hall'
STONE, METAL, TIMBER, TILE, COLOR, FLAME, PAPER = range(7)
CHALK, PEARL, SHALE, QUARTZ, SLATE = 'fff2d4','e0d4d2','aa9dae','d8c5bf','5e5e7a'
CINNABAR, RED, CARMINE, PORT, BLACK = 'eb5333','b42a2c','8c2335','5a1429','2b1630'
SUN, GILT, BRONZE, BROWN = 'ffdd69','f1a433','af5831','643747'
VIRIDIAN, JADE, LEAF, AQUA = '146262','188777','39ba8c','7fe7be'
SAPPHIRE, GREEN, INDIGO, BLUE = '214773','216041','181e48','277cc5'
PINK, ROSE, SALMON, WHITE = 'ffac93','ec3761','f87652','fff4c4'
INK, CYAN, TEAL, CELADON = '101f3d','4bb4b6','145668','238491'
SIDES = (-1,1)
AISLES = (-31.5,-10.5,10.5,31.5)


class Hall(Carving):
    def front(self,x,y,z,sign=1):
        self.place = lambda p: V((x+p[0]*sign,y+p[1],z+p[2]*sign))

    def soffit(self,x,y,z):
        self.place = lambda p: V((x+p[0],y-p[2],z+p[1]))

    def panel(self,outline,z,d,c,mat=TIMBER,part='joinery'):
        rings = [[(x,y,f) for x,y in outline] for f in (z-d/2,z+d/2)]
        self.piece(rings,lambda j,i,p:tone(c,1. if j else .74),mat,part)

    def box(self,x,y,z,w,h,d,c,mat=TIMBER,part='joinery'):
        self.panel([(x+w*a,y+h*b) for a,b in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],
                   z,d,c,mat,part)

    def beam(self,a,b,w,d,c,mat=TIMBER,part='painted timber'):
        axis = (V(b)-V(a)).normalized()
        u = axis.cross(Z if abs(axis.z)<.97 else X).normalized()
        v = axis.cross(u)
        rings = [[V(p)+w*i*u+d*k*v for i,k in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
                 for p in (a,b)]
        self.piece(rings,lambda j,i,p:tone(c,(.76,1.,1.12,.89)[i]),mat,part)

    def turn(self,x,z,profile,n,slot,part,smooth=False):
        self.tiers([(x,y,z,r,r) for y,r,c in profile],n,[c for y,r,c in profile],
                   slot,part,phase=pi/n,smooth=smooth)

    def petal(self,p,q,width,depth,c,mat=COLOR,part='painted lotus'):
        origin,tip = V(p),V(q)
        axis = tip-origin
        side = Z.cross(axis).normalized()
        rings = []
        for t,f in ((0.,.11),(.46,1.),(.76,.69),(1.,.065)):
            mid = origin+axis*t
            rings.append([mid+width*u*f*side+depth*v*f*Z
                          for u,v in ((-1.,0.),(0.,1.),(1.,0.),(0.,-.34))])
        self.piece(rings,lambda j,i,p:tone(c,(.59,.86,1.14,1.22)[j]),mat,part)

    def bud(self,x,y,z,r,count=8,c=CINNABAR,mat=COLOR,part='blossom'):
        for j in range(count):
            a = j*tau/count
            self.petal((x,y,z),(x+r*cos(a),y+r*sin(a),z+.05),r*.25,r*.16,
                       c if j%2 else GILT,mat,part)
        self.disk((x,y,z+.12*r),Z,.24*r,.24*r,.16*r,SUN,METAL,part,8)


def bases(g):
    for sign in SIDES:
        x = 75.15*sign
        for y,w,h,d,c in ((.6,61.7,6.4,72.6,SLATE),(3.16,62.4,1.27,73.3,SHALE),
                          (3.99,61.6,.86,72.1,PEARL)):
            g.box(x,y,0,w,h,d,c,STONE,'stone quay')
        for face in SIDES:
            g.front(x,0,36.34*face,face)
            for k in range(7):
                g.box((k-3)*8.64,1.22,0,8.48,2.76,.52,QUARTZ if k%2 else SHALE,
                      STONE,'ashlar')
            g.place = V


def stone_lotus(g,x,z,r,y):
    # Individual white petals rise from a double carved moulding.
    for j in range(12):
        a = j*tau/12
        axis = V((cos(a),0,sin(a)))
        side = Y.cross(axis)
        rings = []
        for h,k,w,d in ((0.,.64,.19,.11),(.29,.89,.29,.19),(.65,.95,.21,.11),
                        (.98 if j%2 else .82,.87,.018,.025)):
            p = V((x,y+h*r,z))+axis*(k*r)
            rings.append([p+r*(side*u*w+axis*v*d) for u,v in
                          ((-1.,0.),(0.,1.),(1.,0.),(0.,-.7))])
        g.piece(rings,lambda i,k,p:(SHALE,QUARTZ,PEARL,CHALK)[i],
                STONE,'carved stone petal')


def column(g,x,z,inner=False):
    r = 3.45 if inner else 2.31
    if inner:
        g.box(x,3.,z,13.8,9.67,13.7,SHALE,STONE,'pier')
        g.box(x,7.23,z,14.28,1.21,14.17,PEARL,STONE,'pier')
        g.turn(x,z,[(7.66,6.12,SLATE),(8.19,6.74,SHALE),(8.73,6.49,CHALK),
                    (9.03,5.74,QUARTZ),(9.88,6.13,PEARL),(10.32,5.56,SHALE)],
               16,STONE,'cloud moulding')
        stone_lotus(g,x,z,5.38,9.89)
        # Stone peonies face the incoming boat channel, not the side streets.
        if abs(z)>20.:
            s = 1 if z>0 else -1
            g.front(x,4.03,z+6.96*s,s)
            g.bud(0,0,.13,2.83,8,CHALK,STONE,'pier rosette')
            for k in SIDES:
                points = [(k*(3.86+1.4*t*cos(a)),.09+1.86*t*sin(a),.15)
                          for a,t in ((i*.49,1.49-i*.095) for i in range(15))]
                g.tube(points,.23,PEARL,STONE,5,'stone cloud')
            g.place = V
        top = 79.47
    else:
        g.turn(x,z,[(4.2,3.98,SHALE),(5.29,4.27,PEARL),(5.8,3.4,SLATE),
                    (7.13,3.82,QUARTZ),(8.61,3.,PEARL)],10,STONE,'outer lotus')
        top = 68.97
    g.turn(x,z,[(7.31,r*1.04,PORT),(13.3,r,RED),(24.1,r*.97,CINNABAR),
                (40.,r*.92,CARMINE),(51.,r*.9,PORT),(57.4,r*.89,RED),
                (top-4.,r*.81,CINNABAR),(top,r*.8,PORT)],
           16 if inner else 10,TIMBER,'red lacquer',True)
    for h in (15.18 if inner else 9.02,43.03,top-4.4):
        t = r*(.9 if h>40 else 1.)
        g.turn(x,z,[(h-.33,t*1.08,GILT),(h-.14,t*1.1,SUN),(h+.03,t*1.09,JADE),
                    (h+.62,t*1.07,VIRIDIAN),(h+.77,t*1.09,GILT)],
               12 if inner else 8,COLOR,'pillar band')
    for h in (44.92,top-2.49):
        g.box(x,h,z,r*2.18,2.4,r*2.13,VIRIDIAN,TIMBER,'capital')
        g.box(x,h+1.39,z,r*2.45,.69,r*2.45,RED,TIMBER,'capital')
        g.box(x,h+2.43,z,r*2.76,1.42,r*2.7,JADE,TIMBER,'capital')
        if inner:
            # Cantilevered arms support each level, with a scalloped edge.
            for k in SIDES:
                g.front(x,h,z+k*3.71,k)
                outline = [(-9.02,2.96),(-8.41,.71),(-6.74,.44),(-5.88,-.34),
                           (-4.91,-.1),(-3.54,-1.24),(3.54,-1.24),(4.91,-.1),
                           (5.88,-.34),(6.74,.44),(8.41,.71),(9.02,2.96)]
                g.panel(outline,0,1.58,INDIGO,TIMBER,'lotus bracket')
                for m in SIDES:
                    g.petal((m*1.38,.2,.87),(m*8.2,2.24,.92),.71,.29,GILT)
                    g.petal((m*3.28,.28,.91),(m*5.91,2.17,1.03),.71,.26,LEAF)
                g.panel([(-1.57,.79),(0,-.98),(1.57,.79),(0,2.41)],
                        .95,.35,CINNABAR,COLOR,'diamond')
                g.disk((0,.69,1.2),Z,.71,.74,.25,SUN,METAL,'lotus heart',6)
                g.place = V


def pillars(g):
    bases(g)
    for s in SIDES:
        for z in AISLES:
            column(g,s*52.,z,True)
            g.turn(s*35.6,z,[(51.,1.67,PORT),(57.,1.57,CARMINE),(65.34,1.51,RED),
                             (74.54,1.45,CINNABAR),(78.,1.41,PORT)],12,
                   TIMBER,'high arcade',True)
            for y in (58.46,74.49):
                g.turn(s*35.6,z,[(y-1.,1.83,SUN),(y-.81,1.81,JADE),
                                 (y+.79,1.78,VIRIDIAN),(y+.96,1.86,GILT)],
                       9,COLOR,'arcade band')
        for x in (74.41,100.23):
            for z in (-27.,0.,27.):
                column(g,s*x,z)


def lamp(g,x,y,z,r,ceiling,large=True):
    # A short golden tassel collar and a split silk fringe hang below the
    # separate paper petals. All positions are relative to the flower heart.
    g.front(x,y,z)
    g.tube([(0,r*.6,0),(0,ceiling-y,0)],.13,BRONZE,METAL,5,'silk line')
    g.turn(0,0,[(-r*.4,r*.29,ROSE),(-r*.11,r*.62,PINK),(r*.29,r*.61,WHITE),
                (r*.67,r*.4,WHITE),(r*.89,r*.09,SUN)],
           12 if large else 8,FLAME,'lit core',True)
    for layer in range(2 if large else 1):
        n = 8 if large else 6
        for j in range(n):
            a = (j+.5*layer)*tau/n
            axis,side = V((cos(a),0,sin(a))),V((-sin(a),0,cos(a)))
            rings = []
            for h,q,w,d in ((-.46,.29,.08,.047),(-.089,.67,.31,.12),
                            (.43,.97,.27,.089),(.81,1.03,.018,.012)):
                q *= 1.-.28*layer
                h += (h+.46)*(.22*layer+.05*cos(j*pi))
                p = axis*q+Y*h
                rings.append([(p+side*u*w+axis*v*d)*r
                              for u,v in ((-1.,0.),(0.,1.),(1.,0.),(0.,-.24))])
            g.piece(rings,lambda i,k,p:tone((SUN,WHITE,PINK,ROSE)[i],1. if k else .61),
                    PAPER,'lit paper')
            if not layer:
                path = [row[1]+axis*.026 for row in rings]
                g.tube(path,.038*r,SALMON,COLOR,3,'petal wire')
    g.turn(0,0,[(-r*1.21,r*.12,SUN),(-r*.97,r*.16,BRONZE),(-r*.87,r*.26,SUN),
                (-r*.65,r*.23,GILT),(-r*.6,r*.42,SUN),(-r*.47,r*.54,BRONZE),
                (-r*.33,r*.44,GILT)],9,METAL,'bell')
    for s in SIDES:
        g.tiers([(r*s*.13,-2.38*r,.16*r,.14*r,.13*r),
                 (r*s*.103,-2.24*r,.11*r,.14*r,.11*r),
                 (r*s*.09,-1.31*r,.01*r,.069*r,.068*r),
                 (.073*s*r,-1.17*r,0,.091*r,.069*r)],6,
                [PORT,RED,ROSE,CINNABAR],COLOR,'tassel')
    if large:
        g.turn(0,0,[(-1.52*r,.19*r,BRONZE),(-1.48*r,.197*r,SUN),
                    (-1.36*r,.173*r,GILT)],8,METAL,'silk bead')
    g.place = V


def lights(g):
    for s in SIDES:
        for z in AISLES:
            lamp(g,41.9*s,28.85,z,4.38 if abs(z)>20 else 4.01,46.85)
        for z in (-30.9,30.9):
            lamp(g,44.12*s,71.47,z,4.4,79.16)
        for z in (-26.8,26.8):
            for h in (31.6,63.24):
                lamp(g,86.6*s,h,z,3.16,46.86 if h<50 else 68.51,False)


def striped_fold(g,x,y,z,direction,scale):
    # Dancheong head bands bend back like the teeth of a traditional comb.
    for i,c in enumerate((GILT,JADE,INDIGO,CINNABAR,LEAF,SUN)):
        u = x+direction*scale*i*.61
        pts = [(u+direction*f*scale,y+v*scale,z) for f,v in
               ((0,-2.13),(-.78,-1.68),(-1.31,-.71),(-1.15,.05),
                (-1.31,.72),(-.78,1.68),(0,2.13))]
        g.tube(pts,.29*scale,c,COLOR,4,'comb')


def cloud(g,x,y,z,sx,sy,c):
    pts = []
    for i in range(20):
        t = i/19
        a = 2.27*pi*t-.78
        q = 1.24-t
        pts.append((x+sx*q*cos(a),y+sy*q*sin(a),z))
    g.tube(pts,.128,c,COLOR,4,'cloud scroll')


def lotus_fan(g,x,y,z,w,h,bright=False):
    for i in range(-3,4):
        t = i/3.
        top = h*(1.-.59*t*t)
        g.petal((x,y-.21*h,z),(x+t*w,y+top,z+.14),
                .149*w,.51,(SALMON,PINK,WHITE,PINK)[abs(i)],
                PAPER if bright else COLOR,'lotus fan')
    for s in SIDES:
        g.petal((x,y-.27*h,z),(x+s*w*.82,y-.48*h,z+.09),
                .19*h,.41,AQUA,COLOR,'sepal')
    g.disk((x,y-.21*h,z+.14),Z,w*.169,.17*w,.65,SUN,METAL,'heart',8)


def frieze(g,y,z,s,high):
    g.front(0,y,z*s,s)
    g.box(0,0,0,104.2,5.12,3.94,INDIGO,TIMBER,'transom')
    for k in SIDES:
        g.box(0,k*2.31,2.13,104.61,.39,.44,GILT,COLOR,'edging')
        g.box(0,k*1.94,2.,104.61,.33,.28,CINNABAR,COLOR,'edging')
    if high:
        lotus_fan(g,0,-.58,2.16,8.21,3.78,True)
    else:
        g.bud(0,0,2.16,2.28,8,SALMON)
    for k in SIDES:
        for i in range(2):
            x = k*(12.66+8.86*i)
            cloud(g,x,0,2.16,3.13*k,1.85,SUN if i else AQUA)
            g.petal((x-2.47*k,-1.49,2.19),(x-4.34*k,.7,2.26),.46,.28,LEAF)
            g.petal((x+1.6*k,1.56,2.19),(x+3.84*k,-1.,2.26),.46,.28,GILT)
        striped_fold(g,27.33*k,0,2.27,k,1.)
        g.bud(32.19*k,0,2.24,2.,6,CINNABAR)
        g.bud(41.12*k,0,2.24,2.12,8,ROSE)
        striped_fold(g,47.46*k,0,2.27,-k,1.)
        for j in SIDES:
            g.petal((41.12*k,0,2.22),((41.12+j*3.52)*k,1.51,2.27),.45,.18,JADE)
    g.place = V


def ceiling(g,y):
    # These panels face down into the chase camera. Recessed navy octagons
    # hold a warm, luminous rosette flanked by blue and green painted scrolls.
    for z in (-21.,0.,21.):
        g.soffit(0,y,z)
        g.box(0,0,0,97.8,18.64,.73,SAPPHIRE,TIMBER,'coffer')
        for i in SIDES:
            for d,k,c in ((8.61,.56,JADE),(8.16,.26,SUN),(7.61,.62,CINNABAR)):
                g.box(0,i*d,.47,97.8,k,.61,c,COLOR,'ceiling fillet')
        g.panel([(-21.,-3.74),(-16.,-7.31),(16.,-7.31),(21.,-3.74),
                 (21.,3.74),(16.,7.31),(-16.,7.31),(-21.,3.74)],.5,.36,INDIGO)
        for r,c in ((7.43,GILT),(6.95,JADE),(6.44,PORT)):
            pts = [(r*cos(tau*j/16),r*sin(tau*j/16),.87) for j in range(17)]
            # Break at the last point to keep the two end caps independent.
            pts[-1] = (r,-.041,.87)
            g.tube(pts,.26,c,COLOR,5,'coffer medallion')
        for j in range(12):
            a = tau*j/12
            g.petal((0,0,.97),(6.4*cos(a),6.4*sin(a),1.38),
                    1.17,.74,CINNABAR if j%2 else SUN,COLOR,'radiant lotus')
        for j in range(8):
            a = tau*j/8
            g.petal((0,0,1.51),(4.13*cos(a),4.13*sin(a),2.14),
                    1.19,.72,WHITE if j%2 else SALMON,PAPER,'luminous lotus')
        g.disk((0,0,2.18),Z,1.21,1.21,.74,SUN,FLAME,'heart',12)
        for k in SIDES:
            cloud(g,12.86*k,0,.96,4.03*k,5.06,LEAF)
            cloud(g,12.86*k,0,1.,3.58*k,4.48,SUN)
            for v in SIDES:
                g.petal((k*8.16,v*1.47,.96),(k*10.16,v*6.,1.14),.71,.36,CINNABAR)
                g.petal((k*12.1,v*6.,.96),(k*17.35,v*4.82,1.14),.78,.31,AQUA)
                g.petal((k*16.41,v*1.26,.96),(k*21.39,v*3.35,1.14),.86,.42,GILT)
                g.petal((k*22.46,v*2.61,.96),(k*28.24,v*4.43,1.14),1.1,.34,LEAF)
            g.bud(k*33.96,0,.91,5.9,8,CINNABAR)
            for u in (24.,42.):
                for v in SIDES:
                    g.beam((k*u,v*6.9,1.),(k*(u+2.8),0,1.),1.16,.61,GILT,COLOR)
                    g.beam((k*(u-1.8),v*6.9,1.),(k*(u+1.),0,1.),1.23,.61,JADE,COLOR)
        g.place = V
    for z in AISLES:
        g.box(0,y-1.31,z,102.,3.49,3.46,VIRIDIAN,TIMBER,'coffer beam')
        g.box(0,y-3.12,z,102.,.37,3.66,RED,TIMBER,'coffer beam')
        g.soffit(0,y-3.34,z)
        g.box(0,0,.03,96.7,2.69,.29,INDIGO,COLOR,'inset')
        for k in SIDES:
            for i in range(7):
                x = k*(3.61+6.72*i)
                g.panel([(x-2.77,0),(x,1.31),(x+2.77,0),(x,-1.31)],.26,.14,
                        GILT if i%2 else CINNABAR,COLOR,'diamond')
                g.panel([(x-1.83,0),(x,.8),(x+1.83,0),(x,-.8)],.35,.13,
                        INDIGO if i%2 else JADE,COLOR,'diamond')
        g.place = V


def rail(g,w,n):
    # Long and short fretwork alternates across each opening.
    for y,h,d,c in ((.46,.71,.83,VIRIDIAN),(1.06,.21,.73,SUN),
                    (3.42,.47,.44,JADE),(6.1,.62,.59,JADE),(6.53,.31,.93,AQUA)):
        g.box(0,y,0,w,h,d,c,TIMBER,'balcony rail')
    dx = w/n
    for i in range(n+1):
        x = -w*.5+i*dx
        g.box(x,3.56,0,.73,7.09,.81,VIRIDIAN,TIMBER,'post')
        g.box(x,6.81,0,.94,.48,1.06,GILT,METAL,'brass ferrule')
        if i%2==0:
            g.box(x,7.35,0,1.28,.69,1.21,LEAF,TIMBER,'finial')
        if i==n:
            continue
        for side in SIDES:
            u = x+(.5+side*.21)*dx
            g.box(u,3.62,0,.42,5.04,.42,LEAF,TIMBER,'baluster')
            g.box(u-side*.1*dx,3.61+1.22*side,0,.23*dx,.37,.36,JADE,TIMBER,'lattice')
        g.box(x+.5*dx,3.64,0,.38,3.01,.42,AQUA,TIMBER,'lattice')


def silk(g,s,z):
    # The swag is three-dimensional, hanging from the upper rafters.
    rows = []
    for i in range(27):
        t = i/26
        x = s*(12.81+23.14*t)
        y = 76.48-7.94*sin(pi*t)
        h = .61+3.23*sin(pi*t)
        f = .75*sin(pi*t)+.19*cos(8*t)
        rows.append([(x,y-h*v,z+f+k) for v,k in
                     ((0.,-.37),(0.,.04),(.13,.47),(.32,.38),(.67,.92),(.92,.63),
                      (1.,.69),(1.,.4),(.61,.44),(.32,.08))])
    g.piece(rows,lambda j,i,p:tone((PINK if s==1 else SALMON) if 2<i<6 else WHITE,
                                   (.6,.92,1.,.72,1.,.67,.91,.7,.65,.4)[i]),
            COLOR,'painted silk')
    g.tube([r[6] for r in rows],.082,SUN,METAL,5,'piping')
    for k in (8,13,18):
        x,y,d = rows[k][4]
        g.bud(x,y+.38,d+.16,.76,5,PINK)


def floors(g):
    g.box(0,51.17,0,208.,2.17,69.91,PORT,TIMBER,'gallery floor')
    g.box(0,52.48,0,208.57,.54,70.31,BRONZE,TIMBER,'gallery floor')
    for s in SIDES:
        g.front(0,52.74,34.31*s,s)
        rail(g,208.,28)
        g.place = V
        g.place = lambda p: V(((103.42+p[2])*s,52.74+p[1],-p[0]*s))
        rail(g,68.32,9)
        g.place = V
        frieze(g,48.16,34.33,s,False)
        frieze(g,79.16,34.33,s,True)
        for k in SIDES:
            g.front(s*78.26,0,k*29.84,k)
            for h in (48.39,70.29):
                g.box(0,h,0,51.88,4.42,4.61,VIRIDIAN,TIMBER,'side frieze')
                for t in SIDES:
                    g.box(0,h+t*1.91,2.39,52.26,.54,.36,GILT,COLOR,'hem')
                for i in range(3):
                    x = (i-1)*15.64
                    g.bud(x,h,2.47,1.93,6,ROSE)
                    for t in SIDES:
                        g.petal((x+t*1.76,h,2.39),(x+t*6.91,h+.97,2.41),.81,.4,
                                AQUA if h>60 else SUN)
                        g.petal((x+t*2.07,h+.49,2.41),(x+t*6.18,h-1.01,2.5),
                                .57,.31,CINNABAR)
            g.place = V
        for z in (-27.,0.,27.):
            for h in (47.16,69.5):
                g.box(s*78.3,h,z,52.36,3.28,4.1,RED,TIMBER,'side beam')
                g.box(s*78.3,h-1.72,z,52.36,.57,4.31,JADE,COLOR,'side beam')
        for x in (52.,74.41,100.23):
            for h in (47.11,69.64):
                g.box(s*x,h,0,4.16,3.61,69.27,PORT,TIMBER,'longitudinal girder')
                g.box(s*x,h-1.81,0,4.45,.56,69.7,GILT,COLOR,'longitudinal girder')
        silk(g,s,33.31)
    ceiling(g,50.03)
    ceiling(g,81.86)
    g.box(0,82.61,0,109.6,1.26,72.89,CARMINE,TIMBER,'main roof liner')
    for s in SIDES:
        g.box(81.6*s,71.54,0,53.41,1.16,62.4,PORT,TIMBER,'roof liner')


def roof_face(g,x0,w,d,ridge,y,rise,lift,s,n,side=False):
    # A swept hip tapers towards the ridge. The eave turns up, the fall of
    # each tile is concave, and the round covering tiles run over the seams.
    def point(a,t):
        x = (1.-t)*w+ridge*t
        z = d*(1.-t)
        h = y+rise*(.21*t+.79*t*t)+lift*(1.-.61*t)*abs(a)**3.23
        if side:
            h += lift*(1.-abs(a)**3.23)*.39*t
            return V((x0+s*x,h,a*z))
        return V((x0+a*x,h,s*z))

    end = .968 if side else 1.
    steps = (0.,.12,.29,.49,.71,.86,end)
    colors = (INK,TEAL,CELADON,CYAN,CELADON,TEAL,INK)
    rings = []
    for i in range(n+1):
        a = 2.*i/n-1.
        pts = [point(a,t) for t in steps]
        rings.append(pts+[p-Y*1.13 for p in reversed(pts)])
    g.piece(rings,lambda j,i,p:(colors[i] if i<7 else PORT),TILE,'glazed hip')
    outward = X*s if side else Z*s
    for i in range(n):
        a = 2.*(i+.5)/n-1.
        colors = (TEAL,CELADON,TEAL,'27768a','196580')
        path = [point(a,t)+Y*.15 for t in steps]
        path[0] += outward*.46
        g.tube(path,[.81,.79,.73,.64,.61,.53,.48] if not side else
               [.79,.65,.54,.44,.29,.17,.104],colors[i%5],TILE,6,'cover tile')
        p = path[0]+outward*.11
        g.disk(p,outward,.76,.76,.28,TEAL if i%3 else JADE,TILE,'round tile',6)
        if i%4==1:
            g.disk(p+outward*.21,outward,.36,.32,.14,GILT,METAL,'tile stamp',5)
        # Cinnabar and mint cut ends remain visible when looking up.
        g.beam(point(a,.02)-Y*1.37,point(a,.43)-Y*1.3,1.01,.87,
               JADE if i%2 else RED,TIMBER,'rafter')
    path = [point(-1.+2.*i/18,0.)-Y*1.39 for i in range(19)]
    g.tube(path,.58,CINNABAR,TIMBER,5,'eave')
    g.tube([p-Y*.49 for p in path],.19,GILT,COLOR,4,'eave ribbon')
    if not side:
        for k in SIDES:
            pts = [point(k,t)+Y*.46 for t in steps]
            pts[0] += V((.68*k,1.09,.57*s))
            g.tube(pts,[1.16,1.18,1.27,1.28,1.21,1.16,.89],CELADON,TILE,9,'hip ridge')
            g.tube([p+Y*1.07 for p in pts],.32,QUARTZ,TILE,5,'ridge bead')


def dragon(g,x,y,z,s):
    # Bronze guardian with an open jaw, a ridged neck and a looped tail.
    g.place = lambda p: V((x+s*p[0],y+p[1],z+s*p[2]))
    g.tube([(-4.43,4.23,.02),(-5.34,3.89,0.),(-5.23,2.44,.12),(-3.78,1.56,.04),
            (-1.74,1.76,0.),(-.29,2.41,0.),(.33,3.48,0.),(.51,4.72,0.),
            (1.24,5.14,0.)],[.17,.42,.58,.76,1.08,1.21,1.12,.83,1.06],GILT,METAL,8,'serpent')
    g.tiers([(.75,4.13,0,1.24,.91),(1.81,4.56,0,2.23,1.12),
             (2.17,4.94,0,2.68,1.),(2.47,5.24,0,2.3,.9),(2.27,5.53,0,.94,.71)],
            9,[BRONZE,GILT,SUN,GILT,SUN],METAL,'guardian head')
    g.panel([(.27,3.47),(1.91,3.01),(4.86,3.68),(4.56,3.96),
             (2.28,3.81),(.74,4.51)],0,1.19,GILT,METAL,'lower jaw')
    for k in SIDES:
        g.disk((2.26,5.1,k*.9),Z*k,.41,.41,.24,INK,TILE,'eye',9)
        g.disk((2.26,5.1,k*1.1),Z*k,.21,.21,.14,SUN,METAL,'iris',6)
        g.tube([(1.71,5.53,k*.49),(.51,6.36,k*.77),(-1.21,6.64,k*1.11),
                (-2.16,7.31,k*1.45)],[.45,.31,.21,.039],SUN,METAL,6,'antler')
        g.tube([(1.17,2.66,k*.51),(-.52,1.48,k*1.22),(-.72,.41,k*1.41),
                (.74,.21,k*1.51)],[.59,.53,.28,.16],BRONZE,METAL,6,'claw')
        g.tube([(3.92,4.77,k*.76),(4.79,4.1,k*1.31),(5.54,4.61,k*1.68),
                (5.28,5.36,k*1.84)],[.141,.126,.104,.037],SUN,METAL,5,'whisker')
    for i in range(4):
        g.petal((-3.91+i*.99,1.79,0),(-4.76+i*.91,2.97+.41*i,0),
                .41,.51,CELADON,TILE,'crest')
    g.place = V


def roof(g):
    for w,d,ridge,y,rise,lift,x0 in ((67.1,46.13,37.8,83.4,9.18,5.08,0.),
                                    (32.1,36.2,15.19,72.61,7.73,4.29,84.97),
                                    (32.1,36.2,15.19,72.61,7.73,4.29,-84.97)):
        for s in SIDES:
            roof_face(g,x0,w,d,ridge,y,rise,lift,s,42 if not x0 else 19)
            roof_face(g,x0,w,d,ridge,y,rise,lift,s,25 if not x0 else
                      (17 if s*x0>0. else 9),True)
        ridge_path = [V((x0+ridge*(i/12-1.),y+rise+.39*lift*abs(i/12-1.)**3.23+.46,0.))
                      for i in range(25)]
        g.tube(ridge_path,1.27,TEAL,TILE,10,'main ridge')
        g.tube([p+Y*1.04 for p in ridge_path],.49,PEARL,TILE,7,'ridge crown')
        if x0:
            s = 1 if x0>0 else -1
            for k in SIDES:
                g.turn(x0+s*ridge,k*1.07,[(81.91,1.51,BRONZE),(83.67,1.07,GILT),
                                          (84.36,1.46,SUN),(86.04,.13,GILT)],
                       9,METAL,'wing ornament')
        else:
            for s in SIDES:
                dragon(g,s*ridge,96.31,0,s)
            g.turn(0,0,[(93.,2.4,BRONZE),(94.31,3.67,TEAL),(95.22,2.79,SUN),
                        (95.73,1.61,GILT),(97.18,2.27,SUN),(99.5,.24,BRONZE)],
                   12,METAL,'ridge heart')


def eaves(g):
    # These project from the beam faces. Green, red and gold painted ends
    # make the zone between the cornice and flying rafters legible from below.
    for side in SIDES:
        for k in range(15):
            x = (k-7)*7.62
            h = 80.91+2.64*abs(x/59.)**3
            g.front(x,h,36.56*side,side)
            g.beam((0,-.95,-3.7),(0,.36,6.39),1.36,1.82,JADE,TIMBER,'flying bracket')
            g.box(0,.38,5.9,2.37,1.51,1.42,CINNABAR,TIMBER,'corbel')
            g.panel([(-1.02,.42),(0,-.28),(1.02,.42),(0,1.05)],6.69,.21,
                    SUN,COLOR,'cloud eye')
            g.disk((0,.38,6.86),Z,.32,.32,.16,SAPPHIRE,COLOR,'heart',6)
            for s in SIDES:
                g.beam((s*.47,-.41,1.46),(s*2.91,.61,5.41),.73,.78,RED,TIMBER,'flying brace')
                g.box(s*2.92,.79,5.47,1.18,.98,1.28,GILT,COLOR,'corbel')
            g.place = V
        for wing in SIDES:
            for j in range(6):
                x = wing*(60.1+j*9.01)
                g.front(x,70.77,31.67*side,side)
                g.box(0,.17,.92,1.27,1.11,6.61,JADE,TIMBER,'stepped support')
                g.box(0,.16,4.47,1.63,1.23,.87,RED,TIMBER,'corbel')
                g.disk((0,.19,4.97),Z,.52,.51,.24,GILT,METAL,'corbel',7)
                g.place = V


def channel(g):
    # Use the entire projected face bounds. This is conservative even for
    # an oblique edge that might clip the required aperture between vertices.
    half,ceiling = 999.,999.
    for face in g.faces:
        pts = [g.vertices[i] for i in face]
        h = min(p[2] for p in pts)
        w = max(0.,min(p[0] for p in pts),-max(p[0] for p in pts))
        if h<44.:
            half = min(half,w)
        if w<33.:
            ceiling = min(ceiling,h)
    print('Passage half-width and ceiling',half,ceiling,flush=True)
    assert half>=33. and ceiling>=44.
    return half,ceiling


def audit(path,count):
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        meta = json.loads(f.read(length))
    assert len(meta['nodes'])==len(meta['meshes'])==1
    parts = meta['meshes'][0]['primitives']
    assert len(parts)==7 and 'images' not in meta
    assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in parts)
    draws = [meta['accessors'][p['indices']]['count']//3 for p in parts]
    assert sum(draws)==count
    coords = [meta['accessors'][p['attributes']['POSITION']] for p in parts]
    low = [min(item['min'][i] for item in coords) for i in range(3)]
    high = [max(item['max'][i] for item in coords) for i in range(3)]
    print('Y-up bounds',low,high,'triangles',count,flush=True)
    assert 117.<max(abs(low[0]),abs(high[0]))<119.2
    assert 46.<max(abs(low[2]),abs(high[2]))<48.35
    assert low[1]>=-3. and 103.<=high[1]<104.
    return dict(file=path.name,bytes=size,min=low,max=high,triangles=count,
                draws=len(draws),triangles_by_draw=draws)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Hall('Three reflected lotuses')
    totals = {}
    count = 0
    for section in (pillars,lights,floors,roof,eaves):
        first = len(g.faces)
        section(g)
        subtotal = sum(len(face)-2 for face in g.faces[first:])
        count += subtotal
        totals[section.__name__] = subtotal
        print(section.__name__,subtotal,'triangles, cumulative',count,flush=True)
    assert 125000<=count<=185000
    half,headroom = channel(g)
    mats = [material('Dolomite relief',.78,0.,(.017,.011,.016)),
            material('Gilt bronze',.33,.47,(.062,.022,.003)),
            material('Lacquered timber',.52,.05,(.012,.003,.005)),
            material('Celadon tiles',.32,.13,(.002,.009,.013)),
            material('Mineral pigment',.56,.025,(.023,.009,.008)),
            material('Lantern core',.37,0.,(1.21,.47,.081)),
            material('Silk petals',.54,0.,(.53,.103,.037))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/'hall.glb'
    painted_glb(obj,path)
    result = audit(path,count)
    result.update(sections=totals,parts=dict(g.parts),half_width_below_y44=half,
                  headroom_for_halfwidth_33=headroom)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_hall.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('PASS three reflected lotuses',count,'triangles',flush=True)


if __name__ == '__main__':
    main()
