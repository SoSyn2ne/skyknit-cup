"""Nordic lantern bridge, sea beacon, net shed and turf lodge.

Run via tools/world_tour_blender.ps1 -Model fjord_wharf. All models have
a +Z entrance and +Y up in Godot. The two waterfront facilities stand on
piles with their origin at tide level. No linked models or textures.
"""
from pathlib import Path
from math import sin, cos, pi, tau, hypot
import json
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import frost_village as geom
from frost_village import Frame, face, join, INK, HONEY, SUN

QA = geom.ROOT / "artifacts/grand-prix/world-tour/qa/fjord_wharf"
ART = geom.ROOT / "godot/art/fjord"
PITCH, WALNUT, ASH, OAK, CEDAR = "252034", "422334", "663334", "915034", "B36640"
CUT, PINE, STRAW = "E89B55", "574130", "E6BA77"
SLATE, LAPIS, EDGE = "152440", "21365C", "45516C"
STONE, SHALE, IVORY = "777389", "414459", "FFE0A1"
BRASS, GOLD, LIGHT = "AF5B28", "F3A93B", "FFD477"
CRIMSON, EMBER, ROSE = "92142C", "C32638", "E53840"
TURF, MOSS, LIME, DEEP = "557234", "71903B", "9FB444", "2F4934"


def medallion(f, radius, z, color, sides=12):
    f.prism([(radius*sin(i*tau/sides), radius*cos(i*tau/sides))
             for i in range(sides)], z-.22*radius, z, color, BRASS)


def axe_knot(f, r):
    # A continuous double loop carved through the field of a shield.
    medallion(f, r, .12*r, GOLD, 16)
    medallion(f, r*.88, .18*r, CRIMSON, 16)
    for i in range(4):
        a = i*pi*.5
        def at(x, y):
            return ((x*cos(a)-y*sin(a))*r, (x*sin(a)+y*cos(a))*r)
        for p, q in [((.06,.28),(.46,.61)), ((.46,.61),(.57,.26)),
                     ((.57,.26),(.18,-.03))]:
            f.beam(at(*p),at(*q),.084*r,.216*r,.064*r,LIGHT)
    medallion(f, r*.223, .36*r, GOLD, 8)


def wyrm(f, size):
    # The raised neck sweeps past the ridge. Both cheeks receive a gilt
    # scroll, a bright eye, a brow, an incisor and an inset cheek scale.
    path = [(-.54,-.22),(.1,-.22),(.05,.19),(.25,.47),(.67,.64),
            (1.06,.63),(1.14,.72),(1.17,.98),(.89,.9),(.54,1.03),
            (.36,1.29),(-.03,1.22),(-.39,1.49),(-.27,1.14),(-.58,1.07),
            (-.4,.83),(-.23,.77),(-.44,.5)]
    def shape(pts, z1, z2, c, edge=None):
        f.prism([(x*size,y*size) for x,y in pts],z1*size,z2*size,c,edge)
    shape(path,-.155,.155,OAK,GOLD)
    shape([(.18,.56),(.77,.26),(1.0,.34),(.74,.42),(.32,.68)],
          -.118,.118,BRASS,GOLD)
    shape([(.85,.69),(.94,.69),(.87,.49)],-.1,.1,IVORY)
    for s in [-1,1]:
        for a,b in [((-.28,-.18),(-.21,.38)),((-.21,.38),(-.05,.68)),
                    ((-.05,.68),(.22,.81)),((.22,.81),(.93,.77)),
                    ((-.25,1.1),(.29,1.03)),((.29,1.03),(.69,.83))]:
            f.beam(tuple(v*size for v in a),tuple(v*size for v in b),.074*size,
                   s*.176*size,.05*size,LIGHT)
        shape([(-.16,.85),(.04,.73),(.23,.91),(.05,1.03)],
              s*.18-.03,s*.18+.03,SUN)
        shape([(-.11,.22),(.07,.43),(-.02,.54),(-.14,.39)],s*.17-.023,s*.17+.023,GOLD)


def pennon(f, width, length, color=CRIMSON):
    # Wind-folded cloth cut in a deep swallowtail. Origin at the top rail.
    w = width*.5
    f.box(0,.2,0,width+1.25,.32,.42,GOLD)
    seams = [-1.,-.87,-.74,0.,.74,.87,1.]
    def point(u,t,depth):
        return f.v(w*u+.078*length*t*t,-length*t*(1.-.19*(1.-abs(u))),
                   w*(.15*sin(3.*u+4.*t)+.23*t*t)+depth)
    for side in [-1,1]:
        row = [point(u,0.,side*.018) for u in seams]
        for i in range(1,6):
            nxt = [point(u,i*.2,side*.018) for u in seams]
            for j,c in enumerate([color,GOLD,color,color,GOLD,color]):
                quad = [row[j],nxt[j],nxt[j+1],row[j+1]]
                face(quad[::side],c)
            row=nxt
    f.prism([(0,-length*.24),(w*.45,-length*.43),(0,-length*.59),
             (-w*.45,-length*.43)],w*.15,w*.23,LIGHT)
    f.prism([(0,-length*.31),(w*.24,-length*.43),(0,-length*.51),
             (-w*.24,-length*.43)],w*.225,w*.27,CRIMSON)


def flame(f, r):
    # Molten core and offset tongues. Fire is emissive even in deep shade.
    for i in range(5):
        t = tau*i/5
        dx, dz = cos(t)*r*.42, sin(t)*r*.42
        a = [f.v(dx+r*.45*sin(j*tau/5),0,dz+r*.45*cos(j*tau/5)) for j in range(5)]
        b = [f.v(dx*.7+.26*r+r*.28*sin(j*tau/5),r*(.71+.12*i),dz*.68+r*.28*cos(j*tau/5))
             for j in range(5)]
        join(a,b,HONEY)
        top=f.v(dx*.35+r*(.13+.14*i),r*(1.34+.31*i),dz*.22)
        for j in range(5):
            face([b[j-1],b[j],top],SUN if i%2 else HONEY)


def fire_bowl(f,r):
    f.lathe(10,(0,.55*r),[(r*.15,r*.48,BRASS),(.21*r,.61*r,GOLD),
                          (.67*r,.97*r,ASH),(.75*r,1.07*r,GOLD),
                          (.83*r,1.07*r,EMBER),(.92*r,1.05*r,LIGHT),
                          (.96*r,.84*r,PITCH)])
    flame(f.offset(y=.93*r),r*.91)
    for i in range(7):
        g=f.offset(yaw=tau*i/7)
        g.box(0,.99*r,.91*r,.093*r,1.13*r,.094*r,SLATE)
        g.prism([(-.11*r,1.34*r),(.11*r,1.34*r),(0,1.8*r)],
                .84*r,.99*r,GOLD)


def archglass(f,w,h):
    # Warm light is recessed behind dark wood, including a keyhole at the crown.
    a=w/2
    f.prism([(-a,0),(a,0),(a,.70*h),(.72*a,.86*h),(0,h),
             (-.72*a,.86*h),(-a,.70*h)],-.14,.14,HONEY)
    f.box(0,-.12,.19,w+.48,.31,.46,CUT)
    f.box(0,.48*h,.24,.155,.94*h,.21,WALNUT)
    f.box(0,.51*h,.23,w,.14,.22,WALNUT)
    for s in [-1,1]:
        f.box(a*s,.36*h,.18,.31,.75*h,.34,ASH)
        f.beam((s*a,.74*h),(0,h+.17),.36,.17,.35,BRASS)
        f.beam((s*a,.15*h),(0,.49*h),.105,.32,.12,WALNUT)
        f.beam((s*a,.78*h),(0,.49*h),.105,.32,.12,WALNUT)


def gallery(f,w,h,bays,door=False):
    for s in [-1,1]:
        f.box(s*w*.5,h*.5,0,.68,h+.8,1.36,BRASS)
        f.box(s*w*.5,h*.5,.69,.22,h,.17,GOLD)
    for i in range(bays):
        x=-w/2+(i+.5)*w/bays
        if i:
            f.box(x-w/(2*bays),.49*h,.14,.54,.99*h,.84,OAK)
        if door and i==bays//2:
            half=w/bays*.37
            f.box(x,h*.379,.07,2*half,h*.758,.4,PITCH)
            for j in range(6):
                f.box(x+half*((j+.5)/3.-1),.355*h,.32,.292*half,h*.71,.26,
                      CEDAR if j%2 else OAK)
            for frac in [.12,.57]:
                f.box(x,h*frac,.53,1.86*half,.27,.16,SLATE)
            medallion(f.offset(x=x,y=.41*h),.41,.71,GOLD,6)
        else:
            archglass(f.offset(x=x,y=h*.18),min(w/bays*.63,h*.39),h*.63)
    f.box(0,.077*h,.18,w,.23,.42,CUT)
    f.box(0,.918*h,.18,w,.34,.61,BRASS)


def swept_roof(f,width,depth,rise,grass=False,dragons=0.):
    # Strakes curve from the carved spine to a broad concave overhang.
    # Different eave bands keep the timber thickness legible from below.
    length=depth*.5+1.33
    half=width*.5+1.62
    points=[(half*t,rise*((1.-t)**1.58-.02*t)) for t in [0,.16,.34,.52,.69,.84,1]]
    for s in [-1,1]:
        for i,((x,y),(xx,yy)) in enumerate(zip(points,points[1:])):
            a,b=(s*x,y),(s*xx,yy)
            top = .93 if grass else .51
            col = ([MOSS,TURF,MOSS,LIME,MOSS,DEEP] if grass
                   else [SLATE,EDGE,LAPIS,SLATE,LAPIS,EDGE])[i]
            f.prism([a,b,(b[0],b[1]+top),(a[0],a[1]+top)],-length,length,col,col)
            for face_sign in [-1,1]:
                z=face_sign*(length+.12)
                f.beam(a,b,.81,z,.57,BRASS)
                f.beam((a[0],a[1]+.33),(b[0],b[1]+.33),.22,z+.32*face_sign,.22,LIGHT)
            if grass:
                for j in range(5):
                    u=length*(-.81+.39*j)
                    f.prism([(a[0],a[1]+.8),(b[0],b[1]+.71),(b[0],b[1]+1.03),
                             (a[0],a[1]+1.05+.26*sin(i*4+j))],u-1.58,u+1.58,LIME if j%2 else TURF)
        f.box(s*half,-.22,0,.89,.85,2*length+.72,ASH)
        f.box(s*half,.07,0,.96,.18,2*length+.83,GOLD)
    f.box(0,rise+.2,0,1.24,.77,2*length+1.6,BRASS)
    f.box(0,rise+.59,0,.72,.32,2*length+2.22,GOLD)
    for side in [0,pi]:
        end=f.offset(yaw=side).offset(z=length,y=rise+.32)
        if dragons:
            wyrm(end.offset(yaw=-pi/2),dragons)
        for s in [-1,1]:
            end.prism([(s*(half-1.85),-rise+.31),(s*(half+.95),-rise+.98),
                       (s*(half+.5),-rise-.36),(s*(half-1.73),-rise-.63)],-.2,.27,GOLD)


def warehouse(f,width,depth,h,rise,grass=False,dragons=0.,bays=5):
    a,b=width/2,depth/2
    f.box(0,h*.5,0,width,h,depth,ASH,WALNUT)
    for y,c,size in [(.31,ASH,.74),(.81,CUT,.19),(h-.43,OAK,.91),(h-.11,GOLD,.23)]:
        f.box(0,y,0,width+.8,size,depth+.82,c)
    # Cross gables follow the roof over the full house width.
    shape=[(-a,-.76),(a,-.76)]
    shape += [(a*t, rise*(1.-abs(t)*a/(a+1.62))**1.58-.1)
              for t in [1.,.75,.5,.25,0.,-.25,-.5,-.75,-1.]]
    f.offset(y=h).prism(shape,-b,b,OAK,ASH)
    for side in [0,pi]:
        g=f.offset(yaw=side).offset(z=b+.06)
        gallery(g,width,h,3,True)
        g.box(0,h+rise*.19,0,.69,rise*.62,.73,BRASS)
        for s in [-1,1]:
            g.beam((s*a*.6,h),(0,h+rise*.48),.43,.28,.51,CUT)
            g.beam((s*a*.5,h),(0,h+rise*.32),.21,.61,.21,BRASS)
        axe_knot(g.offset(y=h+rise*.29,z=.62),min(width*.089,rise*.19))
        gallery(f.offset(yaw=side+pi*.5).offset(z=a+.04),depth,h,bays)
    swept_roof(f.offset(y=h),width,depth,rise,grass,dragons)

def dock(f,w,d,nx,nz):
    # Planked deck with king posts driven below sea level.
    sx=(w-3.)/(nx-1)
    sz=(d-3.)/(nz-1)
    f.box(0,5.93,0,w,1.5,d,WALNUT)
    planks=int(d//1.84)
    for k in range(planks):
        f.box(0,6.8,-d*.5+d*(k+.5)/planks,w,.4,d/planks-.029,
              [CEDAR,CEDAR,OAK,CUT,OAK][k%5])
    for i in range(nx):
        x=sx*(i-(nx-1)*.5)
        f.box(x,4.7,0,2.17,.91,d,ASH)
        for j in range(nz):
            z=sz*(j-(nz-1)*.5)
            f.lathe(6,(-5.,1.34),[(2.12,1.24,[WALNUT,ASH]),
                                   (4.55,1.34,OAK),(5.5,1.86,BRASS)],x,z)
            if i in [0,nx-1]:
                if j<nz-1:
                    outer=f.offset(x=x,yaw=pi/2 if i else -pi/2).offset(z=1.)
                    a,b=([z,z+sz] if i==0 else [-z-sz,-z])
                    outer.beam((a,.56),(b,4.39),.72,0,.73,CEDAR)
                    outer.beam((b,.56),(a,4.39),.66,.4,.72,OAK)
            if j in [0,nz-1] and i<nx-1:
                f.beam((x,.66),(x+sx,4.89),.81,z,.72,CEDAR)
                f.beam((x+sx,.66),(x,4.89),.81,z+.7,.72,OAK)
    for side in [0,pi]:
        front=f.offset(yaw=side).offset(z=d*.5)
        front.box(0,5.68,.06,w,.42,.41,BRASS)
        front.box(0,6.38,.09,w,.16,.38,GOLD)
        for i in range(nx):
            post=front.offset(x=sx*(i-(nx-1)*.5),z=-.78,y=6.95)
            post.lathe(7,(0,.68),[(1.78,.63,WALNUT),(1.95,.82,GOLD),
                         (2.33,.82,OAK),(2.46,.65,CUT)])
        for i in range(nx-1):
            front.box((i-(nx-2)*.5)*sx,8.42,-.78,sx,.34,.29,CEDAR)


def cargo(f,r):
    f.box(0,r/2,0,r,r,r,CEDAR,OAK)
    for y in [.052*r,.948*r]:
        f.box(0,y,0,r*1.09,r*.119,r*1.1,CUT)
    for s in [0,pi*.5,pi,pi*1.5]:
        g=f.offset(yaw=s)
        g.beam((-.45*r,.09*r),(.45*r,.91*r),.1*r,.515*r,.095*r,ASH)


def cask(f,r):
    f.lathe(9,(0,r*.84),[(.31*r,r*.95,OAK),(.44*r,r*.99,PITCH),
                        (1.22*r,r*1.02,[OAK,ASH,CEDAR]),(1.72*r,r*.97,[OAK,ASH,CEDAR]),
                        (1.89*r,r*.93,PITCH),(2.11*r,r*.84,CEDAR)])


def hoist(f):
    # Counterweighted mast and a hanging slung chest. Keep all hardware over water.
    f.lathe(8,(-.16,4.72),[(1.3,4.62,STONE),(2.,3.84,BRASS),(2.5,3.64,GOLD),
                           (3.,3.31,ASH),(4.,2.,OAK),(23.4,1.38,CEDAR),
                           (24.,1.62,WALNUT),(25.,1.14,GOLD)])
    f.beam((-6.,10.),(19.,24.5),1.57,0,2.36,ASH)
    f.beam((0,4.3),(11.2,19.6),1.37,0,1.86,BRASS)
    f.beam((-6,10.),(0,24.1),.17,0,.22,STRAW)
    f.beam((0,24.1),(18.2,24.),.17,0,.22,STRAW)
    f.box(-6.1,8.7,0,3.8,4.4,3.16,SHALE)
    for k in [-1,1]:
        wheel=f.offset(x=18.1,y=23.86,z=k*1.42)
        medallion(wheel,1.33,.28,GOLD)
        medallion(wheel,.62,.55,SLATE)
    for x in [17.92,18.27]:
        f.box(x,17.1,0,.11,13.4,.12,STRAW)
    cargo(f.offset(x=18.14,y=3.18),4.94)
    for s in [-1,1]:
        f.beam((18.14,10.6),(18.14+s*2.26,8.07),.17,0,.17,STRAW)


def booth(f):
    f.box(0,1.34,0,10.63,2.69,4.17,ASH)
    for x in [-5,5]:
        f.box(x,3.31,-1.76,.38,6.72,.42,OAK)
        f.box(x,2.77,2.37,.38,5.54,.42,BRASS)
    for i in range(7):
        c=IVORY if i%2 else EMBER
        g=f.offset(x=(i-3)*1.63,yaw=pi/2)
        g.beam((-2.9,5.5),(2.75,7.),.25,0,1.61,c)
        g.box(-2.85,5.2,0,.29,.75,1.62,c)
        f.box((i-3)*1.42,2.76,1.,1.2,.48,.56,GOLD if i%2 else STRAW)


def gate_post(f):
    # Stave gallery supported by an inward-facing carved timber pier.
    f.box(0,40,0,8.,66.,12.,WALNUT,ASH)
    for y,w,h,c in [(8,11,2.6,STONE),(10.,10.,1.4,GOLD),(29.,8.7,.75,BRASS),
                    (47.,8.71,.79,GOLD),(63.,9.27,.75,BRASS),(69.,10.2,3.,CEDAR),
                    (72.,11.,2.23,GOLD),(74.1,12.,3.,WALNUT)]:
        f.box(0,y,0,w,h,w+3.55,c)
    for k in [0,pi*.5,pi,pi*1.5]:
        g=f.offset(yaw=k).offset(z=6.04 if k in (0,pi) else 4.04)
        for s in [-1,1]:
            g.box(s*3.44,38.9,.16,.48,60.21,.54,BRASS)
            g.box(s*3.44,38.9,.42,.16,60.23,.17,LIGHT)
        for i in range(5):
            y=i*10.9+16.3
            for side in [-1,1]:
                g.beam((0,y-3.94),(side*2.36,y),.59,.14,.39,GOLD)
                g.beam((0,y+3.94),(side*2.36,y),.59,.14,.39,GOLD)
            g.prism([(-.91,y),(0,y-2.07),(.91,y),(0,y+2.07)],.04,.31,HONEY)
    for k in [0,pi]:
        g=f.offset(yaw=k).offset(y=45.4,z=7.)
        pennon(g,5.64,17.7)
        g.box(0,1.32,1.,6.,1.48,3.4,BRASS)
        fire_bowl(g.offset(y=2.,z=2.),2.82)


def bridge(f):
    # The masonry impost and arch curve meet above the free flight box.
    # Mantle at y=89, the uppermost roof spar at y=114.
    profile=[(-47.,75.9),(-40.,76.6),(-32.,80.1),(-24.,82.4),
             (-12.,84.3),(0.,84.9),(12.,84.3),(24.,82.4),(32.,80.1),
             (40.,76.6),(47.,75.9)]
    for a,b in zip(profile,profile[1:]):
        f.prism([a,b,(b[0],87.),(a[0],87.)],-8.,8.,WALNUT,ASH)
        for side in [-1,1]:
            f.beam(a,b,1.22,side*8.11,.62,BRASS)
            f.beam(a,b,.26,side*8.46,.15,LIGHT)
    for y,h,d,c in [(87.26,1.19,17.9,OAK),(87.95,.42,18.24,GOLD),
                    (88.32,.36,18.61,CUT)]:
        f.box(0,y,0,101.,h,d,c)
    f.box(0,92.9,0,91.7,9.09,12.88,ASH)
    for wing in [0,pi]:
        g=f.offset(yaw=wing).offset(z=6.48,y=88.55)
        gallery(g,91.7,8.82,15)
        for i in range(15):
            x=(i-7)*6.1
            g.box(x,1.27,2.59,6.1,.41,.45,GOLD)
            g.box(x-3.05,1.16,2.61,.46,2.47,.51,OAK)
            for s in [-1,1]:
                g.beam((x-3.05,.0 if s==1 else 1.26),(x+3.05,1.26 if s==1 else 0),
                       .19,2.52,.23,CEDAR)
        for x in [-34.,-21.,21.,34.]:
            pennon(g.offset(x=x,y=-.5,z=3.1),4.66,9.43)
        axe_knot(g.offset(y=-1.64,z=3.33),5.06)
        for s in [-1,1]:
            for i in range(4):
                x=(7.2+i*6.23)*s
                g.beam((x,-1.22),(x+2.97*s,-4.04),.38,2.18,.41,BRASS)
                g.beam((x+2.97*s,-4.04),(x+6.23*s,-1.22),.38,2.18,.41,LIGHT)
    swept_roof(f.offset(y=97.43,yaw=pi/2),13.16,94.,6.12,False,2.51)
    f.prism([(-8.,94.),(8.,94.),(8.,101.6),(0.,109.6),(-8.,101.6)],-9.,9.,ASH)
    swept_roof(f.offset(y=100.51),16.4,18.96,9.55,False,3.24)
    for k in [0,pi]:
        end=f.offset(yaw=k).offset(z=9.09,y=102.6)
        axe_knot(end,3.72)
        for s in [-1,1]:
            end.box(s*6.7,-5.93,.09,.77,8.82,.65,BRASS)
    for side in [-1,1]:
        gate_post(f.offset(x=side*47.))
        # Outriggers and suspension fans on the landward side of each pier.
        for z in [-6.,6.]:
            f.beam((47*side,71.),(61*side,88.),2.22,z,2.36,BRASS)
            f.beam((47*side,56.),(60*side,72.),1.76,z,1.91,OAK)
            f.box(side*60.,47.,z,2.,80.,2.,WALNUT)
        f.box(55.1*side,87.,0,13.92,2.44,17.,OAK)
        f.box(55.1*side,88.24,0,13.96,.35,17.2,GOLD)
        g=f.offset(x=56.*side,y=88.43)
        g.box(0,3.,0,8.,6.,8.,CRIMSON)
        swept_roof(g.offset(y=6.),8.,8.,6.44,False,1.74)
        for k in [0,pi]:
            archglass(g.offset(yaw=k).offset(y=.72,z=4.04),2.18,4.55)

def wharf(f):
    for side in [-1,1]:
        pier=f.offset(x=76*side)
        dock(pier,66.,128.,4,8)
        # Longitudinal mooring rail. Brass studs mark the bounds of the channel.
        for j in range(-4,5):
            g=f.offset(x=45*side,z=14.6*j,y=7.)
            if j==0:
                continue
            g.lathe(8,(0,.98),[(1.95,.84,CEDAR),(2.25,1.1,BRASS),
                                  (2.6,1.1,GOLD),(2.7,.94,WALNUT)])
            if j in [-4,-2,2,4]:
                fire_bowl(g.offset(y=2.7),1.61 if abs(j)==2 else 2.12)
            if abs(j)>1:
                g.box(0,1.,-7.3 if j>0 else 7.3,.34,.34,14.6,BRASS)
        g=f.offset(x=80*side,y=7.)
        for x,z in [(-8.,-54.),(-5.,-56.),(0.,-53.),(8.,53.),(8.,50.),(13.,52.)]:
            cask(g.offset(x=x*side,z=z),1.35)
        for x,z,r in [(17.,-54.,4.1),(12.,-49.,4.6),(13.,-54.,3.2),(7.,-54.,3.88),
                      (15.,43.,5.2),(10.,42.,4.33),(15.,44.,3.1)]:
            cargo(g.offset(x=x*side,z=z,y=5.22 if r==3.1 else 0.),r)
        for z in [-34.,28.]:
            k=f.offset(x=51.*side,y=7.,z=z)
            k.box(0,9.43,0,.77,18.86,.77,WALNUT)
            k.lathe(7,(18.48,.88),[(19.13,.83,GOLD),(20.41,.08,LIGHT)])
            pennon(k.offset(y=17.62,z=.6),5.,12.6)
    bridge(f)
    # The south store is a broad longhouse with an open loading court.
    main=f.offset(x=-82.,y=7.,z=-9.,yaw=pi/2)
    warehouse(main,44.,34.,18.77,15.6,False,4.24,5)
    warehouse(main.offset(x=5.62,y=23.13,z=-1.2),18.,21.66,8.4,10.78,False,2.95,3)
    hoist(f.offset(x=-82.,y=7.,z=38.))
    for i in [-1,1]:
        booth(f.offset(x=-59.,y=7.,z=-31.+i*7.,yaw=pi/2))
    # The pilot passes a stave tower with a smaller cross-gabled tavern.
    higher=f.offset(x=82.,y=7.,z=-16.)
    warehouse(higher,32.,37.,26.52,17.3,False,4.73,5)
    warehouse(higher.offset(y=33.,yaw=pi/2),21.,21.,13.4,13.3,False,3.91,3)
    bridgehead=higher.offset(y=50.1)
    bridgehead.box(0,4.44,0,12.,8.9,13.,OAK)
    for k in [0,pi/2,pi,pi*1.5]:
        gallery(bridgehead.offset(yaw=k).offset(z=6.55 if k in [0,pi] else 6.03),12.,8.7,3)
    swept_roof(bridgehead.offset(y=8.9),12.12,13.04,8.46,False,2.35)
    warehouse(f.offset(x=84.,y=7.,z=26.,yaw=-pi/2),21.,30.,10.,9.2,True,1.86,3)
    for k in [-1,1]:
        booth(f.offset(x=58.,y=7.,z=31.+k*7.,yaw=-pi/2))


def beacon(f):
    # An eight-sided brazier crowned by a cage of dragon-head ironwork.
    f.lathe(12,(-4.,10.5),[(2.6,10.74,[SHALE,STONE,SHALE]),(3.2,11.12,STONE),
                 (4.4,11.12,SLATE),(4.86,10.89,GOLD),(6.2,9.3,ASH),
                 (8.44,8.3,BRASS),(10.3,7.16,STONE),(10.9,7.61,GOLD),
                 (12.8,7.58,OAK),(13.2,6.38,BRASS),(37.1,4.23,[WALNUT,ASH]),
                 (38.1,5.1,GOLD),(44.2,5.3,CEDAR),(48.67,8.81,ASH),
                 (49.44,9.38,GOLD),(50.88,9.23,WALNUT),(51.21,8.61,LIGHT),
                 (51.55,6.46,STONE),(59.61,6.18,HONEY),(60.93,7.62,ASH),
                 (61.43,8.06,GOLD),(62.07,7.87,CEDAR)])
    for i in range(8):
        g=f.offset(yaw=i*pi/4)
        g.offset(yaw=-pi/2).beam((6.8,11.),(4.63,38.),.84,0,.84,CEDAR)
        h=g.offset(z=5.8)
        h.beam((0,20.02),(-1.87,25.56),.43,-.14,.42,GOLD)
        h.beam((-1.87,25.56),(0,31.1),.43,-.14,.43,LIGHT)
        h.beam((0,31.1),(1.87,25.56),.43,-.14,.42,GOLD)
        h.beam((1.87,25.56),(0,20.02),.43,-.14,.42,LIGHT)
        g.box(0,55.44,6.12,.82,9.0,.84,ASH)
        g.beam((0,57.22),(2.6,60.16),.53,6.06,.41,GOLD)
        g.beam((0,57.22),(-2.6,60.16),.53,6.06,.41,GOLD)
        g.box(0,52.6,8.66,.36,3.18,.56,BRASS)
        g.box(0,54.,8.18,6.99,.41,.45,GOLD)
        if i%2==0:
            wyrm(g.offset(z=8.22,y=62.,yaw=-pi/2),2.76)
            pennon(g.offset(y=47.8,z=8.79),4.83,14.67)
    fire_bowl(f.offset(y=62.04),5.48)


def fishery(f):
    dock(f,50.,31.6,5,4)
    g=f.offset(x=-6.4,y=7.,z=-2.8,yaw=pi/2)
    warehouse(g,16.92,28.,11.26,9.57,False,2.83,4)
    for i in range(4):
        cask(f.offset(x=19.6,y=7.,z=-9.+i*3.76),1.29)
    cabin=f.offset(x=11.6,y=7.,z=-2.8)
    booth(cabin.offset(z=9.))
    cabin.box(0,5.2,-5.,.61,10.4,.75,BRASS)
    cabin.box(0,5.2,6.,.61,10.4,.75,BRASS)
    work=cabin.offset(yaw=pi/2)
    work.box(0,10.,0,14.,.62,.84,OAK)
    for j in range(7):
        x=(j-3)*1.48
        work.box(x,8.18,0,.108,3.94,.11,STRAW)
        work.prism([(x,8.2),(x-.6,6.59),(x,4.98),(x+.62,6.59)],-.18,.16,IVORY)
        work.prism([(x,5.2),(x+.48,4.43),(x-.48,4.43)],-.16,.17,SHALE)
    for k in range(2):
        cargo(f.offset(x=-14.+k*4.6,y=7.,z=10.),3.44)


def lodge(f):
    # Turf walls step down into a stone footing to allow hillside placement.
    f.box(0,-1.08,0,28.3,3.21,19.2,STONE)
    warehouse(f.offset(y=.44),28.,18.2,9.76,9.53,True,2.32,5)
    porch=f.offset(z=10.1,y=.42)
    for s in [-1,1]:
        porch.box(s*3.8,3.3,2.,.69,6.6,.82,OAK)
        porch.box(s*3.8,5.74,2.,.89,.34,.94,GOLD)
        porch.beam((s*3.71,4.62),(s*2.4,6.81),.41,2.21,.54,CUT)
    swept_roof(porch.offset(y=6.33),6.99,4.,3.04,False,1.36)
    for i in range(3):
        f.box(0,.1+i*.14,13.44-i*.64,8.64+i*.15,.19,.74,OAK)
    for y,w,c in [(13.56,2.76,SHALE),(16.94,3.13,STONE),(17.63,3.32,BRASS)]:
        f.box(-8.8,y,-4.,w,8.1 if y<14 else .67,2.7,c)


def audit(path):
    # Read indexed triangle positions, not just source coordinates or metadata.
    data = path.read_bytes()
    magic, version, size, n, kind = struct.unpack_from('<4sIII4s',data)
    assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
    meta = json.loads(data[20:20+n])
    assert len(meta["nodes"])==1 and not ({"matrix","translation","rotation","scale"} & set(meta["nodes"][0]))
    def values(a):
        arg=meta["accessors"][a]
        v=meta["bufferViews"][arg["bufferView"]]
        fmt='<'+{'VEC3':'3','SCALAR':''}[arg['type']]+{5126:'f',5123:'H',5125:'I',5121:'B'}[arg['componentType']]
        offset=28+n+v.get('byteOffset',0)+arg.get('byteOffset',0)
        step=v.get('byteStride',struct.calcsize(fmt))
        return [struct.unpack_from(fmt,data,offset+i*step) for i in range(arg['count'])]
    triangles=0
    all_pts=[]
    minimum=1000.
    parts=meta['meshes'][0]['primitives']
    for part in parts:
        attrs=part['attributes']
        assert 'COLOR_0' in attrs and 'NORMAL' in attrs
        pts=values(attrs['POSITION'])
        idx=values(part['indices'])
        all_pts.extend(pts)
        assert len(idx)%3==0
        triangles+=len(idx)//3
        if path.stem=='wharf':
            for i in range(0,len(idx),3):
                abc=[pts[idx[j][0]] for j in range(i,i+3)]
                left,right=min(p[0] for p in abc),max(p[0] for p in abc)
                if left<=39. and right>=-39.:
                    minimum=min(minimum,min(p[1] for p in abc))
            assert minimum>75.,minimum
    xyz = list(zip(*all_pts))
    lo=[round(min(a),3) for a in xyz]
    hi=[round(max(a),3) for a in xyz]
    result=dict(name=path.stem, triangles=triangles, draws=len(parts), min=lo,max=hi,
                radius=round(max(hypot(x,z) for x,y,z in all_pts),3), bytes=size)
    if path.stem=='wharf':
        result['clearance_over_abs_x39']=round(minimum,3)
        assert max(abs(lo[0]),hi[0])<=111. and max(abs(lo[2]),hi[2])<=65. and hi[1]<=116.
    if path.stem=='beacon': assert result['radius']<=12 and 79.<hi[1]<82.
    assert lo[1]<0.1 and len(parts)==2
    print("AUDIT",result,flush=True)
    return result


def build(builder,mats):
    geom.points.clear()
    geom.faces.clear()
    geom.colors.clear()
    builder(Frame())
    name=builder.__name__
    mesh=bpy.data.meshes.new("North Sea "+name)
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    obj=bpy.data.objects.new("Shieldport "+name.title(),mesh)
    bpy.context.collection.objects.link(obj)
    for mat in mats:
        mesh.materials.append(mat)
    palette=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(mesh.polygons,geom.colors):
        if c in [SUN,HONEY]:
            poly.material_index=1
        scale=.965+.035*sin(poly.index*.876)
        rgba=(*[v/255.*scale for v in bytes.fromhex(c)],1.)
        for index in poly.loop_indices:
            palette.data[index].color_srgb=rgba
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=ART/(name+".glb")
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                     use_selection=True, export_cameras=False,
                                     export_lights=False)=={"FINISHED"}
    return audit(path)


if __name__=="__main__":
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=[geom.paint("Pitch, woven wool and inlaid brass"),
          geom.paint("Hearth and amber lanterns",(1.,.389,.041))]
    report=[build(fn,mats) for fn in (wharf,beacon,fishery,lodge)]
    total=sum(row['triangles'] for row in report)
    print("TOTAL",total,flush=True)
    assert total<150000
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"fjord_wharf.blend"))
