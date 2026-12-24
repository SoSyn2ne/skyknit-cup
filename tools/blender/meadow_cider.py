"""Pomona, the great hillside cider mill. All distances in Godot metres, front +Z.

The press stands at the orchard turn with the apple's open cheek at flight
height. Run tools/world_tour_blender.ps1 -Model meadow_cider.
"""
import json
from math import atan2, cos, hypot, sin, tau, pi
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, blend, tone
from meadow_bakery import (Mason, CHALK, COPPER, GLASS, BUTTER, GILT, SUN, WINE,
                           WOOD, BARK, HONEY, LIME, TEAL, AQUA, LEAF, MOSS, SIDES,
                           ASHLAR, lantern, sheaf, barrel, crock)
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/meadow'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_cider'
SKIN, CIDER = 3,4
LACQUER, RED, PINK = '8c1238','e71d31','ff5d39'
PEEL, FLESH, PITH, SEED = 'fee084','fff7bd','e3a349','472033'
AMBER, FLOW, FIZZ, BEESWAX = 'd2600d','ff9d0d','fffaba','ffd043'
OAK, WALNUT, IRON, JADE = 'd68b46','663338','2b3640','157375'


def ray(a):
    return V((sin(a),0.,cos(a)))


class Cooper(Mason):
    def collar(self,y,r,d,h,color,detail='hoop',mat=COPPER,n=32):
        # A rolled edge, with top and underside bevels. The seam faces uphill.
        section=[(r-d,y-h*.48),(r-.17*d,y-h*.48),(r,y-h*.37),
                 (r,y+h*.33),(r-.17*d,y+h*.48),(r-d,y+h*.48)]
        self.piece([[ray(a)*w+Y*b for w,b in section]
                    for a in (pi+(tau-.00018)*j/n for j in range(n+1))],
                   color,mat,detail)

    def brace3(self, a,b,width,depth,tint,kind='cross-beam',mat=CHALK):
        p,q=V(a),V(b)
        t=(q-p).normalized()
        u=t.cross(X if abs(t.z)>.91 else Z).normalized()*width/2
        v=t.cross(u).normalized()*depth/2
        self.piece([[pt+i*u+j*v for i,j in ((1,-1),(1,1),(-1,1),(-1,-1))]
                    for pt in (p,q)],tint,mat,kind)


def leaf(g,base,tip,half_width,normal,curve,detail=True):
    """A folded lance-shaped leaf with a raised midrib and lateral veins."""
    base,tip=V(base),V(tip)
    along=tip-base
    cross=along.cross(V(normal)).normalized()
    up=cross.cross(along).normalized()
    count=11 if detail else 4

    def point(t,s):
        wave=sin(t*pi)
        mid=base+along*t+V(curve)*wave
        wing=half_width*(.012+.99*wave**.78)*(1.-.42*t)
        return mid+wing*(cross*s+up*(.23*abs(s)+.16*s*sin(4*t)))

    rings=[]
    for i in range(count+1):
        t=i/count
        lip=up*(.018*half_width+.012)
        rings.append([point(t,s) for s in (-1,0,1)]+[point(t,s)-lip for s in (1,0,-1)])
    g.piece(rings,lambda j,i,p: blend(MOSS if i>=3 else '379432',
                                      '54be28' if i==1 else 'bfe647',j/count),
            CHALK,'leaf with curved blade',smooth=True)
    if detail:
        g.tube([point(j/count,0.) for j in range(count+1)],
               [.37-.31*j/count for j in range(count+1)],'cfe562',CHALK,6,'midrib')
        for j in range(1,8):
            t=j/10.
            for s in SIDES:
                g.tube([point(t,0),point(t+.073,s*.41)+up*.06,point(t+.17,s*.92)],
                       [.17,.12,.031],'bfe03a',CHALK,4,'leaf veins')


# The meridian runs from the scalloped lower crown to the stem socket.
# The first and last points are inset. A separate core plugs the axis.
MERIDIAN = [
    (.75,-14.62),(3.1,-15.),(5.61,-16.21),(8.94,-16.98),(11.41,-16.64),
    (13.85,-15.08),(15.81,-12.94),(17.83,-9.43),(19.72,-5.32),(21.01,-1.27),
    (21.85,2.38),(21.92,6.11),(21.46,9.46),(20.17,12.85),(18.31,15.51),
    (15.9,17.43),(13.01,18.68),(10.2,18.62),(7.53,17.95),(5.27,16.73),
    (3.25,15.68),(1.92,14.88),(.75,14.42)]


def orchard_fruit(r,y,a):
    flute=sin(5*a+.31)+.29*cos(3*a+.81)
    rad=r*(1.+.032*flute*(.36+.64*abs(y/19.)**2))
    return rad,y+.51*flute*(abs(y)/19.)**2*min(1.,r*.28)


def apple_cheek(g, a, side):
    # Local +Z points into the missing slice. Red peel frames lemon-coloured
    # flesh and two caramel seed pockets in each half of the cut.
    with g.at(0,0,0,a-side*pi/2):
        profile=[orchard_fruit(r,h,a) for r,h in MERIDIAN]
        for scale,z,tint in ((.975,.08,PEEL),(.945,.16,FLESH)):
            g.relief([(r*scale*side,h*scale) for r,h in profile],
                     z-.13,z,tint,'apple flesh',SKIN)
        g.relief([(side*x,y) for x,y in ((.53,-14.17),(1.86,-14.12),(3.39,-8.47),
                  (7.36,-5.75),(8.18,-1.54),(6.79,3.94),(3.16,8.23),(1.91,13.78),
                  (.48,13.82))],.11,.22,'ffdd8c','pith')
        for k,(x,y,r) in enumerate(((4.56,-3.18,1.01),(4.19,2.14,1.14))):
            with g.at(x*side,y,.27,0.,r):
                g.disk((0,.15,0),Z,1.73,2.52,.34,PITH,CHALK,'seed pocket',14)
                g.tiers([(side*x1,h,.53,w,d) for x1,h,w,d in
                         ((-.33,-1.82,.2,.14),(-.28,-1.59,.93,.49),(-.12,-.85,1.29,.71),
                          (.08,.27,.99,.57),(.61,1.63,.27,.21),(.78,2.18,.044,.051))],11,
                        ['1f1220','3c1924',SEED,'91402c','9d5b3c',WALNUT],SKIN,'pip',smooth=True)
                g.disk((.31*side,-.42,1.18),Z,.23,.44,.13,'f5ba79',SKIN,'glint',7)
        for j in range(9):
            a0=(j-4)*.289
            start=V((7.64*side,1.2,.23))+Y*(j-4)*1.34
            diff=V((side*cos(a0),sin(a0),0))
            g.tube([start,start+5.41*diff,start+9.*diff],[.103,.13,.021],
                   'ffe699',CHALK,4,'fruit fibres')


def red_apple(g):
    opened, closed=1.34,.137
    samples=83
    sweep=[opened+(tau+closed-opened)*j/samples for j in range(samples+1)]
    rings=[]
    for a in sweep:
        rings.append([ray(a)*rr+Y*yy for rr,yy in
                      (orchard_fruit(r,h,a) for r,h in MERIDIAN)])

    def blush(j,i,p):
        a=sweep[j]
        h=MERIDIAN[i][1]
        light=min(1.,max(0.,.56+h*.036+.22*cos(a*3+.44)))
        colour=blend(LACQUER,RED,light)
        seam=max(0.,sin(a*31+h*.084)+.16*cos(a*69-h*.05))**4
        return blend(colour,'ff9230',min(.66,.18*seam+max(0.,h-6)*.018))

    g.piece(rings,blush,SKIN,'russet skin',smooth=True)
    g.roll(0,-14.86,0,1.02,29.38,'f6c370','fibrous core')
    apple_cheek(g,opened,1)
    apple_cheek(g,closed,-1)
    # Sparse warm lenticels and a broad split reflection stay on the curved rind.
    for j in range(69):
        i=5+(j*13)%11
        a=opened+.13+((2.377*j)%(tau+closed-opened-.29))
        r,h=orchard_fruit(*MERIDIAN[i],a)
        outward=(ray(a)+Y*(h*.034-.09)).normalized()
        k=.08+.147*(.5+.5*cos(5.57*j))
        g.disk(ray(a)*r+Y*h,outward,k,k*1.35,.112,'ffc357',SKIN,'gold fleck',5)
    for j in (0,1):
        path=[]
        for i in range(12+j,17):
            a=5.584+.047*(i-13)-j*.19
            r,h=orchard_fruit(*MERIDIAN[i],a)
            path.append(ray(a)*(r+.091)+Y*h)
        g.tube(path,[.35,.91,1.04,.69,.21] if not j else [.14,.3,.24,.09],
               'ffdcaa' if not j else 'ff996e',SKIN,8,'apple shine')
    g.tiers([(0,14.,0,1.92,1.85),(-.18,17.45,.11,1.56,1.33),(-1.11,21.58,.28,1.2,1.26),
             (-3.36,24.81,.69,1.48,1.32),(-3.85,25.83,.85,1.64,1.43)],13,
            [BARK,WOOD,WALNUT,HONEY,BUTTER],detail='apple stalk',rough=.069)
    leaf(g,(-1.22,21.53,.31),(19.81,22.08,2.23),7.22,(.03,.95,.34),(1.23,1.02,-1.34))
    leaf(g,(-1.25,20.75,.1),(-17.07,22.8,-6.25),4.25,(-.1,.87,.5),(-.52,1.27,-.36))


def picked(g,x,y,z,k,seed):
    with g.at(x,y,z,seed*2.361,k):
        g.tiers([(0,-.82,0,.51,.46),(0,-.42,0,.86,.8),(0,.24,0,1.,.92),
                 (0,.64,0,.86,.79),(0,.91,0,.54,.51),(0,.69,0,.14,.14)],9,
                [LACQUER,RED,RED,PINK,'ff8b41',LACQUER] if seed%6 else
                [MOSS,'64a81e','9ec42f','cee640','ffe837',MOSS],SKIN,'picked apple',rough=.053,
                smooth=True)
        g.tube([(0,.64,0),(.27,1.23,.11)],.081,WALNUT,CHALK,4,'orchard stem')
        if seed%3==1:
            leaf(g,(.23,1.07,.06),(1.36,1.26,.21),.61,(0,.64,1.),(.13,.15,0.),False)


def terrace(g):
    cut=[(-32.,30.83),(32.,30.83),(44.67,18.16),(44.67,-18.16),(32.,-30.83),
         (-32.,-30.83),(-44.67,-18.16),(-44.67,18.16)]
    g.piece([[(x*w,y,z*w) for x,z in cut] for w,y in
             ((1.,-25.),(.997,-7.),(1.,.83),(1.019,1.16),(1.019,2.28),(1.01,2.51))],
            lambda j,i,p: ('7d5343','966950','a7805d','d39a60','eeb477','ecc892')[j],
            CHALK,'corner clipped platform')
    for j,(p,q) in enumerate(zip(cut,cut[1:]+cut[:1])):
        w=hypot(q[0]-p[0],q[1]-p[1])
        a=atan2(p[1]-q[1],q[0]-p[0])
        with g.at((p[0]+q[0])*.5,0,(p[1]+q[1])*.5,a):
            for row in range(6):
                n=round(w/6.2)+row%2
                for k in range(n):
                    g.block(w*((k+.5)/n-.5),-.64-2.91*row,.08,w/n-.13,2.81,.58,
                            ASHLAR[(j+row*7+k*3)%5],'red limestone blocks')
            for x in ([-.41,0.,.41] if w>34 else [0.]):
                g.block(w*x,-10.67,.31,2.68,22.7,.91,'bc8055','retaining buttress')
                g.block(w*x,-1.67,.31,3.11,.88,1.25,ASHLAR[3],'buttress cap')
                g.disk((w*x,-4.55,.85),Z,.76,.76,.32,GILT,COPPER,'tie rod rose',8)
            g.block(0,.7,.32,w,.51,.78,WOOD,'skirt')
            # Short runs of fencing leave a working apron on the front.
            if j in (3,4,5,7):
                intervals=round(w/6.2)
                for i in range(intervals+1):
                    x=w*(i/intervals-.5)
                    g.block(x,4.16,-.83,.57,3.81,.58,WALNUT,'fence post')
                    g.roll(x,5.97,-.83,.51,.45,BUTTER,'tip',CHALK,5)
                for h in (3.72,5.36):
                    g.block(0,h,-.91,w,.47,.38,HONEY,'fence rail')


def coopers_vat(g, n, tall=False):
    # Segmented curved oak sides, with a lip thick enough to see from above.
    course=[(0,15.53),(.94,16.23),(4.2,16.74),(10.36,17.5),
            (16.,17.18),(20.6,16.49),(21.1,16.43),(21.72,16.64)]
    for i in range(n):
        a=(i+.019)*tau/n
        b=(i+.981)*tau/n
        rings=[]
        for h,r in course:
            rings.append([ray(theta)*radius+Y*h for theta,radius in
                          ((a,r-1.42),(a,r-.09),((a+b)*.5,r),(b,r-.09),(b,r-1.42))])
        tint=('bc6d2f','c67937','ec9c48','bf6c2b','e79850','ba6535')[(3*i+i//3)%6]
        g.piece(rings,lambda j,k,p: LIME if j==len(course)-1 else
                tone(tint,(.47,.91,1.,.88,.48)[k]),CHALK,'split oak stave')
    g.tiers([(0,min(h,20.26),0,r-1.14,r-1.14) for h,r in course[:-2]],n,
            '693531',detail='oak liner')
    bands=[(1.42,16.86),(5.42,17.51),(15.33,17.96),(19.71,17.3)]
    for k,(h,r) in enumerate(bands):
        g.collar(h,r,1.64,1.41,IRON if k%2 else JADE,'wrought barrel hoop',COPPER,n)
        if tall:
            g.collar(h+.47,r+.06,.21,.2,GILT,'brass hoop wire',COPPER,n)
        for i in range(0,n,2):
            a=(i+.5+k%2)*tau/n
            g.disk(ray(a)*r+Y*h,ray(a),.34,.34,.27,SUN,COPPER,'hoop nail',5)
    if tall:
        for i in range(8):
            a=tau*i/8
            with g.at(17.4*sin(a),10.32,17.4*cos(a),a,1.31):
                if i%2==0:
                    sheaf(g,0,0,0)
                else:
                    g.disk((0,0,0),Z,1.67,1.49,.74,BUTTER,CHALK,'bronze socket',9)
                    g.disk((0,0,.52),Z,1.02,.94,.69,WALNUT,CHALK,'tap',8)


def froth(g,center,radius,tint=FIZZ):
    x,y,z=center
    g.tiers([(x,y+radius*h,z,radius*r,radius*r) for h,r in
             ((-.64,.54),(.04,1.),(.69,.75),(.94,.25))],6,
            ['ffc754',tint,tint,'fffbc5'],CIDER,'bubbles',smooth=True)


def cider_bath(g):
    coopers_vat(g,32,True)
    level=21.41
    rings=[]
    n=54
    for j in range(17):
        points=[]
        r=15.65-j*.964
        for i in range(n):
            a=i*tau/n
            x,z=r*sin(a),r*cos(a)
            d=hypot(x-1.,z-7.3)
            h=.32*cos(2.16*d)+.21*sin(x*.64-z*.43)+.29*cos(a*4)*r/16.
            points.append((x,level+h,z))
        rings.append(points)
    # The bottom cap is flat and submerged in the lining.
    rings.insert(0,[(15.6*sin(i*tau/n),level-.92,15.6*cos(i*tau/n)) for i in range(n)])
    g.piece(rings,lambda j,i,p: blend(AMBER,BEESWAX,
            max(.08,min(1.,.38+.56*(p.y-level)))),CIDER,'pressed cider',smooth=True)
    for k in range(3):
        path=[]
        for i in range(18):
            a=i*.176+1.37
            r=5.13+k*2.88+.73*sin(a*2+k)
            path.append((1.14+r*sin(a),level+.61+.27*cos(a*5),7.3+r*cos(a)))
        g.tube(path,[.04+.28*sin(pi*i/17) for i in range(18)],FIZZ,CIDER,5,'foam crescent')
    for i in range(61):
        a=i*2.377
        r=2.74+(i*1.643)%5.97
        froth(g,(1.04+sin(a)*r,level+.76+.42*cos(i),7.3+cos(a)*r),.42+.53*(.5+.5*sin(5*i)))
    for i in range(11):
        a=tau*i/11
        path=[ray(a)*r+Y*h+V((1.,level,7.3)) for r,h in
              ((1.04,.44),(2.69,2.38),(4.2,4.6+1.24*cos(a*5)),(6.13,5.34+.65*sin(a*4)))]
        g.tube(path,[1.29,1.02,.59,.08],FLOW if i%3 else FIZZ,CIDER,6,'splash jet')
        froth(g,path[-1]+ray(a)*.82+Y*.56,.31+.16*cos(i*3.63))


def cascade(g):
    # A channel from the brass collecting bowl to a copper spout. The
    # stream wanders and narrows as it drops, revealing a second pale vein.
    for s in SIDES:
        g.brace3((s*4.72,49.57,-1.85),(s*4.72,46.67,12.44),2.94,.68,
                 TEAL,'collecting gutter',COPPER)
        g.tube([(s*4.74,51.1,-1.85),(s*4.74,48.21,12.57)],.41,SUN,COPPER,7,'lip')
    g.brace3((0,48.41,-1.89),(0,45.52,12.89),.92,10.16,GILT,'gutter tray',COPPER)
    g.brace3((0,49.61,-1.89),(0,46.62,12.81),1.49,8.83,FLOW,'cider trough',CIDER)
    g.block(0,45.47,12.49,10.72,1.13,1.15,TEAL,'gargoyle',COPPER)
    for x in (-4.14,-2.35,2.35,4.14):
        g.disk((x,45.48,13.12),Z,.38,.38,.24,SUN,COPPER,'lip boss',6)
    for jet in range(3):
        rings=[]
        count=18 if not jet else 7
        for k in range(28):
            t=k/27
            h=46.68-23.25*t*t
            center=V((t*t+.37*sin(8*t),h,12.23+4.9*(1.-(1.-t)**3)+.23*sin(5*t)))
            radius=4.03-1.62*t+.31*sin(13*t)
            normal=V((0,1.-t*2.66 if t<.37 else 0.,min(1.,t*3.07))).normalized()
            if jet:
                across=.59 if jet==1 else -.36
                center+=X*radius*(across+.11*sin(11*t))+normal*(.82+.78*t)
                radius=.31+.14*cos(9*t+jet)
            ring=[]
            for i in range(count):
                a=tau*i/count
                w=radius*(1.+.081*sin(5*a+11*t))
                depth=(.98+t*1.16) if not jet else radius*.86
                ring.append(center+X*(w*cos(a))+normal*(depth*sin(a)))
            rings.append(ring)
        g.piece(rings,lambda j,i,p: FIZZ if jet else blend(AMBER,BEESWAX,
                .58+.39*sin(i*2.1+j*.06)),CIDER,'golden pour',smooth=True)
    for i in range(12):
        h=28.64+i*1.35
        x=(3.34+.58*cos(i)+.037*i)*(-1 if i%2 else 1)
        z=16.27+.64*cos(i*2.4)
        g.tiers([(x,h-.38,z,.11,.13),(x,h,z,.39,.4),(x-.14,h+1.49,z,.031,.082)],
                6,BEESWAX,CIDER,'falling drop',smooth=True)


def screw(g):
    # A single unbroken helical thread wraps around the wooden spindle.
    g.tiers([(0,y,0,r,r) for y,r in ((2.,5.82),(8.,5.59),(39.94,5.59),(45.68,6.24))],
            20,WALNUT,detail='oak screw')
    helix=[]
    for i in range(193):
        a=i*tau/26.
        h=5.+i*.201
        helix.append([ray(a)*r+Y*(h+dy)
                      for dy,r in ((-1.88,5.28),(-.86,7.36),(-.28,7.94),
                                   (.37,7.94),(.88,7.36),(1.93,5.28))])
    g.piece(helix,lambda j,i,p: (BARK,WOOD,HONEY,SUN,OAK,BUTTER)[i],CHALK,
            'continuous helical spindle',smooth=True)
    for h in (3.66,43.4):
        g.roll(0,h-1.23,0,8.91,2.34,JADE,'screw nut',COPPER,16)
        g.collar(h,9.21,1.2,.84,GILT,'jack collar',COPPER,16)
    # A toothed brass crown takes the crank drive at the lower shoulder.
    for i in range(22):
        a=tau*i/22
        with g.at(8.91*sin(a),4.62,8.91*cos(a),a):
            g.block(0,0,0,1.1,2.22,2.68,GILT,'crown teeth',COPPER)


def drive_wheel(g):
    # Wheel in the XY plane. A cropped handle stands clear of the spokes.
    hub=V((0.,0.,0.))
    g.tube([hub-Z*8.65,hub+Z*3.2],1.45,WALNUT,CHALK,12,'drive shaft')
    for r,y,depth,color in ((3.63,-.27,1.13,IRON),(3.25,.94,.84,GILT),
                            (2.54,1.81,.49,WINE),(1.36,2.41,.78,SUN)):
        g.disk((0,0,y),Z,r,r,depth,color,COPPER,'crank nave',12)
    for j in range(12):
        a=j*tau/12
        path=[]
        for i in range(7):
            b=a+.22*sin(i*pi/6)
            path.append(V((cos(b),sin(b),0))*(2.42+i*1.29))
        g.tube(path,[1.08,.67,.45,.41,.51,.72,.84],HONEY,CHALK,7,'swept spoke')
        b=a+tau/12
        rings=[]
        for k in range(5):
            t=a+(b-a)*k/4
            rings.append([(r*cos(t),r*sin(t),z) for r,z in
                          ((9.34,-.64),(9.69,-.94),(10.91,-.94),(11.2,-.64),
                           (11.2,.73),(10.97,1.02),(9.61,1.02),(9.34,.68))])
        g.piece(rings,WINE if j%2 else LACQUER,CHALK,'rim segments')
        g.disk((10.25*cos(a),10.25*sin(a),1.04),Z,.41,.41,.33,SUN,COPPER,'rim bolt',7)
    for r in (9.52,11.):
        g.tube([(r*cos(i*tau/64),r*sin(i*tau/64),.89) for i in range(65)],
               .17,GILT,COPPER,5,'rim brass')
    g.tube([(0,-10.23,.92),(0,-10.23,3.),(0,-10.23,4.91)],
           [.72,.58,.8],WOOD,CHALK,8,'handle')
    g.disk((0,-10.23,4.88),Z,.83,.83,.61,SUN,COPPER,'handle cap',8)


def trestle(g):
    # The main oak frame carries the fruit cradle over the exposed screw.
    for s in SIDES:
        with g.at(s*22.64,0.,-7.51):
            for y,w,h,col in ((4.62,10.6,4.56,ASHLAR[2]),(7.24,9.14,1.56,ASHLAR[3]),
                              (28.46,6.07,42.49,WOOD),(45.36,7.72,2.78,HONEY),
                              (48.12,8.1,2.87,WALNUT),(50.54,9.32,2.27,GILT)):
                g.block(0,y,0,w,h,w*1.37,col,'press post')
            for h in (8.88,16.58,36.28,43.74):
                g.block(0,h,0.,6.58,1.37,8.65,JADE,'iron shoe',COPPER)
                for f in SIDES:
                    g.disk((0,h,4.42*f),f*Z,.55,.55,.29,SUN,COPPER,'square nut',5)
            for f in SIDES:
                g.brace3((0,2.71,f*13.),(0,24.,f*3.45),1.78,1.95,HONEY,'knee')
                g.block(f*2.31,26.49,4.29,.39,34.86,.43,HONEY,'moulded face')
            g.brace3((0,23.,-3.86),(-s*16.87,47.,-3.86),2.62,2.4,BARK,'jack arch')
            g.brace3((0,31.,3.86),(-s*13.64,47.,3.86),2.86,2.47,HONEY,'jack arch')
            lantern(g,0,45.47,7.)
            sheaf(g,0,26.31,4.31)
    for edge in (-13.4,-1.71):
        g.block(0,50.68,edge,55.41,5.52,4.51,WALNUT,'press yoke')
        for h in (48.6,52.79):
            g.block(0,h,edge,56.77,.67,4.91,HONEY,'carved edge')
        for i in (-3,-2,-1,1,2,3):
            g.block(i*7.84,50.68,edge,1.91,5.73,5.28,JADE,'iron binding',COPPER)
            for f in SIDES:
                g.disk((i*7.84,50.68,edge+f*2.61),f*Z,.81,.81,.55,GILT,COPPER,'square nut',5)
    with g.at(0,0,-7.81):
        screw(g)
        g.tiers([(0,h,1.51,r,r*.94) for h,r in
                 ((44.32,6.07),(45.54,9.45),(47.61,11.76),(50.54,13.1),
                  (52.38,14.51),(54.24,16.81),(55.48,17.81))],28,
                [WALNUT,IRON,JADE,TEAL,AQUA,TEAL,JADE],COPPER,'cider funnel')
    with g.at(0,0,-6.3):
        g.collar(55.63,17.62,1.49,1.42,SUN,'cradle rim')
        for i in range(28):
            a=tau*i/28
            path=[ray(a)*r+Y*h for r,h in ((11.43,48.33),(15.47,53.41),(17.71,55.34))]
            g.tube(path,[.61,.43,.26],GILT,COPPER,6,'cradle flute')
    with g.at(-24.41,31.27,4.72):
        drive_wheel(g)
    for s in SIDES:
        g.brace3((s*7.,48.,-.14),(s*4.76,45.68,12.01),.79,.7,WOOD,'spout corbel')


def ladder(g,a,b,width,count):
    a,b=V(a),V(b)
    up=(b-a).normalized()
    right=up.cross(Z).normalized()
    front=right.cross(up).normalized()
    for s in SIDES:
        g.brace3(a+right*width*.63*s,b+right*width*.41*s,.69,.79,HONEY,'orchard ladder')
        for d in (.069,.89):
            shoe=a.lerp(b,d)+right*width*(.63-.22*d)*s
            g.brace3(shoe-up*.61,shoe+up*.61,.75,.84,JADE,'ladder ferrule',COPPER)
    for i in range(count):
        d=(i+.84)/(count+.83)
        p=a.lerp(b,d)+front*.23
        off=right*width*(.63-.22*d)
        g.brace3(p-off,p+off,.51,.61,BUTTER,'rung')
        for s in SIDES:
            g.disk(p+off*s+front*.29,front,.12,.12,.124,GILT,COPPER,'pin',5)


def fruit_hoist(g):
    # A timber pivot, cantilever and stone counterweight on the far side
    # of the fruit press. The basket is suspended clear of the platform.
    g.tiers([(0,h,0,r,r) for h,r in
             ((2.51,6.09),(4.61,6.27),(7.84,5.11),(8.47,5.31),(9.26,4.17),
              (10.16,3.1),(46.64,2.65),(58.81,2.42),(65.,2.06),(69.45,.2))],12,
            [ASHLAR[0],ASHLAR[2],ASHLAR[3],WALNUT,HONEY,WOOD,HONEY,WALNUT,GILT,SUN],
            detail='timber derrick')
    for y,r in ((8.28,5.52),(11.,3.61),(14.51,3.51),(36.82,3.12),(46.55,3.25),
                (53.,3.14),(60.52,3.01),(64.17,2.69)):
        g.collar(y,r,.85,1.41,TEAL,'derrick ironwork',COPPER,12)
        for i in range(6):
            a=tau*i/6.
            g.disk(ray(a)*r+Y*y,ray(a),.33,.33,.25,SUN,COPPER,'bolt',5)
    g.disk((0,68.67,0),Y,1.17,1.17,1.3,SUN,COPPER,'hoist finial',9)
    for s in SIDES:
        g.brace3((0,15.,0.),(s*8.63,2.73,-2.84),2.43,1.84,HONEY,'heel brace')
        g.brace3((0,15.,0.),(s*5.04,2.73,9.44),2.76,1.85,WOOD,'heel brace')
        g.block(s*2.11,55.71,8.,2.02,3.81,44.25,WOOD,'cantilever')
        g.block(s*2.11,57.65,8.,2.36,.48,44.48,HONEY,'cantilever cap')
        g.brace3((s*1.34,36.11,0.),(s*2.11,54.24,21.82),2.09,1.93,HONEY,'knee brace')
        g.brace3((s*2.11,49.71,16.9),(s*2.11,54.6,14.13),1.03,.98,HONEY,'truss')
        g.tube([(s*2.21,56.17,-11.),(s*2.41,64.66,0.),(s*2.21,56.27,28.04)],
               .31,BEESWAX,CHALK,6,'stay cable')
        for j in range(5):
            g.block(s*2.11,55.8,j*9.2-10.45,2.47,4.43,1.27,TEAL,'cheek plate',COPPER)
            g.disk((s*3.36,55.74,j*9.2-10.45),s*X,.48,.48,.38,SUN,COPPER,'jib nut',6)
    g.block(0,51.61,-10.56,7.14,5.31,5.96,ASHLAR[1],'limestone counterweight')
    for s in SIDES:
        g.block(s*2.23,53.13,-10.56,.94,9.58,6.51,BARK,'cradle strap')
    for i in range(8):
        g.roll(0,45.17+i*.41,0,3.17,.33,BUTTER,'wound tow',CHALK,12)
    with g.at(0,0.,26.48):
        g.tube([(-3.71,55.68,0),(3.71,55.68,0)],.81,IRON,COPPER,9,'pulley pin')
        for s in SIDES:
            g.disk((s*3.71,55.68,0),s*X,1.48,1.48,.52,GILT,COPPER,'pulley hub',9)
        g.tube([(-.94,55.68,0),(.94,55.68,0)],3.82,TEAL,COPPER,16,'pulley')
        g.tube([(0,42.45,.13),(0,55.68,-3.91),(0,58.46,-2.95),
                (0,59.59,0),(0,58.46,2.97),(0,55.68,3.91),(0,42.45,.13)],
               .41,BUTTER,CHALK,7,'rope block')
        g.roll(0,41.38,.13,1.27,2.51,JADE,'hook',COPPER,9)
        for s in SIDES:
            for k in SIDES:
                g.tube([(0.,42.07,.13),(s*4.63,31.68,k*4.63)],.28,BUTTER,CHALK,6,'basket rope')
        with g.at(0,22.92,0.,0.,.424):
            coopers_vat(g,22)
        for j,(r,h,n,off) in enumerate(((4.7,32.53,10,.1),(1.76,32.81,4,.51),
                                        (3.14,34.64,7,.37),(0.,34.81,1,0.),
                                        (1.49,36.83,3,0.))):
            for i in range(n):
                a=i*tau/n+off
                picked(g,r*sin(a),h+.26*cos(a*3+j),r*cos(a),1.6+.12*cos(a*4),11*j+i)


def fruit_crate(g):
    for s in SIDES:
        for f in SIDES:
            g.block(s*6.04,2.06,f*3.87,.85,4.45,.84,HONEY,'box cleat')
        for j in range(3):
            g.block(0.,.67+j*1.37,s*4.12,12.46,1.17,.41,OAK if j%2 else HONEY,'crate board')
            g.block(s*6.18,.67+j*1.37,0.,.4,1.16,8.55,HONEY if j%2 else OAK,'crate board')
            for f in SIDES:
                g.disk((f*5.85,.67+j*1.37,s*4.38),s*Z,.16,.16,.12,BARK,CHALK,'nail',5)
    g.block(0,1.84,0,12.04,3.41,7.93,WALNUT,'crate')
    for k in range(3):
        for j in range(5-k%2):
            picked(g,(j-2)*2.25+1.12*(k%2),4.03+.47*sin(j+k),2.29*(k-1),
                   1.42+.17*cos(j*2+k),k*5+j)
    for i in range(3):
        picked(g,(i-1)*2.37,6.05,.84*cos(3.47*i),1.49,i)


def pennants(g,a,b,sag,count):
    a,b=V(a),V(b)
    def along(t):
        return a.lerp(b,t)-Y*(4.*t*(1.-t)*sag)
    g.tube([along(i/18) for i in range(19)],.091,BUTTER,CHALK,5,'festival rope')
    normal=(b-a).cross(Y).normalized()
    for i in range(count):
        start=along((i+.09)/count)
        end=along((i+.91)/count)
        point=(start+end)*.5-Y*2.66+normal*(.39+.46*sin(i*2.18))
        g.piece([[p+.056*normal*s for p in (start,end,point)] for s in SIDES],
                (TEAL,SUN,RED,LIME,JADE,BEESWAX,WINE)[i%7],CHALK,'festival flag')


def sculpt():
    g=Cooper('Pomona • orchard press and lifting basket')
    terrace(g)
    with g.at(-4,0,0):
        trestle(g)
        with g.at(0.,2.51,10.):
            cider_bath(g)
        cascade(g)
        with g.at(0,72.,-4.):
            red_apple(g)
    with g.at(32.24,0.,-10.64):
        fruit_hoist(g)
    ladder(g,(-38.12,2.62,20.27),(-27.46,27.54,8.03),5.28,13)
    ladder(g,(36.28,2.57,-24.7),(17.13,31.48,-12.44),5.49,16)
    with g.at(-31.94,2.53,13.41,-.38):
        fruit_crate(g)
    with g.at(24.34,2.53,19.65,.36):
        fruit_crate(g)
    for x,z,k in ((-38.63,-7.74,2.07),(-37.76,-14.53,2.36),(-36.11,-21.07,1.83),
                  (32.76,2.45,1.87),(38.3,5.37,1.79),(28.21,5.72,1.66)):
        with g.at(x,2.51-1.25*k,z,0,k):
            barrel(g,0.,0.)
    for x,z,k in ((-26.63,23.43,2.),(14.24,23.81,1.86),(37.48,-17.47,2.22)):
        with g.at(x,2.51-1.25*k,z,0.,k):
            crock(g,0,0,1.,TEAL)
    pennants(g,(-30.6,52.36,-.24),(-42.15,33.09,-8.54),2.79,9)
    g.roll(-42.15,2.38,-8.54,.41,31.69,HONEY,'festival post')
    g.disk((-42.15,33.92,-8.54),Y,.88,.88,.86,GILT,COPPER,'banner finial',9)
    pennants(g,(21.62,51.86,.08),(32.61,57.4,15.32),3.98,8)
    pennants(g,(19.31,52.22,-14.06),(31.03,63.81,-10.25),2.52,6)
    return g


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g=sculpt()
    obj=g.finish([material('Red sandstone, oak and painted timber',.77),
                  material('Wrought brass and copper',.39,.31),
                  material('Porch lanterns',.23,.06,(.65,.26,.057)),
                  material('Polished apple skin and pips',.28,.02),
                  material('Fresh amber cider and foam',.27,0.,(.073,.027,.002))],
                 release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    path=OUT/'press.glb'
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'press.blend'))=={'FINISHED'}
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts),
           'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print('PASS Pomona',stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)


if __name__=='__main__':
    build()
