"""Dawn Gate, an original winged portal above the sky whale.

Game metres, Y up and +Z on the approach. The two lyres and their strings
stand on the island shoulders, entirely outside the central flying aperture.
Run tools/world_tour_blender.ps1 -Model whale_gate.
"""
import json
from math import cos, sin, pi, tau, sqrt
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, Carving, bez, blend, material, tone
from tour_paint import painted_glb

ART = ROOT/"godot/art/whale"
QA = ROOT/"artifacts/grand-prix/world-tour/qa/whale_gate"
SIDES = (-1,1)
LIME, BRASS, ENAMEL, MARBLE, LIGHT, SILK = range(6)
INK, DEEP, LAPIS, SEA = "112443","153843","145479","14717c"
TIDE, LAKE, TEAL, JADE = "09667e","1492a3","23bebb","78e3ca"
FOAM = "97ebdb"
SHALE, ASH, DOVE, SILVER = "7c7480","a99588","c8c3bb","e4e5e6"
SAND, BLUSH, SHELL, IVORY = "d5a070","f2c996","ffe7bd","fff8db"
BARK, BRONZE, COPPER, AMBER = "733824","ab5329","cf7928","e99224"
GOLD, SUN, FLARE, STAR = "ffb62e","ffe875","fff5b0","dbffff"
OCHRE, FIRE, RED = "b6441b","ff732b","ec4024"


class Dawn(Carving):
    def box(self,x,y,z,w,h,d,tint,mat=LIME,name="stone"):
        self.piece([[(x+u*w*.5,y+v*h*.5,z+s*d*.5) for u,v in
                     ((-1,-1),(1,-1),(1,1),(-1,1))] for s in SIDES],
                   lambda j,i,p:tone(tint,(.61,.74,1.18,.995)[i]),mat,name)

    def bar(self,a,b,w,h,tint,mat=BRASS,name="brace"):
        a,b = V(a),V(b)
        axis = (b-a).normalized()
        u = axis.cross(Z if abs(axis.z)<.95 else Y).normalized()*(w*.5)
        v = axis.cross(u).normalized()*(h*.5)
        self.piece([[p+q for q in (-u-v,u-v,u+v,-u+v)] for p in (a,b)],
                   lambda j,i,p:tone(tint,(.68,1.12,.92,.66)[i]),mat,name)

    def octagonal(self,x,z,profile,mat=LIME,name="pier"):
        rows = []
        for y,w,d,c in profile:
            a,b = w*.72,d*.69
            rows.append([(x+u,y,z+v) for u,v in
                         ((a,d),(-a,d),(-w,b),(-w,-b),(-a,-d),(a,-d),(w,-b),(w,b))])
        self.piece(rows,lambda j,i,p:tone(profile[j][3],.92 if i%2 else 1.),mat,name)

    def turned(self,x,z,sections,n=12,mat=BRASS,name="fitting"):
        self.tiers([(x,y,z,r,r) for y,r,c in sections],n,
                   [c for y,r,c in sections],mat,name,pi/n)

    def leaf(self,p,q,w,depth,tint,mat=BRASS,name="gilded leaf",bend=0.):
        p,q = V(p),V(q)
        across = (q-p).cross(Z).normalized()
        rows = []
        for j,(t,k) in enumerate(((0.,.09),(.35,1.),(.67,.699),(1.,.037))):
            c = p.lerp(q,t)+across*(bend*sin(pi*t))
            rows.append([c+across*u*w*k+Z*v*depth*k for u,v in
                         ((-1,0),(-.14,1.),(1,.013),(0,-.34))])
        self.piece(rows,lambda j,i,p:tone(tint,(.57,1.37,.85,.43)[i]),mat,name)

    def line(self,path,w,tint=GOLD,mat=BRASS,name="filigree",tip=.17,n=5):
        m = len(path)-1
        self.tube(path,[w*(1.-(1.-tip)*(j/m)**1.49) for j in range(m+1)],
                  tint,mat,n,name)


def feather(g,path,width,depth,big=False,primary=False,blue=False):
    # A four-sided wing vane with rolled hems and an embossed split spine.
    # Sweep the width perpendicular to the bezier tangent, not the world axes.
    count = 26 if big else 16
    p = bez(*path,n=count)
    cross = []
    def at(j,u,h):
        center,v,normal,w,d = cross[j]
        return center+v*w*u+normal*d*h
    for j,c in enumerate(p):
        t = j/count
        axis = (p[min(count,j+1)]-p[max(0,j-1)]).normalized()
        v = axis.cross(Z).normalized()
        normal = v.cross(axis).normalized()
        w = width*(.37*(1.-t)+.014+.79*sin(pi*t)**.79)
        d = depth*(.36*(1.-t)+.024+.77*sin(pi*t)**.61)
        cross.append((c,v,normal,w,d))
    profile = ((-1.,.017),(-.932,.293),(-.82,.348),(-.37,.564),
               (-.077,.92),(.022,1.),(.102,.841),(.772,.252),(.926,.21),
               (1.,.035),(.87,-.226),(.069,-.73),(-.27,-.632),(-.84,-.289))
    if blue:
        tints = (BRONZE,GOLD,JADE,LAKE,TIDE,TEAL,JADE,SEA,LAKE,AMBER,SEA,LAKE,TIDE,TEAL)
    else:
        tints = (SAND,IVORY,SHELL,IVORY,BLUSH,IVORY,SHELL,IVORY,SILVER,DOVE,SAND,IVORY,SHELL,DOVE)
    def vane(j,i,p):
        return blend(tints[i],DOVE if not blue else DEEP,.48*(1.-j/count)**2)
    g.piece([[at(j,u,h) for u,h in profile] for j in range(count+1)],vane,
            ENAMEL if blue else MARBLE,"feather")
    g.line([at(j,.021,.997) for j in range(count+1)],.52 if big else .338,
           SUN if primary else GOLD,name="gilded spine",n=5)
    if big:
        g.line([at(j,-.913,.28) for j in range(count+1)],
               .412,GOLD if primary else BLUSH,name="rolled hem",n=4)
        g.line([at(j,.079,-.717) for j in range(count+1)],
               .417,AMBER,name="reverse spine",n=4)
        # Three-pronged enamel flame contours set into the marble.
        for i in range(4,20,5):
            for side in SIDES:
                q = [at(i+j,u*side,h) for j,(u,h) in enumerate(
                    ((.04,.978),(.18,.811),(.41,.591),(.623,.422),(.837,.297),(.936,.23)))]
                g.line(q,.234,LAKE if primary and i<11 else GOLD,name="barb",n=4)
        for i in (5,12,19):
            g.disk(at(i,.021,.99),Z,.68,.95,.44,JADE if primary else SUN,
                   ENAMEL if primary else BRASS,"quill pin",n=7)


def fan(g):
    # Eight outer feathers ascend from the cape. Separate vanes come forward
    # over their roots so the fan can be read from above and from below.
    for a,b,c,d,w,h in (
        ((108,26,-15),(112,37,-18),(125,36,-21),(135,49,-22),6.82,3.2),
        ((107,35,-16),(119,46,-20),(140,50,-21),(145,67,-22),7.61,3.2),
        ((105,46,-16),(129,57,-22),(145,63,-20),(150,87,-20),8.33,3.8),
        ((104,56,-16),(130,69,-21),(150,81,-17),(152,111,-18),9.1,4.16),
        ((103,65,-15),(129,85,-19),(149,103,-16),(151,140,-14),10.2,4.5),
        ((98,78,-12),(118,99,-17),(148,124,-15),(139,169,-13),12.58,5.48)):
        feather(g,(a,b,c,d),w,h)
    feather(g,((99,68,-7),(130,92,-14),(156,149,-9),(107,202,-8)),13.,5.73,True)
    feather(g,((91,14,-1),(79,87,-2),(143,146,-3),(74,211,.7)),16.9,7.58,True,True)
    feather(g,((104,13,2.16),(66,71,7.4),(130,122,8.32),(66,180,9.8)),
            13.85,6.3,True,True)
    feather(g,((90,20,10.4),(71,63,14.11),(111,103,14.65),(77,142,14.31)),
            9.51,4.8,True)
    feather(g,((102,17,3.5),(69,65,8.9),(124,93,16.3),(92,141,15.9)),
            9.3,4.6,True,True,True)
    for i in range(6):
        feather(g,((107+i*.7,38+i*10,2.),(122,54+i*9.,4.5),
                   (122+i*1.12,61+i*12.,6.),(131+i*1.52,72+i*12.6,9.1)),
                5.65+i*.41,3.27,blue=i<3)
    # Swept feather roots and a gold-and-jade cuff lock into the island.
    g.octagonal(107.,0.,[(-14,27,23,INK),(3.8,27,22,SEA),(12.4,23,21,LAKE),
                         (18.45,25,20,JADE),(24.4,22,19,TEAL),(33.7,18,17,SEA),
                         (48.3,15,13,TIDE),(59.9,14,11,LAKE),
                         (67.3,12,8,JADE),(72.3,9,7,TEAL)],ENAMEL,"wing root")
    for y,w,d in ((13.7,26,22),(18.26,26.6,21.6),(25.7,22.4,19.45)):
        g.octagonal(107.,0.,[(y-1.26,w-.32,d-.46,BRONZE),(y,w,d,GOLD),
                             (y+1.,w,d,SUN),(y+1.53,w-.68,d-.61,COPPER)],BRASS,"cuff")
    for face in SIDES:
        z = face*14.8
        for i in range(4):
            p = (104.+i*4.4,17.63,face*20.)
            q = (122.+i*5.1,56.+i*13.3,z)
            g.leaf(p,q,3.56,face*2.72,JADE if i%2 else FOAM,ENAMEL,
                   "wing vanes",-4.8+i)
            g.line(bez(p,(115.+i*4.,43.,face*20.),(120.+i*4.8,53.74+i*8.,z),q),
                   .71,GOLD)


def lyre(g):
    # A shallow enamel soundboard, with the strings tensioned in front of it.
    top = bez((93.5,82.,22.19),(109,84.,23.37),(119,91.,24.92),(133.,111.47,24.88),n=14)
    low = bez((95.3,23.54,22.82),(103,29.8,23.44),(114,31.4,24.2),(123,36.6,24.3),n=14)
    rings = []
    for a,b in zip(low,top):
        u = a.lerp(b,.797)
        q = a.lerp(b,.148)
        rings.append([q-Z*7.7,q-Z*3.45,u-Z*3.45,u-Z*7.7])
    g.piece(rings,lambda j,i,p: (DEEP,SEA,TIDE,INK)[i],ENAMEL,"enamel soundboard")
    for m,path in enumerate((top,low)):
        g.tube(path,1.17 if m else .89,GOLD,BRASS,9,"lyre bar")
        g.tube([p+Y*.68-Z*.11 for p in path],.39,SUN,BRASS,5,"bar edge")
    for j in range(1,14):
        a,b = low[j],top[j]
        g.tube([a,b],.188,STAR,LIGHT,6,"harp string")
        axis = (b-a).normalized()
        for c,d in ((a,axis),(b,-axis)):
            g.tube([c-d*.91,c+d*.41,c+d*1.5,c+d*2.48],
                   [.47,.78,.46,.256],AMBER,BRASS,6,"string pin")
            g.disk(c+Z*1.,Z,.58,.58,.48,JADE,ENAMEL,"enamel pin",n=7)
    feather(g,((96,18.62,23.44),(85.35,49.,23.91),(102.,64.,22.1),(90.66,96.87,22.)),
            5.38,2.56,False,True)
    feather(g,((123.16,27.15,23.59),(121.,65.,23.6),(146.3,79.,23.88),
               (130.42,122.73,24.07)),5.72,3.33,False,True)
    for d in SIDES:
        x = 108.91+d*9.06
        g.leaf((x,25.,24.04),(x+d*7.21,41.09,23.91),2.71,1.23,
               TEAL,ENAMEL,"leaf cleat",2.16*d)
    g.disk((109.,26.1,23.41),Z,5.47,5.47,2.81,GOLD,BRASS,"harp seal",n=14)
    g.disk((109.,26.1,25.46),Z,4.31,4.31,1.75,TEAL,ENAMEL,"harp seal",n=14)
    for j in range(7):
        a = j*tau/7.
        g.leaf((109.,26.1,27.12),(109.+3.92*cos(a),26.1+3.92*sin(a),27.12),
               .591,.43,SUN,BRASS,"star")


def pillar(g):
    # Flared doorway supports. The smallest X coordinate of the toe is 49.25.
    g.octagonal(62.9,0.,[(-23.6,13.64,19.41,ASH),(.82,13.64,19.41,DOVE),
                         (1.77,13.22,18.2,SHELL),(3.61,12.83,18.2,IVORY),
                         (5.28,10.42,15.61,SAND),(8.81,10.4,15.61,SHELL),
                         (9.74,11.19,16.1,DOVE),(13.54,8.17,13.32,SHELL),
                         (20.11,6.02,12.46,IVORY),(53.36,5.71,11.46,SHELL),
                         (64.53,6.41,12.03,IVORY),(70.26,7.72,12.58,BLUSH),
                         (72.25,9.18,13.06,IVORY),(74.73,9.19,13.46,DOVE),
                         (76.1,8.44,13.43,IVORY)],MARBLE,"door jamb")
    for y,w,d in ((3.77,13.1,18.4),(10.31,11.31,16.67),
                  (65.69,6.88,12.89),(70.99,8.62,13.04),(73.79,9.78,13.71)):
        g.octagonal(62.9,0.,[(y-.76,w-.28,d-.32,BRONZE),(y-.29,w,d,GOLD),
                              (y+.46,w,d,SUN),(y+.88,w-.34,d-.26,COPPER)],
                    BRASS,"gilded collar")
    for d in SIDES:
        path = bez((62.9,12.58,d*13.77),(61.7,25.41,d*12.22),
                   (64.21,54.98,d*10.67),(62.9,66.04,d*12.36),18)
        g.tube(path,[2.54-.79*sin(i*pi/18.) for i in range(19)],LAKE,ENAMEL,8,"column recess")
        for v in SIDES:
            g.tube([p+X*(v*(2.25-.76*sin(i*pi/18.)))+Z*d*.79 for i,p in enumerate(path)],
                   .352,GOLD,BRASS,5,"chased edge")
            g.leaf((62.9,15.6,d*16.43),(62.9+v*6.31,26.8,d*12.41),1.98,
                   d*1.02,GOLD,name="palm leaf",bend=-v*1.61)
        for y,z in ((15.16,16.36),(57.71,13.63)):
            g.disk((62.9,y,d*z),d*Z,3.47,4.13,1.27,GOLD,BRASS,"jamb device",n=10)
            g.disk((62.9,y,d*(z+.97)),d*Z,2.33,3.21,.81,TEAL,ENAMEL,"jamb gem",n=9)
        for i in range(7):
            g.disk((62.9,24.1+i*4.57,d*(14.19-1.03*sin(.376*i))),
                   d*Z,.59,.86,.34,STAR,LIGHT,"pearl stud",n=6)
    # Two ribs support the tall outer feathers and the landing behind them.
    for z in SIDES:
        path = bez((126.7,-24.,z*14.47),(99.31,-7.77,z*13.4),
                   (91.44,25.42,z*11.71),(86.11,84.39,z*8.36),14)
        g.tube(path,[5.7-.24*i for i in range(15)],COPPER,BRASS,8,"copper buttress")
        g.tube([p+z*Z*(5.66-.24*i) for i,p in enumerate(path)],
               .59,AMBER,BRASS,5,"brace rib")
    g.turned(86.,0.,[(-7.,7.91,TEAL),(12.06,8.63,SEA),(15.9,6.74,IVORY),
                      (24.,4.01,SAND),(52.3,3.71,SHELL),(70.91,5.36,IVORY),
                      (75.1,6.39,COPPER),(85.2,7.38,IVORY)],12,MARBLE,"side column")
    # Open side arcade. Its centre is free of crossbars, too.
    rings = []
    for i in range(19):
        a = pi*i/18.
        rings.append([(75.25+(8.93+u)*cos(a),52.61+(15.73+v)*sin(a),z)
                      for u,v,z in ((0,0,-8.53),(0,0,8.53),(.75,1.25,9.68),
                                    (3.46,4.21,9.68),(4.23,5.94,8.23),
                                    (4.23,5.94,-8.23),(3.46,4.21,-9.68),(.75,1.25,-9.68))])
    g.piece(rings,lambda j,i,p:(DOVE,SHELL,GOLD,IVORY,BLUSH,DOVE,IVORY,GOLD)[i],
            MARBLE,"side arcade")
    for face in SIDES:
        for i in range(9):
            a = i*pi/8.
            g.disk((75.25+11.1*cos(a),52.61+18.36*sin(a),face*9.56),
                   face*Z,.59,.81,.57,GOLD,BRASS,"arcade button",n=6)
        g.line(bez((65.2,73.4,face*10.43),(70.44,71.24,face*10.4),
                   (76.3,74.,face*10.81),(86.71,89.4,face*12.4),14),1.63,GOLD,tip=.79)
    # A spear finial on the portal shoulder.
    g.turned(64.23,0.,[(77.,6.14,DOVE),(86.23,5.71,IVORY),(92.,4.43,TEAL),
                         (95.4,4.89,GOLD),(96.74,2.57,BRONZE),(101.14,1.73,COPPER),
                         (103.36,3.13,AMBER),(106.57,1.53,SUN),(114.86,.19,AMBER)],
             10,BRASS,"shoulder spire")


def lintel(g):
    # Full-depth voussoir band. Elliptical intrados stays well above the
    # pilot even at the shoulders, where the two copper rails turn downward.
    def point(a,t,z):
        return V(((58.5+12.6*t)*cos(a),75.+(56.+19.*t)*sin(a),z))
    half = [(0.,10.5,BLUSH),(.041,11.33,IVORY),(.12,11.33,SAND),(.17,10.89,SHELL),
            (.225,11.46,IVORY),(.248,10.16,TEAL),(.68,10.16,LAKE),(.724,11.57,SHELL),
            (.808,11.57,IVORY),(.856,11.06,DOVE),(.938,11.46,IVORY),(1.,10.12,BLUSH)]
    shape = half+[(u,-z,c) for u,z,c in reversed(half)]
    g.piece([[point(i*pi/54.,u,z) for u,z,c in shape] for i in range(55)],
            lambda j,i,p:shape[i][2],MARBLE,"gateway vault")
    for d in SIDES:
        for t,r,z,c in ((.056,.54,11.29,AMBER),(.228,.39,11.44,SUN),
                        (.71,.687,11.39,GOLD),(.947,.42,11.36,GOLD)):
            g.tube([point(i*pi/48.,t,d*z) for i in range(49)],
                   r,c,BRASS,5,"archivolt")
        for j in range(23):
            a,b = (j+.04)*pi/23.,(j+.96)*pi/23.
            mid = (a+b)*.5
            g.piece([[point(t,u,d*z) for u,z in ((.268,10.08),(.268,10.66),(.679,10.66),(.679,10.08))]
                     for t in (a,mid,b)],SEA if j%2 else DEEP,ENAMEL,"arch tile")
            if j in (10,11,12):
                continue
            for s in SIDES:
                g.leaf(point(mid,.278,d*10.89),point(a if s>0 else b,.586,d*10.93),
                       1.02,d*.706,GOLD,name="gilded fan",bend=s*.66)
            g.leaf(point(mid,.289,d*10.98),point(mid,.689,d*10.99),.88,d*.82,FOAM,ENAMEL,"fan keel")
            g.disk(point(mid,.42,d*11.43),Z*d,.607,.607,.54,STAR,LIGHT,"stud",n=7)
        for j in range(9):
            a = (j+.5)*pi/9.
            p = point(a,1.,d*6.73)
            norm = V((cos(a),sin(a),0))
            g.tube([p-norm*1.47,p+norm*.943,p+norm*2.74,p+norm*6.42],
                   [1.91,1.67,1.11,.079],AMBER,BRASS,7,"gold crest")
    # Under-vault gilded ribs and a luminous line along the keystone.
    for i in range(1,12):
        a = i*pi/12.
        g.tube([point(a,.004,-10.31),point(a,.004,10.31)],.521,GOLD,BRASS,7,"coffer")
    g.tube([point(i*pi/50.,.002,0) for i in range(51)],.617,JADE,LIGHT,6,"sky thread")


def sundisk(g):
    c = V((0,144.9,11.51))
    g.disk(c,Z,16.28,16.87,4.6,BRONZE,BRASS,"medallion",n=32)
    g.disk(c+Z*2.49,Z,15.51,16.24,3.84,GOLD,BRASS,"medallion",n=32)
    g.disk(c+Z*4.38,Z,13.63,14.51,3.16,SEA,ENAMEL,"enamel sun",n=28)
    for j in range(16):
        a = j*tau/16.
        ray = V((cos(a),sin(a),0))
        q = c+Z*7.23
        g.leaf(q+ray*3.03,q+ray*(13.41 if not j%2 else 10.56),
               1.89 if not j%2 else 1.42,1.13,
               SUN if not j%2 else GOLD,name="sunburst",bend=.69)
        if j%2:
            g.disk(q+ray*11.76,Z,.482,.482,.53,STAR,LIGHT,"pearl",n=6)
    # The turquoise diamond in the rose is faceted, not a flat emblem.
    for r,d,tint,mat in ((7.3,0.,SUN,BRASS),(6.31,.88,LAKE,ENAMEL),(3.09,3.24,FOAM,LIGHT)):
        g.piece([[(w*r*cos(a),144.9+r*1.29*w*sin(a),18.12+d+h)
                  for a in (0.,pi*.5,pi,1.5*pi)] for w,h in ((1.,0.),(.89,.89),(.051,3.81))],
                lambda j,i,p:tone(tint,(.69,1.14,.907)[j]),mat,"jewel")
    previous = g.place
    for d in SIDES:
        g.place = lambda p: previous((d*p[0],p[1],p[2]))
        # Paired swept horns echo the silhouette of the outer wing tips.
        g.line(bez((.25,158.68,13.7),(15.61,162.13,16.34),
                   (3.36,173.89,13.73),(.14,181.18,11.83),n=15),
               2.88,GOLD,name="solar horn")
        g.line(bez((6.19,158.46,14.51),(8.34,166.34,15.23),
                   (16.51,164.93,14.8),(17.18,176.47,13.93),n=12),
               2.21,AMBER,name="solar horn")
        g.line(bez((6.48,132.11,14.02),(5.21,124.09,14.43),
                   (1.4,123.17,14.27),(.03,112.91,12.64),n=13),
               2.38,GOLD,name="pendant")
        g.leaf((10.18,150.34,14.04),(19.63,161.16,12.7),2.54,1.44,SUN,bend=1.81)
        g.leaf((14.63,143.72,13.77),(29.33,148.78,13.16),2.13,1.61,SUN,bend=2.71)
    g.place = previous
    g.leaf((0,157.81,14.35),(0,173.09,13.92),3.76,2.34,JADE,ENAMEL,"sky fire")
    g.leaf((0,172.44,12.47),(0,185.42,10.89),1.97,1.53,SUN,name="crown")
    g.leaf((0,130.21,14.17),(0,118.09,13.47),2.36,1.69,JADE,ENAMEL,"pendant gem")


def streamer(g,x,y,z,k):
    # The forked signal flags blow outwards from their bronze collars.
    g.turned(x,z,[(y,1.746,BARK),(y+1.8,1.716,GOLD),(y+2.03,.689,BRONZE),
                  (y+43.*k,.46,AMBER),(y+45.*k,.32,BRONZE)],8,BRASS,"flagstaff")
    h = y+43.*k
    g.turned(x,z,[(h-1.48,.68,COPPER),(h,.82,SUN),(h+1.7,1.38,GOLD),
                  (h+3.69,.764,AMBER),(h+6.66,.051,SUN)],8,BRASS,"spearpoint")
    for i in range(2):
        path = []
        for j in range(16):
            t = j/15.
            w = 2.*k*(1.-.77*t*t)
            p = V((x+t*k*(18.2-i*2.2),h-4.36*k+i*3.82*k+
                   k*(1.31*t*i+1.71*sin(t*tau-.21*i)),z+k*2.37*sin(t*tau*1.32)))
            path.append([p+V((0,u*w,v+.29*w*u*cos(t*3.56)))
                         for u,v in ((-1.,-.09),(1.,-.09),(1.,.09),(-1.,.09))])
        g.piece(path,lambda j,u,p:blend(RED,FIRE,.54+.39*cos(j*.85+i)),SILK,"forked streamer")
        g.tube([row[2] for row in path],.124*k,GOLD,SILK,4,"silk rim")


def baluster(g,x,y,z,h):
    g.turned(x,z,[(y-.21,1.16,DOVE),(y+.46,1.05,IVORY),(y+1.27,.59,SHELL),
                  (y+h-.31,.587,IVORY),(y+h+.54,1.01,GOLD),(y+h+1.04,.576,BLUSH)],
             6,MARBLE,"baluster")
    g.turned(x,z,[(y+h+.71,.64,COPPER),(y+h+1.59,.84,GOLD),
                  (y+h+2.68,.079,SUN)],6,BRASS,"acorn")


def precinct(g):
    # Keep the island's own grass and chalk visible between the platforms.
    g.octagonal(103.46,0.,[(-35.41,30.6,12.5,DEEP),(-21.15,37.6,14.4,ASH),
                            (-12.63,43.6,18.61,DOVE),(-10.81,46.31,21.66,IVORY),
                            (-7.42,46.33,22.38,BRONZE),(-6.21,45.27,22.46,LAKE),
                            (-2.77,45.36,22.83,TEAL),(-1.46,46.35,23.6,SHELL),
                            (1.21,46.19,23.67,IVORY),(2.51,45.13,23.31,DOVE)],
                LIME,"island shoe")
    for face in SIDES:
        # Small side terraces anchor the narrow running rail.
        for x,w in ((76.,15.83),(134.,13.16)):
            g.octagonal(x,face*18.71,[(-11.71,w-5.,5.,DEEP),(-3.38,w-2.1,8.15,SAND),
                                      (1.11,w-.55,10.07,SHELL),(2.77,w,11.64,COPPER),
                                      (3.84,w+.47,12.15,GOLD),(5.22,w+.18,12.14,IVORY),
                                      (6.31,w,11.78,SHELL)],MARBLE,"promenade")
            for i in range(5):
                u = x+.71*w*(i*.5-1.)
                baluster(g,u,6.24,face*29.48,4.07)
                if i:
                    for h,tint in ((7.31,IVORY),(10.33,GOLD)):
                        g.bar((u-.355*w,h,face*29.48),(u,h,face*29.48),.77,.76,
                              tint,MARBLE if tint==IVORY else BRASS,"handrail")
        # A pair of broad stairways faces sunrise and sunset.
        for j in range(14):
            h = 1.04+j*1.29
            z = 24.24+(13-j)*.926
            g.box(106.44,h*.5-1.,face*z,30.21-j*.28,h+2.,1.025,
                  IVORY if j%2 else SHELL,MARBLE,"tread")
            g.box(106.44,h-.146,face*(z+.485),30.19-j*.28,.32,.18,GOLD,BRASS,"nosing")
        for d in SIDES:
            def at(t,y):
                return (106.44+d*(15.54-1.88*t),1.01+16.89*t+y,face*(36.16-12.17*t))
            for j in range(5):
                x,y,z = at(.04+j*.238,-.62)
                baluster(g,x,y,z,4.47)
            for h,w,c in ((-.47,1.61,SHELL),(1.01,.63,GOLD),(3.78,.926,IVORY)):
                g.bar(at(.011,h),at(1.,h),w,w,c,MARBLE if c!=GOLD else BRASS,"stair rail")
        streamer(g,134.38,6.18,face*23.33,.974 if face>0 else .801)
        streamer(g,76.21,6.18,face*25.03,.611)
    # Splayed support struts on the underside, for the distant approach.
    for j in range(5):
        x = 64.+j*18.
        for face in SIDES:
            path = bez((103.+(x-103.)*.51,-33.84,face*8.61),
                       (104.+(x-104.)*.611,-16.,face*17.41),
                       (x,-15.34,face*14.8),(x,-1.4,face*24.73),n=11)
            g.line(path,2.37,COPPER,name="underbracing",tip=.53,n=6)
            g.line([p+Z*face*1.94 for p in path],.63,GOLD,name="underbrace bead")


def sculpt():
    g = Dawn("Dawn Gate")
    counts = {}
    def model(section):
        start = len(g.faces)
        section(g)
        key = section.__name__
        counts[key] = counts.get(key,0)+sum(len(f)-2 for f in g.faces[start:])
    for d in SIDES:
        g.place = lambda p:V((d*p[0],p[1],p[2]))
        model(precinct)
        model(pillar)
        model(fan)
        model(lyre)
    g.place = V
    model(lintel)
    for face in SIDES:
        g.place = lambda p:V((face*p[0],p[1],face*p[2]))
        model(sundisk)
    g.place = V
    print("Dawn Gate",counts,sum(counts.values()),flush=True)
    return g,counts


def review(path,counts,parts):
    import numpy as np
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size==path.stat().st_size
        doc = json.loads(src.read(n))
        n,kind = struct.unpack("<I4s",src.read(8))
        assert kind==b"BIN\0" and n+src.tell()==size
        base = src.tell()
        def array(index):
            slot = doc["accessors"][index]
            view = doc["bufferViews"][slot["bufferView"]]
            width = {"SCALAR":1,"VEC3":3}[slot["type"]]
            dtype = {5125:"<u4",5126:"<f4"}[slot["componentType"]]
            count = width*slot["count"]
            assert "byteStride" not in view and count*4==view["byteLength"]
            src.seek(base+view["byteOffset"])
            return np.fromfile(src,dtype=dtype,count=count).reshape((-1,width))
        draws = []
        lo,hi = np.full(3,np.inf),np.full(3,-np.inf)
        area = clear_y = clear_width = np.inf
        for primitive in doc["meshes"][0]["primitives"]:
            xyz = array(primitive["attributes"]["POSITION"])
            ix = array(primitive["indices"]).reshape(-1,3)
            assert np.isfinite(xyz).all() and ix.max()<len(xyz)
            lo,hi = np.minimum(lo,xyz.min(0)),np.maximum(hi,xyz.max(0))
            draws.append(len(ix))
            for j in range(0,len(ix),8192):
                p = xyz[ix[j:j+8192]]
                u,v = p[:,1]-p[:,0],p[:,2]-p[:,0]
                area = min(area,float(np.linalg.norm(np.cross(u,v),axis=1).min())*.5)
                # Conservative bound across every projected triangular face.
                # No buckles, railings or harp strings inside this aperture.
                half = np.maximum(p[:,:,0].min(1),-p[:,:,0].max(1))
                h = p[:,:,1].min(1)
                if (half<=47.).any():
                    clear_y = min(clear_y,float(h[half<=47.].min()))
                if (h<=101.).any():
                    clear_width = min(clear_width,float(half[h<=101.].min()))
    print("CHECK",sum(draws),lo,hi,area,clear_y,clear_width,flush=True)
    assert (lo>=(-155.,-37.,-37.)).all() and (hi<=(155.,215.,37.)).all()
    assert len(draws)==6 and sum(draws)==sum(counts.values())<=110000 and area>0.
    assert clear_y>101. and clear_width>47.
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),
                triangles_by_draw=draws,min=lo.tolist(),max=hi.tolist(),
                min_triangle_area=area,sections=counts,parts=parts,
                clear_half_width_m=clear_width,overhead_clearance_m=clear_y)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g,counts = sculpt()
    materials = [
        material("Undercliff limestone",.79),
        material("Hammered gold and copper",.31,.44,(.064,.023,.003)),
        material("Sea-glass enamel",.26,.12,(.003,.021,.026)),
        material("Pearl marble",.54,.033,(.023,.013,.008)),
        material("Sunlit topaz",.28,.03,(.24,.78,.71)),
        material("Saffron silk",.61,0.,(.177,.026,.002))]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/"wings.glb"
    painted_glb(obj,path)
    stats = review(path,counts,dict(g.parts))
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"whale_gate.blend"))=={"FINISHED"}
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS Dawn Gate",stats["triangles"],stats["overhead_clearance_m"],flush=True)


if __name__=="__main__":
    build()
