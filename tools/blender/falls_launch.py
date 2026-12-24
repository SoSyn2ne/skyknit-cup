"""Two broken channels at Swallow Falls, hand modeled in Godot Y-up metres.
Use tools/world_tour_blender.ps1 -Model falls_launch. The game adds flowing
water between the stone cheeks, directly above the broken inner bed.
"""
from pathlib import Path
from math import cos, sin, pi, tau, hypot, ceil
from random import Random
import json
import struct
import sys

import bpy
import numpy as np

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import frost_village as geo
from frost_village import face, Frame

ART=geo.ROOT/"godot/art/falls"
QA=geo.ROOT/"artifacts/grand-prix/world-tour/qa/falls_launch"
R=Random(635933)
SHALE, UMBER, CUT, COIN, WARM = "754539","9A6247","A37553","CF9260","FFC778"
GILT, GOLD, SUN, BRASS, BRONZE = "B46B22","F0A12E","FFDA7F","A65012","632C18"
WALL=["E3B98A","F3C99A","E6C59B","F3D6A2","D5A178","F9D9AC"]
WASH=["FFEBBC","FFE2B3","D09061","EDC793","FFEBCA","F6DBAA"]
IVORY, MILK, SHADOW = "FFEDC9", "FFFFF4", "68453F"
INK, NIGHT, CYAN, SEA, GREEN = "182242","112559","028EAB","00C9D8","17AB7C"
TILES=["063DBC","072988","0946BF","122E77","0052BF","0944BE"]
FEATHERS=["053E54","04647C","00798A","0A8A91","00A29E","29B8A7"]
HERB=["234820","497816","738E1C","A8B934","85B523"]
BRIGHT=["AC0647","DE0041","FF0E52","FC3C7B","FF84A1"]
RUST, ORANGE, FLAME = "BD3612","FF5305","FF8217"
LIPS={-1:-64.,1:-78.}
counts={}
silk=set()


def simple(f,shape,z,color):
    ids=[f.v(x,y,z) for x,y in shape]
    area=sum(shape[i-1][0]*y-x*shape[i-1][1] for i,(x,y) in enumerate(shape))
    face(ids if area>0 else ids[::-1],color)


def record(tag):
    count=sum(len(p)-2 for p in geo.faces)
    counts[tag]=count-sum(counts.values())


def strip(f,a,b,width,z,color):
    dx,dy=b[0]-a[0],b[1]-a[1]
    q=width*.5/hypot(dx,dy)
    x,y=dy*q,-dx*q
    simple(f,[(a[0]+x,a[1]+y),(b[0]+x,b[1]+y),
              (b[0]-x,b[1]-y),(a[0]-x,a[1]-y)],z,color)


def disk(n,r):
    return [(r*cos(k*tau/n),r*sin(k*tau/n)) for k in range(n)]


def arctile(r,s,start,end):
    return [(rad*cos(a),rad*sin(a)) for a,rad in
            [(start,r),(start,s),(end,s),(end,r)]]


def curved(a,b,c,d,n=10):
    pts=[]
    for k in range(n+1):
        t=k/n
        pts.append(tuple(u*(1.-t)**3+3*v*t*(1.-t)**2+3*w*t*t*(1.-t)+x*t**3
                         for u,v,w,x in zip(a,b,c,d)))
    return pts


def path(f,ps,z,r,color):
    for a,b in zip(ps,ps[1:]):
        strip(f,a,b,r,z,color)


def swallow(x,y,w,flip):
    # Split rudder and bent sword wings, inlaid in the medallion and on silk.
    pts=[(1.05,.086),(.92,.123),(.85,.19),(.73,.19),(.63,.117),(.41,.095),
         (.18,.40),(-.58,.86),(-.05,.29),(.025,.091),(-.19,.042),
         (-.97,.179),(-.39,-.033),(-.94,-.265),(-.08,-.113),(.21,-.119),
         (.05,-.41),(-.69,-.72),(-.21,-.67),(.32,-.46),(.54,-.122),
         (.74,-.04),(.82,.03)]
    return [(x+a*flip*w,y+b*w) for a,b in pts]


def emblem(base,side):
    f=base.offset(y=239.8,z=3.54)
    for r,b,z,c in [(8.89,-.95,.01,CUT),(8.65,-.12,.31,GILT),(8.49,.22,.52,SUN),
                    (8.24,.49,.56,BRASS),(8.01,.49,.62,COIN),(7.54,.56,.69,BRASS),
                    (7.30,.64,.77,SUN),(7.05,.72,.83,BRONZE)]:
        f.prism(disk(48,r),b,z,c,BRONZE)
    for i in range(48):
        a=i*tau/48
        simple(f,arctile(7.64,8.0,a+.009,a+tau/48-.009),.628,
               SEA if i%3==0 else TILES[1+i%4])
    f.prism(disk(16,.64),.81,.898,NIGHT)
    for j in range(10):
        r=.46+j*.645
        count=6+j*5
        for i in range(count):
            a=(i+(.5 if j%2 else 0)+j*.14)*tau/count
            tile=arctile(r+.04,r+.64,a+.031/r,a+tau/count-.031/r)
            color=R.choice(TILES if j%4!=1 else [CYAN,SEA,TILES[1],TILES[2],TILES[5]])
            simple(f,tile,.887+R.uniform(.0,.023),color)
    for i in range(12):
        a=i*tau/12
        simple(f,[(rad*cos(a+k),rad*sin(a+k)) for rad,k in
                [(5.,0),(6.14,-.038),(6.85,0),(6.14,.038)]],.94,GOLD)
    for sign in [-1,1]:
        arc=curved((sign*5.93,-2.2),(sign*3.36,-2.8),(sign*.41,-5.61),
                   (sign*1.14,-6.56))
        path(f,arc,.948,.38,BRASS)
        path(f,arc,.961,.22,SUN)
    f.prism(swallow(0.,.6,5.09,-side),.918,1.113,IVORY,GILT)
    f.prism(swallow(0.,.6,4.92,-side),1.11,1.17,MILK,IVORY)


def feather(base,side,start,control,end,breadth,z,tone):
    # Each solid has a convex, gold-edged cross section. Its root is hidden
    # behind the next layer but the quill and iridescent vanes remain visible.
    outer=[(start[0],start[1]),control,
           (end[0]+1.5,end[1]-.32*(end[1]-start[1])),end]
    points=curved(*outer,12)
    last=None
    for i,(x,y) in enumerate(points):
        a=points[max(0,i-1)]
        b=points[min(12,i+1)]
        length=hypot(b[0]-a[0],b[1]-a[1])
        dx=-(b[1]-a[1])/length
        dy=(b[0]-a[0])/length
        t=i/12
        r=breadth*(.02+sin(pi*(t*.82+.18))**.85)*(1.1-.4*t)
        row=[]
        for k,h in [(-1.,-.18),(-1.,.11),(-.89,.26),(-.055,.69),
                    (.064,.69),(.88,.26),(1.,.11),(1.,-.18)]:
            row.append(base.v(-side*(x+r*dx*k),y+r*dy*k,z+r*h-3.6*t*t))
        if side<0:row.reverse()
        if last:
            geo.join(last,row,[BRONZE,BRASS,GOLD,FEATHERS[tone],SUN,FEATHERS[tone+1],GILT,BRASS])
        else:face(row[::-1],BRASS)
        last=row
    face(last,GOLD)


def gilded_crest(base,side):
    f=base.offset(y=248.1)
    def profile(ps,back,front,paint,edge):
        f.prism([(-side*x,y) for x,y in ps],back,front,paint,edge)
    fan=[(0,1.5),(-8.3,.5),(-16.3,2.75),(-20.,6.4),(-24.,10.5),
         (-26.,15.8),(-27.4,21.),(-26.4,22.),(-20.,17.),(-11.,13.6),
         (-2.,11.9),(3.,10.),(6.5,5.),(6.1,1.1)]
    profile(fan,-3.5,-2.8,BRASS,BRONZE)
    tips=[(-29.9,23.73),(-29.7,19.),(-28.46,14.1),(-26.37,9.83),
          (-23.13,5.57),(-19.2,2.23),(-15.13,-.43),(-11.22,-1.87)]
    for j,(x,y) in enumerate(tips):
        root=(1.3-j*.42,9.74-j*1.08)
        ctrl=(-14.3+j*.6,10.6-j*1.24)
        feather(f,side,root,ctrl,(x,y),2.23-j*.063,2.24+.29*j,1+j%3)
    for j in range(6):
        feather(f,side,(3.9-j*.66,8.8-j*.9),(-4.82,9.61-j*1.35),
                (-13.6+j*1.61,12.2-j*2.40),1.56,4.70+.22*j,j%3)
    crown=curved((-13.6,14.),(-6.2,12.1),(1.74,14.29),(6.98,10.67))
    beak=curved(crown[-1],(9.36,9.35),(10.,7.76),(9.47,6.1))
    face_line=curved(beak[-1],(8.91,7.74),(5.29,8.31),(4.88,6.8))
    breast=curved(face_line[-1],(3.87,4.),(8.74,2.73),(8.36,-.09))
    base_line=[(6.68,-.29),(.18,2.07),(-6.,3.14),(-2.35,5.84),(-1.3,8.62),(-5.56,11.28)]
    profile(crown+beak[1:]+face_line[1:]+breast[1:]+base_line,3.,6.45,GOLD,BRASS)
    profile([(-9.8,13.),(-3.69,12.33),(2.61,12.11),(6.7,10.16),(7.55,9.14),
             (5.46,9.11),(2.7,8.35),(5.3,7.65),(3.51,6.14),(4.7,3.08),
             (6.48,1.55),(1.2,3.22),(-1.18,5.27),(.6,9.5),(-3.85,11.55)],
            6.44,6.7,GILT,BRONZE)
    profile([(-4.7,12.),(3.37,11.37),(5.25,10.23),(2.59,9.43),(-.82,10.06)],6.65,6.86,SUN,BRASS)
    eye=f.offset(x=-side*4.62,y=9.03,z=6.93)
    for i,(r,c) in enumerate([(.76,BRONZE),(.58,SEA),(.42,NIGHT),(.17,MILK)]):
        simple(eye.offset(x=-.16 if i==3 else 0,y=.13 if i==3 else 0),disk(14,r),.07*i,c)
    # A volute sweeps from the throat down and over the mosaic border.
    curl=f.offset(x=-side*.25,y=1.,z=7.1)
    curl.prism(disk(32,3.49),-1.6,.25,BRONZE)
    curl.prism(disk(32,3.26),.19,.29,TILES[3])
    ps=[]
    for j in range(49):
        a=j*2.58*pi/48
        rad=.26+.424*a
        ps.append((-side*rad*cos(a),rad*sin(a)))
    path(curl,ps,.305,.56,GOLD)
    path(curl,ps,.321,.20,SUN)
    for j in range(12):
        a=tau*j/12
        simple(curl.offset(x=2.87*cos(a),y=2.87*sin(a)),disk(6,.113),.34,SEA)

def banner(f,side):
    # Undulating silk split into two different profiles with a tiny gold hem.
    pole=f.offset(x=side*53.1,z=-48.8)
    pole.lathe(10,(217,1.64),[(224,1.37,CUT),(228,1.37,WALL[2]),(229,.73,GILT),
              (231,.54,GOLD),(265,.35,SHADOW),(276,.295,BRONZE),
              (280,.28,COIN),(281,.62,GOLD),(282,.62,SUN),(284,.047,GOLD)])
    for y in [231.,260.,263.,268.,278.,279.8]:
        pole.lathe(9,(y,.42),[(y+.23,.5,BRASS),(y+.42,.38,GOLD)])
    for tier in [0,1]:
        length=20.88 if tier==0 else 17.28
        def pt(t,u,advance=0):
            top=278.-tier*14.7
            fold=sin(t*12.1+tier*.4+side*.38-u*.46)
            x=-side*(length*t-.17*t*u+sin(t*pi*2)*.55)
            y=top-u*((10.8-5.8*t) if tier==0 else 5.2-3.9*t)
            y+=t*2.44*fold-6.2*t+u*.82*cos(t*7.)
            z=2.77*t*fold+.33*u+6.15*t+.52*sin(u*4.+t*10.)+advance
            return pole.v(x,y,z)
        knots=[0,.027,.077,.225,.45,.63,.78,.93,.976,1.]
        for i in range(25):
            for j in range(len(knots)-1):
                ps=[pt((i+k)/25,knots[j+v]) for k,v in [(0,0),(1,0),(1,1),(0,1)]]
                if side<0:ps.reverse()
                c=([FLAME,ORANGE,ORANGE,RUST] if tier==0 else [CYAN,SEA,CYAN,FEATHERS[2]])[
                    int((1.+cos(i*.57+j*.081))*1.98)]
                if j in (0,8):c=GOLD if not tier else SUN
                silk.add(len(geo.faces))
                face(ps,c)
        if not tier:
            # Follow each silk fold with a small linear white swallow outline.
            curve=swallow(.39,.46,.213,1)
            ids=[pt(t,.46+(u-.46)*1.69,.29) for t,u in curve]
            silk.add(len(geo.faces))
            face(ids if side>0 else ids[::-1],MILK)


def vine(f,x,y,z,h,n,rich=False):
    # A polychrome strand of leaves, fuchsia bracts and vanilla stars.
    start=R.random()*tau
    for i in range(n):
        t=i/n
        angle=start+t*tau*1.51
        center=f.offset(x=x+.47*sin(angle),y=y-h*t,z=z+.41*cos(angle))
        size=R.uniform(.71,1.18)*(1.-t*.5)
        for j in range(4):
            u=angle+j*2.4
            leaf=center.offset(y=R.uniform(-.3,.3),yaw=u)
            a=leaf.v(0,0,0)
            b=leaf.v(.43*size,.46*size,.53*size)
            c=leaf.v(.12*size,.02*size,1.91*size)
            d=leaf.v(-.68*size,.41*size,.66*size)
            m=leaf.v(0,.63*size,.67*size)
            for corners in ((a,b,m),(m,b,c),(c,d,m),(d,a,m)):
                color=R.choice(HERB)
                face(corners,color)

        if R.random() < (.88 if rich else .37):
            bloom=center.offset(x=-.86*sin(angle),z=.35+R.random()*.68,y=.49,yaw=angle*.2)
            for a in (0,1.25,2.5,3.75,5.):
                twig=bloom.offset(yaw=a)
                p=twig.v(0,0,0)
                q=twig.v(.50*size,.47*size,.34*size)
                r=twig.v(0,.88*size,.95*size)
                s=twig.v(-.55*size,.68*size,.44*size)
                face([p,q,r,s],R.choice(BRIGHT))

            simple(bloom.offset(y=.55),disk(5,.18*size),.51,SUN)


def crest(f,side):
    # A mosaic vault above two piers spanning the flowing channel.
    base=f.offset(x=41.5*side,z=-38.,yaw=-side*.12)
    for sign in [-1,1]:
        base.box(sign*8.55,235.,0,3.92,14.2,6.8,WALL[1],CUT)
        base.box(sign*8.55,229.88,0,4.,1.19,7.5,IVORY,WALL[0])
        base.box(sign*8.39,233.11,0,3.98,.55,7.47,WASH[0],CUT)
        base.box(sign*8.55,241.8,0,3.96,.8,7.41,IVORY,COIN)
    base.box(0,239.79,0,20.38,17.85,7.16,CUT,WALL[2])
    for count in range(4):
        y=231.72+count*4.37
        for sign in [-1,1]:
            base.box(sign*8.21,y,3.67,4.46,4.28,.68,R.choice(WALL),COIN)
    for y,w,h,d,c in [(231.02,20.94,.78,7.81,WALL[1]),(247.47,20.99,.41,8.12,GILT),
                       (248.37,21.66,1.47,8.61,WASH[3]),(249.29,21.91,.50,9.23,IVORY)]:
        base.box(0,y,0,w,h,d,c,WALL[1])
    for i in range(16):
        base.box(-9.79+i*1.31,248.38,4.328,1.21,1.13,.12,R.choice([CYAN,TILES[3],TILES[2]]))
        simple(base.offset(x=-9.79+i*1.31,y=248.38),disk(4,.35),4.41,GOLD)
    for i in range(18):
        a,b=pi*i/18+.005,pi*(i+1)/18-.005
        base.offset(y=239.8).prism(arctile(7.94,9.16,a,b),3.94,4.29,R.choice(WASH),COIN)
    emblem(base,side)
    gilded_crest(base,side)
    banner(f,side)
    for t in range(8):
        vine(base,side*(8.17+R.uniform(-1,3)),249.28,4.6,
             R.uniform(3.1,13.),R.randint(5,11),True)


def arches(root,z0,z1,n,h,spring,thick,low):
    # Local X runs along +Z. Every span has a real curved underside
    # and independently cut wedge stones outlining both faces.
    dx=(z1-z0)/n
    width=16.8 if low else 17.4
    count=13 if low else 11
    a=dx*.5-thick*.5
    b=h-spring-(4.3 if low else 3.9)
    band=3.21 if low else 2.13
    for i in range(n):
        f=root.offset(x=z0+dx*(i+.5),y=spring)
        def rib(t,pad=0):
            return ((a+pad)*cos(t),(b+pad)*sin(t))
        for k in range(count):
            u,v=pi*k/count, pi*(k+1)/count
            p,q=rib(u),rib(v)
            f.prism([p,q,(q[0],h-spring),(p[0],h-spring)],
                    -width/2,width/2,R.choice(WALL),CUT)
            u+=.003
            v-=.003
            for side in [0,pi]:
                front=f.offset(yaw=side)
                prism=front.prism
                d=.51 if k==count//2 else 0.
                prism([rib(u),rib(v),rib(v,band+d),rib(u,band+d)],width*.5-.13,
                      width*.5+.89+d,R.choice(WASH),COIN)
                prism([rib(u,band*.64),rib(v,band*.64),rib(v,band*.84),rib(u,band*.84)],
                      width*.5+.87+d,width*.5+.96+d,
                      GOLD if d else R.choice(TILES),GILT)
        for side in [0,pi]:
            front=f.offset(yaw=side,z=0)
            for x in [-1.,1.]:
                tile=front.offset(x=x*a*.81,y=b*.86)
                simple(tile,[(0,-1.46),(1.,0),(0,1.46),(-1.,0)],width*.5+.19,TILES[2])
                simple(tile,[(0,-.91),(.56,0),(0,.91),(-.56,0)],width*.5+.2,SEA)
    for i in range(n+1):
        f=root.offset(x=z0+i*dx)
        y=15. if low else 125.8
        f.box(0,(y+h)/2,0,thick+.03,h-y,width,CUT,COIN)
        for side in [0,pi]:
            front=f.offset(yaw=side)
            stone_rows=9 if low else 7
            for k in range(stone_rows):
                m=(spring-y)/stone_rows
                front.box(0,y+(k+.5)*m,width*.5,thick+.16,m-.1,1.0,R.choice(WALL),COIN)
            front.box(0,(h+spring)/2,width*.5,thick,h-spring,.31,R.choice(WALL))
            front.lathe(8,(y,thick*.233),
                        [(y+3.,thick*.22,CUT),(y+4.2,thick*.205,WALL[0]),
                         (spring-4.,thick*.137,R.choice(WASH)),(spring-2.,thick*.193,COIN),
                         (spring-.72,thick*.21,WALL[1])],z=width*.5+.27,phase=pi/8)
            if not low and (i+side)%3<.8:
                vine(front,0,h-.8,width*.5+.49,14.,7)
        for t,w,b,c in [(y+1.35,1.32,2.71,CUT),(y+3.1,1.15,1.,WALL[0]),
                        (spring-2.4,1.24,2.4,CUT),(spring-.78,1.35,1.46,IVORY),
                        (h-1.4,1.41,2.76,WASH[1])]:
            f.box(0,t,0,thick*w,b,width+3.19,c,COIN)
    for y,w,u,c in [(h+.4,width+2.36,1.6,WASH[2]),(h+1.3,width+3.41,.61,IVORY),
                    (h-1.31,width+1.76,.98,TILES[3]),(h-1.99,width+1.56,.37,GOLD)]:
        root.box((z0+z1)*.5,y,0,z1-z0+thick,u,w,c,CUT)


def trough(f,side,lip):
    f.box(0,219.42,(194.+lip+1.2)*.5,20.,7.32,194.-lip-1.2,CUT,UMBER)
    # The bed finishes in a line of differently fractured stones.
    for j in range(6):
        x=-5.+2.*j
        front=lip-R.uniform(.07,.94)
        f.box(x,221.,.5*(front+lip+8.),1.975,6.,lip+8.-front,R.choice(WALL),CUT)
        f.box(x,223.47,.5*(194.+lip+8.),1.977,1.04,194.-lip-8.,R.choice(WALL),CUT)
        for i in range(3):
            p=lip+1.6+.59*i
            f.offset(x=x,y=216.6,z=p).prism(
                [(-1.,-.2),(-.44,-R.uniform(1.73,4.3)),(1.,-.35),(.95,1.23),(-1.,.8)],
                -.6,.6,R.choice(WALL),CUT)
    for j in [-1.,1.]:
        wall=f.offset(x=8.*j,yaw=-j*pi/2)
        # Bond the coping in staggered courses. The unbroken exterior
        # receives a string of individually painted blue cheek stones.
        for row,y in enumerate([220.1,223.4,226.44,229.]):
            start=lip+R.uniform(.2,5.)+(.9 if j==side else 3.2)
            k=0
            while start<193.:
                width=R.uniform(5.66,11.24)
                if start+width>191.:width=194.-start
                end=start+width
                edges=[(-.5*width+.04,-1.4),(.5*width-.1,-1.4),(.5*width-.06,1.21),
                       (.5*width-R.uniform(.24,.95),1.43),(-.5*width+R.uniform(.35,.75),1.43),
                       (-.5*width+.04,1.12)]
                if k==0 and j>0:
                    edges[4]=(-.5*width+1.39,1.17)
                    edges[5]=(-.5*width+.24,.39)
                block=wall.offset(x=j*(start+end)*.5,y=y+R.uniform(-.13,.12))
                block.prism(edges,-2.0 if row<3 else -2.12,1.97,
                            R.choice(WALL if row<3 else WASH),R.choice(WALL))
                if row==0:
                    block.glazing(0,.13,1.99,width*.93,.97,R.choice(TILES))
                    for sc,c in [(1.,SUN),(.79,CYAN)]:
                        simple(block,[(0,-.67*sc),(.95*sc,0),(0,.67*sc),(-.95*sc,0)],
                               2.056-.03*sc,c)
                if row==3 and R.random()<.74:
                    block.prism([(-.93,-1.1),(.9,-1.12),(.4,-.9),(-.22,-.77)],
                                1.971,1.98,COIN)
                k+=1
                start=end
        # Continuous mortar courses keep the U-shaped retaining wall watertight.
        for z in [lip+10.,lip+25.,-22.,-3.,36.,83.,129.,168.]:
            if z<lip+2.:continue
            if j==side:
                vine(f,9.53*j,230.,z,R.uniform(4.,13.),7,True)
            elif z>-.5:
                vine(f,8.03*j,229.32,z,R.uniform(2.2,6.36),5)
        wall.box(j*(194.+lip+3.9)*.5,224.02,0,194.-lip-3.9,9.79,3.85,CUT)
    for i in range(4):
        # Reinforcement ribs below the channel and 4 irregular broken projections.
        z=lip+i*3.22+5.
        f.box(R.uniform(-3.,3.),215.-.49*i,z,10.+R.random()*5,2.3,2.61,WALL[i],CUT)


def build():
    for side,lip in LIPS.items():
        origin=Frame(x=side*41.)
        along=origin.offset(yaw=-pi/2)
        arches(along,lip+13.,186.,4,125.,79.,10.4,True)
        arches(along,lip+13.,186.,8,215.,191.,6.9,False)
        record(f"arcades {side}")
        trough(origin,side,lip)
        record(f"channel {side}")
        crest(Frame(),side)
        record(f"swallow and flowers {side}")
    print("MODELED",counts,flush=True)
    mesh=bpy.data.meshes.new("Two wings above the flood")
    mesh.from_pydata(geo.points,[],geo.faces)
    mesh.update()
    assert not mesh.validate(verbose=False)
    mesh.calc_loop_triangles()
    low=min(t.area for t in mesh.loop_triangles)
    assert low>1.e-8,low
    obj=bpy.data.objects.new("Races of the swallow queen",mesh)
    bpy.context.collection.objects.link(obj)
    for label,metal,rough in [("River limestone and enamel",.0,.79),
                              ("Beaten gold and brass",.43,.29),
                              ("Lapis and turquoise",.14,.31),
                              ("Woven silk and flowers",.02,.81)]:
        mat=geo.paint(label)
        if label=="Woven silk and flowers":mat.use_backface_culling=False
        bsdf=mat.node_tree.nodes.get("Principled BSDF")
        bsdf.inputs["Metallic"].default_value=metal
        bsdf.inputs["Roughness"].default_value=rough
        mesh.materials.append(mat)
    palette=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(mesh.polygons,geo.colors):
        if poly.index in silk or c in HERB+BRIGHT:
            poly.material_index=3
        elif c in (GILT,GOLD,BRASS,BRONZE,SUN):
            poly.material_index=1
        elif c in TILES+FEATHERS+[CYAN,SEA,NIGHT]:
            poly.material_index=2
        scale=.95+.05*sin(poly.index*.62)
        for i in poly.loop_indices:
            palette.data[i].color_srgb=(*[v*scale/255 for v in bytes.fromhex(c)],1.)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    return low


def audit(path):
    data=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from("<4sIII4s",data)
    assert (magic,version,size,kind)==(b"glTF",2,len(data),b"JSON")
    meta=json.loads(data[20:20+n])
    assert len(meta["nodes"])==1
    assert not {"rotation","translation","scale","matrix"}.intersection(meta["nodes"][0])
    def read(a):
        info=meta['accessors'][a]
        view=meta['bufferViews'][info['bufferView']]
        dt={5126:'<f4',5123:'<u2',5125:'<u4',5121:'<u1'}[info['componentType']]
        off=28+n+view.get('byteOffset',0)+info.get('byteOffset',0)
        dim={'VEC3':3,'SCALAR':1}[info['type']]
        bs=np.dtype(dt).itemsize
        return np.ndarray((info['count'],dim),dt,data,off,(view.get('byteStride',bs*dim),bs))
    parts=meta['meshes'][0]['primitives']
    pts=[]
    for p in parts:
        assert {"POSITION","NORMAL","COLOR_0"}<=set(p['attributes'])
        vertices=read(p['attributes']['POSITION'])
        indices=read(p['indices']).reshape(-1,3)
        assert np.isfinite(vertices).all() and int(indices.max())<len(vertices)
        pts.append(vertices[indices])
    triangles=np.concatenate(pts)
    bottom=triangles.min(axis=(0,1))
    top=triangles.max(axis=(0,1))
    x,y,z=[triangles[:,:,i] for i in range(3)]
    spans=np.where(x.mean(1)>0,x.min(1),-x.max(1))
    clear=spans.min()
    print("EXTENTS",bottom,top,"TRIANGLES",len(x),"HALF SPAN",clear,flush=True)
    for side,lip in LIPS.items():
        # No stone inside either 12 m open trough at the waterline.
        collides=(x.max(1)>41*side-5.99)&(x.min(1)<41*side+5.99)&(y.max(1)>225.99)&(y.min(1)<226.01)
        if collides.any():print('WATER',triangles[collides][:2],collides.sum(),flush=True)
        assert not collides.any()
    assert clear>=29 and len(x)<155000 and len(parts)<=6
    return dict(triangles=len(x),draws=len(parts),min=bottom.tolist(),max=top.tolist(),
                half_span=float(clear),waterline=226,lips=LIPS,water_obstructions=0,
                modeled=counts,bytes=size)


if __name__=="__main__":
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    area=build()
    path=ART/"launch.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                     use_selection=True,export_cameras=False,
                                     export_lights=False)=={"FINISHED"}
    report=audit(path)
    report['min_triangle_area']=area
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"falls_launch.blend"))
    print("PASS",len(geo.points),report['triangles'],flush=True)
