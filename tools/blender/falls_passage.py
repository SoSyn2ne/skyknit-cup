"""Canyon of the Swallow – the spillway's hidden, ribbed gallery.

Blender writes a single joined object with painted inlays. All modelling
coordinates here are metres in Godot Y-up, looking from +Z into the gorge.
Use tools/world_tour_blender.ps1 -Model falls_passage.
"""
from pathlib import Path
from random import Random
from math import cos, sin, pi, tau, sqrt, hypot
import sys
import json
import struct

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import Frame, face, join

OUT = geo.ROOT / "godot/art/falls"
QA = geo.ROOT / "artifacts/grand-prix/world-tour/qa/falls_passage"
R = Random(66138)
F = Frame()
IVORY, CREAM, WHITE, HONEY = 'FFE1A3', 'E9C19A', 'FFF5CB', 'D89860'
BLUE, LAPIS, SKY, ICE, NAVY = '0D3188', '134FB2', '16A1D0', '52E9EE', '162854'
OCHRE, BROWN, SEPIA, SHALE = 'A65337', '613734', '412C36', '2B2A46'
GILT, GOLD, LEMON, BRASS = 'C17924', 'FFBE3B', 'FFE987', '875133'
TEAL, VERDE, AQUA = '08616C', '038995', '09BCBD'
LIT, FLAME, FLARE, POOL = 'FFD459', 'FFAE42', 'E9FFFF', '53FEFB'
VINE, GREEN, LEAF, LIME = '154C40', '21864F', '77AE2D', 'BFCC42'
PINK, FUCHSIA, ROSE = 'E1165E', 'B01255', 'FF5358'
STONE = [IVORY, 'EABE8F', 'EDBB7E', 'DDA97C', 'FDC792', 'F9D599']
LAYERS = ['87504A','984C39','B15433','A64B2D','C6653C','DC8653','CF6D3F',
          'FFB36E','B36045','A8563B','9B4452','BB5B3E','E68F5D','DB7743',
          'DD8B5F','EEA969','FDC381','C47852']
SPACING = 33.
BAYS = [-99+i*SPACING for i in range(7)]


def oval(f, x, y, a, b, back, front, tint, edge=None, n=20):
    f.prism([(x+a*cos(i*tau/n),y+b*sin(i*tau/n)) for i in range(n)],back,front,tint,edge)


def star(f, x, y, reach, waist, z, d, col, trim, n=4):
    path = []
    for k in range(n*2):
        a = k*pi/n
        r = waist if k%2 else reach
        path.append((x+r*cos(a),y+r*sin(a)))
    f.prism(path,z,z+d,col,trim)


def arch(f, x, y, rx, ry, width, z, depth, colors, trim, n=24, gap=.002):
    """Stone-by-stone voussoirs about a flattened ellipse."""
    for i in range(n):
        a = i*pi/n+gap
        b = (i+1)*pi/n-gap
        tint = colors[i%len(colors)]
        f.prism([(x+(rx+step)*cos(t),y+(ry+step)*sin(t))
                 for t,step in ((a,0),(a,width),(b,width),(b,0))],
                 z-depth*.5,z+depth*.5,tint,trim)


def fluted(f, z, x, at):
    """Sunken stone plinth, tiled fluting and a gilded bell capital."""
    g=f.offset(x=x,z=z)
    rings=[(2.,4.3,BROWN),(3.,4.41,GILT),(5.,4.25,CREAM),(5.4,4.34,GOLD),
           (7.,4.06,BRASS),(8.,3.81,LAPIS),(8.5,3.97,GOLD),(9.,4.01,LEMON),
           (10.,3.65,IVORY),(10.7,3.61,GILT),(11.6,3.22,GOLD),(12.,3.,BROWN)]
    g.lathe(20,(-3.,4.14),rings)
    # The ribs twist a third turn over the height of the nave.
    prev=[]
    for j in range(12):
        angle=sin(pi*j/11)*.18+j*.16
        y=11.8+j*28.7/11
        ring=[]
        for i in range(32):
            a=tau*i/32+angle
            r=(2.82+.15*cos(pi*j/11))*(.97 if i%2 else 1.09)
            ring.append(g.v(r*cos(a),y,r*sin(a)))
        if prev:
            join(ring,prev,[LAPIS,SKY,BRASS,GOLD] if j in (1,2,8,9,10) else [IVORY,CREAM,HONEY,GOLD])
        prev=ring
    g.lathe(20,(39.9,2.77),[(40.4,3.29,GILT),(41.,3.48,GOLD),(41.6,3.45,LEMON),
          (42.,3.17,BRASS),(43.,3.25,TEAL),(44.4,3.44,VERDE),(45.,3.63,GILT),
          (45.4,3.83,GOLD),(47.,3.92,IVORY),(48.,4.26,CREAM),(49.,4.33,GOLD),
          (49.4,4.04,BROWN),(51.,3.81,TEAL),(52.,4.,GOLD),(53.5,4.24,IVORY),
          (54.4,4.4,GOLD),(55.,4.34,BROWN),(55.5,4.44,WHITE)])
    for j in range(10):
        h=g.offset(yaw=j*tau/10)
        h.prism([(-1.,5.55),(0,4.1),(1.,5.55),(0,7.32)],4.1,4.36,LAPIS,GILT)
        h.prism([(-.55,5.55),(0,4.64),(.55,5.55),(0,6.64)],4.32,4.41,GOLD)
        h.prism([(-.83,47.),(-.58,49.8),(0,50.9),(.58,49.8),(.83,47.),(0.,45.15)],
                3.43,4.14,TEAL,BRASS)
        h.prism([(-.44,47.68),(0,49.85),(.44,47.68),(0,46.26)],4.11,4.31,ICE if at%2 else GOLD)
    for y,col in [(16.3,GILT),(35.6,GOLD)]:
        g.lathe(16,(y-.4,2.9),[(y,3.36,col),(y+.22,3.36,LEMON),(y+.53,2.9,BRASS)])


def coffers(front, back, bay):
    """Inset blue and gold scalloped panels in the barrel soffit."""
    def at(t,z,r):
        return F.v((23.55+r)*cos(t),55.5+(17.84+r)*sin(t),z)
    for i in range(18):
        for j in range(4):
            a,b=pi*i/18,pi*(i+1)/18
            z0,z1=back+(front-back)*j/4,back+(front-back)*(j+1)/4
            rows=[]
            for margin,extra in [(0,1.6),(.052,1.25),(.13,1.03),(.187,1.48),(.215,1.62)]:
                t,u=a+(b-a)*margin,b-(b-a)*margin
                z,w=z0+(z1-z0)*margin*.56,z1-(z1-z0)*margin*.56
                # z → theta authoring order faces the interior.
                rows.append([at(t,z,extra),at(t,w,extra),at(u,w,extra),at(u,z,extra)])
            for k,tint in enumerate([BRASS,GOLD if i%3==0 else GILT,HONEY,CREAM]):
                join(rows[k],rows[k+1],tint)
            face(rows[-1],[BLUE,TEAL,LAPIS][(i+bay+j)%3])
            t=(a+b)*.5
            z=(z0+z1)*.5
            profile=[at(t-.044,z,1.61),at(t,z-1.66,1.61),at(t+.044,z,1.61),at(t,z+1.66,1.61)]
            tip=at(t,z,1.11)
            for k,paint in enumerate([GOLD,IVORY,GILT,LIT if i in (8,9) else GOLD]):
                face([profile[k],profile[k-1],tip],paint)


def transverse(z,idx):
    g=F.offset(z=z)
    arch(g,0,55.5,22.25,16.16,4.53,0,5.15,[IVORY,CREAM,WHITE,CREAM],HONEY,26,.0015)
    for side in [-1.,1.]:
        h=g.offset(yaw=0. if side>0 else pi)
        for rx,ry,w,d,tints in [(22.22,16.13,.41,2.73,[LEMON,GOLD]),
                                (22.64,16.55,2.24,2.66,[BLUE,LAPIS,TEAL,LAPIS]),
                                (24.94,18.85,.48,2.79,[GOLD,GILT])]:
            arch(h,0,55.5,rx,ry,w,d,.41,tints,BRASS,22)
        for i in range(14):
            a=pi*(i+.5)/14
            x=23.69*cos(a)
            y=55.5+17.67*sin(a)
            star(h,x,y,.98,.36,2.82,.22,GOLD,BRASS)
        h.prism([(-2.7,76.9),(-2.16,72.1),(0,70.9),(2.16,72.1),(2.7,76.9)],
                1.68,3.26,GILT,BRASS)
        star(h,0,74.,2.2,.91,3.12,.34,FLARE if idx%2 else LIT,GOLD)
    for x in (-24.45,24.45):
        fluted(F,z,x,idx)


def window(f, bay):
    # A deep recess articulated by gold ribs and pools of colored glass.
    f.box(0,37,-6.,33.,79.,10.,OCHRE)
    f.box(0,20.5,0.,32.,48.,2.13,BROWN)
    f.box(0,53.,0.,32.,25.,2.13,BROWN)
    f.box(0,10.,1.8,30.,8.,1.5,CREAM)
    f.box(0,14.,1.97,28.,.71,2.2,GOLD)
    for x in [-11.,11.]:
        f.box(x,28.5,1.73,4.,28.8,2.,HONEY)
        f.box(x,28.5,2.74,2.6,28.8,.19,BLUE)
        for y in range(17,42,4):
            star(f,x,y,1.25,.54,2.79,.16,GOLD,BRASS)
    outline=[(-9.3,14.3),(9.3,14.3)]+[(9.3*cos(pi*i/18),40.5+12.9*sin(pi*i/18)) for i in range(19)]
    f.prism(outline,1.,1.62,NAVY)
    arch(f,0,40.5,9.35,12.94,3.14,1.8,2.,STONE,CREAM,17)
    arch(f,0,40.5,9.5,13.09,.62,2.9,.45,[GILT,GOLD],BRASS,17)
    for j,dx in enumerate([-5.78,0,5.78]):
        top=40.5 if j!=1 else 43.7
        points=[(-2.55,15.2),(2.55,15.2)]+[(2.55*cos(pi*i/10),top+5.*sin(pi*i/10)) for i in range(11)]
        h=f.offset(x=dx)
        h.prism(points,1.61,1.85,POOL if (bay+j)%2 else LIT,SKY)
        arch(h,0,top,2.55,5.,.37,2.1,.42,[GOLD],BRASS,10)
        for x in [-2.76,2.76]:
            h.box(x,(top+15.)/2,2.1,.41,top-15.,.6,GOLD)
        for i in range(4):
            y=15.4+i*6.6
            for sx in [-1.,1.]:
                h.beam((0.,y),(sx*2.61,y+3.3),.42,2.19,.45,TEAL)
                h.beam((sx*2.61,y+3.3),(0.,y+6.6),.42,2.19,.45,TEAL)
        for i in [19.,32.]:
            star(h,0,i,1.77,.88,2.34,.35,LEMON,BRASS,6)
    f.box(0,14.4,2.1,27.,.85,4.,IVORY)
    f.box(0,13.44,2.15,29.,1.02,4.21,GILT)
    for x in [-11.,11.,0.]:
        f.prism([(x-1.8,13.2),(x,7.7),(x+1.8,13.2)],2.91,3.76,BLUE,GILT)


def aisle(z,j):
    for direction in (-1,1):
        f=F.offset(x=24.55*direction,z=z,yaw=-direction*pi/2)
        arch(f,0.,49.2,13.44,12.2,3.84,0.,5.86,STONE,HONEY,15)
        arch(f,0.,49.2,13.14,11.9,.58,3.,.62,[LEMON,GOLD],GILT,15)
        arch(f,0.,49.2,13.77,12.53,1.62,3.,.51,[AQUA,BLUE,VERDE,LAPIS],BRASS,15)
        for k in range(7):
            a=pi*(k+.5)/7
            star(f,14.50*cos(a),49.2+13.2*sin(a),.84,.38,3.17,.39,LIT,BRASS)
        f.box(0.,70.5,0.,33.,11.6,6.23,HONEY)
        f.box(0.,65.,0.,33.,1.4,6.65,CREAM)
        f.box(0.,65.66,.21,33.,.62,6.86,GOLD)
        f.box(0.,.21,.15,33.,7.7,7.3,CREAM)
        f.box(0.,4.14,.25,33.,.75,8.56,GILT)
        f.box(0.,4.91,.25,33.,.81,8.82,IVORY)
        for k in range(8):
            x=(k-3.5)*4.
            f.box(x,2.7,3.83,3.87,1.7,.22,LAPIS if k%3 else SKY)
            f.prism([(x-1.55,2.7),(x,2.05),(x+1.55,2.7),(x,3.35)],3.94,4.1,GOLD)
        if direction==1:
            window(f.offset(z=-10.),j)

def swallow(f, iris=True):
    """Outspread, scimitar-winged martin in front of a gold tessellated sun."""
    oval(f,0,0,13.7,13.7,-.3,.72,GOLD,BRASS,40)
    oval(f,0,0,12.81,12.81,.68,1.,BLUE,TEAL,40)
    for k in range(44):
        a,b=tau*k/44+.014,tau*(k+1)/44-.014
        def sector(r,q):
            return [(w*cos(t),w*sin(t)) for w,t in ((r,a),(q,a),(q,b),(r,b))]
        f.prism(sector(10.8,12.36),.99,1.16,[TEAL,SKY,LAPIS][k%3])
        f.prism(sector(7.6,10.43),.98,1.10,GOLD if k%2 else GILT)
        if k%2:
            a=(a+b)*.5
            f.prism([(9.25*cos(a-.035),9.25*sin(a-.035)),
                     (12.65*cos(a),12.65*sin(a)),(9.25*cos(a+.035),9.25*sin(a+.035))],
                     1.12,1.26,LEMON)
    oval(f,0,0,7.29,7.29,1.,1.34,LIT if iris else POOL,BRASS,32)
    for s in (-1.,1.):
        feather=[(1.2,-1.9),(3.6,-2.8),(8.3,-1.7),(14.,-.4),(20.,3.),
                 (24.8,8.),(27.0,13.8),(20.2,9.6),(12.4,7.6),(6.7,4.9),(2.1,2.)]
        f.prism([(s*x,y) for x,y in feather],1.31,2.14,GOLD,BRASS)
        for i in range(7):
            t=i/7
            u=(i+1)/7
            a=(1.3+t*2.1,1.88-3.75*t)
            b=(1.3+u*2.1,1.88-3.75*u)
            v=(24.-i*2.34,11.79-i*2.16)
            w=(v[0]-.39,v[1]-1.7)
            shape=[a,(v[0]*.52+1.7,v[1]*.46+1.03-i*.237),v,w,
                   (w[0]*.52+2.45,w[1]*.32-.07-i*.39),b]
            f.prism([(s*x,y) for x,y in shape],2.1,2.27+i*.04,[TEAL,VERDE,SKY,ICE][i%4],GILT)
            f.beam((s*(a[0]+1),a[1]),(s*(v[0]-.64),v[1]-.34),.24,2.62,.23,GOLD)
        f.prism([(s*x,y) for x,y in [(0,-2.4),(1.87,-2.71),(3.,-6.6),(7.66,-11.9),
              (3.45,-9.6),(.1,-6.5)]],1.27,2.94,GOLD,BRASS)
        f.prism([(s*x,y) for x,y in [(.6,-4.5),(1.51,-4.1),(2.4,-6.95),
              (5.89,-10.2),(3.17,-8.74)]],2.8,3.21,WHITE,GILT)
    f.prism([(0.,-6.49),(-2.47,-1.15),(-2.11,2.2),(-1.27,3.1),
             (1.76,3.86),(2.56,2.11),(1.77,-2.46)],1.14,3.18,IVORY,GOLD)
    oval(f,.22,3.3,1.99,1.69,2.95,3.52,WHITE,GILT,12)
    oval(f,1.13,3.7,.34,.34,3.5,3.66,NAVY,n=8)
    f.prism([(1.63,4.38),(1.8,3.14),(4.15,3.94)],3.23,3.73,GOLD,GILT)
    f.prism([(-1.82,2.53),(-1.2,.57),(1.65,-.55),(1.96,1.79)],3.15,3.35,'E6512B',BRASS)


def gate(back):
    # Deep stepped apron, sunburst tesserae and a pair of lotus lamps.
    f=F.offset(z=99.*back,yaw=0. if back>0 else pi)
    for x,y,w,p,d,tints in [(21.73,15.85,.82,4.2,6.4,[GOLD,LEMON]),
                           (22.51,16.62,3.48,4.7,5.48,[LAPIS,BLUE,SKY,TEAL]),
                           (25.97,20.09,1.38,4.8,5.88,[CREAM,IVORY]),
                           (27.33,21.45,.83,4.9,6.36,[LIT,GOLD])]:
        arch(f,0,55.5,x,y,w,p,d,tints,BRASS,29)
    for n in range(18):
        a=pi*(n+.5)/18
        star(f,24.27*cos(a),55.5+18.35*sin(a),1.67,.72,7.32,.34,LEMON,BRASS,5)
    for side in [1.,-1.]:
        h=f.offset(x=24.4*side)
        h.box(0.,25.,3.82,7.78,56.,6.9,HONEY)
        for dx in [-2.65,2.65]:
            h.lathe(10,(-1,1.16),[(6.,1.31,IVORY),(8.,1.12,GILT),(9.,.93,GOLD),
                        (47.,.89,CREAM),(48.,1.11,GOLD),(50.,1.24,WHITE)],x=dx,z=7.4)
        for j in range(11):
            y=7.+3.92*j
            h.box(0.,y,7.37,3.42,3.80,.62,TEAL if j%3==0 else LAPIS,GILT)
            h.prism([(0.,y-1.74),(1.54,y),(0.,y+1.74),(-1.54,y)],7.66,7.85,GOLD)
            h.prism([(0.,y-1.25),(.95,y),(0.,y+1.25),(-.95,y)],7.82,8.,POOL if j%2==0 else LIT)
        h.box(0.,3.61,4.,8.66,8.26,9.1,CREAM)
        h.box(0.,8.1,4.,8.96,1.2,9.27,GOLD)
        h.box(0.,50.,4.,8.67,2.9,9.19,GOLD)
        h.box(0.,52.3,4.,8.42,1.94,9.22,TEAL)
        h.box(0.,54.5,4.,8.78,2.43,9.51,WHITE)
        p=h.offset(z=9.87)
        p.lathe(10,(19.,.5),[(20.,1.47,GOLD),(22.5,2.45,BRASS),(23.,2.41,GOLD),
                  (24.,1.26,TEAL),(27.,1.51,LIT),(28.3,1.36,LEMON),
                  (31.,.36,FLARE),(31.7,.08,IVORY)])
    f.prism([(-19,72.),(-12.,88.),(0.,103.),(12.,88.),(19.,72.),
             (12.,75.),(0.,78.),(-12.,75.)],-6.,6.93,HONEY,OCHRE)
    swallow(f.offset(y=88.,z=9.9),back>0)


def stone():
    # The mantling cliff is lofted in weathered strata from water level
    # to the lip; its eastern piers continue down outside the gallery.
    levels=[74.,77.,80.,87.,98.,102.,105.,115.,118.,128.,132.,143.,151.,
            153.,163.,170.,173.,183.,195.,198.,206.,211.]
    n=54
    rims={-1:[],1:[]}
    for s in [-1,1]:
        rows=rims[s]
        for i,h in enumerate(levels):
            ring=[]
            for j in range(n):
                v=j/(n-1)
                x=-22.8+v*116.6
                m=sin(x*.088+.22*i)+.53*cos(x*.27-.19*i)
                if j==0:x= -21. if i==len(levels)-1 else -22.85+1.8*sin(i*.74)
                elif j==1:x= -19.17
                elif j!=n-1:x+=.44*cos(i*.25+j*1.72)
                t=min(1.,max(0.,(h-91.)/25.))
                depth=100.2+(m*2.36+3.71*sin(i*1.38+x*.034)+2.*cos(x*.64))*t
                if j<3:depth=99.+t*2.4
                if i==len(levels)-1 and j<=6:depth=100.
                y=h+(1. if i not in (0,len(levels)-1) else 0.)*(m*.73+R.uniform(-.48,.48))
                if i==len(levels)-1 and j>=8:y+=3.*sin(j*.42)*sin(pi*v)
                ring.append(F.v(x,y,s*depth))
            if rows:
                for j in range(1,n):
                    p=[rows[-1][j-1],rows[-1][j],ring[j],ring[j-1]]
                    if s<0:p.reverse()
                    hue=[1,2,4,5,6,8,9,3,1,5,7,10,12,6,9,14,15,16,11,8,6,15][i]
                    color=LAYERS[max(0,min(hue+R.choice([0,0,0,-1,1]),len(LAYERS)-1))]
                    face(p,color)
            rows.append(ring)
        # Fan of exposed fluted columns at the right edge.
        for j in range(10):
            x=31.1+6.23*j
            phase=cos(j*2.)
            g=F.offset(x=x,z=s*(96.6+phase*4.6))
            g.lathe(7,(-6.,5.6),[(2.,6.,OCHRE),(7.,6.6,LAYERS[5]),
                    (22.7,5.27,LAYERS[8]),(25.,6.9,LAYERS[4]),
                    (26.3,6.4,LAYERS[6]),(51.4,5.6,LAYERS[2]),
                    (60.2,6.1,LAYERS[11]),(66.,6.64,LAYERS[13]),
                    (94.+phase*8.,5.13,LAYERS[9]),(98.+phase*8.,2.46,LAYERS[12])],phase=j*.81)
    front,back=rims[1],rims[-1]
    for row in [0,-1]:
        for j in range(1,n):
            f=[front[row][j-1],front[row][j],back[row][j],back[row][j-1]]
            face(f if row else f[::-1],LAYERS[16] if row else SEPIA)
    # A stable wetted lip along the entire western edge, cut with shelves.
    for seam in [0,-1]:
        for i in range(1,len(levels)):
            f=[front[i-1][seam],back[i-1][seam],back[i][seam],front[i][seam]]
            face(f if seam else f[::-1],LAYERS[i%14])
    for k in range(24):
        g=F.offset(x=43.+k%5*8.69,z=-92.+k//5*38.)
        g.lathe(7,(-6.,12.),[(9.,16.,OCHRE),(19.,14.,LAYERS[6]),
            (44.,12.,LAYERS[2]),(80.,17.,LAYERS[3])],phase=k*.7)

def hanging_gardens():
    # Individual leaves and clusters of bougainvillea on the sunny face.
    for s in (-1,1):
        for tx,ty,tz,radius in [(-14.,114.,101.,6.),(32.,89.,104.,11.),
                 (69.,148.,100.,15.),(78.,31.,100.,10.),(39.,194.,98.,8.)]:
            for j in range(17):
                at=tx+R.uniform(-1,1)*radius
                height=ty+R.uniform(-1,1)*radius*.37
                depth=R.uniform(.31,4.6)
                g=F.offset(x=at,y=height,z=(tz+depth)*s,yaw=0 if s>0 else pi)
                a=R.uniform(1.26,2.84)
                c=R.choice([GREEN,VINE,GREEN,LEAF])
                g.lathe(5,(-a,.23),[(-.44*a,1.4*a,c),(.46*a,1.23*a,LEAF),
                              (a,.47*a,LIME)],phase=R.random())
                if j<11:
                    for k in range(4):
                        u=g.offset(x=R.uniform(-a,a),y=R.uniform(.08,a),z=.91*a)
                        size=R.uniform(.57,1.23)
                        u.lathe(4,(-size,.17),[(0.,size,R.choice([FUCHSIA,PINK])),
                                (size*.83,size*.72,ROSE),(size,.22,PINK)],phase=k*.63)
                if j%4==1:
                    for k in range(R.randint(6,14)):
                        t=k*.7+j
                        x=cos(t)*1.09
                        m=(-1 if k%2 else 1)*R.uniform(.79,1.33)
                        y=-1.61*k
                        g.beam((x,y),(cos(t+.7)*1.09,y-1.61),.47,1.9,.3,VINE)
                        g.prism([(x,y),(x+m*1.1,y-.17),(x+m*1.71,y-2.7),(x+.15,y-1.54)],
                                1.83,2.4,LEAF if k%3 else GREEN,VINE)


def lamps():
    for k,z in enumerate(BAYS[1:-1]):
        for s in [-1,1]:
            g=F.offset(x=21.5*s,z=z+5.4)
            # Suspended teardrop lanterns at the inner spring.
            g.lathe(8,(27.25,.12),[(28.52,.65,GOLD),(29.,.54,BRASS),(29.45,.94,GOLD),
                    (31.31,1.62,LIT),(34.,1.34,LIT),(36.75,.63,LEMON),
                    (37.18,1.12,GILT),(37.65,1.12,LIT),(38.84,.33,TEAL),
                    (40.2,.45,GOLD),(40.78,.25,BRASS),(56.,.13,GOLD)])
            for a in range(6):
                rib=g.offset(yaw=tau*a/6.)
                rib.prism([(-.14,29.6),(.14,29.6),(.125,36.8),(-.125,36.8)],.61,.96,GOLD)
                h=g.offset(x=1.32*sin(a*tau/6),z=1.32*cos(a*tau/6))
                h.lathe(4,(30.84,.12),[(33.5,.17,GILT),(35.,.11,GOLD)])


def audit(path):
    data=path.read_bytes()
    magic,version,size,length,kind=struct.unpack_from('<4sIII4s',data)
    assert magic==b'glTF' and version==2 and size==len(data) and kind==b'JSON'
    meta=json.loads(data[20:20+length])
    assert len(meta['nodes'])==1 and set(meta['nodes'][0])=={'mesh','name'}
    parts=meta['meshes'][0]['primitives']
    def unpack(index):
        acc=meta['accessors'][index]
        view=meta['bufferViews'][acc['bufferView']]
        offset=28+length+view.get('byteOffset',0)+acc.get('byteOffset',0)
        ty={5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[acc['componentType']]
        n={'VEC3':3,'SCALAR':1}[acc['type']]
        stride=np.dtype(ty).itemsize
        return np.ndarray((acc['count'],n),ty,data,offset,strides=(view.get('byteStride',stride*n),stride))
    lowest=1000.
    width=1000.
    min_area=1000.
    lip=[]
    ids=[]
    coords=[]
    for part in parts:
        assert {'COLOR_0','NORMAL','POSITION'}.issubset(part['attributes'])
        points=unpack(part['attributes']['POSITION'])
        indices=unpack(part['indices']).reshape(-1,3)
        assert np.isfinite(points).all() and indices.min()>=0 and indices.max()<len(points)
        faces=points[indices]
        v=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
        min_area=min(min_area,float(np.min(np.linalg.norm(v,axis=1))*.5))
        x0,y0,_=faces.min(axis=1).T
        x1,y1,_=faces.max(axis=1).T
        lane=(x0<=19.)&(x1>=-19.)
        body=(y0<=61.)&(y1>=9.)
        assert not (body & lane).any(),faces[body & lane][:2]
        if lane.any():lowest=min(lowest,float(y0[lane].min()))
        if body.any():width=min(width,float(np.min(np.maximum(x0[body],-x1[body]))))
        lip.extend(points[(abs(points[:,0]+21.)<.0002)&(abs(points[:,1]-211.)<.0002),2].tolist())
        coords.append(points)
        ids.append(len(indices))
    xyz=np.vstack(coords)
    result={'name':'grotto','triangles':sum(ids),'triangles_by_draw':ids,
            'draws':len(parts),'bytes':size,'min':xyz.min(axis=0).round(4).tolist(),
            'max':xyz.max(axis=0).round(4).tolist(),'min_triangle_area':min_area,
            'lip_z_range_at_x_minus21_y211':[min(lip),max(lip)],
            'min_y_over_abs_x_19':lowest,'minimum_half_width_y9_to_61':width}
    print('AUDIT',result,flush=True)
    assert min(lip)<=-98. and max(lip)>=98.
    assert result['min'][0]>=-29. and result['max'][0]<=95. and np.abs(xyz[:,2]).max()<=114.
    assert min_area>1e-7 and len(parts)==3 and width>=19. and lowest>=61.
    assert result['triangles']<175000
    return result


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    rock=geo.paint('Riven sandstone, lapis and gold')
    rock.use_backface_culling=False
    rock.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.64
    lamps_a=geo.paint('Amber panes and gallery lamps',(1.,.421,.092))
    lamps_b=geo.paint('Sky-blue spillway glass',(.05,.80,1.))
    facets={}
    def measure(name):
        facets[name]=sum(len(f)-2 for f in geo.faces)-sum(facets.values())
    stone()
    measure('Rock')
    for i,z in enumerate(BAYS):
        transverse(z,i)
    measure('Ribs and piers')
    for i in range(6):
        coffers(BAYS[i+1],BAYS[i],i)
        aisle(BAYS[i]+SPACING*.5,i)
    measure('Coffers and niches')
    gate(1)
    gate(-1)
    lamps()
    measure('Portal')
    hanging_gardens()
    measure('Vines')
    print('PARTS',facets,sum(facets.values()),flush=True)
    mesh=bpy.data.meshes.new('Swallow gallery')
    mesh.from_pydata(geo.points,[],geo.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    tiny=[t.polygon_index for t in mesh.loop_triangles if t.area<1e-7]
    assert not tiny,[(geo.colors[i], [geo.points[k] for k in geo.faces[i]]) for i in tiny[:2]]
    for m in (rock,lamps_a,lamps_b):
        mesh.materials.append(m)
    paint=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
    cache={}
    for poly,code in zip(mesh.polygons,geo.colors):
        if code in [LIT,FLAME]:poly.material_index=1
        elif code in [POOL,FLARE]:poly.material_index=2
        if code not in cache:cache[code]=(*(v/255. for v in bytes.fromhex(code)),1.)
        rgba=cache[code]
        for idx in poly.loop_indices:paint.data[idx].color_srgb=rgba
    obj=bpy.data.objects.new('House of the Swallow',mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    path=OUT/'grotto.glb'
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_yup=True,
                     use_selection=True,export_cameras=False,export_lights=False)=={'FINISHED'}
    report=audit(path)
    report['parts']=facets
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'falls_passage.blend'))
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS Grotto',report['triangles'],report['draws'])


if __name__=='__main__':
    build()
