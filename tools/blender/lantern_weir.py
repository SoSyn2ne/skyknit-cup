"""Harvest Moon Embankment and the illuminated hare.

Painted ceramic double weir with open cloud galleries at the two ends.
Y up in metres, +Z toward the boat procession. Rebuild with
tools/world_tour_blender.ps1 -Model lantern_weir.
"""
import json
from math import cos, sin, pi, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Y, Z, material, tone, bez
from lantern_hall import Hall, STONE, METAL, TIMBER, TILE, COLOR, FLAME, PAPER
from tour_paint import painted_glb

ART = ROOT/"godot/art/lantern"
QA = ROOT/"artifacts/grand-prix/world-tour/qa/lantern_weir"
SIDES = (-1,1)
INK, NAVY, LAPIS, BLUE = "0a1a3b","12335e","214b8a","168cbe"
GREEN, JADE, LEAF, FOAM = "14485a","12847f","1eb69c","85f3d1"
SHALE, PEARL, ICE, MOON = "67738d","e2d6c9","b7ede3","fff2ce"
WINE, LACQUER, RED, ROSE = "462031","8c1c32","e52937","ff7b69"
BROWN, BRONZE, BRASS, GOLD, SUN = "492224","923b1e","cf7521","ffb032","ffeb7c"


def curve(x):
    return 10.9*(x/94.)**2-.2


def bend(p):
    x,y,z = p
    return V((x,y,z+curve(x)))


def ball(g,p,r,colors,mat,name,n=9):
    x,y,z = p
    a,b,c = r
    g.tiers([(x,y+b*sin(t),z,a*cos(t),c*cos(t))
             for t in (-1.51,-.76,-.19,.47,.98,1.49)],n,colors,mat,name,smooth=True)


def scroll(g,points,width,color,mat=METAL,n=8):
    g.tube(bez(*points,n=n),[width*(1.-.72*(i/n)**2) for i in range(n+1)],
           color,mat,5,"cloud tendril")


def bank(g):
    g.place = bend
    def stone(profile,mat,name):
        g.piece([[(94.*i/20.,y,z) for y,z,c in profile] for i in range(-20,21)],
                lambda j,k,p:tone(profile[k][2],.95+.064*sin(j*1.23)),mat,name)
    stone([(-9.9,-21.59,NAVY),(-9.9,4.04,INK),(.37,4.04,GREEN),
           (1.31,3.36,BLUE),(1.92,2.19,LEAF),(2.04,.24,JADE),
           (3.36,-.49,GREEN),(11.28,-.49,JADE),(12.1,1.28,LEAF),
           (12.78,1.69,FOAM),(13.68,1.69,ICE),(14.,1.13,PEARL),
           (14.,-21.17,SHALE),(13.24,-21.59,PEARL)],TILE,"curving embankment")
    for y,z in ((1.62,3.09),(12.34,1.79),(13.49,1.82)):
        stone([(y-.21,z-.67,BRONZE),(y-.21,z,GOLD),(y+.24,z,SUN),
               (y+.24,z-.74,BRASS)],METAL,"bronze string course")
    # Rear wall, deeper weatherproof coping, inset lapis band and tile edge.
    stone([(13.53,-21.57,INK),(13.31,-16.9,JADE),(16.24,-17.04,GREEN),
           (16.63,-16.64,LEAF),(17.49,-16.64,ICE),(17.49,-21.55,PEARL)],
          TILE,"rear retaining course")
    # Pilasters and dark quatrefoil niches between the ascending terraces.
    for j in range(-5,6):
        x = 15.89*j
        g.box(x,6.75,.61,13.92,8.82,.83,GREEN,TILE,"coved panel")
        g.box(x,6.76,1.16,12.94,7.94,.42,NAVY,TILE,"lapis")
        for d in SIDES:
            outline = [(x+u,6.78+v) for u,v in
                       ((d*6.54,3.89),(d*5.01,3.89),(d*5.2,3.12),(d*6.54,1.88))]
            g.panel(outline,1.47,.48,JADE,TILE,"spandrel")
            scroll(g,[(x,6.46,1.47),(x+d*3.21,3.43,1.86),(x+d*5.41,9.39,1.84),
                      (x+d*2.55,7.46,1.73)],.529,FOAM,TILE,6)
        g.disk((x,6.74,1.4),Z,2.31,2.31,.71,BRASS,METAL,"medallion",n=9)
        g.disk((x,6.74,1.96),Z,1.73,1.73,.52,SUN,FLAME,"votive",n=9)
    for i in range(12):
        x = (i-5.5)*15.89
        g.box(x,6.75,.83,2.79,10.16,3.76,JADE,TILE,"pilaster")
        for y in (2.4,11.067):
            g.box(x,y,1.11,4.29,1.48,4.22,ICE,STONE,"flared base")
    # The contour is picked out on the upper deck as well as from the canal.
    for i in range(-20,20):
        a,b = 94.*i/20.,94.*(i+1)/20.
        g.beam((a,14.04,-4.1),(b,14.04,-4.1),.128,.61,FOAM,TILE,"tile course")
        g.beam((a,14.03,-14.91),(b,14.03,-14.91),.13,.59,GOLD,METAL,"deck inlay")
    g.place = V


def steps(g,side):
    # The uppermost step follows the bow. The lowest disappears into the water.
    a,b = 49.,71.
    def stair(t,x):
        return 14.*(1.-t), (1.-t)*(1.18+curve(x))+21.96*t
    for j in range(14):
        rows = []
        for x in (a,60.,b):
            h,z = stair(j/14.,x)
            _,z1 = stair((j+1)/14.,x)
            rows.append([(side*x,y,v) for y,v in
                         ((-.91,z-.09),(-.91,z1),(h-.21,z1),(h,z1-.23),(h,z-.09))])
        g.piece(rows,lambda k,i,p:(GREEN,JADE,FOAM,MOON,PEARL)[i],STONE,"marble step")
    for x in (a,b):
        p,q = stair(.0,x),stair(.939,x)
        g.beam((side*x,p[0],p[1]),(side*x,q[0],q[1]),2.04,1.72,JADE,TILE,"stringer")
        for t in (.041,.281,.514,.736,.92):
            h,z = stair(t,x)
            g.turn(side*x,z,[(h-.58,1.13,SHALE),(h+.36,1.14,ICE),(h+.84,.613,PEARL),
                              (h+3.47,.68,MOON),(h+4.05,.989,GOLD)],6,STONE,"stair post")
        for height,w,tint in ((1.32,.39,BRASS),(3.47,.83,MOON)):
            p,q = stair(.034,x),stair(.934,x)
            g.beam((side*x,p[0]+height,p[1]),(side*x,q[0]+height,q[1]),
                   w,w,tint,STONE,"stair rail")


def white_jade(g):
    g.place = bend
    for a,b,n in ((-92.62,-71,4),(-49,49,16),(71,92.62,4)):
        for i in range(n+1):
            x = a+i*(b-a)/n
            g.turn(x,.16,[(13.91,1.12,SHALE),(14.67,1.28,ICE),(15.12,.76,PEARL),
                          (18.13,.69,MOON),(18.67,1.05,ICE),(19.47,.81,PEARL)],
                   6,STONE,"jade post")
            if i%2==0:
                g.turn(x,.16,[(19.38,.39,GOLD),(20.16,.827,MOON),(21.32,.127,SUN)],
                       6,FLAME,"bud")
            if i==n:
                continue
            end = a+(i+1)*(b-a)/n
            for y,w,c in ((14.53,.67,ICE),(17.77,.65,MOON)):
                g.beam((x,y,.16),(end,y,.16),w,w,c,STONE,"moon-white rail")
            p = (x+end)*.5
            g.panel([(x+.55,16.13),(p,17.69),(end-.55,16.13),(p,14.55)],
                    .19,.46,PEARL,STONE,"lozenge")
            g.disk((p,16.13,.36),Z,.9,.92,.457,GOLD,METAL,"seal",n=6)
    g.place = V


def galleries(g,side):
    g.place = bend
    for j in range(4):
        x = side*(21.97+16.52*j)
        h = 25.56+1.08*cos(j*1.53)
        g.turn(x,-17.24,[(15.6,3.63,GREEN),(17.2,3.42,ICE),(18.44,2.74,LEAF),
                         (19.6,2.81,GOLD),(20.03,1.9,BRONZE),(23.8,2.06,GREEN),
                         (h+.57,2.86,LEAF),(h+1.48,3.16,ICE)],8,TILE,"flared pier")
        g.turn(x,-17.24,[(h+1.17,2.9,JADE),(h+4.4,2.3,LEAF),(h+5.46,.87,GOLD),
                         (h+7.24,1.6,SUN),(h+9.1,.183,BRASS)],8,METAL,"lotus finial")
        if j==3:
            continue
        c = x+8.26*side
        height = (14.48,10.03,12.4)[j]
        def point(a,k,z):
            u,v = cos(a),max(0.,sin(a))
            # Outward flaring shoulders below a small inward ogee.
            return (c+(6.76+k)*u*(1.+.211*sin(2.62*v)),25.74+(height+k)*v**1.27,z)
        rings = []
        for i in range(23):
            a = pi*i/22.
            rings.append([point(a,d,z) for d,z in
                          ((0,-18.9),(0,-15.47),(.62,-14.52),(1.24,-14.46),
                           (2.31,-15.21),(2.14,-19.28),(1.49,-19.88),(.48,-19.62))])
        tints = (GREEN,JADE,FOAM,ICE,JADE,LEAF,JADE,BLUE)
        g.piece(rings,lambda k,i,p:tints[i],TILE,"onion arch")
        for w,z,tint in ((.143,-15.18,GOLD),(1.69,-14.94,BRASS)):
            g.tube([point(i*pi/22.,w,z) for i in range(23)],.223,tint,METAL,4,"inlay")
        y = 25.71+height
        g.turn(c,-16.81,[(y-.57,1.29,BRASS),(y+.83,1.53,LACQUER),(y+2.9,1.29,GOLD),
                         (y+3.82,.048,SUN)],7,METAL,"crown")
        g.turn(c,-16.59,[(y-11.01,.19,BRASS),(y-9.34,.41,RED),(y-8.49,1.05,BRONZE),
                         (y-8.39,1.63,ROSE),(y-6.07,2.06,SUN),(y-3.4,.74,GOLD),
                         (y-3.01,.154,GOLD),(y,.157,BRONZE)],8,FLAME,"amber lantern")
    g.place = V


def wave(g,x,y,z,r,side,mat,tint):
    # Four overlapping strokes form a curled crest, its gilt crest line
    # and two flecks of spray. Forms stand proud of the central panel.
    def p(u,v,w=0.):
        return V((x+u*r*side,y+v*r,z+w*r))
    points = bez(p(-2.67,-1.38),p(-.77,-1.62),p(-1.47,1.04),p(0,1.),n=9)
    for j in range(1,15):
        a = pi*.5-tau*j/16.
        s = 1.-.78*j/14.
        points.append(p(s*cos(a),s*sin(a),.08*j/14.))
    g.tube(points,[r*(.15+.21*sin(pi*i/23.)) for i in range(24)],tint,mat,6,"wave crest")
    scroll(g,[p(-2.53,-1.34,.27),p(-.81,-1.29,.29),
              p(-1.31,.84,.33),p(.24,.93,.36)],r*.126,SUN,METAL)
    for i in range(3):
        base = p(-1.18+.28*i,.44+i*.292,.15)
        g.petal(base,base+V((side*.21*r,.52*r,.22)),.125*r,.074*r,
                ICE,COLOR,"sea spray")


def rabbit(g):
    # Relief of the moon hare pounding rice. A gold lip is visible around
    # the deep stone silhouette. The red ears and sash carry the festival dye.
    for x,y,z,a,b,tint in (
        (-11.63,31.56,-6.21,2.47,2.21,MOON),(-6.41,33.46,-6.12,6.72,6.74,LAPIS),
        (-3.64,36.61,-5.71,4.61,6.29,INK),(.28,42.42,-5.54,5.67,4.28,NAVY),
        (3.74,41.76,-5.36,2.95,2.47,NAVY),(-6.65,31.74,-4.29,4.98,4.41,NAVY),
        (-2.68,28.29,-4.21,4.9,1.51,INK)):
        g.disk((x,y,z-.49),Z,a+.35,b+.31,1.23,GOLD,METAL,"gold chase",n=14)
        g.disk((x,y,z),Z,a,b,1.96,tint,COLOR,"lapis hare",n=17)
    for a,b,w in (((-.86,44.41,-5.33),(-5.34,53.96,-5.51),2.38),
                  ((-2.02,44.03,-5.53),(-11.64,49.63,-5.8),2.21)):
        for width,dz,tint,mat in ((1.,0,GOLD,METAL),(.883,.267,INK,COLOR),
                                  (.49,.793,ROSE,PAPER)):
            g.petal((a[0],a[1],a[2]+dz),(b[0],b[1],b[2]+dz),w*width,.97,tint,mat,"hare ear")
    g.disk((1.86,43.47,-3.82),Z,.998,.993,.929,MOON,COLOR,"eye",n=10)
    g.disk((2.13,43.64,-3.24),Z,.626,.673,.614,WINE,COLOR,"pupil",n=10)
    g.disk((2.31,43.81,-2.74),Z,.187,.163,.183,SUN,FLAME,"spark",n=7)
    g.disk((6.21,42.15,-4.07),Z,.71,.46,.613,RED,PAPER,"nose",n=9)
    # Knotted scarf and two windblown tails.
    g.tube([(-6.57,40.47,-4.91),(-5.11,39.21,-3.87),(-1.42,38.73,-3.77),
            (1.18,39.16,-4.47)],[.96,1.02,.91,.64],RED,PAPER,7,"sash")
    for j in range(2):
        scroll(g,[(-5.83,39.76,-3.66),(-10.21,45.37-j*2.42,-4.47),
                  (-12.19,37.11-j*.62,-3.77),(-16.97,43.49-j*2.74,-5.14)],
               .872,ROSE if j else RED,PAPER,11)
    for i in range(3):
        scroll(g,[(4.51,41.26,-3.72),(5.89,41.36,-3.05),
                  (7.47,40.26+i*.77,-3.27),(9.29,39.65+i*1.32,-3.64)],
               .168,MOON,COLOR,6)
    # One forepaw lies behind the pestle, one clasps its handle.
    g.tube([(-1.19,37.21,-5.54),(2.38,37.39,-5.33),(5.57,36.24,-5.29)],
           [1.46,1.18,.94],LAPIS,COLOR,9,"far paw")
    g.tube([(3.17,40.9,-4.71),(5.24,36.72,-4.12),(8.46,30.23,-4.17),
            (8.63,29.06,-4.72)],[.797,.631,.876,1.18],BRASS,METAL,8,"pestle")
    g.tube([(-2.41,36.82,-4.26),(.68,34.63,-3.86),(2.71,34.47,-3.25),
            (6.27,35.97,-3.)],[1.42,1.47,.981,1.13],NAVY,COLOR,9,"near paw")
    g.turn(8.98,-5.29,[(25.84,3.26,BRONZE),(26.11,3.17,GOLD),(27.21,1.99,BRONZE),
                       (30.26,3.98,GOLD),(31.26,4.07,SUN),(31.76,3.43,BRONZE)],
           14,METAL,"brass mortar")


def moon_wall(g):
    # Broad arched screen rising from the promenade. The hare silhouette
    # must read as one form from across the river, framed against the moon.
    c = (0,36.39,-12.31)
    g.box(0,24.7,-13.74,47.44,21.56,7.93,GREEN,TILE,"moon pedestal")
    g.disk((0,36.39,-14.4),Z,24.31,24.31,5.64,JADE,TILE,"moon wall",n=64)
    g.disk((0,36.39,-13.1),Z,22.07,22.13,5.76,NAVY,TILE,"night panel",n=56)
    for r,z,w,tint,mat in ((22.46,-10.31,1.42,FOAM,TILE),
                           (23.63,-10.8,.61,GOLD,METAL),(20.97,-9.12,.69,BRASS,METAL)):
        path = [(r*cos(i*tau/60),c[1]+r*sin(i*tau/60),z) for i in range(61)]
        g.tube(path,w,tint,mat,7,"gilded rim")
    g.disk((0,37.34,-9.15),Z,18.98,18.98,2.18,GOLD,METAL,"halo",n=52)
    g.disk((0,37.38,-8.39),Z,18.32,18.33,1.73,MOON,PAPER,"full moon",n=52)
    for i in range(17):
        a = pi*i/16.
        g.disk((22.47*cos(a),36.39+22.47*sin(a),-9.23),
               Z,.812,.812,.74,SUN,METAL,"stud",n=7)
    for side in SIDES:
        g.box(side*22.18,25.37,-10.22,4.5,22.72,5.13,JADE,TILE,"jamb")
        for y in (14.87,19.55,33.21,35.63):
            g.box(side*22.18,y,-10.26,5.93,1.44,5.64,GOLD,METAL,"jamb cap")
    rabbit(g)
    g.box(0,20.23,-8.18,44.92,12.48,5.06,LAPIS,TILE,"wave bed")
    for i in range(11):
        x = 3.65*(i-5)
        g.petal((-.19,14.24,-5.43),(x,25.89-.008*x*x,-5.29),
                2.11,.66,FOAM if i%2 else GOLD,METAL,"rising sun")
    for d in SIDES:
        wave(g,13.56*d,25.07,-3.19,4.41,d,TILE,LEAF)
        wave(g,5.11*d,22.41,-1.99,3.01,d,TILE,FOAM)
        wave(g,16.93*d,20.07,-1.56,2.91,-d,METAL,GOLD)
        wave(g,15.91*d,37.87,-6.71,2.16,-d,TILE,ICE)
        wave(g,19.16*d,32.23,-5.73,2.36,-d,METAL,BRASS)


def offering(g,side):
    x = 34.82*side
    g.turn(x,-5.81,[(13.8,6.01,GREEN),(14.52,6.17,ICE),(15.27,4.12,JADE),
                    (16.71,3.83,LEAF),(17.32,4.62,BRASS),(18.96,3.17,BRONZE),
                    (19.78,2.65,GOLD)],12,TILE,"offering pedestal")
    def tilted(p):
        u,v,w = p
        s,t = u*cos(.091)+v*sin(.091),v*cos(.091)-u*sin(.091)
        return V((x+side*s,18.84+t*cos(.247)-w*sin(.247),-5.81+w*cos(.247)+t*sin(.247)))
    g.place = tilted
    g.turn(0.,0.,[(-.71,2.56,BRONZE),(.13,3.22,GOLD),(.88,6.29,BRONZE),
                  (2.96,8.92,BRASS),(4.97,10.79,GOLD),(5.15,11.39,SUN),
                  (6.08,11.47,BRONZE),(6.39,11.53,GOLD),(6.68,11.42,SUN),
                  (6.67,10.49,GOLD),(5.13,9.88,BRONZE),(4.67,8.21,BROWN)],
           28,METAL,"brimming bronze cup")
    for i in range(16):
        a = i*pi/8.
        g.tube([(r*cos(a),h,r*sin(a)) for r,h in
                ((4.06,.22),(7.3,1.36),(9.44,3.22),(10.69,4.91))],
               [.19,.48,.513,.22],SUN,METAL,5,"lotus fluting")
        g.tube([(11.24*cos(a),5.66,11.24*sin(a)),(11.78*cos(a),5.66,11.78*sin(a))],
               .328,GOLD,METAL,5,"stud")
    for d in SIDES:
        g.tube([(d*r,h,0) for r,h in ((9.63,4.38),(11.56,4.84),(13.52,6.9),
                (13.69,9.84),(12.63,10.47),(11.63,9.43),(11.91,8.19))],
               [.92,.86,.74,.627,.53,.456,.34],GOLD,METAL,7,"raised handle")
    for j in range(9):
        a = j*tau/9+.21
        c = (7.14*cos(a),6.74+.73*sin(a*3.),7.14*sin(a))
        tint = [(RED,ROSE,RED,WINE),(LEAF,ICE,JADE,GREEN),(GOLD,SUN,GOLD,BRASS)][j%3]
        ball(g,c,(2.19,2.73 if j%2 else 2.21,2.16),
             [tint[3],tint[0],tint[1],tint[2],tint[0],tint[1]],
             COLOR if j%3 else PAPER,"polished jewel",7)
    for j in range(4):
        a = j*pi*.5+.55
        u,w = 3.56*cos(a),3.56*sin(a)
        g.turn(u,w,[(5.12,2.81,BRONZE),(6.93,2.97,GOLD),(7.23,2.73,BRASS),
                    (9.42,2.54,SUN),(9.83,2.22,GOLD)],9,METAL,"gold stack")
    # Flame-shaped jewel in a gilded crown of petals.
    for i in range(9):
        a = i*tau/9.
        rows = []
        for h,r,w in ((7.9,.98,.25),(9.97,3.22,1.47),(11.84,4.61,1.13),(13.73,5.6,.074)):
            rows.append([((r+v*w)*cos(a)-u*w*sin(a),h,(r+v*w)*sin(a)+u*w*cos(a))
                         for u,v in ((-1,0),(0,.71),(1,0),(0,-.38))])
        g.piece(rows,lambda j,k,p:(GOLD,RED,ROSE,SUN)[j],PAPER,"votive lotus")
    g.turn(0,0,[(8.43,1.98,BRONZE),(10.71,2.91,RED),(12.17,2.62,SUN),
                (14.11,1.61,MOON),(16.79,.131,GOLD)],12,FLAME,"fire opal")
    g.place = V


def roof(g,y,w,rise,steps):
    # Fold each of the six roof pitches, wind the corner ribs steeply
    # upwards and tuck a second slate lip under the lower eave.
    n = steps*6
    def point(j,r,h,pull):
        a = j//steps*pi/3.+pi/6.
        k = (j%steps)/steps
        b = a+pi/3.
        u,v = cos(a)*(1.-k)+cos(b)*k, sin(a)*(1.-k)+sin(b)*k
        return (w*r*u,y+rise*h+abs(2.*k-1.)**2.4*pull,w*r*v)
    sections = ((.938,-.13,2.83,BROWN),(1.,.02,3.11,GOLD),
                (.974,.17,2.99,LEAF),(.69,.32,1.43,JADE),(.42,.61,.38,LAPIS),
                (.212,1.,0.,GREEN))
    g.piece([[point(j,r,h,pull) for j in range(n)] for r,h,pull,c in sections],
            lambda j,k,p:tone(sections[j][3],1.17 if k%2 else .91),TILE,"folded tiles")
    for j in range(n):
        corner = not j%steps
        g.tube([point(j,r,h,pull) for r,h,pull,c in sections[2:]],
               [.37,.33,.27,.17] if corner else [.198,.179,.164,.12],
               GOLD if corner else JADE,METAL if corner else TILE,4,"ridge rib")
        if corner:
            v = V(point(j,.98,.148,3.19))
            g.tube([v,v+Y*.83,V((v.x*1.034,v.y+1.41,v.z*1.034))],
                   [.41,.531,.12],GOLD,METAL,5,"corner finial")
    g.tube([point(j,.997,.041,3.09) for j in range(n+1)],.267,GOLD,METAL,4,"eaves")


def gazebo(g,side):
    def site(p):
        return V((side*(79.71+p[0]),p[1],.46+p[2]))
    g.place = site
    g.turn(0,0,[(13.87,10.12,SHALE),(15.24,10.17,PEARL),(16.14,9.77,FOAM)],
           6,TILE,"deck")
    for j in range(6):
        a = pi/6.+j*pi/3.
        x,z = 7.35*cos(a),7.35*sin(a)
        g.turn(x,z,[(16.,1.47,GREEN),(17.04,1.56,PEARL),(17.83,1.02,GOLD),
                    (18.47,.85,RED),(27.72,.739,RED),(28.53,.98,LACQUER),
                    (29.71,1.62,GOLD),(30.02,2.13,JADE)],7,TIMBER,"vermilion post")
        b = a+pi/3.
        u,v = 7.35*cos(b),7.35*sin(b)
        for y,w,c in ((18.46,.59,JADE),(27.41,.673,GOLD),(28.8,1.52,GREEN)):
            g.beam((x,y,z),(u,y,v),w,.92,c,TIMBER,"crossbeam")
        g.turn(x*1.42,z*1.42,[(24.21,.19,RED),(25.36,.34,GOLD),(26.43,1.18,ROSE),
                              (27.83,1.16,MOON),(28.64,.32,GOLD),(31.69,.11,BROWN)],
               7,FLAME,"wind lamp")
    roof(g,29.51,14.31,7.33,5)
    g.turn(0,0,[(33.34,4.06,JADE),(35.62,4.56,LACQUER),(38.09,4.32,RED),
                (39.02,5.47,GOLD)],12,TIMBER,"clerestory")
    roof(g,37.32,8.93,7.77,4)
    g.turn(0,0,[(44.81,2.46,GREEN),(45.87,2.02,FOAM),(46.43,.67,GOLD),(47.37,1.39,GOLD),
                (48.24,1.063,SUN),(51.41,.08,BRONZE)],8,METAL,"crown")
    g.place = V


def festival(g):
    bank(g)
    for side in SIDES:
        steps(g,side)
    white_jade(g)


def arcades(g):
    for side in SIDES:
        galleries(g,side)
        gazebo(g,side)


def fires(g):
    for side in SIDES:
        offering(g,side)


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
        area = np.inf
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
    print("CHECK",sum(draws),lo,hi,area,counts,flush=True)
    assert (lo>=(-94.001,-10.,-22.)).all() and (hi<=(94.001,62.,22.)).all()
    assert len(draws)==7 and sum(draws)==sum(counts.values())<=58000 and area>0.
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),
                triangles_by_draw=draws,min=lo.tolist(),max=hi.tolist(),
                min_triangle_area=area,sections=counts,parts=parts,deck_y=14.)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g = Hall("Harvest Moon Embankment")
    counts = {}
    for section in (festival,arcades,moon_wall,fires):
        i = len(g.faces)
        section(g)
        counts[section.__name__] = sum(len(f)-2 for f in g.faces[i:])
    materials = [
        material("Moon-white stone",.72,0.,(.027,.028,.032)),
        material("Fire-gilt bronze",.34,.47,(.118,.039,.004)),
        material("Red lacquer",.51,.08,(.022,.002,.002)),
        material("Sea green glaze",.31,.145,(.003,.016,.021)),
        material("Lapis intaglio",.53,.059,(.004,.005,.016)),
        material("Fire opal",.27,.01,(1.12,.37,.05)),
        material("Harvest moon",.48,.035,(.38,.18,.067))]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/"weir.glb"
    painted_glb(obj,path)
    stats = review(path,counts,dict(g.parts))
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"lantern_weir.blend"))=={"FINISHED"}
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS Harvest Moon Embankment",stats["triangles"],flush=True)


if __name__=="__main__":
    build()
