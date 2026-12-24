"""Twin cloud dragons in the moon gate at Yeonhwa Quay.

Local metres, Y up. The centre of the submerged circle is (0,38,0).
Rebuild with tools/world_tour_blender.ps1 -Model lantern_jade.
"""

import json
from math import cos, pi, sin, tau
from pathlib import Path
import struct
import sys

import bpy
import bmesh
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, Carving, material, tone, blend, bez
from tour_paint import painted_glb

ART = ROOT/"godot/art/lantern"
QA = ROOT/"artifacts/grand-prix/world-tour/qa/lantern_jade"
SIDES = (-1, 1)
STONE, GOLD, LIGHT, JADE, IVORY, FIRE, ROSE = range(7)
INK, SHADOW, BLUE, DELFT = "091935","153553","235471","2774a4"
TIDE, EMERALD, LAGOON, FOAM = "0d5458","11867d","46bda0","85edd6"
MOON, SNOW, SEAFOAM, CELADON = "ebffe6","ffefd3","b4edd1","7ec39f"
GREY, GRANITE, LILAC = "798999","50586c","aca9bf"
BRONZE, COPPER, AMBER, SUN = "763b26","bc6e27","fbb334","ffea87"
WINE, VERMILION, CORAL, CREAM = "681931","f74c45","ff8070","ffda91"
R = 49.5
N = 160
BORE = 43./cos(pi/N)+.005


class Carver(Carving):
    def loop(self, rings, color, mat, name, smooth=False):
        # Close the sweep, reusing its ring of first vertices. No internal
        # end caps or overlapping faces at the bottom of the aperture.
        start, n = len(self.vertices), len(rings[0])
        self.piece(rings,color,mat,name,smooth)
        del self.faces[-2:]
        del self.materials[-2:]
        last = len(self.vertices)-n
        for j in range(n):
            k = (j+1)%n
            self.faces.append((last+j,last+k,start+k,start+j))
            self.materials.append((mat,smooth))

    def arc(self, profile, mat, name, n=N):
        stations = [[(r*sin(i*tau/n),38+r*cos(i*tau/n),z)
                     for r,z,c in profile] for i in range(n)]
        def streak(i,k,p):
            color = profile[k][2]
            if mat==LIGHT:
                return color
            u,v = tau*i/n,p.z
            return tone(color,.98+.082*sin(u*13+v*.22)+.07*cos(32*u+.7*sin(u*17)+v))
        self.loop(stations,streak,mat,name)

    def jewel(self, pos, radius, tint, mat, name, n=10):
        x,h,z = pos
        a,b,c = radius
        self.tiers([(x,h+b*sin(t),z,a*cos(t),c*cos(t))
                    for t in (-1.48,-.89,-.36,.18,.68,1.16,1.49)],
                   n,tint,mat,name,smooth=True)

    def whisk(self, points, w, tint, mat=GOLD, name="scroll", n=9, tip=.16):
        path = bez(*points,n=n)
        self.tube(path,[w*(1.-(1.-tip)*(j/n)**1.71) for j in range(n+1)],
                  tint,mat,5,name)

    def leaf(self, p, q, w, tint, mat, name, curve=.0):
        a,b = V(p),V(q)
        axis = b-a
        left = axis.cross(Z).normalized()
        rows = []
        for f,k in ((0,.12),(.33,1.),(.64,.75),(1.,.023)):
            c = a+axis*f+left*(sin(pi*f)*curve)
            rows.append([c+(left*u+Z*v)*w*k for u,v in
                         ((-1,0),(-.15,.62),(1,0),(0,-.35))])
        self.piece(rows,lambda j,i,p:tone(tint,(.56,1.41,.98,.68)[i]),mat,name)


def moon_ring(g):
    # Curved, chased stone with a recessed turquoise bed, a pair of luminosity
    # bands just inside the moulding and a broad pale chamfer facing the canal.
    face = [(BORE+.39,2.27,BLUE),(BORE,3.74,TIDE),(43.45,4.57,FOAM),(44.55,4.96,MOON),
            (45.03,4.91,SEAFOAM),(45.36,4.2,EMERALD),(45.94,4.13,BLUE),
            (46.32,4.66,FOAM),(46.86,4.59,CELADON),(47.08,3.74,TIDE),
            (51.91,3.74,EMERALD),(52.21,4.56,CELADON),(52.77,4.66,MOON),
            (53.41,4.07,EMERALD),(54.81,4.69,SEAFOAM),(55.64,4.23,FOAM),(56.,3.44,EMERALD)]
    g.arc(face+[(r,-z,c) for r,z,c in reversed(face)],JADE,"veined nephrite")
    for d in SIDES:
        def band(y,z,w,h,tint,mat,name):
            g.arc([(y-w,d*(z-h),tint),(y+w,d*(z-h),tint),
                   (y+w*.82,d*z,tint),(y-w*.79,d*z,tint)],mat,name)
        band(44.16,5.08,.46,.61,FOAM,LIGHT,"inner glow")
        band(55.08,4.8,.35,.63,SEAFOAM,LIGHT,"outer glow")
        band(45.93,4.73,.15,.68,AMBER,GOLD,"wire inlay")
    # Celadon fluting inside the gate reads at close range. The bore is
    # relieved in the first profile to make room for both stringers.
    for i in range(72):
        a = i*tau/72.
        def inset(p):
            u = a+p[0]/43.
            return V(((BORE+p[1])*sin(u),38+(BORE+p[1])*cos(u),p[2]))
        g.place = inset
        g.leaf((-1.33,.418,-.74),(1.33,.418,.74),.34,MOON,IVORY,"shell check")
    g.place = V


def cloud(g,x,y,z,s,d):
    # Narrow-tailed curling cloud with a second, smaller lobe.
    def p(u,v,k=0.):
        return (x+u*s,y+d*v*s,z+s*k)
    g.whisk([p(-4,-.5),p(-2.7,.46),p(-1.,-.86),p(.38,.54)],.59*s,LAGOON,JADE,"cloud tail",7)
    path = [p(.22+(.99-.8*t)*cos(tau*t-.5*pi),.7+(.99-.8*t)*sin(tau*t-.5*pi),.2)
            for t in (i/11 for i in range(12))]
    g.tube(path,.31*s,SEAFOAM,IVORY,5,"cloud curl")
    g.whisk([p(.62,.51),p(2.51,2.04),p(2.88,-.37),p(1.61,.41)],.42*s,FOAM,JADE,"cloud lobe",7)


def head(g):
    # The face turns toward the pearl. A flattened, flaring nose, separated
    # jaws and overlapping cheek tufts keep the profile legible against the sky.
    def jaw(data, color, label, n=12, mat=IVORY):
        rows = [[(x,y+h*cos(tau*i/n),z+d*sin(tau*i/n)) for i in range(n)]
                for x,y,z,h,d in data]
        g.piece(rows,lambda j,i,p:tone(color,.93+.18*cos(tau*i/n)+.05*sin(j*1.7)),mat,label,True)
    jaw([(6.03,.22,6.64,.4,.67),(6.65,.75,6.75,1.28,1.27),
         (8.69,.78,6.92,1.32,1.47),(10.9,.56,7.23,1.14,1.71),
         (12.6,.96,7.33,1.99,2.19),(14.95,.89,7.27,2.67,2.58),
         (17.7,.76,6.57,2.56,2.45),(20.16,.57,5.77,1.83,1.87),
         (21.4,.32,5.5,1.54,1.58)],SEAFOAM,"dragon muzzle",16)
    jaw([(7.06,-.73,6.86,.35,.84),(8.31,-.81,7.04,.71,1.34),
         (12.,-.91,7.4,.88,1.35),(14.82,-.42,7.4,1.09,1.72),
         (16.6,.04,7.62,.64,.71)],WINE,"lacquered maw",10,JADE)
    jaw([(6.63,-1.28,6.74,.21,.42),(7.58,-1.86,7.02,.55,1.07),
         (9.4,-1.96,7.18,.61,1.33),(11.6,-1.73,7.3,.76,1.66),
         (14.45,-1.19,7.61,.87,1.78),(16.23,-.61,7.34,.98,1.07)],MOON,"ivory chin")
    for i in range(4):
        x = 7.73+i*1.43
        g.tube([(x,-.07,8.05+.19*i),(x+.11,-.51,8.22+.16*i),
                (x+.49,-1.46+.16*i,8.35+.17*i)],[.38,.28,.026],SNOW,IVORY,6,"tooth")
    g.whisk([(6.4,-.18,7.51),(8.81,.04,8.91),(11.43,-.97,8.65),(14.74,.26,9.28)],
            .207,AMBER,GOLD,"upper lip",10,.56)
    g.jewel((7.72,1.23,7.92),(.874,.565,.32),LAGOON,JADE,"nostril rim",7)
    g.jewel((7.58,1.44,8.17),(.476,.27,.19),TIDE,JADE,"nostril",6)
    # Amber glass eye, pupil, highlight and a sweeping eyebrow.
    g.disk((13.85,1.16,9.3),Z,1.74,1.5,.67,EMERALD,JADE,"eye socket",n=13)
    g.disk((13.43,1.22,9.68),Z,1.33,1.08,.69,SUN,FIRE,"eye",n=13)
    g.disk((13.03,1.25,10.04),Z,.56,.75,.56,INK,STONE,"pupil",n=11)
    g.disk((12.85,1.56,10.52),Z,.262,.25,.138,MOON,LIGHT,"eye gleam",n=7)
    g.whisk([(11.46,1.59,8.5),(12.66,3.09,10.82),(14.33,2.34,10.72),
             (17.81,4.03,8.14)],.72,MOON,IVORY,"whorl brow",10)
    g.whisk([(11.58,1.63,8.96),(12.53,2.87,11.43),(14.18,2.32,11.08),
             (17.38,3.67,8.45)],.182,AMBER,GOLD,"chased brow")
    for j,(a,b) in enumerate((((14.65,-.33,8.67),(19.57,-1.49,8.29)),
                              ((15.84,1.64,8.76),(21.83,3.96,7.36)),
                              ((16.68,.08,8.81),(23.17,.11,7.95)),
                              ((15.9,-1.18,8.74),(21.73,-3.38,7.7)))):
        g.leaf(a,b,.986,MOON if j%2 else FOAM,IVORY,"fanned cheek",.37)
    # Two bifurcated antlers casting a silhouette over the brow.
    for d in SIDES:
        z = 7.38+d*1.32
        g.whisk([(15.41,2.44,z),(18.44,4.72,z),(20.49,4.4,z+.28),
                 (26.21,5.45,z+.81)],.809,AMBER,GOLD,"antler",11,.078)
        g.whisk([(18.33,3.83,z),(19.91,4.97,z+.48),(19.72,5.69,z+.33),
                 (21.36,5.77,z+.43)],.478,SUN,GOLD,"fork",7)
        g.whisk([(21.49,4.53,z),(22.36,4.39,z+.16),(23.4,4.62,z+.35),
                 (24.41,3.56,z+.41)],.332,AMBER,GOLD,"fork",6)
    path = bez((8.49,.81,8.58),(5.73,.78,10.56),(4.32,-3.88,10.24),
               (9.76,-4.37,9.07),n=12)
    path += bez(path[-1],(15.14,-5.06,9.81),(16.1,-3.3,9.41),(13.82,-3.49,9.58),n=10)[1:]
    g.tube(path,[.326-.205*j/(len(path)-1) for j in range(len(path))],SUN,GOLD,6,"whisker")
    g.whisk([(8.41,-1.91,7.37),(10.61,-3.37,6.39),(12.11,-3.92,7.55),
             (17.98,-2.42,7.54)],.57,SEAFOAM,IVORY,"beard")


def dragon(g, phase, reverse):
    # Carve in a curvilinear frame. X measures arc length from the apex,
    # Y is height above the median circle, and Z points out of the stone.
    def spine(t):
        u = tau*t
        y = 2.05*sin(2.38*u)+.34*sin(4.94*u)
        z = 5.6+.51*sin(2.7*u+phase)
        r = (1.95+.34*sin(1.3*u+.44))*(1.-.89*t**2.72)
        return V((19.53+89.24*t,y,z)),r
    def point(t,a,offset=0.):
        pos,r = spine(t)
        return pos+V((0,cos(a),sin(a)))*(r+offset)
    n = 14
    scales = 29
    sea = LAGOON if reverse else EMERALD
    colors = [MOON,SEAFOAM,FOAM,sea,LAGOON,FOAM,MOON,SEAFOAM,
              CELADON,TIDE,EMERALD,TIDE,TIDE,CELADON]
    g.piece([[point(j/64.,k*tau/n) for k in range(n)] for j in range(65)],
            lambda j,i,p:colors[i],JADE,"coiling trunk",True)
    for j in range(scales):
        t = .037+j*.031
        a,r = spine(t)
        for i in range(3):
            angle = .794+i*.81
            f = t+.009*(i%2)
            p = point(f,angle,.02)
            q = point(f+.027,angle,.28)
            g.leaf(p,q,.374*r,(FOAM,MOON,SEAFOAM)[(i+j)%3],IVORY,"scale",.17)
        if j%2==0:
            g.leaf(a+V((0,.81*r,.31*r)),point(t+.045,.17,1.47),
                   .39*r,AMBER,GOLD,"spinal flame",-.18)
    for a in (.392,2.665):
        path = [point(i/61.,a,.06) for i in range(62)]
        g.tube(path,[.174-.082*i/61. for i in range(62)],SUN,GOLD,4,"belly stringer")
    for t,d in ((.135,-1),(.648,1)):
        c,r = spine(t)
        u,v,w = c
        # S-bent upper arms and wrists lead into three curved talons.
        elbow = (u+1.39,v+d*2.11,w+.69*r)
        wrist = (u-2.14,v+d*2.64,w+1.39)
        g.tube([c+Z*(.38*r),elbow,(u-.18,v+d*2.75,w+1.52),wrist],
               [1.02,1.08,.67,.55],CELADON,IVORY,9,"wrist")
        g.jewel(wrist,(1.06,.792,.64),FOAM,IVORY,"knuckle",8)
        for m in (-1,0,1):
            a,b,z = wrist
            y = b+m*.97
            g.tube([(a,b+.38*m,z),(a-1.22,y,z+.23),(a-1.99,y+.19*d,z+.048)],
                   [.387,.364,.198],SEAFOAM,IVORY,6,"talon base")
            g.tube([(a-1.95,y+.19*d,z+.08),(a-2.52,y+.03*d,z+.1),
                    (a-2.84,y-.427*d,z+.27)],[.247,.161,.017],SUN,GOLD,5,"nail")
    c,r = spine(.893)
    for dx,dy in ((11.,2.3),(13.,-.24),(9.7,-3.),(12.74,-5.)):
        g.leaf(c,(c.x+dx,dy,6.71),1.057,CELADON if dy<0 else FOAM,
               IVORY,"curling tail",.41)
    for i in range(6):
        t = .085+.153*i
        c,r = spine(t)
        d = -1. if c.y>0 else 1.
        cloud(g,c.x+3.,d*3.1,4.92,1.14,d)
    head(g)


def pearl(g):
    # The two dragon snouts converge on this stone, the yeouiju.
    g.disk((0,0,4.28),Z,5.82,5.74,1.53,BRONZE,GOLD,"pearl bezel",n=24)
    g.disk((0,0,5.38),Z,5.47,5.31,1.29,AMBER,GOLD,"bead",n=24)
    g.disk((0,0,6.01),Z,4.92,4.92,1.05,TIDE,JADE,"inlay",n=24)
    for k in range(12):
        a = k*pi/6.
        g.leaf((2.17*cos(a),2.17*sin(a),7.1),(4.89*cos(a),4.89*sin(a),7.4),.89,
               SUN if k%2 else FOAM,IVORY,"pearl rays",.19)
        g.disk((4.29*cos(a),4.29*sin(a),7.33),Z,.218,.218,.27,MOON,LIGHT,"star",n=6)
    g.jewel((0.,.07,7.59),(3.625,3.625,3.47),
            [EMERALD,LAGOON,SEAFOAM,MOON,MOON,SNOW,MOON],LIGHT,"pearl",22)


def petals(g,p,yaw,rise,length,w,mat,c,lean=.15):
    # Polygonal petal with a central folded rib and a slightly swept tip.
    u = V((cos(yaw),0,sin(yaw)))
    z = V((-sin(yaw),0,cos(yaw)))
    v = V((0,1,0))
    rows = []
    for t,weight in ((0,.17),(.39,.93),(.7,.81),(1.,.035)):
        center = V(p)+u*(.34+length*t)+v*rise*(.42*t+.58*t*t)+z*lean*t*t
        rows.append([center+z*b*w*weight+v*h*weight*w for b,h in
                     ((-1,.31),(-.48,.1),(0,.21),(.91,.4),(.23,-.21),(-.67,-.1))])
    g.piece(rows,lambda j,i,p:tone(c[j],(.81,1.,1.29,1.12,.82,.69)[i]),mat,"petal")


def lotus(g, x, z):
    # Bronze torch socket with a pierced jade neck and two luminous whorls.
    g.tiers([(x,y,z,r,r) for y,r in
             ((14.2,3.26),(14.96,3.72),(15.47,2.91),(15.62,2.38),
              (16.08,2.38),(16.68,1.57),(17.41,1.19),(19.34,1.62),
              (20.18,3.59),(20.57,3.18))],12,
            [GRANITE,LILAC,SEAFOAM,BLUE,LAGOON,TIDE,BLUE,TIDE,EMERALD,LAGOON],
            JADE,"flower stem",pi/12.)
    for y,w in ((15.46,3.),(16.17,2.51),(18.23,1.56),(20.19,3.61)):
        g.tiers([(x,y-.19,z,w,w),(x,y+.17,z,w,w)],12,AMBER,GOLD,"brass string",pi/12.)
    for i in range(9):
        a = tau*i/9.
        petals(g,(x,20.38,z),a,2.67,5.67,1.65,ROSE,(WINE,VERMILION,CORAL,SNOW))
        petals(g,(x,20.71,z),a+.347,4.52,3.65,1.44,ROSE,(VERMILION,CORAL,CREAM,SNOW))
        g.tube([(x+1.61*cos(a),21.31,z+1.61*sin(a)),
                (x+2.26*cos(a),23.91,z+2.26*sin(a))],.14,SUN,GOLD,4,"stamen")
    g.jewel((x,23.31,z),(2.47,3.38,2.47),
            [AMBER,CREAM,SNOW,MOON,SNOW,CREAM,SUN],FIRE,"lamp globe",14)
    g.tiers([(x,26.46,z,1.08,1.08),(x,26.91,z,.89,.89),(x,28.17,z,.069,.069)],
            9,[COPPER,AMBER,SUN],GOLD,"lamp finial")


def scroll_panel(g):
    # Raised fan of flowing water with silver ribs. Origin is on the wall
    # face, so the richest part of the relief sits just above the waterline.
    for k in range(-6,7):
        a = k*.167
        q = V((53.31+15.4*sin(a),4.26+10.9*cos(a),.95))
        p = V((53.31+1.43*sin(a),2.09,.71))
        tint = [TIDE,EMERALD,LAGOON,SEAFOAM][(k+2)%4]
        g.leaf(p,q,1.77,tint,JADE,"tide fan",-.64)
        g.whisk([p+Z*.62,(p.x+.472*(q.x-p.x),4.57,1.62),
                 (q.x+.13,q.y-2.36,1.56),q+Z*.67],
                .134,MOON if k%2 else SUN,GOLD,"fan rib",6,.36)
    for side in SIDES:
        def crest(x,y,r,tint,reverse):
            def p(u,v,z):
                return V((x+side*reverse*u*r,y+v*r,z))
            wake = bez(p(-2.56,-1.22,.47),p(-.92,-1.23,.88),p(-1.3,1.01,.95),
                       p(.07,1.,1.12),n=8)
            for i in range(1,16):
                t = i/15.
                a = pi*.5-t*1.65*pi
                s = 1.-.78*t
                wake.append(p(.07+s*cos(a),s*sin(a),1.11+.21*t))
            g.tube(wake,[.397+.152*sin(pi*i/23.) for i in range(24)],tint,IVORY,6,"wave curl")
            g.whisk([p(-2.01,-1.41,1.),p(-.92,-1.11,1.24),p(-.68,.48,1.44),
                     p(.06,.29,1.68)],.172,AMBER,GOLD,"gold foam",7)
            for i in range(3):
                c = p(-1.07+.29*i,.54+.355*i,1.05)
                g.leaf(c,c+V((.42*side,.82,.06)),.244,MOON,IVORY,"sea spray")
        crest(53.31+side*8.72,6.23,2.71,FOAM,1.)
        crest(53.31+side*13.61,5.46,1.81,SEAFOAM,-1.)
    # Lotus button at the folding pivot.
    for j in range(9):
        a = tau*j/9.
        g.leaf((53.31,4.11,1.15),(53.31+4.07*cos(a),4.11+3.36*sin(a),1.38),
               .79,MOON if j%2 else SUN,GOLD,"pivot engraving")
    g.disk((53.31,4.11,1.19),Z,1.763,1.74,.71,BRONZE,GOLD,"pivot",n=15)
    g.disk((53.31,4.11,1.71),Z,1.226,1.25,.334,FOAM,LIGHT,"pivot pearl",n=12)


def quay(g,side):
    # Battered walls in cut stone. The inside edge follows the rising bore.
    def bed(sections,name,mat=STONE):
        rings = []
        for y,x0,x1,d,c in sections:
            rings.append([(x,y,z) for x,z in
                          ((x0,-d+2.),(x0+1.83,-d),(x1-2.14,-d),(x1,-d+2.03),
                           (x1,d-2.03),(x1-2.14,d),(x0+1.83,d),(x0,d-2.))])
        g.piece(rings,lambda j,i,p:tone(sections[j][4],.84 if i%2 else 1.),mat,name)
    g.place = lambda p:V((side*p[0],p[1],p[2]))
    bed([(-6.,31.,76.,17.34,GRANITE),(.84,31.24,76.,17.34,GREY),
         (1.48,31.72,75.41,16.78,LILAC),(1.61,31.92,75.16,16.41,GREY),
         (2.19,32.17,74.82,15.74,BLUE),(10.46,35.33,74.82,15.74,DELFT),
         (11.61,36.24,74.78,15.76,GREY),(12.52,36.94,75.41,16.22,LILAC),
         (12.92,37.13,75.44,16.68,GREY),(13.71,37.83,75.42,16.79,LILAC),
         (14.71,38.67,74.96,16.14,SEAFOAM)],"granite quay")
    for y,x,w,d in ((1.76,32.21,75.47,16.79),(12.14,36.84,75.29,16.46),
                    (13.17,37.37,75.57,16.92)):
        bed([(y-.167,x,w,d-.12,BRONZE),(y+.173,x+.18,w,d,AMBER)],"bronze course",GOLD)
    for face in SIDES:
        g.place = lambda p:V((side*p[0],p[1],face*(15.28+p[2])))
        scroll_panel(g)
        for j in range(6):
            a = 39.7+6.21*j
            g.disk((a,12.94,1.31),Z,.47,.47,.39,SUN,GOLD,"dowel",n=7)
        # The outer pair of quay faces carries a matched cloud line.
        g.place = lambda p:V((side*(74.21+p[2]),p[1],face*p[0]))
        for i in range(3):
            cloud(g,2.+4.28*i,6.41,.73,1.58,1. if i%2 else -1.)
        g.place = V
        lotus(g,side*66.81,face*10.11)


def sculpt():
    g = Carver("Pearl gate of Yeonhwa Quay")
    moon_ring(g)
    for side in SIDES:
        quay(g,side)
    for face in SIDES:
        for side in SIDES:
            def around(p):
                x,y,z = p
                return V((side*(R+y)*sin(x/R),38+(R+y)*cos(x/R),face*z))
            g.place = around
            dragon(g,.74 if side*face<0 else -.45,side*face>0)
        g.place = around
        pearl(g)
    g.place = V
    return g


def review(path,parts):
    import numpy as np
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size==path.stat().st_size
        doc = json.loads(src.read(n))
        n,kind = struct.unpack("<I4s",src.read(8))
        assert kind==b"BIN\0" and n+src.tell()==size
        start = src.tell()
        def array(index):
            slot = doc["accessors"][index]
            view = doc["bufferViews"][slot["bufferView"]]
            width = {"SCALAR":1,"VEC3":3}[slot["type"]]
            dtype = {5125:"<u4",5126:"<f4"}[slot["componentType"]]
            count = width*slot["count"]
            assert "byteStride" not in view and count*4==view["byteLength"]
            src.seek(start+view["byteOffset"])
            return np.fromfile(src,dtype=dtype,count=count).reshape((-1,width))
        draws = []
        low,high = np.full(3,np.inf),np.full(3,-np.inf)
        area = bore = np.inf
        for primitive in doc["meshes"][0]["primitives"]:
            xyz = array(primitive["attributes"]["POSITION"])
            indices = array(primitive["indices"]).reshape((-1,3))
            assert np.isfinite(xyz).all() and indices.max()<len(xyz)
            low,high = np.minimum(low,xyz.min(0)),np.maximum(high,xyz.max(0))
            draws.append(len(indices))
            for j in range(0,len(indices),8192):
                tri = xyz[indices[j:j+8192]]
                u,v = tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
                area = min(area,float(np.linalg.norm(np.cross(u,v),axis=1).min())*.5)
                # Prove the gate centre is outside every projected triangle.
                # Its nearest point must therefore be on one of the edges.
                p = tri[:,:,:2].astype(np.float64)
                p[:,:,1] -= 38.
                assert (np.sum(p*p.mean(1,keepdims=True),axis=2)>0.).all()
                e = np.roll(p,-1,axis=1)-p
                t = np.clip(-np.sum(p*e,axis=2)/np.maximum(np.sum(e*e,axis=2),1e-14),0.,1.)
                bore = min(bore,float(np.linalg.norm(p+t[:,:,None]*e,axis=2).min()))
    print("CHECK",sum(draws),low,high,"minimum radius",bore,"minimum area",area,flush=True)
    assert len(draws)==7 and 0<sum(draws)<=110000 and area>0.
    assert -76.01<=low[0]<=-75.98 and 75.98<=high[0]<=76.01
    assert low[2]>=-17.5 and high[2]<=17.5 and -.26<=low[1]<=-.24 and high[1]<=94.01
    assert 43.<=bore<43.1
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),
                triangles_by_draw=draws,min=low.tolist(),max=high.tolist(),parts=parts,
                min_triangle_area=area,clear_radius_m=bore,center_m=[0,38,0])


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g = sculpt()
    materials = [
        material("Blue granite",.77),
        material("Gilt copper",.31,.42,(.039,.011,.002)),
        material("Moonlit shell",.23,.08,(.136,.607,.43)),
        material("River jade",.32,.09,(.003,.035,.023)),
        material("Pale nephrite",.38,.056,(.039,.095,.067)),
        material("Flame in glass",.31,.023,(1.,.421,.09)),
        material("Silk",.69,0.,(.47,.069,.037))]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"lantern_jade.blend"))=={"FINISHED"}
    # Leave the complete medallion in the editable model. Its submerged half
    # would otherwise pass through the reflected camera under the canal.
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    bmesh.ops.bisect_plane(bm, geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                          plane_co=(0.,0.,-.25), plane_no=(0.,0.,1.), clear_inner=True)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()
    path = ART/"jade.glb"
    painted_glb(obj,path)
    stats = review(path,dict(g.parts))
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS Twin cloud dragons",stats["triangles"],"triangles",
          stats["clear_radius_m"],"metres clear",flush=True)


if __name__=="__main__":
    build()
