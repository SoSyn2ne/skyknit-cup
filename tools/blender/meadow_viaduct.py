"""Swallow Viaduct, the old grain line above the mill.

The pilot passes under the main arch, climbs the chasm, then follows the
rails from east to west. All measurements are in game metres, Y up.
Use tools/world_tour_blender.ps1 -Model meadow_viaduct.
"""

import json
from math import cos, hypot, pi, sin, sqrt, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, Carving, bez, material, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/meadow"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/meadow_viaduct"
SIDES = (-1, 1)
PIERS = (135., 300., 465., 614.)
ROCK, IRON, GLASS, GILT, OAK = range(5)
CHALK, HONEY, SAND, MORTAR = "ffe7c1", "edc399", "d3a27b", "926f60"
BRICKS = ("a1472f", "b05a3b", "a35236", "813f34", "c26840", "a44e30", "95402a")
INK, NIGHT, DARK = "183041", "193b4a", "1d505d"
STEEL, PAINT, EDGE, SKY = "29707b", "418b8c", "8bb9ac", "cae0ca"
BEAM, WOOD, TEAK = "462e2d", "81503d", "a9693b"
GOLD, OCHRE, BRASS, LEMON = "f7ac31", "995029", "da8428", "ffe580"


class Engineer(Carving):
    def prism(self, profile, a, b, tint, mat, part):
        self.piece([[(x, y, z) for x, y in profile] for z in (a, b)],
                   lambda j, i, p: tone(tint, .76 if j == 0 else 1.), mat, part)

    def box(self, x, y, z, w, h, d, tint, mat=ROCK, part="stone"):
        self.prism([(x+i*w*.5, y+j*h*.5) for i, j in
                    ((-1,-1),(1,-1),(1,1),(-1,1))], z-d*.5, z+d*.5, tint, mat, part)

    def bar(self, a, b, width, depth, tint, part="crossbrace", mat=IRON):
        axis = (V(b)-V(a)).normalized()
        u = axis.cross(Z if abs(axis.z) < .94 else Y).normalized()*width*.5
        v = axis.cross(u).normalized()*depth*.5
        self.piece([[V(p)+q for q in (-u-v,u-v,u+v,-u+v)] for p in (a,b)],
                   lambda j, i, p: tone(tint, (.66,.89,1.19,.84)[i]), mat, part)

    def nut(self, x, y, z, r=.37):
        self.prism([(x+r*cos(i*tau/6.),y+r*sin(i*tau/6.)) for i in range(6)],
                   z-.24, z+.38, GOLD, GILT, "hex rivet")

    def corn(self, p, q, z, width, tint):
        # Individual folded metal leaves, pointed at the outer tip.
        x,y = p
        dx,dy = q[0]-x, q[1]-y
        r = width / hypot(dx,dy)
        self.piece([[(x+t*dx+u*dy*r*k, y+t*dy-u*dx*r*k, z+v*k*width)
                     for u, v in ((-1,0),(0,.94),(1,0),(0,-.34))]
                    for t,k in ((0,.13),(.42,1.),(.73,.77),(1.,.065))],
                   lambda j, i, p: tone(tint, (.68,1.24,.94,.53)[i]), GILT, "pressed wheat")

    def ashlar(self, x, sections, part="dressed limestone"):
        layers = []
        for y,w,d,c in sections:
            cut = min(w, d)*.23
            layers.append([(x+i,y,j) for i,j in
                           ((w-cut,d),(-w+cut,d),(-w,d-cut),(-w,-d+cut),
                            (-w+cut,-d),(w-cut,-d),(w,-d+cut),(w,d-cut))])
        self.piece(layers, lambda j,i,p: tone(sections[j][3],.94 if i%2 else 1.), ROCK, part)


def sheaf(g, x, h, z, k):
    # Repousse ear of wheat with twin curved flag leaves.
    g.bar((x,h-7*k,z),(x,h+5.88*k,z),.66*k,.76*k,GOLD,"wheat stalk",GILT)
    for d in SIDES:
        for i in range(5):
            y = h+(-3.45+1.88*i)*k
            width = (2.55-.24*i)*k
            g.corn((x,y),(x+d*width,y+2.25*k),z+.22*k,(.86-i*.064)*k,
                   GOLD if i%2 else LEMON)
        g.corn((x,h-5.7*k),(x+d*5.68*k,h+1.28*k),z-.15*k,1.02*k,GOLD)
        g.corn((x+d*1.25*k,h-2.55*k),(x+d*4.38*k,h+5.43*k),z-.27*k,.47*k,BRASS)
    g.corn((x,h+4.85*k),(x,h+8.56*k),z+.27*k,.91*k,LEMON)


def crest(g):
    # Broad scrolling metalwork silhouetted against the ironwork at the crown.
    h = 135.8
    g.disk((0,h,-.2),Z,10.5,11.55,1.61,OCHRE,GILT,"badge",n=20)
    g.disk((0,h,.82),Z,9.72,10.74,1.31,GOLD,GILT,"bead",n=20)
    g.disk((0,h,1.39),Z,8.84,9.83,1.22,NIGHT,IRON,"enamel",n=20)
    sheaf(g,0,h-.67,2.98,1.14)
    for side in SIDES:
        def path(points, radius, tint, segments=13):
            curve = bez(*[(side*x,h+y,z) for x,y,z in points], n=segments)
            g.tube(curve,radius,tint,GILT,6,"gilded scroll")
        path([(6,7,1.3),(12,17,.9),(15,-5,.65),(22,.45,.36)], .62, GOLD)
        path([(21,.26,.38),(26,5,.2),(17,8.4,.17),(17.6,4,.48)], .56, LEMON, 9)
        path([(8,-2,1.),(14,-7,.7),(19,-5,.49),(25,-1,.42)], .67, GOLD)
        path([(23,-2,.38),(28,2,.35),(34,-2,.41),(39,-4.12,.5)], .52, BRASS)
        path([(28,-.33,.53),(27,-7,.33),(35,-6.38,.34),(32,-3,.46)], .45, GOLD, 10)
        g.corn((side*35,h-2.3),(side*43,h-3.76),.67,1.31,LEMON)
        for x,y,r in ((13.,2.,1.13),(17.56,4.,.84),(32.,-3.2,.72)):
            g.disk((side*x,h+y,.51),Z,r,r,.56,LEMON,GILT,"scroll button",n=7)
    g.tiers([(0,121.4,1.75,.12,.12),(0,124.2,1.75,1.76,1.76),(0,127.3,1.75,.91,.91)],
            8,[BRASS,LEMON,GOLD],GILT,"pendant")


def height(x, half, main):
    # An elliptical intrados, shallow near mid-span and steep at the abutment.
    radius = 132. if main else half*1.09
    sag = 61. if main else 36.
    return 130. - sag*(1.-sqrt(1.-(x/radius)**2))/(1.-sqrt(1.-(half/radius)**2))


def arch(g, x, half, main=False):
    n = 40 if main else 18
    w = 8. if main else 6.15
    stations = [-half+2.*half*i/n for i in range(n+1)]
    low = [height(u,half,main) for u in stations]
    for face in SIDES:
        # The curved I-section has real flanges, also visible from underneath.
        outline = [(0,-2.7),(.93,-2.7),(.93,-.9),(w-1.,-.9),(w-1.,-2.7),(w,-2.7),
                   (w,2.7),(w-1.,2.7),(w-1.,.9),(.93,.9),(.93,2.7),(0,2.7)]
        inks = (DARK,STEEL,NIGHT,STEEL,PAINT,EDGE,SKY,EDGE,PAINT,STEEL,EDGE,PAINT)
        g.piece([[(x+u,y+dy,face*(12.+dz)) for dy,dz in outline]
                 for u,y in zip(stations,low)], lambda j,i,p: inks[i], IRON,"bowstring girder")
        for i,(u,y) in enumerate(zip(stations,low)):
            if i in (0,n):
                continue
            if i%2 == 0:
                # Weld plates with gold fasteners where struts bear on the bow.
                p = x+u
                g.box(p,y+w*.5,face*13.13,1.29,w-.88,.79,STEEL,IRON,"splice")
                for dy in (1.76,w-1.76):
                    g.nut(p,y+dy,face*13.6,.40)
                if y+w < 138.8:
                    g.box(p,(y+w+139.6)*.5,face*12.,1.77,140.4-y-w,2.25,DARK,IRON,"spandrel")
                    if main and abs(u)>55.:
                        g.box(p,(y+w+139.6)*.5,face*13.19,.49,140.3-y-w,.37,PAINT,IRON,"fluting")
                        g.box(p,138.9,face*12.,4.21,2.97,2.76,STEEL,IRON,"shoe")
            elif main:
                g.nut(x+u,y+4.,face*13.08,.47)
        # Tall haunches have additional X-bracing.
        for side in SIDES:
            for i in (range(6,10) if main else range(3,5)):
                i0 = (i-1)*2 if main else (i-1)*2-1
                step = 2.*half/n
                a,b = step*i0, step*(i0+2)
                for u,v in ((a,b),(b,a)):
                    g.bar((x+side*u,height(u,half,main)+w-.3,face*11.54),
                          (x+side*v,139.65,face*11.54),1.2,1.55,STEEL,"haunch")
    for i in range(0,n+1,2):
        y = low[i]+1.6
        g.box(x+stations[i],y,0,1.61,2.18,23.,STEEL,IRON,"underdeck tie")
        if i:
            for face in SIDES:
                g.bar((x+stations[i-2],low[i-2]+1.68,face*11.78),
                      (x+stations[i],low[i]+1.68,-face*11.78),
                      1.21,1.17,DARK,"lattice underside")


def lattice(g, start, end, count):
    step = (end-start)/count
    bottom, top = 140.7,160.8
    for face in SIDES:
        for i in range(count+1):
            x = start+step*i
            g.box(x,150.8,face*12.,2.,21.4,2.4,STEEL,IRON,"upright")
            g.box(x,150.8,face*13.31,.72,17.6,.48,PAINT,IRON,"rib")
            for y in (bottom+.65,top-.65):
                g.box(x,y,face*12.,4.1,2.54,3.8,PAINT,IRON,"gusset")
                g.nut(x,y,face*13.9,.57)
            if i == count:
                continue
            for side in SIDES:
                z = face*(12.+side*.54)
                g.bar((x,150.75-side*9.9,z),(x+step,150.75+side*9.9,z),
                      1.27,1.1,PAINT if side>0 else STEEL)
            half = step*.5
            g.prism([(x+half+dx,150.75+dy) for dx,dy in
                     ((-2.11,0),(0,-2.32),(2.11,0),(0,2.32))],
                    face*12.91,face*13.65,DARK,IRON,"rivet plate")
            g.nut(x+half,150.75,face*13.76,.56)
    for i in range(count):
        a,b = start+step*i,start+step*(i+1)
        g.box(a,140.6,0,1.38,2.28,23.55,STEEL,IRON,"knee")
        for face in SIDES:
            g.bar((a,140.44,face*11.8),(b,140.44,-face*11.8),1.29,1.31,DARK,"diaphragm")


def railbed(g):
    # Crossfall on the ballast catches the light from both tower approaches.
    g.box(0,163.54,0,1260,5.08,29.4,NIGHT,IRON,"deck pan")
    g.box(0,166.12,0,1260,1.12,28.42,MORTAR,ROCK,"maintenance path")
    g.piece([[(x,y,z) for y,z in
              ((166.4,-8.05),(167.48,-5.86),(167.48,5.86),(166.4,8.05))]
             for x in (-630.,630.)], "625151", ROCK,"ballast")
    for i in range(310):
        x = (i-154.5)*1260./310.
        tint = (WOOD,"754032",BEAM,"87543c","704735")[i%5]
        g.box(x,167.81,0,2.39,.81,11.94,tint,OAK,"chestnut sleeper")
        if i%3 == 0:
            for side in SIDES:
                g.box(x,168.38,side*3.3,1.87,.47,2.79,NIGHT,IRON,"rail chair")
                g.box(x,168.69,side*4.38,.93,.51,.67,BRASS,GILT,"chair key")
    for side in SIDES:
        # Rail foot, web and polished crown. The running surface is exactly Y=170.
        for y,w,h,tint in ((168.35,1.77,.4,DARK),(169.,.6,1.17,STEEL),
                           (169.76,1.29,.48,SKY)):
            g.box(0,y,side*3.3,1260.,h,w,tint,IRON,"steel rail")
        for y,z,h,d,c in (
            (139.2,12.,1.35,4.83,EDGE),(140.3,12.,2.9,3.24,STEEL),
            (142.01,12.,.83,4.35,PAINT),(160.61,12.3,1.26,5.39,EDGE),
            (162.59,14.3,2.72,2.9,STEEL),(164.26,14.72,.87,2.42,EDGE),
            (165.32,14.71,1.23,1.95,DARK),(166.21,14.1,.94,2.33,PAINT)):
            g.box(0,y,side*z,1260.,h,d,c,IRON,"rolled chord")
        z = side*14.
        for y,h,d,c,m in ((167.,.6,1.08,NIGHT,IRON),(168.99,.34,.42,BRASS,GILT),
                          (171.08,.54,.89,TEAK,OAK)):
            g.box(0,y,z,1260.,h,d,c,m,"handrail")
        for i in range(157):
            x = (i-78)*8.
            g.box(x,168.97,z,.6,5.02,.76,DARK,IRON,"baluster")
            g.box(x,171.66,z,.89,.56,.98,GOLD,GILT,"cap")
            if not i%2:
                g.box(x,167.76,z,.98,1.32,1.11,STEEL,IRON,"foot")
            g.nut(x,162.69,side*15.79,.43)


def brick_panel(g, lo, hi, half, z, rows, seed, long=False):
    # Build an actual staggered brick bond between limestone returns.
    g.box(0,(lo+hi)*.5,z+.06,half*2.,hi-lo,.45,MORTAR,ROCK,"recessed joint")
    columns = 3 if long else 2
    h = (hi-lo)/rows
    w = 2.*half/columns
    for j in range(rows):
        l = -half
        for i in range(columns+1):
            right = min(half,-half+w*(i+1-.5*(j%2)))
            if right-l > .34:
                tint = BRICKS[(i*17+j*23+seed+(i+j*3)**2)%len(BRICKS)]
                g.box((right+l)*.5,lo+(j+.5)*h,z+.34,right-l-.19,h-.17,
                      .38+.065*((i+j*3)%3),tint,ROCK,"brick")
            l = right


def recess(g, y, z, radius, thick, rise, bottom, keystones):
    # An arched blind reveal with separate, slightly projecting voussoirs.
    outline = [(-radius,bottom),(radius,bottom)]
    outline += [(radius*cos(i*pi/14), y+rise*sin(i*pi/14)) for i in range(15)]
    g.prism(outline,z-.41,z+.32,"573530",ROCK,"blind arch")
    inner = [(x*.91,h-(h-bottom)*.043) for x,h in outline]
    g.prism(inner,z+.19,z+.57,"a35338",ROCK,"brick field")
    units = max(3,round((y-bottom)/4.5))
    for i in range(units):
        h = (y-bottom)/units
        for side in SIDES:
            g.box(side*(radius+thick*.5),bottom+(i+.5)*h,z+.51,thick,h-.13,1.45,
                  CHALK if i%2 else HONEY,ROCK,"quoins")
        g.box(0,bottom+i*h,z+.56,radius*1.8,.21,.19,"6f4032",ROCK,"mortar line")
        if i%2:
            g.box(0,bottom+(i+.5)*h,z+.56,.2,h,.19,"6f4032",ROCK,"mortar line")
        else:
            for side in SIDES:
                g.box(side*radius*.51,bottom+(i+.5)*h,z+.56,.2,h,.19,"6f4032",ROCK,"mortar line")
    for i in range(keystones):
        cap = i==keystones//2
        w = thick*(1.39 if cap else 1.)
        edge = []
        for j,k in ((.021,0),(.021,w),(.979,w),(.979,0)):
            theta = pi*(i+j)/keystones
            edge.append(((radius+k)*cos(theta),y+(rise+k)*sin(theta)))
        g.prism(edge,z-.21,z+(1.76 if cap else 1.23),CHALK if i%3 else HONEY,ROCK,"voussoir")


def pendant(g):
    # Drawn in local forward elevation. Positive X points into the open span.
    g.box(0,111.8,0,2.86,10.9,3.38,NIGHT,IRON,"corbel")
    g.box(0,114.7,0,3.62,2.,4.26,BRASS,GILT,"corbel shoe")
    arm = bez((0,113,0),(8,114,0),(11,121,0),(17.8,115.4,0),10)
    g.tube(arm,.71,DARK,IRON,7,"swan neck")
    arch = bez((0,109,0),(8,109,0),(6,118,0),(10.83,116.99,0),8)
    g.tube(arch,.58,GOLD,GILT,6,"scroll brace")
    g.tube([(15.8,116.67,0),(18.1,114.,0),(18.1,111.6,0)],.59,BRASS,GILT,6,"hook")
    for a,h,bottom,top,tint in (
        (110.6,2.,3.8,1.1,BRASS),(109.4,1.,4.32,3.95,GOLD),(101.,2.,2.07,3.26,OCHRE),
        (99.5,1.21,.93,2.07,GOLD),(97.5,2.,.27,1.1,DARK)):
        g.tiers([(18.1,a,0,bottom,bottom),(18.1,a+h,0,top,top)],
                10,tint,GILT,"lantern brass")
    g.tiers([(18.1,102.69,0,2.85,2.85),(18.1,108.5,0,3.82,3.82),(18.1,109.9,0,3.66,3.66)],
            8,["ffcb83","fff4d1","ffd68f"],GLASS,"honey lamp")
    for j in range(8):
        a = tau*j/8
        g.bar((18.1+2.81*cos(a),102.48,2.81*sin(a)),(18.1+3.94*cos(a),109.59,3.94*sin(a)),
              .42,.42,DARK,"wick cage")


def tower_face(g, large, seed):
    z = 22. if large else 18.
    if large:
        recess(g,32.,z,9.05,2.57,9.89,9.,13)
        g.disk((0,55.1,z+.44),Z,8.89,8.89,1.29,SAND,ROCK,"medallion",n=18)
        g.disk((0,55.1,z+1.2),Z,8.16,8.16,1.21,CHALK,ROCK,"medallion",n=18)
        g.disk((0,55.1,z+1.82),Z,7.3,7.3,.91,"bc8857",ROCK,"medallion",n=18)
        sheaf(g,0,54.45,z+2.86,.84)
    else:
        recess(g,37.2,z,6.66,1.89,10.5,14.,11)
    z = 18. if large else 15.
    w = 7.8 if large else 6.22
    brick_panel(g,78.9,125.4,w,z,16 if large else 10,seed,large)
    for s in SIDES:
        for j in range(8):
            g.box(s*(w+1.49),81.9+j*5.82,z+.49,2.72,5.66,1.59,
                  CHALK if (j+seed)%3 else HONEY,ROCK,"limestone returns")
    for y in (91.4,113.96):
        g.box(0,y,z+.74,2.61,7.43,.85,"66352a",ROCK,"embrasure")
        g.box(0,y,z+1.11,1.4,6.37,.42,INK,IRON,"slit")
        g.box(0,y+3.89,z+1.12,3.4,1.04,1.31,SAND,ROCK,"lintel")
        g.box(0,y-3.76,z+1.12,3.31,.82,1.05,CHALK,ROCK,"sill")
    z = 16. if large else 13.16
    w = 5.88 if large else 4.11
    brick_panel(g,139.2,160.,w,z,9 if large else 6,seed+3,large)
    for s in SIDES:
        g.box(s*(w+1.24),149.41,z+.67,1.99,20.38,1.59,CHALK,ROCK,"upper return")
    g.box(0,149.86,z+.68,1.45,5.64,.63,INK,IRON,"vent")


def tower(g, x, seed):
    large = abs(x)==PIERS[0]
    factor = 1. if large else .78
    low = 22. if large else 18.
    mid = 18. if large else 15.
    high = 16. if large else 13.16
    w = 17. if large else 13.04
    b = 13. if large else 10.55
    a = 10.9 if large else 8.87
    g.ashlar(x, [
        (-35,w+2.88,low+4.17,MORTAR),(2,w+2.88,low+4.17,SAND),(4,w+2.23,low+3.44,HONEY),
        (5,w+2.23,low+3.44,CHALK),(7,w,low,HONEY),(64.,w,low,CHALK),
        (65.1,w+.28,low+.3,SAND),(65.6,w+1.6,low+1.81,MORTAR),
        (68.41,w+1.6,low+1.81,CHALK),(70.37,w+1.04,low+1.61,HONEY),
        (71.,w+1.21,low+1.71,CHALK),(76.7,b,mid,SAND),(77.72,b,mid,HONEY),
        (126.3,b,mid,CHALK),(127.81,b+1.73,mid+1.83,SAND),(130.2,b+1.73,mid+1.83,CHALK),
        (132.8,b+.28,mid+.33,HONEY),(134.67,b+1.36,mid+1.37,CHALK),
        (136.,b+1.36,mid+1.37,SAND),(138.35,a,high,CHALK),(160.,a,high,HONEY),
        (161.6,a+1.9,high+1.96,MORTAR),(163.65,a+1.9,high+1.96,CHALK),
        (165.87,a+1.06,high+.71,HONEY)])
    for h in (17.1,28.7,44.2,63.46):
        g.ashlar(x,[(h-.2,w+.06,low+.05,SAND),(h+.1,w+.13,low+.12,MORTAR),
                    (h+.38,w+.17,low+.2,HONEY)],"mortar course")
    for face in SIDES:
        g.place = lambda p: V((x+face*p[0],p[1],face*p[2]))
        tower_face(g,large,seed+face)
        if large:
            g.place = lambda p: V((x+face*p[2],p[1],p[0]))
            recess(g,33.2,w,11.25,3.1,17.65,7.1,13)
            inward = 1 if x<0 else -1
            g.place = lambda p: V((x+inward*(9.62+p[0]),p[1],face*(19.48+p[2])))
            pendant(g)
        g.place = V
        z = face*(15.39 if large else 14.82)
        g.place = lambda p: V((p[0],p[1],p[2]+z))
        # Caps straddle the boardwalk, well outside the rolling stock.
        g.ashlar(x,[(165.2,7.44*factor,3.69,SAND),(167.1,7.44*factor,3.69,CHALK),
                    (167.9,6.35*factor,3.31,HONEY),(173.8,6.18*factor,3.19,CHALK),
                    (174.5,7.03*factor,3.83,SAND),(175.69,7.03*factor,3.83,CHALK),
                    (176.57,5.88*factor,2.92,HONEY)],"parapet post")
        g.tiers([(x,176.45,0,2.54,2.54),(x,177.12,0,2.37,2.37),
                 (x,177.58,0,1.41,1.41),(x,179.44,0,.32,.32)],
                8,[DARK,PAINT,BRASS,LEMON],GILT,"finial",pi/8.)
        g.place = V


def sculpt():
    g = Engineer("Swallow Viaduct")
    railbed(g)
    arch(g,0.,123.,True)
    lattice(g,-123.,123.,14)
    for side in SIDES:
        for j,x in enumerate(PIERS):
            tower(g,x*side,j*5+side)
        for j,(a,b) in enumerate(zip(PIERS,PIERS[1:])):
            center = side*(a+b)*.5
            half = (b-a)*.5-10.
            arch(g,center,half)
            lattice(g,center-half,center+half,8 if j<2 else 7)
        g.place = lambda p: V((side*p[0],p[1],side*(14.78+p[2])))
        crest(g)
        g.place = V
    return g


def review(path, parts):
    # Audit the exported geometry in flight coordinates. A triangle whose AABB
    # touches the approach must be entirely outside the required aperture.
    import numpy as np
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size == path.stat().st_size
        doc = json.loads(src.read(n))
        n,kind = struct.unpack("<I4s",src.read(8))
        assert kind==b"BIN\x00" and n+src.tell()==size
        start = src.tell()
        def array(index):
            slot = doc["accessors"][index]
            view = doc["bufferViews"][slot["bufferView"]]
            dtype = {5125:"<u4",5126:"<f4"}[slot["componentType"]]
            width = {"SCALAR":1,"VEC3":3}[slot["type"]]
            count = width*slot["count"]
            # painted_glb uses a separate, tightly packed view per accessor.
            assert "byteStride" not in view and count*np.dtype(dtype).itemsize==view["byteLength"]
            src.seek(start+view["byteOffset"]+slot.get("byteOffset",0))
            return np.fromfile(src,dtype=dtype,count=count).reshape((-1,width))
        draws = []
        lo,hi = np.full(3,np.inf),np.full(3,-np.inf)
        floors = {55:np.inf,90:np.inf}
        area = np.inf
        for draw in doc["meshes"][0]["primitives"]:
            xyz = array(draw["attributes"]["POSITION"])
            indices = array(draw["indices"]).reshape(-1,3)
            assert np.isfinite(xyz).all() and indices.max()<len(xyz)
            lo,hi = np.minimum(lo,xyz.min(0)),np.maximum(hi,xyz.max(0))
            draws.append(len(indices))
            for k in range(0,len(indices),8192):
                tri = xyz[indices[k:k+8192]]
                u,v = tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]
                area = min(area,float(np.linalg.norm(np.cross(u,v),axis=1).min())*.5)
                for r in floors:
                    near = (tri[:,:,0].min(1)<=r) & (tri[:,:,0].max(1)>=-r)
                    if near.any():
                        floors[r] = min(floors[r],float(tri[near,:,1].min()))
    assert floors[55]>=110. and floors[90]>=96. and area>0.
    assert lo[0]>=-630.01 and hi[0]<=630.01 and hi[1]<180. and len(draws)==5
    assert 65000<=sum(draws)<=165000
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),
                triangles_by_draw=draws,min=lo.tolist(),max=hi.tolist(),parts=parts,
                min_triangle_area=area,conservative_clearances=floors,
                pier_centers_m=PIERS,railhead_y=170.,half_gauge_m=3.3)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = sculpt()
    materials = [
        material("Honey limestone and fired brick",.85),
        material("Painted rolled steel",.46,.27),
        material("Honey lamps",.27,0.,(1.,.55,.19)),
        material("Burnished brass",.31,.49,(.096,.038,.003)),
        material("Pressure-treated oak",.82)]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART / "viaduct.glb"
    painted_glb(obj,path)
    stats = review(path,dict(g.parts))
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA / "meadow_viaduct.blend")) == {"FINISHED"}
    (QA / "glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS Swallow Viaduct",stats["triangles"],"triangles",
          stats["conservative_clearances"],"metres clear",flush=True)


if __name__ == "__main__":
    build()
