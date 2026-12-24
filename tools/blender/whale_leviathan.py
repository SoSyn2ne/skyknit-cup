"""Aster, the humpback ferry of the Sky Islands.

Modelled in Godot metres. The snout points down -Z. The near eye is on
+X and the garden saddle sits at (0,72,-41). The pavilion is separate.
"""
from bisect import bisect_right
from functools import lru_cache
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
import json
import random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, ROOT, V, X, Y, Z, bez, blend, inspect, material, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/whale"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/whale_leviathan"
SKIN, BELLY, FOIL, JADE, IRIS, TIDE, GLINT = range(7)
SIDES = (-1,1)
ABYSS, INK, INDIGO, BLUE, HAZE = "08122c", "0b2140", "143960", "21547b", "6094b0"
GROOVE, LILAC, BONE, IVORY = "5e687e", "a9bad0", "e6dcce", "fff1d3"
COPPER, BRONZE, GOLD, SUN = "843c21", "bd691b", "ffc044", "ffec9d"
DEEP, TEAL, GREEN, MINT, AQUA, ICE = "064563", "07858f", "22d2bc", "39d3d3", "50ffe5", "e0fffc"
RED, ORANGE = "c83022", "ff7734"

# Longitudinal datum, half beam, belly and crown. The first tiny section
# rounds over the nose and the last one tapers into the fork of the flukes.
HULL = [
    (-180.4,.26,8.65,9.36),(-180,3,6,12),(-178,15,-3,20),
    (-169,34,-16,30),(-153,49,-30,38),(-134,59,-43,47),
    (-115,64.7,-51,55),(-98,66.4,-57,61),(-80,69,-64,67),
    (-62,71.5,-68,70.2),(-41,72,-69,72),(-21,71,-68,70.6),
    (0,68,-62,67.5),(28,60,-53,61),(57,49,-43,51),
    (84,38,-33,42),(112,28,-23,33),(139,19,-14,21),
    (165,13,-7,14),(192,8.5,-8,6),(215,7,-5,6),
    (230,5.3,-4,6),(246,3,-2,4),(248,.31,.9,1.21)]
LIP = [
    (-180.4,9.),(-178,9.67),(-167,9.),(-153,6.45),(-136,2.98),
    (-124,-1.67),(-113,-8.17),(-102,-11.91),(-94,-12.67),
    (-82,-11.08),(-69,-13.88),(-44,-19.93),(-12,-24.4),
    (19,-25.2),(57,-21.1),(108,-11.3),(165,-1.4),
    (192,-2.71),(223,-1.61),(246,-.38),(248,1.06)]
FLIPPER = [
    (52.,-21.,-57.,16.,5.6),(61.,-22.,-57.,21.,8.1),
    (70.,-27.,-55.,22.,8.6),(83.,-39.1,-52.,21.4,7.4),
    (110.,-51.,-41.,18.3,6.1),(137.,-65.,-23.,16.1,5.3),
    (163.,-71.,-1.,13.3,4.1),(184.,-66.,25.,7.8,2.61),
    (190.,-60.,36.,4.1,1.44),(193.,-56.,43.,.44,.26)]
FLUKE = [
    (-1.6,1.,225.,20.5,4.2),(4.,.9,225.6,22.1,4.61),
    (15.,1.,229.2,24.4,5.43),(29.,2.7,231.2,21.3,5.1),
    (49.,4.6,235.9,14.8,3.61),(65.,6.2,245.1,8.6,2.03),
    (72.,8.1,256.5,4.2,1.14),(74.,10.3,264.,.41,.31)]


def sat(x):
    return min(1.,max(0.,x))


def smooth(a,b,x):
    t = sat((x-a)/(b-a))
    return t*t*(3.-2.*t)


def section(table,z):
    # Limited cubic Hermite interpolation keeps the poles, narrowing torso
    # and hand-placed deck footprint free from overshoot.
    i = min(len(table)-2,max(0,bisect_right(table,(z,float("inf")))-1))
    p,a,b,q = (table[max(0,min(k,len(table)-1))] for k in (i-1,i,i+1,i+2))
    h = b[0]-a[0]
    t = sat((z-a[0])/h)
    result = []
    for k in range(1,len(a)):
        d = (b[k]-a[k])/h
        left = (a[k]-p[k])/(a[0]-p[0]) if p!=a else d
        right = (q[k]-b[k])/(q[0]-b[0]) if q!=b else d
        l = 0. if d*left<=0 else 2*d*left/(d+left)
        r = 0. if d*right<=0 else 2*d*right/(d+right)
        result.append(a[k]+t*t*(3.-2.*t)*(b[k]-a[k])+h*t*(1.-t)*((1.-t)*l-t*r))
    return tuple(result)


@lru_cache(maxsize=16384)
def shape(z):
    w,lo,hi = section(HULL,z)
    mid = 1.+8.*smooth(-167.,-180.,z)+.05*smooth(246.,248.,z)
    return w,mid,mid-lo,hi-mid,section(LIP,z)[0]


def sidewall(y,z):
    w,mid,down,up,_ = shape(z)
    return w*sqrt(max(0.,1.-((y-mid)/(up if y>mid else down))**2))


def point(a,z,h=0.):
    w,mid,down,up,_ = shape(z)
    return V(((w+h)*sin(a),mid+((up if cos(a)>0 else down)+h)*cos(a),z))


def surface(a,z):
    """Local frame on a cross-section, azimuth measured from zenith."""
    p = point(a,z)
    tangent = (point(a+.002,z)-point(a-.002,z)).normalized()
    forward = (point(a,z+.01)-point(a,z-.01)).normalized()
    normal = forward.cross(tangent).normalized()
    return p,tangent,normal


def marbling(p):
    x,y,z = p
    return (.42*sin(.146*x+.194*z+.66*sin(.41*y))*cos(.216*y-.099*z)
            +.29*cos(.41*x-.318*y+.16*z)*sin(.49*z+.28*x)
            +.19*sin(.68*x-.53*z+.44*y)*cos(.32*x+.58*y)
            +.17*cos(2.9*y+x+.91*z)*sin(.92*x+.83*y))


def blue(p):
    x,y,z = p
    mottling = marbling(p)
    ridge = .43+.21*sin(.067*z+.053*y-.028*x)*cos(.071*x+.039*z)
    gloss = smooth(6.,67.,y)
    body = blend(INDIGO,BLUE,sat(ridge+.39*mottling))
    body = blend(body,HAZE,sat((mottling-.4)*.86+.14*gloss))
    return tone(body,.71+.45*gloss+.31*mottling)


class Cetacean(Carving):
    def patch(self,rings,colors,mat,part):
        """Keep local paint free of the architectural grain in Carving."""
        start = len(self.vertices)
        self.piece(rings,"ffffff",mat,part,smooth=True)
        for i,rgb in enumerate(colors):
            self.pigment[start+i] = (*rgb,1.)
        assert len(colors)==len(self.vertices)-start

    def jewel(self,p,u,v,r,d,color,mat,part="moonstone",n=10):
        p,u,v = V(p),V(u),V(v)
        out = u.cross(v).normalized()
        self.piece([[p+(u*cos(tau*i/n)+v*sin(tau*i/n))*r*w+out*d*h for i in range(n)]
                    for w,h in ((1.,-.27),(.91,.21),(.57,.77),(.13,1.))],
                   lambda j,i,p:tone(color,(.59,1.27,.93,1.41)[j]),mat,part,True)

    def line(self,path,radius,c=GOLD,mat=FOIL,n=6,part="inlay"):
        if isinstance(radius,list):
            assert len(path)==len(radius),(part,len(path),len(radius))
        self.tube(path,radius,c,mat,n=n,detail=part)
        for k in range(len(self.materials)-2-(len(path)-1)*n,len(self.materials)-2):
            self.materials[k]=(mat,True)


def torso(g):
    # The lower arc has eighteen six-sample grooves that run from the corners
    # of the jaw into the pale belly. Their relief fades at the tail stock.
    from math import acos
    main,lower = 74,108
    stations = []
    for i,(a,b) in enumerate(zip(HULL,HULL[1:])):
        gap = 1.79 if a[0]<-73 else (2.88 if a[0]<64 else 5.16)
        sections = max(2,round((b[0]-a[0])/gap))
        stations.extend(a[0]+(b[0]-a[0])*j/sections for j in range(sections))
    stations.append(HULL[-1][0])
    rings,colors = [],[]
    for z in stations:
        w,mid,down,up,y = shape(z)
        lip = acos(min(.99,max(-.99,(y-mid)/(up if y>mid else down))))
        ring = []
        for i in range(main):
            a = (2*i/main-1)*lip
            p = point(a,z)
            eyeline = exp(-((z+98.)/12.2)**2-((p.y-2.)/7.1)**2)
            edge = exp(-((p.y-y)/2.27)**2)
            p.x *= 1.-.011*eyeline
            roll = smooth(-180.,-172.,z)*smooth(-70.,-98.,z)
            p.x += sin(a)*roll*(.87*exp(-((p.y-y-3.27)/2.6)**2)-.54*edge)
            color = blue(p)
            color = blend(color,ABYSS,sat(edge*.76+eyeline*.73))
            ring.append(p)
            colors.append(color)
        for i in range(lower):
            t = i/lower
            a = lip+t*(tau-2.*lip)
            line = (1.+cos(tau*(i/6+.067*sin(5.*a+z*.046))))*.5
            crease = line**3.21
            strength = smooth(-180.,-153.,z)*smooth(84.,-28.,z)
            groove = .78*line+.25*crease
            h = (1.-1.67*groove)*strength*min(1.,t*50.,(1.-t)*50.)
            p = point(a,z,h)
            tint = blend(BONE,IVORY,.46+.35*cos(3.1*a+z*.07))
            tint = blend(tint,GROOVE,sat(.64*crease*strength+.095-.07*marbling(p)))
            dark = smooth(2.7,.0,min(i,lower-i))*smooth(110.,-21.,z)
            flank = smooth(16.,207.,z)*(.31+.51*abs(sin(a))**3)
            tint = blend(tint,blue(p),sat(flank+.8*dark))
            ring.append(p)
            colors.append(tint)
        rings.append(ring)
    g.patch(rings,colors,SKIN,"whale skin and ventral pleats")
    for j in range(len(stations)-1):
        for i in range(main,main+lower):
            g.materials[j*(main+lower)+i] = (BELLY,True)


def mouth(g):
    for s in SIDES:
        # The upper lip curls slightly over the throat. A narrow blue-black
        # crease separates it from the brighter padded rim of the lower jaw.
        for offset,radius,color,mat in ((-1.63,1.04,BONE,BELLY),(.04,.73,ABYSS,SKIN),
                                        (1.38,.73,INDIGO,SKIN)):
            path,radii = [],[]
            for i in range(54):
                t = i/53
                z = -180.29+104.*t**1.39
                gain = .086+.93*smooth(0.,.12,t)*smooth(1.,.73,t)
                y = shape(z)[4]+offset*gain
                path.append((s*(sidewall(y,z)+.17*gain),y,z))
                radii.append(radius*gain)
            g.line(path,radii,color,mat,n=8,part="curved lip")
        for j in range(11):
            z = -176.85+5.33*j+.7*sin(5.3*j)
            y = shape(z)[4]+3.55+.44*cos(j*2.71)
            n = V((s,.25,-(sidewall(y,z+.4)-sidewall(y,z-.4))/.8)).normalized()
            p = V((s*sidewall(y,z),y,z))
            r = 1.39+.72*sin(.82*j)**2
            g.disk(p+n*.43,n,r,r*.87,r*.87,BLUE,SKIN,"rostral tubercle",n=10)
            g.disk(p+n*(.43+.78*r),n,r*.53,r*.51,r*.51,INDIGO,SKIN,"knuckle",n=9)
            g.disk(p+n*(.56+1.09*r),n,r*.18,r*.21,.26,HAZE,BELLY,"pore",n=6)


def bonnet(g):
    # A central rostral ridge and two rows of sensory knobs. The gilded
    # accents separate the nearby nubs from the distant top silhouette.
    for col in (-1,0,1):
        path = []
        for i in range(24):
            t = i/23
            z = -179.17+(74. if col==0 else 62.)*t
            a = col*(.55+.13*cos(3.29*t))
            p,side,n = surface(a,z)
            path.append(p+n*.17)
            if i%2==0 and i>0:
                r = 1.71+.83*sin(i*.71+col)**2
                g.jewel(p,side,n.cross(side),r*1.27,r,BLUE,SKIN,"crown knob",10)
                g.disk(p+n*r*.84,n,r*.48,r*.49,r*.47,INDIGO,SKIN,"folded tubercle",n=8)
                if (col+i)%3==1:
                    g.disk(p+n*r*1.27,n,.39,.44,.27,GOLD,FOIL,"gold point",n=7)
        g.line(path,[.08+.71*sin(pi*i/23) for i in range(24)],
               GOLD if col==0 else HAZE,FOIL if col==0 else SKIN,part="rostrum")
    for s in SIDES:
        path = [point(s*(.031+.073*t),-110.+13.*t,.43) for t in (i/15 for i in range(16))]
        g.line(path,[.07+1.29*sin(pi*i/15) for i in range(16)],ABYSS,SKIN,8,"blowhole")
        g.line([p+X*s*1.41 for p in path],
               [.12+1.06*sin(pi*i/15) for i in range(16)],INDIGO,SKIN,8,"blowhole fold")


def aperture(t):
    slope = -.29+.44*t-.21*t*t
    h = .083+5.09*max(0.,1.-t*t)**.69
    return slope,h


def cornea(g,s):
    # Forward in the orbital chart is local +X. The pupil and highlights
    # protrude above a curved cream sclera. A ridge closes each corner.
    rings,colors = [],[]
    for i in range(33):
        t = i/16-1.
        mid,h = aperture(t)
        row = []
        for j in range(13):
            v = j/6.-1.
            d = 1.47+1.77*(1.-v*v)*(1.-.959*t*t)
            row.append((10.57*t,mid+h*v,d))
            shade = .25+.74*(1.-t*t)*(1.-v*v)
            colors.append(blend("836759","fff0ce",shade))
        row.extend([(10.57*t,mid+h,.069),(10.57*t,mid-h,.069)])
        colors.extend([tone(ABYSS,1.)]*2)
        rings.append(row)
    g.patch(rings,colors,IRIS,"ivory sclera")
    # Alternate aqua and ochre flecks across a lacquered radial iris. The
    # narrow limbal line remains distinct when seen from several gates away.
    pupil_u,pupil_v = -1.21,-.23
    rings,colors = [],[]
    levels = [(4.88,-.34,INK),(4.74,0.,ABYSS),(4.31,.07,TEAL),(3.79,.14,MINT),
              (3.37,.22,AQUA),(2.95,.276,SUN),(2.59,.31,DEEP),(2.41,.33,"04081a"),
              (1.61,.41,"030917"),(.61,.46,"050a16")]
    for r,d,c in levels:
        row = []
        for i in range(72):
            a = tau*i/72
            u,v = pupil_u+cos(a)*r,pupil_v+sin(a)*r*.97
            row.append((u,v,3.51-.014*u*u-.047*v*v+d))
            ray = .19*cos(21*a+.19*r)+.23*sin(16*a+.41*r)+.17*sin(33*a+.301*r)
            if 2.53<r<4.63:
                # The upper lid casts a shadow over the top of the iris.
                colors.append(tone(c,(.72-.42*sin(a))*(1.+ray)))
            else:
                colors.append(tone(c,.95+.11*ray))
        rings.append(row)
    start = len(g.materials)
    g.patch(rings,colors,IRIS,"starburst iris")
    for j in range(2,5):
        for i in range(72):
            if sin(tau*i/72)<-.02:
                g.materials[start+72*j+i]=(TIDE,True)
    for u,v,rx,ry,d in ((-1.32*s,1.18,.78,.64,3.94),(-.19*s,1.92,.31,.27,3.82),
                        (2.24*s,-1.72,.21,.32,3.64),(-2.18*s,.52,.19,.19,3.82)):
        g.disk((u+pupil_u,v+pupil_v,d),Z,rx,ry,.24,ICE,GLINT,"sky reflections",n=11)
    g.line([(.42+3.74*cos(t),-.27+3.38*sin(t),3.34)
            for t in (pi*(1.15+.51*i/12) for i in range(13))],
           [.026+.097*sin(pi*i/12) for i in range(13)],AQUA,TIDE,5,"iris caustic")


def eyelid(g,sign,width,lift,thick,depth,c):
    rings,colors = [],[]
    for i in range(31):
        t = i/15.-1.
        h = .069+max(0.,1.-t*t)**.65
        u = t*width
        m,r = aperture(t)
        center = m+sign*(r+lift*h)
        center += (t*.59-t*t*.73)*min(1.,lift*.37)
        edge = h*thick
        roll = []
        for j in range(10):
            a = tau*j/10
            v = center+sin(a)*edge
            d = .41+1.36*h+depth*cos(a)*(.23+.77*h)
            roll.append((u,v,d))
            shade = .65+.29*max(0.,cos(a))+.17*sin(a)*sign+.11*sin(.61*u+.51*v)
            colors.append(tone(c,shade))
        rings.append(roll)
    g.patch(rings,colors,SKIN,"sculpted eyelid")


def expression(g):
    for s in SIDES:
        # Charting all the relief onto the cheek lets each arc follow the
        # curvature of the head even beyond the edge of the orbit.
        def chart(p):
            u,v,d = p
            y,z = 1.26*v+2.,-98.-1.32*u
            return V((s*(sidewall(y,z)+d),y,z))
        g.place = chart
        cornea(g,s)
        for sign in SIDES:
            eyelid(g,sign,10.68,.034,.49,1.38,ABYSS)
            eyelid(g,sign,11.86,1.28,1.12,1.69,"335775")
            eyelid(g,sign,14.83,3.66,2.17,1.97,INDIGO)
            if sign==1:
                eyelid(g,sign,17.81,6.29,2.12,1.28,BLUE)
        # The eyelid folds flow back into the shoulder and the smile line.
        folds = [
            ((-34.,-10.3,-.61),(-17.,-3.4,2.1),(-7.,-17.29,2.84),(18.,-5.37,-.67)),
            ((-43.,-9.8,-.48),(-14.,1.14,2.65),(-14.,-17.43,2.81),(16.,-5.44,-.47)),
            ((-23.,-3.7,-.71),(-11.32,.48,1.51),(-2.,-14.06,3.12),(14.,-2.89,-.4)),
            ((-28.,.91,-.71),(-14.,-1.75,1.68),(-22.82,9.71,1.78),(-.9,13.88,-.43)),
            ((-20.7,4.2,-.58),(-13.74,17.91,2.24),(4.34,21.45,1.49),(23.6,4.28,-.81)),
            ((7.1,13.12,-.48),(16.14,8.93,2.74),(13.83,-4.78,1.62),(23.96,-2.7,-.77)),
            ((11.54,1.8,-.12),(16.39,4.42,1.68),(22.14,1.66,1.78),(39.04,12.43,-.47))]
        for i,control in enumerate(folds):
            path = bez(*control,n=23)
            w = (2.29,1.45,1.59,1.21,1.17,1.21,.83)[i]
            radii = [.143+w*sin(pi*j/23)**.69 for j in range(24)]
            g.line(path,radii,INDIGO if i%2 else BLUE,SKIN,9,"orbital folds")
            if i in (0,2,4,5):
                g.line([p-Y*(.91*radius) for p,radius in zip(path,radii)],
                       [r*.31 for r in radii],INK,SKIN,6,"creases")
        g.place = V


def limb_point(table,x,a):
    y,z,w,h = section(table,x)
    edge = cos(a)
    if table is FLIPPER:
        # Knuckles bow the leading edge, matching the separate raised bumps.
        gain = smooth(55.,72.,x)*smooth(193.,178.,x)
        ripples = (1.+cos((x-79.)*tau/10.32))**1.85
        z -= .74*gain*ripples*max(0.,-edge)**3.2
        camber = -.161*w*edge
    else:
        z += .94*max(0.,edge)**4*sin(.83*x)*smooth(74.,53.,x)
        camber = .104*w*(1.-edge*edge)
    back = h*sin(a)*(1.-.36*edge)
    return V((x,y+camber+back,z+w*edge))


def fin(g,s,table):
    pectoral = table is FLIPPER
    lo,hi = table[0][0],table[-1][0]
    rings,colors = [],[]
    steps = 66 if pectoral else 34
    count = 36 if pectoral else 24
    for j in range(steps+1):
        x = lo+(hi-lo)*j/steps
        row = []
        for i in range(count):
            a = tau*i/count
            p = limb_point(table,x,a)
            p.x *= s
            row.append(p)
            noise = marbling(p)
            if pectoral:
                pigment = smooth(59.,115.,x+noise*36.-cos(a)*9.)
                pigment = max(.57*max(0.,-sin(a)),pigment-.31*max(0.,noise-.36))
            else:
                pigment = sat(.21-.74*sin(a)+.21*noise+.37*max(0.,cos(a)))
            colors.append(blend(blue(p),tone(IVORY if pectoral else BONE,.88+noise*.21),pigment))
        rings.append(row)
    g.patch(rings,colors,BELLY if pectoral else SKIN,"pectoral" if pectoral else "fluke")
    if pectoral:
        for i in range(11):
            x = 79.+10.32*i
            p = limb_point(FLIPPER,x,pi-.11)
            p.x *= s
            n = V((s*(.39+.034*i),.24,-1.)).normalized()
            r = 2.66-.102*i+.31*sin(.94*i)
            g.disk(p,n,r,r*.74,r*.68,BONE if i>2 else HAZE,BELLY,"flipper knuckle",n=11)
            g.disk(p+n*r*.41,n,r*.57,r*.41,r*.48,IVORY,BELLY,"flipper bump",n=9)
        gilding(g,s)
    else:
        line = []
        for i in range(36):
            p = limb_point(table,4.+1.91*i,.48)
            p.x *= s
            line.append(p+Y*.14)
        g.line(line,[.062+.27*sin(pi*i/35) for i in range(36)],AQUA,TIDE,6,"luminous edge")


def gilding(g,s):
    def blade(p):
        x,t,h = p
        pos = limb_point(FLIPPER,x,t)
        pos.x *= s
        return pos+Y*h
    for row in range(3):
        points = []
        for i in range(56):
            t = i/55
            a = 1.32+.46*sin(t*6.54-.72)+.36*(row-1)*sin(pi*t)
            points.append((81.+t*106.,a,.24))
        radii = [.076+(.47 if row==1 else .28)*sin(pi*i/55) for i in range(56)]
        g.line([blade(p) for p in points],radii,GOLD if row==1 else BRONZE,FOIL,6,"feather inlay")
    for i in range(7):
        x = 97.+i*11.61
        a = 1.32+.46*sin((x-81)*6.54/106.-.72)
        direction = 1. if i%2 else -1.
        path = bez((x,a,.28),(x-7.24,a+.47*direction,.27),(x+6.,a+.89*direction,.31),
                   (x+10.3,a+.77*direction,.19),n=12)
        g.line([blade(p) for p in path],[.062+.41*sin(pi*j/12) for j in range(13)],
               GOLD,FOIL,n=6,part="swept fly")


def dorsal(g):
    profile = [(118.,12.6,9.41,24.4,ABYSS),(118.,29.3,9.41,24.4,ABYSS),
               (112.,36.,8.,20.51,INK),(107.,41.82,6.4,16.64,INDIGO),
               (105.,46.88,4.94,11.77,BLUE),(109.,50.17,3.66,8.04,BLUE),
               (114.,53.21,2.79,6.69,HAZE),(119.5,55.1,1.59,5.37,INDIGO),
               (124.,56.4,.29,.79,MINT)]
    g.tiers([(0,y,z,w,d) for z,y,w,d,c in profile],22,
            [c for z,y,w,d,c in profile],SKIN,"curved dorsal",smooth=True)


def sash(g,anchors,widths,n):
    path = bez(*anchors,n=n)
    hoops,edges = [],[[],[]]
    for i,p in enumerate(path):
        t = i/n
        d = (path[min(n,i+1)]-path[max(0,i-1)]).normalized()
        side = V((-d.y,d.x,0.))
        w = ((1.-t)**3*widths[0]+3*t*(1.-t)**2*widths[1]
             +3*t*t*(1.-t)*widths[2]+t**3*widths[3])
        hoops.append([p+side*x*w+Z*h for x,h in
                      ((-1.,-.31),(-1.,1.),(-.79,1.36),(-.21,1.69),
                       (.24,1.66),(.81,1.36),(1.,1.),(1.,-.31))])
        for j in range(2):
            edges[j].append(p+side*w*(2*j-1)+Z*1.13)
    g.piece(hoops,lambda i,j,p:(COPPER,BRONZE,DEEP,TEAL,TEAL,DEEP,BRONZE,COPPER)[j],
            JADE,"embroidered harness",True)
    for line in edges:
        g.line(line,.43,GOLD,FOIL,n=6,part="raised piping")


def filigree(g,path,w,tint=IVORY):
    line = bez(*path,n=6)
    rings = []
    for i,p in enumerate(line):
        d = line[min(i+1,6)]-line[max(0,i-1)]
        a = V((-d.y,d.x,0)).normalized()
        r = (.07+sin(pi*i/6)**.74*(1.14-i*.055))*w
        rings.append([p+a*x*r+Z*k*r for x,k in
                      ((-1.,0.),(-.37,.39),(.03,.48),(.73,.21),(1.,0.),(0.,-.31))])
    g.piece(rings,lambda j,i,p:tone(tint,(.46,.92,1.31,1.02,.69,.37)[i]),
            FOIL,"gilded feather",True)


def clasp(g):
    z,y = -51.,6.
    for i in range(8):
        a = tau*i/8
        center = V((z,y,3.01))
        u,v = V((cos(a),sin(a),0)),V((-sin(a),cos(a),0))
        loop = [center+u*(6.57-1.43*cos(t))+v*1.47*sin(t)
                for t in (j*tau/12 for j in range(13))]
        g.line(loop,.31,GOLD,FOIL,n=5,part="lacework")
    g.disk((z,y,2.48),Z,6.32,6.61,1.8,COPPER,FOIL,n=22)
    g.disk((z,y,3.74),Z,5.83,6.08,1.04,GOLD,FOIL,n=22)
    g.disk((z,y,4.39),Z,5.41,5.71,.83,DEEP,JADE,n=20)
    outline = [(z+r*cos(t),y+r*sin(t)*1.11) for t,r in
               ((tau*i/16,5.13 if i%4==0 else 3.73 if i%2==0 else 2.87) for i in range(16))]
    g.piece([[(u,v,k) for u,v in outline] for k in (4.73,5.33)],SUN,FOIL,"star setting")
    g.jewel((z,y,5.28),X,Y,3.2,1.41,GREEN,JADE,"cut emerald",8)
    g.disk((z-.68,y+.83,6.42),Z,.46,.44,.22,ICE,GLINT,"facet",n=7)
    g.line([(z,y-6.81,3.),(z,y-10.01,3.89)],.24,SUN)
    g.disk((z,y-9.9,3.84),Z,1.29,1.23,1.01,GOLD,FOIL,n=10)
    for j in range(-3,4):
        t = j/3.
        path = bez((z+t*.67,y-10.61,3.63),(z+1.43+t*1.87,y-14.47,3.42),
                   (z+2.09+t*2.49,y-16.08,4.39),(z+4.57+t*2.91,y-21.13+abs(t),5.1),n=6)
        g.line(path,[.28,.32,.37,.36,.45,.51,.54],
               RED if j%2 else ORANGE,SKIN,n=5,part="silk tassel")


def reins(g):
    # The two upper branches separate at the star brooch. One carries the
    # underside of the garden, the other bends around the eye then follows
    # the brow all the way down to the sensory ridge of the nose.
    for s in SIDES:
        g.place = lambda p: V((s*(sidewall(p[1],p[0])+p[2]),p[1],p[0]))
        sash(g,[(-51.,6.,.01),(-48.,27.,.03),(-22.,36.,.03),(-41.,63.,.03)],
             [1.83,3.49,6.92,7.87],18)
        sash(g,[(-51.,6.,.01),(-66.,37.,.03),(-89.,39.,.03),(-132.1,23.,.03)],
             [1.78,3.61,4.53,.24],27)
        sash(g,[(-51.,5.,.12),(-39.,-21.,.03),(-2.,-9.,.03),(22.,-35.,.03)],
             [1.31,4.26,8.46,5.94],22)
        # Pearl feathers fill the crescent at the rear of the pectoral.
        for j in range(11):
            t = j/10
            x,y = -41.+t*34.4,-4.3-9.5*t-2.09*sin(pi*t)
            filigree(g,[(x,y,1.61),(x-.4,y-2.69,2.77),(x+4.4,y-5.49,1.93),
                        (x+5.9,y-4.24,1.62)],.99+.28*t)
        for j in range(8):
            z,y = -64.-j*6.11,23.58+7.41*sin(pi*(j+1)/10)
            filigree(g,[(z,y,1.24),(z-2.16,y-1.08,1.77),(z-4.61,y+2.19,1.77),
                        (z-7.,y+1.83,1.22)],.71,GOLD)
        for j in range(3):
            z,y = 4.55-j*9.6,-20.+j*1.78
            scroll = []
            for i in range(19):
                a = i/18
                r = 4.61*(1.-a)+.46
                scroll.append((z+r*cos(a*7.91),y+r*sin(a*7.91),1.72))
            g.line(scroll,[.49-.019*i for i in range(19)],GOLD,FOIL,5,"wave curl")
        g.line(bez((-124.,25.42,1.31),(-131.,22.01,1.71),
                   (-142.11,25.12,1.07),(-139.52,29.3,.51),n=14),
               [.61-.031*i for i in range(15)],GOLD,FOIL,n=6,part="brow terminal")
        clasp(g)
        g.place = V
    # The ventral strap is a single continuous solid under the belly.
    hoops,edges = [],[[],[]]
    for j in range(47):
        u = j/46
        a = 2.176+(tau-4.352)*u
        z = 18.21+8.7*sin(pi*u)
        rings = []
        for e,d in ((-5.75,-.44),(-5.75,1.46),(-4.51,1.64),(0.,1.72),
                    (4.51,1.64),(5.75,1.46),(5.75,-.44)):
            rings.append(point(a,z+e,d))
        hoops.append(rings)
        edges[0].append(rings[1])
        edges[1].append(rings[-2])
    g.piece(hoops,lambda j,i,p:(BRONZE,GOLD,DEEP,TEAL,DEEP,GOLD,BRONZE)[i],
            JADE,"ventral strap",True)
    for edge in edges:
        g.line(edge,.43,GOLD,FOIL,n=6,part="ventral piping")
    # The central stretch is recessed into the pavilion plinth.
    hoops = []
    for j in range(27):
        a = -.542+1.084*j/26.
        hoops.append([point(a,-41.+z,d) for z,d in
                      ((-7.75,-.39),(-7.75,.47),(-7.26,.71),(0.,.77),
                       (7.26,.71),(7.75,.47),(7.75,-.39))])
    g.piece(hoops,lambda j,i,p:(BRONZE,GOLD,DEEP,TEAL,DEEP,GOLD,BRONZE)[i],
            JADE,"garden girth",True)


def star(g,p,r,shine):
    u,v = X,Y
    if shine:
        rows = []
        for h,k in ((.03,1.),(.49,.16)):
            row = []
            for i in range(12):
                a = tau*i/12
                width = 2.4 if i%2==0 else .32
                row.append(p+Z*h*r+(u*cos(a)+v*sin(a))*k*width*r)
            rows.append(row)
        g.piece(rows,AQUA,TIDE,"etched star")
    g.disk(p+Z*.13,Z,r*.78,r*.78,r*.88,AQUA,TIDE,"luminous node",n=7)
    if shine:
        g.disk(p+Z*(r*.73+.12),Z,r*.34,r*.34,r*.27,ICE,GLINT,"starlight",n=6)


def fleck(g,center,r,light):
    # A simple faceted bead catches the light even at the grazing angle
    # of the flight camera. All flecks have a closed underside.
    g.piece([[center+V((cos(a)*k*r,sin(a)*k*r,h*r)) for a in (j*tau/4 for j in range(4))]
             for h,k in ((-.18,1.),(.39,.26))],ICE if light else HAZE,
            TIDE if light else SKIN,"plankton")


def stars(g):
    # In the flank chart the first coordinate runs from the head to the tail
    # and the second is elevation above the whale's midplane.
    sky = [
        [(-29.,13.),(-19.,21.),(-7.,15.4),(5.,17.),(21.,6.1),(38.,8.8),(58.,-6.1)],
        [(-19.,21.),(-4.,31.),(9.,28.4),(28.,33.6),(31.,25.),(38.,8.8)],
        [(-39.,-2.),(-28.1,3.1),(-12.5,-6.1),(5.,-5.4),(21.,6.1)],
        [(58.,-6.1),(66.,8.1),(80.,10.71),(89.,20.1),(101.,17.),
         (115.,8.2),(131.,9.9),(142.,5.27)],
        [(-123.,11.4),(-109.,18.6),(-102.,23.1),(-86.,19.41),(-74.,12.74)],
        [(-68.,55.),(-82.,45.),(-98.,43.),(-106.,38.3)]]
    rng = random.Random(3075)
    for s in SIDES:
        g.place = lambda p: V((s*(sidewall(p[1],p[0])+p[2]),p[1],p[0]))
        seen = set()
        for k,path in enumerate(sky):
            for j,(z,y) in enumerate(path):
                if (z,y) not in seen:
                    seen.add((z,y))
                    star(g,V((z,y,.57)),.47+.39*rng.random(),(j+k)%3==1)
                if j==0:
                    continue
                a = V((*path[j-1],.47))
                b = V((z,y,.47))
                line = [a.lerp(b,i/6) for i in range(7)]
                g.line(line,.095 if k<4 else .069,AQUA,TIDE,4,"celestial chart")
                for i in range(3):
                    p = a.lerp(b,rng.random())
                    p.y += rng.uniform(-2.41,2.41)
                    fleck(g,p,.31*rng.random()+.117,True)
        # Phosphorescence gathers at the brow, then scatters aft like spray.
        for y0,z0,w,h,count in ((23.,-95.,28.,4.6,52),(-4.,-73.,8.,2.,19),
                                (17.,12.,48.,21.,84),(8.,91.,31.,13.,42)):
            for i in range(count):
                p = V((z0+rng.uniform(-w,w),y0+rng.uniform(-h,h),rng.uniform(.23,.46)))
                fleck(g,p,.139+.39*rng.random()**2,i%4==0)
        g.place = V


def shoulder(g,s):
    # Tendon folds close the upper line of the projecting fin into the flank.
    g.place = lambda p: V((s*(sidewall(p[1],p[0])+p[2]),p[1],p[0]))
    for i in range(3):
        line = bez((-91.+2.8*i,-21.64-i*3.18,-1.09),(-84.,-4.89-i*2.6,2.12),
                   (-43.,-19.22-i*1.73,2.46),(-20.,-24.23-i*2.03,-1.18),n=20)
        g.line(line,[.091+1.67*sin(pi*j/20) for j in range(21)],
               (INDIGO,HAZE,LILAC)[i],SKIN,7,"shoulder fold")
    g.place = V


def build():
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Cetacean("Aster • The whale of morning")
    census = {}
    for sculpt in (torso,mouth,bonnet,expression,dorsal,reins,stars):
        start = len(g.faces)
        sculpt(g)
        census[sculpt.__name__] = sum(len(f)-2 for f in g.faces[start:])
    for s in SIDES:
        start = len(g.faces)
        for table in (FLIPPER,FLUKE):
            fin(g,s,table)
        shoulder(g,s)
        census["fins_"+str(s)] = sum(len(f)-2 for f in g.faces[start:])
    count = sum(census.values())
    # Check cross-sections separately from the outer swept pectoral silhouette.
    # The upper envelope over x=80 must lie below the fast lane at eye height.
    ceiling = max(h for x,d,h in g.vertices if abs(x)>80.)
    print("Aster",count,census,"outer ceiling",ceiling,flush=True)
    assert ceiling<=-25.,ceiling
    assert count<=155000,count
    mats = [material("Indigo whale skin",.46,.056,(.003,.012,.035)),
            material("Pleated nacre",.52,.017,(.063,.047,.034)),
            material("Gilded saddle",.29,.53,(.067,.029,.004)),
            material("Carved turquoise",.31,.17,(.004,.051,.051)),
            material("Glossy cornea",.14,.04),
            material("Star chart",.31,.09,(.018,.79,.71)),
            material("Eye light",.17,.03,(1.13,1.58,1.76))]
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/"whale.glb"
    painted_glb(obj,path)
    audit = inspect(path,g.parts)
    assert audit["triangles"]==count and audit["primitives"]==len(mats)
    for (lo,hi),(a,b) in zip(audit["bounds"],[(-194.,194.),(-81.,74.),(-182.,266.)]):
        assert a<=lo<hi<=b,(a,lo,hi,b)
    audit.update(sections=HULL,pectoral=FLIPPER,flukes=FLUKE,forward="-Z",
                 deck=[0,72,-41],near_eye=[68,2,-98],outer_ceiling=ceiling,triangles_by_region=census)
    (QA/"glb-audit.json").write_text(json.dumps(audit,indent=2),encoding="utf8")
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"whale.blend"))=={"FINISHED"}
    print("PASS Aster",count,"triangles")


if __name__=="__main__":
    build()
