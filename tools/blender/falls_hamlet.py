"""The five water houses of the Swallow Gorge, built in Blender, Y up, +Z front.

The old city's lapis and turquoise distinguish the ranks of cistern keepers.
The flat datum is at the rock terrace, or at river level for the jetty.
Use tools/world_tour_blender.ps1 -Model falls_hamlet.
"""
from math import cos, sin, pi, tau, sqrt, hypot
from pathlib import Path
from random import Random
import sys
import struct
import json

import bpy
import numpy as np
from mathutils import Vector

sys.dont_write_bytecode=True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as g
from frost_village import Frame, face, join, HONEY, SUN

ART = g.ROOT / 'godot/art/falls'
QA = g.ROOT / 'artifacts/grand-prix/world-tour/qa/falls_hamlet'
rng = Random(38828)

# sRGB swatches for painted geometry. Emissive stucco is reserved for glass.
INK, DEEP, SEA, AQUA = '242034', '113765', '14828D', '34C9C2'
MILK, BONE, SAND, TOAST, ROSE = 'FFF1C8', 'FFD8A7', 'E2AE7C', 'A96245', '9E533E'
STUCCO = ['E8B57A', 'F8CA92', 'F9DCA8','EDC691','FFF0CB']
MORTAR = ['E2A868', 'D8A078', 'EDA976','CC916E','F0BF8D']
COBALT, LAPIS, SKY = '173893', '1956CA', '3C93F6'
TILE = [COBALT, LAPIS, '255BC6','1869E4', '1344AA','3F91EF']
PATINA = ['44938C','76BE9E','31998E','479F8F','6FC8AD','217475']
RUST, COPPER, GOLD, BRIGHT = '703421','B87335','FEB644','FFE290'
OAK, PLANK, WALNUT, IRON = '8E4E35','C3783E','4F2F34','2C3548'
LEAVES = ['2C5F35','427C28','1F4D29','688A15','83A31D']
FLOWERS = ['DF133F','CA1947','FC2574','FB6297','E5196D','B20E36']
FLAG, EDGE = 'FB5317', 'FD8D31'


def disk(f, r, depth, color, n=20):
    f.prism([(r*cos(i*tau/n),r*sin(i*tau/n)) for i in range(n)],0,depth,color)


def bloom(f,x,y,z,w,h,d,c,n=5):
    a = [f.v(x+w*sin(k*tau/n),y+rng.uniform(-.2,.2)*h,z+d*cos(k*tau/n)) for k in range(n)]
    lo,hi=f.v(x,y-h,z),f.v(x+.13*w,y+h,z)
    for k in range(n):
        face([a[k-1],lo,a[k]],c[0])
        face([a[k-1],a[k],hi],c[-1])


def garden(f,w,n,drop):
    for i in range(n):
        x = ((i+rng.random())/n-.5)*w
        y,z=rng.uniform(-.21,.29),rng.uniform(.17,.84)
        r=rng.uniform(.65,1.15)
        bloom(f,x,y,z,r,r*.83,r*.81,rng.sample(LEAVES,2))
        for j in range(2):
            bloom(f,x+r*(j-.5),y+rng.uniform(.18,.67),z+.45*r,.64*r,.58*r,.56*r,rng.sample(FLOWERS,2))
        if i%4==1:
            for k in range(1,drop+1):
                r*=.89
                x+=rng.uniform(-.37,.37)*r
                y-=r*.93
                bloom(f,x,y,z,r,r*1.38,r*.81,rng.sample(LEAVES if k%3 else FLOWERS,2),4)


def swallow(f,r,c=MILK):
    # Forked tail as a pair of swept, tapered outer feathers.
    shape=[(-1,.53),(-.56,.41),(-.11,.14),(-.06,.3),(.08,.34),(.15,.26),(.29,.23),
           (.11,.16),(.13,.06),(.53,.36),(1.,.43),(.63,.16),(.48,.0),(.21,-.15),
           (.08,-.20),(.28,-.55),(0.,-.32),(-.28,-.55),(-.08,-.19),(-.35,-.12),(-.69,.18)]
    f.prism([(r*x,r*y) for x,y in shape],0,.04*r,c)


def banner(f,w,h,c=FLAG):
    # Lower chevron tails on a raised edge, hem curved in the wind.
    for side in [0,1]:
        for i in range(6):
            row=[]
            for t in [i/6, (i+1)/6]:
                y=-t*h
                z=(.14+.25*sin(3.2*t-.3)+.08*sin(7.*t))*w
                x=.11*t*w
                xx=[-.5,-.44,0.,.44,.5][side*2:side*2+3]
                row.append([f.v(x+v*w,y+(.16*h*t**6 if v==0 else 0.),z+.04*w*sin(t+v*pi)) for v in xx])
            for k in range(2):
                pts=[row[0][k],row[1][k],row[1][k+1],row[0][k+1]]
                cloth=c if k!=side else BRIGHT
                face(pts,cloth)
                reverse=[]
                for k0 in reversed(pts):
                    reverse.append(len(g.points))
                    g.points.append(g.points[k0])
                face(reverse,cloth)
    f.box(0,.12,0,w+.88,.33,.4,GOLD)
    swallow(f.offset(y=-h*.36,z=w*.48),w*.36)


def archpts(r,k,steps=10):
    return (cos(k*pi/steps)*r,sin(k*pi/steps)*r)


def voussoir(f,r,outer,d,steps=10,stone=True):
    for k in range(steps):
        arc=[archpts(r,k,steps),archpts(outer,k,steps),archpts(outer,k+1,steps),archpts(r,k+1,steps)]
        color=rng.choice(STUCCO if stone else TILE)
        if k in [steps//2,steps//2-1]: color=MILK if stone else GOLD
        f.prism(arc,-.5*d,.5*d,color,SAND if stone else DEEP)


def window(f,w,h,n=7,lamp=False):
    r=w*.5
    s=h-r
    curve=[(x,y+s) for x,y in [archpts(r,k,n) for k in range(n+1)]]
    f.prism([(-r,0),(r,0)]+curve,-.045,.12,INK)
    f.glazing(0,s*.52,.145,w*.8,s*.91,SUN if lamp else DEEP)
    f.box(0,.09,.13,w*1.38,.24,.54,MILK,SAND)
    for side in [-1,1]:
        f.box(side*(r+.06),s*.51,.075,.22,s,.27,BONE)
    f.box(0,s*.52,.18,.13,s*.91,.115,COPPER)
    f.glazing(0,s,.18,w,.16,GOLD)
    for i in range(n):
        a,b=curve[i:i+2]
        face([f.v(x,y,.16) for x,y in [a,(a[0]*1.18,(a[1]-s)*1.18+s),
                                              (b[0]*1.18,(b[1]-s)*1.18+s),b]],BONE if i%2 else MILK)


def block(f,w,d,h,n,levels=1,c=None):
    f.box(0,h*.5,0,w,h,d,c or BONE,SAND)
    f.box(0,.45,0,w+.45,.9,d+.44,TOAST,SAND)
    for j in range(levels):
        storey=h/levels
        base=j*storey
        f.box(0,base+storey-.55,0,w+.78,.61,d+.84,MILK,BONE)
        f.box(0,base+storey-1.,0,w+.34,.24,d+.35,SEA)
        for a in range(4):
            q=f.offset(y=base,yaw=a*pi/2)
            L,D,N=(d,w,max(1,round(n*d/w))) if a%2 else (w,d,n)
            if a==2: N=max(1,N-1)
            for k in range(N):
                t=q.offset(x=(k+.5)*L/N-L*.5,y=.16*storey,z=D*.5)
                window(t,min(.46*L/N,storey*.36),.61*storey,5,(a+k+j)%7==2)
            for side in [-1.,1.]:
                t=q.offset(x=side*(L*.5-.49),z=D*.5)
                for i in range(5):
                    t.glazing(-side*(i%2)*.26,(i+.5)*storey/5,.03,.82+.52*(i%2),storey/5*.92,rng.choice(MORTAR))


def arcade(f,w,h,num,d,rich=False):
    # Pier shafts end at the springing; the reveal, voussoirs and spandrel
    # are separate solids. The space behind every arch is completely open.
    cell=w/num
    r=cell*.386
    top=h-r-1.05
    for i in range(num+1):
        x=cell*i-w/2
        f.box(x,top*.5,0,cell-2*r,top,d,rng.choice(STUCCO),SAND)
        for y,h0,w0,c in [(.54,1.08,.31,TOAST), (1.26,.32,.33,BONE),
                        (top-.58,.44,.29,GOLD),(top-.22,.46,.36,MILK)]:
            f.box(x,y,0,w0*cell,h0,d+.4,c,SAND)
        if rich:
            f.lathe(7,(1.25,cell*.078),[(1.64,cell*.082,SAND),
                (top-.88,cell*.069,BONE),(top-.42,cell*.095,MILK)],x,d/2)
            disk(f.offset(x=x,y=h-.61,z=d*.5),.55,.17,COBALT,9)
    for i in range(num):
        q=f.offset(x=(i+.5)*cell-w/2,y=top)
        a=cell*.5
        shape=[(-a,0)]+[archpts(r,k,10) for k in range(10,-1,-1)]+[(a,0),(a,h-top),(-a,h-top)]
        q.prism(shape,-d*.5,d*.5,rng.choice(STUCCO),TOAST)
        voussoir(q.offset(z=d/2),r*.986,r+.56,.47,10)
        if rich:
            voussoir(q.offset(z=d/2),r+.56,r+.88,.32,13,False)
    f.box(0,h-.13,0,w+.23*cell,.42,d+.46,BONE)


def parapet(f,w,n):
    f.box(0,1.59,0,w,.34,.69,MILK)
    f.box(0,.17,0,w,.36,.58,BONE)
    for i in range(n+1):
        x=i*w/n-w/2
        f.box(x,.89,0,.75 if i%4==0 else .33,1.34,.44,BONE if i%4 else MILK,SAND)


def tiled_roof(f,w,d,rise,rows=5):
    # Hip returns, overlapping tile courses and broad golden ridge strips.
    a,b=w/2,d/2
    ridge=max(.3,a-b*.91)
    for j in range(4):
        width,height=(a,b) if j%2==0 else (b,a)
        q=f.offset(yaw=j*pi/2.)
        def point(s,t):
            span=width*(1.-t)+(ridge if j%2==0 else 0.)*t
            z=height*(1.-t)+(ridge if j%2 else 0.)*t
            return s*span,t*rise,z
        for row in range(rows):
            t=row/rows
            n=max(2,round((point(1,t)[0]*2)/1.4))
            for i in range(n):
                start,end=i/n*2.-1.,(i+1)/n*2.-1.
                a0=point(start,t)
                a1=point(end,t)
                b0=point(start,(row+1)/rows)
                b1=point(end,(row+1)/rows)
                base=[q.v(x,y+.13,z) for x,y,z in (a0,a1)]
                crown=[q.v(*b1)]
                if b1!=b0:crown.append(q.v(*b0))
                paint = SKY if (i+row*3)%9==4 else rng.choice(TILE)
                if i==0 or i==n-1:paint=SEA
                face(base+crown,paint)
                face([q.v(*a0),q.v(*a1),base[1],base[0]],COBALT)
        q.box(0,0,height,width*2.,.59,.63,COPPER)
        q.box(0,.14,height,width*2.+.2,.16,.79,BRIGHT)
    f.box(0,rise,0,ridge*2+.7,.46,.84,GOLD)
    f.box(0,-.1,0,w-.22,.42,d-.2,TOAST)

def dome(f,r,h,blue=False):
    n=36
    colors=TILE if blue else PATINA
    shades=[GOLD if k%3==0 else rng.choice(colors) for k in range(n)]
    arc=[]
    for k in range(1,7):
        angle=k*pi/13.
        arc.append((h*.68*sin(angle),r*cos(angle),shades))
    f.lathe(n,(-.1,r),arc+[(h*.7,.13*r,GOLD),(h*.73,.16*r,COPPER),
        (h*.78,.07*r,GOLD),(h*.81,.13*r,BRIGHT),(h*.86,.07*r,GOLD),(h,.01*r,COPPER)])
    f.lathe(n,(-1.,r*.98),[(-.67,r*1.045,COPPER),(-.23,r*1.04,GOLD),(.11,r*1.06,AQUA)])


def rotunda(f,r,h,n=10):
    f.lathe(n,(0,r),[(.73,r*1.08,TOAST),(1.,r*1.04,MILK),
        (h-1.36,r,BONE),(h-.95,r*1.06,SEA),(h-.36,r*1.14,MILK),(h,r*1.11,COPPER)],phase=pi/n)
    for i in range(n):
        t=f.offset(yaw=tau*i/n).offset(y=1.48,z=r*1.04*cos(pi/n))
        window(t,.89*r*sin(pi/n),h-3.21,6,i%3==1)


def step_base(f,w,d,bays,depth,rich=False):
    f.box(0,-depth*.54,-3.,w-.83,depth*.98,d-7.2,TOAST,MORTAR[0])
    front=f.offset(y=-depth,z=d*.5-2.8)
    arcade(front,w-3.81,depth-1.,bays,3.68,rich)
    for i in range(bays+1):
        x=(w-3.81)*(i/bays-.5)
        q=front.offset(x=x,z=.83,yaw=pi/2)
        q.prism([(-.63,.03),(2.85,depth*.15),(2.85,depth-.89),
                 (-1.55,depth-.89),(-1.55,depth*.54)],-.88,.88,SAND,TOAST)
    f.box(0,-.95,0,w-.4,.74,d-.33,COPPER,ROSE)
    f.box(0,-.39,0,w,.89,d,MILK,SAND)


def villa(f):
    step_base(f,71.,39.,8,18.,True)
    block(f.offset(x=-2.,z=-4.),58,24.,12.1,7,c='F1B776')
    arcade(f.offset(x=-1.,z=15.),60.,12.,8,2.68,True)
    for side in [-1,1]:
        arcade(f.offset(x=side*32.,z=.2,yaw=side*pi/2),26.,12.,4,2.56)
    f.box(0,12.03,0,69.8,.94,36.1,MILK,MORTAR[2])
    parapet(f.offset(y=12.4,z=17.6),68.8,40)
    garden(f.offset(x=-21.,y=12.65,z=18.25),19.,17,7)
    garden(f.offset(x=17.,y=12.77,z=18.25),17.,13,9)
    block(f.offset(x=-8.,y=12.44,z=-6.),44.,20.,11.8,6,c='FDCE85')
    arcade(f.offset(x=-9.,y=12.38,z=8.35),43.,11.8,6,2.08,True)
    f.box(-8.,24.2,-3.,48.,1.08,29.,MILK,SAND)
    parapet(f.offset(x=-9.,y=24.68,z=10.45),44.6,31)
    garden(f.offset(x=6.,y=25.,z=10.86),9.,9,6)
    for x,c in [(-30.,SEA),(-16.,FLAG),(-2.,SEA)]:
        banner(f.offset(x=x,y=24.2,z=10.76),3.75,9.93,c)
    block(f.offset(x=-11.,y=24.6,z=-6.),34.6,14.2,10.75,4,c=MILK)
    arcade(f.offset(x=-11.,y=24.6,z=3.98),34.,10.7,5,2.15)
    tiled_roof(f.offset(x=-11.,y=35.36,z=-4.4),39.6,22.96,7.15,7)
    # Tower at the end of the gallery, its dome turns towards the gorge.
    tower=f.offset(x=20.8,y=12.48,z=-3.2)
    block(tower,16.9,21.,23.43,3,2,c='E8A461')
    tower.box(0,23.86,0,19.,1.,22.,BONE)
    rotunda(tower.offset(y=24.),9.32,12.9,12)
    dome(tower.offset(y=36.96),10.48,16.25)
    banner(tower.offset(y=23.91,z=11.43),4.,7.26)
    parapet(tower.offset(y=24.27,z=10.67),17.88,13)
    garden(tower.offset(x=5.,y=24.31,z=10.71),7.5,7,5)
    for k in [1,2,4,6,7]:
        x=(k-4.)*8.08
        t=f.offset(x=x,y=-2.45,z=18.91)
        disk(t,1.18,.23,COPPER,12)
        disk(t.offset(z=.19),.95,.15,LAPIS,12)
        swallow(t.offset(z=.36),.81)
    # Offset approach from river road on the left bank.
    for i in range(14):
        f.box(-31.24+i*1.33,.37+i*.855,14.45,1.58,.91,5.,rng.choice(STUCCO),MORTAR[1])


def brace(f,w,h,bar,depth,metal=IRON):
    for side in [-1,1]:
        f.beam((side*w*.5,0),(-side*w*.5,h),bar,.23*side,depth,metal)
    f.box(0,h*.5,.32,1.05*bar,2*bar,depth+.12,COPPER)


def well(f):
    # Riveted iron basket with raking legs, crossed struts and a copper cupola.
    n=8
    for i in range(n):
        t=f.offset(yaw=i*tau/n)
        t.lathe(8,(-2.,1.1),[(.6,1.1,TOAST),(.93,1.25,MILK),(1.3,.87,BRIGHT)],z=8.25)
        q=t.offset(z=8.25,yaw=pi/2)
        q.beam((0.,.94),(1.78,47.27),.75,0,.84,IRON)
        for j in range(4):
            y=1.23+11.5*j
            v=t.offset(y=y,yaw=pi/n).offset(z=(8.25-.445*j)*cos(pi/n))
            w=2*(8.25-.445*j)*sin(pi/n)
            v.box(0,0,0,w+.58,.73,.74,COPPER)
            brace(v,w,11.5,.38,.38)
    for i in range(34):
        f.box(-1.41,1.57+1.34*i,8.04,1.69,.21,.27,GOLD)
    for x in [-2.28,-.54]:
        f.box(x,24.,8.04,.18,46.,.21,IRON)
    f.lathe(32,(46.24,5.57),[(48.,9.12,IRON),(48.68,9.6,COPPER),
        (49.13,9.7,GOLD),(49.7,8.78,SEA),(61.,8.78,PATINA),
        (61.38,9.45,COPPER),(61.94,9.51,BRIGHT),(62.42,9.39,SEA)])
    for i in range(24):
        q=f.offset(yaw=i*tau/24.).offset(z=8.78)
        q.box(0,55.35,.05,.19,11.7,.27,IRON)
        for k in range(4):
            q.glazing(0,50.47+k*3.11,.22,.22,.22,GOLD)
    for y in [50.39,55.13,59.84]:
        f.lathe(32,(y,8.98),[(y+.38,8.98,COPPER)])
    dome(f.offset(y=62.21),9.29,12.73,True)
    f.lathe(11,(-.45,1.02),[(48.,1.02,PATINA)],x=2.09)
    for i in range(5):
        f.lathe(10,(3+i*9.,1.19),[(3.75+i*9.,1.19,COPPER)],x=2.09)
    for i in range(2):
        q=f.offset(y=47.11,yaw=.58+i*pi).offset(z=7.17)
        banner(q,3.18,9.36,SEA if i else FLAG)


def cask(f,r=1.):
    f.lathe(10,(0,r*.84),[(.32*r,r*.87,PLANK),(.53*r,r*.94,IRON),
               (1.11*r,r,[PLANK,OAK]),(1.78*r,.94*r,[PLANK,OAK]),
               (1.98*r,.9*r,IRON),(2.24*r,.84*r,OAK)])


def jetty(f):
    # River-driven mooring, with a tavern, fish drying counter and stepped quay.
    for i in range(6):
        for j in range(4):
            t=f.offset(x=(i-2.5)*7.7,z=(j-1.5)*8.)
            t.lathe(7,(-4.,.73),[(2.95,.72,[WALNUT,OAK]),(4.08,.81,COPPER),
                (4.56,.72,OAK),(4.82,.8,WALNUT),(5.14,.66,PLANK)])
    for i in range(4):
        f.box(0,2.93,(i-1.5)*8.,41.2,1.07,.64,WALNUT)
    for i in range(26):
        f.box(0,3.66,(i-12.5)*1.05,41.,.56,1.018,rng.choice([PLANK,OAK,'BE7447']))
    for x in [-15.4,-7.7,0.,7.7,15.4]:
        brace(f.offset(x=x,y=-1.17,z=11.8),7.7,4.4,.47,.49,OAK)
    block(f.offset(x=-2.35,y=3.93,z=-4.15),27.1,15.11,12.29,4,c='F5B971')
    tiled_roof(f.offset(x=-2.35,y=16.25,z=-4.15),31.22,18.82,7.92,6)
    for x in [-14.,-7.,0.,7.]:
        f.box(x,8.07,8.29,.52,8.42,.52,OAK)
    f.box(-3.5,12.24,8.29,22.08,.52,.52,PLANK)
    for i in range(11):
        t=f.offset(x=-14.53+i*2.02,y=12.41,z=8.74)
        c=FLAG if i%2==0 else BONE
        t.prism([(0,0),(1.98,0),(1.98,-1.13),(.98,-1.54),(0,-1.13)],-.14,.11,c)
        face([t.v(0,0,0),t.v(1.98,0,0),t.v(1.98,2.28,-5.86),t.v(0,2.28,-5.86)],c)
    f.box(-3.43,5.22,8.33,20.1,2.53,1.86,OAK)
    f.box(-3.43,6.53,8.33,20.77,.31,2.37,PLANK)
    for i in range(14):
        x=-12.69+1.43*i
        f.box(x,5.3,9.31,.14,2.35,.21,WALNUT)
        bloom(f,x,6.93,8.55,.79,.49,.5,[AQUA,MILK],5)
    for i in range(6):
        cask(f.offset(x=13.29+2.5*(i%2),y=3.91,z=-5.64+3.59*(i//2)),1.12)
    # Hinged derrick, cable to the stone counterweight and a swallow flag.
    f.box(16.,15.94,-8.,.78,24.12,.87,OAK)
    f.beam((16.,18.),(3.,26.7),.67,-8.,.8,PLANK)
    f.beam((16.,27.),(3.,26.7),.15,-8.,.13,IRON)
    f.box(3.,23.54,-8.,.14,6.3,.16,IRON)
    f.box(3.,20.54,-8.,1.18,1.94,1.16,SAND)
    banner(f.offset(x=16.,y=27.36,z=-7.5),4.59,7.38,SEA)
    f.box(14.35,3.68,7.44,10.,.52,5.6,OAK)
    for side in [-1.,1.]:
        t=f.offset(x=14.35+side*3.69,y=4.01,z=7.44,yaw=side*pi/2.)
        parapet(t,5.25,6)
    garden(f.offset(x=-13.,y=15.8,z=4.37),6.,7,4)
    # Rounded pottery chimney with a slatted cap and terracotta cowls.
    f.lathe(9,(18.,1.33),[(24.7,1.23,BONE),(25.25,1.58,TOAST),
               (26.1,1.18,COPPER),(26.86,1.76,LAPIS)],x=-11.,z=-6.)

def belvedere(f):
    # An octagonal arcade hovering above the river, under a striped cupola.
    f.lathe(12,(-12.,10.),[(-5.,11.,MORTAR),(-2.,14.,SAND),
        (-1.34,14.44,COPPER),(-.23,15.46,MILK),(.46,15.,BONE)])
    block(f.offset(z=-5.63,y=.29),15.85,10.28,8.42,3,c='E7AF7F')
    tiled_roof(f.offset(z=-5.63,y=8.74),17.36,11.57,3.9,4)
    centre=f.offset(z=3.84)
    for i in range(8):
        t=centre.offset(yaw=tau*i/8.).offset(y=.27,z=8.*cos(pi/8))
        arcade(t,16.*sin(pi/8),15.5,1,.88)
        if i in [1,2,6,7]:
            parapet(t.offset(z=2.),6.45,5)
    centre.lathe(16,(15.6,8.49),[(16.31,8.95,SAND),(16.93,8.92,MILK),
            (17.21,8.72,LAPIS),(18.26,8.64,TILE),(18.44,8.95,GOLD)])
    dome(centre.offset(y=18.43),8.88,11.52)
    for i in range(3):
        t=f.offset(yaw=(i-1)*pi/6.)
        parapet(t.offset(z=14.1,y=.44),7.49,6)
        if i!=1: garden(t.offset(z=14.26,y=.86),5.75,6,6)
    banner(f.offset(y=15.49,z=11.93),2.8,6.4)
    for s in [-1,1]:
        f.lathe(8,(-11.,1.54),[(-4.,1.35,MORTAR),(-1.,2.39,SAND)],x=7.*s,z=8.4)


def dial(f,r):
    disk(f,r,.41,COPPER,40)
    disk(f.offset(z=.37),r*.94,.26,BRIGHT,40)
    disk(f.offset(z=.59),r*.881,.24,COBALT,40)
    disk(f.offset(z=.8),r*.684,.15,SEA,24)
    disk(f.offset(z=.9),r*.617,.14,DEEP,24)
    for k in range(48):
        a=k*tau/48
        def radial(w,h):
            return (r*(w*cos(a)+h*sin(a)),r*(h*cos(a)-w*sin(a)))
        if k%4==0:
            shape=[radial(0.,.862),radial(.051,.761),radial(0.,.659),radial(-.051,.761)]
            f.prism(shape,.86,.96,SUN)
        else:
            face([f.v(x,y,.87) for x,y in [radial(-.022,.724),radial(.022,.724),
                                         radial(.021,.789),radial(-.022,.789)]],MILK)
    swallow(f.offset(z=1.09),r*.54,BRIGHT)
    for turn,length in [(-.92,.51),(.94,.73)]:
        f.beam((0,0),(sin(turn)*r*length,cos(turn)*r*length),.53,1.48,.32,GOLD)
    disk(f.offset(z=1.68),.72,.22,SUN,12)


def belfry(f):
    step_base(f,49.44,32.8,5,15.)
    block(f.offset(z=-4.13),44.,20.,16.33,6,c='EAB874')
    arcade(f.offset(z=12.26),43.22,16.48,5,2.2,True)
    f.box(0,16.68,0,48.,1.,31.,SAND)
    for side in [-1,1]:
        q=f.offset(x=side*17.6,y=17.15,z=-2.)
        block(q,10.28,18.,10.3,2,c=MILK)
        tiled_roof(q.offset(y=10.24,yaw=pi/2),21.58,12.4,4.78,4)
        garden(q.offset(y=.21,z=17.36),9.54,8,5)
        banner(q.offset(y=.37,z=17.33),3.58,9.71,SEA if side==1 else FLAG)
    parapet(f.offset(y=17.09,z=15.01),46.,28)
    block(f.offset(y=17.),23.1,22.,21.,3,2,c='E9AC75')
    f.box(0,38.31,0,23.94,.84,23.99,BONE)
    f.box(0,47.96,0,19.65,19.04,19.65,'D7854B')
    for i in range(4):
        q=f.offset(y=47.91,yaw=i*pi/2).offset(z=9.82)
        dial(q,8.19)
        for x in [-9.19,9.19]:
            q.lathe(7,(-8.91,.87),[(8.97,.74,MILK)],x=x)
    f.box(0,57.33,0,21.28,1.14,21.28,COPPER)
    f.box(0,58.38,0,23.,1.08,23.,MILK)
    for side in range(4):
        q=f.offset(y=58.7,yaw=side*pi/2).offset(z=8.19)
        arcade(q,16.53,19.,1,2.23,True)
        parapet(q.offset(z=2.87),21.,14)
    f.box(0,75.49,0,12.,1.,1.16,WALNUT)
    f.lathe(20,(64.18,.35),[(64.82,.73,BRIGHT),(65.66,.31,COPPER),(67.,.3,GOLD)])
    f.lathe(24,(65.78,4.67),[(66.24,4.82,COPPER),(66.78,4.76,GOLD),(67.59,3.8,COPPER),
        (71.21,3.03,GOLD),(72.89,2.85,BRIGHT),(73.71,1.95,COPPER),(75.62,.62,GOLD)])
    f.box(0,77.96,0,21.55,1.23,21.55,SAND)
    f.lathe(16,(78.48,10.93),[(79.,10.75,COPPER),(79.76,10.59,SEA),(81.,10.53,TILE),
        (81.32,10.83,GOLD)])
    dome(f.offset(y=81.36),10.75,18.6)


def geometry_audit(path):
    data=path.read_bytes()
    magic,version,size,length,kind=struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    meta=json.loads(data[20:20+length])
    assert len(meta['nodes'])==1 and set(meta['nodes'][0])=={'mesh','name'}
    assert len(meta['meshes'])==1 and not meta.get('textures')
    def read(index):
        a=meta['accessors'][index]
        view=meta['bufferViews'][a['bufferView']]
        dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        size={'VEC4':4,'VEC3':3,'SCALAR':1}[a['type']]
        offset=28+length+view.get('byteOffset',0)+a.get('byteOffset',0)
        return np.ndarray((a['count'],size),dtype,buffer=data,offset=offset,
            strides=(view.get('byteStride',size*dtype.itemsize),dtype.itemsize))
    parts=meta['meshes'][0]['primitives']
    tri_count=0
    minimum=1.e5
    used=[]
    for part in parts:
        attrs=part['attributes']
        local=read(attrs['POSITION'])
        normals=read(attrs['NORMAL'])
        assert np.isfinite(local).all() and np.isfinite(normals).all()
        assert np.linalg.norm(normals,axis=1).min()>.99
        assert len(np.unique(read(attrs['COLOR_0'])[:,:3],axis=0))>0
        ids=read(part['indices']).reshape(-1,3)
        assert ids.max()<len(local)
        pts=local[ids]
        area=.5*np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)
        minimum=min(float(area.min()),minimum)
        tri_count+=len(ids)
        used.append(pts.reshape(-1,3))
    pts=np.vstack(used)
    radius=np.linalg.norm(pts[:,::2],axis=1).max()
    result=dict(name=path.stem,triangles=tri_count,draws=len(parts),bytes=size,
                min_tri_area=round(minimum,8),min=[round(float(x),3) for x in pts.min(0)],
                max=[round(float(x),3) for x in pts.max(0)],radius=round(float(radius),3))
    print('AUDIT',result,flush=True)
    assert minimum>1.e-6 and len(parts)<=4
    return result


def export(builder,mats):
    name=builder.__name__
    for buffer in [g.points,g.faces,g.colors]:buffer.clear()
    builder(Frame())
    mesh=bpy.data.meshes.new('Azure Reach • '+name)
    mesh.from_pydata(g.points,[],g.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    obj=bpy.data.objects.new('Mistral '+name.title(),mesh)
    bpy.context.collection.objects.link(obj)
    for mat in mats:
        mesh.materials.append(mat)
    paint=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
    assert len(mesh.polygons)==len(g.colors)
    for poly,col in zip(mesh.polygons,g.colors):
        if col in [SUN,HONEY]:poly.material_index=1
        elif col in [COPPER,GOLD,BRIGHT,AQUA]:poly.material_index=2
        shade=.968+.032*sin(poly.index*.931)
        rgb=tuple(i/255.*shade for i in bytes.fromhex(col))+(1.,)
        for i in poly.loop_indices:paint.data[i].color_srgb=rgb
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    output=ART/(name+'.glb')
    assert bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',export_yup=True,
        use_selection=True,export_cameras=False,export_lights=False)=={'FINISHED'}
    return geometry_audit(output),obj


if __name__=='__main__':
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=[g.paint('Mistral · stucco and lapis'),g.paint('Mistral · lanterns',(1.,.53,.095)),
          g.paint('Mistral · chased bronze')]
    metal=mats[-1].node_tree.nodes.get('Principled BSDF')
    metal.inputs['Roughness'].default_value=.37
    metal.inputs['Metallic'].default_value=.41
    reports=[]
    for function,x in zip([villa,jetty,well,belvedere,belfry],[-145.,-65.,-17.,28.,93.]):
        result,obj=export(function,mats)
        reports.append(result)
        obj.location.x=x
    (QA/'glb-audit.json').write_text(json.dumps(reports,indent=2),encoding='utf-8')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'falls_hamlet.blend'))
