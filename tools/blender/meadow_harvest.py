"""The Cornflower Ram, a rolling harvest altar and the flock behind it.

Local Godot metres, ground at Y=0, spectators along +Z. Rebuild with
tools/world_tour_blender.ps1 -Model meadow_harvest.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, X, Y, Z, bez, blend, material, tone
from tour_paint import painted_glb

ART = ROOT / 'godot/art/meadow'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_harvest'
WOOD, BRASS, FLEECE, SILK = range(4)
MILK, CREAM, SHADE, APRICOT, ROSE = 'fffdf2', 'fff2ca', 'dba66f', 'ffcb9b', 'fa887b'
OAK, BARK, HOOVES, INK = 'a9582a', '632f26', '502237', '201934'
BURNT, HONEY, GILT, GOLD, SUN = '803d19', 'f39b30', 'dc8124', 'ffbe38', 'fff29d'
NAVY, SEA, JADE, LEAF, LIME = '174356', '168896', '0ba597', '418a45', 'ace44d'
COBALT, BLUE, SKY, SCARLET, RUBY = '1c3bc8', '1967ff', '56c7ff', 'ff303b', 'bd1337'
BURGUNDY = '7d1838'
SIDES = (-1, 1)


class Carver(Carving):
    def plum(self, center, radii, color, name, n=8, rows=5, mat=FLEECE, rake=0.):
        x, y, z = center
        a, b, c = radii
        profile = []
        for i in range(rows):
            t = (i/(rows-1)-.5)*3.02
            profile.append((x+rake*sin(t), y+b*sin(t), z, a*cos(t), c*cos(t)))
        self.tiers(profile, n, color, mat, name, smooth=True)

    def plank(self, x, y, z, w, h, d, color, name='wagon oak'):
        self.piece([[(x+u*w*.5, y+v*h*.5, z+s*d*.5)
                     for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))] for s in SIDES],
                   lambda j,i,p: tone(color,(.61,.63,1.,1.)[i]), WOOD, name)

    def leaf(self, start, direction, width, base, tip, normal=Z, name='leaf'):
        # Curled little folded blades, made solid so their backs read from above.
        d = V(direction)
        u = d.cross(normal).normalized()
        v = u.cross(d).normalized()
        rings = []
        for t, r, curl in ((0.,.13,0.),(.42,1.,.35),(.85,.52,.25),(1.,.055,.48)):
            p = V(start)+d*t+v*width*curl
            rings.append([p+width*r*(u*x+v*y) for x,y in
                          [(-1.,.05),(0.,.44),(1.,.05),(0.,-.17)]])
        self.piece(rings,lambda j,i,p: tone(blend(base,tip,j/3.),(1.,1.2,.91,.79)[i]),
                   SILK,name)

    def bloom(self, center, normal, size, red=False):
        p, f = V(center), V(normal).normalized()
        u = (Y if abs(f.y)<.96 else Z).cross(f).normalized()
        v = f.cross(u)
        n = 5 if red else 8
        for i in range(n):
            a = i*tau/n+.35
            axis, side = u*cos(a)+v*sin(a), v*cos(a)-u*sin(a)
            # Poppies open like a cup. The blue flowers have cut, flared tips.
            rings = []
            width = .72 if red else .42
            for t, w, h in ((.04,.16,.02),(.57,.88,.22),(.95,1.,.43)):
                c = p+size*(axis*t+f*h+side*(.05*t))
                rings.append([c+size*(side*(b*width*w)+f*l) for b,l in
                              ((-1,.06),(.08,-.05),(1,.06),(.02,-.16))])
            inks = (RUBY,SCARLET,'ff7752') if red else (COBALT,BLUE,SKY)
            self.piece(rings,lambda j,k,q: inks[j], SILK, 'poppy' if red else 'cornflower')
        self.disk(p+size*.18*f,f,size*.31,size*.31,size*.28,INK if red else SUN,
                  FLEECE,'pollen',n=7)


def wheel(g, x, side):
    o = V((x,8.4,16.2*side))
    away = Z*side
    for r, f, w, c, m in ((7.60,0.,.77,BARK,WOOD),(8.15,0.,.25,NAVY,WOOD),
                          (7.86,.62,.22,GOLD,BRASS),(7.19,.59,.29,HONEY,WOOD)):
        g.tube([o+away*f+r*(X*cos(a)+Y*sin(a)) for a in (i*tau/36 for i in range(37))],
               w,c,m,6,'wheel felloe',wide=1.4 if m==WOOD else 1.)
    for j in range(9):
        a = j*tau/9
        r, q = X*cos(a)+Y*sin(a), Y*cos(a)-X*sin(a)
        g.tube(bez(o+.92*r,o+3.9*r+2.*q,o+4.2*r-1.1*q,o+7.39*r,n=6),
               [.58,.55,.38,.35,.37,.51,.58],OAK,WOOD,6,'bent spoke')
        g.disk(o+7.54*r+away*.86,away,.28,.28,.23,SUN,BRASS,'stud',n=5)
    for d, w, h, c, m in ((.35,2.31,1.39,OAK,WOOD),(1.39,1.75,.76,GOLD,BRASS),
                          (1.92,1.34,.6,SEA,SILK),(2.44,.62,.36,SUN,BRASS)):
        g.disk(o+away*d,away,w,w,h,c,m,'hub',n=12)


def cloth(g, a, b, height, color, flip):
    # Folded, stitched pennant with a cream diamond sewn to each front.
    a, b = V(a), V(b)
    mid = (a+b)*.5
    dx = b-a
    def point(t, side):
        return mid+(side*(1.-t*.965)+.119*flip*t)*dx-height*t*Y+Z*(sin(pi*t)+.23*t)
    g.piece([[point(t,u)+Z*h for u,h in ((-.49,-.05),(-.49,.05),(.49,.05),(.49,-.05))]
             for t in (0.,.23,.5,.78,1.)],lambda j,i,p: tone(color,.87+.09*j),SILK,'pennant')
    for k in SIDES:
        for j in range(4):
            t = .075+j*.195
            g.tube([point(t,.445*k)+Z*.1,point(t+.116,.445*k)+Z*.1],.055,CREAM,SILK,4,'stitch')
    p = point(.36,0)+Z*.17
    g.piece([[p+dx*u+Y*height*v+Z*h for u,v in ((0,.137),(.129,0),(0,-.137),(-.129,0))]
             for h in (-.06,.061)],CREAM,SILK,'applique')


def cart(g):
    for s in SIDES:
        g.tube([(24*s,8.4,-16.5),(24*s,8.4,16.5)],1.38,BARK,WOOD,9,'axle')
        g.plank(0,9.83,10*s,70,2.24,3.1,BARK)
        for face in SIDES:
            wheel(g,24*s,face)
            g.plank(24*s,10.42,10*face,8,3.,4.8,OAK)
    for j in range(12):
        g.plank(0,12.71,-13.75+j*2.5,81.8,2.76,2.47,OAK if j%2 else 'bb6938')
    for s in SIDES:
        g.plank(0,15.69,15.72*s,82.,3.8,1.6,SEA)
        for y, length, col in ((13.68,82.7,BARK),(14.23,82.4,GILT),(17.68,83.,GOLD),
                               (18.33,82.6,HONEY)):
            g.plank(0,y,16.56*s,length,.56,.93,col,'pinstripe')
        g.plank(s*40.75,15.87,0,1.4,4.2,34,NAVY)
        for j in range(-7,8):
            p = V((j*5.37,15.87,s*16.61))
            g.disk(p,Z*s,.78,.78,.43,GOLD,BRASS,'skirting',n=7)
            g.disk(p+Z*s*.38,Z*s,.47,.47,.28,RUBY,SILK,'skirting',n=7)
        # Gilded lower volutes cut away from the wheels around a central rosette.
        for face in SIDES:
            p = V((s*2,10,18.1*face))
            g.tube(bez(p,p+X*s*7-Y*7,p+X*s*9+Y*3,p+X*s*13+Y*2,n=10),
                   .91,BURGUNDY,WOOD,6,'scroll')
            g.tube(bez(p,p+X*s*6-Y*6,p+X*s*11+Y*4,p+X*s*14+Y*3,n=10),
                   .24,GOLD,BRASS,5,'gilt scroll')
        g.bloom((0,9.45,18.3*s),(0,-.15,s),3.65,True)
    for j in range(13):
        a = -39+j*6
        y = lambda x: 20.+2.4*(x/39.)**2
        cloth(g,(a,y(a),20.9),(a+6,y(a+6),20.9),5.3+j%2,
              [RUBY,GOLD,JADE,COBALT,SCARLET][j%5],1 if j%2 else -1)
    for s in SIDES:
        g.tube(bez((-39,22.5,s*20.9),(-20,19.23,s*20.9),(20,19.23,s*20.9),
                   (39,22.5,s*20.9),n=15),.31,HONEY,WOOD,6,'hawser')
        for k in SIDES:
            g.tube([(s*39,17.,15.8*k),(s*39,23.,20.9*k)],.68,OAK,WOOD,7,'rail')
            g.disk((s*39,23.,k*20.9),Y,.92,.92,1.2,GOLD,BRASS,n=8)


def basket(g, center, width, depth, h):
    x,y,z = center
    g.tiers([(x,y,z,width*.73,depth*.73),(x,y+h*.78,z,width*.95,depth*.95),
             (x,y+h,z,width,depth)],20,[BURNT,OAK,HONEY],WOOD,'basket')
    for row in range(5):
        cord = []
        t = .14+.20*row
        for i in range(41):
            a = i*tau/40.
            r = .758+.27*t+(.02 if (i+row)%2 else -.01)
            cord.append((x+width*r*cos(a),y+t*h,z+depth*r*sin(a)))
        g.tube(cord,.085*h,('d27b3f',HONEY,'f6ca62')[row%3],WOOD,4,'wicker')
    for j in range(16):
        a = j*tau/16.
        g.tube([(x+width*r*cos(a),y+h*t,z+depth*r*sin(a)) for t,r in
                ((.03,.76),(.47,.86),(1.,1.04))],.042*h,'ebaf55',WOOD,5,'stake')


def fruit(g, s):
    # Pears and russet apples, stacked in two baskets on the sideboard.
    basket(g,(27*s,17.2,3.4),11.2,9.3,7.6)
    for row in range(3):
        n, r = ((11,7.96),(7,4.76),(3,2.23))[row]
        for j in range(n):
            a = j*tau/n+row*.45
            x,y,z = 27*s+cos(a)*r,25.+row*2.88+.56*sin(5.*a),3.4+sin(a)*r*.87
            pear = (j+row)%4==0
            col = ('ff4335','ac111f','ffa623','bdde36')[(j+2*row+s)%4] if not pear else 'adcd2a'
            g.tiers([(x,y-1.65,z,.85,.81),(x,y-.75,z,2.15,2.12),(x,y+.52,z,2.17,2.08),
                     (x+.15,y+1.5,z,.89 if pear else 1.73,1.33 if pear else 1.72),
                     (x+.34,y+(2.47 if pear else 1.87),z,.45,.43)],
                    8,[tone(col,.56),tone(col,.8),col,tone(col,1.2),tone(col,.86)],
                    FLEECE,'harvest',smooth=True)
            g.tube([(x+.34,y+1.6,z),(x+.7,y+2.89,z)],.152,BARK,WOOD,4,'stem')
            if j%2==0:
                g.leaf((x+.59,y+2.3,z),(cos(a)*1.65,1.13,sin(a)*1.66),.64,LEAF,LIME)
    for j in range(6):
        p = (s*(18.4+3.9*j),20.27+1.75*sin(j*2.14),15.84)
        g.bloom(p,(.09*s,.3*sin(j),1.),2.32,j%3==0)
        g.leaf(p,(s*(-2. if j%2 else 2.),3.7,1.),1.1,LEAF,LIME)


def horn(g, s):
    # The spiral tapers while it swings forward, with gilded collars around
    # every second growth segment. Each curve has a dark and a lit flank.
    path, widths = [], []
    for j in range(47):
        t = j/46.
        a = pi*.96-t*2.49*pi
        r = 11.94-10.15*t
        path.append(V((s*(17.7+cos(a)*r),55.7+sin(a)*r,4.67+t*9.02)))
        widths.append(3.85*(1.-t)**.73+.13)
    g.tube(path,widths,lambda j,i,p:tone(blend(BURNT,GOLD,j/46.),.88+.28*sin(i*tau/12.)),
           BRASS,12,'spiralled horn')
    for j in range(3,44,3):
        axis = (path[j+1]-path[j-1]).normalized()
        r = widths[j]
        w = .182*r
        g.tube([path[j]-axis*w,path[j],path[j]+axis*w],[r*1.07,r*1.14,r*1.03],
               SUN if j%2 else HONEY,BRASS,12,'fluted growth ring')


def ram(g):
    basket(g,(0,15.,.12),17.83,14.2,9.)
    g.tiers([(0,21.,-.4,10.,9.7),(0,24.,-.95,15.,14.2),(0,30.,-1.68,16.26,14.88),
             (0,35.,-1.4,14.8,13.),(0,41.,-.81,11.94,10.87),(0,46.,0,9.8,7.9)],
            21,[SHADE,CREAM,MILK,MILK,CREAM,SHADE],FLEECE,'rolled wool',rough=.05,smooth=True)
    for row in range(3):
        for j in range(14):
            a = tau*(j+.5*row)/14
            g.plum(((13.8-row*1.03)*cos(a),26.+row*4.84+.7*cos(3*a),
                    (12.33-row*.83)*sin(a)-1.02),(3.91,3.45,3.86),
                   CREAM if j%4==2 else MILK,'fleece curl',n=8,rows=5)
    for s in SIDES:
        g.plum((s*9.3,29.91,12.39),(3.47,5.8,3.64),CREAM,'sleeve',n=10,rake=1.23*s)
        g.tiers([(s*8.8,21.6,15.27,2.88,2.95),(s*8.95,22.45,15.05,3.51,3.13),
                 (s*9.46,26.97,13.5,2.72,2.38)],10,[INK,HOOVES,BARK],FLEECE,'hoof',smooth=True)
        g.tube([(s*8.8,21.73,18.24),(s*9.,24.54,17.87)],[.24,.06],INK,FLEECE,5,'hoof notch')
        horn(g,s)
    # Broad, sculpted, tapering cheek silhouette beneath a piled fringe.
    g.tiers([(0,37.48,6.4,3.9,3.81),(0,39.3,6.,8.5,7.3),(0,43.1,4.42,11.64,9.48),
             (0,47.97,3.04,13.93,12.3),(0,54.25,2.1,14.42,13.42),
             (0,59.47,1.62,13.57,11.4),(0,63.4,1.14,10.,9.),(0,65.,1.13,6.,5.)],
            25,[SHADE,APRICOT,'ffdcad',CREAM,'ffe8b8',CREAM,MILK,CREAM],
            FLEECE,'carved cheeks',smooth=True)
    for s in SIDES:
        # A pink inner ear droops away from the outer curls.
        g.tube([(s*10.69,50.,4.6),(s*14.75,48.67,6.7),(s*19.43,45.5,7.62),
                (s*22.67,45.9,8.9)],[2.24,3.88,2.66,.3],CREAM,FLEECE,9,'ear',wide=.67)
        g.tube([(s*13.,49.9,8.4),(s*16.13,47.9,9.04),(s*19.19,46.04,9.46),
                (s*21.15,46.06,9.47)],[.29,2.13,1.55,.11],ROSE,FLEECE,8,'ear lining',wide=.48)
        g.plum((s*6.3,51.14,13.71),(2.96,3.55,1.51),INK,'eye',n=14,rows=8,rake=s*.33)
        g.disk((s*6.22,50.95,15.19),Z,2.09,2.79,.64,'176176',FLEECE,'iris',n=15)
        g.disk((s*6.12,51.31,15.87),Z,1.69,2.11,.48,INK,FLEECE,'pupil',n=14)
        g.disk((s*6.16-.65,52.37,16.37),Z,.7,.73,.19,MILK,FLEECE,'eye glint',n=10)
        g.disk((s*6.24+.59,50.76,16.33),Z,.26,.24,.13,SKY,FLEECE,'eye glint',n=7)
        g.plum((s*7.6,46.82,13.47),(2.32,.98,.5),'ff9574','rouge',n=10)
        g.tube(bez((s*4.1,56.59,14.),(s*5.,57.82,13.72),(s*7.61,58.26,12.74),
                   (s*8.8,56.5,11.69),n=7),[.13,.24,.37,.43,.42,.34,.25,.09],
               OAK,FLEECE,6,'arched brow')
    for row in range(2):
        for i in range(10):
            a = tau*(i+.6*row)/10
            g.plum(((11.63-3.52*row)*cos(a),59.37+5.1*row+sin(a*3.),
                    2.08+(10.07-3.4*row)*sin(a)),(4.96,4.35,4.73),
                    MILK if i%3 else CREAM,'boucle',n=11,rows=7)
    g.plum((0,63.,.37),(9.3,6.81,8.7),CREAM,'wool crown',n=14,rows=7)
    g.plum((.5,66.54,5.4),(5.77,5.12,5.04),MILK,'forelock',n=12,rows=6,rake=1.5)
    for s in SIDES:
        g.plum((s*2.52,44.75,14.79),(4.33,3.55,3.56),'ffe2bb','muzzle',n=12,rows=7)
        g.tube(bez((0,44.14,18.),(s*1.3,42.06,18.35),(s*3.5,42.65,18.04),
                   (s*4.55,44.21,17.94),n=7),[.25,.24,.22,.25,.22,.19,.16,.08],
               HOOVES,FLEECE,6,'smile')
    g.tiers([(0,44.51,18.41,.47,.28),(0,46.22,18.41,2.43,1.52),
             (0,47.18,18.33,2.19,1.35),(0,47.55,18.,1.28,.75)],12,
            [HOOVES,'c84f55',ROSE,'fdb893'],FLEECE,'heart nose',smooth=True)
    # Wood-cut sheaf shimmer at the crest and a bell necklace of blue flowers.
    for j in range(-2,3):
        g.leaf((.61*j,67.44,4.41),(j*2.92,7.34-abs(j)*1.35,-.26),
               1.15,HONEY,SUN,name='flower crown')
    g.tube([(15.3*cos(a),39.16-1.59*sin(a),1.87+14.1*sin(a))
            for a in (tau*j/32 for j in range(33))],1.91,JADE,SILK,7,'garland')
    for i in range(21):
        a = tau*i/21
        p = V((16.24*cos(a),39.42-1.93*sin(a),1.93+15.4*sin(a)))
        g.bloom(p,(cos(a),.26,sin(a)),3.06+.44*sin(3*a),i%4==0)
        g.leaf(p,(3.49*sin(a),-3.9,-3.49*cos(a)),1.5,JADE,LIME,V((cos(a),0,sin(a))))
    g.tiers([(0,27.5,17.1,3.55,3.18),(0,28.12,17.1,3.9,3.72),
             (0,29.7,17.1,3.05,2.92),(0,33.38,17.1,2.53,2.41),(0,34.2,17.1,.87,.87)],
            14,[BURNT,SUN,HONEY,GOLD,SUN],BRASS,'clapper bell')
    g.plum((0,27.21,17.1),(1.45,1.25,1.43),BURNT,'clapper',mat=BRASS)
    g.tube([(0,33.7,17.1),(0,38.21,16.71)],.73,GILT,BRASS,8,'clasp')


def sheaf(g, s):
    # Two upright bundles frame the horns, taller behind the carriage.
    for i in range(9):
        x = (i%3)-1
        y = (i//3)-1
        p = V((s*(31.7+1.9*x),18.3,-8.54+2.7*y))
        q = V((s*(33.5+4.51*x),46.64+4.3*cos(i*2.01),-10.4+5.32*y))
        axis = V((s*.17*x,1.,y*.17)).normalized()
        g.tube([p,(p+q)*.5-X*x*s*1.73,q,q+axis*8.56],
               [.72,.57,.43,.19],HONEY,WOOD,6,'stalk')
        for k in range(6):
            t = V((s*(1 if k%2 else -1),1.,.44*sin(i+k)))
            pt = q+axis*(k*1.31)
            g.leaf(pt,t*2.29,1.11,GILT,SUN,name='wheat head')
            if k>=3:
                g.tube([pt+t*2.,pt+t*2.7+axis*2.9],[.15,.04],GOLD,BRASS,4,'awn')
        g.leaf(p+Y*(11.+i%3),(s*3.97*x,8.76,4.14),1.55,LEAF,LIME)
    for h, c in ((29.,RUBY),(30.32,SCARLET),(31.64,RUBY)):
        g.tube([(s*32.1+4.16*cos(a),h,-9.51+5.1*sin(a))
                for a in (j*tau/18 for j in range(19))],.89,c,SILK,5,'sash')


def harvest(g):
    cart(g)
    ram(g)
    for s in SIDES:
        fruit(g,s)
        sheaf(g,s)


def sheep(g):
    g.tiers([(0,.98,0,.73,1.26),(0,1.31,0,1.27,1.91),(0,2.23,-.17,1.51,2.12),
             (0,3.02,-.2,1.11,1.75),(0,3.35,-.33,.6,.95)],11,
            [SHADE,CREAM,MILK,CREAM,MILK],WOOD,'wool',rough=.09,smooth=True)
    for s in SIDES:
        for k in SIDES:
            g.tiers([(.81*s,0,1.13*k,.18,.24),(.81*s,.26,1.11*k,.23,.25),
                     (.78*s,.36,1.12*k,.2,.22),(.76*s,1.52,1.13*k,.36,.34)],
                    6,[INK,HOOVES,BARK,BARK],WOOD,'feet')
        g.plum((s*1.13,1.94,-.52),(.55,.74,1.1),CREAM,'side curl',n=6,rows=4,mat=WOOD)
        g.plum((s*1.17,2.81,1.82),(.59,.24,.35),HOOVES,'ear',n=6,rows=4,mat=WOOD,rake=.29*s)
    g.tiers([(0,1.62,2.38,.47,.44),(0,2.24,2.26,.84,.78),
             (0,2.94,1.97,1.,.85),(0,3.52,1.69,.61,.53)],10,
            [HOOVES,'573335',BARK,INK],WOOD,'face',smooth=True)
    for s in SIDES:
        g.plum((s*.49,2.62,2.76),(.14,.17,.12),INK,'eye',n=5,rows=3,mat=WOOD)
        g.plum((s*.49,2.69,2.83),(.061,.063,.072),MILK,'pupil',n=4,rows=3,mat=WOOD)
        g.plum((s*.49,3.29,1.83),(.63,.49,.71),CREAM,'forelock',n=7,rows=4,mat=WOOD)
    g.plum((0,3.42,2.09),(.69,.58,.73),MILK,'forelock',n=8,rows=4,mat=WOOD)
    g.plum((0,2.01,2.97),(.34,.19,.18),ROSE,'nose',n=6,rows=4,mat=WOOD)
    g.plum((0,2.33,-2.03),(.45,.59,.44),CREAM,'tail',n=7,rows=4,mat=WOOD)
    g.tiers([(0,1.33,1.54,.8,.67),(0,1.64,1.49,1.05,.71)],9,RUBY,WOOD,'ribbon')
    g.tiers([(0,.94,2.11,.31,.29),(0,1.54,2.11,.13,.11)],7,GOLD,WOOD,'bell')


def hay(g):
    # Loosely gathered rick with the split ends left visible below the rope.
    g.tiers([(0,0,0,4.13,3.69),(0,1.44,-.09,4.96,3.94),(.24,3.49,-.04,4.48,3.58),
             (.2,5.29,.19,3.71,3.16),(.34,6.55,.09,2.08,1.99),(.3,7.,.12,.76,.84)],
            16,[OAK,HONEY,'dc882d',GOLD,'ffe378',SUN],WOOD,'rick',rough=.08)
    for i in range(23):
        a = tau*i/23
        g.tube([(r*cos(a),h,.81*r*sin(a)) for h,r in
                ((.24+.64*sin(i*4.)**2,4.57),(1.78,4.87),(3.58,4.32),(5.2,3.71),(6.87,1.03))],
               [.16,.25,.21,.27,.09],GOLD if i%2 else HONEY,WOOD,4,'straw')
    for h,r in ((3.7,4.73),(4.06,4.53)):
        g.tube([(r*cos(a),h+.13*sin(a*3.),r*.81*sin(a)) for a in (i*tau/20 for i in range(21))],
               .16,BARK,WOOD,4,'twine')


def shepherd(g):
    for s in SIDES:
        g.tiers([(s*.38,0,.16,.31,.52),(s*.4,.34,.13,.28,.49),
                 (s*.41,.54,0,.23,.32),(s*.34,2.,0,.23,.3)],
                7,[INK,BARK,OAK,HOOVES],WOOD,'boots')
    g.tiers([(0,1.07,0,.94,.66),(.02,1.26,0,1.,.73),(0,2.35,0,.61,.53),
             (0,3.36,0,.87,.62),(0,3.65,0,.48,.45)],10,
            [BURNT,GOLD,SEA,JADE,GOLD],WOOD,'coat')
    g.plum((0,4.1,.02),(.62,.76,.65),APRICOT,'face',n=10,rows=6,mat=WOOD)
    g.tiers([(0,3.87,.08,.66,.66),(0,3.67,.06,.87,.83),(0,3.51,.11,.86,.71)],
            9,[SCARLET,RUBY,BURGUNDY],WOOD,'scarf')
    for s in SIDES:
        g.plum((s*.26,4.19,.631),(.072,.107,.07),INK,'eye',n=5,rows=4,mat=WOOD)
        g.tube([(s*.62,3.39,0),(s*.95,2.75,.29),(s*1.28,3.01 if s>0 else 2.29,.54)],
               [.37,.3,.25],SEA,WOOD,7,'sleeve')
        g.plum((s*1.34,3.14 if s>0 else 2.24,.59),(.22,.29,.22),APRICOT,
               'hand',n=6,rows=4,mat=WOOD)
    g.tiers([(0,4.51,0,1.07,.98),(0,4.62,0,1.11,1.02),(0,4.68,0,.65,.69),
             (0,4.89,0,.6,.64),(-.12,5.19,0,.45,.44)],12,
            [OAK,GOLD,RUBY,RUBY,SUN],WOOD,'straw hat')
    g.tube([(1.59,0.,.64),(1.36,3.06,.62)] + [
        (.98+.4*cos(j*.33),5.37+.49*sin(j*.33),.59) for j in range(13)],
        .092,OAK,WOOD,6,'crook')
    g.tube([(-.7,4.87,-.08),(-1.12,5.21,-.24),(-1.63,5.56,-.25)],
           [.08,.19,.016],SCARLET,WOOD,5,'feather',wide=.5)
    g.tube([(-.68,3.33,.46),(.33,2.52,.64),(.84,2.32,.44)],.087,BARK,WOOD,5,'strap')
    g.plum((.64,2.14,.43),(.53,.39,.31),OAK,'bag',n=8,rows=4,mat=WOOD)


def export(name, sculpt, size, mats, offset):
    g = Carver(name)
    sculpt(g)
    # Fit exact production envelopes, including rolled cloth and ribbon tips.
    # The Blender file is a parade lineup, while the GLBs share a ground pivot.
    lo = [min(p[i] for p in g.vertices) for i in range(3)]
    hi = [max(p[i] for p in g.vertices) for i in range(3)]
    center = ((lo[0]+hi[0])/2, (lo[1]+hi[1])/2, lo[2])
    scale = [length/(b-a) for length,a,b in zip((size[0],size[2],size[1]),lo,hi)]
    g.vertices = [tuple((coord-mid)*m for coord,mid,m in zip(p,center,scale))
                  for p in g.vertices]
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    triangles = sum(len(f)-2 for f in g.faces)
    if name=='sheep':
        assert triangles < 1400, triangles
    obj = g.finish([mats[i] for i in used],release_geometry=True)
    g.pigment.clear()
    path = ART / (name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as stream:
        magic, ver, length, n, fmt = struct.unpack('<4sIII4s', stream.read(20))
        assert (magic,ver,length,fmt)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(stream.read(n))
    prims = doc['meshes'][0]['primitives']
    assert len(prims)==len(used)
    assert sum(doc['accessors'][p['indices']]['count'] for p in prims)==triangles*3
    attrs = [doc['accessors'][p['attributes']['POSITION']] for p in prims]
    lower = [min(col['min'][i] for col in attrs) for i in range(3)]
    upper = [max(col['max'][i] for col in attrs) for i in range(3)]
    assert abs(lower[1]) < .0001
    assert all(abs(upper[i]-lower[i]-size[i])<.001 for i in range(3))
    obj.location.x = offset
    print('PASS',name,triangles,'triangles',lower,upper,flush=True)
    return dict(file=path.name,bytes=length,min=lower,max=upper,parts=dict(g.parts),
                triangles=triangles,draws=len(prims))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    mats = [material('Apricot and cedar',.79),material('Polished brass',.29,.48),
            material('Milk enamel',.58),material('Dyed cloth and petals',.74)]
    records = [export(name,func,dimensions,mats,x) for name,func,dimensions,x in (
        ('float',harvest,(83.,75.,47.),0.),('sheep',sheep,(3.5,3.7,5.),51.),
        ('hay',hay,(10.,7.,8.),61.),('shepherd',shepherd,(3.4,6.,2.4),70.))]
    assert sum(row['triangles'] for row in records)<110000
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meadow_harvest.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(records,indent=2),encoding='utf-8')


if __name__ == '__main__':
    build()
