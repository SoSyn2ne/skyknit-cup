"""Hand-shaped ships for the fjord, water at Y=0 and the prow facing Godot +Z.
Run from the repository using tools/world_tour_blender.ps1 -Model fjord_ship.
"""
from functools import lru_cache
import json
from math import pi, tau, sin, cos
from pathlib import Path
import struct

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / "artifacts/grand-prix/world-tour/qa/fjord_ship"
ART = ROOT / "godot/art/fjord"
WOOD = ("6F3824", "924524", "AD5A2F", "884228", "B36233", "A9542A", "86432B")
OAK, RIDGE, BOARD, PITCH = "643122", "CD8547", "AC683D", "321B23"
CORD, HEMP, FLAX = "8A4A28", "CB8A44", "EDD191"
GOLD, BRASS, LIGHT, DARK = "F3A83F", "CF7432", "FFDB7E", "855029"
RED, RUBY, MAROON = "C51E27", "EE3532", "891629"
NAVY, BLUE, PINE, TEAL = "16334D", "255276", "133836", "186963"
LINEN, CREAM = "FFE2AE", "FFF0C9"
IRON, EYE = "445472", "FFE879"
X, Y, Z = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1))
verts, faces, paint = [], [], []
scale = 1.
small = False


def point(p):
    x, y, z = p
    verts.append((x*scale, -z*scale, y*scale))
    return len(verts)-1


def polygon(indices, color, material=None):
    if material is None:
        material = 1 if color in (GOLD, BRASS, LIGHT, DARK, IRON) else 0
    faces.append(indices)
    paint.append((color, material))


def strip(a, b, color, material=None, flip=False, closed=False):
    for j in range(0 if closed else 1, len(a)):
        q = [a[j-1], a[j], b[j], b[j-1]]
        c = color[j % len(color)] if isinstance(color, tuple) else color
        polygon(q[::-1] if flip else q, c, material)


def sweep(path, r, color, n=7, up=X, mat=None, caps=True):
    """Parallel-transported sections for neck carvings, bent wood and rigging."""
    centers = list(map(Vector,path))
    first = up
    prev = None
    for i, center in enumerate(centers):
        d = (centers[min(len(centers)-1,i+1)]-centers[max(0,i-1)]).normalized()
        first = first-d.dot(first)*d
        if first.length_squared < .001:
            first = d.orthogonal()
        first.normalize()
        second = d.cross(first)
        section = r[i] if isinstance(r,list) else r
        a, b = section if isinstance(section,tuple) else (section,section)
        ring = [point(center + a*cos(tau*j/n)*first + b*sin(tau*j/n)*second) for j in range(n)]
        if prev is not None:
            strip(prev,ring,color,mat,closed=True)
        elif caps:
            polygon(ring[::-1], color[0] if isinstance(color,tuple) else color, mat)
        prev = ring
    if caps:
        polygon(prev,color[0] if isinstance(color,tuple) else color,mat)


def rod(a, b, r, color, n=7):
    sweep([a,b],r,color,n)


def box(y,z,dx,dy,dz,col,x=0):
    lower, upper = [[point((x+u*dx/2, y+t*dy/2, z+v*dz/2))
                    for u,v in ((1,-1),(-1,-1),(-1,1),(1,1))] for t in (-1,1)]
    strip(lower,upper,col,closed=True)
    polygon(lower[::-1],col)
    polygon(upper,col)


def frame(y,z,span,colors):
    rod((-span,y,z),(span,y,z),.43,colors,8)


def disc(x,y,z,side,profile,n,tint=None):
    """Revolved concentric shield, boss and rim. Profile grows along outward normal."""
    previous = None
    for depth,radius,col in profile:
        ring = [point((x+side*depth, y+radius*cos(tau*j/n), z+side*radius*sin(tau*j/n)))
                for j in range(n)]
        if previous:
            strip(previous,ring,col,tint,closed=True)
        else:
            polygon(ring[::-1],col,tint)
        previous = ring
    polygon(previous,col,tint)


def flank(s, side, q=1., offset=0.):
    # The rising keel and tulip-shaped gunwales follow different sheer curves.
    u = abs(s)
    rim = 6.75+5.7*u**3.8
    bottom = -3.12+12.7*u**5
    beam = .65+8.32*max(0.,1-u**2.05)**.86
    z = s*(37.8+7.65*q)
    width = beam*(.11+.89*sin(q*pi*.56)**.86)
    return (side*(width+offset),bottom+(rim-bottom)*q,z)


def hull():
    n, bands = (18,6) if small else (32,9)
    stations = [2*i/n-1. for i in range(n+1)]
    for side in (-1,1):
        for k in range(bands):
            low = [point(flank(t,side,k/bands,.11)) for t in stations]
            high = [point(flank(t,side,(k+1.)/bands,.01)) for t in stations]
            seam = [point(flank(t,side,(k+1.)/bands,.11)) for t in stations]
            strip(low,high,WOOD[(k+side)%len(WOOD)],flip=side>0)
            strip(high,seam,PITCH if k%4 else RIDGE,flip=side>0)
        gunwale = [flank(t,side,1.,.07) for t in stations]
        sweep(gunwale,.42,(BRASS,GOLD,LIGHT,GOLD,BRASS,DARK),6)
        if not small:
            sweep([flank(t,side,.722,.23) for t in stations],.17,LIGHT,5)
            sweep([flank(t,side,.37,.17) for t in stations],.22,GOLD,5)
            sweep([flank(t,side,.585,.19) for t in stations],.18,GOLD,5)
            # A two-strand chain is cut through the keel band on both sides.
            for sign in (1,-1):
                points = []
                for i in range(145):
                    t = i/72-1
                    phase = t*9*pi
                    q = .477 + sign*.075*sin(phase)
                    points.append(flank(t,side,q,.32+sign*.19*cos(phase)))
                sweep(points,.102, GOLD if sign>0 else LIGHT,4)
            # Return loops in raised brass, where shields end and the stems rise.
            for end in (-1,1):
                for phase in (-1,1):
                    ribbon = []
                    for i in range(50):
                        t=.623+.35*i/49
                        angle=3*tau*i/49
                        q=.842+.092*phase*sin(angle)
                        ribbon.append(flank(end*t,side,q,.26+.13*phase*cos(angle)))
                    sweep(ribbon,.102,LIGHT if phase>0 else GOLD,5)
                for i in range(6):
                    x,y,z=flank(end*(.649+.058*i),side,.845,.32)
                    disc(x,y,z,side,[(-.08,.19,DARK),(.07,.18,BRASS),(.16,.125,LIGHT)],8)
    last = None
    for j in range((8 if small else 14)+1):
        frac = j/(8 if small else 14)*2-1
        seam = []
        for t in stations:
            x,y,z = flank(t,1,.86)
            seam.append(point((x*frac,y,z)))
        if last:
            strip(last,seam,WOOD[(j+2)%len(WOOD)] if j%4 else BOARD)
        last = seam
    # Transverse plank seats, oarlocks, and the side shields.
    for i,z in enumerate(range(-21,24,7)):
        x,y,_ = flank(z/45.45,1)
        box(y-1.1,z,x*1.83,.46,1.4,RIDGE)
        for side in (-1,1):
            if not small:
                oar(z,side,x,y)
            p = z+3.4
            x0,y0,_ = flank(p/45.45,1)
            shield(side*(x0+.5),y0-.85,p,side,i)
            if not small:
                rod((x*side,y-.7,z),(x*side,y+1.,z),.44,OAK)
                rod((x*side,y+.75,z),(x*side,y+1.,z),.51,GOLD)
    for s in [-1,1]:
        # Hand-fitted keel joined to the upturned terminal blocks.
        sweep([(0,-1.,s*25),(0,2.5,s*36),(0,8.,s*41.8),(0,11.9,s*45.4)],
              [(.87,1.16),(1.35,2.25),(1.9,2.0),(1.16,1.6)],OAK,9)
    rod((0,-2.86,-29),(0,-2.86,29),.65,PITCH,6)


def shield(x,y,z,side,number):
    n = 12 if small else 24
    body = (RED,PINE,RED,RED,BLUE,RUBY,NAVY)[number] if not small else BLUE
    disc(x,y,z,side,[(-.31,2.45,OAK),(.10,2.53,DARK),(.28,2.43,GOLD),
                     (.26,2.21,LIGHT),(.18,2.18,BRASS),(.18,2.03,body)],n)
    # Four painted rays and their return hooks. Embossed rather than coplanar paint.
    for i in range(4):
        a0 = i*pi/2+number*.23
        band = []
        for radius,ang in ((.12,0),(.56,.56),(1.17,.87),(1.91,.75),(2.10,.56),
                           (2.04,.28),(1.75,.47),(1.46,.39),(1.21,.25),(.85,0)):
            a = a0+ang
            band.append(point((x+side*.197,y+radius*cos(a),z+side*radius*sin(a))))
        polygon(band[::-1],LINEN if number%2==0 else GOLD)
    disc(x,y,z,side,[(.19,.94,IRON),(.26,.96,DARK),(.36,.81,BRASS),
                     (.60,.68,LIGHT),(.79,.29,GOLD)],n//2)
    if not small:
        for i in range(8):
            a = tau*i/8
            disc(x,y+2.31*cos(a),z+side*2.31*sin(a),side,[(.25,.104,DARK),(.37,.066,LIGHT)],5)


def oar(z,side,x,y):
    a = Vector((side*(x-2.1),y+.63,z+.45))
    b = Vector((side*17.5,-.51,z-2.7))
    d = b-a
    sweep([a,a+.32*d,a+.68*d,a+.79*d,b],[.19,.27,.24,(.34,.52),(.33,.74)],
          (OAK,BOARD,RIDGE,WOOD[3],OAK,WOOD[2]),6,up=Y)
    for k in (.2,.69):
        rod(a+k*d,a+(k+.04)*d,.326,BRASS,6)


def dragon():
    # The forward stem runs up, curls toward the mast, then lunges forward.
    neck = [(0,7.45,41.),(0,10.6,44.),(0,13.8,45.3),(0,16.7,45.25),
            (0,19.6,44.2),(0,22.55,43.35),(0,24.1,44.),(0,25.07,45.7)]
    sweep(neck,[(1.66,2.14),(1.95,2.55),(1.77,2.25),(1.49,1.87),(1.36,1.68),
                (1.6,1.92),(1.87,2.26),(2.05,2.24)],(BOARD,OAK,WOOD[1],PITCH,OAK,WOOD[2]),12)
    for side in (-1,1):
        ridge = [flank(.72+.28*k/15,side,1.,.32) for k in range(16)]
        ridge += [(side*1.26,14.7,46.5),(side*1.27,16.6,46.35),
                  (side*1.18,19.75,45.31),(side*1.31,22.1,44.49),(side*1.52,23.41,45.92)]
        sweep(ridge,.23,LIGHT,6)
        backbone = [(side*x,y,z-1.17) for x,y,z in
                    [(1.4,9.4,42.2),(1.86,12.9,44.3),(1.53,15.1,44.9),
                     (1.36,17.6,44.69),(1.26,20.,43.95),(1.55,22.9,43.29)]]
        sweep(backbone,.21,GOLD,6)
        for sign in (-1,1):
            weave=[]
            for i in range(35):
                u=i/34
                z=.8*sin(pi*u)+44.12-u*.81+sign*.49*sin(u*4*pi)
                weave.append((side*(1.86-.40*u+.12*sign*cos(u*4*pi)),12.1+10.5*u,z))
            sweep(weave,.105,LIGHT if sign==1 else GOLD,5)
    # Brow, bridge, upper jaw and the separated lower jaw.
    sweep([(0,25.2,41.0),(0,25.1,42.7),(0,25.4,45.4),(0,24.92,47.1),
           (0,24.68,49.2),(0,24.20,51.35),(0,24.2,52.1)],
          [(1.05,1.39),(2.13,2.63),(2.5,2.39),(2.22,1.78),
           (1.72,.98),(1.82,1.11),(1.47,.84)], (BRASS,WOOD[3],BOARD,OAK,WOOD[1],PITCH),14)
    sweep([(0,23.67,44.7),(0,22.9,46.45),(0,21.6,48.29),(0,20.68,50.9),(0,20.83,51.6)],
          [(1.28,.97),(1.55,.87),(1.27,.58),(1.10,.57),(.93,.42)],
          (GOLD,RIDGE,BRASS,BOARD),10)
    sweep([(0,23.3,45.8),(0,22.92,46.9),(0,21.64,49.),(0,21.08,50.7)],
          [(1.06,.41),(.87,.34),(.75,.34),(.63,.23)],MAROON)
    for side in (-1,1):
        # Snout, tooth rows, gilt brows and inset pupils carved into each side.
        sweep([(side*1.42,24.46,51.8),(side*1.61,25.,52.08),(side*1.43,25.40,51.52),
               (side*1.43,25.44,50.91),(side*1.63,25.11,50.12)], [.28,.4,.44,.4,.22],GOLD)
        sweep([(side*2.0,25.05,46.76),(side*2.01,24.55,47.24),(side*1.79,24.05,48.84),
               (side*1.76,23.73,50.53),(side*1.45,23.63,51.81)],
              [.33,.24,.19,.23,.27],LIGHT)
        for i in range(5):
            z=47.51+i*.89
            y=23.96-i*.126
            length=1.38 if i==4 else .63+.11*cos(i)
            sweep([(side*1.12,y,z),(side*1.10,y-length*.56,z+.10),
                   (side*1.05,y-length,z-.12)], [.28,.19,.015],CREAM,6)
            if i>0:
                y = 22.6-.36*i
                sweep([(side*.89,y,z-.30),(side*.91,y+.40+.12*(i%2),z-.24)],[.20,.02],LINEN,5)
        disc(2.06*side,25.87,46.39,side,[(-.20,.91,PITCH),(.35,.84,BRASS),(.58,.69,GOLD),
                                        (.63,.54,PITCH),(.66,.48,PITCH)],14)
        disc(2.06*side,25.84,46.56,side,[(.67,.35,EYE),(.74,.285,EYE)],12,3)
        sweep([(side*1.32,27.35,41.16),(side*1.97,27.62,42.77),(side*2.28,27.24,44.18),
               (side*2.31,26.93,46.03),(side*2.09,26.53,47.33)],
              [.19,.42,.47,.40,.19],LIGHT,7)
        # A swept ear, an ivory horn and spiral locks on the carved mane.
        sweep([(side*1.8,26.14,43.68),(side*2.3,27.4,42.19),(side*2.83,27.81,40.32),
               (side*3.1,28.44,38.47)], [1.,.94,.55,.02],(BRASS,GOLD,LIGHT,RIDGE),8)
        sweep([(side*.66,27.24,44.5),(side*1.05,28.3,43.74),(side*1.75,29.21,41.37)],
              [.76,.59,.03],(GOLD,LIGHT,CREAM,BRASS),8)
        for y,z,rad in [(25.2,42.8,1.78),(23.53,41.21,1.1),(21.68,41.47,.94)]:
            path = [(side*1.53,y-.34,z+rad*1.11)]
            size = [.50]
            for i in range(19):
                angle=i*.43
                distance=rad*(1.-.82*i/18.)
                path.append((side*(1.74+.51*i/18),y+sin(angle)*distance,z+cos(angle)*distance))
                size.append(.39-.20*i/18.)
            sweep(path,size,(GOLD,BRASS,GOLD,LIGHT),6)
        whisker = [(side*1.44,24.58,49.4),(side*2.48,24.48,48.31),
                   (side*3.56,23.47,46.93),(side*3.69,23.10,45.01),
                   (side*3.36,23.63,44.18),(side*3.06,24.32,44.48)]
        sweep(whisker,[.18,.19,.16,.14,.12,.035],LIGHT,5)


def tail():
    path=[(0,6.,-40),(0,11.8,-45.34),(0,13.39,-48.9),(0,16.86,-50.91),(0,19.54,-50.68),
          (0,21.51,-48.8),(0,22.36,-46.32),(0,21.94,-43.9),(0,20.55,-42.37),
          (0,18.43,-42.08),(0,17.08,-43.87),(0,17.0,-45.6),(0,18.25,-46.91),(0,19.02,-46.42)]
    width=[2.4,2.17,1.92,1.71,1.55,1.32,1.12,1.,.87,.78,.69,.51,.4,.35]
    sweep(path,width, (WOOD[3],GOLD,WOOD[4],DARK,WOOD[3],GOLD),8)
    for side in (-1,1):
        sweep([(side*r,y,z) for (_,y,z),r in zip(path,width)],.19,LIGHT,5)
    if not small:
        for i in range(2,6):
            _, y, z = path[i]
            sweep([(0,y,z),(0,y+3+i*.18,z-1.15),(0,y+4.,z-.65)],[1.3,.63,.025],GOLD,5)


def spar():
    rod((0,4.9,0),(0,69.4,0),[1.28,.66],(WOOD[4],BOARD,OAK,WOOD[1]),12)
    # Belaying collars, iron joinery and the crow's nest below the masthead.
    for y in [6.6,9.3,14.3,29.,48.,57.7,61.,66.,68.6]:
        r=1.52-y*.008
        rod((0,y,0),(0,y+.46,0),r,GOLD,10)
        if not small:
            for j in range(3):
                y+=.24
                rod((0,y+.36,0),(0,y+.54,0),r-.032*j,HEMP if j%2 else CORD,10)
    if not small:
        sweep([(0,60.15,0),(0,60.88,0),(0,61.38,0),(0,63.55,0)],
              [1.14,2.26,3.84,4.09],(WOOD[3],WOOD[1],OAK),16)
        for y,r in [(61.3,3.94),(62.6,4.04),(63.5,4.19)]:
            rod((0,y,0),(0,y+.18,0),r,GOLD,16)
        for i in range(16):
            a=tau*i/16
            rod((3.68*cos(a),61.31,3.68*sin(a)),(4.06*cos(a),64.,4.06*sin(a)),.17,RIDGE,5)
    for side in (-1,1):
        for z in [-29,28]:
            x=flank(z/45.45,side)[0]
            rod((x,7.6,z),(side*.68,58.1,0),.138,HEMP,5)
        if not small:
            for dz in [0.,7.]:
                rod((side*8.61,6.8,-14.+dz),(side*.68,59.16,.01),.168,HEMP,5)
            for j in range(15):
                t=j*.041
                x=side*(8.61-7.93*t)
                rod((x,6.8+52.36*t,-14*(1.-t)),(x,6.8+52.36*t,-7*(1.-t)),.092,CORD,4)
    rod((0,64.3,0),(0,15.,-49.71),.192,HEMP,6)
    rod((0,64.5,0),(0,13.1,45.2),.17,HEMP,6)


def silk(u, v):
    width = 19.78-.35*sin(v*pi)-1.61*v
    x = width*(u*2.-1.)
    y = 58.5-42.25*v - .81*sin(pi*u)+3.8*v*v*sin(pi*u)
    z = 1.1 + 11.28*sin(v*pi*.95)*(.86+.14*sin(u*pi))-.65*u
    z += .45*sin(u*11*pi)**2*sin(v*pi)+.14*sin(47*u+v*2.9)+.20*sin(v*pi*4+u*7)
    return x,y,z


def square_sail():
    frame(59,1.12,20.48,(BOARD,WOOD[1],GOLD,WOOD[1]))
    for i in range(12):
        u=i/11
        x=39.56*(u-.5)
        rod((x-.31,59,1.12),(x+.31,59,1.12),.58,HEMP,9)
        rod((x,59.,1.12),silk(u,0),.12,HEMP,5)
        sweep([silk(u,j/15) for j in range(16)],.079,HEMP if i in (0,11) else MAROON,4)
    cloth_red = (RUBY,RED,"DB2529","D21C27","B81B28")
    cloth_white = (CREAM,LINEN,"FDE4BF","F4D39E","EEC699")
    # Independent rolls and slack at the foot of every stitched panel.
    for stripe in range(11):
        old = None
        for j in range(16):
            line = [point(silk((stripe+i/5.)/11.,j/15.)) for i in range(6)]
            if old:
                strip(old,line,cloth_white if stripe%2 else cloth_red,2,flip=True)
            old=line
    for v in (0.,1.):
        sweep([silk(i/33,v) for i in range(34)],.116,GOLD,5)
    for side in (-1,1):
        clew=Vector(silk(.5+side*.5,1.))
        edge=Vector((side*8.4,6.95,14.))
        rod(clew,edge,.18,HEMP,5)
        rod(clew,(side*6.4,8.48,-25.),.15,HEMP,5)
        rod((side*20.,59.,1.17),(0.,65.47,0.),.13,HEMP,5)
        rod((side*20.,59.,1.17),(side*8.32,7.4,-23.),.12,HEMP,5)
        rod(clew,clew+Vector((0,.88,0)),.45,GOLD,7)


def cutter_sail():
    # The sister ship carries a loose-footed lateen and a little orange jib.
    rod((0,68.,-8.),(0,14.,39.2),.51,RIDGE)
    rod((0,12.,-36.),(0,15.,32.),.57,GOLD)
    for jib in (False, True):
        def leaf(u, v):
            if jib:
                return (2.+5.*sin(pi*u)*sin(v*pi), 51.-37*v, 8.+v*(u*32.-3.6))
            return (1.1+10.*sin(pi*u)*sin(v*pi*.8), 65.-49*v+u*v*1.1, -7.-v*30.+70.*v*u)
        for i in range(12):
            v=i/12
            for j in range(8):
                u=j/8
                col = (LINEN if i in (0,10) or j==7 else RED) if jib else (
                    GOLD if j in (0,7) or i in (0,11) else (LINEN if j==3 else (BLUE if j%2 else NAVY)))
                a,b = point(leaf(u,v+1/12)),point(leaf(u+1/8,v+1/12))
                tri=[point(leaf(u,v)),a,b]
                if i:
                    tri.append(point(leaf(u+1/8,v)))
                polygon(tri,col,2)
        for k in (0,1):
            sweep([leaf(k,i/12.) for i in range(13)],.205,HEMP,5)
    sweep([(0,7.,40.5),(0,10.8,44.9),(0,15.4,46.9),(0,19.5,47.2),(0,22.,45.9)],
          [2.1,2.05,1.72,1.1,.51],(BRASS,LIGHT,GOLD,OAK),8)
    for side in (-1,1):
        sweep([(0,19.,47.),(side*.5,21.,47.),(side*1.65,23.8,49.6),
               (side*1.3,24.3,51.71)],[1.1,.79,.58,.02],GOLD,8)
    rod((0,14.,46.9),(0,18.5,46.95),1.91,BRASS,9)


def pennant():
    # A swallowtail in wind, with a two-thread embroidered knot on each face.
    def ribbon(t,v):
        height=6.-t*2.66
        return (16.15*t+sin(t*9.1)*1.06,
                69.-height*v-t*2.55+.69*sin(11.8*t), 1.8*sin(t*7.+v*.49)+4*t)
    for i in range(28):
        for j in range(8):
            v0,v1 = j/8,(j+1)/8
            if i>=23+abs(j-3.5)*1.65:
                continue
            corners=[point(ribbon(t,v)) for t,v in ((i/28,v0),((i+1)/28,v0),
                                                    ((i+1)/28,v1),(i/28,v1))]
            polygon(corners,GOLD if j in (0,7) else RUBY if i%7 else RED,2)
    if small:
        return
    for side in [-1,1]:
        for sign in [-1,1]:
            old=None
            for j in range(31):
                t=j/30.
                u=.112+.612*t
                v=.5+.21*sign*sin(2*tau*t)
                row = [point(Vector(ribbon(u,v+d))+Vector((0,0,side*.083))) for d in (-.033,.033)]
                if old:
                    strip(old,row,LIGHT,2)
                old=row


def material(name,roughness,metallic,backface):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_backface_culling=backface
    net=mat.node_tree
    color=net.nodes.new("ShaderNodeVertexColor")
    color.layer_name="Pigment"
    bsdf=net.nodes.get("Principled BSDF")
    bsdf.inputs["Roughness"].default_value=roughness
    bsdf.inputs["Metallic"].default_value=metallic
    if name=="Amber":
        bsdf.inputs["Emission Color"].default_value=(1.,.31,.02,1.)
        bsdf.inputs["Emission Strength"].default_value=2.68
    net.links.new(color.outputs["Color"],bsdf.inputs["Base Color"])
    return mat


@lru_cache(None)
def rgba(hex_color):
    return tuple(i/255. for i in bytes.fromhex(hex_color)) + (1.,)


def export(label,materials):
    global scale,small
    verts.clear()
    faces.clear()
    paint.clear()
    small=label=="sloop"
    scale=.527 if small else 1.
    hull()
    tail()
    if not small:
        dragon()
    spar()
    if small:
        cutter_sail()
    else:
        square_sail()
    pennant()
    mesh=bpy.data.meshes.new(label)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    obj=bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(obj)
    for m in materials:
        mesh.materials.append(m)
    pigment=mesh.color_attributes.new(name="Pigment",type="BYTE_COLOR",domain="CORNER")
    for poly,(swatch,index) in zip(mesh.polygons,paint):
        poly.material_index=index
        for i in poly.loop_indices:
            pigment.data[i].color_srgb=rgba(swatch)
    mesh.calc_loop_triangles()
    print(label,len(mesh.loop_triangles),"triangles",flush=True)
    for tri in mesh.loop_triangles:
        assert tri.area>1e-9,(label,tri.polygon_index,tri.area,[verts[j] for j in tri.vertices])
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    result=bpy.ops.export_scene.gltf(filepath=str(ART/(label+".glb")),export_format="GLB",
                                    use_selection=True,export_yup=True,export_cameras=False,export_lights=False)
    assert result=={"FINISHED"}


def audit(label):
    data=(ART/(label+".glb")).read_bytes()
    magic,version,size,n=struct.unpack_from("<4sIII",data)
    assert magic==b"glTF" and version==2 and len(data)==size
    gltf=json.loads(data[20:20+n])
    payload=memoryview(data)[28+n:]

    def read(idx):
        acc=gltf["accessors"][idx]
        view=gltf["bufferViews"][acc["bufferView"]]
        count={"SCALAR":1,"VEC3":3,"VEC4":4}[acc["type"]]
        fmt="<"+str(count)+{5121:"B",5123:"H",5125:"I",5126:"f"}[acc["componentType"]]
        offset=view.get("byteOffset",0)+acc.get("byteOffset",0)
        stride=view.get("byteStride",struct.calcsize(fmt))
        return [struct.unpack_from(fmt,payload,offset+i*stride) for i in range(acc["count"])]

    assert len(gltf["meshes"])==len(gltf["nodes"])==1
    assert not ({"matrix","translation","scale","rotation"} & set(gltf["nodes"][0]))
    assert not gltf.get("textures") and not gltf.get("images")
    primitives=gltf["meshes"][0]["primitives"]
    triangles=0
    min_area=999.
    points=[]
    minimum,maximum=2.,0.
    for p in primitives:
        at=p["attributes"]
        assert p.get("mode",4)==4 and "COLOR_0" in at
        vertices=read(at["POSITION"])
        points.extend(vertices)
        colors=read(at["COLOR_0"])
        normals=read(at["NORMAL"])
        assert len(colors)==len(normals)==len(vertices)
        assert all(abs(Vector(v).length-1.)<.003 for v in normals)
        assert gltf["accessors"][at["COLOR_0"]]["componentType"]==5126
        minimum=min(minimum,min(min(c) for c in colors))
        maximum=max(maximum,max(max(c) for c in colors))
        indices=read(p["indices"])
        assert len(indices)%3==0
        triangles+=len(indices)//3
        for i in range(0,len(indices),3):
            a,b,c=(Vector(vertices[k]) for k, in indices[i:i+3])
            min_area=min(min_area,(a-b).cross(c-b).length*.5)
    bounds=[[round(min(t),3),round(max(t),3)] for t in zip(*points)]
    assert minimum>=0 and maximum<=1.0001 and min_area>1e-9
    if label=="drakkar":
        assert 103<bounds[2][1]-bounds[2][0]<107 and bounds[1][1]<=70
        assert triangles<65000 and len(primitives)<=6 and max(abs(x) for x in bounds[0])<=20.5
    else:
        assert 53<bounds[2][1]-bounds[2][0]<60 and triangles<16000 and len(primitives)<=5
    return {"bytes":size,"triangles":triangles,"draws":len(primitives),"bounds_xyz":bounds,
            "min_triangle_area":min_area,"linear_color_range":[minimum,maximum],
            "width_by_height":{str(h):round(max([abs(x) for x,y,z in points if h<=y<h+10]+[0]),3)
                               for h in range(0,70,10)}}


def main():
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    materials=[material("Pitch and oak",.63,.025,True),material("Gold leaf",.31,.47,True),
               material("Woven silk",.84,.0,False),material("Amber",.22,.08,True)]
    export("drakkar",materials)
    export("sloop",materials)
    # Side by side in the source file only. Both game assets have zero transform.
    bpy.data.objects["sloop"].location.x=45.
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"fjord_ship.blend"),compress=True)
    summary={key:audit(key) for key in ("drakkar","sloop")}
    (QA/"geometry.json").write_text(json.dumps(summary,indent=2),encoding="utf8")
    print("VERIFIED",summary,flush=True)


if __name__=="__main__":
    main()
