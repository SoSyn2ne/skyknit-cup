"""The evening carillon. Brass beehive bells in a fretted double arcade.

Use one pendulum under each local pivot. In Godot look towards -Z. Both
clappers swing in the +X/-X plane, rotating around local Z by ±.25 radians.
Run tools/world_tour_blender.ps1 -Model whale_bells.
"""
import json
from math import sin, cos, tau, pi
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, material, tone
from whale_gate import (Dawn, LIME, BRASS, ENAMEL, MARBLE, LIGHT, SILK,
                        INK, DEEP, LAPIS, SEA, TIDE, LAKE, TEAL, JADE, FOAM,
                        SAND, BLUSH, SHELL, IVORY, BARK, BRONZE, COPPER, AMBER,
                        GOLD, SUN, FLARE, STAR, OCHRE, FIRE, RED)
from tour_paint import painted_glb

ART = ROOT / 'godot/art/whale'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/whale_bells'
SIDES = (-1,1)
PIVOTS = [(-76.,70.,4.),(76.,70.,4.)]
TILT = .25
VINE, MOSS, GRASS, MIMOSA = '125f49','218858','92c642','e6cf43'
BERRY, CHERRY, ORANGE, PEACH = 'b62335','ed5031','ff9519','ffcf5d'


def clapper(g):
    g.turned(0.,0.,[(-48.8,.47,AMBER),(-47.1,1.58,GOLD),
                     (-46.,1.72,COPPER),(-45.41,1.55,BARK),
                     (-44.7,3.44,COPPER),(-43.5,4.24,AMBER),
                     (-42.1,4.58,SUN),(-40.4,4.36,GOLD),
                     (-39.,3.52,COPPER),(-38.,1.73,BARK),
                     (-37.11,1.53,BRONZE),(-36.68,1.91,GOLD),
                     (-35.,1.92,COPPER),(-34.6,1.26,BARK),
                     (-14.,.94,BRONZE),(-2.,1.31,GOLD),(-.31,1.36,COPPER)],
             20,BRASS,'forged pendulum')
    g.tube([(0.,0.,-2.29),(0.,0.,2.29)],1.71,BRONZE,BRASS,12,'pivot')
    for z in SIDES:
        g.disk((0.,0.,2.34*z),Z*z,1.52,1.52,.51,SUN,BRASS,'pin',10)


def bronze(g,x,y,z,scale,full=False):
    # Open bell wall turns back inside the lip and closes at the shoulder.
    # The winding repeats on real, fluted bronze. The clapper is independent.
    profile = [(45.,3.83,BRONZE),(43.8,6.32,SUN),(42.6,7.02,AMBER),
               (42.1,7.08,COPPER),(41.,8.31,SUN),(40.,8.84,GOLD),
               (38.,9.5,AMBER),(36.,9.63,BRONZE),(35.,9.88,GOLD),
               (33.,9.45,AMBER),(25.,9.83,GOLD),(20.,10.36,AMBER),
               (16.,11.11,COPPER),(13.,11.95,BARK),(12.,12.2,AMBER),
               (10.,12.91,GOLD),(8.8,13.28,AMBER),(7.8,13.61,BRONZE),
               (5.,15.1,AMBER),(3.5,16.93,SUN),(2.8,17.2,GOLD),
               (1.41,17.14,COPPER),(.28,16.82,BRONZE),(0.,16.01,AMBER),
               (.21,14.8,GOLD),(2.4,14.32,COPPER),(6.81,11.78,BARK),
               (18.,8.94,BRONZE),(27.,8.16,BARK),(37.,7.33,BARK),
               (39.8,5.13,COPPER),(40.,2.72,BARK)]
    if not full:
        profile = [profile[i] for i in (0,3,6,9,12,15,18,20,23,25,28,30)]
    def coord(a,h,r):
        return V((x+r*scale*sin(a),y+scale*h,z+r*scale*cos(a)))
    rows = []
    n = 45 if full else 14
    for h,r,col in profile:
        amp = .34 if h>=14. and h<35. and r>9. else .041
        rows.append([coord(a,h,r+amp*cos(a*15)) for a in (j*tau/n for j in range(n))])
    g.piece(rows,lambda j,k,p: tone(profile[j][2],.97+.12*cos(k*tau*15/n)),
            BRASS,'hollow bronze')
    if full:
        for h,r,w,c in ((35.4,9.8,.43,FLARE),(32.73,9.62,.48,GOLD),
                        (12.91,11.91,.53,SUN),(8.84,13.21,.45,GOLD),(2.62,17.1,.44,FLARE)):
            g.tube([coord(i*tau/30.,h,r) for i in range(31)],w,c,BRASS,6,'chased ring')
        for j in range(15):
            a = tau*j/15
            path = [coord(a,h,r+.37) for h,r in ((32.,9.53),(27.,9.71),
                                                  (20.,10.39),(16.,11.21),(13.,11.96))]
            g.tube(path,[.21,.47,.51,.39,.17],SUN,BRASS,5,'gadrooning')
            nrm = X*sin(a)+Z*cos(a)
            end = coord(a,10.48,12.78)
            g.disk(end,nrm,.71,.91,.53,JADE,ENAMEL,'malachite',8)
            # Droplet-shaped sea-glass insets interrupt the fluted metal.
            b = a+pi/15.
            g.disk(coord(b,23.,10.17),X*sin(b)+Z*cos(b),1.04,3.47,.43,
                   SEA,ENAMEL,'tide inlay',9)
            g.disk(coord(b,24.,10.53),X*sin(b)+Z*cos(b),.39,.89,.15,
                   FOAM,LIGHT,'tide jewel',6)
        for j in range(3):
            a = j*tau/3
            p = coord(a,43.,3.)
            g.tube([p+X*(2.62*cos(i*pi/11.))+Y*(6.32*sin(i*pi/11.))
                    for i in range(12)],1.11,COPPER,BRASS,7,'canons')
        g.box(x,y+50.4,z,37.62,4.6,4.81,DEEP,ENAMEL,'yoke')
        for side in SIDES:
            g.box(x+side*8.44,y+50.4,z,1.3,4.94,5.18,GOLD,BRASS,'yoke band')
            g.tube([(x+side*8.44,y+52.63,z),(x+side*8.44,101.,z)],
                   .91,BRONZE,BRASS,8,'mounting rod')
        # A gilded pivot extends under the crown, into the hollow.
        g.tube([(x,y+34.,z),(x,y+41.,z)],2.08,COPPER,BRASS,12,'clapper loop')
    else:
        g.tube([(x,y+43.*scale,z),(x,y+59.*scale,z)],1.76*scale,GOLD,BRASS,6,'canons')
        g.tube([(x,y+30.*scale,z),(x,y-8.*scale,z)],1.31*scale,COPPER,BRASS,6,'hammer')
        g.disk((x,y-7.5*scale,z),Y,4.19*scale,4.19*scale,3.84*scale,
               GOLD,BRASS,'small striker',8)


def keel(g,side):
    x = 76.*side
    # Freestanding consoles reach into the sky from a single set of
    # foundations. Both the lower cone and its blades taper into a pendant.
    g.octagonal(x,0.,[(-39.7,1.4,1.4,GOLD),(-35.,5.13,5.,BRONZE),
        (-31.,6.31,6.11,SUN),(-28.,6.6,6.4,TEAL),(-22.,9.2,8.36,TIDE),
        (-17.,10.6,10.9,SEA),(-11.,14.4,13.3,JADE),(-4.,19.,16.4,IVORY),
        (4.,20.,17.,SHELL),(6.,23.41,19.4,BLUSH),(8.,23.88,20.11,SAND),
        (9.,24.1,20.17,IVORY),(11.,24.2,20.79,LAKE),
        (12.,25.,21.88,GOLD),(13.,25.34,22.4,IVORY)],MARBLE,'carillon plinth')
    for j in range(12):
        a = j*tau/12.
        n = X*cos(a)+Z*sin(a)
        path = [V((x,y,0.))+n*r for y,r in
                ((-32.,5.7),(-20.,10.5),(-10.,16.7),(-3.,19.),(6.,22.),(10.,23.55))]
        g.tube(path,[.32,.69,1.22,1.37,1.6,1.02],GOLD,BRASS,6,'keel edging')
    # A fan of grooved pointed buttresses, the largest in the centre.
    for f in SIDES:
        for k in range(-3,4):
            root = V((x+1.91*k,-29.+abs(k)*3.21,6.11*f))
            end = V((x+6.62*k,8.91,f*(21.-abs(k)*1.03)))
            rows = []
            for t,w in ((0.,.47),(.21,1.38),(.52,1.94),(.9,3.84),(1.,2.76)):
                c = root.lerp(end,t)+Z*(f*.77*sin(pi*t))
                rows.append([c+X*(u*w)+Z*(f*d*w) for u,d in
                             ((-1.,-.39),(-.33,.21),(0.,.61),(.36,.23),(1.,-.39),(0.,-1.3))])
            g.piece(rows,lambda j,i,p: (BLUSH,IVORY,FLARE,IVORY,SAND,BLUSH)[i],
                    MARBLE,'organ support')
            g.line([row[2] for row in reversed(rows)],.66,GOLD,name='rib tip')
        for k in range(-5,6):
            g.disk((x+k*4.19,10.58,f*(20.91-max(0.,abs(k)-3.)*1.51)),
                   Z*f,1.14,1.23,.71,SUN if k%2 else TEAL,BRASS if k%2 else ENAMEL,
                   'balcony stud',8)
        for y,w,depth,col in ((14.,48.,1.4,IVORY),(17.8,48.,1.,TEAL),(18.41,48.,.6,GOLD)):
            g.box(x,y,21.*f,w,depth,1.17,col,BRASS if col==GOLD else MARBLE)
        for k in range(-12,13):
            u = x+k*1.94
            g.turned(u,21.*f,[(14.,.63,BLUSH),(14.8,.57,IVORY),(15.71,.27,IVORY),
                              (16.91,.57,IVORY),(17.6,.65,SAND)],
                     6,MARBLE,'gallery spindle')
    for h,r,c in ((-27.,8.,GOLD),(-25.5,9.,AMBER),(-23.,9.4,TEAL)):
        g.tube([(x,h,0.),(x,h+1.08,0.)],r,c,BRASS,16,'pendant edge')


def side_frame(g,side):
    x = side*76.
    for edge in (-1,1):
        # Interleaved convex flutes are set into an ivory stone frame.
        r = side*(76.+edge*21.28)
        g.octagonal(r,0.,[(13.,4.54,18.9,SAND),(15.,4.81,19.31,IVORY),
            (18.,4.77,18.78,JADE),(19.,4.01,17.73,SHELL),
            (24.,3.89,16.33,SEA),(31.,2.94,13.31,TIDE),
            (48.,2.47,10.7,TEAL),(68.,2.19,10.47,TIDE),
            (79.,2.77,12.62,LAKE),(86.,3.65,17.36,IVORY),
            (87.,4.58,18.,GOLD),(89.,4.93,18.52,IVORY),
            (93.,4.89,18.1,TEAL),(96.,4.,16.2,SHELL),
            (99.,3.91,16.46,IVORY)],ENAMEL,'flared pier')
        for f in SIDES:
            line = [V((r,y,f*d)) for y,d in
                    ((16.,18.),(22.,16.37),(29.,14.64),(44.,12.6),
                     (61.,10.87),(74.,11.97),(83.,16.08),(89.,18.4))]
            for s in SIDES:
                edge_path = [p+X*s*w for p,w in
                             zip(line,(3.74,3.01,2.81,1.92,1.62,1.83,2.67,3.84))]
                g.tube(edge_path,[.82,1.31,1.27,.89,.83,1.11,1.14,.89],
                       IVORY,MARBLE,8,'ivory fluting')
                g.tube([p+Z*.91*f for p in edge_path],.37,GOLD,BRASS,5,'tendon')
            g.tube([p+Z*.37*f for p in line],.67,JADE,ENAMEL,6,'flute inlay')
            for y,d in ((20.,18.52),(29.,15.07),(72.,12.3),(85.,17.72)):
                g.disk((r,y,d*f),Z*f,1.61,2.81,1.21,GOLD,BRASS,'flute key',8)
                g.disk((r,y,(d+1.14)*f),Z*f,.79,1.27,.77,JADE,ENAMEL,'flute gem',7)
        for y,w,d in ((24.,4.08,17.),(78.,3.43,14.),(92.,4.92,18.56)):
            g.octagonal(r,0.,[(y-1.,w,d,BRONZE),(y-.16,w+.57,d+.32,GOLD),
                                (y+.77,w+.27,d,FLARE)],BRASS,'band')
    # The crown is a pierced shell above the main yoke.
    g.box(x,99.,0.,51.94,9.58,33.6,IVORY,MARBLE,'sounding box')
    g.box(x,94.02,0.,51.77,1.21,34.31,AMBER,BRASS,'sounding box rim')
    g.box(x,104.,0.,52.27,1.48,35.71,SHELL,MARBLE,'sounding board')
    g.box(x,105.,0.,52.38,.75,36.01,GOLD,BRASS,'sounding board rim')
    for f in SIDES:
        g.box(x,98.84,f*16.93,47.8,6.44,.77,TIDE,ENAMEL)
        for j in range(-4,5):
            g.disk((x+5.2*j,98.9,f*17.46),Z*f,1.61,2.33,.53,
                   SUN if j%2 else IVORY,MARBLE,'raised button',8)
        for s in SIDES:
            g.line(bez((x+s*21.,76.,f*13.),(x+s*21.,94.,f*18.),
                       (x+s*12.,94.,f*17.),(x+s*2.,95.,f*17.),11),
                   1.21,GOLD,name='shoulder crest',tip=.56)
    # Behind each open belfry, a bright, curved fan of strings.
    for j in range(-8,9):
        z = -15.-3.02*cos(j*pi/16.)
        a = (x+j*1.32,13.,z)
        b = (x+j*2.42,95.13,-16.21)
        g.tube([a,b],.16 if j%2 else .22,SUN,BRASS,5,'resonant string')
        g.disk(b,-Y,.61,.68,.73,GOLD,BRASS,'pin',7)


def arcades(g):
    # The deeper arch is the higher one. The sight line from the last
    # climb passes through their paired moulded, ribbed soffits.
    for f in SIDES:
        z = f*11.17
        def arch(x):
            return (127.-32.*(x/72.)**2 if f==1 else 139.-40.*(x/72.)**2)
        ribs = []
        for j in range(49):
            x = -72.+3.*j
            y = arch(x)
            ribs.append([(x,y+h,z+f*d) for h,d in
                         ((0.,-3.38),(0.,3.41),(1.04,4.2),(2.15,4.1),
                          (2.81,4.9),(8.42,4.78),(9.44,5.13),(10.36,4.8),
                          (10.58,-4.21),(9.81,-4.79),(2.,-4.23))])
        palette = (SAND,SHELL,IVORY,GOLD,IVORY,IVORY,BLUSH,STAR,IVORY,SHELL,SAND)
        g.piece(ribs,lambda j,k,p: tone(palette[k],.92+.079*cos(j*pi/3)),
                MARBLE,'vaulted arcade')
        for k in (2,6,9):
            g.tube([r[k] for r in ribs],.61,GOLD,BRASS,6,'beading')
        g.tube([(x,arch(x)+5.44,z+f*4.81) for x in range(-72,73,3)],
               1.24,TEAL,ENAMEL,7,'enamel ribbon')
        for j in range(-11,12):
            x = j*6.
            h = arch(x)
            g.disk((x,h+5.41,z+f*6.),Z*f,1.32,1.42,.69,
                   SUN if j%3 else JADE,BRASS if j%3 else LIGHT,'boss',7)
            if j%2==0:
                g.box(x,h+5.26,z,.74,11.03,10.14,AMBER,BRASS,'shoulder band')
        for s in SIDES:
            g.bar((s*62.,103.,z),(s*71.,115.,z),3.17,2.24,TEAL,ENAMEL)
            g.line(bez((s*52.,121.,z),(s*63.,135.,z),
                       (s*72.,121.,z),(s*85.,130.,z),15),
                   2.54,GOLD,name='antiphon scroll',tip=.25)
    for x in range(-66,67,11):
        a,b = 127.-32.*(x/72.)**2,139.-40.*(x/72.)**2
        g.bar((x,a+4.41,12.),(x,b+4.41,-12.),1.08,2.81,TEAL,ENAMEL)
        g.bar((x,a+3.21,12.),(x,b+3.21,-12.),1.23,.72,GOLD,BRASS)
    # The graduated chimes form a tune visually, smallest at the sides.
    for side in SIDES:
        for j in range(3):
            x = side*(7.+11.41*j)
            y = 127.-32.*(x/72.)**2
            s = (.301,.242,.183)[j]
            bronze(g,x,y-56.*s,10.51,s)
            g.disk((x,y,10.51),-Y,1.9,1.9,1.16,GOLD,BRASS,'hanger',8)


def trumpet(g,side,j):
    # Curved horns flare towards different parts of the sky. The inner
    # surface folds back from the rolled lip into the throat of each horn.
    base = V((94.88*side,34.+j*3.87,-11.4+j*11.7))
    lip = V(((120.-j*9.)*side,96.+j*17.2,11.14+j*1.4))
    a = base+V(((30.1-j*4.)*side,9.,-1.31))
    b = lip+V(((-9.71+j*2.8)*side,-23.,-22.11))
    path = bez(base,a,b,lip,18)
    frames = []
    for i,p in enumerate(path):
        d = (path[min(18,i+1)]-path[max(0,i-1)]).normalized()
        up = d.cross(X).normalized()
        transverse = d.cross(up)
        frames.append((p,d,up,transverse))

    def pts(i,r,offset=0.):
        p,d,u,w = frames[i]
        return [p+offset*d+r*(u*cos(k*tau/16)+w*sin(k*tau/16)) for k in range(16)]
    r = [(1.52+.39*j)+.68*sin(k*.49)**2+7.18*(k/18.)**6 for k in range(19)]
    rows = [pts(i,v) for i,v in enumerate(r)]
    rows += [pts(18,r[-1]+.34,.66),pts(18,r[-1]-.31,1.24)]
    rows += [pts(i,r[i]-.82) for i in range(18,11,-1)]
    c = (SEA,TEAL,IVORY)[j]
    g.piece(rows,lambda i,k,p: tone((c if i<17 else GOLD if i<22 else
                                    AMBER if i<25 else BARK), .9+.12*cos(k*2.37)),
            ENAMEL if j!=2 else MARBLE,'wind trumpet',True)
    for k in (0,4,8,12):
        g.tube([row[k] for row in rows[:19]],.39,GOLD,BRASS,5,'trumpet binding')
    for i in (11,18):
        rim = rows[i]
        g.tube(rim+[rim[0]],.44 if i<17 else .78,GOLD,BRASS,6,'trumpet lip')
    # Rim droplets distinguish the three horns when seen edge-on.
    for k in (0,4,8,12):
        g.disk(rows[19][k],frames[-1][1],.61,.61,.63,SUN,BRASS,'mouth stud',6)


def streamer(g,side,y,z,span,color,dip):
    # Sewn double-sided scarf, billowing outwards from a laurel knot.
    def at(t,u):
        x = side*(76.+t*span-1.91*t*u)
        h = y-dip*t+6.01*sin(t*1.68*pi)*t-3.33*sin(2*pi*t)
        d = z+5.53*t*sin(t*2.9*pi+u*.41)+1.92*sin(t*8.)*u
        return V((x,h+u*(2.+2.19*t),d))
    for a,b,shade,mat in ((-1.,-.86,SUN,BRASS),(-.86,.86,color,SILK),(.86,1.,PEACH,SILK)):
        rows = []
        for j in range(19):
            face = [at(j/18.,a+(b-a)*k/3.) for k in range(4)]
            rows.append(face+[p-Z*.22 for p in reversed(face)])
        g.piece(rows,lambda i,k,p: tone(shade,(.81+.16*cos(i*.72))*(1. if k<4 else .73)),
                mat,'flying silk',True)
    g.tube([at(j/18.,0.) for j in range(19)],.19,SUN,BRASS,5,'ribbon spine')
    for u in (-.91,.91):
        p = at(1.,u)
        g.tube([p,p+V((1.4*side,-.6,0.)),p+V((2.3*side,-3.22,-1.3))],
               [.18,.41,.17],SUN,BRASS,6,'gold fringe')


def wreath(g,center,amount,side):
    p = V(center)
    def at(x,y,z):
        return p+V((x*side,y,z))*amount
    for h,w,col,m in ((.1,9.4,SEA,ENAMEL),(1.42,8.31,SUN,BRASS),
                      (2.44,7.71,TIDE,ENAMEL),(3.26,4.41,FOAM,LIGHT)):
        g.disk(at(0.,0.,h),Z,w*amount,w*amount,1.62*amount,col,m,'wing medallion',16)
    for s in SIDES:
        # One large outstretched quill and four tucked under it.
        for j in range(5):
            a = at(5.*s,1.-j*1.25,.21)
            b = at(s*(31.-j*3.24),14.-j*4.58,.81)
            g.leaf(a,b,(3.31-j*.17)*amount,1.91*amount,IVORY if j%2 else SHELL,
                   MARBLE,'victory wing',s*amount*2.8)
            g.leaf(a+Z*amount*1.53,b+Z*.51*amount,.34*amount,.52*amount,GOLD,BRASS,
                   'quill vein',s*amount*2.42)
        laurel = [at(12.51*s*sin(i*2.73/12.),-12.28*cos(i*2.73/12.),4.13) for i in range(13)]
        g.tube(laurel,.58*amount,GOLD,BRASS,6,'laurel stem')
        for i in range(2,12):
            d = (laurel[i]-laurel[i-1]).normalized()
            a = laurel[i]
            n = d.cross(Z)
            for k in SIDES:
                g.leaf(a,a+d*3.48*amount+n*(2.42*amount*k),1.11*amount,.53*amount,
                       GRASS if i%2 else MIMOSA,ENAMEL,'laurel',-.34*amount*k)
        for i in (4,8):
            g.disk(laurel[i]+Z*.49*amount,Z,.81*amount,.71*amount,.56*amount,
                   PEACH,BRASS,'laurel berry',6)
    g.leaf(at(-1.67,5.17,3.2),at(0.,16.37,3.91),1.62*amount,.74*amount,SUN,BRASS,'plume')


def ivy(g,side):
    for k in (0,1,2):
        x = side*(61.+14.71*k)
        top = V((x,106.,17.5))
        line = bez(top,top+V((4.*side,-1.,5.71)),top+V((-.47*side,-7.4,1.1)),
                   top+V((side*1.11,-12.41,2.74)),9)
        g.tube(line,.27,VINE,ENAMEL,5,'trailing ivy')
        for j in range(8):
            p = line[j]
            s = 1. if j%2 else -1.
            g.leaf(p,p+V((s*3.41,-2.42,1.76)),1.34,.71,GRASS if j%3 else MOSS,
                   ENAMEL,'vine leaf',s*.54)


def tower(g):
    for side in SIDES:
        keel(g,side)
        side_frame(g,side)
        bronze(g,76.*side,36.,4.,1.,True)
        for j in range(3):
            trumpet(g,side,j)
        streamer(g,side,103.7,18.71,48.52,RED,28.)
        streamer(g,side,101.2,19.94,42.2,ORANGE,36.)
        wreath(g,(side*76.,103.21,19.),.72,side)
        ivy(g,side)
    arcades(g)
    wreath(g,(0.,136.38,17.46),1.13,1)


def clearance(g):
    half_width,headroom = 132.,158.
    for face in g.faces:
        x,_,y = zip(*(g.vertices[i] for i in face))
        if min(y)<105. and max(y)>11.:
            half_width = min(half_width,max(min(x),-max(x)))
        if max(x)>-49. and min(x)<49. and max(y)>11.:
            headroom = min(headroom,min(y))
        if half_width<49. or headroom<105.:
            raise ValueError(f'Obstruction {half_width}, {headroom} at {[g.vertices[i] for i in face]}')
    return half_width,headroom


def export(name,make,mats):
    g = Dawn(name.title())
    make(g)
    used = sorted({a for a,_ in g.materials})
    g.materials = [(used.index(a),smooth) for a,smooth in g.materials]
    count = sum(len(face)-2 for face in g.faces)
    if name=='bells':
        half_width,headroom = clearance(g)
        print('Carillon',count,half_width,headroom,flush=True)
    else:
        # Conservative envelope for every intermediate clapper rotation.
        dx = max(abs(x)+abs(y)*sin(TILT) for x,z,y in g.vertices)
        half_width = 76.-dx
        headroom = None
        assert half_width>49.
    obj = g.finish([mats[i] for i in used],release_geometry=True)
    g.pigment.clear()
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(length))
    draws = doc['meshes'][0]['primitives']
    acc = doc['accessors']
    assert len(draws)==len(used)
    assert sum(acc[d['indices']]['count'] for d in draws)==count*3
    pts = [acc[d['attributes']['POSITION']] for d in draws]
    lo = [min(p['min'][i] for p in pts) for i in range(3)]
    hi = [max(p['max'][i] for p in pts) for i in range(3)]
    if name=='bells':
        assert max(-lo[0],hi[0])<=132. and max(-lo[2],hi[2])<=33.,(lo,hi)
        assert lo[1]>=-41. and hi[1]<=158.,(lo,hi)
    else:
        assert lo[1]>=-49. and hi[1]<=2. and max(-lo[0],hi[0])<4.65,(lo,hi)
    summary = dict(file=path.name,bytes=size,min=lo,max=hi,min_half_width=half_width,
                   min_height=headroom,draws=len(draws),triangles=count,parts=dict(g.parts))
    print('PASS',name,count,lo,hi,'opening',half_width,headroom,flush=True)
    return obj,summary


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    materials = [material('Alabaster',.81),material('Bell metal',.32,.43,(.082,.026,.005)),
                 material('Lapis and enamel',.28,.11,(.002,.021,.026)),
                 material('Pearl marble',.49,.045,(.031,.017,.009)),
                 material('Catseye gems',.28,.05,(.32,.71,.64)),
                 material('Flying saffron',.57,.054,(.2,.029,.003))]
    frame,a = export('bells',tower,materials)
    left,b = export('pendulum',clapper,materials)
    total = a['triangles']+2*b['triangles']
    assert total<=90000,total
    right = left.copy()
    bpy.context.collection.objects.link(right)
    for i,hammer in enumerate((left,right)):
        x,y,z = PIVOTS[i]
        hammer.location = (x,-z,y)
        hammer.rotation_euler.y = (-1 if i==0 else 1)*TILT
        hammer['pivot_y_up'] = PIVOTS[i]
    frame.select_set(True)
    bpy.context.view_layer.objects.active = frame
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_bells.blend'))=={'FINISHED'}
    report = dict(bells=a,pendulum=b,pivots=PIVOTS,axis='Z',angle_limit=TILT,
                  assembled_triangles=total)
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS carillon',total,'triangles',flush=True)


if __name__ == '__main__':
    main()
