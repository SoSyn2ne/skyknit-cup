"""The rime carillon. Run Blender 4.5 -b -t 2 -P frost_bell.py [-- --proof].

Units are metres in Godot axes (+Y high, front +Z). Two separate GLBs share
a vertical axis. The bronze bell's trunnion is 239 m above the waterline.
"""
import json
import struct
import sys
from pathlib import Path
from math import cos, hypot, pi, sin, tau
from random import Random

import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
from cinder_fortress import Frame, POINTS, FACES, TINTS, facet

ROOT = HERE.parents[1]
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_bell"
OUT = ROOT / "godot/art/frost"
WHITE, BONE, PARCHMENT, STONE, SHADE = "F4F8FF", "FBE4C5", "E5D8C9", "C3C3CE", "7D84A5"
ICE, DEEP, SEA = "B9EEFB", "406AA9", "68BAD5"
BLACK, INDIGO, NAVY, BLUE = "131939", "182659", "213978", "314D90"
GOLD, RIM, COPPER, BRASS, IRON = "EAA23A", "FFDA73", "8B4830", "B2713E", "43364D"
LAMP, GLASS, CRIMSON, WINE = "FFE589", "4BEFFF", "BF2043", "810E32"
PIVOT = 239
METAL = {GOLD, RIM, COPPER, BRASS, IRON}
RNG = Random(2473)


def ribbon(f, points, width, depth, color):
    for a, b in zip(points, points[1:]):
        f.stripe(a, b, width, depth, color, width * .55)


def snow_rail(f, x, a, b, z, depth):
    start = len(TINTS)
    f.stripe((-x,a),(x,b),.62,z,WHITE,depth)
    # The back of a stock panel is a dark reveal. These rails are free standing,
    # so the snow also needs to cover the top and inside of each parapet.
    for index in range(start,len(TINTS)):
        TINTS[index] = WHITE


def door(f, z):
    f.panel([(-4.45,-1),(4.45,-1),(4.45,6),(2.9,8.6),(0,11.3),(-2.9,8.6),(-4.45,6)],
            z-5,z,PARCHMENT,BONE,.14)
    f.panel([(-3.5,0),(3.5,0),(3.5,5.8),(2.3,7.8),(0,9.7),(-2.3,7.8),(-3.5,5.8)],
            z-.4,z+.17,INDIGO,GOLD,.12)
    for side in [-1,1]:
        for j in range(3):
            x = (.51+j*.96)*side
            f.stripe((x,.21),(x,5.73),.73,z+.34,NAVY)
        f.stripe((side*2.92,6.05),(side*.25,6.05),.41,z+.49,BRASS)
        f.diamond(side*.53,3,.33,.54,z+.39,z+.55,RIM)
    f.diamond(0,7.51,.76,1.41,z+.18,z+.47,LAMP,GOLD)


def disk(f, z, r, color, n=32, phase=0):
    rim = [f.vertex(r*cos(phase+i*tau/n), r*sin(phase+i*tau/n), z) for i in range(n)]
    facet(rim, color)


def profile(f, steps, n=40):
    edge = None
    for z, radius, color in steps:
        ring = [f.vertex(radius*cos(i*tau/n), radius*sin(i*tau/n), z) for i in range(n)]
        if edge:
            f.connect(edge, ring, color)
        edge = ring


def snow_star(f, z, length):
    # Six barbed dendrites and a central piece of luminous glass.
    for i in range(6):
        a = i*pi/3 + pi/2
        def ray(t, s=0):
            return length*(t*cos(a)-s*sin(a)), length*(t*sin(a)+s*cos(a))
        f.panel([ray(.1,-.07), ray(.68,-.05), ray(.99), ray(.68,.05), ray(.1,.07)],
                z-.02, z+.1, RIM)
        for side in [-1, 1]:
            f.stripe(ray(.48), ray(.68,side*.23), .075*length, z+.15, GOLD)
    disk(f, z+.21, .24*length, RIM, 6)
    disk(f, z+.25, .155*length, GLASS, 6)


def lancet(f, z, w, height, lamps=True):
    # The upper ogee meets a paired lancet arch below, all with recessed glass.
    def shape(r, y, tip):
        top = tip - r*1.78
        return [(-r,y),(r,y),(r,top),(.86*r,top+.65*r),(.55*r,top+1.23*r),
                (0,tip),(-.55*r,top+1.23*r),(-.86*r,top+.65*r),(-r,top)]
    f.panel(shape(w+.44,-.32,height+.53), z-1, z+.04, SHADE, BONE)
    f.panel(shape(w,0,height), z, z+.22, NAVY, BRASS)
    for side in [-1,1]:
        glass = f.child(x=side*w*.43)
        glass.panel(shape(w*.34,.56,height-w*1.65), z+.21, z+.38,
                    LAMP if lamps else ICE, RIM if lamps else STONE)
    f.diamond(0,height-w*1.18,w*.37,w*.58,z+.27,z+.46,GLASS, GOLD)
    f.stripe((-w-.48,-.3),(w+.48,-.3), .64, z+.9, WHITE, 1.4)
    f.stripe((-w,height*.61),(w,height*.61), .28, z+.53, BRASS)


def finial(f, y, h, radius):
    f.tower(8, (y,radius*.54), [
        (y+h*.18,radius*.5,GOLD),(y+h*.21,radius*.84,RIM),
        (y+h*.29,radius*.93,BRASS),(y+h*.44,radius*.44,GOLD),
        (y+h*.79,radius*.3,RIM),(y+h*.81,radius*.46,GOLD),(y+h,.015,RIM)])


def cap(f, y, h, r, sides=8):
    # A flared skirt, two bands of snow caught by the slate laps and raised seams.
    f.tower(sides, (y,r*.9), [
        (y+h*.025,r,BLACK),(y+h*.042,r*1.02,GOLD),(y+h*.062,r,WHITE),
        (y+h*.22,r*.7,(NAVY,BLUE,INDIGO,BLUE)), (y+h*.23,r*.74,BRASS),
        (y+h*.245,r*.734,GOLD), (y+h*.25,r*.7,WHITE),
        (y+h*.52,r*.38,(INDIGO,NAVY,BLUE,NAVY)),(y+h*.54,r*.41,GOLD),
        (y+h*.555,r*.4,WHITE), (y+h*.87,r*.09,(NAVY,INDIGO,BLUE)),
        (y+h*.89,r*.105,BRASS),(y+h*.9,r*.08,GOLD)])
    finial(f, y+h*.89, h*.27, r*.135)


def foundation(f):
    f.tower(16, (-5,55), [
        (.32,55,(DEEP,SEA,SHADE)), (1.33,54,ICE), (1.96,52.2,WHITE),
        (2.8,52.2,SHADE), (3.2,51.4,WHITE), (4.4,51.4,STONE),(4.8,50.5,WHITE),
        (5.4,50.5,SHADE),(5.8,49.5,WHITE),(6.8,49.5,STONE),(7.2,48.3,WHITE),
        (7.8,48.3,SHADE),(8.3,47.1,WHITE), (9.1,47.1,STONE),(9.6,46,WHITE),
        (10.3,46,SHADE),(10.7,45,WHITE), (11.6,45,STONE), (12.1,44,WHITE),
        (12.7,44,SHADE), (13.1,43,WHITE), (13.4,38,WHITE)])
    f.tower(8, (12,37), [
        (15,36,INDIGO),(15.4,36.7,GOLD),(16.7,36.7,SHADE),(17.3,36.2,WHITE),
        (30,31.7,(STONE,SHADE)),(32,32.1,PARCHMENT),(32.6,32.7,BRASS),
        (33.5,33,GOLD),(35.4,33.7,STONE),(36.5,32.9,WHITE),
        (38.4,28.7,SHADE),(96.6,28.7,(PARCHMENT,STONE)),
        (100,30,SHADE),(101,30.3,BRASS),(101.8,30.4,RIM),
        (102.8,30.5,NAVY),(104.8,32,STONE),(105.6,32.2,WHITE),
        (106.3,31.7,GOLD)])
    for i in range(8):
        face = f.child(yaw=i*pi/4)
        pier = f.child(yaw=(i+.5)*pi/4)
        pier.panel([(-4.5,9),(4.5,9),(3.7,20),(2.35,31),(-2.35,31),(-3.7,20)],
                   28,37.4,STONE,BONE)
        pier.panel([(-4.5,11),(4.5,11),(3.4,23),(-3.4,23)],34.2,37.7,ICE,WHITE)
        for j in range(7):
            x = j*1.78-5.34
            h = RNG.uniform(11,15.5)-.21*x*x
            crystal = pier.child(x=x,z=RNG.uniform(48.8,52.7))
            crystal.tower(5,(-1,2.6),[(h*.73,1.66,(SEA,ICE,DEEP,SEA,ICE)),
                                       (h*.8,1.61,ICE),(h,.04,WHITE)])
        for y in (41,69):
            for x in [-6,0,6]:
                lancet(face.child(x=x,y=y),26.55,2.15,20+(x==0)*4.2, x==0 or i%2==0)
        pier.child(z=27.1).tower(6,(34,3.8),[
            (40,3.4,STONE), (40.6,3.7,GOLD), (65,3.35,BONE), (66,3.95,STONE),
            (66.7,3.9,WHITE), (93,3.15,PARCHMENT), (96,4,BONE), (98,4.35,GOLD),
            (103,5.5,STONE)])


def gallery(f):
    """A continuous rising loggia with ice corbels, a parapet and glass lanterns."""
    def polar(t, r, h):
        a = (-.3 + t*1.18)*tau
        return f.vertex(r*sin(a),33.5+72*t+h,r*cos(a))
    # Underside soffit has an actual cantilevered profile, not a clipped helix.
    outline = [(24,-6,SHADE),(36,-4,INDIGO),(41,-2.3,SHADE),(42,-2,BRASS),
               (42.3,-1.28,GOLD),(42.2,-.4,STONE),(42,.14,WHITE),
               (28,.14,WHITE),(24,-.6,STONE)]
    last = None
    for i in range(113):
        ring = [polar(i/112,r,h) for r,h,_ in outline]
        if last is not None:
            for k,(_,_,tint) in enumerate(outline):
                facet([ring[k-1],ring[k],last[k],last[k-1]],tint)
        else:
            facet(ring, STONE)
        last = ring
    facet(last[::-1], WHITE)
    for i in range(56):
        a = (-.3+(i+.5)*1.18/56)*tau
        y = 33.5 + 72*(i+.5)/56
        arch = f.child(y=y,yaw=a)
        x = 2.72
        arch.panel([(-x,3.34),(-1.95,3.77),(-1.43,4.67),(0,5.42),
                    (1.43,5.31),(1.95,4.65),(x,4.61),(x,6.66),(-x,5.39)],
                   39.65,41.47,BONE)
        arch.stripe((-2.82,5.34),(2.82,6.64), .35, 41.64, GOLD,2.1)
        snow_rail(arch,2.82,5.79,7.09,41.9,2.65)
        pier = arch.child(x=-x,y=-.64,z=40.62)
        pier.tower(6,(-.6,.94),[(.76,.87,SHADE),(1.14,.67,BRASS),
                     (3.52,.56,PARCHMENT),(4.16,.81,STONE),(4.52,.93,BONE)])
        if i%4==0:
            pier.tower(6,(5.85,.81), [(7.7,.71,INDIGO),(7.92,1.18,GOLD),
                       (9.8,1.06,LAMP),(10,1.44,GOLD),(11,.36,NAVY),(12.5,.035,RIM)])
        if i%2==0:
            arch.child(yaw=pi/2,z=32).panel([
                (-9,-2),(7,-2),(7,-16),(1.6,-14),(-.4,-8.3),(-4.3,-5.1)],
                -.97,.97,PARCHMENT,STONE)
            h = RNG.uniform(3,10)
            arch.child(z=41).tower(5,(-2-h,.04),[(-3,.78,ICE),(-1.5,1,WHITE)])
    door(f.child(yaw=-.283*tau,y=33.52),33.8)
    door(f.child(yaw=-.127*tau,y=105.55),31.9)

def dial(f):
    # Royal sidereal dial. Two separately shadowed hands, an eccentric epicycle,
    # lunar index, twelve gilt hour diamonds and a six-point frost rosette.
    disk(f,27.25,17.45,BLACK,48)
    profile(f,[(18,18.35,None),(26.7,18.35,SHADE),(27.7,17.99,STONE),
               (28.25,17.7,WHITE),(28.25,17.08,BONE),(27.39,16.58,BRASS)],48)
    profile(f,[(27.3,16.66,None),(28.63,16.33,GOLD),(29,15.86,RIM),
               (28.8,15.11,GOLD),(27.39,14.85,COPPER)],48)
    disk(f,27.41,14.88,NAVY,48)
    profile(f,[(27.46,11.8,None),(28,11.52,RIM),(27.94,11.04,GOLD),
               (27.53,10.83,COPPER)],48)
    disk(f,27.55,10.91,INDIGO,48)
    for i in range(48):
        a = tau*i/48
        tx,ty = 13.36*cos(a),13.36*sin(a)
        u,v = cos(a),sin(a)
        if i%4==0:
            f.panel([(tx+1.27*u,ty+1.27*v),(tx-.88*v,ty+.88*u),
                     (tx-1.48*u,ty-1.48*v),(tx+.88*v,ty-.88*u)],27.55,28.53,RIM,GOLD,.25)
            f.diamond(tx,ty,.27,.37,28.56,28.83,LAMP)
        else:
            f.stripe((tx-.74*u,ty-.74*v),(tx+.74*u,ty+.74*v),.23,27.84,ICE)
    offset = f.child(x=1.86, y=-1.1)
    profile(offset,[(27.71,8.33,None),(28.18,8.12,RIM),(28.18,7.62,BRASS),
                    (27.73,7.35,COPPER)],30)
    for i in range(30):
        a = tau*i/30
        offset.stripe((8*cos(a),8*sin(a)),(8.76*cos(a),8.76*sin(a)), .72,28.11,GOLD)
    snow_star(f,28.53,7.96)
    # Brass pointers cross the escapement at different heights.
    for a,length,h,w in [(pi*.78,9.37,29.12,1.15),(pi*.31,12.48,29.78,.72)]:
        def point(r,d):
            return r*cos(a)-d*sin(a), r*sin(a)+d*cos(a)
        f.panel([point(-3,0),point(-2,w),point(0,w*.65),point(.71*length,w*.71),
                 point(length,0),point(.71*length,-w*.71),point(0,-w*.65),point(-2,-w)],
                h-.15,h,BONE,GOLD,.32)
    disk(f,30,1.65,GOLD,16)
    disk(f,30.17,1.17,GLASS,12)
    moon = f.child(x=-7.4,y=-5.6)
    disk(moon,28.65,1.71,BRASS,16)
    disk(moon,28.78,1.48,LAMP,16)
    disk(moon.child(x=.59,y=.32),28.94,1.32,INDIGO,16)


def pennant(f):
    # A pair of creased banner tails, with snow livery repeated on each tower face.
    f.stripe((-4,0),(4,0),.56,5.95,RIM,1.9)
    f.panel([(-3.26,-.18),(3.26,-.18),(3,-23.4),(0,-27.1),(-3,-23.4)],
            4.9,5.49,WINE,GOLD,.095)
    f.panel([(-2.67,-.24),(2.67,-.24),(2.44,-22.9),(0,-25.7),(-2.44,-22.9)],
            5.48,5.71,CRIMSON,WINE,.24)
    snow_star(f.child(y=-9.44),5.94,2.34)
    for s in [-1,1]:
        f.stripe((s*2.6,-.65),(s*2.43,-22.58),.18,5.98,GOLD)


def timepiece(f):
    f.tower(8, (105.6,31.22), [
        (107.6,31.67,NAVY),(108.56,32.06,GOLD),(109.7,32.4,BONE),
        (110.56,32.6,WHITE),(112.7,27.88,SHADE),
        (158,27.88,(PARCHMENT,STONE)),(159.2,28.11,STONE),
        (160.13,28.34,GOLD),(161,29.2,BRASS),(162.4,30.1,BONE),(163,30.1,WHITE),
        (164.6,26.5,INDIGO),(181.73,26.5,(NAVY,BLUE)),
        (183.2,27.1,GOLD),(184.6,28.3,STONE),(185.7,29.24,WHITE),
        (187,29.88,INDIGO),(187.61,30.12,GOLD),(189.54,31.12,BONE),
        (190.34,31.49,BRASS),(190.96,31.65,RIM),(191.95,31.74,WHITE),
        (192.45,30.6,WHITE)])
    for i in range(4):
        face = f.child(yaw=i*pi/2)
        # Pillared cabinet has a deep flat backplate supporting the projecting dial.
        face.panel([(-18.5,111),(18.5,111),(18.5,149),(0,164),(-18.5,149)],
                   14,26.01,PARCHMENT,BONE)
        face.panel([(-17,113),(17,113),(17,147),(0,161),(-17,147)],
                   26,26.3,INDIGO,NAVY)
        dial(face.child(y=134.6))
        face.stripe((-19.35,113),(19.35,113),1.32,28.6,BONE,7)
        for s in (-1,1):
            ribbon(face,[(0,163.35),(s*8,158),(s*13.96,152.77),(s*19.3,148.98)],
                   2.61,28.28,WHITE)
            ribbon(face,[(0,161.7),(s*8,156.42),(s*13.9,151.4),(s*18.9,147.53)],
                   .68,28.64,GOLD)
            face.diamond(15.1*s,118.4,1.7,3.65,26.11,27.7,GLASS,GOLD)
        snow_star(face.child(y=156.6),27.44,2.96)
        pier = f.child(yaw=pi/4+i*pi/2).child(z=30)
        pier.tower(8,(96,4.13),[
            (105,5.45,STONE),(107.55,6.11,BRASS),(109,6.11,BONE),(109.62,5.8,WHITE),
            (110.7,4.91,INDIGO),(145,4.91,(BONE,PARCHMENT)),(146.3,5.15,BRASS),
            (147.7,5.4,GOLD),(149,5.81,BONE),(149.88,5.89,WHITE),
            (150.6,4.86,SHADE),(160.3,4.86,STONE),(161,5.29,BONE),(161.47,5.3,GOLD)])
        pennant(pier.child(y=144.4))
        lancet(pier.child(y=151.23),4.52,1.6,8.3)
        cap(pier,161.49,20,5.72)
    for i in range(8):
        wall = f.child(yaw=i*pi/4)
        for x in [-7.25,-3.65,0,3.65,7.25]:
            lancet(wall.child(x=x,y=165.3),24.5,1.29,14.43+(x==0),i%2==0)


def gothic_vault(f):
    # Open four-way cross-vault with keystones. The corner piers leave a central
    # volume of 32 x 38 x 32 clear for the pendulum, including its swing.
    for i in range(4):
        face = f.child(yaw=i*pi/2)
        col = face.child(x=20,z=20)
        col.tower(8,(183,4.6),[
            (190,6.5,STONE),(193.2,6.63,PARCHMENT),(194.4,6.19,WHITE),
            (196,5.76,NAVY),(196.87,5.87,GOLD),(198.07,5.46,STONE),
            (198.95,5.14,BONE),(221.83,5.14,(PARCHMENT,STONE)),
            (222.34,5.33,BRASS),(223.13,5.68,GOLD),(224,6.04,BONE),
            (225.02,6.29,WHITE),(226,5.83,SHADE),(241.7,5.83,(BONE,PARCHMENT)),
            (243,6.11,BRASS),(244.3,6.66,WHITE),(246.1,6.23,NAVY),
            (247,5.81,BRASS),(262.1,5.81,(BONE,STONE)),
            (263.5,6.06,INDIGO),(264.33,6.17,GOLD),(265.51,6.48,WHITE)])
        for j in range(4):
            buttress = col.child(yaw=j*pi/2)
            buttress.child(z=4.88).tower(6,(197,1.17),[
                (198.14,1,GOLD),(220.5,.94,BONE),(222.57,1.36,BRASS)])
            lancet(buttress.child(y=248.08),5.39,1.66,12.5,j%2==0)
        cap(col,265.5,28.3,7)
        pennant(col.child(yaw=pi/4).child(z=1.78,y=222.7,scale=.81))
        for s in [-1,1]:
            # Curved ribs thickened into voussoirs all the way through the vault.
            curve = [(15.56,218),(15.05,223.04),(13.82,226.61),(11.96,229.64),
                     (9.2,232.22),(5.13,234.83),(0,237.87)]
            fill = [(s*x,y) for x,y in curve] + [(0,248),(16.7*s,248)]
            face.panel(fill,15.63,23.2,BONE)
            outer = [(s*(x+2.7*(x/15.56)),y+3.75*(1-x/15.56)) for x,y in curve]
            for k in range(len(curve)-1):
                pair = [(s*x,y) for x,y in curve[k:k+2]]
                face.panel(pair + [outer[k+1],outer[k]],15.6,23.83,
                           BLUE if k%2==0 else WHITE,INDIGO if k%2==0 else STONE,.055)
            ribbon(face,outer,.68,24.08,GOLD)
            ribbon(face,[(x*s,y) for x,y in curve],.71,24.09,RIM)
            face.diamond(s*11.75,241.65,2.15,4.35,23.15,24.25,GLASS,GOLD)
        face.diamond(0,242.88,2.33,4.68,23.08,25.02,GOLD,BRASS)
        face.stripe((-20,247.7),(20,247.7),1.3,24.35,GOLD,7.4)
        snow_rail(face,20,248.56,248.56,24.94,8.57)
        # Open-air edge of the belfry, with a low stone arcade.
        for j in range(8):
            rail = face.child(x=4*j-14,z=22)
            rail.tower(6,(191,.88),[(192.65,.71,SHADE),(195.05,.44,BONE),(195.6,.84,GOLD)])
        face.stripe((-16,195.71),(16,195.71),.82,23.39,STONE,2.48)
        snow_rail(face,16,196.25,196.25,23.55,2.78)
    # Suspended timber and an articulated axle bearing.
    f.panel([(-18,237.2),(18,237.2),(18,241.58),(-18,241.58)],-2.25,2.25,IRON,BRASS)
    f.tower(8,(239.5,7.07),[(241.92,7.72,GOLD),(245,15,INDIGO),(248.86,29,STONE),
                         (250,29.3,NAVY),(251.42,29.7,GOLD),(252.2,29.55,WHITE)])
    cap(f,252.15,55.42,29.4)
    for i in range(4):
        facade = f.child(yaw=i*pi/2)
        wall = facade.child(y=253.33)
        wall.panel([(-7,0),(7,0),(6.4,10.07),(0,19.23),(-6.4,10.07)],
                   14.82,25.47,BONE,WHITE)
        lancet(wall.child(y=1.6),25.58,3.16,12.41)
        ribbon(wall,[(-7.34,9.44),(0,19.72),(7.34,9.44)],.92,26.42,GOLD)
        finial(wall.child(z=24.9),18.24,7.7,1.09)
    for a in [0,pi/2,pi,3*pi/2]:
        snow_star(f.child(y=313.94,yaw=a),.29,6.64)

def bell(f):
    foundation(f)
    gallery(f)
    timepiece(f)
    gothic_vault(f)


def clapper(f):
    # Hollow casting. A gilded lip, two raised waist bands, shoulder lettering
    # replaced by engraved frost medallions and separate articulated crown lugs.
    f.tower(32,(-4,1.2),[(-2.88,1.67,IRON),(-1.49,2.19,BRASS),(0,1.84,GOLD)])
    for i in range(4):
        lug = f.child(yaw=i*pi/2)
        lug.panel([(-5,-6.71),(-4.22,-3.77),(-1,-1.58),(1,-1.58),
                   (4.22,-3.77),(5,-6.71),(3.2,-6.31),(2.4,-4.14),
                   (0,-3.02),(-2.4,-4.14),(-3.2,-6.31)],-.66,.67,BRASS,GOLD,.08)
    # This path begins at the inner roof, descends to the lip, then flares
    # up the exterior. Faceted normals carry the warm highlights around the rim.
    f.tower(56,(-7,1.02),[
        (-7.66,4.35,BRASS),(-8.27,5.26,COPPER),(-10.7,6.14,IRON),
        (-17.3,6.68,COPPER),(-22.1,7.79,BRASS),(-25.81,9.32,COPPER),
        (-28.1,11.27,IRON),(-28.6,11.52,BRASS),(-28.6,12.4,RIM),
        (-28.36,12.94,GOLD),(-27.75,13.08,BRASS),(-26.88,13.1,RIM),
        (-26.56,13.06,LAMP),(-26.36,12.78,GOLD),(-26.1,12.21,COPPER),(-25.4,11.41,GOLD),
        (-24.2,10.69,BRASS),(-23.84,10.73,GOLD),(-23.35,10.45,RIM),
        (-23.08,10.09,BRASS),(-22.76,9.98,GOLD),(-20.52,9.13,BRASS),
        (-17.05,8.25,GOLD),(-13.56,7.86,BRASS),(-11.88,7.84,GOLD),
        (-11.3,7.97,RIM),(-10.94,7.89,LAMP),(-10.45,7.98,GOLD),(-10,7.68,RIM),
        (-8.49,7.43,BRASS),(-7.03,6.6,GOLD),(-6.1,4.82,RIM),
        (-5.93,4.83,GOLD),(-5.61,4.59,BRASS),(-5.28,1,IRON)])
    for i in range(12):
        face = f.child(yaw=tau*i/12)
        face.diamond(0,-14.13,1.5,2.4,7.46,8.27,INDIGO,RIM)
        face.diamond(0,-14.13,.73,1.31,8.24,8.47,LAMP)
        face.diamond(0,-20.56,.62,1.44,8.82,9.68,RIM,GOLD)
    f.tower(16,(-34.41,.76),[(-33.64,1.69,BRASS),(-32.07,2.4,IRON),
              (-30.42,2.58,IRON),(-29.44,2.24,BRASS),(-28.4,1.4,IRON),
              (-27.94,.85,GOLD),(-9.13,.64,IRON),(-6.61,1.46,BRASS)])


def material(name, roughness, metallic, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    tree = m.node_tree
    bs = tree.nodes['Principled BSDF']
    bs.inputs['Roughness'].default_value = roughness
    bs.inputs['Metallic'].default_value = metallic
    if glow:
        bs.inputs['Emission Color'].default_value = (*glow,1)
        bs.inputs['Emission Strength'].default_value = 1.8
    paint = tree.nodes.new('ShaderNodeVertexColor')
    paint.layer_name = 'Rime'
    tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
    return m


def make(builder, palette):
    POINTS.clear()
    FACES.clear()
    TINTS.clear()
    builder(Frame())
    mesh = bpy.data.meshes.new(builder.__name__ + '-geometry')
    mesh.from_pydata(POINTS, [], FACES)
    mesh.update()
    assert not mesh.validate(verbose=True), builder
    mesh.calc_loop_triangles()
    degenerate = [t for t in mesh.loop_triangles if t.area < 1e-7]
    print('QUALITY',builder.__name__,len(mesh.loop_triangles),len(degenerate),
          [([POINTS[k] for k in tri.vertices]) for tri in degenerate[:2]],flush=True)
    assert not degenerate
    obj = bpy.data.objects.new(builder.__name__, mesh)
    bpy.context.collection.objects.link(obj)
    for m in palette:
        mesh.materials.append(m)
    tint = mesh.color_attributes.new(name='Rime',type='BYTE_COLOR',domain='CORNER')
    for face,color in zip(mesh.polygons,TINTS):
        face.material_index = 2 if color==LAMP else 3 if color==GLASS else 1 if color in METAL else 0
        rgb = [byte/255 for byte in bytes.fromhex(color)]
        # Subtle cool bounce from the ice. Byte layers accept sRGB and export
        # linear COLOR_0. Avoid random speckle on the moving metal.
        fade = RNG.uniform(.952,1) if builder==bell else 1
        shade = .92+min(.08,max(0,face.normal.z)*.08)
        for idx in face.loop_indices:
            z = POINTS[mesh.loops[idx].vertex_index][2]
            bounce = max(0,1-z/31) if builder==bell else 0
            tint.data[idx].color_srgb = (rgb[0]*fade*shade, min(1,rgb[1]*fade*shade+.03*bounce),
                                          min(1,rgb[2]*fade+.07*bounce),1)
    return obj


def export(obj):
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = OUT / (obj.name + '.glb')
    result = bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
                                      export_yup=True,export_cameras=False,export_lights=False)
    assert result == {'FINISHED'}
    blob = path.read_bytes()
    magic,version,total,size,kind = struct.unpack_from('<4sIII4s',blob)
    assert magic==b'glTF' and version==2 and total==len(blob) and kind==b'JSON'
    doc = json.loads(blob[20:20+size])
    raw = memoryview(blob)[28+size:]
    primitives = doc['meshes'][0]['primitives']
    points = []
    triangles = 0
    for batch in primitives:
        attr = batch['attributes']
        assert 'COLOR_0' in attr and 'NORMAL' in attr
        acc = doc['accessors'][attr['POSITION']]
        view = doc['bufferViews'][acc['bufferView']]
        assert acc['componentType']==5126 and acc['type']=='VEC3'
        offset = view.get('byteOffset',0)+acc.get('byteOffset',0)
        stride = view.get('byteStride',12)
        points.extend(struct.unpack_from('<3f',raw,offset+i*stride) for i in range(acc['count']))
        triangles += doc['accessors'][batch['indices']]['count']//3
    radius = max(hypot(x,z) for x,y,z in points)
    bounds = [[round(min(v),4),round(max(v),4)] for v in zip(*points)]
    high = 0
    if obj.name=='bell':
        high = max(hypot(x,z) for x,y,z in points if y>23)
        assert radius<=58 and high<=48 and 300<=bounds[1][1]<=325
    else:
        assert radius<14 and bounds[1][1]==0 and bounds[1][0]>-36
    evidence = dict(triangles=triangles, primitives=len(primitives), bounds=bounds,
                    radius=round(radius,3), upper_radius=round(high,3), bytes=len(blob))
    print('VERIFIED',obj.name,evidence,flush=True)
    return evidence


def preview():
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 7
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new('Frost sunrise')
    scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes.get("Background")
    sky.inputs[0].default_value = (.47,.61,.92,1)
    sky.inputs[1].default_value = .86
    sun = bpy.data.lights.new(name='First light',type='SUN')
    sun.energy = 3.5
    sun.color = (1,.78,.62)
    sunlight = bpy.data.objects.new('First light',sun)
    scene.collection.objects.link(sunlight)
    sunlight.rotation_euler = Vector((-.47,-.28,.64)).to_track_quat('Z','Y').to_euler()
    camera = bpy.data.objects.new('Tower', bpy.data.cameras.new('Proof lens'))
    scene.collection.objects.link(camera)
    scene.camera = camera
    for name, eye, goal, width, height, lens in [
            ('elevation',(158,-482,194),(0,0,160),460,1040,48),
            ('bell-pass',(24,-108,216),(0,0,222),890,620,43),
            ('clock-pass',(-23,-106,153),(0,0,132),880,590,43),
            ('gallery',(-108,-132,109),(0,0,68),760,620,48)]:
        camera.data.lens = lens
        camera.location = eye
        camera.rotation_euler = (Vector(goal)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.filepath = str(QA/(name+'.png'))
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    QA.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    materials = [
        material('Carillon — porcelain',.72,.02),material('Carillon — bronze',.31,.43),
        material('Carillon — hearth',.39,.03,(1,.45,.048)),
        material('Carillon — winterglass',.25,.11,(.085,.55,.87))]
    tower, bell_body = [make(model,materials) for model in (bell,clapper)]
    observations = {mesh.name:export(mesh) for mesh in [tower,bell_body]}
    assert sum(v['triangles'] for v in observations.values())<150000
    assert sum(v['primitives'] for v in observations.values())<13
    (QA/'geometry.json').write_text(json.dumps(observations,indent=2),encoding='utf8')
    bell_body.location.z = PIVOT
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Carillon.blend'))
    if '--proof' in sys.argv:
        preview()
