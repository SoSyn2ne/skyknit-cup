"""Harvest gate at the summit. All dimensions use Godot metres, Y up.

Fly through -Z below the clock. The western grain chute empties into a
catch bin. The eastern hoist lifts filled sacks to the winding gallery.
Run tools/world_tour_blender.ps1 -Model meadow_granary.
"""
import json
from math import cos, sin, pi, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, material, tone
from meadow_mill import Joinery, STONE, BRASS, PAINT, CLOTH, TILE, GLASS
from tour_paint import painted_glb

ART = ROOT / "godot/art/meadow"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/meadow_granary"
SIDES = (-1, 1)
SALT, WHEAT, FLOUR, AMBER = "f4d9af", "f3be56", "fff2cf", "db9136"
RED, CHERRY, INK, PEACH = "943540", "bd4142", "251f30", "da6e45"
OAK, BARK, FIR, MALT = "9f4b31", "5c2f2b", "71392e", "bc6a35"
IRON, TEAL, VERDE, SKY = "28364a", "185863", "238082", "51b6ac"
GOLD, LEMON, GLINT, COPPER = "eaa039", "ffdc61", "fff5a6", "9e5129"
PLASTER, ROSE, TERRA = "da9f67", "d39c80", "b76f46"
WARDS = (TEAL, VERDE, "2d9190", "3ca7a0", "257479")
CROCKS = (CHERRY, PEACH, TERRA, "d56634", "e68c4d")
BOARDS = ("c47139", "b25831", "bf6532", "db8b48", "ba5f30", "d07739")


def local(g, x, y, z, angle=0.):
    """Move the local carving plane with its outward normal along Z."""
    u, n = V((cos(angle), 0., -sin(angle))), V((sin(angle), 0., cos(angle)))
    origin = V((x, y, z))
    g.place = lambda p: origin + u*p[0] + Y*p[1] + n*p[2]


def ring(cx, cy, cz, r, a):
    return V((cx + r*sin(a), cy, cz + r*cos(a)))


def radial(g, cx, y, cz, r, a):
    local(g, *ring(cx, y, cz, r, a), a)


def scale_roof(g, cx, y, cz, radius, height, palette, rows, count):
    g.place = V
    # A curved profile, dropping cheeks and lapped courses give the domed
    # roof a recognisable scallop below each raised copper seam.
    def size(t):
        return radius * (1. - .89*t + .13*sin(pi*t))

    def site(a, t, lift=0.):
        return ring(cx, y + height*t, cz, size(t) + lift, a)

    g.tiers([(cx, y+height*k/rows, cz, size(k/rows)-.21, size(k/rows)-.21)
             for k in range(rows+1)], count, palette[0], TILE, 'underfelt')
    for layer in range(rows):
        scales = max(7, count - 2*layer)
        for i in range(scales):
            az = (i + .5*(layer % 2))*tau/scales
            sections = []
            for j in range(4):
                h = j/3.
                a = az + (2*h-1)*pi*.99/scales
                sections.append([
                    site(a, (layer-.205*sin(pi*h))/rows, .4),
                    site(a, (layer+.45)/rows, .24),
                    site(a, (layer+1.04)/rows, .07),
                    site(a, (layer+1.04)/rows, -.18),
                    site(a, (layer-.205*sin(pi*h))/rows, -.06)])
            tile = palette[(i*7+3*layer+int(sin(i*2.6+layer)*7)) % len(palette)]
            g.piece(sections, lambda j,k,p: tone(tile, (1.12, .95, .66, .64, .46)[k]),
                    TILE, 'fish-scale tile')
    if radius > 15.:
        for j in range(8):
            g.tube([site(j*pi/4, i/12, .43) for i in range(13)], .23,
                   GOLD, BRASS, 5, 'bonnet seam')
    g.tiers([(cx, y+height+off, cz, radius*k, radius*k)
             for off,k in ((-.75,.161),(.3,.155),(1.,.093),(1.2,.044))],
            16,[COPPER, GOLD, LEMON, GOLD], BRASS,'cupola')


def kiln(g, cx, cz, h, crown):
    g.place = V
    # Smaller adjoining drums have funnel feet terminating in sack doors.
    levels = [(-42., 14.), (6., 14.), (7.8, 13.3), (12., 13.1), (15., 13.8),
              (16., 13.6), (17., 11.3), (22., 11.3), (30., 12.55),
              (h-8., 12.55), (h-7., 12.9), (h-6., 12.8), (h-.7, 12.45),
              (h, 14.2), (h+1., 14.2)]
    g.tiers([(cx,y,cz,r,r) for y,r in levels], 22,
            [TERRA, PLASTER, SALT, PLASTER, SALT, MALT, BARK, IRON, MALT,
             SALT, OAK, GOLD, FIR, OAK, GOLD], STONE, 'grain drum')
    for k in range(16):
        a = tau*k/16
        radial(g, cx, 0., cz, 12.38, a)
        g.box(0., (h+23)/2, 0., .73, h-37., .75, OAK, PAINT, 'stave')
        g.box(0., h-3.8, 0., 3.1, 4.6, .48, TEAL if k%2 else IRON,
              PAINT, 'vent')
        if k%2 == 0:
            g.box(0., h-3.8, .28, .41, 4.8, .39, SALT)
        if k%4 == 0:
            g.beam((0,22,0), (0,12,1.1), 2., 2.4, IRON)
    g.place = V
    for y in [30., (h+21.)*.5, h-9.]:
        g.tube([(cx,y-1.,cz),(cx,y+.86,cz)], 13.05, RED, PAINT, 22, 'barrel hoop')
        g.tube([(cx,y+.67,cz),(cx,y+.93,cz)], 13.18, WHEAT, BRASS, 22, 'pinstripe')
    scale_roof(g, cx, h+1., cz, 14.3, 14., crown, 3, 15)
    g.tube([(cx,h+16.,cz),(cx,h+19.1,cz)], [.9,.26], GOLD, BRASS, 8, 'spindle')


def main_drum(g, side):
    g.place = V
    x = 79.*side
    # Travertine plinth, lower store, the oak belly and painted frieze.
    profile = [(-42.,22.,FIR), (1.,22.,TERRA), (2.,21.,SALT),
               (14.,20.,PLASTER), (15.,20.85,SALT), (17.,20.7,SALT),
               (20.,18.65,RED), (25.,18.25,MALT), (31.,19.4,PLASTER),
               (34.,19.42,SALT), (35.,18.3,IRON), (91.,18.3,BARK),
               (92.,19.5,GOLD), (94.,19.5,CHERRY),
               (95.,18.,PLASTER), (111.,18.,SALT), (112.,19.,RED),
               (114.,19.2,PLASTER), (117.,19.25,FLOUR), (118.4,21.6,FIR),
               (119.,22.,MALT), (120.,22.,GOLD)]
    g.tiers([(x,y,0.,r,r) for y,r,c in profile], 36, [c for y,r,c in profile],
            STONE, 'harvest tower')
    for i in range(28):
        a = tau*i/28
        radial(g,x,0.,0.,18.35,a)
        w = 4.11
        section = [(-w/2.,-.48), (w/2.,-.48), (w/2.,.15),
                   (w*.44,.61), (-w*.44,.61), (-w/2.,.15)]
        c = BOARDS[(i*7 + (i%5)*2 + side) % len(BOARDS)]
        g.piece([[(u, y, d) for u,d in section] for y in (34.5, 91.7)],
                lambda j,k,p: tone(c,[.39,.44,.53,.87,1.,.73][k]),
                PAINT,'milled board')
        g.box(0., 115.5, .99, 2.4, 2.86, .9, RED if i%2 else TEAL, PAINT, 'dentil')
        if i%2 == 0:
            for y in (39., 65., 88.):
                g.tube([(0., y, 1.09), (0., y, 1.64)], .34, LEMON, BRASS, 6, 'washer')
    g.place = V
    for y in (35., 39., 65., 88., 91.):
        g.tube([(x,y-1.,0.),(x,y+1.,0.)], 19.56, RED if y != 65. else TEAL,
               PAINT, 36, 'iron hoop')
        g.tube([(x,y+.69,0.),(x,y+1.14,0.)], 19.78, GOLD, BRASS, 36, 'ferrule')
    for i in range(12):
        a = tau*i/12
        radial(g,x,0.,0.,17.98,a)
        g.box(0., 100.85, .26, 4.7, 8.64, .47, IRON, PAINT, 'vent')
        for y in (98.,99.9,101.8,103.7):
            g.beam((-2.24,y,.54),(2.24,y,.54),.61,1.05,VERDE)
        g.disk((0.,105.,.7), Z, 2.35, 2.44, .52, TEAL, PAINT, 'vent fan', 8)
        g.arch(0., 105., 2.35, 2.4, .77, .32, 1.33, WHEAT, 6)
        g.box(0.,96.6,.91, 6.15,.76,1.31,SALT)
        g.box(3.86,102.,.41,.83,15.,1.46,FIR)
        radial(g,x,0.,0.,19.7,a)
        g.beam((0,34,-1.),(0.,15.,1.16), 1.31, 1.36, OAK, PAINT, 'strut')
        g.beam((0.,89.,-.9),(0.,93.,3.51), .91,1.72,OAK)
    for y, r in ((32.,21.85), (93.,23.23)):
        g.place = V
        g.tube([(x,y-.78,0.),(x,y+.51,0.)],r,FIR,PAINT,36,'inspection gallery')
        g.tube([(x,y+.29,0.),(x,y+.71,0.)],r+.22,GOLD,BRASS,36,'gilded edge')
        for j in range(24):
            radial(g,x,0.,0.,r-.82,j*tau/24)
            g.box(0.,y+2.71,0.,.52,5.22,.69,RED)
        g.place = V
        for off in (2.5,5.1):
            g.tube([ring(x,y+off,0.,r-.82,j*tau/32) for j in range(33)],
                   .255, WHEAT if off>3 else RED, PAINT,5,'guardrail')
    for front in (-1,):
        local(g,x,0.,front*19.5,pi)
        g.box(0., 61., 0., 12.6, 49., 2.7, RED, PAINT, 'wheat placard')
        g.panel([(-6.3,37.),(0.,32.),(6.3,37.)], .34,1.35,RED)
        for f in SIDES:
            g.box(5.71*f,61.,1.42,.49,48.,.41,LEMON,BRASS,'border')
        g.wheat(0.,47.,1.64,28.,LEMON)
        for yy in (43.,78.):
            g.tube([(-4.2,yy,1.61),(4.2,yy,1.61)],.33,GOLD,BRASS,6,'border')
    scale_roof(g, x, 119.8, 0., 22., 21.6, WARDS if side==-1 else CROCKS, 5, 24)
    g.tube([(x,141.,0.),(x,146.7,0.)],[1.,.38],GOLD,BRASS,10,'bonnet needle')
    g.disk((x,146.77,0.), Y, 1.27, 1.27, 1.37, LEMON, BRASS, 'wheat finial', 10)


def clock_face(g, face):
    local(g,0.,127.,face*13.8,0. if face==1 else pi)
    for back, front, radius, color, mat in (
        (0., 2.41, 14.5, FIR, PAINT), (2.28, 3.02, 14.24, GOLD, BRASS),
        (2.98,3.77,13.77,TEAL,PAINT),(3.69,4.22,12.7,LEMON,BRASS),
        (4.09,4.58,12.21,INK,PAINT), (4.42,4.74,11.8,FLOUR,STONE)):
        g.tube([(0.,0.,back),(0.,0.,front)],radius,color,mat,48,'chapter ring')
    for i in range(12):
        a = i*tau/12
        c, s = cos(a), sin(a)
        g.beam((9.22*c,9.22*s,4.89),(11.3*c,11.3*s,4.89),1.12 if i%3==0 else .67,
               .71, RED if i%3==0 else TEAL, PAINT,'hours')
        g.disk((13.18*c,13.18*s,3.92), Z, .37,.37,.42, GLINT, BRASS, 'hour stud',7)
        for j in range(1,5):
            t = a+j*tau/60
            g.beam((10.7*cos(t),10.7*sin(t),4.83),(11.33*cos(t),11.33*sin(t),4.83),
                   .26,.39,COPPER,BRASS,'minutes')
    for a,length,w,p in ((2.39,7.94,1.37,5.13), (.81,10.08,1.1,5.59)):
        g.grain((-1.92*cos(a),-1.92*sin(a)),(length*cos(a),length*sin(a)),w,p,INK,PAINT)
    g.disk((0.,0.,6.05), Z, 1.45,1.45,1.38,GOLD,BRASS,'clock boss',16)
    for side in SIDES:
        g.grain((side*11.7,-8.2),(side*22.,-4.),1.12,2.36,WHEAT)
        g.grain((side*12.4,-7.1),(side*22.,-1.),.95,2.36,GOLD)
    g.place = V


def linked_granaries(g):
    # Stack the long keystones on the shallow parabolic arch, giving the
    # flight corridor coffered ribs and a continuous vaulted soffit.
    g.place = V

    def soffit(x):
        return 111.3+9.*(1.-(x/66.)**2)

    for i in range(32):
        x1 = -66.+132*i/32
        x2 = x1+132./32-.046
        g.piece([[(x,soffit(x),-13.8),(x,soffit(x),13.8),(x,122.,13.8),(x,122.,-13.8)]
                 for x in (x1,x2)], SALT if i%2 else PLASTER, STONE, 'voussoir')
    for z in (-14.,-7.,0.,7.,14.):
        rings = []
        for i in range(37):
            x = -66+132*i/36
            y = soffit(x)-1.11
            rings.append([(x,y+dy,z+dz) for dy,dz in
                          ((0.,-.67),(0.,.67),(.42,1.08),(2.7,1.08),(2.7,-1.08),(.42,-1.08))])
        g.piece(rings, lambda j,k,p: tone(FIR if z else TEAL, (.9,1.,1.24,.75,.64,1.1)[k]),
                PAINT,'arch rib')
        if abs(z)>13.:
            g.tube([(x,soffit(x)+.42,z*1.08) for x in range(-66,67,3)],
                   .55,WHEAT,BRASS,6,'arch moulding')
    for x in range(-60,61,12):
        g.box(x,soffit(x)-.2,0.,1.54,1.33,28.07,RED)
    g.box(0.,122.6,0.,131.,2.02,29.,RED)
    g.box(0.,129.,0.,130.,11.6,23.2,TEAL)
    for side in SIDES:
        local(g,0.,0.,11.71*side,0. if side==1 else pi)
        for i in range(8):
            for sign in SIDES:
                x = sign*(16.+6.12*i)
                g.box(x,128.32,.17,5.08,8.73,.49,IRON,PAINT,'frame')
                g.box(x,128.16,.47,4.43,7.79,.3,'6fb7cf',GLASS,'sunlight')
                g.box(x,128.16,.75,.41,8.41,.5,GOLD,BRASS)
                g.box(x,128.16,.75,4.67,.5,.5,SALT)
                g.box(x,123.95,.91,5.77,.67,1.5,WHEAT)
                g.box(x+sign*2.92,128.64,1.56,.83,11.34,2.39,OAK)
                g.beam((x-sign*2.55,130.6,1.65),(x+sign*1.6,134.55,1.65),
                       .64,1.11,GOLD,BRASS)
        g.box(0.,133.62,1.23,130.,1.71,3.53,CHERRY)
        g.box(0.,134.58,1.96,131.,.61,3.66,WHEAT)
        for x in (-56.,-46.,-36.,-26.,26.,36.,46.,56.):
            g.wheat(x,soffit(x)+1.2,2.42,7.5-.095*(56.-abs(x)),LEMON)
        for sign in SIDES:
            path = bez((sign*15.,122.,3.95),(sign*28.,115.85,4.24),
                       (sign*45.,113.57,4.53),(sign*62.,119.,3.74),20)
            g.tube(path,.22,LEMON,BRASS,5,'garland')
            for k in range(1,len(path),2):
                a,b = path[k-1],path[k]
                m = a.lerp(b,.52)-Y*(4.3 if k%3 else 5.)+Z*.52
                g.piece([[a+Z*d,b+Z*d,m+Z*d] for d in (0.,.27)],
                        [RED,VERDE,SALT,CHERRY,AMBER][(k+sign)%5],CLOTH,'swallow flag')
        g.place = V
        clock_face(g,side)
    # Copper roof vault spans the bridge from silo to silo. Each standing
    # seam hooks over both eaves and surrounds the longitudinal skylight.
    def roof(x,i,dr=0.):
        return (x,134.48+(5.98+dr)*sin(pi*i/18.),(15.8+dr)*cos(pi*i/18.))
    for i in range(18):
        g.piece([[(x,y,z) for x,y,z in
                  (roof(j,i),roof(j,i+1),roof(j,i+1,-.97),roof(j,i,-.97))]
                 for j in (-66.,66.)], WARDS[(i+2)%5] if i not in (8,9) else GOLD,
                TILE if i not in (8,9) else BRASS,'barrel vault')
    for x in range(-64,65,8):
        g.tube([roof(x,i,.13) for i in range(19)],.37,WHEAT if x%16==0 else SKY,
               BRASS,5,'standing seam')
    g.tube([(-66.,140.64,0.),(66.,140.64,0.)],.68,COPPER,BRASS,10,'ridge')
    for side in SIDES:
        local(g,side*59.7,0.,0.)
        for z in (-11.5,11.5):
            g.box(0.,92.9,z,5.91,40.,5.14,RED)
            for y in (81.,95.,108.,111.):
                g.box(0.,y,z,6.47,1.47,5.87,WHEAT,BRASS)
            g.beam((side*7.7,62.,z),(0.,83.,z),3.2,4.26,OAK)
            g.beam((side*8.,94.,z),(-side*4.1,111.,z),2.1,3.84,OAK)
        g.box(0.,92.51,0.,4.4,39.,20.8,TEAL)
        # Raised detail on the interior walls seen directly in the pass.
        radial(g,side*57.31,0.,0.,.01,-side*pi/2)
        g.wheat(0.,80.,.54,25.,LEMON)
        g.place = V


def spillway(g):
    # A single continuous U-shaped open spiral, rolled metal lips and
    # triangular braces. At the delivery end it meets a tapering wooden bin.
    g.place = V
    n = 88

    def chute(t, w=0., h=0.):
        a = .335*pi+1.37*tau*(1.-t)
        return ring(-79.,89.7-51.*t+h,0.,23.24+w,a)

    bins = [(-2.59,2.53),(-2.17,-.52),(-1.32,-1.03),(1.32,-1.03),(2.17,-.52),
            (2.59,2.53),(1.84,2.47),(1.62,.29),(1.1,-.14),(-1.1,-.14),
            (-1.62,.29),(-1.84,2.47)]
    g.piece([[chute(i/n,w,h) for w,h in bins] for i in range(n+1)],
            lambda j,k,p: (OAK, AMBER, PEACH, TERRA, RED, LEMON,
                           WHEAT, AMBER, MALT, MALT, AMBER, WHEAT)[k],
            PAINT,'corkscrew spillway')
    for side in SIDES:
        g.tube([chute(i/n,side*2.23,2.52) for i in range(n+1)],
               .34,GOLD,BRASS,6,'rolled lip')
    for i in range(1,23):
        t = i/23
        g.beam(chute(t,-5.21,-4.59),chute(t,1.02,-1.43),1.14,1.35,FIR)
        g.beam(chute(t,-4.91,-1.38),chute(t,2.57,-1.13),1.05,1.12,RED)
        g.tube([chute(t,w,h) for w,h in bins[:6]],.26,VERDE,PAINT,5,'channel clamp')
    end = chute(1.)
    g.tiers([(end.x,h,end.z+d,w,r) for h,d,w,r in
             ((27.,0.,1.19,1.32), (30.,0.,1.31,1.74),(37.,-1.3,4.22,5.81),
              (38.,-1.3,4.48,6.19))], 12, [IRON,TEAL,VERDE,GOLD], PAINT,'catch hopper')
    g.disk((end.x,37.88,end.z-1.4), Y, 4.1,5.75,.54,WHEAT,STONE,'harvest',12)
    for q in (-1.,1.):
        g.beam((end.x,38.,end.z+q*3.97),(end.x,19.,end.z+q*3.97),1.1,1.7,OAK)
        g.beam((end.x,27.,end.z+q*3.97),(end.x-7.,17.,end.z+q*3.97),1.3,1.54,FIR)


def cog(g, x, y, z, r, teeth):
    g.tube([(x+r*cos(tau*i/36),y+r*sin(tau*i/36),z) for i in range(37)],
           .114*r,COPPER,BRASS,8,'pinion')
    for i in range(teeth):
        a = tau*i/teeth
        d = V((cos(a),sin(a),0.))
        p = V((x,y,z))
        g.beam(p+d*(r*1.043),p+d*(r*1.22),r*2.65/teeth,r*.23,GOLD,BRASS,'cog')
        if i%3==0:
            g.beam(p,p+d*r,r*.131,r*.137,IRON,BRASS,'spoke')
    g.tube([(x,y,18.32),(x,y,z+1.39)],r*.207,IRON,BRASS,16,'axle')
    g.disk((x,y,z+1.83),Z,r*.194,r*.194,r*.112,LEMON,BRASS,'hub',10)


def sack(g,x,y,z,s):
    local(g,x,y,z)
    g.tiers([(s*dx,s*h,0.,s*w,s*r) for h,w,r,dx in
             ((0.,1.39,1.15,0.),(.63,1.91,1.56,.14),(2.54,2.,1.68,0.),
              (3.54,1.63,1.31,-.06),(4.4,.43,.31,-.27),
              (4.72,.45,.34,-.14),(5.16,1.,.86,-.29))],
            9,[MALT,PLASTER,SALT,FLOUR,AMBER,RED,SALT],CLOTH,'tied sack',
            rough=.09,smooth=True)
    g.tube([(-.21*s,4.32*s,0.),(-.17*s,4.71*s,0.)],s*.59,RED,PAINT,8,'knot')
    g.disk((0.,2.24*s,1.59*s),Z,.79*s,.93*s,.31*s,RED,CLOTH,'seal',8)
    g.place = V


def sack_lift(g):
    g.place = V
    # A cantilevered gantry with a working return line to the winch.
    for x in (63.2,73.1):
        g.box(x,96.,24.,1.42,1.8,19.,OAK)
        g.beam((x,80.,14.6),(x,96.,32.),1.61,1.45,RED)
        g.box(x,81.7,15.94,1.42,28.6,2.,FIR)
        g.box(x,96.3,31.88,2.22,2.73,2.34,GOLD,BRASS,'gantry cap')
    g.box(68.15,97.,31.88,13.83,1.34,1.72,OAK)
    g.box(68.15,98.,31.88,14.24,.55,2.4,WHEAT)
    for z in (29.83,32.4):
        g.tube([(68.1,94.,z-.63),(68.1,94.,z+.63)],2.2,IRON,BRASS,16,'block')
        g.disk((68.1,94.,z+.66),Z,1.62,1.62,.6,GOLD,BRASS,'pulley hub',10)
    g.tube([(68.1,97.,31.),(68.1,93.,31.)],.74,RED,PAINT,8,'hook')
    for x in (66.31,69.87):
        g.tube([(x,94.,31.04),(x,68.41,31.04)],.244,WHEAT,CLOTH,7,'hemp line')
    g.tube([(66.31,94.,31.04),(67.,95.7,31.04),(68.9,95.7,31.04),(78.,75.,26.)],
           .22,WHEAT,CLOTH,6,'running rope')
    g.tube([(68.1,68.43,30.36),(68.1,68.43,31.84)],1.84,COPPER,BRASS,16,'tackle')
    for dx in SIDES:
        for dz in SIDES:
            g.tube([(68.1,68.,31.),(68.1+5.72*dx,57.4,31.+dz*4.91)],
                   .236,WHEAT,CLOTH,6,'harness')
        g.box(68.1+dx*5.82,58.16,31.,.56,2.71,10.62,RED)
    g.box(68.1,57.12,31.,12.5,1.03,10.81,FIR)
    for dz in SIDES:
        g.box(68.1,58.18,31.+dz*5.,12.33,1.91,.76,RED)
        g.box(68.1,59.17,31.+dz*5.,12.53,.41,.81,WHEAT)
    for j in range(2):
        for i in range(3):
            sack(g,64.39+3.65*i,57.67,29.27+3.55*j,.89+.04*((2*i+j)%3))
    sack(g,67.,61.8,30.2,.84)
    cog(g,84.,71.,23.66,9.38,24)
    cog(g,79.,56.64,23.71,4.42,15)
    for x in (62.1,74.3):
        g.box(x,24.,23.42,1.27,26.,1.24,RED)
        g.beam((x,24.,23.42),(x,32.,33.),1.4,1.69,OAK)
    g.box(68.1,32.,27.24,15.,2.,17.,FIR)
    for x,z,k in ((64.,24.,.99),(68.,24.,.85),(72.,24.,1.),(64.,30.,.94),(69.,29.,.91)):
        sack(g,x,33.,z,k)


def sculpt(g):
    # The two wooden towers have different neighbours and machinery; fronts
    # are open to inspection from +Z, the reverse side carries the sheaf.
    for sign in SIDES:
        main_drum(g,sign)
        kiln(g,sign*104.,19.,79. if sign==-1 else 68.,CROCKS)
        kiln(g,sign*104.,-19.,61. if sign==-1 else 86.,WARDS)
    linked_granaries(g)
    spillway(g)
    sack_lift(g)


def check_portal(g):
    # Test every connected polygon's bounding extent, including hanging
    # ropes and ornaments. A check on the vertices alone misses crossbeams.
    half_width = 120.
    soffit = 150.
    for face in g.faces:
        x, _, y = zip(*(g.vertices[i] for i in face))
        lo, hi = min(x), max(x)
        if min(y)<110. and max(y)>0.:
            half_width = min(half_width,max(lo,-hi))
        if lo<52. and hi>-52.:
            soffit = min(soffit,min(y))
    assert half_width>=52. and soffit>=110., (half_width,soffit)
    return half_width,soffit


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Joinery('Harvest clock and granaries')
    sculpt(g)
    width,height = check_portal(g)
    count = sum(len(face)-2 for face in g.faces)
    assert count <= 105000, count
    materials = [material('Chalk mortar', .87), material('Hammered brass', .36, .41),
                 material('Waxed chestnut', .61), material('Hemp', .85),
                 material('Patinated scale tiles', .44, .14),
                 material('Toplight', .29, .08, (.043,.067,.082))]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    obj['clear_span_m'] = 2*width
    obj['clear_height_m'] = height
    path = ART/'granary.glb'
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic, version, size, length, kind = struct.unpack('<4sIII4s', f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(f.read(length))
    draws = scene['meshes'][0]['primitives']
    assert len(draws)==len(materials)
    attrs = scene['accessors']
    assert sum(attrs[draw['indices']]['count'] for draw in draws)==3*count
    points = [attrs[d['attributes']['POSITION']] for d in draws]
    low = [min(a['min'][i] for a in points) for i in range(3)]
    high = [max(a['max'][i] for a in points) for i in range(3)]
    assert low[1]==-42. and high[1]<=149., (low,high)
    assert max(-low[0],high[0])<=120. and max(-low[2],high[2])<=37.5, (low,high)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meadow_granary.blend'))=={'FINISHED'}
    audit = dict(file=path.name,bytes=size,draws=len(draws),triangles=count,
                 min=low,max=high,clear_span=2*width,clear_height=height,parts=dict(g.parts))
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('PASS granary',count,'triangles',low,high,'opening',width*2,height,flush=True)


if __name__ == '__main__':
    build()
