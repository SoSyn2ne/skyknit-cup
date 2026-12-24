"""The sand oracle of the Star Dunes, sculpted in local Godot metres.

Origin at the foot of the terrace, +Y up, +Z through the muzzle. Build with
tools/world_tour_blender.ps1 -Model dunes_sphinx. All colour is vertex paint.
"""
import json
from math import cos, sin, pi, tau, sqrt
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (ROOT, Carving, X, Y, Z, V, SLATE as STONE, METAL, LIGHT,
                          bez, blend, bpy, inspect, material, tone)

ART = ROOT / 'godot/art/dunes'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_sphinx'
SUN = 3
MILK, CREAM, FAWN, OCHRE, SHADE = 'FFF2DC', 'F9D4A5', 'DB9C69', 'AF6244', '672E37'
UMBER, BRONZE, GOLD, HONEY, LEMON = '6E3020', 'B45A24', 'E99B2F', 'FFCB5D', 'FFF0A1'
INK, NIGHT, LAPIS, BLUE, TEAL, CYAN = '100F2B', '14224B', '173780', '2065B8', '008B9E', '52F3FF'


def strand(g, path, width, colour=HONEY, mat=METAL, name='chasing', n=6):
    if callable(width):
        width = [width(i / (len(path)-1)) for i in range(len(path))]
    g.tube(path, width, colour, mat, n, name)


def loft(g, stations, colour, name, n=28, steps=4, along_back=False, shape=None, mat=STONE):
    """Fit a cubic spline through sections of a muscle. Return the same surface
    for streaks of glaze, so the inlay follows the changing curvature exactly.
    """
    last = len(stations)-1

    def surface(t, a, relief=0.):
        i = min(int(t), last-1)
        u = t-i
        section = []
        for p, q, r, s in zip(stations[max(0,i-1)], stations[i],
                              stations[i+1], stations[min(last,i+2)]):
            section.append(q+.5*u*(r-p+u*(2*p-5*q+4*r-s+u*(3*(q-r)+s-p))))
        y, x, z, w, d = section
        x += (w+relief)*cos(a)
        z += (d+relief)*sin(a)
        p = V((x,z,y) if along_back else (x,y,z))
        return shape(p,t,a) if shape else p

    def paint(j,i,p):
        if callable(colour):
            return colour(j/steps, tau*i/n, p)
        return colour

    g.piece([[surface(j/steps, tau*i/n) for i in range(n)]
             for j in range(last*steps+1)], paint, mat, name, smooth=True)
    return surface


def arabesque(g, surface, path, width, ink=CYAN, mat=LIGHT, name='faience inlay'):
    def radius(t):
        return width*(.085 + .96*sin(pi*t)**.58)
    points = [surface(t,a,width*.24) for t,a in path]
    strand(g,points,radius,ink,mat,name,7)


def torso(g):
    # Sections run from the root of the tail to the forward tip of the sternum.
    def carve(p,t,a):
        p.y += .52*cos(2*a)*sin(pi*t/10)
        p.x *= 1.+.049*cos(4*a+.4)*sin(pi*t/10)
        return p

    ribs = loft(g, [
        (-27.3,0,55.6,1.9,2.65),(-25.4,0,56.8,6.8,6.5),
        (-20,0,58.5,10.85,8.9),(-13,0,60.4,10.35,8.7),
        (-7,0,62.55,9.85,8.6),(0,0,64.15,11.7,10.35),
        (6,0,65.05,12.34,11.45),(10.5,0,65.4,11.35,10.84),
        (14.7,0,65.75,8.52,9.42),(17.5,0,65.8,5.85,7.2),(19,0,66.2,2.35,3.3)],
        lambda t,a,p: blend(FAWN,MILK,.55+.41*sin(a)), 'ribcage',40,5,True,carve)
    for side in (-1,1):
        for k in range(4):
            path = [(2.48+k*.61+.47*sin(pi*u)+.48*u,
                     pi/2 + side*(.22+1.48*u)) for u in (i/29 for i in range(30))]
            arabesque(g,ribs,path,.47 if k==2 else .31,
                      CYAN if k==2 else GOLD,LIGHT if k==2 else METAL,'rib scrolls')
    # Folded under-jaw ruff over the high breast, with an asymmetric drape in depth.
    throat = loft(g, [
        (55.3,0,14.45,2.45,2.72),(57.9,0,13.8,5.5,5.9),
        (62.1,0,12.4,8.4,8.44),(68,0,10.8,11.7,10.8),
        (74,0,11.4,11.35,10.3),(78,0,14.3,9.86,8.42),(81,0,16.9,7.9,6.6)],
        lambda t,a,p: blend(UMBER,HONEY,.35+.36*cos(15*a+.48*t)+.22*t/6),
        'fluted ruff',64,4,shape=lambda p,t,a:p+V((cos(a),0,sin(a)))*(.36*cos(15*a+.48*t)),
        mat=METAL)
    for i in range(19):
        a = pi/2+tau*i/19
        path = [(t,a-.12*t+.14) for t in (1.3+3.95*j/22 for j in range(23))]
        arabesque(g,throat,path,.34, HONEY if i%2 else GOLD,METAL,'mane flutes')
    for level,w,ink,mat in [(1.21,.42,HONEY,METAL),(1.58,.6,TEAL,STONE),
                            (1.91,.43,GOLD,METAL),(2.18,.23,LEMON,METAL)]:
        path = [throat(level+.68*(1.-sin(a)),a,.21) for a in (tau*i/64 for i in range(65))]
        strand(g,path,w,ink,mat,'pectorals',8)
    for x in [-1,1]:
        strand(g,bez((x*6.1,65,18.36),(x*5.1,62.3,20.93),
                     (x*2.4,58.7,21.22),(0,57.55,20.48),17),.49,GOLD,METAL,'gorget')
    for w,h,z,d,col,mat in [(3.17,4.8,20.4,1.36,HONEY,METAL),
                            (2.54,3.96,21.34,.95,NIGHT,STONE),(1.88,3.32,21.84,1.3,CYAN,LIGHT)]:
        g.disk((0,61.8,z),Z,w,h,d,col,mat,'breast jewel',8)


def paw(g,front):
    x,z = (9.45,25.4) if front else (11.68,-12.7)
    size = 1. if front else .83
    loft(g,[(44.92,x,z,4.53*size,4.91*size),(45.69,x,z,4.97*size,5.11*size),
            (47.98,x,z-.73,4.69*size,5.37*size),(49.52,x,z-1.28,3.47*size,4.49*size),
            (50.2,x,z-1.78,1.41*size,2.43*size)],
         lambda t,a,p:blend(OCHRE,MILK,.29+.17*t),'metacarpals',24,3)
    for j in range(4):
        toe = j-1.5
        ex = x+toe*2.27*size
        ez = z+(4.23-.57*toe*toe)*size
        h = (1.-.083*toe*toe)*size
        loft(g,[(44.95,ex,ez,1.14*size,2.02*size),
                (45.61,ex,ez+.22,1.34*size,2.41*size),
                (45.85+1.37*h,ex,ez+.12,1.29*size,2.34*size),
                (45.83+2.31*h,ex-.19*toe,ez-.45,1.01*size,2.37*size),
                (45.98+2.7*h,ex-.25*toe,ez-.79,.56*size,1.35*size)],
             lambda t,a,p:blend(FAWN,MILK,.14+.22*t),'toes',15,2)
        claw = bez((ex,46.51,ez+1.9*size),(ex,46.35,ez+2.51*size),
                   (ex,45.84,ez+2.92*size),(ex+.09*toe,45.12,ez+2.89*size),5)
        strand(g,claw,lambda t:.53*size*(1.-t**1.7)+.055,HONEY,METAL,'gilt claws',8)


def limbs(g):
    def skin(t,a,p):
        return blend(FAWN,MILK,.51+.3*cos(a-.57)+.13*sin(3*a+t*.45))

    arm = loft(g,[
        (46.42,9.5,24.05,3.45,4.48),(49,9.42,21.61,3.69,5.21),
        (53,9.2,17.46,3.51,4.72),(58.63,9.83,11.48,4.52,6.23),
        (63.1,10.11,8.87,5.5,6.87),(67.42,10.33,7.51,6.32,7.6),
        (71.41,10.1,6.33,5.73,6.95),(74.18,9.45,6.02,4.07,5.25),
        (75.69,8.39,5.67,1.48,1.95)],skin,'shoulder to wrist',32,4)
    # Weight falls on the haunch. The hock folds back below a projecting knee.
    haunch = loft(g,[
        (44.94,11.47,-19.8,3.1,6.2),(45.84,11.77,-19.97,4.56,8.21),
        (48.08,12.04,-20.24,4.42,8.24),(50.17,12.24,-19.98,4.08,6.75),
        (53.4,11.66,-17.34,5.19,8.97),(57.09,10.53,-15.62,6.63,10.27),
        (60.83,9.71,-15.79,6.72,9.09),(64.42,8.71,-17.43,4.84,7.12),
        (66.4,7.2,-18.31,2.32,3.63)], skin,'folded haunch',32,4)
    paw(g,True)
    paw(g,False)
    for i in range(2):
        tr = [j/35 for j in range(36)]
        line = [(1.11+3.77*t,.51+.31*sin(1.38*pi*t)+i*(.18+.26*sin(pi*t))) for t in tr]
        arabesque(g,arm,line,.39 if i==0 else .265)
        line = [(1.6+5.17*t,-.18+.69*sin(1.22*pi*t)+i*(.12+.21*sin(pi*t))) for t in tr]
        arabesque(g,haunch,line,.39 if i==0 else .265)
    for surface,level,a in [(arm,3.4,.53),(haunch,5.47,-.07)]:
        path = [(level+.79*u*sin(6.89*u),a+.62*u*cos(6.89*u))
                for u in (i/30 for i in range(31))]
        arabesque(g,surface,path,.32,HONEY,METAL,'gold tendrils')
    for level,w,col in [(1.22,.29,GOLD),(1.46,.26,HONEY)]:
        strand(g,[arm(level+.16*cos(a),a,.09) for a in (tau*i/34 for i in range(35))],
               w,col,METAL,'anklets')
    # Forward-tilted solar disc, with beaten relief and a curled enamel heart.
    p = V((16.01,68.04,7.94))
    normal = V((1,.17,.23)).normalized()
    u = Y.cross(normal).normalized()
    v = normal.cross(u)
    for r,d,h,c,m in [(5.38,1.53,-.58,BRONZE,METAL),(4.8,1.12,.54,HONEY,METAL),
                      (4.18,.82,1.17,UMBER,METAL),(3.78,.6,1.64,GOLD,METAL)]:
        g.disk(p+normal*h,normal,r,r,d,c,m,'shoulder sun',28)
    for j in range(12):
        a = tau*j/12
        pt = p+normal*1.26+(u*cos(a)+v*sin(a))*4.3
        g.disk(pt,normal,.29,.29,.39,LEMON,METAL,'solar studs',7)
    for j in range(3):
        path = []
        for i in range(29):
            t = i/28
            a = tau*j/3+2.62*t
            r = 3.82-3.25*t
            path.append(p+normal*(1.86+.43*t)+(u*cos(a)+v*sin(a))*r)
        strand(g,path,lambda t:.085+.32*sin(pi*t),LEMON,METAL,'sun curls')
    g.disk(p+normal*2.33,normal,.85,.85,.44,CYAN,LIGHT,'shoulder garnet',10)


def tail(g):
    # The scimitar curl rises through a distinct opening behind the crouched cat.
    path = bez((0,56,-23.8),(-3.7,60.74,-32.6),(-14.8,48.18,-33.9),(-19,48.15,-24),18)
    path += bez(path[-1],(-25,48,-11.8),(-27.7,62.37,-15.5),(-23.9,62,-20.1),20)[1:]
    path += bez(path[-1],(-20.8,61.87,-24.81),(-19.83,55.3,-21),(-22,55.7,-19),13)[1:]
    strand(g,path,lambda t:2.5-1.48*t+.42*cos(pi*t),FAWN,STONE,'curled tail',18)
    for i in [8,11,15,27,30,33,36,39,42]:
        w = 2.5-1.48*i/51+.42*cos(pi*i/51)
        strand(g,path[i-1:i+2],[w+.17,w+.34,w+.08],HONEY if i%3==0 else GOLD,
               METAL,'tail cuffs',16)
    strand(g,bez(path[-2],(-22.83,55.6,-17.8),(-23.5,57.7,-16.6),(-23.8,59.6,-17.77),10),
           lambda t:.08+1.45*(1.-t**1.8),HONEY,METAL,'tail blade',10)


def horn(g):
    # A continuous twisted ibex horn. The ribs narrow as the tip turns inward.
    curve = bez((4.47,80.47,21.53),(5.93,90.29,21.34),
                (21.37,94.73,12.27),(16.43,102.92,10.68),69)
    curve += bez(curve[-1],(15.22,104.93,10.29),(12.57,106.89,10.36),(10.19,107.95,10.86),21)[1:]
    sections, seams = [], [[],[],[]]
    for i,p in enumerate(curve):
        t = i/90
        tangent = (curve[min(i+1,90)]-curve[max(i-1,0)]).normalized()
        u = tangent.cross(Z).normalized()
        v = tangent.cross(u)
        size = .048+3.66*(1.-t)**1.03
        section = []
        for j in range(24):
            a = tau*j/24+.97*t
            ridge = .058*cos(tau*i/5+.66*sin(a))+.039*cos(8*a-7*t)
            r = size*(1.+ridge)
            q = p+(u*cos(a)+v*(.84*sin(a)))*r
            section.append(q)
            if not j%8 and i<78:
                seams[j//8].append(q)
        sections.append(section)

    def patina(i,j,p):
        t = i/90
        coin = .56+.25*cos(tau*i/5)+.15*cos(tau*j/8)+.04*sin(i/7)
        return blend(BRONZE if t<.81 else GOLD,LEMON,coin)
    g.piece(sections,patina,METAL,'ridged ibex horns',True)
    for i,seam in enumerate(seams):
        strand(g,seam[::2],lambda t:.14*(1.-t)+.043,HONEY if i else BRONZE,
               METAL,'horn ribs',5)
    for i in [5,9,14,24]:
        strand(g,sections[i]+sections[i][:1],.27 if i<12 else .18,
               TEAL if i==9 else GOLD,STONE if i==9 else METAL,'horn sockets',7)


def eye(g):
    # The sloping almond and the slit pupil look slightly down the pass.
    p = V((4.78,76.35,27.86))
    normal = V((.49,-.12,.87)).normalized()
    u = V((.86,.34,-.44)).normalized()
    v = normal.cross(u).normalized()
    u = v.cross(normal)
    for w,h,d,z,col,mat in [(3.81,1.95,1.24,-.39,GOLD,METAL),
                            (3.55,1.64,1.21,.03,INK,STONE),
                            (2.62,1.11,.84,.83,CYAN,LIGHT)]:
        layers = []
        for depth,r in [(-.36,.86),(.14,1.),(.71,.74),(1.,.28)]:
            section = []
            for j in range(24):
                a = tau*j/24
                y = sin(a)*(.51+.49*abs(sin(a)))
                section.append(p+normal*(z+depth*d)+(u*(w*cos(a))+v*(h*y))*r)
            layers.append(section)
        g.piece(layers,col,mat,'almond eye',True)
    g.disk(p+normal*1.73-u*.36,normal,.43,.95,.31,INK,STONE,'slit pupil',10)
    g.disk(p+normal*2.01-u*.64+v*.36,normal,.19,.19,.17,LEMON,SUN,'catchlight',8)
    for dy,thick,col in [(.78,.86,GOLD),(1.25,.45,LEMON)]:
        path = bez((1.21,76.58+dy,29.59),(3.44,77.27+dy,29.68),
                   (7.88,79.2+dy,26.91),(9.35,80.52+dy,20.1),19)
        strand(g,path,lambda t:.11+thick*sin(pi*t)**.51,col,METAL,'swept brows',9)
    for j in range(2):
        path = bez((2.41+j*.73,74.68-j*.38,29.48),(5.82,74.83-j*.78,28.94),
                   (8.34,75.37-j*1.13,25.41),(9.74,77.78-j,21.36),18)
        strand(g,path,lambda t:.055+.36*sin(pi*t),INK if j==0 else HONEY,
               STONE if j==0 else METAL,'kohl streaks',7)


def cheek(g):
    loft(g,[(69.42,2.07,28.1,1.03,1.66),(70.12,2.37,28.17,2.36,3.47),
            (71.23,2.87,28.37,2.99,3.58),(72.54,2.98,27.97,2.98,3.38),
            (73.63,2.32,27.55,1.76,2.25)],
         lambda t,a,p:blend(CREAM,MILK,.2+.15*t),'whisker pads',22,3)
    for x,y,z in [(2.44,71.42,31.98),(3.48,71.77,31.91),(4.43,72.11,31.22),
                  (3.15,72.38,31.55),(3.97,72.68,31.1)]:
        g.disk((x,y,z),(.23,0,1),.17,.15,.14,BRONZE,METAL,'whisker roots',7)
    path = bez((0,70.89,31.43),(1.04,69.75,32.08),(3.42,68.63,31.41),
               (5.71,70.16,28.34),15)
    strand(g,path,lambda t:.11+.19*sin(pi*t),SHADE,STONE,'muzzle crease',7)
    # Split fan of chased cheek plates between jaw and ears.
    for j in range(4):
        path = bez((5.11,72.09+j*.66,27.44),(8.32,71.35+j*.9,26.07),
                   (10.79,71.68+j*1.59,21.51),(11.96-j*.28,70.72+j*2.06,15.84),18)
        strand(g,path,lambda t:.1+.93*sin(pi*t)**.67,
               GOLD if j%2==0 else HONEY,METAL,'cheek plates',9)
        strand(g,[p+X*(.71*sin(pi*i/18)) for i,p in enumerate(path)],
               lambda t:.05+.23*sin(pi*t),LEMON,METAL,'cheek plate edge')


def ear(g):
    # The edge folds forward on itself, leaving a dark inset between the lips.
    outer = [(76.3,8.15,17.48,2.4,2.27),(78.1,9.17,16.43,3.93,2.67),
             (80.51,10.52,15.71,4.08,2.22),(83.19,12.24,14.93,2.96,1.57),
             (85.68,14.81,13.32,1.21,.71),(86.27,15.88,12.82,.23,.18)]
    surface = loft(g,outer,lambda t,a,p:blend(FAWN,MILK,.35+.11*t),'ears',20,3)
    for a in [.64,2.31]:
        path = [surface(1.3+3.57*j/17,a,.04) for j in range(18)]
        strand(g,path,lambda t:.08+.52*(1.-t),HONEY,METAL,'ear tips',7)
    strand(g,[surface(1.78+2.83*j/15,1.44,-.46) for j in range(16)],
           lambda t:.15+1.57*(1.-t**1.29),SHADE,STONE,'ear folds',10)


def head(g):
    def shape(p,t,a):
        p.y -= .43*sin(a)
        p.z += .55*cos(4*a)*max(0.,sin(a))**2
        return p
    skull = loft(g,[
        (68.13,0,26.14,1.53,2.72),(68.65,0,25.71,3.81,4.93),
        (69.45,0,24.51,5.61,6.54),(71.34,0,22.49,7.37,8.16),
        (73.7,0,20.32,9.12,9.55),(75.53,0,19.51,9.67,10.01),
        (77.8,0,19.32,9.45,9.77),(80.83,0,19.26,8.49,8.76),
        (82.97,0,18.98,6.57,7.14),(84.33,0,18.4,3.35,4.37),
        (84.57,0,18.24,1.44,2.02)],
        lambda t,a,p:blend(CREAM,MILK,.48+.28*sin(a)+.14*cos(4*a)),'skull',48,4,shape=shape)
    loft(g,[(71.5,0,30.36,.97,.83),(72.52,0,29.26,2.41,2.79),
            (74.21,0,28.88,2.09,2.24),(76.91,0,28.09,1.31,1.67),
            (79.26,0,26.71,2.61,1.6),(80.66,0,26.17,1.51,1.28)],
         lambda t,a,p:blend(CREAM,MILK,.29+.63*sin(a)**2),'nasal bridge',22,3)
    loft(g,[(71.23,0,31.49,.34,.55),(71.95,0,31.56,1.21,1.03),
            (72.95,0,31.56,2.26,1.26),(73.41,0,31.39,1.58,.86)],
         lambda t,a,p:blend(SHADE,BRONZE,.13+.26*t),'nose leather',20,3)
    strand(g,[(0,70.65,31.34),(0,71.41,31.97),(0,71.81,31.99)],.135,SHADE,STONE,'philtrum')
    for s in (-1,1):
        g.place = lambda p:V((s*p[0],p[1],p[2]))
        g.disk((1.16,72.72,32.56),(.37,0,1),.55,.29,.27,INK,STONE,'nostrils',10)
        ear(g)
        cheek(g)
        eye(g)
        horn(g)
        for k in range(3):
            path = [(6.06+3.54*u, pi/2-(.06+.84*u)*(1.+.34*k))
                    for u in (i/25 for i in range(26))]
            arabesque(g,skull,path,.56-.11*k, HONEY if k==0 else GOLD,METAL,'diadem')
    g.place = V
    for w,h,z,d,col,mat in [(2.27,3.51,27.51,1.39,GOLD,METAL),
                            (1.69,2.8,28.47,.87,NIGHT,STONE),(1.14,2.17,29.01,.82,CYAN,LIGHT)]:
        g.disk((0,80.13,z),(0,.32,1),w,h,d,col,mat,'brow crystal',4)


def panel(g, points, depth, ink, mat=STONE, name='smalt', bevel=0.):
    """A tessera or piece of raised relief on a locally +Z-facing wall."""
    if bevel:
        centre = sum(points,V((0,0,0)))/len(points)
        top = [p+(centre-p)*bevel+Z*depth for p in points]
        g.piece([points,[p+Z*(.64*depth) for p in points],top],ink,mat,name)
    else:
        g.piece([points,[p+Z*depth for p in points]],ink,mat,name)


def star(g,point,x,y,r,z):
    """Eight long folded rays, short interstitial rays and the star's lit heart."""
    def ray(a,length,depth):
        return point(x+cos(a)*length,y+sin(a)*length,z+depth)
    for j in range(16):
        a = tau*j/16
        reach = r*[1.,.51,.79,.51][j%4]
        centre = ray(a,.19*r,.49)
        tip = ray(a,reach,.17)
        for s in (-1,1):
            shoulder = ray(a+s*pi/16,.32*r,.11)
            ink = (HONEY if j%2==0 else GOLD) if s==1 else (GOLD if j%2==0 else BRONZE)
            panel(g,[centre,shoulder,tip],.18,ink,METAL,'folded rays')
    for radius,distance,depth,colour,mat in [(.27,.34,.64,LEMON,METAL),(.19,.81,.66,LEMON,SUN)]:
        g.disk(point(x,y,z+distance),(0,.19,1),radius*r,radius*r,depth,colour,mat,
               'starlight',8)


def arcade(g,point):
    # Double cusped arch and concentric rays. Each spandrel carries a smaller star.
    for s in (-1,1):
        for k,(w,z,c) in enumerate([(.59,.62,GOLD),(.24,.87,LEMON),
                                    (.51,.72,HONEY),(.23,.94,GOLD)]):
            a = 12.77+.84*k
            h = 27.04+1.34*k
            outline = [point(s*a,6.08,z),point(s*a,13.8,z)]
            outline += bez(outline[-1],point(s*a,21.56,z),point(s*5.33,h-4.27,z),
                           point(0,h,z),23)[1:]
            strand(g,outline,w,c,METAL,'pointed arches',7)
        for j in range(8):
            t = j/7
            a = .79*tau+.42*pi*t
            r = 9.2
            p = point(s*4.39*cos(a),15.6+4.39*sin(a),.44)
            q = point(s*r*cos(a),15.6+r*sin(a),.45)
            strand(g,[p,q],[.088,.19],HONEY,METAL,'radiating lines',5)
            g.disk(q+Z*.08,(0,.19,1),.29,.29,.27,HONEY,METAL,'point stars',6)
        # Carved, nested chevrons over the arch.
        for k in range(3):
            pts = [point(s*u,y+.83*k,.57) for u,y in [(1.5,31.4),(6.97,27.91),
                                                        (13.73,34.65),(16.31,31.52)]]
            strand(g,pts,.15 if k%2 else .22,GOLD if k%2==0 else HONEY,METAL,'chevrons',5)
        star(g,point,s*12.15,30.93,2.16,.79)
    star(g,point,0,15.66,9.73,.69)
    for w,h,z,col,mat in [(3.93,4.01,.42,GOLD,METAL),(3.19,3.24,.77,NIGHT,STONE),
                          (2.23,2.62,1.04,CYAN,LIGHT)]:
        points = [point(x,33.55+y,z) for x,y in [(0,-h),(w,0),(0,h),(-w,0)]]
        panel(g,points,.58,col,mat,'keystone',.4)


def waterclock(g,point,centre,wide=False):
    # A narrow vertical run of light, broken by a chain of alternating diamonds.
    edge = 4.48 if wide else 3.49
    def q(x,h,z):
        return point(centre(h)+x,h,z)
    def stripe(left,right,a,b,z,d,c,m):
        panel(g,[q(left,a,z),q(right,a,z),q(right,b,z),q(left,b,z)],
              d,c,m,'clock casing',.07)
    stripe(-edge,edge,6.05,38.12,.17,.74,FAWN,STONE)
    stripe(-edge+.72,edge-.72,6.26,37.94,.65,.41,NIGHT,STONE)
    stripe(-1.81,1.81,6.51,37.83,.93,.28,LAPIS,STONE)
    for s in (-1,1):
        for x,w,c in [(edge-.34,.28,HONEY),(2.03,.18,GOLD)]:
            strand(g,[q(s*x,6.43,1.),q(s*x,38.,1.)],w,c,METAL,'gilded ribs',6)
    for j in range(10):
        h = 8.1+j*3.12
        w = 1.22 if j%3==0 else .79
        panel(g,[q(x,h+y,1.17) for x,y in [(0,-1.4),(w,0),(0,1.4),(-w,0)]],
              .31,CYAN,LIGHT,'sapphire rill',.32)
        if j%3==0:
            for s in (-1,1):
                pts = [q(s*2.01,h-1.53,1.18),q(s*2.77,h,1.22),q(s*2.01,h+1.53,1.18)]
                strand(g,pts,.18,HONEY,METAL,'rill fillets',5)
    for h in [6.33,36.95]:
        stripe(-edge-.11,edge+.11,h,h+1.1,1.02,.33,HONEY,METAL)


def facade(g,side):
    # The short faces sit along X, so their facades lose six metres at each end.
    def width(y):
        return 44.34-.192*(y-6.)-6.86-(6. if side else 0.)
    def point(x,y,z):
        return V((x,y,44.34-.192*(y-6.)-(0. if side else 6.)+z))
    cols = 21 if side else 25
    for j in range(12):
        for i in range(cols):
            pts = []
            for u,v in [(.027,.034),(.973,.034),(.973,.966),(.027,.966)]:
                y = 6.+(j+v)*2.68
                x = width(y)*(2*(i+u)/cols-1.)
                pts.append(point(x,y,-.04))
            tile = (i+j*3)%4
            if abs(x)<14.48 and y<28.33-abs(x)*.49:
                base = [TEAL,BLUE,'007589','0B96A0'][tile]
            else:
                base = [BLUE,LAPIS,'204B92','107899'][tile]
            col = tone(base,.93+.24*cos(2.71*i+4.83*j))
            panel(g,pts,.32,col,STONE,'glazed tiles',.09)
    arcade(g,point)
    for s in (-1,1):
        waterclock(g,point,lambda y:s*(width(y)-5.63))
        for k in range(2):
            x = s*(17.52+k*1.24)
            strand(g,[point(x,6.32,.51),point(x,37.89,.51)],
                   .29 if k==0 else .16,HONEY,METAL,'arch frame')
        if not side:
            for j in range(7):
                h = 8.91+j*4.07
                x = s*(22.47-.11*(h-8.91))
                panel(g,[point(x+dx,h+dy,.29) for dx,dy in [(0,-1.87),(1.91,0),(0,1.87),(-1.91,0)]],
                      .34,GOLD,METAL,'mosaic lozenges',.36)
                g.disk(point(x,h,.58),(0,.19,1),.64,.88,.43,TEAL,STONE,'lozenges',8)
    # Wide arcade footing and projecting crown, both visible at grazing angles.
    for y,half,d,n,h in [(1.75,38.42,45.11,23,2.13),(40.48,32.24,39.1,21,2.73)]:
        if side:
            half -= 6.
            n -= 4
        else:
            d -= 6.
        for j in range(n):
            x = half*(2*(j+.5)/n-1.)
            w = half/n*.94
            pts = [V((x+dx,y+dy,d-.045)) for dx,dy in [(-w,0),(w,0),(w,h),(-w,h)]]
            panel(g,pts,.27,TEAL if j%2 else LAPIS,STONE,'frieze enamel',.1)
            diamond = [V((x+dx,y+h/2+dy,d+.19)) for dx,dy in
                       [(0,-h*.45),(w*.84,0),(0,h*.45),(-w*.84,0)]]
            panel(g,diamond,.28,GOLD if j%3 else HONEY,METAL,'frieze bosses',.3)
            if y>40:
                g.disk((x,y+h*.5,d+.44),Z,.42,.47,.18,CYAN if j%4==2 else NIGHT,
                       LIGHT if j%4==2 else STONE,'frieze gems',6)


def plinth(g):
    def edge(y,x,cut):
        z = x-6
        return [V((a,y,b)) for a,b in [(x-cut,z),(-x+cut,z),(-x,z-cut),(-x,-z+cut),
                                       (-x+cut,-z),(x-cut,-z),(x,-z+cut),(x,z-cut)]]
    ledges = [(0.,46.,6.6,UMBER),(1.06,46.,6.6,FAWN),(1.75,45.16,6.45,GOLD),
              (3.89,45.16,6.45,BRONZE),(4.32,45.96,6.54,CREAM),(5.02,45.96,6.54,FAWN),
              (5.67,44.52,6.86,OCHRE),(6.,44.34,6.86,NIGHT),(38.3,38.1384,6.86,NIGHT),
              (38.95,39.82,6.86,BRONZE),(39.64,39.67,6.86,CREAM),(40.48,39.1,6.72,GOLD),
              (43.21,39.1,6.72,BRONZE),(43.84,40.52,6.72,FAWN),
              (44.5,40.52,6.72,CREAM),(44.8,40.01,6.72,FAWN)]
    g.piece([edge(y,r,c) for y,r,c,_ in ledges],lambda i,j,p:ledges[i][3],STONE,'dais')
    for y,x,w,h in [(1.37,45.77,.2,.31),(5.09,45.9,.09,.33),(39.1,39.95,.34,.43),
                    (40.11,39.66,.18,.38),(43.47,40.11,.22,.49),(44.59,40.41,.16,.34)]:
        g.piece([edge(y-h*.5,x,6.69),edge(y,x+w,6.69),edge(y+h*.5,x,6.69)],
                lambda i,j,p:[BRONZE,HONEY,GOLD][i],METAL,'gold cornices')
    # The overhead flyby reveals a fan of radial paving and a lapis running bond.
    perimeter = edge(0.,40.,6.72)
    for a,b,colours,mat in [(.08,.46,[CREAM,FAWN],STONE),(.467,.69,[FAWN,CREAM],STONE),
                            (.697,.775,[GOLD,HONEY],METAL),(.78,.867,[LAPIS,TEAL],STONE),
                            (.872,.894,[HONEY,GOLD],METAL),(.9,.97,[CREAM,FAWN],STONE)]:
        for i,p in enumerate(perimeter):
            q = perimeter[(i+1)%8]
            count = 4 if i%2 else 18
            for j in range(count):
                left = p+(q-p)*((j+.016)/count)
                right = p+(q-p)*((j+.984)/count)
                corners = [left*a,right*a,right*b,left*b]
                g.piece([[v+Y*h for v in corners] for h in [44.77,45.]],
                        colours[j%2],mat,'radial terrace paving')
    for normal in [Z,X,-Z,-X]:
        u = Y.cross(normal)
        g.place = lambda p:u*p[0]+Y*p[1]+normal*p[2]
        facade(g,abs(normal.x)>.5)
    for sx in [-1,1]:
        for sz in [-1,1]:
            normal = V((sx,0,sz)).normalized()
            u = Y.cross(normal)
            g.place = lambda p:u*p[0]+Y*p[1]+normal*p[2]+V((3*sx,0,-3*sz))
            def corner(x,y,z):
                return V((x,y,(44.34-.192*(y-6.)-3.-3.43)*sqrt(2)+z))
            waterclock(g,corner,lambda y:0.,True)
    g.place = V


def main():
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    mats = [material('Oracle · alabaster and faience',.63),
            material('Oracle · chased vermeil',.35,.46),
            material('Oracle · turquoise inlay',.29,.09,(.012,.61,.92)),
            material('Oracle · star lamps',.28,.12,(1.,.6,.15))]
    oracle = Carving('sphinx')
    totals = {}
    def build(name,fn):
        start = len(oracle.faces)
        fn(oracle)
        totals[name] = sum(len(f)-2 for f in oracle.faces[start:])

    build('terrace',plinth)
    build('body',torso)
    for sign in [-1,1]:
        oracle.place = lambda p:V((sign*p[0],p[1],p[2]))
        build('left limbs' if sign<0 else 'right limbs',limbs)
    oracle.place = V
    build('tail',tail)
    build('portrait',head)
    print('Sand oracle sections',totals,flush=True)
    obj = oracle.finish(mats)
    parts, colours = oracle.parts, len(oracle.pigment)
    del oracle
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'sphinx.blend'))
    target = ART/'sphinx.glb'
    result = bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
                                       export_yup=True,export_cameras=False,export_lights=False)
    assert 'FINISHED' in result
    audit = inspect(target,parts)
    audit['sections'] = totals
    audit['materials'] = [m.name for m in mats]
    audit['vertex_colours'] = colours
    audit['front'] = '+Z'
    audit['terrace_top'] = 45.
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    x,y,z = audit['bounds']
    assert x==[-46.,46.] and z==[-40.,40.] and y[0]==0. and 107.9<=y[1]<=108.
    assert audit['max_radius']<=57.
    assert 130000<=audit['triangles']<=170000 and audit['triangles']==sum(totals.values())
    assert audit['primitives']==len(mats)==4
    print('PASS sphinx',audit['triangles'],'triangles,',audit['primitives'],'draws',flush=True)


if __name__=='__main__':
    main()
