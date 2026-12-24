"""Houses of the Falling Star, Star Sand Desert, chainage 1722 m.

Original solid sculpture in local game metres. +Y up, +Z faces the approach.
Run tools/world_tour_blender.ps1 -Model dunes_comet to save and audit the GLB.
"""
from contextlib import contextmanager
import json
from math import cos, sin, pi, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, V, Z, bez, blend, inspect, material, tone, ROOT

QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_comet'
DEST = ROOT / 'godot/art/dunes/comet.glb'
STONE, METAL, JADE, LAMP, CRYSTAL = range(5)
INK, INDIGO, LAPIS, IRIS = '1c1537', '292051', '244795', '4f60a9'
SLIP, TERRA, CLAY, ALABASTER = '763237', 'ad5039', 'de8050', 'ffd69f'
OXIDE, COPPER, GOLD, SUN = '89381e', 'c36a28', 'f7a735', 'ffdf80'
MALACHITE, BLUE, ICE = '136477', '1ed4cf', 'c6fffc'


@contextmanager
def rotate(g, angle):
    """Work on a single face of an octagonal court."""
    parent = g.place
    c, s = cos(angle), sin(angle)
    g.place = lambda p: parent((p[0]*c + p[2]*s, p[1], p[2]*c - p[0]*s))
    try:
        yield
    finally:
        g.place = parent


def star(g, x, y, z, r, colour=SUN, mat=METAL, rays=8, aspect=1.):
    outline = []
    for i in range(2*rays):
        a = pi*i/rays
        d = r*(.29 if i%2 else (.63 if i%4 else 1.))
        outline.append((d*sin(a), d*cos(a)*aspect))
    rings = [[(x+dx*k, y+dy*k, z+r*h) for dx,dy in outline]
             for k,h in ((.93,-.09),(1.,.02),(.24,.22))]
    g.piece(rings, lambda j,i,p: tone(colour,(.58, .78 if i%2 else 1.2, 1.35)[j]),
            mat, 'cut compass')


def course(g, profile, mat=STONE):
    # Profile radii are measured to each flat facade.
    g.tiers([(0,y,0,r/cos(pi/8),r/cos(pi/8)) for y,r,c in profile], 8,
            [c for y,r,c in profile], mat, 'octagonal terrace', pi/8)


def lancet(g, x, y, z, w, h, lit):
    """Rock-cut pointed reveal, with a branching pair of traceries."""
    shape = [(0,.99),(.33,.9),(.75,.81),(.95,.7),(1.,.58),(1.,0.)]
    arch = [(x-w*u,y+h*v,z) for u,v in reversed(shape[1:])]
    arch += [(x+w*u,y+h*v,z) for u,v in shape]
    g.piece([[(px,py,pz+off) for px,py,pz in arch] for off in (-.55,.04)],
            'ffbb49' if lit else INDIGO, LAMP if lit else STONE, 'lancet')
    g.tube(arch, w*.108, GOLD, METAL, 6, 'vault outline')
    g.tube([(x,y,z+.16),(x,y+.52*h,z+.16)],w*.065,OXIDE,METAL,5,'window mullion')
    g.tube([(x+u*w,y+v*h,z+.16) for u,v in
            [(-.92,.78),(-.23,.65),(0,.51),(.23,.65),(.92,.78)]],
           w*.065, OXIDE, METAL, 5, 'window mullion')
    star(g, x,y+h*.76,z+.32, w*.4, COPPER if lit else SUN, aspect=1.45)


def arcade(g, i, side):
    # An open loggia projects almost nine metres in front of the lower door.
    lancet(g, 0,16.,26.35,6.8,23.7, i%2 == 0)
    for sign in (-1,1):
        x = sign*10.45
        g.tiers([(x,y,26.5,r,r*.73) for y,r in
                 [(16,1.7),(29,1.3),(35,1.2),(42,1.63)]],
                6, [CLAY,TERRA,SLIP,COPPER], STONE, 'door jamb')
    crown = []
    for j in range(-9,10):
        u = j/9.
        x = u*14.3
        y = 32.7 + 11.2*(1.-abs(u))**.56
        crown.append((x,y,35.2))
    g.piece([[(x,y,35.1),(x,45.3,35.1),(x,45.3,30.3),(x,y,30.3)]
             for x,y,z in crown], lambda j,i,p: (ALABASTER if j%2 else CLAY)
            if i==0 else (TERRA if i==1 else SLIP), STONE, 'vault voussoirs')
    g.tube(crown,.68,COPPER,METAL,7,'gilded ogee')
    g.tube([(x,y+.5,z+.13) for x,y,z in crown],.28,SUN,METAL,6,'ogee lip')
    for sign in (-1,1):
        star(g, sign*10.1,42.,35.5,2.4,GOLD)
        g.disk((sign*10.1,42.,35.9),Z,.59,.78,.6,BLUE,JADE,'turquoise pin',8)
    # Each corner column is shared by two openings.
    x,z = 13.99,33.79
    profile = [(15.,3.15,OXIDE),(18.,3.1,COPPER),(18.7,2.4,SUN),(19.9,2.1,SLIP),
               (20.6,2.12,LAPIS),(30.3,1.88,IRIS),(31.,2.04,INDIGO),
               (31.4,2.47,GOLD),(33.2,3.22,ALABASTER),(34.2,3.18,COPPER)]
    g.tiers([(x,y,z,r,r) for y,r,c in profile],12,[c for y,r,c in profile],
            STONE,'lotus column')
    for k in range(8):
        a = tau*k/8
        g.tube([(x+cos(a)*r,y,z+sin(a)*r) for y,r in
                [(19.8,2.01),(24.8,2.02),(30.8,1.94),(33.1,3.15)]],
               [.12,.24,.16,.4],GOLD,METAL,5,'reed')

    # Copper frieze. The rising and setting houses carry different star charts.
    for row in (-1,1):
        line = [(k*1.5,49.6+row*1.85*sin(k*pi/4),35.7) for k in range(-10,11)]
        g.tube(line,.24,GOLD,METAL,5,'woven border')
    for k in range(-2,3):
        g.disk((6*k,49.6,35.8),Z,.83,1.13,.47,BLUE,JADE,'frieze stone',7)
    for sign in (-1,1):
        lancet(g, sign*4.92,55.4,24.64,3.4,16.1,(i+side*sign)%3 != 0)
    for x in (0.,10.1):
        g.tiers([(x,y,24.65,r,r*.88) for y,r in
                 [(54.,1.65),(57.,1.39),(68.,1.12),(71.,1.81),(73.,1.83)]],
                8,[COPPER,ALABASTER,CLAY,GOLD,TERRA],STONE,'upper pier')


def beacon(g):
    # A row of little pierced brass lanterns marks the open upper gallery.
    lathe = [(54.,3.1,OXIDE),(55.,3.1,GOLD),(56.,2.5,SUN),(58.,1.35,OXIDE),
             (60.,1.25,COPPER),(60.8,2.34,GOLD),(61.4,2.4,OXIDE)]
    g.tiers([(0,y,33.,r,r) for y,r,c in lathe],10,[c for y,r,c in lathe],METAL,'lamp base')
    bulb = [(61.3,2.),(63.1,2.2),(65.2,2.),(66.5,1.16)]
    g.tiers([(0,y,33.,r,r) for y,r in bulb],12,'ffb941',LAMP,'observatory lamp')
    for i in range(6):
        a = i*pi/3
        g.tube([(r*cos(a),y,33.+r*sin(a)) for y,r in bulb],.19,COPPER,METAL,5,'lamp cage')
    cap = [(65.9,2.1,OXIDE),(66.35,2.55,GOLD),(68.2,1.37,COPPER),
           (69.5,.49,SUN),(70.,.75,GOLD),(72.6,.08,SUN)]
    g.tiers([(0,y,33.,r,r) for y,r,c in cap],10,[c for y,r,c in cap],METAL,'lamp crown')


def house(g, side):
    course(g,[(-12,42,SLIP),(3,42,TERRA),(6,41,CLAY),(7,41.3,ALABASTER),
              (8,40.1,SLIP),(12,38.1,TERRA),(13.6,38.8,CLAY),(15.5,38.7,COPPER),
              (16.1,37.4,ALABASTER),(16.2,26.2,CLAY),(43.1,26.2,INDIGO),
              (44.8,35.4,SLIP),(46.,37.,CLAY),(47.1,36.,COPPER),(47.5,35.5,INDIGO),
              (51.6,35.5,LAPIS),(52.4,36.3,INDIGO),(53.4,36.3,CLAY),(54.5,34.,ALABASTER),
              (55.,24.55,TERRA),(72.,24.55,SLIP),(73.9,27.3,CLAY),(75.2,27.3,ALABASTER),
              (76.,26.,INDIGO),(79.,26.,LAPIS),(80.,26.9,GOLD),(80.5,25.,TERRA)])
    for y,r in [(8.3,40.6),(14.7,39.),(46.,37.1),(47.,36.2),(52.,36.4),
                (53.5,36.5),(75.2,27.45),(79.85,27.)]:
        course(g,[(y-.4,r-.24,OXIDE),(y,r+.1,GOLD),(y+.46,r-.2,SUN)],METAL)
    for i in range(8):
        with rotate(g,i*pi/4+pi/8):
            beacon(g)
        with rotate(g,i*pi/4):
            arcade(g,i,side)
            if i%2 == 0:
                g.piece([[(-w,-11.,z),(w,-11.,z),(w,y,z),(-w,y,z)]
                         for w,y,z in [(9.5,5.8,45.75),(7.1,15.8,37.1)]],
                        TERRA,STONE,'stair abutment')
                for j in range(11):
                    w,z,y = 9.5-.23*j,45.9-j*.83,6.25+j*.99
                    g.piece([[(-w,y-1.25,d),(w,y-1.25,d),(w,y,d),(-w,y,d)]
                             for d in (z-1.2,z)], [CLAY,TERRA][j%2],STONE,'temple stair')
            for j in range(-2,3):
                star(g,j*4.3,77.6,26.16,1.43,ALABASTER,aspect=1.12)
    # Ribbed copper canopy with alternating lapis petals and a falcon perch.
    cupola = [(80.1,25.1),(82.,24.9),(85.,23.7),(88.,21.),(90.,17.8),(91.5,12.4)]
    rings = [[(r*sin(j*tau/64),y,r*cos(j*tau/64)) for j in range(64)] for y,r in cupola]
    g.piece(rings,lambda j,i,p: [INDIGO,IRIS,LAPIS,INDIGO,COPPER,CLAY,TERRA,OXIDE][i%8],
            METAL,'enameled dome',True)
    for j in range(16):
        a = j*pi/8
        g.tube([(r*sin(a),y,r*cos(a)) for y,r in cupola],.42,GOLD,METAL,6,'dome rib')
    g.tiers([(0,y,0,r,r) for y,r in [(90.,14.),(91.,15.8),(92.,16.3),(93.1,15.6)]],
            24,[OXIDE,GOLD,SUN,COPPER],METAL,'talon perch')


def plume(g, points, size, colours, spine=True):
    """A keeled vane with a wide shoulder, folded sides and a swept tip."""
    path = bez(*points,n=7)
    rings, ridge = [], []
    for i,p in enumerate(path):
        t = path[min(i+1,7)]-path[max(0,i-1)]
        across = V((-t.y,t.x,0.)).normalized()
        w = size*(.34,.7,.98,1.,.89,.66,.36,.035)[i]
        ring = [p+across*(u*w)+Z*(v*w) for u,v in
                [(0,.52),(.55,.19),(1.,-.13),(.58,-.3),
                 (0,-.38),(-.58,-.3),(-1.,-.13),(-.55,.19)]]
        rings.append(ring)
        ridge.append(ring[0])
    def paint(j,i,p):
        c = colours[0 if j<2 else (1 if j<5 else 2)]
        return tone(c,(1.22,1.,.7,.61,.55,.65,.74,.95)[i])
    g.piece(rings,paint,METAL,'flight feather')
    if spine:
        g.tube(ridge[:-1],[size*k for k in (.055,.086,.095,.084,.07,.046,.025)],
               SUN,METAL,5,'quill')


def wing(g, sign, side):
    # The wrists pitch forwards and the primaries fan back in three layers.
    # The two guardians bank in opposite directions, away from the flight path.
    lift = 4. if sign==1 else -2.
    wrist = [(6,114,1,7,6),(15,120,0,8,5),(22,129,-2,8,5),
             (28,136,-3,5,4),(32,140,-4,3,2),(37,143,-6,1.1,1.)]
    g.tiers([(sign*x,y+lift*(x/38.),z,r,d) for x,y,z,r,d in wrist],12,
            [OXIDE,CLAY,GOLD,ALABASTER,GOLD,SUN],METAL,'wrist')
    for i in range(15):
        t = i/14.
        a = t*pi*.5
        # Gaps grow toward the longest, individually separated primary tips.
        tip = (sign*(18.2+29.4*sin(a)+.8*sin(5*a)),
               91.+t*71.+lift+side*1.4*sin(a*3), -16.+7.*cos(a*2))
        base = (sign*(5.+16.*t),112.+21.*t+lift*t,-1.-3*t)
        elbow = (sign*(16.+14.*t),111.+28.*t+lift*t,-5.-4*t)
        hook = (sign*(20.+24.5*sin(a)),103.+46.*t+lift,-8.-7*t)
        plumage = (INDIGO,LAPIS,GOLD) if i%3 else (INK,MALACHITE,ALABASTER)
        plume(g,[base,elbow,hook,tip],3.85-.64*t,plumage)
    for row in range(2):
        count = 12-2*row
        for i in range(count):
            t = i/(count-1)
            a = t*pi*.5
            z = 2.+row*3
            x = sign*(15.+(24.-6.*row)*sin(a))
            y = 100.+6.*row+(45.-3.*row)*t+lift*t
            plume(g,[(sign*(5.+10.*t),112.+13.*t,z),
                     (sign*(12.+11.*t),112.+22.*t,z+.7),
                     (x*.91, y+3.5-6*t,z-1.5), (x,y,z-5.)],3.3-.7*t,
                  [(OXIDE,COPPER,SUN),(LAPIS,MALACHITE,BLUE)][row],row==0)
    for j in range(2):
        path = bez((sign*5,114,6.+j),(sign*13,118+3*j,10),
                   (sign*22,143+lift,5),(sign*(43.-4*j),149+lift+4*j,-14),15)
        g.tube(path,[.17+sin(i*pi/15)*(1.24-.37*j) for i in range(16)],
               [GOLD,ALABASTER][j],METAL,8,'wing crest')


def falcon(g, side):
    for sign in (-1,1):
        wing(g,sign,side)
    # The trailing fan is readable from underneath on the departure side.
    for j in range(-5,6):
        plume(g,[(0,112,-2),(j*1.9,103,-8),(j*3.,92,-21),
                 (j*3.3,78.+abs(j)*2.1,-33.+abs(j)*1.6)],
              2.75,(OXIDE,INDIGO,GOLD))
    # Broad sternum narrows into a high neck. Head and eyes turn inwards.
    body = [(0,96.,0,5.1,6.4),(0,100,0,9.1,9.),(0,108,1,11.9,11.5),
            (0,114,2,12.6,11.8),(-.4,119,3.2,10.7,10.2),(-1.,123,4.8,8.2,8.4),
            (-2.,127,6.1,7.,7.2),(-2.6,131,7.35,6.8,7.7),
            (-3.,135,7.8,7.4,7.7),(-3.1,138,7.8,6.8,7.1),
            (-3.3,140.4,7.5,4.8,5.),(-3.6,141.2,7.3,2.3,2.4)]
    g.tiers(body,24,[OXIDE,COPPER,CLAY,GOLD,ALABASTER,CLAY,
                     ALABASTER,ALABASTER,ALABASTER,GOLD,COPPER,OXIDE],
            METAL,'guardian',smooth=True)
    for sign in (-1,1):
        for k in range(6):
            t = k/5.
            plume(g,[(-2.+sign*5.,133,5.+6*t),(-1.+sign*8.,130,3.+8*t),
                     (1.+sign*9.6,126.,-3.+12*t),(1.3+sign*(9.4-2.4*t),113.+9*t,-7.+16*t)],
                  2.25,(OXIDE,GOLD,ALABASTER),False)
        g.tiers([(sign*x,y,z,r,d) for x,y,z,r,d in
                 [(6,93.,7.,2.4,2.8),(6.3,97.,4.8,2.8,2.7),(6.4,101.,2.,2.4,2.6),
                  (6.5,105.,2.,4.8,4.1),(6.,110.,1.,4.3,4.3)]],12,
                [GOLD,SUN,OXIDE,COPPER,CLAY],METAL,'hock',smooth=True)
        for k in range(-1,2):
            x = sign*6.
            path = bez((x,96.,6.),(x+2*k,96.,10.),(x+3*k,95.,16.),
                       (x+3.5*k,90.,16.6-abs(k)),8)
            g.tube(path,[1.55,1.7,1.55,1.47,1.34,1.17,.92,.57,.09],GOLD,METAL,9,'talon')
        for j in range(3):
            path = bez((-1.5,117.-j*4.,14.5-j*.75),(sign*6.,118.-j*3.,13.7),
                       (sign*10.,122.-j*2.,11.),(sign*11.1,119.-j*2.,5.),12)
            g.tube(path,.92 if j!=1 else 1.21,[COPPER,LAPIS,GOLD][j],METAL,7,'pectoral')
        for j in range(6):
            t = j/5.
            x = sign*(.92+8.46*t)
            z = 12.9-5.35*t*t
            plume(g,[(x,112.+t*2.,z),(x*1.12,108.3,z+.54),
                     (x*.95,105.7,z-.28),(x*.78,100.2+3*t,z-1.65)],
                  1.32,(GOLD,COPPER,ALABASTER),False)
    g.disk((-.9,114.5,13.6),Z,5.2,5.2,1.33,INDIGO,METAL,'sun pendant',16)
    star(g,-.9,114.5,14.8,5.27,SUN,aspect=1.27)
    g.disk((-.9,114.5,15.7),Z,1.1,1.6,1.4,BLUE,JADE,'sun pendant',12)

    # A strong hooked bill, shadowed eye sockets and luminous, slit irises.
    with rotate(g,-.465+.04*side):
        g.tiers([(0,125.,20.8,.3,.28),(0,127.,20.5,1.,1.1),
                 (0,130.,18.6,2.4,3.9),(0,131.,17.,3.4,5.8),
                 (0,132.7,16.4,3.75,5.5),(0,134.7,15.6,3.24,4.1),
                 (0,136.,14.7,1.2,2.)],14,[INK,OXIDE,COPPER,GOLD,SUN,GOLD,OXIDE],
                METAL,'hooked bill',smooth=True)
        for sign in (-1,1):
            n = V((sign*.61,0.,.79))
            eye = V((sign*4.7,134.8,14.1))
            for r,z,c,m in [(2.66,-.13,INK,STONE),(1.72,.42,BLUE,JADE),(.67,1.,INDIGO,STONE)]:
                g.disk(eye+n*z,n,r,r*.75,.73,c,m,'eye',12)
            g.tube(bez((sign*1.3,135.6,16.1),(sign*4.3,136.5,16.),
                       (sign*7.5,139.,12.),(sign*9.4,141.,5.6),10),
                   [.75,1.13,1.37,1.47,1.52,1.49,1.25,1.,.7,.5,.13],GOLD,METAL,8,'brow')
            g.tube(bez((sign*3.,138.,11.),(sign*5.,142.,6.),
                       (sign*7.,144.,1.),(sign*10.,145.,-7.),10),
                   [2.2,2.3,2.4,2.3,2.,1.65,1.37,.87,.64,.46,.1],COPPER,METAL,8,'crown plume')


def crescent(g):
    # Both ends rise to a point. A broken, sloping ridge refracts the sky
    # across the belly of the crystal, with a gold lip on each side.
    rings = []
    for i in range(41):
        u = (i-20)/20.
        x = -20.+56.*u
        y = 147.+39.*u*u+4.*u
        z = 9.+8.*(1.-u*u)
        d = .21+20.*(1.-u*u)**.87
        ridge = .44+.105*sin(i*2.8)
        rings.append([V((x,y+d*h,z+d*k)) for h,k in
                      [(0.,0.),(.11,.35),(.24,.49),(ridge,.62),(.85,.47),(.98,.22),
                       (1.,0.),(.89,-.31),(.68,-.49),(.37,-.56),(.1,-.33)]])
    facets = [MALACHITE,BLUE,ICE,BLUE,'1d9caf',ICE,BLUE,ICE,BLUE,'227092',LAPIS]
    g.piece(rings,lambda j,i,p: tone(facets[i],.88+.23*sin(j*2.1+i*1.7)),
            CRYSTAL,'comet crystal')
    for k in (1,5,7,10):
        g.tube([r[k] for r in rings],[.12+sin(i*pi/40)**.55*.94 for i in range(41)],
               SUN if k in (1,7) else GOLD,METAL,8,'comet rim')
    for i in range(4,38,2):
        # Individual cut stones are pinned to the lower rim of the crescent.
        p = rings[i][1]
        size = .65+1.6*sin(pi*i/40)
        g.disk(p,Z,size,size*1.2,1.5,COPPER,METAL,'comet bezel',10)
        g.disk(p+Z*1.13,Z,size*.61,size*.86,1.46,ICE,JADE,'comet inlay',8)
    # The bright morning star is above the crescent, clear of the flight path.
    for z in (15.,20.):
        star(g,-24.,188.5,z,17.,GOLD,aspect=1.38)
    g.disk((-24.,188.5,22.),Z,6.7,8.4,3.45,INDIGO,METAL,'star heart',12)
    star(g,-24.,188.5,25.,8.,ICE,JADE,aspect=1.48)
    g.disk((-24.,188.5,26.),Z,2.7,3.85,2.4,BLUE,CRYSTAL,'star heart',8)
    for x,y,z,r in [(-60,193,9,4.1),(-42,203,13,2.4),(-48,181,15,3.2),
                    (-6,200,13,4.7),(5,185,10,3.3),(-79,171,4,3.5)]:
        star(g,x,y,z,r,SUN,LAMP,4,1.45)


def wake(g, controls, width, roll, main=False):
    # Elliptical blade sections follow a twisting spline. The flat enamel
    # face and two polished edges exchange places in the smaller trails.
    path = bez(*controls,n=56)
    rings = []
    for i,p in enumerate(path):
        t = i/56.
        direction = path[min(i+1,56)]-path[max(i-1,0)]
        across = V((-direction.y,direction.x,0.)).normalized()
        a = roll*sin(2.3*pi*t-.55)
        w = width*(.018+(.72+.59*sin(pi*t))*(1.-t)**.44)
        u = (across*cos(a)+Z*sin(a))*w
        v = (Z*cos(a)-across*sin(a))*w*.54
        rings.append([p+u*cos(j*pi/6)+v*sin(j*pi/6) for j in range(12)])
    def metal(j,i,p):
        if main:
            return (GOLD,COPPER,INDIGO,LAPIS,INDIGO,COPPER,GOLD,OXIDE,LAPIS,IRIS,LAPIS,OXIDE)[i]
        return (SUN,GOLD,COPPER,SUN,GOLD,SUN,GOLD,COPPER,OXIDE,GOLD,SUN,COPPER)[i]
    g.piece(rings,metal,METAL,'comet wake',True)
    for k in (0,6):
        rim = [ring[k] for ring in rings]
        g.tube(rim,[width*.136*((57-i)/57.)**.41 for i in range(57)],
               SUN,METAL,7,'polished wake')
    if main:
        for k in (1,5):
            g.tube([r[k] for r in rings],.36,SUN,METAL,5,'enamel edge')
        for i in range(17,52,2):
            p = rings[i][3]
            r = (3.91 if i%4==1 else 1.45)*(1.-i/56.)**.37
            star(g,p.x,p.y,p.z+.23,r,SUN,METAL,8,1.19)
            g.disk(p+Z*.62,Z,r*.31,r*.34,.67,BLUE,JADE,'chart star',8)


def sculpt(g):
    for side in (-1,1):
        g.place = lambda p: V((side*(104.+p[0]),p[1],p[2]))
        house(g,side)
        falcon(g,side)
    g.place = V
    # Five independent sweeps trail the comet. All end in open points.
    wake(g,[(-32,154,4),(38,156,-8),(48,254,-6),(145,155,-12)],8.5,.32,True)
    wake(g,[(-22,157,6),(36,176,1),(65,248,-14),(132,175,-8)],3.1,.68)
    wake(g,[(-27,153,-1),(38,128,7),(38,228,22),(148,163,1)],4.4,.85)
    wake(g,[(-28,150,3),(51,140,8),(42,237,-27),(127,179,-22)],2.18,1.6)
    wake(g,[(-27,159,-7),(33,195,-3),(66,210,15),(138,174,14)],2.37,.92)
    crescent(g)


def clearance(g):
    # Conservative face bounds also cover the interior of every possible
    # triangulation. A vertex-only check would miss a beam across the route.
    half_width, overhead = float('inf'), float('inf')
    for face in g.faces:
        xs = [g.vertices[v][0] for v in face]
        ys = [g.vertices[v][2] for v in face]
        if max(ys) < 9.:
            continue
        side = max(min(xs),-max(xs))
        if min(ys)<=136.:
            half_width = min(half_width,side)
        if side<=54.:
            overhead = min(overhead,min(ys))
    assert half_width>54. and overhead>136., (half_width,overhead)
    return dict(half_width=round(half_width,4), lowest_overhead=round(overhead,4),
                flight_y=69., clear_across_all_z=True)


def main():
    QA.mkdir(exist_ok=True,parents=True)
    DEST.parent.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Carving('comet')
    sculpt(g)
    aperture = clearance(g)
    obj = g.finish([material('Star Sand · painted stone',.73),
                    material('Star Sand · copper and gold',.35,.42),
                    material('Star Sand · jade',.28,.11,(.02,.56,.67)),
                    material('Star Sand · lamplight',.4,.08,(.84,.24,.026)),
                    material('Star Sand · sky crystal',.19,.13,(.01,.14,.2))])
    parts, triangles = g.parts, sum(len(f)-2 for f in g.faces)
    del g
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    from tour_paint import painted_glb
    painted_glb(obj, DEST)
    audit = inspect(DEST,parts)
    audit['aperture'] = aperture
    assert 140000 <= audit['triangles'] <= 190000 and audit['primitives'] <= 5
    assert audit['triangles'] == triangles
    for (low,high),(a,b) in zip(audit['bounds'],[(-155,155),(-13,215),(-47,47)]):
        assert a<=low<=high<=b, audit['bounds']
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Falling Star.blend'))
    print('PASS',audit['triangles'],'triangles',audit['primitives'],'draws',aperture)


if __name__ == '__main__':
    main()
