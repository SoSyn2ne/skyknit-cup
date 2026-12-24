"""Carp and Crane tea house, paper atelier and the tiled lanes behind the canal.

All three fronts face local +Z. Floor level is Y=0, sandstone piles reach -10.
Export in the private stage via world_tour_blender.ps1 -Model lantern_shops.
"""
import json
from math import pi, tau, sin, cos
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend
from meadow_bakery import Mason
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/lantern'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/lantern_shops'
WOOD, GLAZE, PAPER, EMBER, FLAME = range(5)
NIGHT, INDIGO, TILE, AQUA, JADE = '142145','223660','265574','68c9cc','147778'
OCHRE, BRASS, LEMON, WHITE, CELADON = 'b96b2a','eda535','ffdb62','fff3cf','92e6cb'
RED, WINE, ROSE, MAGENTA, CORAL = 'ba3032','681a38','ffc7dd','c83670','f67863'
CEDAR, WALNUT, PLANK, STAIN, GOLD = '924336','512a2c','ae6543','392335','ffbd52'
TEAL, HONEY, BARK = '1a5b60','d49551','311e36'
ASHLAR = ('7f7890','aca0a3','676782','888398','b6adac','8a797f')
SIDES=(-1,1)


def cellars(g,w,d,steps):
    """An inset landing and split retaining wall leave the stair foot in water."""
    lip=d/2
    g.block(0,-5,-2.23,w,10.,d-4.46,'58536a','sandstone quay')
    g.block(0,-.25,-2.13,w+.25,.54,d-4.11,ASHLAR[4],'quay coping')
    for lo,hi in ((-w/2,steps-4.46),(steps+4.46,w/2)):
        length=hi-lo
        g.block((lo+hi)*.5,-5.,lip-2.3,length,10.,4.56,'685569','rubble core')
        for j in range(4):
            n=round(length/3.53)+j%2
            for i in range(n):
                x=lo+length*(i+.5)/n
                g.block(x,-1.54-1.77*j,lip-.11,length/n-.069,1.71,.6,
                        ASHLAR[(i+5*j)%6],'dressed stone')
        g.block((lo+hi)*.5,-.22,lip-2.2,length+.081,.73,5.04,ASHLAR[4],'step rail')
    for i in range(7):
        g.block(steps,-.37-i*.62,lip-4.16+i*.683,8.87,.79,.79,ASHLAR[1+i%3],'water stair')
    for s in SIDES:
        for i in range(5):
            g.block(s*w*.5,-.95-i*1.69,-.21,.39,1.57,d-1.12,
                    ASHLAR[(i+1)%5],'side course')
        for x in (steps+s*5.31,s*(w*.5-.87)):
            g.block(x,-2.02,lip-.74,1.68,4.72,1.57,ASHLAR[3],'bollard')
            g.block(x,.54,lip-.74,1.97,.49,1.85,ASHLAR[4],'bollard cap')


def roof(g,width,depth,rise,ridge,tier=1,tint=TILE):
    """Flared paljak roof with a hollowed slope and swooping gable ridges.

    t runs from the ridge down to the eaves. u runs along each face. At u=±1
    both adjacent faces share a hip with the same curvature and corner lift.
    """
    a,b=width/2,depth/2
    lift=min(rise*.31,width*.065)
    light=tier==0
    nx,nz,ns = ((6,3,3) if light else ((16,8,7) if tier==1 else (11,6,5)))

    def point(face,u,t):
        x=a*(ridge+(1.-ridge)*(.84*t+.16*t*t))
        z=b*t
        h=rise*max(0.,1.-t)**1.74
        corner=lift*(.28*(1.-t)+t)
        if face%2==0:
            return V((u*x if face==0 else -u*x, h+corner*u**4, z if face==0 else -z))
        return V((x if face==1 else -x, h+corner*((1.-t)+t*u**4), -u*z if face==1 else u*z))

    def rim(t):
        return [point(face,2*i/n-1,t) for face,n in enumerate((nx,nz,nx,nz)) for i in range(n)]

    eave=rim(1.)
    g.piece([[p-Y*.73 for p in eave]]+
            [rim(1.-.991*j/ns) for j in range(ns+1)],
            lambda j,i,p: WALNUT if not j else tone(tint,.7+.34*(j/ns)),WOOD,'swept roof')
    for face in range(4):
        slope=[point(face,1.,.002+.998*i/ns) for i in range(ns+1)]
        g.tube(slope,.49 if not light else .61,AQUA if tier==1 else TILE,
               GLAZE,5 if not light else 4,'hip seam')
        if light:
            continue
        n=nx if face%2==0 else nz
        cords=[point(face,2*i/n-1,1.) for i in range(n+1)]
        g.tube([p-Y*.59 for p in cords],.24,BRASS,GLAZE,5,'gilded fascia')
        g.tube([p-Y*.83 for p in cords],.16,JADE,GLAZE,4,'painted fascia')
        # Raised tile rows run downhill. The side roof narrows to a single
        # seam, so its ribs end early and are capped against each other.
        count=round((width if face%2==0 else depth)/(1.67 if tier==1 else 2.21))
        for i in range(count):
            u=2*(i+.5)/count-1
            start=.057 if face%2==0 else .35
            profile=[point(face,u,start+(1.-start)*j/ns)+Y*.06 for j in range(ns+1)]
            color=(tint,INDIGO,'345972','27657e','38778a')[i%5]
            g.tube(profile,[.21+.16*j/ns for j in range(ns+1)],color,GLAZE,5,'glazed ridge tile')
            if tier==1:
                cap=(profile[-1]-profile[-2]).normalized()
                g.disk(profile[-1],cap,.38,.38,.14,'59909b',GLAZE,'round end tile',5)
    crest=[point(0,2*i/nx-1,.002)+Y*.15 for i in range(nx+1)]
    g.tube(crest,.71 if not light else .68,tint,GLAZE,5 if light else 7,'central spine')
    if light:
        return
    g.tube([p+Y*.62 for p in crest],.17,AQUA,GLAZE,5,'crest glazing')
    for s in SIDES:
        tip=crest[0 if s<0 else -1]
        g.tube([tip-X*s*.93,tip+Y*.48,tip+V((s*.77,1.45,0)),tip+V((s*.68,2.31,0))],
               [.66,.81,.57,.12],tint,GLAZE,7,'raised finial')
        g.disk(tip+Y*.78+Z*.51,Z,.41,.41,.27,BRASS,GLAZE,'ridge tile rose',7)


def transom(g,x,y,z,w,height,tall=False,plain=False):
    """Oiled paper lattice, scaled in plane so the frame keeps its thickness."""
    with g.at(x,y,z):
        g.block(0,0,0,w+.13,height+.2,.4,STAIN,'window reveal')
        g.block(0,0,.19,w-.44,height-.51,.17,GOLD,'lit window',PAPER)
        for s in SIDES:
            g.block(0,s*(height*.5-.06),.35,w+.37,.32,.35,PLANK,'sill')
            g.block(s*(w*.5-.09),0,.27,.31,height,.4,CEDAR,'frame')
        divs=4 if plain else (6 if tall else 5)
        for j in range(1,divs):
            g.block((j/divs-.5)*w,0,.38,.17 if j*2!=divs else .31,height-.31,
                    .2,WALNUT,'paper lattice')
        for j in range(1,3 if plain else 5):
            g.block(0,(j/(3 if plain else 5)-.5)*height,.39,w-.26,.14,.16,
                    WALNUT,'window bars')
        if tall:
            for s in SIDES:
                for t in SIDES:
                    g.brace(s*w*.31,0,0,t*height*.36,.49,.19,.15,CEDAR)
            g.disk((0,0,.57),Z,.55,.55,.28,BRASS,GLAZE,'ring pull',8)


def gallery(g,n,w,height=2.91,simple=False):
    """Partitioned balustrade with a continuous raised handrail."""
    for y,key in ((.54,CEDAR),(height-.46,RED),(height,PLANK)):
        g.block(0,y,0,w+.21,.34,.49,key,'veranda rail')
    for i in range(n+1):
        x=(i/n-.5)*w
        g.block(x,height*.5+.1,0,.49,height+.68,.54,WALNUT,'veranda post')
        if not simple:
            g.block(x,height+.49,0,.62,.38,.59,BRASS,'rail cap',GLAZE)
        if i==n:
            break
        b=w/n
        for j in range(1,4):
            g.block(x+b*j*.25,height*.5,0,.23,height-.93,.22,JADE,'baluster')
        if not simple:
            g.block(x+b*.5,height*.48,0,b-.46,.17,.25,TEAL,'baluster')


def post(g,x,z,lo,hi,r=.66):
    for h,k,h2,shade in ((lo,1.49,.77,ASHLAR[3]),(lo+.75,1.23,.44,ASHLAR[1]),
                         (lo+1.17,1.05,hi-lo-1.63,CEDAR),(hi-.83,1.11,.56,JADE)):
        g.roll(x,h,z,r*k,h2,shade,'lacquered timber',WOOD,8)
    for h,sz,col in ((.47,3.69,TEAL),(.11,2.91,RED),(-.31,2.22,INDIGO)):
        g.block(x,hi+h,z,sz*r,.45,sz*r,col,'painted bracket')
    for s in SIDES:
        g.brace(x+s*.37,hi-1.89,x+s*1.71,hi+.31,z,.47,.72,HONEY)
        g.block(x+s*1.21,hi-.33,z,.72,.46,1.48,JADE,'cloud bracket')
        g.disk((x+s*1.21,hi-.34,z+.76),Z,.19,.17,.08,BRASS,GLAZE,'dendritic fleuron',5)


def lamp(g,x,y,z,k,kind='rose',minimal=False):
    with g.at(x,y,z,0.,k):
        flat=kind=='square'
        deep=kind=='rose'
        color=CORAL if deep else GOLD
        n=4 if flat else (8 if minimal else 12)
        if flat:
            r=1.92
            g.tiers([(0,-1.85,0,r,r),(0,1.85,0,r,r)],4,color,PAPER,'square silk lamp',pi/4)
            for a in [pi/4+i*pi/2 for i in range(4)]:
                g.roll(r*cos(a),-1.92,r*sin(a),.085,3.84,BARK,'silk frame',WOOD,4)
        else:
            r=1.36
            g.tiers([(0,h,0,d,d) for h,d in
                     ((-2.06,.84),(-1.49,1.46),(-.35,1.73),(.95,1.6),(1.78,1.04),(1.98,.83))],
                    n,[WINE if deep else OCHRE,color,color,ROSE if deep else WHITE,color,BRASS],
                    EMBER if deep else PAPER,'ribbed silk',smooth=True)
        for s in SIDES:
            h=1.78 if flat else 1.94
            g.tiers([(0,s*h,0,r*.99,r*.99),(0,s*(h+.29),0,r*1.06,r*1.06)],n,
                    WALNUT,detail='lamp cap',phase=pi/4 if flat else 0.)
        if minimal:
            return
        if not flat:
            for j in range(6):
                a=tau*j/6
                g.tube([(d*cos(a),h,d*sin(a)) for h,d in
                        ((-1.93,.99),(-1.49,1.51),(-.35,1.75),(.95,1.62),(1.95,.91))],
                       .056,WINE if deep else OCHRE,WOOD,4,'lantern ribs')
        g.roll(0,-2.83,0,.25,.77,GOLD,'lamp weight',GLAZE,6)
        g.tiers([(0,-2.71,0,.13,.13),(0,-3.52,0,.35,.35),(.21,-4.69,.12,.46,.38)],6,
                [ROSE,RED,WINE],detail='tassel')


def koi(g):
    """A lit silk carp. Facing left keeps the mouth visible on canal approach."""
    # Each station gives the bent backbone, belly depth and illuminated width.
    stations=[(-9.44,.69,.66,.58),(-8.87,.94,1.21,.74),(-8.08,1.21,1.96,1.16),
              (-6.75,1.16,2.43,1.36),(-5.18,.78,2.98,1.61),(-3.51,.31,3.17,1.68),
              (-1.47,.02,3.15,1.66),(.14,-.19,2.91,1.51),(1.88,-.48,2.48,1.41),
              (3.76,-.83,1.8,1.2),(5.28,-1.19,1.11,.87),(6.59,-1.18,.74,.61)]
    def oval(x,y,h,d):
        return [V((x,y+h*cos(a),d*sin(a))) for a in (tau*i/16 for i in range(16))]
    g.piece([oval(*s) for s in stations],
            lambda j,i,p: WHITE if j<4 or abs(8-i)<3 else (CORAL if j%3 else GOLD),
            PAPER,'stuffed silk carp',smooth=True)
    for j in (0,4,10):
        x,y,r,d=stations[j]
        outline=oval(x,y,r+.07,d+.07)
        g.tube(outline+[outline[0]],.11,WINE if j!=10 else OCHRE,WOOD,5,'bamboo ribs')
    # Reversed crescent scales follow the taper of the tail.
    for i in range(4,10):
        x,y,r,d=stations[i]
        for j in range(-1,2):
            k=j*.51
            cx=x+.07+(i%2)*.37
            cy=y+k*r
            cz=d*(1.-.38*k*k)+.06
            g.disk((cx,cy,cz),(0,k,.94),1.04,.31*r,.13,RED if (i+j)%3 else CORAL,
                   EMBER,'silk overlap',7)
            g.tube([(cx+.74*cos(a),cy+r*.27*sin(a),cz+.14-k*.42*sin(a))
                    for a in (-1.38,-.66,0,.66,1.38)],.088,WHITE,FLAME,4,'scale rim')
    for s in SIDES:
        for r,d,tint,mat in ((.97,1.35,WINE,WOOD),(.8,1.51,LEMON,FLAME),(.6,1.65,NIGHT,WOOD)):
            g.disk((-7.13,1.84,d*s),s*Z,r,r,.21,tint,mat,'painted eye',10)
        g.disk((-7.35,2.09,1.81*s),s*Z,.19,.19,.14,WHITE,FLAME,'eye glint',6)
        g.tube([(-9.47,.63,.59*s),(-8.34,.54,1.09*s),(-7.82,.67,1.27*s)],
               .095,WINE,WOOD,4,'smile')
        g.tube([(-8.15,.18,1.14*s),(-9.28,-.16,1.05*s),(-10.38,-.93,.82*s),
                (-10.03,-1.47,.72*s)],[.15,.12,.08,.027],GOLD,PAPER,5,'barbel')
    # Silk ribs stretch from the base of the fan to the loose, forked tips.
    for s in SIDES:
        rings=[]
        for j in range(10):
            t=j/9
            root=V((5.64,-1.14+s*t*.79,0))
            end=V((9.42+1.63*t+.33*sin(t*13),-1.1+s*(.19+3.61*t),.72*sin(t*8.1)))
            mid=root.lerp(end,.48)+V((0,-.46*s,.35))
            rings.append([root,mid,end,end-Z*.17,mid-Z*.17,root-Z*.17])
            if j%2==0:
                g.tube([root+Z*.06,mid+Z*.06,end+Z*.06],.11,RED,EMBER,4,'tail ray')
        g.piece(rings,lambda j,i,p: WHITE if j%3 else ROSE,PAPER,'split tail',smooth=True)
    for x,y,s in ((-4.,3.29,1),(-3.98,-2.09,-1),(1.8,-2.4,-1)):
        g.relief([(x,y-s*.77),(x+1.65,y+s*1.45),(x+2.89,y+s*1.73),
                  (x+5.19,y+s*.83),(x+3.91,y-s*.46)],.18,.51,RED,'dorsal fin',EMBER)
        for i in range(4):
            g.brace(x+i*.65,y-.2*s,x+1.7+i*.83,y+(1.42-i*.16)*s,.54,.13,.11,GOLD)
    g.relief([(-4.84,-.36),(-3.21,-.79),(-1.6,-2.59),(-1.16,-4.18),
              (-4.65,-3.08),(-5.87,-1.61)],1.57,1.72,CORAL,'pectoral fin',PAPER)


def flower(g,x,y,z,k,light=False):
    # Five petals folded around a point. Each bloom faces the canal.
    for j in range(5):
        a=j*tau/5
        base=V((x,y,z))
        along=V((sin(a),cos(a),.27))*k
        right=V((cos(a),-sin(a),0))*k
        g.piece([[base+along*d+right*u+Z*k*v for d,u,v in
                  ((.04,0,0),(.51,-.36,-.04),(.91,-.21,.04),(.82,0,0),
                   (.91,.21,.04),(.51,.36,-.04))] for base in (base,base+Z*k*.13)],
                ROSE if j%2 else 'ff76a7',PAPER if light else WOOD,'plum petals')
    g.disk((x,y,z+k*.18),Z,.26*k,.26*k,.18*k,LEMON,GLAZE,'plum heart',5)


def plum(g):
    stem=[(-.1,0,0),(-.55,2.,0),(.51,5.,.37),(-.36,7.4,.45),
          (1.41,9.82,.38),(1.31,12.37,.12),(.9,13.58,.16)]
    g.tube(stem,[1.05,.92,.84,.74,.49,.34,.13],BARK,WOOD,7,'plum bough')
    for i,(x,y,dx,dy) in enumerate(((.48,5.,-4.9,3.),(.29,5.,3.68,1.74),(.39,8.,4.36,4.09),
                                    (1.42,9.78,-5.75,2.56),(1.33,11.28,-2.94,4.68),
                                    (1.01,13.11,2.19,2.41))):
        branch=[(x,y,.21),(x+dx*.42,y+dy*.34,.16),(x+dx*.73,y+dy*.94,.36),
                (x+dx,y+dy,.32)]
        g.tube(branch,[.43,.28,.17,.064],WALNUT,WOOD,5,'plum twig')
        for j in range(4):
            c=V(branch[min(j+1,3)])+V((.54*sin(i*3.69+j),.56*cos(i*1.85+j*2.),.03*j))
            g.tiers([(c.x,c.y+h,c.z,r,r*.91) for h,r in ((-.88,.39),(0,1.23),(.71,.79))],
                    6,[MAGENTA,'ec6b98','ffb7cb'],detail='plum cluster',rough=.11)
            if j%2==0:
                flower(g,c.x,c.y+.24,c.z+.88,.75)


def silk_fan(g,x,y,z,k,scheme):
    with g.at(x,y,z,0.,k):
        # The individual ribs flare from a single gilt rivet.
        rings=[]
        for i in range(17):
            a=(i-8)*.14
            d=V((sin(a),cos(a),0))
            zp=Z*(.21 if i%2 else -.04)
            rings.append([d*1.52+zp*.51,d*4.91+zp,d*4.91+zp-Z*.16,d*1.52+zp*.51-Z*.16])
            if i%2==0:
                g.tube([(0,0,.09),d*4.94+Z*.03],.077,BRASS,GLAZE,4,'bamboo fan rib')
        g.piece(rings,lambda j,i,p: scheme[(j+j//5)%len(scheme)],WOOD,'folded silk')
        g.disk((0,0,.17),Z,.24,.24,.15,GOLD,GLAZE,'fan hinge',6)
        flower(g,0,3.26,.32,.97,True)


def mural(g,x,y,z,k):
    # Split, weighted curtains. The moon passes behind a pine and a flying crane.
    with g.at(x,y,z,0.,k):
        g.block(0,7.83,0,10.85,.31,.39,BRASS,'curtain rod',GLAZE)
        for i in range(4):
            x0=(i-2)*2.46
            rings=[]
            for j in range(5):
                t=j*.25
                hem=.22*sin(2.71*i)*(1.-t)
                offset=.16*sin(1.81*i+pi*t)
                rings.append([(x0+u+offset,t*7.74+hem,v+.26*(1.-t)**2)
                              for u,v in ((0,0),(1.21,.28),(2.37,0),(2.37,-.11),(1.21,.17),(0,-.11))])
            g.piece(rings,(WINE,INDIGO,NIGHT,MAGENTA)[i],WOOD,'indigo curtain')
            g.block(x0+1.18,.24+.22*sin(2.71*i),.47,2.32,.21,.19,BRASS,'hem')
        g.disk((.75,4.6,.37),Z,2.08,2.07,.16,LEMON,PAPER,'moon',17)
        g.relief([(-4.46,2.08),(-3.28,1.61),(-1.53,2.53),(-.55,3.41),(.81,2.78),
                  (2.61,5.32),(3.6,6.24),(3.,4.71),(1.38,2.47),(-1.84,1.65)],
                 .51,.62,WHITE,'crane',WOOD)
        for x1,y1,x2,y2 in ((-1.,2.21,-2.01,4.84),(-2.01,4.84,-4.04,5.98),
                             (-.14,2.63,2.74,2.81),(2.74,2.81,3.76,3.38)):
            g.brace(x1,y1,x2,y2,.57,.28,.14,WHITE)
        g.disk((3.76,3.38,.62),Z,.24,.19,.15,RED,EMBER,'red crown',6)
        flower(g,-3.79,3.36,.69,.71)


def jar(g,x,y,z,k,shade):
    with g.at(x,y,z,0.,k):
        g.tiers([(0,h,0,r,r) for h,r in ((0,.71),(.21,.69),(.58,1.04),(1.34,1.28),
                 (1.97,1.03),(2.31,.41),(2.76,.38),(2.91,.62))],11,
                [INDIGO,shade,shade,shade,shade,shade,TILE,WHITE],GLAZE,'porcelain',smooth=True)
        for h,r in ((.58,1.07),(1.91,1.11)):
            g.roll(0,h,0,r,.12,INDIGO,'underglaze ring',GLAZE,11)
        for j in range(5):
            a=tau*j/5
            g.disk((1.24*sin(a),1.28,1.24*cos(a)),(sin(a),0,cos(a)),
                   .18,.39,.14,TILE,GLAZE,'porcelain petal',5)


def tea_counter(g):
    # Steaming pot, stacked cups, trays of rice cakes and a display of celadon.
    g.block(0,1.39,0,19.83,2.72,4.31,WALNUT,'shop counter')
    for j in range(6):
        g.block((j-2.5)*3.21,1.54,2.16,3.04,2.18,.31,PLANK,'cabinet')
        g.disk(((j-2.5)*3.21,1.87,2.41),Z,.26,.22,.18,BRASS,GLAZE,'pull',7)
    g.block(0,2.87,0,20.54,.38,4.71,PLANK,'countertop')
    for i,k in enumerate((1.35,1.,1.26)):
        jar(g,-8.27+3.14*i,3.07,-.56,k,(WHITE,CELADON,WHITE)[i])
    with g.at(7.12,3.1,-.27):
        g.tiers([(0,h,0,r,r) for h,r in ((0,1.22),(.64,1.73),(1.21,1.69),(1.82,1.14))],
                12,CELADON,GLAZE,'teapot',smooth=True)
        g.disk((0,1.91,0),Y,1.33,1.33,.41,INDIGO,GLAZE,'lid',11)
        g.disk((0,2.37,0),Y,.36,.36,.46,BRASS,GLAZE,'finial',7)
        g.tube([(-1.17,.84,0),(-2.11,.97,0),(-2.61,1.81,0),(-3.29,2.13,0)],
               [.61,.47,.34,.46],CELADON,GLAZE,7,'spout')
        g.tube([(1.31,1.53,0),(2.28,1.91,0),(2.74,1.1,0),(2.27,.41,0),(1.38,.49,0)],
               .24,INDIGO,GLAZE,6,'handle')
    for i in range(4):
        x=(i-1.5)*1.24+2.66
        g.tiers([(x,3.09,1.45,.34,.33),(x,3.84,1.45,.58,.59),(x,3.94,1.45,.49,.49)],8,
                [INDIGO,WHITE,BRASS],GLAZE,'tea cup')
    g.block(-4.37,3.21,1.39,7.84,.21,1.55,RED,'dessert tray')
    for i in range(7):
        g.disk((-7.49+i*1.03,3.58,1.39),Y,.53,.58,.41,(ROSE,WHITE,CELADON)[i%3],
               WOOD,'rice cake',7)


def canopy(g):
    for i in range(11):
        left=(i-5.5)*1.89
        tint=(MAGENTA,WINE,WHITE,WINE,CORAL)[i%5]
        profile=[]
        for h,z in ((3.3,-.55),(2.04,1.75),(.92,4.11),(.34,6.74),(.52,8.18)):
            profile.append([(left+u,h+v,z) for u,v in
                           ((0,0),(.94,.14),(1.89,0),(1.89,-.17),(.94,-.07),(0,-.17))])
        g.piece(profile,tint,WOOD,'striped awning')
        g.relief([(left,.51),(left+1.89,.51),(left+1.89,-.47),(left+.93,-1.02),
                  (left,-.47)],8.08,8.22,tint,'valance')
        g.disk((left+.94,-.16,8.25),Z,.17,.28,.09,BRASS,GLAZE,'gilt fringe',5)
    for s in SIDES:
        g.block(10.32*s,-3.97,7.74,.32,8.81,.36,RED,'awning pole')
    g.block(0,.49,8.23,21.25,.26,.3,BRASS,'awning rail',GLAZE)


def inner_walls(g,w,d,h,y,z,top,wood=WALNUT):
    """Outer joists, windows and shutters on the non-market sides."""
    g.block(0,y+h*.5,z,w,h,d,wood,'cedar walls')
    for s in SIDES:
        with g.at(s*w/2,0,z,s*pi/2):
            g.block(0,y+.67,.12,d+.52,1.08,.36,PLANK,'splash board')
            for i in range(2):
                transom(g,(i-.5)*d*.46,y+h*.51,0.,d*.38,h*.63,plain=True)
            for k in (-.477,0,.477):
                g.block(d*k,y+h*.5,.09,.54,h,.62,CEDAR,'post')
    with g.at(0.,0.,z-d/2,pi):
        count=max(2,round(w/8.71))
        for i in range(count):
            transom(g,((i+.5)/count-.5)*w,y+h*.51,.05,w/count*.76,h*.61,plain=True)
        if top:
            g.block(0,y+1.,.41,w+.54,.4,.81,BRASS,'tie rail')


def joinery(g,xs,z,lo,hi,r=.67):
    for x in xs:
        post(g,x,z,lo,hi,r)
    center=(xs[-1]+xs[0])/2
    width=xs[-1]-xs[0]+3.2
    for y,h,color in ((hi+.88,.49,PLANK),(hi-.13,.33,RED),(hi-.5,.34,JADE)):
        g.block(center,y,z,width,h,1.17,color,'transverse frieze')
    for x1,x2 in zip(xs,xs[1:]):
        for s in SIDES:
            x=(x1+x2)*.5+s*(x2-x1)*.21
            g.relief([(x-.71,hi-.26),(x,hi+.14),(x+.71,hi-.26),(x,hi-.61)],
                     z+.54,z+.73,GOLD,'diamond motif',GLAZE)


def frontage(g,xs,y,z,h,cases=()):
    for i,(x1,x2) in enumerate(zip(xs,xs[1:])):
        transom(g,(x1+x2)*.5,y,z,x2-x1-.68,h,tall=i in cases)


def tea_shop():
    g=Mason('Carp and Crane • canal tea house')
    cellars(g,46.6,26.72,9.75)
    inner_walls(g,41.43,13.89,12.6,.07,-4.29,False)
    frontage(g,[-20.74,-12.81,-5.64,2.,9.91,20.74],6.44,2.72,8.78,(1,2,4))
    inner_walls(g,39.55,13.12,13.01,12.55,-3.74,True)
    frontage(g,[-19.81,-12.7,-5.57,1.79,9.77,19.81],19.05,2.9,9.22,(1,3))
    g.block(0,12.27,-.29,44.06,1.11,21.38,CEDAR,'upper deck')
    g.block(0,13.,-.26,44.71,.42,22.11,PLANK,'teak terrace')
    with g.at(0,25.81,-.76):
        roof(g,48.25,25.8,9.64,.61,tint='294c73')
    joinery(g,[-20.73,-12.01,-1.18,10.07,20.76],7.85,.06,11.12)
    joinery(g,[-19.74,-9.7,.51,10.42,19.74],7.79,13.15,24.82)
    for s in SIDES:
        with g.at(s*21.48,13.27,.56,s*pi/2):
            gallery(g,4,19.74,simple=True)
        post(g,s*19.7,-9.69,12.86,25.16)
    with g.at(0,13.24,10.49):
        gallery(g,8,42.91)
    # The lower eaves are kept shallow so the workshop and fish can both be
    # read when descending to the water directly in front of the shop.
    with g.at(0,11.68,10.88):
        g.piece([[(-22.,h,z),(22.,h,z),(22.,h-.54,z),(-22.,h-.54,z)]
                 for h,z in ((1.31,-1.88),(.08,.38),(-.03,2.11))],
                TILE,GLAZE,'shop eaves')
        for j in range(26):
            x=(j-12.5)*1.7
            g.tube([(x,1.32,-1.88),(x,.11,.38),(x,.05,2.27)],[.21,.31,.38],
                   TILE if j%2 else INDIGO,GLAZE,6,'eave tile')
    # A luminous sign silhouettes the veranda against the dark hip.
    with g.at(-6.86,20.16,11.54):
        koi(g)
        for x,h in ((-5.9,3.32),(2.44,1.52)):
            g.roll(x,h,0,.11,5.71-h,PLANK,'silk line',WOOD,5)
    with g.at(-8.,.18,7.69):
        tea_counter(g)
    with g.at(-8.08,8.53,3.46):
        canopy(g)
    mural(g,6.08,3.24,5.36,.96)
    g.block(6.08,10.89,4.27,10.71,.39,2.48,PLANK,'curtain bracket')
    with g.at(19.7,.04,8.71,0.,.72):
        plum(g)
    silk_fan(g,13.41,16.56,6.41,1.11,(WHITE,ROSE,CORAL,WINE))
    for x in (-19.58,3.73,15.46):
        lamp(g,x,8.48,10.51,.83,'square')
        g.roll(x,10.26,10.51,.097,1.52,BRASS,'lamp wire',GLAZE,5)
    for x in (8.6,18.68):
        lamp(g,x,21.38,10.15,.99,'rose')
        g.roll(x,23.47,10.15,.11,2.52,BRASS,'lamp wire',GLAZE,5)
    for x in (4.46,15.04):
        lamp(g,x,2.04,12.23,.53,'square',True)
    return g


def celestial_lamp(g):
    # A copper astrolabe-like frame surrounds a painted festival moon.
    g.tiers([(0,h,0,r,r) for h,r in ((-3.6,.95),(-3.11,2.16),(-1.85,3.33),
             (0,3.87),(1.85,3.33),(3.11,2.16),(3.6,.95))],16,
            [RED,CORAL,ROSE,WHITE,ROSE,CORAL,RED],PAPER,'moon lantern',smooth=True)
    for i in range(10):
        a=tau*i/10
        path=[(r*cos(a),h,r*sin(a)) for h,r in
              ((-3.6,1.08),(-3.11,2.29),(-1.86,3.47),(0,3.96),(1.86,3.47),
               (3.11,2.29),(3.6,1.08))]
        g.tube(path,.091,BRASS,GLAZE,5,'moon rib')
    for h in (-3.69,3.49):
        g.roll(0,h,0,1.29,.33,INDIGO,'moon cap',GLAZE,10)
    g.roll(0,-5.77,0,.11,2.06,GOLD,'wrist cord',GLAZE,5)
    for s in (-1,0,1):
        g.tiers([(0,-5.57,0,.13,.14),(s*.44,-6.25,0,.19,.19),
                 (.81*s+.4,-7.9,.07,.36,.31)],5,[GOLD,CORAL,WINE],detail='streamer')
    flower(g,0,0,3.99,2.15)


def cords(g,x0,y0,x1,y1,z,sag,n):
    def sag_point(t):
        return V((x0+(x1-x0)*t,y0+(y1-y0)*t-4*sag*t*(1.-t),z+.61*sin(t*pi)))
    g.tube([sag_point(i/18) for i in range(19)],.113,BRASS,GLAZE,5,'merchant cord')
    for i in range(n):
        p=sag_point((i+.5)/n)
        scale=.74 if i%3 else .91
        lamp(g,p.x,p.y-2.09*scale,p.z,scale,'rose' if i%2 else 'gold',True)
    for x,y in ((x0,y0),(x1,y1)):
        g.block(x,y,z-3.26,.43,.41,6.67,CEDAR,'lantern arm')


def folding_screen(g):
    # Irregular mountain ridges and a white heron crossing the screen.
    for i in range(7):
        with g.at((i-3)*2.52,0.,0.,(-1 if i%2 else 1)*.25):
            g.block(0,4.44,0,2.66,8.89,.34,PLANK,'folding screen')
            g.block(0,4.49,.18,2.29,8.1,.13,WHITE,'painted paper',PAPER)
            left=(2.6,3.2,2.31,4.1,2.97,4.26,4.79)[i]
            right=(3.2,2.31,4.1,2.97,4.26,4.79,3.06)[i]
            g.relief([(-1.13,.46),(1.13,.46),(1.13,right),
                      (.66,right-.46),(-.29,left+.68),(-.88,left-.11),(-1.13,left)],
                     .22,.32,AQUA,'distant mountain')
            g.relief([(-1.13,.46),(1.13,.46),(1.13,left*.54),(.26,right*.59),
                      (-.5,left*.38),(-1.13,right*.56)],.32,.39,TILE,'near peak')
            if i==2:
                g.disk((0.,6.34,.32),Z,1.11,1.25,.13,RED,EMBER,'red sun',12)
            if i in (3,5,6):
                for s in SIDES:
                    g.brace(0,5.43+.21*(i-3),s*.86,6.24+.21*(i-3),.37,.19,.08,NIGHT)


def paper_house():
    g=Mason('Seven lamps • silk merchant and moon workshop')
    cellars(g,51.3,30.66,-11.73)
    inner_walls(g,48.48,17.44,12.38,.04,-3.21,False,STAIN)
    frontage(g,[-24.25,-16.56,-8.51,-1.,7.33,15.41,24.25],6.36,5.62,8.92,(0,2,4))
    # The main eave forms a continuous sweep between the two workshops.
    with g.at(0,12.39,-.76):
        roof(g,52.7,29.3,5.91,.62,2,'144963')
    joinery(g,[-23.17,-14.94,-5.56,4.17,14.18,23.13],9.54,.06,11.69)
    # The silk-drying loft is longer and lower than the lantern tower.
    with g.at(-9.36,0,-1.91):
        inner_walls(g,28.41,16.1,10.59,13.68,-.74,True,CEDAR)
        frontage(g,[-14.2,-7.,0.,7.,14.2],19.66,7.46,7.01,(1,3))
        g.block(0.,15.78,8.22,29.14,.64,4.63,RED,'drying walk')
        with g.at(0,16.11,10.19):
            gallery(g,6,28.17,2.44,True)
        with g.at(0,23.91,0.):
            roof(g,33.86,24.11,6.31,.59,2,'152d59')
    with g.at(13.43,0.,-.83):
        inner_walls(g,18.81,18.62,13.93,13.67,-1.49,True,WINE)
        frontage(g,[-9.4,-3.21,3.21,9.4],20.23,7.98,10.87,(0,2))
        g.block(0,25.71,-.47,22.45,1.41,21.12,RED,'lower tower frieze')
        g.block(0,26.46,-.47,23.27,.4,21.83,JADE,'carved lintel')
        with g.at(0,26.61,0.):
            roof(g,25.74,25.71,5.03,.35,2,'104158')
        # An open lantern belfry grows out of the offset lower roof.
        inner_walls(g,13.49,13.71,6.74,29.96,-1.03,True,STAIN)
        frontage(g,[-6.8,-2.33,2.33,6.8],33.01,5.92,4.76,(1,))
        g.block(0,29.99,.06,17.03,.69,17.19,RED,'belfry walk')
        with g.at(0,30.4,8.31):
            gallery(g,4,16.41,2.24,True)
        for s in SIDES:
            for t in SIDES:
                post(g,7.72*s,7.71*t,29.84,35.31,.53)
        with g.at(0,36.21,0):
            roof(g,22.44,22.01,6.78,.24,1,'204168')
        g.roll(0,42.19,0,.4,2.14,JADE,'rooftop finial',GLAZE,8)
        g.disk((0,44.82,0),Y,.82,.82,1.11,GOLD,FLAME,'star globe',10)
    cords(g,-23.45,23.62,3.29,24.12,9.47,1.98,7)
    cords(g,-23.38,12.13,1.42,12.61,12.23,1.57,6)
    # The moon is suspended on a projecting roof arm above a rack of fans.
    g.block(14.14,26.08,7.62,.64,.68,6.99,RED,'moon arm')
    g.roll(14.14,24.69,10.47,.13,1.63,BRASS,'moon wire',GLAZE,5)
    with g.at(14.14,21.13,10.47):
        celestial_lamp(g)
    with g.at(-9.1,.69,6.46):
        folding_screen(g)
    g.block(-9.1,.36,6.52,19.28,.69,1.4,PLANK,'screen rail')
    for row in range(2):
        g.block(13.67,.98+row*4.21,11.-row*2.12,16.55,.67,2.37,RED,'fan shelf')
        for i in range(3):
            palette=((RED,ROSE,MAGENTA),(JADE,WHITE,CELADON),(INDIGO,ROSE,CORAL))
            silk_fan(g,8.27+i*5.47,1.36+4.16*row,11.36-2.21*row,.62,palette[(i+row)%3])
    for x in (5.93,21.43):
        g.block(x,2.55,9.28,.53,5.31,.67,CEDAR,'shelf leg')
    for x in (-22.45,2.34,23.06):
        lamp(g,x,7.19,12.14,.83,'rose')
        g.roll(x,9.03,12.14,.09,2.98,GOLD,'silk line',GLAZE,5)
    for x in (-16.97,-6.36):
        lamp(g,x,2.13,14.11,.53,'square',True)
    return g


def quay_roof(g,w,d,rise,spine,shade):
    """A glazed cornice and ridge monsters read against the moon at a distance."""
    roof(g,w,d,rise,spine,0,shade)
    up=min(rise*.31,w*.065)
    for s in SIDES:
        g.tube([(t*w/6,up*(t/3)**4-.48,s*d/2) for t in range(-3,4)],
               .28,'529fad' if shade!=INDIGO else BRASS,GLAZE,4,'upturned fascia')
        x=s*w*.5*spine
        y=rise+.28*up
        g.tube([(x-s*1.04,y+.1,0),(x+s*.31,y+.52,0),(x+s*1.04,y+1.91,0)],
               [.77,.86,.13],AQUA,GLAZE,4,'ridge monster')


def quay_wall(g,w,d):
    # No open undercroft where the bank falls away into the canal.
    g.block(0,-6.47,0,w-1.37,13.06,d-1.61,ASHLAR[2],'quay piles')
    for y,step,height,tint in ((-5.47,.87,.81,ASHLAR[3]),(-2.13,.46,1.32,ASHLAR[0]),
                              (-.47,.11,.74,ASHLAR[1]),(.2,.72,.71,ASHLAR[4])):
        g.block(0,y,0,w-step,height,d-step,tint,'sandstone step')


def shutters(g,w,h,i,front):
    # Indigo shutters, low warm light and a few fully lit display windows.
    # The solid intermediate colours are intentionally free of emission.
    paint,mat=((LEMON,PAPER),('a86b43',WOOD),(RED,EMBER),('405380',GLAZE),
               (CORAL,PAPER),('7c4452',WOOD),('df8e56',PAPER),('365074',WOOD),
               ('bd794b',WOOD),(WHITE,PAPER),(ROSE,PAPER))[i%11]
    closed=mat in (WOOD,GLAZE)
    g.block(0,0,0,w,h,.24,paint,'shuttered bay' if closed else 'lamp window',mat)
    if closed:
        g.block(0,0,.21,.37,h+.2,.26,STAIN,'shutter seam')
        g.block(0,-.26*h,.2,w+.61,.42,.36,PLANK,'shutter batten')
        if front:
            g.brace(-w*.46,-.22*h,w*.46,.36*h,.21,.37,.23,CEDAR)
    else:
        if front:
            for sign in SIDES:
                g.block(w*.17*sign,0,.22,.29,h+.08,.27,STAIN,'lattice stile')
        else:
            g.block(0,0,.22,.37,h+.08,.26,WALNUT,'casement')
        g.block(0,h*.18,.27,w+.43,.29,.29,WALNUT,'paper transom')


def quay_house(g,w,d,h,floors,index,clad):
    """Build each facade around a different opening rhythm, including the sides."""
    a,b=w*.5,d*.5
    g.block(0,h*.5,0,w,h,d,clad,'cedar and plaster')
    for j in range(floors):
        height=h/floors
        y=(j+.51)*height
        g.block(0,j*height+.52,0,w+1.05,.95,d+1.03,RED if index%2 else PLANK,'tie beam')
        g.block(0,(j+1)*height-1.24,0,w+1.11,.49,d+.92,TEAL,'glazed lintel')
        for side in SIDES:
            with g.at(0,y,b*side,pi if side<0 else 0.):
                n=4 if w>38. else 3
                for k in range(n):
                    code=index+3*k+5*j+(4 if side<0 else 0)
                    with g.at((k+.5)*w/n-a,0,.04):
                        shutters(g,w/n*(.54 if code%3 else .68),
                                 height*(.59 if j==0 else .47),code,side>0)
            with g.at(side*a,y,0,side*pi/2):
                for sign in SIDES:
                    code=index+j*6+side+sign*2
                    with g.at(sign*d*.226,0,.04):
                        shutters(g,min(d*.23,5.77),height*.43,code,False)
    for s in SIDES:
        for t in SIDES:
            g.block(s*(a-.43),h*.5,t*(b-.34),.91,h,1.01,RED,'corner post')
    for i in (-1.5,-.5,.5,1.5):
        x=i*(w-.91)/3
        g.block(x,h*.5,b+.39,.61,h,.64,PLANK,'gallery timber')
        g.block(x,h-1.07,b+1.29,1.32,.81,3.68,JADE,'projecting bracket')
        g.brace(x-(1.75 if x>0 else -1.75),h-.69,x,h-3.31,b+.73,.77,.68,RED)


def lookout(g,length,shade):
    g.block(0,0,1.73,length,.81,4.36,shade,'lookout')
    g.block(0,3.18,3.65,length+.41,.39,.62,PLANK,'handrail')
    g.block(0,1.99,3.65,length-.17,.31,.46,JADE,'rail')
    for i in range(10):
        g.block(length*(i/9-.5),1.83,3.65,.43,3.41,.51,WALNUT,'baluster')
    for s in SIDES:
        g.block(s*length*.5,3.18,1.72,.61,.42,4.21,PLANK,'return rail')
        g.tube([(s*length*.38,-3.,.1),(s*length*.38,-.31,3.13)],.54,CEDAR,WOOD,4,
               'balcony corbel')


def awning(g,width,palette):
    count=7
    for i in range(count):
        x=width*(i/count-.5)
        x1=x+width/count
        g.piece([[(x,y,z),(x1,y,z),(x1,y-.31,z),(x,y-.31,z)]
                 for y,z in ((.34,-.32),(-1.28,2.2),(-1.59,5.79))],
                palette[i%len(palette)],WOOD,'merchant awning')
        g.relief([(x,-1.62),(x1,-1.62),(x1,-2.47),((x+x1)*.5,-3.21),(x,-2.47)],
                 5.56,5.82,palette[i%len(palette)],'scalloped edge')
    for s in SIDES:
        g.block(s*(width*.5-.11),-5.01,5.31,.48,6.98,.53,WALNUT,'market pole')


def guild_banner(g,shade):
    g.block(0,.11,-1.18,4.31,.31,3.11,WALNUT,'merchant sign arm')
    g.relief([(-1.84,0),(1.84,0),(1.84,-7.85),(.22,-6.56),(-1.84,-7.53)],
             -.12,.12,shade,'silk banner')
    g.relief([(0,-1.17),(1.25,-3.34),(0,-5.34),(-1.25,-3.34)],.1,.25,LEMON,'shop seal',PAPER)
    g.block(0,-3.34,.31,.43,1.81,.17,RED,'seal stroke')


def street_lamp(g,seed):
    paint=RED if seed%2 else GOLD
    mat=EMBER if seed%2 else FLAME
    g.tiers([(0,y,0,r,r) for y,r in
             ((-1.51,.62),(-.73,1.21),(.72,1.21),(1.49,.63))],6,paint,mat,'hanging lantern')
    g.block(0,1.86,0,.22,1.09,.25,BRASS,'silk thread')
    g.block(0,-2.03,0,.43,1.17,.44,RED,'silk tassel')


def back_lane():
    g=Mason('Bridge lane • jeweller, inn and tea stall')
    with g.at(-33.28,0,-.11):
        quay_wall(g,31.73,35.93)
        quay_house(g,26.36,25.99,20.09,2,3,WALNUT)
        with g.at(0,20.34,0):
            quay_roof(g,32.,34.,7.43,.38,'21446b')
        # A projecting pediment with a lit triangular vent distinguishes
        # this shop from the transverse roof at the far end of the street.
        with g.at(-2.78,19.58,14.31):
            g.relief([(-6.,0),(6.,0),(6.,1.38),(0,6.94),(-6.,1.38)],
                     -7.91,1.3,CEDAR,'gable')
            g.relief([(-4.13,1.46),(4.13,1.46),(0,5.29)],1.23,1.53,GOLD,'vent',PAPER)
            for s in SIDES:
                g.brace(0,7.,s*7.06,.73,.21,.92,4.22,TEAL)
                g.brace(0,7.,s*7.06,.73,2.42,.27,.44,BRASS)
            for j in range(-2,3):
                g.block(j*1.42,3.42-abs(j)*.61,1.61,.32,4.11-1.33*abs(j),.28,STAIN)
            g.block(0,1.31,1.82,13.8,.39,1.28,WALNUT)
        with g.at(.29,8.94,13.):
            awning(g,21.35,(MAGENTA,WINE,HONEY,WINE))
        with g.at(8.58,19.15,15.97):
            guild_banner(g,RED)
        with g.at(-8.11,16.91,15.35):
            street_lamp(g,2)
    with g.at(-.75,0,-1.44):
        quay_wall(g,33.82,35.77)
        quay_house(g,28.33,26.47,35.21,3,5,STAIN)
        with g.at(0,35.15,0):
            quay_roof(g,34.12,36.61,8.78,.53,INDIGO)
        with g.at(0,11.74,0):
            roof(g,33.42,34.03,3.48,.7,0,'295573')
        with g.at(0,23.58,13.26):
            lookout(g,26.58,RED)
        with g.at(-.42,10.68,15.38):
            guild_banner(g,MAGENTA)
        for s in SIDES:
            with g.at(s*14.19,23.41,0,s*pi/2):
                lookout(g,22.61,TEAL)
        for s in SIDES:
            with g.at(s*11.03,21.04,16.44):
                street_lamp(g,1)
    with g.at(32.61,0,2.81):
        quay_wall(g,32.46,32.08)
        quay_house(g,26.16,23.59,24.72,2,8,'875249')
        with g.at(0,24.73,0,pi/2):
            quay_roof(g,31.64,32.47,7.42,.41,'235571')
        with g.at(.26,12.49,11.9):
            lookout(g,24.78,TEAL)
        with g.at(-.51,8.97,11.8):
            awning(g,17.46,(INDIGO,TILE,CELADON,TILE))
        with g.at(-8.97,20.88,15.61):
            guild_banner(g,INDIGO)
        for s in SIDES:
            with g.at(s*10.61,9.93,15.11):
                street_lamp(g,2)
    return g


def spice_tower(g):
    # The round corner shop grows out of the square pepper exchange. Two
    # umbrella roofs leave a band of light visible above the drying loft.
    g.tiers([(0,y,0,r,r) for y,r in ((-13.,9.97),(-2.45,9.97),(-.74,10.57),(.27,10.48),
             (1.01,9.69),(1.21,8.77),(21.23,8.77),(23.6,7.52),(33.61,7.52))],12,
            [ASHLAR[2],ASHLAR[1],ASHLAR[3],ASHLAR[4],PLANK,STAIN,WALNUT,RED,WINE],
            detail='circular guild room',phase=pi/12)
    for h,r,top,shade in ((19.87,11.76,26.66,TILE),(33.42,10.65,44.17,JADE)):
        g.tiers([(0,y,0,a,a) for y,a in
                 ((h-1.36,r*.74),(h-.47,r),(h,r),(h+.14,r*.81),
                  (h+(top-h)*.34,r*.46),(top,r*.078))],12,
                [CEDAR,BRASS,shade,shade,TILE,INDIGO],GLAZE,'ribbed conical roof',pi/12)
    for i in range(12):
        a=tau*i/12
        with g.at(0,0,0,a):
            g.block(2.16,10.,8.49,.48,19.33,.45,PLANK,'pepper arcade pier')
            for j in range(3):
                g.block(0,5.+j*6.6,8.46,3.09,4.3,.24,
                        CORAL if i%2 else GOLD,'merchant lantern',
                        PAPER if (i+2*j)%4 else WOOD)
                g.block(0,5.+j*6.6,8.69,.23,4.42,.34,STAIN,'mullion')
            g.block(0,28.48,7.29,2.13,4.63,.23,RED if i%2 else GOLD,
                    'lantern room',EMBER if i%2 else FLAME)
    g.roll(0,43.44,0,.53,2.17,BRASS,'cupola spire',GLAZE,6)
    g.disk((0,45.83,0),Y,1.02,1.02,1.16,GOLD,FLAME,'glowing pearl',6)


def pepper_garland(g):
    g.block(0,0,-1.34,3.5,.41,3.36,PLANK,'rack')
    g.block(0,-3.74,0,.16,7.34,.22,JADE,'cord')
    for i in range(5):
        s=-1 if i%2 else 1
        y=-.73-1.26*i
        g.tiers([(s*.38,y,0,.18,.2),(s*.67,y-.62,0,.86,.81),(s*1.46,y-1.56,.16,.57,.54),
                 (s*.98,y-2.43,.29,.05,.05)],5,
                [JADE,CORAL,RED,WINE],EMBER if i%2 else WOOD,'dried pepper')


def guild():
    g=Mason('Guild quay • lantern hall and pepper exchange')
    with g.at(-24.83,0,-.62):
        quay_wall(g,49.38,36.56)
        quay_house(g,44.73,25.35,23.77,2,10,'743043')
        with g.at(0,23.64,0):
            quay_roof(g,49.23,34.56,6.83,.65,'343a74')
        with g.at(-5.66,22.82,-1.36):
            quay_house(g,25.16,15.83,11.58,1,2,CEDAR)
            with g.at(0,11.34,0):
                quay_roof(g,31.97,21.31,6.89,.25,TILE)
        with g.at(0,11.72,12.79):
            lookout(g,40.32,JADE)
        with g.at(3.,20.54,15.23):
            guild_banner(g,WINE)
        g.tube([(i*5.11,11.74-(16-i*i)*.13,16.83) for i in range(-4,5)],
               .19,BRASS,GLAZE,4,'festoon')
        for j in range(-4,5):
            with g.at(j*5.11,9.56-(16-j*j)*.13,16.83):
                street_lamp(g,j)
    with g.at(21.38,0,-2.23):
        quay_wall(g,43.22,33.74)
        quay_house(g,37.64,24.41,18.93,2,1,'744238')
        with g.at(0,18.74,0):
            quay_roof(g,43.69,30.72,8.36,.46,'285673')
        with g.at(-6.97,8.98,12.36):
            awning(g,21.7,(RED,WINE,WHITE,TEAL))
        for x in (-14.,1.41):
            with g.at(x,17.54,14.98):
                pepper_garland(g)
        with g.at(-6.19,17.58,14.31):
            guild_banner(g,TEAL)
    with g.at(37.66,0,8.13):
        spice_tower(g)
    return g


def export(key,make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    g=make()
    obj=g.finish([material('Lacquered pine, lime, granite and silk',.73),
                  material('Glazed celadon, gilt and indigo tiles',.34,.22),
                  material('Light through oiled paper',.48,0.,(.66,.204,.046)),
                  material('Pomegranate lanterns',.47,0.,(.97,.073,.024)),
                  material('Saffron candlelight',.48,0.,(1.36,.61,.119))],
                 release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    path=OUT/(key+'.glb')
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(key+'.blend')))=={'FINISHED'}
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts),
           'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    print(key,stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    return stats


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    report=[export(key,make) for key,make in (('tea',tea_shop),('paper',paper_house),
                                             ('row',back_lane),('guild',guild))]
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    for group in report[2:]:
        assert group['triangles']<=7900 and group['min'][1]<=-13
    print('PASS Lantern City canal shops',sum(r['triangles'] for r in report),'triangles',flush=True)


if __name__=='__main__':
    main()
