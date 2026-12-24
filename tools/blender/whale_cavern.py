"""The hanging conch, carved in the hollow of a whole geode.

One continuous, closed shell runs from the sunlit cliff face, through the
mother-of-pearl vault and back along the overhanging, inverted rock beds.
Local game metres. +Z faces the arrival, the rider descends along -Z.
Run tools/world_tour_blender.ps1 -Model whale_cavern.
"""
import json
from math import cos, sin, pi, tau, exp, copysign
from pathlib import Path
from random import Random
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, material, tone
from meadow_mill import Joinery
from tour_paint import painted_glb

ART = ROOT / 'godot/art/whale'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/whale_cavern'
STONE, GOLD, COAST, CORAL, JADE, FLAME, MINT, QUARTZ = range(8)
INK, NAVY, AZURE, TURQUOISE = '142842', '264363', '16809b', '19bfba'
EMERALD, SEA, FOAM, FROST = '126262', '279184', '79e2cd', 'c2f8e3'
OCHRE, BARK, ROSE, SAND = 'b86541', '623c42', 'e5a987', 'fed19c'
IVORY, BISQUE, LEMON, SUN = 'fff2d4', 'ffc47a', 'ffe690', 'edac42'
RUST, CANDY, BLOOM, BLUSH = 'b73c35', 'f06642', 'f98965', 'ffb6ab'
GRASS, LEAF, LIME, SHADE = '5a9c3e', '8dc743', 'd1dc50', '235746'
SIDES = (-1,1)
rng = Random(47103)

# Linked pairs of inner and outer survey points form an asymmetric shell.
# A low quartz spur and high chalk shelf are on opposite faces of the geode.
SURVEY = (
    ((56,-18),(85,-57)),((55,-4),(89,-37)),((54,11),(92,-14)),
    ((56,27),(90,7)),((53,38),(94,36)),((45,47),(88,61)),
    ((32,53),(84,82)),((23,55),(68,87)),((16,63),(43,88)),
    ((6,66),(19,90)),((-7,64),(3,92)),((-19,58),(-18,94)),
    ((-31,54),(-37,91)),((-43,49),(-56,95)),((-50,43),(-75,93)),
    ((-57,31),(-86,81)),((-59,13),(-91,57)),((-55,-1),(-89,34)),
    ((-55,-14),(-92,9)),((-53,-27),(-86,-7)),((-47,-34),(-83,-32)),
    ((-38,-38),(-77,-49)),((-27,-39),(-68,-81)),((-16,-44),(-58,-98)),
    ((-6,-46),(-42,-120)),((7,-43),(-26,-158)),((18,-39),(-12,-143)),
    ((29,-41),(1,-127)),((37,-37),(21,-108)),((47,-36),(40,-95)),
    ((53,-32),(63,-78)),((54,-25),(71,-69)))


def facet(k, t, outer):
    # Foliated strata meet at the island's pointed keel. The interior follows
    # a separate, lobed profile, with more room beneath the central ceiling.
    index = k//2
    p = V(SURVEY[index][outer])
    if k%2:
        p = p.lerp(V(SURVEY[(index+1)%len(SURVEY)][outer]),.5)
    x,y = p
    wave = sin(k*1.73+1.64*t)+.57*sin(.47*k-4.2*t)+.39*cos(t*15.-k*.69)
    z = t*(60.8+2.31*sin(k*.7)+1.23*cos(.34*k)+.77*wave)
    if outer:
        z *= .95
        tip = min(1.,max(0.,(-y-44.)/111.))
        y += 1.95*wave-4.2*t*t + tip*(35.*t*t-3.5)
        z = z*(1.-tip*.64)+7.1*tip
        x = x*(1.-.126*t*t)+2.68*wave+1.41*sin(t*2.8)
    else:
        x += 1.43*wave + 1.8*sin(t*4.2+.3*k)
        y += 1.81*wave + 2.73*(1.-t*t)
        if abs(p.x)<41.:
            if p.y>0.:y = max(y,47.)
            else:y = min(y,-35.)
    return V((x,y,z))


def beds(g):
    # The portals have different agate seams. The sloping green bands wrap
    # from the deeply shadowed stone into warmer calcite on the outside.
    inner = [NAVY,EMERALD,SEA,FOAM,AZURE,TURQUOISE,SEA,NAVY,EMERALD,AZURE,INK]
    crossing = [INK,EMERALD,SEA,TURQUOISE,FOAM,FROST,SEA,ROSE,OCHRE,
                BARK,ROSE,SAND,SAND,OCHRE,IVORY]
    skin = [IVORY,SAND,ROSE,OCHRE,BARK,ROSE,SAND,IVORY,FOAM,SEA,EMERALD]
    sections = []
    for j in range(29):
        t = j/14.-1.
        sections.append([(facet(k,t,0),inner[(j+int(2.43*sin(k*.34)))%len(inner)],0)
                         for k in range(64)])
    for direction in SIDES[::-1]:
        for j in range(1,len(crossing)):
            u = j/len(crossing)
            w = u if direction>0 else 1.-u
            section = []
            for k in range(64):
                a,b = facet(k,direction,0),facet(k,direction,1)
                v = a.lerp(b,w)
                v.z += direction*sin(pi*w)*(6.4+1.61*sin(k*3.67+j*.48)+1.57*cos(k*.58-j))
                section.append((v,crossing[j if direction>0 else len(crossing)-j],1))
            sections.append(section)
        if direction>0:
            for j in range(23):
                t = 1.-j/11.
                row = []
                for k in range(64):
                    v = facet(k,t,1)
                    drift = .072*v.y-.041*v.x+t*1.33+.74*sin(.8*k+.3*j)
                    base = skin[(int(drift)+j//3)%len(skin)]
                    if v.y>81.:
                        base = LEAF if j%4 else GRASS
                    row.append((v,base,2))
                sections.append(row)
    start = len(g.vertices)
    for j,ring in enumerate(sections):
        for k,(p,color,layer) in enumerate(ring):
            g.vertices.append((p.x,-p.z,p.y))
            h = .79+.18*sin(k*7.14+j*4.87)+.13*cos(j*.114+k*.64)
            g.pigment.append((*tone(color,h),1.))
            n = (k+1)%64
            a,b = start+j*64,start+((j+1)%len(sections))*64
            g.faces.append((a+k,a+n,b+n,b+k))
            mat = JADE if layer==0 and color in (FROST,FOAM,SEA,TURQUOISE) else STONE
            g.materials.append((mat,False))
    g.parts['continuous striated geode'] += 1


def crags(g):
    # Main vertical buttresses at the corners lean toward the keel. Small
    # daughter peaks split off, exposing warm and cold layers in alternation.
    ridges = [(-72,53,-81,86,13),(-83,-6,-57,78,12),(-66,-41,-99,75,13),
              (-24,38,-150,-46,22),(21,26,-127,-52,18),
              (72,-34,-68,67,16),(81,19,-80,74,11),(73,42,-66,75,14),
              (-37,-27,-138,-59,12),(41,-39,-96,-41,14)]
    for number,(x,z,bottom,top,r) in enumerate(ridges):
        area = []
        cols = []
        for j in range(17):
            t = j/16
            y = bottom+(top-bottom)*t
            d = r*(.17+.77*t**.51+.081*sin(5.73*j+number))
            dx = -copysign((1.-t)*11.,x)
            if abs(x)<55.:
                dx += (t-1.)*10.
            area.append((x+dx+1.29*sin(.57*j),y,z+1.5*cos(.38*j),d,d*.79))
            cols.append((BARK,ROSE,SAND,EMERALD,SEA,FOAM,IVORY,OCHRE,
                         RUST,ROSE,SAND,IVORY,IVORY,TURQUOISE,SEA,ROSE,SAND)[j])
        g.tiers(area,9,cols,STONE,'faulted buttress',phase=.283*number,rough=.113)
    for i in range(19):
        a = tau*i/19.
        x,z = -14.+cos(a)*43.,sin(a)*34.
        tip = min(-116.,-109.-22.*cos(2.3*a)-rng.uniform(1.,28.))
        r = rng.uniform(3.,9.)
        g.tiers([(x*1.31, -55.,z,r,r*.88),(x,-93.,z*.79,r*.74,r*.67),
                 (x-4.,tip+14.,z*.66,r*.49,r*.54),
                 (x-9.,tip,z*.46,.39,.44)],7,[SEA,AZURE,EMERALD,FOAM],
                JADE,'split keel',rough=.09)


def pearl(g,p,r):
    p = V(p)
    g.tiers([(p.x,p.y+y*r,p.z,r*w,r*w) for y,w in
             ((-.98,.19),(-.63,.73),(-.11,1.),(.45,.88),(.82,.58),(.99,.18))],
            10,[BLOOM,BISQUE,SAND,IVORY,LEMON,IVORY],FLAME,'pearl',smooth=True)


def shard(g,base,tip,r,ice=True):
    a,b = V(base),V(tip)
    d = (b-a).normalized()
    e = d.orthogonal().normalized()
    h = e.cross(d)
    rads = [(0.,.81),(.18,1.),(.72,.77),(.88,.39),(1.,.044)]
    g.piece([[a.lerp(b,t)+w*r*(cos(j*tau/5.)*e+sin(j*tau/5.)*h)
              for j in range(5)] for t,w in rads],
            lambda j,k,p: tone(([EMERALD,AZURE,TURQUOISE,FOAM,FROST] if ice
                else [BARK,OCHRE,BLOOM,BISQUE,IVORY])[j],(.68,.99,.61,.84,1.)[k]),
            MINT if ice else QUARTZ,'crystal')


def crystal_gardens(g):
    for x,y,z,s in ((-52.,-31.,56.,.87),(54.,-31.,57.,1.18),(-51.,-29.,-37.,1.24),
                    (52.,-32.,-52.,.81),(49.,-32.,-22.,.68),(-50.,-29.,18.,.59)):
        for j in range(13):
            a = j*tau/13.
            p = V((x+3.63*cos(a), y-3.2, z+5.72*sin(a)))
            b = p + V((5.2*cos(a),s*rng.uniform(9.,25.),6.6*sin(a)))
            shard(g,p,b,rng.uniform(1.66,3.18),j%5!=0)
        for j in range(5):
            pearl(g,(x+3.18*cos(j*2.),y+3.72+j*.77,z+4.*sin(j)),rng.uniform(.77,1.8))
    for k in range(31):
        # Pendant blue shards grow from the vaulted inner rock itself.
        x = 25.71*sin(k*3.81)
        z = 53.*cos(2.61*k)
        depth = rng.uniform(42.7,54.)
        shard(g,(x,68.,z),(x+2.41*sin(k),depth,z+2.37),rng.uniform(1.3,3.84),k%7!=0)
    for j in range(17):
        z = 58.-7.3*j
        for side in SIDES:
            p = (48.*side,-28.,z)
            shard(g,p,(side*rng.uniform(39.5,49.),rng.uniform(-24.,-11.),z-3.),
                  rng.uniform(1.91,3.34),j%4!=0)


def aurora(g):
    # Rift lines lead out through the arch. Narrow emissive cores sit in a
    # wider geometric vein of green feldspar with short branching cracks.
    for side in SIDES:
        for line in (0,1,2):
            pts = []
            for j in range(26):
                z = 62.-j*5.
                y = (-20.,2.,31.)[line]+2.9*sin(.78*j+line)+1.83*cos(j*2.74)
                x = (52.+1.79*sin(j*.92+side))*side
                pts.append(V((x,y,z)))
            g.tube(pts,1.58,EMERALD,JADE,6,'mineral matrix')
            g.tube([p-X*side*1.35 for p in pts],.45,FOAM,MINT,5,'mineral thread')
            for j in (3,7,13,22):
                start = pts[j]-X*1.38*side
                trace = [start,start+V((-.48*side,2.,-1.)),
                         start+V((-1.7*side,4.,-4.)),
                         start+V((-1.77*side,7.,-4.84))]
                g.tube(trace,[.47,.33,.31,.13],FROST,MINT,5,'crystal seam')
    for j in range(5):
        x = -23.+11.*j
        line = [V((x+2.*sin(k*.55),59.7+.74*sin(k*.58+j)-abs(x)*.27,56.-k*4.6))
                for k in range(26)]
        g.tube(line,.63,SEA,JADE,5,'nacre ridge')
        g.tube([p-Y*.55 for p in line],.21,FOAM,MINT,4,'ridge core')


def nautilus(g):
    # Raised ammonite on the starboard wall, tilting toward the arrival.
    origin = V((48.74,8.,-6.4))
    axis = V((-.989,0.,.148)).normalized()
    across = V((.148,0.,.989)).normalized()

    def point(a,r,h):
        return origin+axis*h+r*(cos(a)*across+sin(a)*Y)

    g.disk(origin-axis*3.,axis,24.4,23.85,5.37,EMERALD,STONE,'matrix',32)
    g.disk(origin,axis,22.4,22.6,2.48,INK,JADE,'fossil bed',32)
    crest = [point(i*tau/48.,22.95,1.24) for i in range(49)]
    g.tube(crest,.83,BISQUE,GOLD,7,'golden frame')
    for j in range(14):
        p = point(j*tau/14.,23.01,1.75)
        pearl(g,p,.78)

    def spiral(t):
        return 1.88*exp(2.38*t)

    def station(t,q,rise):
        a = t*4.67*pi-.23*pi
        r = spiral(t)
        amp = 1.31+.081*r
        return point(a,r*(.384+.62*q),1.86+rise*amp)

    for j in range(31):
        a = j/31.
        b = (j+.983)/31.
        rows = []
        for k in range(5):
            t = a+(b-a)*k/4.
            h = .31*sin(pi*k/4.)
            rows.append([station(t,q,v+h if v>0. else v) for q,v in
                         ((0.,-.27),(0.,.32),(.26,.77),(.56,.91),(.83,.77),
                          (1.,.41),(1.,-.23),(.5,-.36))])
        col = (ROSE,SAND,BISQUE,IVORY,SAND,ROSE,BISQUE)[j%7]
        g.piece(rows,lambda u,k,p: tone(col,(.33,.51,.76,1.,.96,1.13,.38,.34)[k]),
                QUARTZ,'nautilus chamber',True)
        g.tube(rows[0][1:6],.064+.25*a,SUN,GOLD,5,'septum')
    g.tube([station(k/99.,1.,.49) for k in range(100)],
           [.11+.41*k/99. for k in range(100)],FROST,MINT,6,'spiral seam')
    pearl(g,origin+axis*3.4,1.44)


def coral(g,p,scale,yaw,kind):
    # The lobed outer twigs point up, changing direction at each fork.
    origin = V(p)
    h = V((cos(yaw),0.,sin(yaw)))
    v = V((-sin(yaw),0.,cos(yaw)))

    def local(x,y,z):
        return origin+scale*(x*h+y*Y+z*v)

    def branch(knots,sizes,color,label):
        pts = [local(*a) for a in knots]
        g.tube(pts,[scale*w for w in sizes],color,CORAL,7,label)
        return pts[-1]

    trunk = [(-1.,-2.,0.),(0.,6.,0.),(-1.94,13.,.71),(.48,20.,0.),
             (.32,24.,-.7),(-1.93,31.,-.9),(-1.11,37.,.64)]
    branch(trunk,[3.15,2.85,2.39,2.01,1.48,.97,.42],kind,'antler trunk')
    for j in range(7):
        side = -1 if j%2==0 else 1
        x,y,z = trunk[(1,1,2,3,3,4,5)[j]]
        dx = (11.4-j*.7)*side
        knots = [(x,y,z),(x+.31*dx,y+2.41,z+1.31),
                 (x+dx*.77,y+3.5,z-1.23),(x+dx,y+6.4,z-1.66),
                 (x+dx*.94,y+10.1-j*.25,z+.11)]
        tip = branch(knots,[1.27,1.21,1.01,.77,.39],BLOOM if j%2 else kind,'antler fork')
        if j in (1,4,6):pearl(g,tip,scale*.7)
        for k in (1,2):
            q,r,t = knots[k]
            d = side*(3.61 if k==2 else -1.14)
            tip = branch([(q,r,t),(q+d*.63,r+1.84,t-.37),(q+d,r+4.11,t+1.69),
                          (q+d*1.14,r+6.58,t+1.23)],[.81,.74,.56,.23],
                         BLUSH if j%2 else BLOOM,'corallite')
            if j+k==5:pearl(g,tip,scale*.54)


def scallop_ribs(g):
    # Carved scallop ribs grow across three different cross-sections of
    # the arch. Their broad footings sit well outside the playable channel.
    points = [(-51.,-34.),(-52.,-23.),(-51.,-12.),(-50.,3.),(-52.,15.),(-49.,29.),
              (-46.,39.),(-40.,46.),(-34.,50.),(-25.,51.),(-14.,55.),(-6.,59.),
              (3.,59.),(13.,57.),(22.,51.),(32.,49.),(42.,44.),(48.,37.),
              (49.,27.),(48.,17.),(49.,6.),(49.,-6.),(48.,-18.),(48.,-31.)]
    for j,depth in enumerate((59.,13.,-44.)):
        ribs, trim = [],[]
        for i,(x,y) in enumerate(points):
            z = depth+1.47*sin(i*.76+1.4*j)
            x += .74*sin(.71*i+j*.78)
            y += 1.37*cos(.64*i+j*2.19)+(.78 if j else 0.)
            v = V((x,y,z))
            u = V((x,y-8.,0.)).normalized()
            if y<10.:
                u = V((copysign(1.,x),0.,0.))
            ribs.append([v+u*a+Z*b for a,b in
                         ((-1.77,0.),(-1.41,-1.92),(.61,-3.14),(7.,-3.53),
                          (13.,-.68),(6.31,3.07),(1.4,3.13),(-1.24,1.99))])
            trim.append(v-u*1.74)
        g.piece(ribs,lambda k,i,p: tone((IVORY,BISQUE,OCHRE,ROSE,AZURE,
                                         SAND,IVORY,BISQUE)[i],1. if k%2 else .8),
                QUARTZ,'chamber rib')
        g.tube([row[6] for row in ribs],.59,SUN,GOLD,6,'crest piping')
        g.tube(trim,.49,FOAM,MINT,6,'luminous keystone edge')
        for k in range(3,21,3):
            a,b = ribs[k][0],ribs[k][6]
            pearl(g,a.lerp(b,.64),1.31 if j==0 else .92)
        if j==0:
            for s in SIDES:
                p = V((s*52.,-31.,depth))
                g.tiers([(p.x,y,p.z,r,r*.91) for y,r in
                         ((-41.,8.91),(-32.,8.3),(-31.,9.51),(-28.,8.36),
                          (-26.,6.69),(-25.,6.89),(-23.,5.7))],12,
                        [INK,NAVY,TURQUOISE,FOAM,AZURE,SUN,IVORY],
                        QUARTZ,'fallen pedestal')
    # Giant scallop with raised ribs and a warm lip above the entry.
    origin = V((1.7,53.,65.1))
    for j in range(13):
        angle = (j-6)*.159
        axis = X*sin(angle)+Y*cos(angle)
        normal = X*cos(angle)-Y*sin(angle)
        length = 33.-6.3*abs(j-6.)/6.
        c = BLUSH if j%3==0 else IVORY if j%3==2 else BISQUE
        path = []
        for f,w,t in ((0.,.39,0.),(.23,1.23,2.3),(.58,2.04,4.4),
                      (.88,2.43,3.3),(.989,1.22,2.4),(1.,.17,2.14)):
            p = origin+axis*length*f+Z*t
            path.append([p+normal*u*w+Z*d*w for u,d in
                         ((-1.,0.),(-.46,.58),(0.,.91),(.53,.68),(1.,0.),
                          (.36,-.82),(-.43,-.89))])
        g.piece(path,lambda k,i,p: tone(c,(.68,1.,1.08,.89,.67,.61,.71)[i]),
                QUARTZ,'scallop valve')
        g.tube([r[1]+Z*.08 for r in path],.18,SUN,GOLD,5,'fluting')
    p = V((1.7,56.,68.74))
    g.disk(p,Z,8.44,8.21,1.58,EMERALD,JADE,'pearl setting',24)
    g.disk(p+Z*1.47,Z,7.26,7.16,1.33,SUN,GOLD,'pearl bezel',22)
    pearl(g,p+2.3*Z,4.53)
    for s in SIDES:
        scroll = bez(p+s*X*5.-Y*2.,(s*21.,50.,69.),(s*20.,73.,70.1),
                     (s*37.,61.,63.),14)
        g.tube(scroll,[1.9-i*.099 for i in range(15)],SUN,GOLD,7,'pearl scroll')
        g.tube([q+Y*1.04 for q in scroll],.37,FROST,MINT,5,'mineral inlay')


def draping_roots(g):
    # Roots fork toward the underside of the rock instead of hanging
    # vertically. The larger front roots frame the coral antlers.
    for i,(x,z,y,d) in enumerate(((-70.,60.,89.,71.),(-47.,60.,88.,25.),
            (31.,61.,86.,15.),(61.,60.,82.,35.),(80.,39.,76.,69.),
            (81.,-19.,73.,87.),(54.,-56.,81.,51.),(-55.,-55.,82.,41.),
            (-82.,-27.,73.,56.),(-82.,31.,72.,92.))):
        slope = copysign(1.,x)
        h = 1. if z>0. else -1.
        trunk = bez((x,y,z),(x+slope*11.3,y-d*.29,z+8.52*h),
                    (x+slope*3.58,y-d*.72,z+3.51*h),(x+5.*slope,y-d,z-3.61*h),12)
        g.tube(trunk,[2.76-.21*k for k in range(13)],BARK,STONE,6,'petrified root')
        for k in (3,6,8):
            start = trunk[k]
            across = 6.*slope*(-1 if k==6 else 1)
            line = bez(start,start+V((across,-4.,h*3.)),start+V((across*1.44,-8.,h*4.)),
                       start+V((across,-d*.3,h*2.)),6)
            g.tube(line,[1.19,.93,.81,.67,.52,.37,.085],SHADE,COAST,5,'winding shoot')
            for r in (2,4):
                pos = line[r]
                a = across*.48
                g.tube([pos,pos+V((a,-.8,h)),pos+V((a*1.32,-2.81,.7*h))],
                       [.15,.9,.08],LIME if k==8 else LEAF,COAST,5,'leaf',wide=1.6)


def crown(g):
    # Turf on an uneven cap slopes towards the right-hand arcade ruins.
    for i,(x,y,z,r,d) in enumerate(((0.,92.,-3.,69.,51.),(-43.,94.,12.,36.,47.),
                                   (38.,89.,21.,39.,38.),(57.,84.,-21.,31.,31.),
                                   (-24.,91.,-27.,42.,31.),(16.,90.,48.,39.,13.))):
        g.tiers([(x,y+h,z,r*scale,d*scale) for h,scale in
                 ((-12.,.87),(-4.,1.01),(-1.,.99),(0.,1.),(1.,.86),(2.11,.45))],
                21,[BARK,EMERALD,SHADE,GRASS,LEAF,LIME],COAST,'hanging pasture',
                phase=i*.91,rough=.08)
    for j in range(36):
        a = tau*j/36.
        x,z = 71.*cos(a),55.*sin(a)
        y = 88.8-3.62*cos(a)
        r = rng.uniform(4.1,10.23)
        g.tiers([(x,y+h,z,r*k,r*k*.83) for h,k in
                 ((-5.,.54),(-2.,.97),(1.,1.03),(3.,.68),(3.88,.33))],
                7,[SHADE,SHADE,GRASS,LEAF,LIME],COAST,'hanging turf',rough=.18)
    for side in SIDES:
        for x,z,height in ((18.,22.,19.),(55.,12.,15.),(42.,-27.,22.)):
            if side==-1 and x==18.: continue
            x *= side
            y = 90. if side>0 else 92.
            g.tube([(x,y,z),(x+1.,y+height*.49,z+2.),
                    (x-2.,y+height,z+1.)],[2.31,1.68,1.22],BARK,STONE,8,'cloud pine')
            for j in range(4):
                u,v = x+8.*cos(j*2.29),z+8.*sin(j*2.29)
                crown_y = y+height+(j-1.14)*3.18
                g.tube([(x,y+.33*height,z),(u-2.,crown_y-4.,v),
                        (u,crown_y,v)],[1.24,.98,.56],BARK,STONE,6,'bough')
                g.tiers([(u,crown_y+d,v,r,r*.77) for d,r in
                         ((-2.1,3.74),(0.,10.54),(2.,9.3),(4.,4.66))],
                        9,[SHADE,GRASS,LEAF,LIME] if side>0 else
                        [RUST,CANDY,BLOOM,BLUSH],COAST,'wind crown',rough=.17)
    # The remains of a seven-bay lookout. One broken end is visible over
    # the opening and columns descend into the upper stonework.
    for j in range(8):
        x = -41.+j*11.
        h = 114. if j<7 else 102.
        g.tiers([(x,y,43.,r,r) for y,r in
                 ((81.,2.67),(95.,2.67),(96.,2.81),(97.,2.04),
                  (98.,1.54),(h-2.2,1.47),(h-1.,1.92),(h,2.15))],
                9,[AZURE,IVORY,SUN,ROSE,IVORY,IVORY,BISQUE,SUN],
                QUARTZ,'ruined colonnade')
        if j<6:
            g.arch(x+5.5,111.,4.3,4.31,1.52,41.2,44.88,IVORY,10)
            g.box(x+5.5,117.8,43.,11.2,2.46,5.96,EMERALD)
            g.box(x+5.5,119.,43.,11.2,.53,6.44,SUN,GOLD)
    for j in range(3):
        x = -14.+5.2*j
        shard(g,(x,117.,43.),(x+1.,126.+9.*(j==1),44.),2.52,j!=1)


def tidal_dial(g):
    # This half-buried astronomer's astrolabe in the floor only appears
    # when descending into the conch. The markings continue down the axis.
    p = V((-1.,-31.71,9.41))
    g.tiers([(p.x,p.y+y,p.z,r,r) for y,r in
             ((-17.,29.),(-5.,31.),(-3.4,31.72),(-1.1,31.07),(-.5,30.8),
              (-.31,28.41),(0.,28.21))],48,
            [INK,AZURE,SUN,EMERALD,SEA,EMERALD,NAVY],JADE,'buried chart')
    for r,w,c,m in ((28.21,.56,SUN,GOLD),(26.,.37,LEMON,GOLD),
                    (22.51,.32,FOAM,MINT),(11.53,.5,SUN,GOLD)):
        g.tube([p+r*(X*cos(i*tau/48)+Z*sin(i*tau/48)) for i in range(49)],
               w,c,m,5,'chart circle')
    for j in range(24):
        a = tau*j/24.
        e = X*cos(a)+Z*sin(a)
        h = e.cross(Y)
        g.beam(p+22.7*e,p+e*(27.31 if j%3==0 else 25.41),.71,.63,IVORY,QUARTZ)
        if j%2: continue
        r = 21.4 if j%6==0 else 17.1
        g.piece([[p+e*x+Y*(y+lift)+h*w for x,y,w in
                  ((1.,.36,0.),(8.,.18,2.95),(r,.39,0.),(8.,.18,-2.95))]
                 for lift in (-.4,.37)], BISQUE if j%6 else SUN,GOLD,'compass rose')
        g.tube([p+Y*.73+e*1.84,p+Y*.86+e*8.,p+Y*.75+e*(r-.35)],
               [.12,.94,.11],EMERALD,JADE,5,'inlay')
    g.disk(p+Y*.25,Y,5.98,5.98,2.04,FOAM,MINT,'rose centre',20)
    for x in (-32.,32.):
        g.box(x,-37.91,1.,3.18,13.64,112.,NAVY,STONE,'half-buried curb')
        for sign in SIDES:
            g.tube([(x+sign*.92,-31.11,-55.),(x+sign*.92,-31.11,57.)],
                   .28,SUN,GOLD,5,'inlaid guide')
        for i in range(12):
            z = 54.-9.5*i
            g.disk((x,-31.23,z),Y,1.72,2.31,.62,EMERALD,JADE,'tide bead',7)
            pearl(g,(x,-30.37,z),.71 if i%3 else 1.27)


def sculpt(g):
    beds(g)
    crags(g)
    scallop_ribs(g)
    aurora(g)
    nautilus(g)
    crystal_gardens(g)
    for p,s,yaw,c in (((-65.,-35.,63.),1.98,.13,CANDY),
                      ((62.,-36.,63.),1.55,-.18,BLOOM),
                      ((-43.6,-31.,52.),.59,.89,BLUSH),
                      ((-47.,-28.,-18.),.77,1.12,CANDY),
                      ((49.,-33.,39.),.66,-1.46,CANDY),
                      ((-62.,-35.,-59.),1.3,.52,BLOOM),
                      ((55.,-32.,-56.),1.21,-.48,CANDY),
                      ((-53.,-25.,-47.),.77,.53,BLOOM)):
        coral(g,p,s,yaw,c)
    tidal_dial(g)
    draping_roots(g)
    crown(g)


def audit(g):
    half_width = 103.
    floor_y,ceiling_y = -180.,140.
    for face in g.faces:
        x, _, y = zip(*(g.vertices[k] for k in face))
        if max(y)>-26. and min(y)<39.:
            half_width = min(half_width,max(min(x),-max(x)))
        if min(x)<36. and max(x)>-36.:
            if max(y)<=0.:
                floor_y = max(floor_y,max(y))
            else:
                ceiling_y = min(ceiling_y,min(y))
        if min(half_width-36.,-26.-floor_y,ceiling_y-39.)<0.:
            raise ValueError(f'Passage obstruction at {face}: {[g.vertices[i] for i in face]}')
    return half_width,floor_y,ceiling_y


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Joinery('The hanging conch')
    sculpt(g)
    width,bed,ceiling = audit(g)
    count = sum(len(face)-2 for face in g.faces)
    print('Cavern',count,width,bed,ceiling,flush=True)
    assert count<=92000,count
    mats = [material('Weathered clastic stone',.86,0.,(.012,.009,.005)),
            material('Beaten gold',.27,.53,(.072,.027,.004)),
            material('Crown meadow',.85),material('Sunset staghorn',.74,0.,(.145,.023,.008)),
            material('Jade',.47,.06,(.004,.063,.066)),
            material('Apricot pearls',.23,.05,(1.18,.44,.094)),
            material('Sea light',.27,.06,(.021,.52,.53)),
            material('Calcite shell',.52,.11,(.091,.052,.034))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    obj['clear_half_width_m'] = width
    obj['floor_upper_bound_m'] = bed
    obj['ceiling_lower_bound_m'] = ceiling
    path = ART/'cavern.glb'
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(length))
    draws = doc['meshes'][0]['primitives']
    acc = doc['accessors']
    assert len(draws)==len(mats)
    assert sum(acc[d['indices']]['count'] for d in draws)==count*3
    points = [acc[d['attributes']['POSITION']] for d in draws]
    low = [min(p['min'][i] for p in points) for i in range(3)]
    high = [max(p['max'][i] for p in points) for i in range(3)]
    assert max(-low[0],high[0])<103. and max(-low[2],high[2])<=77.,(low,high)
    assert low[1]>=-180. and high[1]<=140.,(low,high)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_cavern.blend'))=={'FINISHED'}
    report = dict(file=path.name,bytes=size,min=low,max=high,min_half_width=width,
                  floor_max_y=bed,ceiling_min_y=ceiling,draws=len(draws),
                  triangles=count,parts=dict(g.parts))
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS cavern',count,low,high,'opening',width*2,bed,ceiling,flush=True)


if __name__ == '__main__':
    main()
