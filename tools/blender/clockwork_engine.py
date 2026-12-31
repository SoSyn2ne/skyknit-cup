"""Hall of the Solar Pendulum, in Y-up Godot metres. Arrival is from +Z.

Build with python -B tools/world_tour_blender.py clockwork_engine.
Orbit hubs at (0, 0, +/-100) face out of the hall; pendulum pivots at
(+/-56, 35, 0) face inwards. Both CG mechanisms turn around local +Z.
"""
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, material
from meadow_bakery import Mason
from tour_paint import painted_glb

ART = ROOT / 'godot/art/clockwork'
WOOD, BRASS, HONEY, GLASS = range(4)
BLACK, WINE, PLUM, CEDAR, RED = '211a32','591a30','39243a','944536','bc4940'
PATINA, SEA, SKY, BLUE, NAVY = '156368','29acac','91efff','175392','0c2551'
RUST, COPPER, GOLD, PALE, IVORY = '7b3619','c87525','f5aa34','ffdc79','ffefbf'
AMBER, BERRY = 'ff792a','e42d46'
SIDES = (-1, 1)


def lathe(g, profile, n, mat, name, a=0., b=tau):
    """Turn a painted moulding around the Z axis, with a closed cut at the join."""
    if b-a == tau:
        b -= .0001
    rings = []
    for j in range(n+1):
        t = a+(b-a)*j/n
        rings.append([(r*cos(t),r*sin(t),z) for r,z,c in profile])
    g.piece(rings,lambda j,i,p: profile[i][2],mat,name)


def band(g, radius, z, width, depth, color, n=32, mat=BRASS, a=0., b=tau):
    lo,hi = radius-width/2,radius+width/2
    lathe(g,[(lo,z-depth,color),(hi,z-depth,color),(hi,z,color),(lo,z,color)],
          n,mat,'turned bead',a,b)


def radial(g, angle, points, back, front, color, mat=BRASS, name='chased brass'):
    """Polygon specified as radius, tangential offset from the centre line."""
    c,s = cos(angle), sin(angle)
    g.relief([(r*c-u*s,r*s+u*c) for r,u in points],back,front,color,name,mat)


def lance(g, angle, r0, r1, half, back, front, color, mat=BRASS):
    r = r0+(r1-r0)*.37
    radial(g,angle,[(r0,0),(r,-half),(r1,0),(r,half)],back,front,color,mat,'spear point')


def gem(g,x,y,z,r, color=SEA, n=8):
    g.disk((x,y,z),Z,r*1.33,r*1.33,r*.55,PALE,BRASS,'claw setting',n)
    g.disk((x,y,z+r*.32),Z,r,r,r*.87,color,GLASS,'crown facet',n)


def teeth(g, count, bottom, top, half, front, back, color):
    for j in range(count):
        radial(g,(j+.5)*tau/count,[(bottom,-half),(top,-half*.78),
               (top,half*.78),(bottom,half)],back,front,color,BRASS,'pinion tooth')


def orbit(g):
    # Hollow enamelled flywheel. Circular aperture includes the rectangular
    # clearance corners (42,36) even halfway between two adjacent vertices.
    lathe(g,[(55.9,-2.4,GOLD),(56.6,-3.2,PALE),(64.7,-3.2,GOLD),(66,-2.3,COPPER),
             (66,2.3,RUST),(64.7,3.2,GOLD),(56.6,3.2,PALE),(55.9,2.4,GOLD)],
          96,BRASS,'knurled drum')
    teeth(g,60,65.1,68.8,1.97,2.1,-2.1,GOLD)
    for side in SIDES:
        with g.at(0,0,0,pi if side<0 else 0):
            lathe(g,[(57,3,NAVY),(64.6,3,NAVY),(64.2,3.66,BLUE),(63.3,3.9,NAVY),
                     (57.9,3.9,NAVY),(57.4,3.7,SEA)],72,GLASS,'midnight cloisonne')
            band(g,57,4,.8,1.2,PALE,72)
            band(g,64.25,4,.74,1.3,GOLD,72)
            for j in range(60):
                a = tau*j/60
                if j%5:
                    # Graduations shorten at the half-hour.
                    length = 2.3 if j%5 in (1,4) else 1.6
                    radial(g,a,[(63.85,-.29),(63.85-length,-.2),(63.85-length,.2),
                                (63.85,.29)],3.76,4.21,PALE)
                    if j%5 in (2,3):
                        lance(g,a,57.3,59.5,.54,3.74,4.1,SKY,GLASS)
                    continue
                # A different stone for each season; cardinal houses are suns.
                r = 60.55
                x,y = r*cos(a),r*sin(a)
                if j%15==0:
                    with g.at(x,y,4):
                        for k in range(8):
                            lance(g,a+k*pi/4,1.25,4.5 if k%2==0 else 3.4,.83,
                                  -.2,.55,PALE)
                    gem(g,x,y,4.36,1.92,AMBER)
                else:
                    lance(g,a,56.6,64.7,2.58,3.8,4.38,GOLD)
                    gem(g,x,y,4.23,1.31,SKY,6)
                for hand in SIDES:
                    t = a+hand*.073
                    lance(g,t,58.35,62.64,.77,3.74,4.14,PALE,HONEY)
            # The four bridges fill a short arc at each equinox and solstice.
            for j in range(4):
                a = j*pi/2
                for hand in SIDES:
                    t = a+hand*.137
                    band(g,60.3,4.09,.62,.31,GOLD,4,BRASS,t-.059,t+.059)


def pendulum(g):
    # Origin is the jewel at the escapement. A split wishbone holds a
    # counterweighted sun. The portrait side faces the flight path.
    g.disk((0,0,-.35),Z,4.7,4.7,1.75,COPPER,BRASS,'pivot ring',16)
    gem(g,0,0,.9,2.85,SKY)
    for side in SIDES:
        fork = [(side*x,y) for x,y in [(1.1,9),(2.55,5),(1.7,-7),
                (1.47,-28),(3.7,-38),(2.2,-41),(.33,-29),(.58,-4)]]
        g.relief(fork,-.78,1.1,PALE,'split suspension',BRASS)
        g.tube([(side*1.26,-5,1.08),(side*.94,-27,1.08),(side*2.74,-38,1.06)],
               [.34,.28,.42],RUST,BRASS,5,'suspension channel')
    lance(g,pi/2,3,13,3.45,-1,1.28,GOLD)
    lance(g,pi/2,4,11.8,1.89,1.12,1.44,BLUE,GLASS)
    gem(g,0,7.5,1.5,1.13,SEA)
    with g.at(0,-47,0):
        for j in range(16):
            a = j*tau/16
            tip = 13.85 if j%2==0 else 11.24
            radial(g,a,[(7,-1.52),(9,-1.68),(tip,0),(9,1.68),(7,1.52)],
                   -.88,1.0,GOLD if j%2 else PALE)
            if j%2==0:
                lance(g,a,8.15,12.4,1.01,.97,1.37,AMBER,HONEY)
        lathe(g,[(6,-1.91,COPPER),(8.46,-1.57,RUST),(9.01,-.66,PALE),
                 (9.01,.87,GOLD),(8.24,1.72,PALE),(6.2,2.01,GOLD)],36,BRASS,'radiant bezel')
        g.disk((0,0,1.18),Z,7.25,7.25,1.47,NAVY,GLASS,'azure lens',24)
        for j in range(12):
            a = j*tau/12
            lance(g,a,3.44,6.8,.82,2.13,2.77,PALE if j%3 else SKY,BRASS)
        gem(g,0,0,2.24,3.45,SEA,12)
        g.disk((0,0,5.74),Z,1.31,1.31,.55,IVORY,HONEY,'heart of noon',10)
        g.disk((0,0,-.65),-Z,6.92,6.92,1.45,COPPER,BRASS,'counterweight',16)


def movement(g, teeth_count, wheel, bright=False):
    """Pierced gear, with slender necks cut away between the spokes."""
    teeth(g,teeth_count,8.54,10,15.1/teeth_count,1.02,-.48,wheel)
    lathe(g,[(6.83,-.6,RUST),(9.09,-.6,COPPER),(9.09,.87,wheel),
             (8.75,1.27,wheel),(7.42,1.27,COPPER),(6.83,1.12,wheel)],
          teeth_count*2,BRASS,'brass gear case')
    for j in range(6):
        a=j*pi/3
        radial(g,a,[(1.27,-1.05),(3.4,-.51),(6.03,-.62),(7.23,-1.13),
                    (7.23,1.13),(6.03,.62),(3.4,.51),(1.27,1.05)],-.55,.97,wheel)
    g.disk((0,0,.75),Z,2.78,2.78,1.1,wheel,BRASS,'boss',12)
    g.disk((0,0,1.54),Z,1.51,1.51,.67,IVORY if bright else BLACK,
           HONEY if bright else WOOD,'axle cap',8)
    if bright:
        band(g,7.83,1.36,.39,.35,NAVY,teeth_count)
        for j in range(6):
            a = j*pi/3
            lance(g,a,2.7,6.39,.31,.91,1.13,RUST)
            g.disk((7.8*cos(a),7.8*sin(a),1.32),Z,.41,.41,.27,PALE,BRASS,'rivet',6)


def window(g,grade):
    # A pointed arch surrounds a dahlia of alternating honey and ruby panes.
    # This wall is behind the gears, so the apertures between spokes glow.
    def outline(r, sill):
        return [(-r,sill),(r,sill)]+[(r*cos(i*pi/12),17+1.36*r*sin(i*pi/12))
                                   for i in range(13)]
    for r,z,paint,mat in [(24,0,CEDAR,WOOD),(22.5,.56,GOLD,BRASS),(21.8,1.06,NAVY,WOOD),
                           (20.02,1.39,AMBER,HONEY)]:
        g.relief(outline(r,-32+.47*(24-r)),z-.87,z,paint,'stained lancet',mat)
    for x in (-14,-7,0,7,14):
        g.brace(x,-30,x,22+8*(1-abs(x)/14),1.85,.67,.82,PLUM)
    for y in (-22,-7,7):
        g.brace(-20,y,20,y,1.94,1.,.61,RUST)
    for i in range(-2,3):
        x = i*7
        for y in (-22,-7,7):
            g.relief([(x-1.42,y),(x,y-2.4),(x+1.42,y),(x,y+2.4)],
                     2,2.5,BERRY if i%2 else PATINA,'painted rosette',GLASS)
    with g.at(0,22,2):
        g.disk((0,0,0),Z,17.35,17.35,.77,NAVY,WOOD,'oculus',24)
        band(g,16.69,1.03,1.14,.92,PALE,24)
        for j in range(12):
            a=j*pi/6
            radial(g,a,[(3.93,0),(10.6,-2.55),(15.65,0),(10.6,2.55)],
                   .42,1.1,(PALE if j%2 else AMBER) if grade!=1 else
                   (BERRY if j%2 else PALE),HONEY,'sunset glass')
        gem(g,0,0,1.07,3.48,SEA)
    # Warm reflection in the recessed monitor underneath the wheel.
    g.relief([(-22,-35),(-17,-48),(17,-48),(22,-35)],
             -.66,1.32,NAVY,'instrument bay',GLASS)
    g.brace(-21,-35,21,-35,1.57,.81,.88,GOLD)
    for j in range(-3,4):
        h = (4,7,3,5,9,6,4)[(j+3+grade)%7]
        g.relief([(j*4-1,-46),(j*4+1,-46),(j*4+1,-46+h),(j*4,-45+h),
                  (j*4-1,-46+h)],1.23,1.77,PALE,'gauge',HONEY)


def wall(g,side):
    # Local +Z is inward. The middle bay is recessed for the pendulum.
    g.relief([(-94,-61),(94,-61),(94,31),(86,39),(64,42),(-64,42),
              (-86,39),(-94,31)],-4,0,WINE,'clock case')
    for y,w,c in [(-51,4,COPPER),(-32,2,GOLD),(16,3,RUST),(39,4,PALE)]:
        g.brace(-91,y,91,y,.36,w,1.2,c)
    for index,x in enumerate((-59,0,59)):
        with g.at(x,0,.39):
            window(g,index)
    for x in (-89,-30,30,89):
        g.tiers([(x,y,3,r,r) for y,r in [(-56,5),(-43,6),(-40,4),(27,3.5),
                 (31,5.4),(38,5),(43,2.4)]],8,[BLACK,COPPER,GOLD,PLUM,PALE,COPPER,PLUM],
                BRASS,'bronze caps',pi/8)
    # Asymmetrical gear train. Left and right walls carry different phases.
    for x,y,s,count,d,paint in [(-60,2+side*6,2.37,26,6,GOLD),
                                  (-36,-23+side*6,1.24,14,7,COPPER),
                                  (56,-8-side*4,2.08,24,6,PALE),
                                  (69,19-side*4,1.03,12,7,RUST)]:
        g.tube([(x,y,1),(x,y,d)],[s*1.69,s*1.82],RUST,BRASS,8,'arbor')
        with g.at(x,y,d,scale=s):
            movement(g,count,paint,s>2)
    # Crescent scale under the pendulum, then the horizontal pivot spindle.
    with g.at(0,35,11):
        lathe(g,[(67,-1,COPPER),(76,-1,RUST),(76,.78,GOLD),(75,1.2,BLUE),
                 (68,1.2,NAVY),(67,.9,GOLD)],22,GLASS,'escapement scale',-2.04,-1.10)
        for i in range(-9,10):
            a = -pi/2+i*.049
            lance(g,a,68 if i%3==0 else 70.5,75.1,1.05,1.15,1.55,PALE)
        g.tube([(0,0,-10),(0,0,-5),(0,0,8),(0,0,14)],
               [7.78,6.47,3.16,3.33],GOLD,BRASS,12,'arbor')


def lantern(g):
    # Hanging bell lamps with cobalt ribs and a single drop of molten honey.
    g.tiers([(0,y,0,r,r) for y,r in [(-9,.42),(-6,2.16),(-5,3.4),(4,4.52),
             (6,4.15),(9,1.38),(10,.85)]],8,[GOLD,COPPER,PALE,IVORY,AMBER,GOLD,IVORY],
            HONEY,'lantern glass',pi/8)
    for y,r,h in [(4,5.56,6),(-8,3.61,2.85)]:
        g.tiers([(0,y,0,r*.67,r*.67),(0,y+1.3,0,r,r),(0,y+h,0,r*.26,r*.26)],
                8,[GOLD,PALE,PATINA],BRASS,'lamp cap',pi/8)
    for i in range(6):
        a = i*pi/3+pi/6
        g.tube([(cos(a)*r,y,sin(a)*r) for y,r in [(-6,3.21),(5,4.63)]],
               .39,PLUM,WOOD,4,'cage')
    g.tiers([(0,y,0,r,r) for y,r in [(-12,.18),(-9,1.34),(-7,.49)]],
            6,[GOLD,SEA,PALE],GLASS,'teardrop')


def arch(g,z,end):
    # A cross section through the nave. Gold fillets are inset in the
    # burgundy timber and the narrower ribs carry the glazed roof.
    with g.at(0,0,z):
        lathe(g,[(58,-3.2,RUST),(59,-5,PALE),(61.4,-5,COPPER),(62,-4,WINE),
                 (68,-4,CEDAR),(70,-3,COPPER),(71,0,PLUM),(70,3,COPPER),
                 (68,4,CEDAR),(62,4,WINE),(61.4,5,COPPER),(59,5,PALE),(58,3.2,RUST)],
              28,WOOD,'vault rib',0,pi)
        for hand in SIDES:
            with g.at(0,0,0,pi if hand<0 else 0):
                band(g,67,4.7,1.17,1.1,GOLD,26,BRASS,0,pi)
                for i in range(9):
                    a = (i+.5)*pi/9
                    lance(g,a,59.6,67,1.86,3.92,5.3,PALE if i%2 else AMBER,
                          BRASS if i%2 else HONEY)
                g.relief([(-6,69),(0,54),(6,69),(0,72)],-2.8,5.9,GOLD,'keystone',BRASS)
                gem(g,0,64,5.79,2.37,SEA,6)
            x = hand*64
            g.tiers([(x,y,0,r,d) for y,r,d in [(-61,12,6),(-47,10,6),(-43,7.2,5),
                    (-41,7.2,5),(-17,6,4.84),(-16,7.4,5.26),(-13,7.26,5.1),(-12,6,5),
                    (0,6,5),(7,8,5.7),(11,7,5.63)]],8,[PLUM,RUST,PALE,PLUM,WINE,
                    COPPER,GOLD,PLUM,WINE,CEDAR,PALE],WOOD,'octagonal pier',pi/8)
            for d in SIDES:
                with g.at(x,0,0,pi if d<0 else 0):
                    for u in SIDES:
                        g.brace(u*2.16,-40,u*2.16,-17,4.73,.54,.81,GOLD)
                        g.brace(u*2.16,-13,u*2.16,5,4.73,.54,.81,COPPER)
                    lance(g,-pi/2,17,40,2.09,4.65,5.52,PALE)
                    lance(g,-pi/2,20,36,1.48,5.5,5.93,PATINA,GLASS)
                    gem(g,0,-6,5.07,1.5,AMBER,6)
            g.brace(hand*70,-43,hand*49,-57,0,6,8,COPPER)
            g.brace(hand*67,8,hand*54,36,0,8.4,6,CEDAR)
            with g.at(hand*52.8,10 if end else 17,0,scale=.83 if end else 1):
                g.tube([(0,6,0),(0,23,0)],[.64,1.61],GOLD,BRASS,6,'suspension')
                lantern(g)


def portal(g):
    # Shoulders on either side of the flywheel, surmounted by roof finials.
    for side in SIDES:
        with g.at(side*77,0,0):
            g.relief([(-14,-59),(14,-59),(11,43),(0,51),(-11,43)],
                     -15,1,CEDAR,'gatehouse')
            g.relief([(-8,-43),(8,-43),(8,37),(0,50),(-8,37)],
                     .82,1.61,NAVY,'escutcheon',GLASS)
            for k in (-1,1):
                g.brace(k*8,-44,k*8,38,2,1.5,1.15,GOLD)
            for k in (-1,0,1):
                h=23 if k==0 else 15
                g.relief([(k*4-1,-h),(k*4+1,-h),(k*4+1,h),(k*4,h+4),
                          (k*4-1,h)],1.49,2.24,PALE,'chimney light',HONEY)
            for y in (-32,32):
                gem(g,0,y,1.9,2.6,SEA)
            g.tiers([(0,y,-8,r,r*.85) for y,r in [(41,10),(50,14),(52,14),
                    (56,10),(70,5),(80,2),(81,3),(84,1.48),(92,.19)]],8,
                    [RUST,PALE,GOLD,PATINA,SEA,NAVY,PALE,GOLD,PALE],BRASS,'spire',pi/8)
            for k in SIDES:
                g.tube([(k*9,52,-.77),(k*6,57,-2),(k*2,79,-6)],
                       [.87,.77,.55],GOLD,BRASS,5,'spire seam')
        g.brace(side*85,41,side*3,84,-9,10,6,PLUM)
        g.brace(side*85,42,side*3,85,-5,1.55,3,PALE)
        g.brace(side*72,36,side*13,69,-8,4,3,COPPER)
        g.brace(side*57,34,side*57,54,-7,4,3,PATINA)
        g.brace(side*39,52,side*39,65,-7,3,3,GOLD)
    with g.at(0,78,-3):
        for j in range(12):
            lance(g,tau*j/12,5.8,13.35 if j%3==0 else 10.21,1.82,-3,1.94,PALE)
        g.disk((0,0,.22),Z,8.8,8.8,2.05,NAVY,GLASS,'calibre',16)
        gem(g,0,0,2.07,4.63,AMBER,12)
        lance(g,pi/2,8,24,2.57,-1.52,2.22,GOLD)
    g.relief([(-84,-48),(-68,-70),(-17,-70),(0,-75),(17,-70),(68,-70),
              (84,-48),(76,-47),(65,-57),(-65,-57),(-76,-47)],-9,1,WINE,'fascia')
    for side in SIDES:
        g.brace(0,-73,side*66,-66,1.31,2.4,1.8,GOLD)
        g.brace(side*66,-66,side*81,-48,1.3,2.4,1.85,PALE)
        for k in range(5):
            x = side*(30+k*7)
            g.relief([(x-2,-62),(x,-65),(x+2,-62),(x,-59)],.78,1.83,PALE,'apron stud',BRASS)
        with g.at(side*66,-52,2.12):
            band(g,5.76,.79,1.25,1.03,GOLD,16)
            g.disk((0,0,.27),Z,4.67,4.67,1.1,NAVY,GLASS,'winding socket',12)
            for k in range(6):
                lance(g,k*pi/3,1.32,4.35,.85,1.1,1.61,PALE)


def facade(g):
    # The outer case is another part of the clock, with a wind rose between
    # two ranks of organ pipes under the copper eaves.
    for x in (-70,-28,28,70):
        g.tiers([(x,y,2.33,r,r*.73) for y,r in [(-59,4.5),(-45,4.7),(-40,3.2),
                  (24,2.87),(28,4.72),(34,5)]],8,[PLUM,COPPER,PATINA,WINE,GOLD,PLUM],
                WOOD,'outside buttress',pi/8)
    for y,w,c in [(-47,4,COPPER),(-42,1.1,PALE),(23,2.7,GOLD),(27,3.5,NAVY)]:
        g.brace(-76,y,76,y,1,w,2.31,c)
    for side in SIDES:
        with g.at(49*side,0,1):
            g.relief([(-18,-40),(18,-40),(18,12),(0,22),(-18,12)],-1,.87,
                     NAVY,'pipe bay',GLASS)
            for i in range(-3,4):
                x=i*4.66
                h=16-abs(i)*4.87
                g.tiers([(x,y,2.26,r,r) for y,r in [(-39,1.16),(-34,2.07),
                       (-31,1.74),(h-4,1.82),(h-1,2.27),(h,2.02)]],
                        8,[COPPER,PALE,RUST,GOLD,PALE,COPPER],
                        BRASS,'reed pipe',pi/8)
                g.relief([(x-1.09,h-8),(x+1.09,h-8),(x,h-3)],3.66,4.11,
                         BLACK,'pipe mouth',WOOD)
    with g.at(0,-9,1):
        g.disk((0,0,0),Z,26.66,26.66,1.12,NAVY,GLASS,'windrose panel',32)
        band(g,25,1.92,1.78,1.41,GOLD,32)
        band(g,20,2,.76,1.27,COPPER,32)
        for j in range(16):
            a = j*pi/8
            lance(g,a,3,23 if j%2==0 else 17,3.37,1.11,2.43,PALE if j%2==0 else SEA)
            if j%2==0:
                lance(g,a,4.6,20,1.58,2.33,2.72,AMBER,HONEY)
        g.disk((0,0,2),Z,7.1,7.1,2.06,GOLD,BRASS,'binnacle',12)
        g.disk((0,0,3.54),Z,5.21,5.21,1.94,SEA,GLASS,'azimuth',12)


def gallery(g):
    for side in SIDES:
        with g.at(0,0,90*side,0 if side>0 else pi):
            portal(g)
        with g.at(81*side,0,0,-side*pi/2):
            wall(g,side)
        with g.at(85*side,0,0,side*pi/2):
            facade(g)
    for z in (-84,-30,30,84):
        arch(g,z,abs(z)>80)
    # Two folded copper roofs leave a continuous skylight above the vault.
    for side in SIDES:
        profile = [(20,72,NAVY),(80,35,PATINA),(90,35,PALE),(89,45,COPPER),
                   (79,51,SEA),(26,76,PATINA),(24,79,GOLD),(20,78,PALE)]
        g.piece([[(x*side,y,z) for x,y,c in profile] for z in (-86,86)],
                lambda j,i,p: profile[i][2],BRASS,'folded roof')
        # Folded seams on top, narrower oxidised ribbons along the eaves.
        for z in range(-77,78,11):
            g.tube([(x*side,y,z) for x,y in [(23,76),(27,76),(78,51.82),(87,46.41)]],
                   [1.5,1.26,1.16,.74],GOLD if z%44==0 else PATINA,BRASS,5,'roof seam')
        for x,y in [(33,73),(67,56.89),(78,51.72)]:
            g.tube([(side*x,y,z) for z in (-80,80)],.66,COPPER,BRASS,6,'divider')
        for x,y,r,c in [(65,41,1.64,PALE),(41,55,1.3,GOLD),(22,71,2.23,COPPER),
                        (66,-52,6.5,PLUM),(68,-46,2.12,GOLD),(41,-57,2.85,PALE),
                        (82,-61,6.84,COPPER)]:
            g.tube([(side*x,y,z) for z in (-92,92)],r,c,BRASS,8,'purlin')
    for z in (-60,0,60):
        for side in SIDES:
            g.tube([(x,76+5*sin(pi*(x+22)/44),z+side*x*.8)
                    for x in (-22,-11,0,11,22)],.89,GOLD,BRASS,6,'skylight lattice')
    # A recessed, glazed casing below the flight deck, crossed by viewing rails.
    profile = [(-89,-48),(-69,-71),(69,-71),(89,-48),(65,-48),
               (59,-56),(-59,-56),(-65,-48)]
    g.relief(profile,-89,89,BLACK,'gear pit')
    # Turn the engraving plane so the relief faces +Y.
    last = g.place
    g.place = lambda p:last((p[0],-55+p[2],-p[1]))
    for z,r,n,paint in [(-51,3.16,30,COPPER),(0,2.24,20,PALE),(46,2.78,26,GOLD)]:
        with g.at(0,z,1,scale=r):
            movement(g,n,paint,True)
    for side in SIDES:
        for x in (31,46):
            g.brace(x*side,-90,x*side,90,9.45,1.21,1.46,GOLD)
        for j in range(13):
            y = (j-6)*13.74
            if j%3==0:
                g.relief([(side*33,y-3),(side*38,y+1),(side*45,y-3),(side*45,y),
                          (side*38,y+4),(side*33,y)],7.41,8.35,PALE,'glowing inlay',HONEY)
            else:
                g.relief([(side*35,y),(side*38,y-5),(side*43,y),(side*38,y+5)],
                         7.41,8.3,GOLD,'sun tile',BRASS)
                g.relief([(side*36,y),(side*38,y-3),(side*41,y),(side*38,y+3)],
                         8.21,8.76,SEA,'sun tile',GLASS)
    g.place = last


def export(key,build):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = Mason('Solar gallery ' + key)
    build(g)
    mats = [material('Lacquered rosewood',.68),
            material('Antique brass',.36,.39),
            material('Sunlit amber',.31,.05,(.54,.196,.033)),
            material('Blue enamel',.21,.2)]
    if key != 'engine':
        # Both moving pieces use only brass, amber and blue enamel.
        mats = mats[1:]
        g.materials = [(i-1,s) for i,s in g.materials]
    obj = g.finish(mats,release_geometry=True)
    obj.data.calc_loop_triangles()
    print(key,len(obj.data.loop_triangles),g.parts,flush=True)
    painted_glb(obj,ART/(key+'.glb'))


if __name__ == '__main__':
    ART.mkdir(exist_ok=True,parents=True)
    for key, build in [('orbit',orbit),('pendulum',pendulum),('engine',gallery)]:
        export(key,build)
