"""The Sun Post flying packet and high viaducts of the clock city.

Run python -B tools/world_tour_blender.py clockwork_airship. Dimensions in
Godot metres. The aircraft faces -Z, its detached screw revolves about +Z.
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

OUT = ROOT / 'godot/art/clockwork'
QA = ROOT / 'artifacts/expedition/art/airship'
BASE, METAL, LIGHT = range(3)
WINE, RED, SCARLET = '680d31','a51439','dc3443'
OCHRE, GOLD, GLEAM = 'a34e18','eda037','ffe591'
PALE, CREAM, BISQUE = 'fff2d8','ffdbab','dea376'
SLATE, NIGHT, IRON = '274465','151930','2a263b'
TEAK, WOOD, ROPE = '643135','ad5837','51272a'
ASH, MASONRY, BRICK = 'b1857d','e6b896','a45c48'
SIDES = (-1,1)
PROP = (0.,-16.65,17.8)


def radial(a):
    return X*cos(a)+Y*sin(a)


def axial(g,rows,n,part,mat=METAL,smooth=False):
    g.piece([[Z*z+r*radial(k*tau/n) for k in range(n)] for z,r,_ in rows],
            lambda j,i,p:rows[j][2],mat,part,smooth)


def hoop(g,z,r,thickness,n=32):
    g.tube([Z*z+r*radial(tau*i/n) for i in range(n+1)],thickness,
           lambda j,i,p:[GOLD,GLEAM,GOLD,OCHRE][i],METAL,4,'brass hoop')


def sun(g,side):
    # Relief conforms to the curvature of the silk, including the long rays.
    def shell(u,v,d):
        return V((side*((10.09**2-v*v)**.5-.006*u*u+d),v,u))
    for k in range(20):
        a = k*tau/20
        reach = 5.06 if k%2==0 else 3.59
        poly = [(1.43,-.056),(2.03,-.117),(reach,0),(2.11,.107),(1.43,.066)]
        g.piece([[shell(r*cos(a+offset),r*sin(a+offset),d) for r,offset in poly]
                 for d in (.035,.234)],lambda j,i,p:GLEAM if j and i%2==0 else GOLD,
                METAL,'sun ray')
    g.disk((10.11*side,0,0),X*side,1.82,1.82,.19,OCHRE,METAL,'medallion',18)
    g.disk((10.23*side,0,0),X*side,1.58,1.58,.16,GLEAM,METAL,'flange',18)
    g.disk((10.34*side,0,0),X*side,1.26,1.26,.22,GOLD,METAL,'solar boss',18)


def silks(g):
    # Raised seams divide crimson and ivory gores. Closely paired stations
    # either side of the red centre band keep the edge under the brass rings.
    profile = [(-30.82,1.1),(-29.1,2.91),(-26.56,4.68),(-23.82,6.11),
               (-21,7.27),(-17,8.52),(-13.28,9.23),(-9.91,9.68),
               (-6.11,9.91),(-6.01,9.92),(-3,10.01),(0,10.04),(3,10.01),
               (6.01,9.92),(6.11,9.91),(10.13,9.54),(13.72,8.91),
               (17.26,8.05),(21.11,6.8),(24.31,5.37),(27.17,3.78),
               (29.23,2.11),(30.45,.57)]
    angles = [k*pi/8+q for k in range(16) for q in (0,.009,pi/16,pi/8-.009)]
    def paint(j,i,p):
        edge = abs(i//4-7.5)
        stripe = i//4 in (0,7,8,15)
        base = RED if stripe or 9<=j<=13 else CREAM
        if 9<=j<=13 and not stripe:
            base = 'a3183e'
        if i%4==0:
            return WINE if base!=CREAM else BISQUE
        return tone(base,(.91,1.,1.09,1.)[i%4]*(1.+.027*cos(edge)))
    g.piece([[Z*z+radial(a)*(r+.063*(i%4==2)) for i,a in enumerate(angles)]
             for z,r in profile],paint,BASE,'striped balloon',True)
    for j in (2,5,8,14,17,20):
        z,r = profile[j]
        hoop(g,z,r+.063,.19 if j in (8,14) else .16,40)
    for j in range(8):
        a = (j*2+1)*pi/8
        g.tube([Z*z+radial(a)*(r+.055) for z,r in profile[1:9]+profile[14:-1]],
               .064,ROPE,BASE,4,'radial cord')
    axial(g,[(-33.04,.09,GLEAM),(-32.22,.69,GOLD),(-31.39,.93,OCHRE),
             (-30.52,1.97,GLEAM),(-29.11,3.07,GOLD),(-28.65,3.42,OCHRE)],
          20,'nose cone')
    hoop(g,-28.67,3.34,.18,24)
    axial(g,[(27.81,3.51,GOLD),(29.24,2.48,GLEAM),(30.49,1.22,OCHRE),
             (30.93,.96,GOLD),(31.31,.47,GLEAM)],16,'stern cap')
    hoop(g,27.93,3.49,.15,24)
    for side in SIDES:
        sun(g,side)


def stabilizers(g):
    # Four diagonally splayed silk fins with scalloped trailing edges.
    # Each section defines a spar: radius, leading edge Z, trailing edge Z.
    spars = [(3.6,19.02,29.64),(5.6,19.46,30.02),(7.35,20.84,31.73),
             (8.78,22.39,30.86),(10.49,24.82,30.43),(12.05,27.42,30.64),
             (13.36,30.83,32.98)]
    for k in range(4):
        a = pi/4+k*pi/2
        r,s = radial(a),radial(a+pi/2)
        def cloth(v,z,across=0.):
            return v*r+z*Z+s*across
        rings = []
        for v,f,b in spars:
            rings.append([cloth(v,f,.095),cloth(v,(f+b)*.5,.39),cloth(v,b,.12),
                          cloth(v,b,-.12),cloth(v,(f+b)*.5,-.16),cloth(v,f,-.095)])
        g.piece(rings,lambda j,i,p:[OCHRE,'f69b25',GOLD,BRICK,'e47a19',OCHRE][i],
                BASE,'tailplane')
        for n in (1,2):
            g.tube([cloth(p[0],p[n]) for p in spars],.179,OCHRE,METAL,5,'fin frame')
        for v,f,b in spars[1:-1:2]:
            for side in SIDES:
                g.tube([cloth(v,f,.12*side),cloth(v,(f+b)*.5,.42 if side>0 else -.18),
                        cloth(v,b,.11*side)],.105,OCHRE,METAL,4,'fin rib')
        g.tube([cloth(13.36,30.69),cloth(13.36,33.03)],[.22,.117],GLEAM,METAL,6,'fin tip')


def hull(g):
    # The packet gondola is a boat in its own right, with an upward swept bow,
    # narrow clinker keel, broad deck, and brass gunwales following its sheer.
    stations = [(-14.23,.11,1.31),(-13.36,1.2,.71),(-12.48,2.21,.31),
                (-10.61,3.36,.13),(-8.36,3.91,.04),(-5.,4.12,0),
                (0,4.18,0),(5.21,4.05,.04),(8.56,3.71,.09),(10.56,3.32,.17),
                (12.24,2.42,.26),(13.33,1.46,.41),(14.26,.17,.68)]
    profile = [(0,-20.52,TEAK),(.47,-19.87,WOOD),(.74,-19.16,TEAK),
               (.88,-18.36,WOOD),(.97,-17.39,NIGHT),(1,-16.11,SLATE),
               (.96,-15.63,IRON),(.85,-15.49,OCHRE)]
    contour = profile+[(-a,y,c) for a,y,c in profile[:0:-1]]
    def sheer(y,u):
        return y+u*(1.+max(0.,-17.24-y)*.56)
    g.piece([[(a*r,sheer(y,u),z) for a,y,_ in contour]
             for z,r,u in stations],lambda j,i,p:contour[i][2],BASE,'mahogany launch')
    for side in SIDES:
        for width,y,thick in [(1,-15.66,.16),(1,-17.24,.13),(.743,-19.19,.16)]:
            g.tube([(side*width*r,sheer(y,u),z) for z,r,u in stations],thick,
                   GOLD,METAL,5,'gunwale')
        for z,r,u in stations[2:-2]:
            g.tube([(side*r*w,sheer(y,u),z) for w,y in
                    [(0,-20.53),(.48,-19.93),(.768,-19.22),(.91,-18.37),(.98,-17.27)]],
                   .117,OCHRE,METAL,5,'keel rib')
            g.disk((side*(r+.011),-16.47+u,z),side*X,.43,.43,.18,GOLD,METAL,'port rim',8)
            g.disk((side*(r+.16),-16.47+u,z),side*X,.31,.31,.12,NIGHT,BASE,'port glass',7)
        # Split landing cradle.
        for z in (-6.34,6.58):
            g.tube([(side*1.81,-19.19,z-1.68),(side*1.59,-21.22,z),
                    (side*1.81,-19.19,z+1.68)],.21,OCHRE,METAL,6,'strut')
            g.disk((side*1.57,-21.18,z),side*X,.74,.74,.52,IRON,BASE,'wheel',12)
            g.disk((side*1.99,-21.18,z),side*X,.45,.45,.24,GOLD,METAL,'hubcap',9)
    with g.at(*PROP):
        axial(g,[(-5.42,1.22,OCHRE),(-4.,1.48,GOLD),(-3.53,.97,IRON),
                 (-2.86,.97,SLATE),(-2.61,.61,GOLD),(-.2,.48,GLEAM)],
              12,'shaft')
        hoop(g,-3.13,1.04,.114,12)
    g.tube([(0,-15.72,-12.53),(0,-15.8,-14.34),(0,-15.66,-15.61)],
           [.86,.51,.93],GOLD,METAL,8,'foghorn')
    g.disk((0,-15.66,-15.61),-Z,.74,.74,.21,NIGHT,BASE,'horn flare',10)


def window(g,w,h):
    glass = [(-w,.05),(-w,h*.66),(-.89*w,.84*h),(-.57*w,.95*h),
             (0,h),(.57*w,.95*h),(.89*w,.84*h),(w,.66*h),(w,.05)]
    g.relief(glass,-.15,.11,'ffc353','cabin lantern glass',LIGHT)
    g.tube([(x,y,.16) for x,y in glass],.103,GOLD,METAL,4,'window casing')
    g.block(0,.6*h,.17,2*w,.13,.133,TEAK,'transom')
    g.block(0,.34*h,.17,.111,.62*h,.15,TEAK,'mullion')


def cabin(g):
    sections = [(-9.78,2.31),(-8.63,3.43),(-5.41,3.43),(0,3.43),
                (5.41,3.43),(8.63,3.43),(9.78,2.31)]
    def roof(z):
        return -10.89-.0087*z*z
    g.piece([[(-r,-16.1,z),(-r,roof(z)-.37,z),(-r-.34,roof(z)-.18,z),
              (-r-.41,roof(z)+.15,z),(0,roof(z)+.53,z),(r+.41,roof(z)+.15,z),
              (r+.34,roof(z)-.18,z),(r,roof(z)-.37,z),(r,-16.1,z)] for z,r in sections],
            lambda j,i,p:[ROPE,TEAK,OCHRE,GOLD,SLATE,GOLD,OCHRE,TEAK,ROPE][i],
            BASE,'passenger cabin')
    for side in SIDES:
        for j in range(-3,4):
            z = j*2.38
            with g.at(side*3.43,-15.36,z,side*pi/2):
                window(g,.937,roof(z)+14.56)
                g.block(1.18,1.89,0,.21,3.91,.43,WOOD,'fluted post')
                g.block(1.18,3.44,.03,.39,.28,.54,GOLD,'cap',METAL)
        with g.at(0,-15.38,side*9.78,pi if side<0 else 0):
            for sign in SIDES:
                with g.at(sign*1.08,0,0):
                    window(g,.818,2.89)
        g.tube([(side*(r+.43),roof(z)+.06,z) for z,r in sections],
               .157,GLEAM,METAL,6,'rain gutter')
        g.tube([(side*3.83,-15.26,z) for z in (-8.7,8.7)],.126,GLEAM,METAL,5,'sill')
        for z in (-6.09,6.09):
            g.tube([(side*3.28,-11.52,z),(side*4.77,-8.64,z),(side*6.75,-7.38,z)],
                   [.18,.162,.09],GOLD,METAL,5,'saddle')
        for sign in SIDES:
            g.tube([(side*r,-15.52,u*sign) for r,u in ((3.84,8.41),(3.14,10.56),
                    (2.24,12.33),(1.02,13.23))],.137,GOLD,METAL,4,'deck bead')
            g.tube([(side*r,-14.2,u*sign) for r,u in ((3.84,8.41),(3.14,10.56),
                    (2.24,12.33),(1.02,13.23))],.09,GOLD,METAL,4,'rail')
            for r,u in ((3.14,10.56),(2.24,12.33),(1.02,13.23)):
                g.tube([(side*r,-15.47,u*sign),(side*r,-14.08,u*sign)],
                       .089,OCHRE,METAL,4,'rail upright')
            # Running stays meet the deck outboard of the screw's swept disk.
            for j,(z,radius,sx,sz) in enumerate([(17.21,8.07,3.91,8.01),
                                                 (21.08,6.8,3.14,10.56),
                                                 (27.17,3.78,2.41,12.31)]):
                foot = V((side*sx,-15.34,sz*sign))
                r = (radius+(.43 if sign<0 else 0))*.7071
                head = V((side*r,-r,z*sign))
                g.tube([foot,head],.086 if j<2 else .109,ROPE,BASE,5,'stay')
                g.tube([foot,foot.lerp(head,.122)],[.19,.15],GOLD,METAL,5,'turnbuckle')
                g.tube([head.lerp(foot,.063),head],[.15,.41],GOLD,METAL,6,'stay socket')
    # A single silk streamer trails above the propeller.
    g.tube([(0,-13.71,9.31),(0,-10.3,13.67),(0,-9.39,15.11)],[.26,.22,.11],
           GOLD,METAL,6,'pennant staff')
    for side in SIDES:
        g.piece([[(x+u*.076,y+side*off+w*h,z) for u,w in ((1,1),(-1,1),(-1,-1),(1,-1))]
                 for z,x,y,off,h in [(14.41,0,-10.68,.54,.56),(17.11,.83,-10.16,.56,.57),
                                     (20.67,1.15,-10.06,.53,.55),(24.4,.53,-10.66,.57,.59),
                                     (27.36,-.33,-10.34,.77,.42),(31.89,-1.51,-9.93,1.13,.034)]],
                lambda j,i,p:GOLD if j==0 else (SCARLET if i<2 else RED),BASE,'forked streamer')


def machinery(g):
    # Wind-up carriage housing and twin fan vents flank the small landing
    # wheels. They sit below the cabin sill, visible from the flight path.
    for side in SIDES:
        with g.at(4.06*side,-17.37,0,side*pi/2):
            g.disk((0,0,-.04),Z,1.83,1.83,.31,NIGHT,BASE,'clock case',18)
            g.disk((0,0,.19),Z,1.62,1.62,.19,GOLD,METAL,'winding plate',20)
            g.disk((0,0,.37),Z,1.21,1.21,.14,TEAK,BASE,'winding recess',16)
            for j in range(12):
                a = tau*j/12
                tooth = [(r*cos(t),r*sin(t)) for t,r in
                         ((a-.16,1.39),(a-.12,1.94),(a+.12,1.94),(a+.16,1.39))]
                g.relief(tooth,.18,.38,GOLD,'pinion',METAL)
                if j%2==0:
                    g.tube([Z*.48,Z*.48+radial(a)*1.25],.113,GLEAM,METAL,4,'gear spoke')
            g.disk((0,0,.49),Z,.61,.61,.34,GLEAM,METAL,'axle',9)
            for sign in SIDES:
                g.tube([(sign*x,y,z) for x,y,z in [(1.51,-.57,0),(3.06,-.94,-.24),
                        (5.47,-.84,-.31),(7.74,-.06,-.22),(9.3,1.91,-.35)]],
                       [.26,.21,.17,.13,.035],GOLD,METAL,5,'scroll')
                g.relief([(sign*x,y) for x,y in [(1.85,-.32),(3.67,-.45),
                          (5.32,-.14),(6.41,.53),(3.01,.17)]],-.57,-.09,
                         OCHRE,'engine wing',METAL)
        for sign in SIDES:
            # A pair of shaded lamps also marks the outer corners of each deck.
            x,z = side*2.32,sign*12.25
            g.tiers([(x,-14.29,z,.23,.23),(x,-13.81,z,.42,.42),
                     (x,-13.69,z,.44,.44)],6,[OCHRE,GOLD,GLEAM],METAL,'lamp bracket')
            g.tiers([(x,-13.74,z,.36,.36),(x,-13.31,z,.41,.41),
                     (x,-12.92,z,.28,.28)],7,['ff9b1b','ffe098','ffb930'],LIGHT,'deck lantern')
            g.tiers([(x,-12.98,z,.51,.51),(x,-12.69,z,.26,.26),
                     (x,-12.43,z,.05,.05)],6,[OCHRE,GOLD,GLEAM],METAL,'lamp top')
    # Bronze ventilators below the gas cell, facing bow and stern.
    for sign in SIDES:
        with g.at(0,-13.39,9.72*sign,0 if sign>0 else pi):
            g.tiers([(0,1.26,.31,.31,.31),(0,2.51,.73,.27,.23),
                     (0,2.89,1.41,.56,.36)],7,[OCHRE,GLEAM,GOLD],METAL,'vent neck')
            g.disk((0,2.86,1.51),Z,.63,.61,.27,GLEAM,METAL,'vent lip',10)
            g.disk((0,2.86,1.72),Z,.47,.43,.13,NIGHT,BASE,'vent inlet',10)


def airship():
    g = Mason('Sun Post')
    silks(g)
    stabilizers(g)
    hull(g)
    cabin(g)
    machinery(g)
    return g


def propeller():
    g = Mason('Four feather screw')
    axial(g,[(-.49,.61,OCHRE),(-.37,.85,GOLD),(.26,.86,GLEAM),
             (.61,.58,OCHRE),(.83,.32,GOLD),(.96,.064,GLEAM)],16,'bronze boss')
    hoop(g,.12,.87,.105,16)
    for j in range(4):
        a = tau*j/4
        r,s = radial(a),radial(a+pi/2)
        rings = []
        for u,arc,width,pitch in [(.49,0,.22,.71),(1.35,-.19,.49,.62),
                                  (2.32,-.27,.71,.48),(3.31,-.15,.74,.39),
                                  (3.91,.08,.57,.29),(4.28,.29,.32,.24),
                                  (4.39,.33,.14,.11)]:
            midpoint = r*u+s*arc
            rings.append([midpoint+s*width*cos(tau*k/8)+
                          Z*(pitch*width*cos(tau*k/8)+.148*sin(tau*k/8)) for k in range(8)])
        g.piece(rings,lambda j,i,p:[OCHRE,GOLD,WOOD,TEAK,WOOD,GOLD,GLEAM][j],
                BASE,'twisted cedar blade',True)
        g.tube([rings[k][0] for k in range(7)],.047,GOLD,METAL,5,'leading edge')
        g.disk(r*.526+Z*.62,Z,.109,.109,.07,GLEAM,METAL,'bolt',6)
    return g


def arcade(g,upper):
    # Two independent spring lines. Short upper arches carry the roadway,
    # and the lower piers continue down beyond the cloud deck.
    n,low,spring,peak,high,depth = ((10,-23.7,-18.36,-4.52,-2.09,4.73) if upper
                                    else (5,-125.,-70.,-29.14,-25.62,5.11))
    pitch = 240/n
    pier = 2.2 if upper else 4.61
    span = pitch/2-pier
    for j in range(n+1):
        x = -120.+pitch*j
        def section(y,w,d):
            return [(max(-120.,min(120.,x+w*u)),y,d*v)
                    for u,v in ((1,1),(-1,1),(-1,-1),(1,-1))]
        if upper:
            rows = [(low,pier+.46,5.23),(-22.13,pier+.21,4.88),(spring,pier,depth)]
        else:
            rows = [(low,6.41,6.11),(-117.32,6.42,6.08),(-114.28,5.61,5.91),
                    (-91.12,4.93,5.42),(-73.61,pier,depth),(spring,pier,depth)]
        g.piece([section(*row) for row in rows],
                lambda k,i,p:[ASH,MASONRY,BRICK,'bd7d64',ASH,CREAM][k],BASE,'pier')
        g.piece([section(spring-1.71,pier+.49,depth+.37),
                 section(spring-.36,pier+.93,depth+.76),
                 section(spring+.51,pier+.91,depth+.73)],
                lambda k,i,p:[ASH,MASONRY,CREAM][k],BASE,'impost')
        if j in (0,n) or upper:
            continue
        for side in SIDES:
            g.tiers([(x,-117.11,side*5.1,2.74,1.23),(x,-74.41,side*4.9,1.57,1.12),
                     (x,-70.54,side*4.9,2.33,1.16),(x,-60.61,side*4.7,1.66,1.03),
                     (x,-38.14,side*4.8,1.51,1.04),(x,-29.83,side*4.8,3.21,1.32),
                     (x,-25.3,side*4.8,3.37,1.41)],
                    6,[ASH,BRICK,BISQUE,ASH,MASONRY,BISQUE,CREAM],BASE,'buttress')
            g.relief([(x,-31.12),(x-1.32,-36.46),(x,-45.9),(x+1.32,-36.46)],
                     side*5.6,side*6.29,GOLD,'pier lozenge',METAL)
    divisions = 11 if upper else 15
    for j in range(n):
        with g.at(-120.+pitch*(j+.5),0,0):
            def arch(k,extra=0.):
                a = pi*k/divisions
                return ((span+extra)*cos(a),spring+(peak-spring+extra)*sin(a))
            outline = [(pitch/2,spring)] + [arch(k) for k in range(divisions+1)]
            g.relief(outline+[(-pitch/2,spring),(-pitch/2,high),(pitch/2,high)],
                     -depth,depth,'c6826a','spandrel')
            facing = (1.44 if upper else 2.46)
            trim = []
            for k in range(divisions+1):
                trim.append([(*arch(k,d),z) for d,z in
                             [(-.08,depth+.42),(facing,depth+.42),
                              (facing,-depth-.42),(-.08,-depth-.42)]])
            g.piece(trim,lambda k,i,p: (BISQUE,CREAM,MASONRY)[k%3],BASE,'ashlar arch')
            crown = [arch(divisions//2,-.67),arch(divisions//2+1,-.67),
                     arch(divisions//2+1,facing+.49),arch(divisions//2,facing+.49)]
            g.relief(crown,-depth-.72,depth+.72,GOLD,'keystone',METAL)
            if not upper:
                for side in SIDES:
                    g.tube([(*arch(k,2.42),side*(depth+.51)) for k in range(divisions+1)],
                           .31,GOLD,METAL,3,'arch moulding')


def viaduct():
    g = Mason('Meridian viaduct')
    arcade(g,False)
    arcade(g,True)
    for y,h,d,c in [(-25.77,1.14,11.48,ASH),(-24.67,1.13,12.27,CREAM),
                    (-23.84,.65,12.01,BRICK),(-2.19,1.03,10.7,ASH),
                    (-1.51,.58,11.89,BISQUE),(-.65,1.3,12.27,CREAM)]:
        g.block(0,y,0,240,h,d,c,'cornice')
    for side in SIDES:
        z = 5.43*side
        g.block(0,.34,z,240,.82,.94,MASONRY,'rail skirting')
        g.block(0,2.19,z,240,.49,.68,IRON,'parapet')
        g.block(0,2.54,z,240,.31,.77,GOLD,'handrail',METAL)
        for j in range(41):
            x = (j-20)*5.93
            if j%4:
                g.block(x,1.46,z,.61,1.56,.57,IRON,'picket')
                continue
            g.tiers([(x,-.14,z,1.17,1.17),(x,2.32,z,.88,.88),(x,2.77,z,1.24,1.24),
                     (x,3.18,z,1.19,1.19)],4,[BISQUE,MASONRY,CREAM,CREAM],
                    BASE,'balustrade',phase=pi/4)
            if j%8==0:
                g.tiers([(x,3.03,z,.66,.66),(x,4.01,z,.41,.41),
                         (x,5.62,z,.26,.26),(x,5.97,z,.81,.81)],
                        5,[IRON,IRON,OCHRE,GOLD],METAL,'standard')
                g.tiers([(x,5.91,z,.72,.72),(x,7.3,z,.99,.99)],
                        5,['ffae43','ffe299'],LIGHT,'gaslight')
                g.tiers([(x,7.23,z,1.12,1.12),(x,7.68,z,.71,.71),(x,8.58,z,.12,.12)],
                        5,[OCHRE,GOLD,GLEAM],METAL,'lamp hood')
            else:
                g.tiers([(x,3.12,z,.54,.54),(x,3.78,z,.82,.82),(x,4.71,z,.05,.05)],
                        5,[OCHRE,GOLD,GLEAM],METAL,'bronze cap')
    return g


def flags():
    g = Mason('Fair pennants')
    def rope(t):
        return V((30*t-15,-12.6*t*(1-t),.49*sin(t*pi)))
    g.tube([rope(k/20) for k in range(21)],.107,ROPE,BASE,4,'hemp')
    for j in range(11):
        t = (j+1)/12
        h = (.97 if j%2 else 1.41)*(2.66+.44*cos(j*.9))
        fabric = []
        for u in (0.,.075,.39,.72,1.):
            fold = .22*sin(2.3*j)*u+.38*u*u
            ring = []
            for a,b in ((-1,-1),(0,-1),(1,-1),(1,1),(0,1),(-1,1)):
                p = rope(t+.034*a*(1.-.94*u))
                p += X*.46*u+Z*(fold+.067*b-.18*abs(a)*(1.-u))-Y*h*u
                ring.append(p)
            fabric.append(ring)
        def paint(k,i,p):
            if k==0:
                return GLEAM
            if j%2:
                return GOLD if i in (1,4) else OCHRE
            return SCARLET if i in (1,4) else WINE
        g.piece(fabric,paint,BASE,'windblown silk')
    return g


def export(make,limit):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    key = make.__name__
    g = make()
    mats = [material('Clock city pigment',.65)]
    if make is not flags:
        mats.append(material('Antique brass',.34,.34))
    if make in (airship,viaduct):
        mats.append(material('Amber gas lamp',.27,.03,(.42,.198,.021)))
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.context.view_layer.update()
    path = OUT / (key+'.glb')
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(key+'.blend'))) == {'FINISHED'}
    xyz = [(x,z,-y) for x,y,z in obj.bound_box]
    stats = {'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
             'max_triangles':limit,'draws':len(mats),'parts':dict(g.parts),
             'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    print(key,stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    return stats


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    report = [export(make,limit) for make,limit in ((airship,26000),(propeller,1300),
                                                   (viaduct,8000),(flags,1000))]
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    assert all(item['triangles']<=item['max_triangles'] for item in report)
