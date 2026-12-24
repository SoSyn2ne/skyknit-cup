"""Original Lava Kingdom architecture. Run with Blender 4.5 -b -t 1 -P this_file.py.

Model coordinates are (width, height, depth), in metres, facing Godot +Z.
Each GLB is one static mesh, with flat facets and vertex-painted stonework.
"""
from math import cos, sin, pi, tau, hypot
from pathlib import Path

import bpy

OUT = Path(__file__).resolve().parents[2] / 'godot/art/cinder'
INK, NIGHT, SHALE = '181721', '292438', '423F56'
SLATE, CUT, ASH = '555168', '82798A', '66637D'
CLARET, RED, SCARLET = '481E34', '922436', 'CE4133'
BRASS, COPPER, GOLD, EDGE = '885338', 'BA6334', 'E49A44', 'FFCA68'
PANE, FIRE = 'FFCA56', 'FF803C'
POINTS, FACES, TINTS = [], [], []


def facet(indices, color):
    FACES.append(indices)
    TINTS.append(color)


class Frame:
    """Local x points along the wall and local z points outward."""
    def __init__(self, x=0, y=0, z=0, yaw=0, scale=1, rise=1):
        self.x, self.y, self.z, self.yaw = x, y, z, yaw
        self.scale, self.rise = scale, rise
        self.c, self.s = cos(yaw)*scale, sin(yaw)*scale

    def at(self, u, v, w):
        return self.x + u*self.c+w*self.s, self.y + self.rise*v, self.z + w*self.c-u*self.s

    def child(self, x=0, y=0, z=0, yaw=0, scale=1, rise=None):
        return Frame(*self.at(x, y, z), self.yaw+yaw, self.scale*scale,
                     self.rise*(rise if rise is not None else scale))

    def vertex(self, u, v, w):
        x, y, z = self.at(u, v, w)
        POINTS.append((x, -z, y))
        return len(POINTS)-1

    def connect(self, lower, upper, color):
        for i in range(len(lower)):
            shade = color[i % len(color)] if isinstance(color, tuple) else color
            facet([lower[i-1], lower[i], upper[i], upper[i-1]], shade)

    def tower(self, sides, foot, levels, yaw=0):
        # Profile values are floor height, outer radius and material below the ledge.
        angles = [yaw + (i-.5)*tau/sides for i in range(sides)]
        def ring(y, r):
            return [self.vertex(r*sin(a), y, r*cos(a)) for a in angles]
        bottom = ring(*foot)
        facet(bottom[::-1], INK)
        for height, radius, color in levels:
            top = ring(height, radius)
            self.connect(bottom, top, color)
            bottom = top
        facet(bottom, color[0] if isinstance(color, tuple) else color)

    def panel(self, outline, back, front, color, rim=None, inset=.075):
        # Bevel the cap toward its centroid. Keep thinner decorative fins flat.
        area = sum(outline[i-1][0]*p[1] - outline[i-1][1]*p[0] for i,p in enumerate(outline))
        if area < 0:
            outline = outline[::-1]
        base = [self.vertex(x, y, back) for x,y in outline]
        facet(base[::-1], INK)
        face = [self.vertex(x,y,front) for x,y in outline]
        self.connect(base, face, BRASS if color in (COPPER, GOLD, EDGE) else NIGHT)
        if rim:
            u, v = (sum(axis)/len(outline) for axis in zip(*outline))
            inner = [self.vertex(x+(u-x)*inset, y+(v-y)*inset,
                                 front+min((front-back)*.33, .18)) for x,y in outline]
            self.connect(face, inner, rim)
            face = inner
        facet(face, color)

    def stripe(self, a, b, w, z, color, thick=.15):
        dx, dy = b[0]-a[0], b[1]-a[1]
        s = w*.5/hypot(dx, dy)
        u, v = -dy*s, dx*s
        self.panel([(x+u,y+v) for x,y in (a,b)] + [(x-u,y-v) for x,y in (b,a)],
                   z-thick, z, color)

    def diamond(self, x, y, w, h, back, front, color, rim=None):
        self.panel([(x-w,y),(x,y+h),(x+w,y),(x,y-h)], back, front, color, rim, .2)


def lancet(f, x, y, w, h, z, light=PANE, trim=False):
    """Glazed pointed opening, including the shadow reveal and high tracery."""
    def arch(width, bottom, top):
        return [(x-width,bottom),(x+width,bottom),(x+width,top-width*1.5),
                (x,top),(x-width,top-width*1.5)]
    if trim:
        f.panel(arch(w+.22,y-.21,y+h+.43),z-.15,z+.08,COPPER)
    f.panel(arch(w+.09,y-.12,y+h+.23),z-.07,z+.16,INK)
    f.panel(arch(w,y,y+h),z+.11,z+.21,light)
    if trim:
        f.stripe((x,y-.08),(x,y+h-w*1.06),.105,z+.26,NIGHT)
        f.stripe((x-w-.07,y+h*.7),(x+w+.07,y+h*.7),.17,z+.28,NIGHT)
        f.diamond(x,y+h*.70,w*.32,w*.51,z+.21,z+.32,GOLD)


def flag(f, height, length, width):
    # Split tips and alternating folds in the local wind. Seen from both directions.
    pole = f.child(y=height)
    pole.tower(5, (-1,.13), [(width+.5,.11,BRASS),(width+.85,.24,GOLD),(width+1.6,.02,EDGE)])
    for i in range(6):
        t = i/6
        u = (i+1)/6
        def fold(k, s):
            x = length*k - (1-abs(2*s-1))*width*.78*k**4
            y = width*(.15 + .85*s + k*.37 - .19*sin(k*5))
            return pole.vertex(x,y,.14*length*sin(k*6.15)+.25*s*k)
        for a,b,c in [(0,.16,GOLD),(.16,.5,SCARLET if i%3==0 else RED),(.5,.87,RED),(.87,1,GOLD)]:
            a0, a1 = fold(t,a), fold(t,b)
            b0, b1 = fold(u,a), fold(u,b)
            facet([a0,b0,b1,a1],c)
            facet([fold(u,a),fold(t,a),fold(t,b),fold(u,b)],c)


def spire(f, detail=True):
    # Bell-shaped plinth, black reveal below the gallery, bronze crown.
    r = 8.6*cos(pi/8)
    f.tower(8, (-12,11.2), [
        (1.5,11.2,(SHALE,NIGHT)), (2.4,10.7,ASH), (3,10.7,BRASS),
        (9,9.65,(NIGHT,SHALE)), (16,8.6,(SHALE,NIGHT,SLATE)), (17,8.64,CUT),
        (17.6,8.84,BRASS), (17.87,8.9,GOLD), (18.3,8.6,SHALE),
        (35.9,8.6,(SHALE,SLATE)), (36.4,8.94,NIGHT), (37,9.3,BRASS),
        (37.4,9.38,GOLD), (38.55,9.7,SHALE), (39.1,10.15,SLATE),
        (40.2,10.15,INK), (40.6,10.28,COPPER), (40.9,10.36,EDGE),
        (41.55,10.4,SHALE), (42,10.0,CUT), (42.2,8.8,INK)])
    f.tower(8, (41,7.25), [
        (45,7.1,(NIGHT,SHALE)), (45.56,7.62,COPPER), (46.22,7.4,SLATE),
        (49.4,5.01,(NIGHT,CLARET)), (56.1,3.45,(SHALE,CLARET,NIGHT)),
        (56.6,3.62,BRASS), (57.12,3.51,GOLD), (62.3,.56,(CLARET,NIGHT)),
        (63.26,.12,GOLD)])
    for i in range(8):
        wall = f.child(yaw=i*tau/8)
        if detail:
            wall.panel([(-2.8,20),(-2.8,31),(0,35.35),(2.8,31),(2.8,20)],
                       r-.23,r+.04,NIGHT,CUT)
            edge = r+.19
            for side in (-1,1):
                lancet(wall, side*1.57,21.05,.39,8.51,edge,FIRE)
                wall.stripe((1.86*side,32.15),(0,35.5),.14,edge+.19,COPPER)
            lancet(wall,0,20.65,.74,12.48,edge,PANE,True)
            wall.diamond(0,34.43,.48,.95,r+.25,r+.55,GOLD)
            wall.stripe((-2.8,19.7),(2.8,19.7),.36,r+.62,SLATE,.84)
            # Long, shield-like slips separate the stone channels of the lower storey.
            wall.panel([(-1.86,16.73),(1.86,16.73),(1.61,10),(0,5.45),(-1.61,10)],
                       r-.2,9.69,CLARET,BRASS)
            wall.diamond(0,12.5,.85,2.9,9.7,9.93,COPPER)
            wall.diamond(0,12.5,.43,1.8,9.91,10,FIRE)
        else:
            lancet(wall,0,21.1,1.06,12.2,r,PANE)
            wall.diamond(0,12.5,.74,2.62,8.17,9.4,COPPER)
        # A staggered circlet of lancet pinnacles, centred on the *corners*.
        corner = f.child(yaw=(i+.5)*tau/8)
        rib = corner.child(z=8.48)
        rib.tower(5, (-9,2.21), [
            (2.8,2.14,NIGHT), (4.25,2.29,ASH), (5.1,2.26,BRASS),
            (17.75,1.41,(SHALE,SLATE,NIGHT)), (18.45,1.38,COPPER),
            (34.65,1.01,(SLATE,SHALE)), (36.34,1.51,ASH),
            (40.1,1.64,NIGHT), (41.2,1.84,BRASS), (42,1.79,GOLD),
            (46.5,1.56,(SHALE,SLATE)),(47,1.72,BRASS),
            (47.46,1.8,GOLD), (51.85+(i%2)*4.7,.12,(NIGHT,CLARET)),
            (53.3+(i%2)*4.7,.035,GOLD)])
        # Low raking buttresses grounded outside the foundation.
        side = corner.child(z=9.17,yaw=-pi/2)
        side.panel([(-.21,-8),(4.05,-8),(3.95,4.6),(3.55,5.2),(3.55,7),
                    (2.38,9.9),(.18,21.3),(-.21,21.3)], -1.14,1.14,SLATE,ASH,.042)
        if detail:
            rib.diamond(0,29,.49,4.25,.79,1.31,GOLD)
            rib.diamond(0,29,.29,3.13,1.24,1.36,NIGHT)
            rib.diamond(0,44.33,.58,1.58,1.24,1.65,FIRE)
            wall.diamond(0,40.13,1.07,.77,9.18,9.71,BRASS,EDGE)
            wall.diamond(0,40.13,.62,.44,9.68,9.99,FIRE)
        # Open crown and stepped merlons above each viewing aperture.
        if not detail and i%2:
            continue
        wall.panel([(-1.87,41.3),(1.87,41.3),(1.57,43.8),(0,45.1),(-1.57,43.8)],
                   8.53,9.48,SHALE,SLATE)
        wall.diamond(0,43.15,.52,1,9.48,9.74,COPPER)
    flag(f,61.83,8.74,3.24)

def house(f, height, span=2.85, chapel=False):
    h, w = height, span
    base = [(-w,-8),(w,-8),(w,h),(0,h+3.4),(-w,h)]
    f.panel(base,-3.7,3.7,(SHALE,NIGHT,SLATE)[int(h)%3],ASH,.038)
    for sign in (-1,1):
        front = f.child(yaw=pi if sign<0 else 0)
        # Slate roof plane, a copper eave and a shorter ridge flared at the gable.
        front.panel([(-w-.64,h-.3),(-w-.58,h+.3),(0,h+4.5),(.18,h+3.61)],
                    -4.34,4.34,CLARET)
        front.stripe((-w-.74,h+.12),(0,h+4.54),.3,4.48,COPPER,.29)
        front.stripe((w+.74,h+.12),(0,h+4.54),.3,4.48,COPPER,.29)
        front.diamond(0,h+1.7,.51,1.04,3.68,3.98,GOLD)
        # Three paired bays on the flanks, each under a pitched hood.
        side = front.child(yaw=pi/2)
        side.stripe((-4.32,h-.32),(4.32,h-.32),.32,w+.58,BRASS,1.02)
        for x in (-2.48,0,2.48):
            lancet(side,x,h-4.1,.44,2.84,w,FIRE if x else PANE)
        if chapel:
            lancet(front,0,h-7.6,.77,6.94,3.78,PANE,True)
            for s in (-1,1):
                lancet(front,s*1.77,h-6,.39,4.06,3.76,FIRE)
        else:
            for s in (-1,1):
                lancet(front,s*.96,h-4.17,.45,3.35,3.7)
        if h>8:
            deck = h-(8.58 if chapel else 5)
            front.stripe((-w,deck),(w,deck),.41,4.08,BRASS,.52)
            front.panel([(-1.05,0),(1.05,0),(1.05,3.22),(0,4.53),(-1.05,3.22)],
                        3.69,4.13,INK,COPPER)
        chimney = front.child(x=-1.76,z=2.27)
        chimney.tower(4,(h+1.2,.65),[(h+4.24,.55,SHALE),(h+4.6,.74,BRASS),
                                    (h+4.95,.68,SLATE)],pi/4)


def ward(f):
    # A small terraced neighbourhood and its fire-watch belfry.
    f.tower(9,(-12,13.77),[(1.6,13.6,SHALE),(2.24,13.38,ASH),(2.63,13.5,BRASS),
                           (3,13.29,SLATE)])
    f.tower(8,(2.6,9.46),[(5.5,9.4,(NIGHT,SHALE)),(6.12,9.53,COPPER),(6.42,9.46,SHALE)])
    for x,z,yaw,h,s in [(-5,6,.24,10,.91),(3.2,6,-.15,12,.96),(8.46,1,1.4,9,.71),
                         (-7.45,-1,-1.55,13,.89),(-4.5,-7,pi+.51,12,.75),(4,-6,2.64,16,.88)]:
        house(f.child(x,2.77,z,yaw,s),h)
    watch = f.child(.55,4,-.2,.4)
    watch.tower(8, (-.4,3.93),[(11.28,3.59,(SLATE,SHALE)),(11.76,4,BRASS),
                (12.02,4.03,GOLD),(12.56,3.43,ASH),(16.02,3.43,(NIGHT,CLARET)),
                (16.48,3.97,COPPER),(16.9,4.06,GOLD),(17.37,4.05,SLATE),
                (19.4,2.01,(CLARET,SHALE)),(24.3,.23,(CLARET,NIGHT)),(25.7,.04,GOLD)])
    for i in range(8):
        side = watch.child(yaw=i*tau/8)
        lancet(side,0,12.67,.55,3.12,3.15)
        side.diamond(0,9.49,.61,1.37,3.21,3.5,GOLD)
    for a in (-.03,.99,2.05,3.06,4.11,5.18):
        side = f.child(yaw=a)
        side.panel([(-1.27,2.73),(1.27,2.73),(.97,4.49),(-.97,4.49)],11.94,13.21,SHALE,ASH)


def keep(f):
    # An old round donjon half-buried in newer works. The three side towers differ
    # in height and angle; deep buttress arches bridge the roofs between them.
    f.tower(12,(-14,28.05),[(1,27.31,(NIGHT,SHALE)),(3,26.2,SLATE),
             (3.55,26.17,COPPER),(4.08,26.48,GOLD),(5.3,26.5,ASH),
             (15.76,24.7,(SHALE,NIGHT)), (16.36,25.61,BRASS),
             (16.89,25.9,EDGE),(17.92,25.73,SLATE),(18.5,24.6,ASH)])
    spire(f.child(-.42,10.3,-2.73,-.16,1.04,1.24))
    for i,(angle,scale,rise) in enumerate([(.76,.69,.8),(2.91,.72,.95),(-1.24,.8,.72)]):
        side = f.child(yaw=angle)
        spire(side.child(z=18.15,y=7.6,yaw=.25*i,scale=scale,rise=rise),False)
        knee = side.child(yaw=-pi/2)
        knee.panel([(7,46),(9,45),(13,37),(18,34.1),(18,30.6),(13,32.25),
                    (9,39),(7,39)],-1.36,1.36,SHALE,ASH,.05)
        knee.stripe((10,41.9),(14,36.21),.38,1.62,COPPER,.37)
    for a,h in [(-.2,21),(1.57,15),(2.1,22),(-2.13,18),(-2.62,13)]:
        radial = f.child(yaw=a)
        house(radial.child(0,16,17.75,scale=1.38,rise=1.08),h,3.51,True)
    for i in range(12):
        wall = f.child(yaw=tau*i/12)
        # Suspended banners break up the transition between these ring walls.
        wall.panel([(-2.38,15.95),(2.38,15.95),(2.16,8.37),(0,4.43),(-2.16,8.37)],
                   23.68,25.31,RED,SCARLET)
        wall.diamond(0,11.5,1.44,3.71,25.32,25.68,GOLD)
        wall.diamond(0,11.5,.75,2.18,25.64,25.77,CLARET)
        for s in (-1,1):
            lancet(wall,s*4.04,7.7,.55,6.35,25.14,FIRE)


def escutcheon(f):
    # A split-winged salamander eye over the passage. Bronze filigree catches the
    # sunset; the tiny glowing slit reads long before the feathers do.
    f.panel([(-6,72.5),(-3.16,78),(0,82.6),(3.16,78),(6,72.5),
             (4.41,67.16),(0,61.2),(-4.41,67.16)], 8.45,10.53,INK,GOLD,.111)
    for k in (-1,1):
        for j in range(3):
            x = 4.4-.25*j
            tip = 23.6-4.86*j
            y = 75.1-j*3.22
            wing = [(x,y),(x+5.83,y+.26),(tip,78.25-j*3.32),
                    (tip-3.8,74.79-j*3.55),(x+4.3,y-2.53),(x,y-2.19)]
            f.panel([(k*u,v) for u,v in wing],8.48,10.07,COPPER,EDGE,.125)
            f.stripe((k*(x+1),y-.9),(k*(tip-3.55),76.88-j*3.44),.26,10.38,GOLD,.34)
        f.panel([(k*2.71,76.5),(k*2.63,81.34),(k*6.26,86.03),(k*4.1,77.78)],
                9.72,10.77,COPPER,EDGE,.19)
        f.diamond(k*3.13,78,.83,2.82,10,11.21,BRASS,GOLD)
    f.diamond(0,71.6,5.62,8.33,10.1,11.73,CLARET,COPPER)
    f.diamond(0,71.6,4.76,4.92,11.63,12.31,GOLD,EDGE)
    f.diamond(0,71.6,4.24,3.86,12.14,12.94,INK,BRASS)
    f.diamond(0,71.6,3.77,2.64,12.8,13.24,FIRE)
    f.diamond(0,71.6,1.67,2.5,13.23,13.6,PANE)
    f.diamond(0,71.6,.53,2.1,13.56,13.79,INK)
    f.diamond(0,65.74,.8,1.83,11.3,11.99,PANE)

def arch_point(t, lift=0):
    # One half of the vault, from springer to apex. Extrados follows the same curve.
    v = 1-t
    return (38*v**3 + 37*3*t*v*v + 20*3*t*t*v,
            44*v**3 + 57*3*t*v*v + 61*3*t*t*v + 68*t**3 + lift)


def watchfire(f):
    # A second silhouette for the smaller flanking belfries. The lower ring hides
    # the joint with the swept parapet, and the high drum carries a lantern gallery.
    f.tower(8, (48,6.56), [(58.56,6.56,(NIGHT,SHALE)),(59.53,6.91,SLATE),
            (60,6.85,GOLD), (62,6.18,SHALE),(65.23,5.53,SLATE),(66.4,5.77,BRASS),
            (66.98,5.92,GOLD),(67.82,5.21,SHALE),(79.15,5.21,(NIGHT,SHALE)),
            (79.75,5.83,BRASS),(80.26,5.96,GOLD),(80.93,5.88,ASH),
            (83,4.76,CLARET),(84.6,3.66,(SHALE,NIGHT)),(87.31,3.37,NIGHT),
            (88,3.7,COPPER),(88.35,3.61,EDGE),(97.41,.37,(NIGHT,CLARET)),
            (99,.07,GOLD)])
    for i in range(8):
        wall = f.child(yaw=i*tau/8)
        lancet(wall,0,69.16,.85,8.35,4.83,PANE,True)
        if not i%2:
            fin = wall.child(z=4.91)
            fin.tower(4,(62.8,1.19),[(78.4,.87,SHALE),(79,1.08,GOLD),
                    (82.5,.87,SLATE),(82.94,1.02,COPPER),(87.5,.05,CLARET)])
            fin.diamond(0,74,.42,4,.53,1.26,FIRE)


def vault_lining(f, sign, start, end, n):
    # Inlaid underside visible directly overhead. The same two endpoints as
    # the dressed voussoir keep neighbouring seams closed below the arch.
    def at(t,z):
        x,y = arch_point(t)
        return f.vertex(sign*x,y-.15,z)

    def inlay(lo,hi,t0,t1,c):
        a = at(t0,lo)
        b = at(t1,lo)
        k = at(t1,hi)
        d = at(t0,hi)
        facet([a,b,k,d] if sign<0 else [d,k,b,a],c)

    seam = start + (end-start)*.115
    inlay(-7.52,7.52,start,seam,BRASS if n%3 else COPPER)
    for low,high,tone in [(-7.52,-6.66,COPPER),(-6.66,-6.18,PANE),(-6.18,-2.6,SHALE),
                          (-2.6,2.6,CLARET if n%2 else NIGHT),(2.6,6.18,SHALE),
                          (6.18,6.66,PANE),(6.66,7.52,COPPER)]:
        inlay(low,high,seam,end,tone)


def bridge(f):
    # The flanking piers act as refuges; their faceted foundations sink into the rock.
    for sign in (-1,1):
        pier = f.child(sign*51,0,0)
        pier.tower(8,(-13,14), [(5,13.8,(SHALE,NIGHT)),(6.5,13.86,ASH),
                   (7.4,13.93,COPPER),(8.1,13.27,SLATE),(33,12.64,SHALE),
                   (35.6,13,ASH),(36.2,13.22,GOLD),(37.4,13.22,BRASS),
                   (42.84,13.55,SLATE),(43.25,13.51,GOLD),
                   (66.84,13.1,(SHALE,NIGHT)),(70.4,13.63,ASH),
                   (71.43,13.77,BRASS),(72.31,14.12,GOLD),(73.35,14.32,SLATE)])
        spire(pier.child(y=71.42,scale=.89,rise=.81))
        watchfire(f.child(x=sign*74))
        # Cantilevered side wings have tall lancets on each elevation.
        wing = [(58,-12),(82,-12),(82,58),(78,63),(76,66),(61,73.3),(58,73.3)]
        f.panel([(sign*x,y) for x,y in wing],-7.5,7.5,SHALE,SLATE,.025)
        for az in (0,pi):
            front = f.child(yaw=az)
            for x in (65,69,73,77):
                lancet(front,sign*x,32,1.03,18-(x-65)*.42,7.57,FIRE,True)
            for s in (66,72.1,78.2):
                fin = front.child(x=sign*s,z=7.1)
                fin.tower(4,(-10,2.33),[(5.2,2.24,SHALE),(6,2.28,ASH),(21,1.54,SLATE),
                        (21.6,1.67,COPPER),(22,1.63,GOLD),(26.34,.42,SHALE)],pi/4)
                fin.diamond(0,14,.68,5.2,.84,1.78,BRASS,GOLD)
                fin.diamond(0,14,.32,3.3,1.71,1.86,FIRE)
            for z,c in [(29,BRASS),(30,COPPER),(52,SLATE),(53.2,GOLD)]:
                front.stripe((sign*61,z),(sign*82,z),.73,8.44,c,1.1)
            # Blade buttresses guard the crossed-lance banner.
            bay = front.child(sign*51,0,0)
            for s in (-1,1):
                buttress = bay.child(x=s*5.31,z=10.04)
                buttress.tower(5,(-12,4.6), [(4.6,4.48,NIGHT),(6.3,4.66,ASH),
                    (6.9,4.51,BRASS),(15,3.14,SHALE),(30.46,2.49,(SLATE,SHALE)),
                    (31.1,2.61,COPPER),(31.6,2.41,GOLD),(35.54,2.36,NIGHT),
                    (42,.09,(SHALE,SLATE)),(43,.02,GOLD)])
                buttress.diamond(0,20.61,1.24,7.18,2.07,3.23,BRASS,GOLD)
                buttress.diamond(0,20.61,.65,5.3,3.2,3.42,FIRE)
                lancet(bay,4.98*s,46.22,.79,17.88,12.51,PANE,True)
            bay.panel([(-3.71,65),(3.71,65),(3.15,33.1),(0,24.25),(-3.15,33.1)],
                      12,13.23,RED,GOLD,.057)
            bay.diamond(0,53,2.35,7.71,13.24,13.69,GOLD)
            bay.diamond(0,53,1.78,5.61,13.62,13.84,CLARET)
            bay.diamond(0,53,.93,4.15,13.82,13.94,PANE)
            bay.stripe((-2.06,43.4),(2.06,34.72),.42,13.88,GOLD,.59)
            bay.stripe((2.06,43.4),(-2.06,34.72),.42,13.88,GOLD,.59)
            bay.stripe((-4,65.3),(4,65.3),.81,14.05,COPPER,2.1)
        # Each voussoir has two bevels and a recessed seam. Rim lights run *along*
        # the vault, above the flight envelope.
        for i in range(13):
            start, end = i/13, (i+1)/13
            x,y = arch_point(start)
            u,v = arch_point(end)
            f.panel([(sign*x,y),(sign*u,v),(sign*u,73.54),(sign*x,73.54)],
                    -7.53,7.53,(SHALE,NIGHT,SLATE)[i%3])
            for az in (0,pi):
                side = f.child(yaw=az)
                for low,high,depth,stone in [(0,.68,9.24,GOLD),(.68,1.09,9.13,BRASS),
                                              (1.09,4.36,8.67,SLATE if i%2 else SHALE),
                                              (4.36,4.92,8.96,COPPER)]:
                    shape = [arch_point(t,h) for t,h in [(start+.0008,low),(end-.0008,low),
                                                          (end-.0008,high),(start+.0008,high)]]
                    side.panel([(sign*j,k) for j,k in shape],7.33,depth,stone)
                if i>0:
                    xx,yy = arch_point((start+end)*.5)
                    side.diamond(sign*xx,yy+2.71,.49,1.16,8.45,8.89,
                                 PANE if i%3==0 else COPPER)
            vault_lining(f,sign,start,end,i)
        for az in (0,pi):
            side = f.child(yaw=az)
            for x,h in [(29,5.06),(33,7.81),(37,10.8)]:
                lancet(side,sign*x,70.3-h,1.18,h,7.64,PANE,True)
            for i in range(8):
                x = 2.3+i*4.65
                merlon = side.child(x=sign*x)
                merlon.panel([(-1.3,73),(-1.63,74.83),(-.75,76.93),(0,78.4),
                              (.75,76.93),(1.63,74.83),(1.3,73)],
                             5.27,7.58,NIGHT,SLATE,.17)
                merlon.diamond(0,75.35,.53,1.25,7.56,7.94,GOLD)
    for az in (0,pi):
        front = f.child(yaw=az)
        front.stripe((-42,71.5),(42,71.5),.69,8.22,BRASS,1)
        front.stripe((-42,72.45),(42,72.45),.77,8.57,GOLD,1.25)
        front.stripe((-42,73.4),(42,73.4),1.09,8.39,SLATE,1.29)
        escutcheon(front)


def export(builder):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    POINTS.clear()
    FACES.clear()
    TINTS.clear()
    name = builder.__name__
    builder(Frame())
    geo = bpy.data.meshes.new('Cinder ' + name)
    geo.from_pydata(POINTS, [], FACES)
    geo.update()
    assert not geo.validate(verbose=True), name
    obj = bpy.data.objects.new('Cinder ' + name.title(), geo)
    bpy.context.collection.objects.link(obj)
    for label,rough,metal,luminance in [
            ('Basalt',.8,.04,None), ('Copper',.36,.44,None),
            ('Honey glass',.3,.1,(1,.39,.034)), ('Forge glass',.36,.08,(1,.117,.008))]:
        material = bpy.data.materials.new(label)
        material.use_nodes = True
        material.use_backface_culling = True
        tree = material.node_tree
        bs = tree.nodes['Principled BSDF']
        bs.inputs['Roughness'].default_value = rough
        bs.inputs['Metallic'].default_value = metal
        if luminance:
            bs.inputs['Emission Color'].default_value = (*luminance,1)
            bs.inputs['Emission Strength'].default_value = 1.72 if label=='Honey glass' else 1.28
        paint = tree.nodes.new('ShaderNodeVertexColor')
        paint.layer_name = 'Tint'
        tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
        geo.materials.append(material)
    tint = geo.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
    for poly,color in zip(geo.polygons,TINTS):
        if color in (COPPER,BRASS,GOLD,EDGE):
            poly.material_index = 1
        elif color in (PANE,FIRE):
            poly.material_index = 2 if color==PANE else 3
        # Variegated patina, with a subtle warm bounce nearest the river.
        variation = .925+.075*sin(poly.index*173.75)
        c = [v*variation/255 for v in bytes.fromhex(color)]
        for idx in poly.loop_indices:
            altitude = POINTS[geo.loops[idx].vertex_index][2]
            bounce = min(1,max(0,1-altitude/15)) if poly.material_index==0 else 0
            tint.data[idx].color_srgb = (min(1,c[0]+bounce*.162),min(1,c[1]+bounce*.037),c[2],1)
    geo.calc_loop_triangles()
    triangles = len(geo.loop_triangles)
    radius = max(hypot(x,y) for x,y,z in POINTS)
    bounds = [(round(min(a),3),round(max(a),3)) for a in zip(*POINTS)]
    print(f'FORTRESS {name}: {triangles} triangles, r={radius:.3f} Blender bounds {bounds}',flush=True)
    assert all(t.area > 1e-7 for t in geo.loop_triangles)
    assert triangles <= (26000 if builder in (keep,bridge) else 9000)
    assert radius <= {spire:13.3,keep:28.8,ward:13.8,bridge:82.5}[builder]
    if builder==bridge:
        for tri in geo.loop_triangles:
            xs,_,ys = zip(*(POINTS[i] for i in tri.vertices))
            assert min(xs)>=34 or max(xs)<=-34 or min(ys)>=51, (xs,ys)
    OUT.mkdir(exist_ok=True, parents=True)
    result = bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',
                                      export_yup=True,export_cameras=False,export_lights=False)
    assert result == {'FINISHED'}


if __name__ == '__main__':
    for model in [spire, keep, ward, bridge]:
        export(model)
