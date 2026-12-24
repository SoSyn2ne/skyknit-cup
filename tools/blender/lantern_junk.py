"""Wedding ferry and lantern parade flagship for the Moonlit City.

Both vessels float at Y=0, facing +Z. Painted carved wood, sewn sails,
reed lattice and lantern paper are solids with no external images.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, ROOT, V, X, Y, Z, bez, material, inspect, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/lantern"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/lantern_junk"
WOOD, GOLD, LAMP, SILK, RUBY = range(5)
SIDES = (-1,1)
INK, OXIDE, IRON, TIN = "191a35", "202a44", "345273", "5989a0"
WALNUT, OAK, CEDAR, CANE = "4b2633", "824229", "ba6135", "e7ab62"
BRONZE, AMBER, SUN, MOON = "ab5425", "f8a533", "ffe17e", "fff4d6"
PINE, JADE, GREEN, AQUA = "09515b", "068e89", "23bc9e", "83f7e2"
WINE, RED, CORAL, BLUSH = "7c173b", "d71c44", "ff625c", "ffb7ca"


class Yard(Carving):
    def box(self,x,y,z,w,h,d,c,mat=WOOD,part="joinery"):
        self.piece([[(x+a*w,y+b*h,k) for a,b in
                     ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
                    for k in (z-.5*d,z+.5*d)],c,mat,part)

    def beam(self,a,b,w,d,c,mat=WOOD,part="timber"):
        a,b = V(a),V(b)
        axis = (b-a).normalized()
        u = axis.cross(Z if abs(axis.z)<.96 else X).normalized()
        v = axis.cross(u)
        self.piece([[p+w*i*u+d*j*v for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
                    for p in (a,b)],c,mat,part)

    def vase(self,x,y,z,k,profile,n,mat,part):
        self.tiers([(x,y+k*h,z,k*r,k*r) for h,r,_ in profile],n,
                   [c for _,_,c in profile],mat,part,smooth=True)

    def drop(self,x,y,z,k=1.):
        self.vase(x,y,z,k,[(-1.8,.22,RED),(-1.71,.29,CORAL),(-.62,.15,RED),
                           (-.43,.18,WINE),(-.24,.17,AMBER),(-.15,.26,RED),(0,.08,SUN)],
                  7,SILK,"silk pendants")

    def paper(self,x,y,z,k=1.,rose=False,fringe=True):
        # Centered round candle lantern, with shade, cage wires and tassel.
        self.vase(x,y,z,k,[(-.98,.43,AMBER),(-.59,.76,CORAL if rose else SUN),
                           (.17,.82,BLUSH if rose else MOON),(.8,.62,RED if rose else SUN),
                           (.98,.41,AMBER)],10,RUBY if rose else LAMP,"silk globe")
        for sy in SIDES:
            self.tube([(x,y+sy*.93*k,z),(x,y+sy*1.12*k,z)],.5*k,
                      AMBER,GOLD,n=8,detail="lantern collar")
        for j in range(5):
            a = j*tau/5
            self.tube([(x+k*r*cos(a),y+k*h,z+k*r*sin(a))
                       for r,h in ((.45,-.95),(.78,-.58),(.84,.17),(.64,.8),(.41,.95))],
                      k*.035,BRONZE,GOLD,n=4,detail="wick cage")
        if fringe:
            self.drop(x,y-1.09*k,z,k*.76)

    def petal(self,p,q,wide,normal,width,color,mat=SILK):
        a,b,u,v = map(V,(p,q,wide,normal))
        self.piece([[(1.-t)*a+t*b+u*(i*w*width)+v*((j*w+lift)*width)
                     for i,j in ((-1.,0),(-.34,.31),(.34,.31),(1.,0),(0.,-.18))]
                    for t,w,lift in ((0,.1,0),(.62,1.,.48),(.81,.86,.33),(1.,.12,.02))],
                   lambda j,i,p:tone(color,(.64,1.02,1.27,1.11)[j]),mat,"embroidered petal")

    def bloom(self,p,u,v,r,color=BLUSH,n=5):
        o,a,b = map(V,(p,u,v))
        normal = a.cross(b).normalized()
        for j in range(n):
            t = tau*j/n
            self.petal(o,o+(a*cos(t)+b*sin(t))*r,a*sin(t)-b*cos(t),normal,r*.35,color)
        self.disk(o+normal*.09*r,normal,.254*r,.254*r,r*.21,SUN,GOLD,n=7)


def hull(g,stations,large):
    # Each station is chainage, half breadth, elevation of the sheer line.
    # The multiple chines flare into a swept prow. The strakes follow this
    # curve continuously, including the offset of each end above the water.
    depth = 5. if large else 1.48
    cross = [(-.45,-1.),(.45,-1.),(.74,-.62),(.86,-.12),(.98,.61),(1.,1.),
             (-1.,1.),(-.98,.61),(-.86,-.12),(-.74,-.62)]
    g.piece([[(width*u,(depth if v<0 else eave)*v,z) for u,v in cross]
             for z,width,eave in stations],
            lambda j,i,p:(INK,INK,WALNUT,OXIDE if large else OAK,RED if large else CEDAR,
                          OAK,OAK,RED if large else CEDAR,OXIDE if large else OAK,WALNUT)[i],
            WOOD,"built-up hull")
    for side in SIDES:
        for h,u,c in ((.08,.9,BRONZE),(.61,.98,AMBER),(.82,.996,WALNUT),(1.,1.,CANE)):
            g.tube([(w*u*side,h*y,z) for z,w,y in stations],
                   (.23 if large else .081)*(1.35 if h==1. else 1.),c,
                   GOLD if c==AMBER else WOOD,n=6,detail="rub rail")
        for z,w,eave in stations[1:-1]:
            g.beam((w*.9*side,.12*eave,z),(w*side,eave,z),
                   .39 if large else .141,.46 if large else .143,WALNUT,part="ribs")
            g.disk((w*.984*side,eave*.7,z),side*X,
                   .36 if large else .095,.36 if large else .095,
                   .38 if large else .147,AMBER,GOLD,n=6)


def parasol(g):
    x,z = .32,-2.4
    g.tube([(x,1.38,z),(x,12.63,z)],.15,AMBER,n=9,detail="parasol staff")
    g.vase(x,12.3,z,1.,[(0,.44,WINE),(.13,.39,AMBER),(.24,.19,BRONZE),
                        (.4,.27,AMBER),(.61,.22,SUN),(.78,.049,AMBER)],10,GOLD,"finial")
    for i in range(20):
        a,b = i*tau/20,(i+1)*tau/20
        m = (a+b)/2
        # Each gore carries a separate fold down to its drooping hem.
        g.piece([[(x+r*cos(t),h+k,z+r*sin(t)) for t,k in
                  ((a,-.062),(m,-.05-dip),(b,-.062),(b,0.),(m,.01-dip),(a,0.))]
                 for r,h,dip in ((.24,12.42,0.),(1.47,12.02,.02),
                                 (3.45,10.99,.066),(4.,10.51,.084))],
                lambda j,k,p:tone(WINE if i%2 else RED,(.74,.98,1.11,.87)[j]),
                SILK,"silk parasol")
        g.tube([(x+r*cos(a),h,z+r*sin(a)) for r,h in
                ((.22,12.43),(1.47,12.01),(3.46,10.99),(4.1,10.45))],
               .048,AMBER,n=5,detail="bamboo rib")
        g.tube([(x,9.26,z),(x+2.27*cos(a),11.55,z+2.27*sin(a))],
               .048,CANE,WOOD,n=5,detail="stretcher")
        g.piece([[(x+r*cos(t),y,z+r*sin(t)) for r,y in
                  ((3.94,10.51),(4.03,10.51),(4.03,10.-d),(3.94,10.-d))]
                 for t,d in ((a,0.),(m,.14),(b,0.))],
                lambda j,k,p:AMBER if k>1 else RED,SILK,"scalloped silk")
        if i%2==0:
            g.drop(x+4.*cos(a),10.1,z+4.*sin(a),.41)
        if i%4==0:
            g.bloom((x+2.71*cos(m),11.41,z+2.71*sin(m)),(-sin(m),0.,cos(m)),
                    (.88*cos(m),-.47,.88*sin(m)),.57,MOON)


def fan(g):
    # Accordion-folded bridal fan, opened towards the bow.
    x,y,z = -.2,3.32,-5.29
    for i in range(18):
        a = pi*(.08+.84*i/18)
        b = a+pi*.84/18
        dz = .095*(-1)**i
        for r0,r1,c in ((1.32,1.51,AMBER),(1.5,2.68,BLUSH if i%2 else MOON),
                        (2.67,2.86,RED),(2.85,2.98,SUN)):
            g.piece([[(x+r*cos(t),y+r*sin(t),z+d+off) for t,d,off in
                      ((a,dz,0),(b,-dz,0),(b,-dz,.045),(a,dz,.045))]
                     for r in (r0,r1)],c,SILK,"folded silk fan")
        g.tube([(x+.17*cos(a),y+.17*sin(a),z),(x+2.97*cos(a),y+2.97*sin(a),z+dz)],
               [.079,.021],BRONZE,n=4,detail="bamboo splint")
    g.disk((x,y,z+.08),Z,.28,.28,.24,SUN,GOLD,n=9)
    for x1,y1,r in ((-.82,5.52,.41),(.57,5.03,.28),(1.51,4.62,.32)):
        g.bloom((x1,y1,z+.17),X,Y,r,RED)


def punt(g):
    stations = [(-14.26,1.18,2.61),(-12.4,2.38,2.02),(-10.14,3.23,1.72),
                (-6.,3.83,1.47),(-2.,3.99,1.43),(2.,4.,1.43),(6.,3.77,1.53),
                (10.1,2.98,1.78),(12.4,1.83,2.17),(14.33,.3,3.27)]
    hull(g,stations,False)
    for i in range(18):
        z = (i-8.5)*1.14
        g.box(0,1.72,z,6.47-.013*z*z,.27,1.1,CEDAR if i%3 else OAK)
    for s in SIDES:
        rail = [(s*w*.977,y+1.21,z) for z,w,y in stations[1:-1]]
        g.tube(rail,.118,CANE,WOOD,n=6,detail="low rail")
        for x,y,z in rail:
            g.box(x,y-.58,z,.23,1.56,.22,OAK)
            g.disk((x,y+.13,z),Y,.17,.17,.17,AMBER,GOLD,n=7)
        g.box(0,2.16,s*5.71,5.69,.49,1.42,WINE)
        g.box(0,2.47,s*5.71,5.5,.29,1.31,RED,SILK)
        for j in range(3):
            g.box(0,2.34,s*5.71+.47*(j-1),5.59,.08,.041,AMBER,GOLD)
        g.tube([(-2.52,2.98,5.71*s),(2.52,2.98,5.71*s)],.55,RED,SILK,n=12,detail="bolster")
        for side in SIDES:
            g.disk((2.52*side,2.98,5.71*s),side*X,.52,.52,.09,AMBER,GOLD,n=9)
        x,z = s*3.45,-.8
        g.tube([(x,1.4,z),(x,8.54,z)],.11,OAK,WOOD,n=6,detail="candle stand")
        g.beam((x,8.38,z),(s*2.15,8.38,z),.16,.17,AMBER,GOLD)
        g.tube([(s*2.42,8.38,z),(s*2.42,7.76,z)],.056,BRONZE,n=4,detail="hanger")
        g.paper(s*2.42,6.87,z,.92,False)
        g.tube(bez((s*3.46,6.2,z),(s*3.99,3.46,2.),
                   (s*3.65,3.34,4.),(s*3.65,2.78,6.),n=9),.084,CANE,WOOD,n=5,detail="rope")
    g.tube([(-3.85,2.83,-11.79),(-3.35,3.71,9.75)],.116,AMBER,n=7,detail="sculling pole")
    for z in (-11.51,10.6):
        g.box(0,2.26,z,2.49,.56,1.93,WALNUT)
        g.box(0,3.61,z,1.88,2.33,1.61,SUN,LAMP)
        for h in (2.51,4.78):
            g.box(0,h,z,2.14,.19,1.92,OAK)
            g.box(0,h+.15,z,2.25,.12,2.01,AMBER,GOLD)
        for s in SIDES:
            for d in SIDES:
                g.box(.96*s,3.61,z+.8*d,.17,2.33,.16,OAK)
            g.bloom((0,3.62,z+.828*s),X*s,Y,.65,RED)
    g.vase(1.82,1.86,-7.97,1.,[(0.,.39,JADE),(.18,.44,SUN),(.64,.68,AQUA),
                                (1.03,.53,JADE),(1.49,.22,PINE),(1.62,.31,AMBER)],
           12,SILK,"celadon vase")
    for i in range(6):
        a = tau*i/6
        blossom = (1.82+.81*sin(a),4.91+.29*cos(3*a),-7.97+.82*cos(a))
        g.tube([(1.82,3.3,-7.97),blossom],.047,GREEN,WOOD,n=5,detail="plum sprig")
        g.bloom(blossom,(cos(a),0.,-sin(a)),(.5*sin(a),.86,.5*cos(a)),.41,BLUSH if i%2 else RED)
    parasol(g)
    fan(g)


def shell(t,z,d=0.):
    # The vault narrows at the ends. The forward cheek is drawn sharply
    # inward where it meets the carved head.
    sweep = (z/32.)**2
    w = 13.65-1.31*sweep-.014*max(0.,z-18.)**2
    h = 12.94-3.96*sweep
    return V(((w+d)*sin(t),9.52+.95*sweep+(h+d)*cos(t),z))


def armour(g):
    rings = []
    for k in range(26):
        z = -32.+k*2.48
        rings.append([shell(j*pi/24,z) for j in range(-12,13)])
    g.piece(rings,OXIDE,WOOD,"iron carapace",True)
    # Individually cambered plaques, cut from an offset hexagon net.
    for i in range(-6,7):
        for j in range(-5,6):
            z = (j+.5*(i%2))*5.31
            if z>29.:continue
            a = .224*i
            shade = (PINE,IRON,JADE,IRON,GREEN)[(i*7+3*j)%5]
            outline = [(.142*cos(tau*l/6),2.91*sin(tau*l/6)) for l in range(6)]
            g.piece([[shell(a+du*f,z+dv*f,d) for du,dv in outline]
                     for f,d in ((1.,-.12),(1.,.23),(.93,.28),(.81,.44),(.16,.58))],
                    lambda j,k,p:(OXIDE,BRONZE,AMBER,shade,tone(shade,1.38))[j],
                    GOLD,"hexagonal shield")
            normal = V((sin(a),cos(a),0.))
            p = shell(a,z,.52)
            g.tube([p,p+normal*.27,p+normal*(1.8 if i%2==0 else .84)],
                   [.44,.48,.063],AMBER if i%2==0 else TIN,n=6,detail="shield fin")
    for z in (-31.9,-24.1,-13.1,-3.21,5.41,15.,24.14,29.8):
        g.tube([shell(i*pi/36,z,.61) for i in range(-18,19)],.39,AMBER,n=7,detail="gilt arch")
        for s in SIDES:
            g.tube([shell(i*pi/28,z+s*.49,.56) for i in range(-14,15)],
                   .12,SUN,n=5,detail="gilt wire")
    for s in SIDES:
        for a,c in ((1.54,RED),(1.41,AMBER),(.15,BRONZE)):
            g.tube([shell(s*a,z,.73) for z in range(-32,31,2)],
                   .34 if a>1.5 else .22,c,n=6,detail="gilt stiffener")


def head(g):
    # The raised neck and eyebrows mirror the hooked eaves of the gate.
    g.tiers([(0,8,34,6.3,6.1),(0,12,35.4,5.81,6.31),(0,16.2,38.21,4.85,5.45),
             (0,20.3,40.55,4.95,5.34),(0,23.16,41.55,5.53,6.07),
             (0,26.44,41.99,6.16,6.28),(0,29.45,41.37,5.49,5.56),
             (0,31.25,40.75,3.35,3.55),(0,31.98,40.64,1.43,1.58)],
            22,[OXIDE,PINE,JADE,PINE,JADE,GREEN,JADE,PINE,AMBER],
            GOLD,"river dragon",smooth=True)
    g.tiers([(0,18.71,46.74,2.19,2.86),(0,19.41,46.86,3.15,4.84),
             (0,20.53,47.12,3.34,5.44),(0,20.89,47.18,3.21,5.05)],
            18,[AMBER,GREEN,BRONZE,WINE],GOLD,"lower jaw",smooth=True)
    g.tiers([(0,23.77,47.25,3.44,5.61),(0,24.06,47.42,3.88,5.93),
             (0,25.64,47.31,4.04,6.12),(0,27.38,46.92,3.15,4.48),
             (0,28.16,46.46,1.12,2.21)],
            20,[WINE,AMBER,JADE,GREEN,AMBER],GOLD,"snout",smooth=True)
    g.vase(0.,22.31,50.13,1.,[(-1.6,.51,AMBER),(-1.02,1.37,SUN),(0.,1.71,MOON),
                               (1.24,1.16,SUN),(1.63,.38,CORAL)],14,LAMP,"moon pearl")
    for row in range(5):
        y,z = 10.89+1.48*row,40.81+1.04*row
        g.tube([(3.88*sin(t),y-.82*cos(t),z-.98+1.39*cos(t))
                for t in (1.16*i/5 for i in range(-5,6))],
               .49,SUN if row%2==0 else AMBER,n=7,detail="throat scales")
    for s in SIDES:
        # Horns fork towards the mast. The gilded feathers sweep into a mane.
        g.tube([(s*2.79,29.,40.8),(s*4.26,32.6,39.33),(s*5.,33.81,37.25),
                (s*6.77,36.43,34.29),(s*7.12,38.,31.61)],
               [1.71,1.31,.91,.66,.065],AMBER,n=10,detail="antler")
        g.tube([(s*4.45,32.65,38.62),(s*5.05,35.15,38.08),(s*4.68,37.39,36.57)],
               [.94,.56,.052],SUN,n=8,detail="antler fork")
        for j in range(7):
            base = (s*(3.3+.45*sin(.9*j)),30.31-j*2.7,41.27-j*.92)
            tip = (s*(8.51+2.01*cos(j*1.9)),34.72-j*2.55,31.47-j*.96)
            g.petal(base,tip,(s*.28,.94,.18),(s*.91,-.16,.38),2.18,
                    CORAL if j%2 else AMBER,GOLD)
            g.petal((base[0]*1.17,base[1]+.26,base[2]+1.29),
                    (tip[0]*.87,tip[1]-1.,tip[2]+1.67),
                    (s*.27,.94,.18),(s*.92,-.12,.39),1.47,
                    SUN if j%2 else GREEN,GOLD)
        direction = V((.59*s,.04,.807)).normalized()
        eye = V((s*4.03,27.36,45.72))
        for distance,rx,ry,h,c,mat in ((-.56,2.46,2.08,.94,INK,WOOD),(.13,1.99,1.64,.74,AMBER,GOLD),
                                       (.69,1.6,1.26,.58,SUN,LAMP),(1.25,.56,1.,.29,INK,WOOD)):
            g.disk(eye+direction*distance,direction,rx,ry,h,c,mat,n=15)
        g.disk(eye+direction*1.46+V((s*.31,.46,0)),direction,.23,.24,.11,MOON,LAMP,n=8)
        g.tube(bez((s*1.2,27.76,47.88),(s*6.72,29.6,48.16),
                   (s*6.74,30.01,44.4),(s*8.64,32.52,40.67),n=9),
               [1.07,1.19,1.21,1.12,1.01,.92,.74,.62,.41,.08],AMBER,n=8,detail="brow")
        g.disk((s*1.86,26.26,52.31),(.29*s,.42,.85),1.13,.81,.87,BRONZE,GOLD,n=12)
        g.disk((s*2.,26.61,52.87),(.29*s,.42,.85),.71,.57,.31,INK,WOOD,n=10)
        for j in range(3):
            z = 50.69-j*1.62
            g.tube([(s*2.78,24.37,z),(s*2.57,23.31,z+.09),(s*2.23,22.12+j*.34,z+.44)],
                   [.46,.36,.05],MOON,SILK,n=8,detail="fang")
        g.tube(bez((s*2.61,24.73,51.89),(s*12.78,32.52,54.31),
                   (s*9.34,16.88,47.47),(s*15.86,21.65,40.02),n=17),
               [.41-.018*i for i in range(18)],SUN,n=7,detail="whisker")
        g.tube(bez((s*1.23,19.31,49.93),(s*1.68,16.22,52.13),
                   (s*7.35,17.91,50.03),(s*6.17,14.39,46.77),n=9),
               [.56-.056*i for i in range(10)],AMBER,n=7,detail="beard")
    for j in range(6):
        g.petal((0,29.-j*3.41,37.64-j*.96),(0,34.9-j*3.21,30.44-j*1.13),
                (0,.87,.49),X,2.01,SUN if j%2==0 else CORAL,GOLD)


def oars(g):
    for s in SIDES:
        for j in range(10):
            z = -31.+6.27*j
            x = 15.71-.00128*z*z-.002*max(0.,z-16.)**2
            g.tube([(s*(x-2.36),6.22,z+1.73),(s*(x+1.14),4.51,z),
                    (s*19.72,1.4,z-3.7)],.31,CANE,WOOD,n=7,detail="oar")
            g.piece([[(s*(u+a*.15),h+a*.24,t+z+b*w)
                      for a,b in ((-1.,-1.),(-1.,1.),(1.,1.),(1.,-1.))]
                     for u,h,t,w in ((19.07,1.94,-3.,.31),(19.67,1.22,-3.7,.92),
                                     (20.71,.12,-5.64,1.19),(20.81,-.49,-6.13,.88))],
                    lambda k,i,p:(OAK,CORAL,RED,AMBER)[k],WOOD,"sweep blade")
            g.disk((s*(x-.58),4.98,z),X*s,1.71,1.82,.69,BRONZE,GOLD,n=14)
            g.disk((s*x,4.98,z),X*s,1.32,1.35,.33,INK,WOOD,n=14)
            # The row of flame windows is staggered between the oars.
            if j!=9:
                g.disk((s*(x-.52),6.21,z+3.16),X*s,1.71,1.56,.74,AMBER,GOLD,n=12)
                g.disk((s*(x+.12),6.21,z+3.16),X*s,1.25,1.16,.41,CORAL,RUBY,n=12)
                for dz in (-.46,.46):
                    g.box(s*(x+.49),6.21,z+3.16+dz,.18,2.32,.17,WALNUT)
                g.box(s*(x+.49),6.21,z+3.16,.18,.14,2.61,WALNUT)
        rail = []
        for j in range(14):
            z = -34.+4.85*j
            x = 15.56-.00132*z*z-.0051*max(0.,z-16.)**2
            y = 12.03+.00111*z*z
            g.box(x*s,y-1.41,z,.49,3.22,.51,RED)
            g.disk((x*s,y+.16,z),Y,.48,.48,.59,SUN,GOLD,n=7)
            rail.append((x*s,y,z))
        for h,c in ((0.,AMBER),(-1.47,JADE)):
            g.tube([(x,y+h,z) for x,y,z in rail],.24,c,n=6,detail="gunwale")


def pennant(g,z,h,k,teal):
    def fold(u,v,d=0.):
        return V((.82*u+.42*sin(u*1.83)+d,h-1.-v+.61*sin(.47*u)+.059*u,
                  z-.74*u+.51*sin(u*1.32)+d))
    for i in range(2):
        rings = []
        for j in range(16):
            u = j*14.7*k/15
            w = (5.48-.74*j/15)*k
            cut = 3.21*k*max(0.,(j-10)/5)
            a = [fold(u-(cut if i else 0),w*.5*i,d) for d in (-.067,.067)]
            b = [fold(u-(0 if i else cut),w*.5*(i+1),d) for d in (-.067,.067)]
            rings.append(a+b[::-1])
        g.piece(rings,JADE if teal else RED,SILK,"swallowtail flag")
    for sign in SIDES:
        # Crescent and split-point star are applique on each side of the cloth.
        rings = []
        for j in range(19):
            t = j/18
            a = .53*pi+pi*t
            w = .087+.91*sin(pi*t)
            rings.append([fold((5.82+r*cos(a))*k,(2.71+r*sin(a))*k,d*sign)
                          for r,d in ((1.97,.05),(1.97,.21),(1.97-w,.21),(1.97-w,.05))])
        g.piece(rings,SUN,GOLD,"moon inlay")
        g.piece([[fold(k*(7.66+r*cos(t)),k*(2.79+r*sin(t)),d*sign)
                  for t,r in ((pi*i/4,1.52 if i%2==0 else .43) for i in range(8))]
                 for d in (.08,.23)],MOON,LAMP,"evening star")


def sail(g,z,front):
    h = 61.7 if front else 78.8
    k = .79 if front else 1.
    g.vase(0.,0.,z,1.,[(17.,1.41,WALNUT),(24.3,1.14,OAK),(25.12,1.16,AMBER),
                       (25.36,.86,BRONZE),(h-2.,.58,WALNUT),(h-.92,.62,AMBER),
                       (h-.2,.41,SUN),(h,.127,AMBER)],14,GOLD,"mast")
    pennant(g,z,h,k,not front)
    colors = (PINE,JADE,GREEN,AQUA) if front else (WINE,RED,CORAL,BLUSH)
    bottom = 27.48
    # Each batten follows the bulge of the wind-filled sail. Tuck the aft
    # corners back into the cloth where the halyards pick up the top spar.
    def cloth(u,v,offset=.0):
        angle = .39 if front else -.41
        reach = k*(18.86-2.76*v-.96*v*v)
        x = reach*u+(.31 if front else -.42)*v*v
        y = bottom+v*(h-10.3-bottom)+k*(1.4+.91*v)*u*u+2.09*u
        wind = 1.19+(1.-u*u)*k*(3.21+sin(v*pi*9)**2*.59)
        return V((x*cos(angle),y,z+x*sin(angle)+wind+offset))
    for row in range(9):
        for col in range(8):
            edge = []
            for j in range(6):
                v = (row+j/5)/9
                edge.append([cloth((col+i)*.25-1.,v,d) for i,d in
                             ((0,-.09),(.5,-.09),(1,-.09),(1,.09),(.5,.09),(0,.09))])
            trim = row in (0,8) or col in (0,7)
            g.piece(edge,lambda j,i,p:tone(colors[0 if trim else 1+col%2],
                                          .94+.106*sin(pi*j/5)),SILK,"battened canvas",True)
    for i in range(10):
        g.tube([cloth(j*.125,i/9.,.16) for j in range(-8,9)],
               .39 if i in (0,9) else .19,AMBER if i%3==0 else CANE,
               n=7,detail="bamboo batten")
    for s in SIDES:
        for a,c,r in ((1.,AMBER,.21),(.76,SUN,.094)):
            g.tube([cloth(a*s,j/27,.14) for j in range(28)],r,c,n=5,detail="sail piping")
        g.tube([cloth(s,1.),(0,h-6.8,z)],.15,CANE,WOOD,n=6,detail="head rope")
        g.tube([(0,h-6.41,z), (s*14.5,12.,z+(-11. if front else 11.))],
               .144,AMBER,WOOD,n=6,detail="shroud")
        g.tube([cloth(s,0.),(s*14.43,12.,z+(7. if front else -7.))],
               .19,CANE,WOOD,n=6,detail="sheet")
        for v in (.02,.67,.995):
            x,y,d = cloth(s,v,.12)
            g.drop(x,y,d,k*1.54)
    # Raised, hand sewn paired jade waves with a silk moon between them.
    def emblem(u,v,d):
        return cloth(u,.51+v*k*18.86/(h-10.3-bottom),d)
    for s in SIDES:
        ribbon = []
        for j in range(24):
            a = j/23
            u = s*(a*.65+.03)
            v = -.23-.14*cos(pi*(a-.5))+.13*sin(a*2.47*pi)
            width = .063+.09*sin(a*pi)
            ribbon.append([emblem(u,v+l*width,d) for l,d in
                           ((0,.18),(0,.36),(.53,.39),(1.,.36),(1.,.18))])
        g.piece(ribbon,SUN,GOLD,"applique wave")
        for i in range(3):
            spine = []
            for j in range(9):
                a = j/8
                u = s*(.22+a*(.51-.061*i))
                v = .032+.09*i+.17*a*a
                width = .009+.046*sin(a*pi)
                spine.append([emblem(u,v+l*width,d) for l,d in
                              ((-1.,.18),(-1.,.36),(1.,.36),(1.,.18))])
            g.piece(spine,MOON if i==2 else AMBER,GOLD,"gilt feathers")
    center = emblem(0,.091,.52)
    g.disk(center,Z,k*4.81,k*4.81,.56,AMBER,GOLD,n=24)
    g.disk(center+Z*.42,Z,k*4.32,k*4.32,.63,SUN if front else MOON,LAMP,n=24)
    g.bloom(center+Z*1.07,X,Y,k*3.97,RED if front else JADE,8)


def string_lights(g):
    for s in SIDES:
        # Light cables sag between a pair of short outrigger spars.
        for z,y in ((-13.,46.),(15.,40.)):
            g.tube([(0.,y,z-1.69),(s*17.9,y,z-1.69)],.23,AMBER,n=6,detail="yard")
            g.tube([(0.,y+5.72,z),(s*17.9,y,z-1.69)],.13,CANE,n=5,detail="yard stay")
        cable = bez((s*17.9,46.,-14.69),(s*18.41,30.3,-8.),
                    (s*17.31,29.75,7.12),(s*17.9,40.,13.31),n=16)
        g.tube(cable,.13,CANE,n=6,detail="lantern catenary")
        for j in range(1,16,2):
            x,y,z = cable[j]
            g.paper(x,y-1.26,z,1.17,j%4==3)
    g.tube([(0,20.,-51.),(0,72.,-13.),(0,56.,15.),(0,29.,33.)],.16,CANE,n=6,detail="stays")


def gallery(g):
    center = -41.4
    g.box(0.,11.27,center,25.39,2.63,18.44,WINE)
    g.box(0.,12.4,center,27.51,.75,19.2,AMBER,GOLD)
    g.box(0.,12.95,center,27.47,.69,19.02,PINE)
    g.box(0.,16.11,center,21.92,7.6,13.82,OAK)
    g.box(0.,18.61,center,23.02,6.13,14.36,MOON,LAMP)
    for s in SIDES:
        for h,c in ((14.29,JADE),(15.31,AMBER),(20.61,CEDAR),(21.38,PINE),(21.97,AMBER)):
            g.box(0,h,center+s*7.51,23.88,.41,.62,c)
            g.box(11.77*s,h,center,.56,.44,14.83,c)
        for i in range(7):
            x = (i-3)*3.82
            g.box(x,17.45,center+7.41*s,.59,8.29,.67,RED)
            for j in range(2 if i<6 else 0):
                g.box(x+(j+1)*1.27,18.09,center+7.25*s,.167,5.61,.26,OAK)
            if i<6:
                g.box(x+1.91,19.2,center+7.43*s,3.57,.19,.24,WALNUT)
                for d in SIDES:
                    g.beam((x+1.91,20.15,center+7.41*s),(x+1.91+d*1.01,19.16,center+7.41*s),
                           .21,.21,AMBER,GOLD)
                    g.beam((x+1.91,18.17,center+7.41*s),(x+1.91+d*1.01,19.16,center+7.41*s),
                           .21,.21,AMBER,GOLD)
        for i in range(11):
            z = center+(i-5)*1.45
            g.box(11.61*s,17.45,z,.51,8.41,.56 if i%5==0 else .22,RED if i%5==0 else OAK)
            g.box(13.37*s,14.61,z,.34,2.92,.32,RED)
        g.box(13.37*s,15.98,center,.45,.39,18.5,AMBER,GOLD)
        for j in range(3):
            g.paper(13.13*s,19.96,center+5.85*(j-1),1.07,j!=1)
    # Deep jade, upturned tiled eaves. Each strip converges into the ridge.
    def tile(u,v,s):
        return V((u*(14.47-3.38*v),22.94+4.41*v*v+2.29*u**4*(1.-.41*v),
                  center+s*(1.-v)*10.19))
    for s in SIDES:
        g.piece([[tile(i/8,j/8,s) for i in range(-8,9)] +
                 [tile(i/8,j/8,s)-Y*.46 for i in range(8,-9,-1)]
                 for j in range(9)],
                lambda j,i,p:JADE if i<17 else RED,WOOD,"swept eaves")
        for j in range(-15,16):
            u = j/15
            g.tube([tile(u,i/7,s) for i in range(8)],.24,IRON if j%2 else PINE,n=6,detail="tile roll")
            g.disk(tile(u,0,s),Z*s,.34,.34,.29,AMBER,GOLD,n=7)
        g.tube([tile(i/16,0,s)-Y*.5 for i in range(-16,17)],.32,AMBER,n=6,detail="golden eave")
    g.tube([tile(i/11,1.,1.)+Y*.32 for i in range(-11,12)],.51,GREEN,n=8,detail="ridge")
    g.bloom((0,23.36,-51.96),-X,Y,2.17,BLUSH,8)
    g.tube([(0,1.,-52.),(0,14.77,-52.)],.65,WALNUT,WOOD,n=8,detail="rudder stock")
    g.box(0.,1.8,-52.6,1.26,10.49,2.4,RED)


def turtle(g):
    stations = [(-51.5,7.,12.34),(-47.,12.,10.66),(-42.,14.,9.71),
                (-34.,14.66,9.56),(-27.,15.08,9.45),(-20.,15.47,9.29),
                (-13.,15.55,9.21),(-6.,15.66,9.14),(1.,15.73,9.15),
                (8.,15.64,9.13),(15.,15.41,9.21),(22.,14.95,9.45),
                (27.,14.31,9.64),(32.,12.91,9.96),(37.,9.57,10.87),(42.,1.2,13.03)]
    hull(g,stations,True)
    armour(g)
    oars(g)
    gallery(g)
    head(g)
    sail(g,-13.,False)
    sail(g,15.,True)
    string_lights(g)


def export(name,sculpt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Yard("Moonlit City "+name)
    sculpt(g)
    mats = [material("Camphor wood",.64,.06,(.026,.01,.005)),
            material("Gilded bronze",.31,.44,(.029,.014,.004)),
            material("Amber paper lantern",.45,.03,(1.,.38,.054)),
            material("Woven silk",.57,.03,(.036,.016,.018)),
            material("Scarlet lantern",.41,.04,(.99,.047,.048))]
    if name=="punt":
        mats.pop()
    triangles = sum(len(f)-2 for f in g.faces)
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/(name+".glb")
    painted_glb(obj,path)
    audit = inspect(path,g.parts)
    assert audit["triangles"]==triangles
    limits = ((-4.51,4.51),(-1.51,13.2),(-14.56,14.56)) if name=="punt" else (
        (-21.1,21.1),(-5.1,79.1),(-54.1,54.1))
    for (lo,hi),(a,b) in zip(audit["bounds"],limits):
        assert a<=lo<hi<=b,(a,lo,hi,b)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+".blend")))=={"FINISHED"}
    return audit


if __name__=="__main__":
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    summary = {"punt":export("punt",punt),"turtle":export("turtle",turtle)}
    count = sum(r["triangles"] for r in summary.values())
    assert count<=135000,count
    (QA/"glb-audit.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
    print("PASS wedding ferry and lantern parade",count,"triangles")
