"""The twin lotuses, Island Eight. A garden to be read from the air.

Place at the isle centre with its +31° yaw. The pools' own +38° turn aligns
the connecting channel across the approach. All distances in local Godot metres.
Export with tools/world_tour_blender.ps1 -Model whale_pools.
"""
import json
from math import sin, cos, tau, pi, sqrt, radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, blend, tone, material
from meadow_bakery import Mason
from whale_garden import (STONE, METAL, CRYSTAL, CREAM, WHITE, SAND, BUFF, AMBER,
                          SUN, BRONZE, FIRE, AZURE, TURQUOISE, TURQUOISE_LIT,
                          TEAL, BLOSSOM, ROSE, SIDES)
from tour_paint import painted_glb

ART=ROOT/'godot/art/whale'
QA=ROOT/'artifacts/grand-prix/world-tour/qa/whale_pools'
LEAVES, FOAM, WATER=range(3,6)
PINE, SAGE, MOSS, LIME='144d34','61ae43','217249','b0d638'
PINK, PURPLE='f35192','8864de'
MILK, ICE, CYAN, JADE, SEA, COBALT='e0ffeb','8aece9','27dce8','008f96','076796','085486'
ROT=radians(38.)
DECK=2.19
WET=3.21


def wind(a):
    return V((cos(a),0,sin(a)))


def edge(a,k=1.):
    # Inset the lip beneath the entries to keep the lower flights exposed.
    if k>.827 and abs(sin(a-.992))<.109:
        k=.827+(k-.827)*.30
    return V((61.*cos(a)*k,0,51.*sin(a)*k))


def tessera(g,p,q,r,s,colour,detail='cut mosaic'):
    g.piece([[v-Y*h for v in (p,q,r,s)] for h in (.09,0.)],colour,STONE,detail)


def knot(g,x,y,z,k,n,shade):
    """Inlaid compass rose. Each arrowhead has two sloping facets."""
    with g.at(x,y,z,0.,k):
        g.roll(0,-.11,0,1.03,.13,BRONZE,'medallion',METAL,n*3)
        g.roll(0,.012,0,.91,.045,shade,'enamel',STONE,n*3)
        for i in range(n):
            a=tau*i/n
            tip=wind(a)*(.91 if i%2 else .71)+Y*.083
            feet=wind(a)*.11+Y*.126
            for side in SIDES:
                near=wind(a+side*pi/n)*.34+Y*.071
                g.piece([[p+Y*h for p in (feet,tip,near)] for h in (-.19,0.)],
                        SUN if side<0 else WHITE,METAL,'compass facet')
        g.disk(Y*.11,Y,.17,.17,.13,TURQUOISE_LIT,CRYSTAL,'compass heart',7)


def foundation(g):
    count=84
    rim=[(-1.76,.966),(.44,1.),(.8,1.),(1.21,.987),(1.66,.994),(2.04,.971),(DECK,.967)]
    g.piece([[edge(tau*j/count,k)+Y*h for j in range(count)] for h,k in rim],
            lambda j,i,p:(BRONZE,BUFF,CREAM,SAND,AMBER,BUFF,CREAM)[j],
            STONE,'stacked sandstone lip')
    # Bands of lozenges and little sunlit arrowheads run around the garden.
    for i in range(count):
        a=i*tau/count
        b=(i+1)*tau/count
        mid=(a+b)*.5
        for line in range(3):
            k=.827+line*.044
            colour=((TEAL,AZURE),(WHITE,BUFF),(TURQUOISE,TEAL))[line][i%2]
            tessera(g,edge(a+.001,k)+Y*2.218,edge(a+.001,k+.041)+Y*2.218,
                    edge(b-.001,k+.041)+Y*2.218,edge(b-.001,k)+Y*2.218,colour)
        tessera(g,edge(a+.008,.893)+Y*2.247,edge(mid,.833)+Y*2.247,
                edge(b-.008,.893)+Y*2.247,edge(mid,.949)+Y*2.247,
                SUN if i%2 else CYAN,'inlaid diamond')
    for k in (.818,.964):
        g.tube([edge(tau*j/count,k)+Y*2.26 for j in range(count+1)],
               .17,AMBER,METAL,4,'brass inlay')


def blossom(g,p,r,color):
    # A low-poly folded flower with five peaks, intended for overhead views.
    g.piece([[p+r*(wind(i*tau/10)*w*(.7 if i%2 else 1.)+Y*(h+(.16 if i%2==0 else 0.)))
              for i in range(10)] for w,h in ((.31,-.37),(1.,.21),(.42,.17))],
            lambda j,i,pt: color if j<2 else SUN,LEAVES,'dwarf flowers')


def parterre(g):
    # The two short sides of the oval are open to the radial flights of steps.
    # The aggregate pattern is cut into stepped blocks instead of garden balls.
    for n in range(14):
        lo,hi=(n+.067)*tau/14,(n+.933)*tau/14
        if n%7==2:
            lo+=.18
        h=2.09+.49*cos(n*3.17)
        rings=[]
        for j in range(10):
            a=lo+(hi-lo)*j/9
            rings.append([edge(a,k)+Y*(DECK+u*h) for k,u in
                          ((.935,-.1),(.983,-.1),(.988,.72),(.977,1.),(.941,1.),(.931,.71))])
        g.piece(rings,lambda j,i,p: (PINE,MOSS,MOSS,LIME,SAGE,PINE)[i],LEAVES,'clipped box')
        for j in range(3):
            a=lo+(hi-lo)*(.18+.31*j)
            blossom(g,edge(a,.962)+Y*(DECK+h+.061),.84 if j==1 else .63,
                    (FIRE,WHITE,ROSE,PINK,PURPLE)[(n+j)%5])


def flowerbed(g,kind):
    # Paired paisley knots flank the upper and lower stair landings.
    for s in SIDES:
        path=[]
        for i in range(20):
            t=i/19
            a=t*pi*1.92-.62
            r=8.62-6.21*t
            path.append(V((s*(11.67+r*cos(a)),2.42,34.21+r*sin(a))))
        g.tube(path,1.89,JADE if kind==1 else PINE,LEAVES,7,'formal hedge')
        g.tube([p+Y*.77 for p in path],1.31,SAGE,LEAVES,6,'new growth')
        for i in (1,3,5,7,9,12,15,17):
            blossom(g,path[i]+Y*2.,.87,(ROSE,WHITE,PURPLE,FIRE)[i%4])
        knot(g,s*11.66,2.24,34.21,2.71,8,AZURE)
    knot(g,0,2.22,34.36,4.91,12,JADE if kind>0 else COBALT)


def basin_edge(a,kind):
    phase=.44 if kind<0 else -.91
    petals=7 if kind<0 else 9
    lobe=((1.+cos(a*petals+phase))*.5)**.83
    return 17.26+2.21*lobe+.23*sin(a*3+.1)


def shore(a,kind,dr=0.):
    return wind(a)*(basin_edge(a,kind)+dr)


def step_rim(g,kind):
    n=112 if kind<0 else 126
    profile=[(-.42,2.28),(-.17,3.21),(-.18,3.88),(.11,4.32),(.79,4.32),(1.01,4.06),
             (1.13,3.61),(1.87,3.59),(2.06,3.21),(2.87,3.21),(3.06,2.82),
             (3.68,2.79),(3.86,2.16)]
    colours=(COBALT,SEA,ICE,WHITE,BUFF,SAND,TEAL,TURQUOISE,AMBER,WHITE,BUFF,CREAM,SAND)
    # A complete annulus leaves the water aperture open. The join faces
    # the little inlet under the crossing.
    g.piece([[shore(a,kind,r)+Y*h for r,h in profile]
             for a in ((tau-.0002)*j/n for j in range(n+1))],
            lambda j,i,p:tone(colours[i],1. if i!=7 else (.7+.3*(j%2))),
            STONE,'scalloped pool edge')
    for r,h,colour in ((.14,4.37,AMBER),(1.76,3.63,SUN)):
        g.tube([shore(i*tau/n,kind,r)+Y*h for i in range(n+1)],.138,colour,METAL,4,'gilded rim')
    for j in range(0,n,2):
        a,b=(j+.13)*tau/n,(j+1.92)*tau/n
        tessera(g,shore(a,kind,2.14)+Y*3.239,shore(b,kind,2.14)+Y*3.239,
                shore(b,kind,2.81)+Y*3.239,shore(a,kind,2.81)+Y*3.239,
                AZURE if j%4 else TURQUOISE,'lapis inlay')
    for i in range(7 if kind<0 else 9):
        angle=(tau*i-(.44 if kind<0 else -.91))/(7 if kind<0 else 9)
        p=shore(angle,kind,1.62)
        knot(g,p.x,3.63,p.z,1.02,6,AZURE)


def height(x,z,kind):
    # Freeze wave crests around each fountain. This is relief geometry, not
    # an opaque plane that could cap or intersect the stepped stone lip.
    return WET+.14*cos(1.76*sqrt(x*x+z*z)+kind*.54)+.083*sin(1.35*x+.83*z)+.059*cos(1.17*z-x*.51)


def surface(g,kind):
    n=84 if kind<0 else 90
    circles=[[shore(tau*i/n,kind,-.06)+Y*2.78 for i in range(n)]]
    for j in range(18):
        course=[]
        for i in range(n):
            p=shore(tau*i/n,kind,-.089)*(1.-j*.057)
            p.y=height(p.x,p.z,kind)
            course.append(p)
        circles.append(course)
    def caustic(j,i,p):
        reflex=sin(3.11*i+.92*j)+cos(i*.41-j*.86)+sin(j*.78+i*.94)
        gain=min(.98,max(.08,.61+.23*reflex))
        if j==0:return COBALT
        if j==1:return ICE
        return blend(COBALT if kind<0 else SEA,CYAN if kind<0 else '08e1d8',gain)
    g.piece(circles,caustic,WATER,'rippled blue water',smooth=True)
    # Short refracted lines curve into a net around the reflected centre.
    for j in range(3):
        for i in range(14):
            if (i+3*j)%7==1:continue
            a=(i+j*.44+kind*.11)*tau/14
            r=6.48+3.17*j+1.62*sin(i*3.35+j)
            line=[]
            for k in range(6):
                p=wind(a+.057*k)*(r+.52*sin(i+1.14*k))
                p.y=height(p.x,p.z,kind)+.141
                line.append(p)
            g.tube(line,[.037,.08,.11,.138,.093,.021],ICE if i%3 else MILK,FOAM,4,'refracted light')


def lily_pad(g,p,k,angle):
    with g.at(p.x,p.y,p.z,angle,k):
        poly=[V((.1,0.,0.))]+[wind(.21+i*(tau-.42)/12) for i in range(13)]
        g.piece([[q+Y*h for q in poly] for h in (-.11,.03)],
                lambda j,i,pt: MOSS if not j else blend(SAGE,LIME,.49+.37*cos(i)),LEAVES,'pad')
        for j in (1,4,7,10,13):
            g.tube([Y*.069,poly[j]*.95+Y*.069],[.029,.008],LIME,LEAVES,4,'vein')


def lotus(g,p,k,shade):
    with g.at(p.x,p.y,p.z,0.,k):
        for n,d,reach,y0 in ((9,2.27,1.21,.06),(6,1.46,1.86,.31)):
            for i in range(n):
                v=wind(i*tau/n+n*.413)
                cross=Y.cross(v)
                rings=[]
                for j in range(6):
                    u=j/5
                    c=v*(d*(.09+.91*u))+Y*(y0+u**1.74*reach)
                    r=.082+.66*sin(u*pi)
                    rings.append([c+cross*r*w+Y*h*r for w,h in
                                  ((-1,.25),(0,0),(1,.25),(.91,.02),(0,-.32),(-.91,.02))])
                g.piece(rings,lambda j,vv,pt:blend(shade,BLOSSOM if n==9 else WHITE,j/5),
                        LEAVES,'cup-shaped lotus petal')
        g.tiers([(0,h,0,w,w) for h,w in ((.08,.91),(.94,.81),(1.16,.54))],
                8,[AMBER,SUN,WHITE],METAL,'seed head')
        for j in range(6):
            g.disk(wind(j*tau/6)*.44+Y*1.17,Y,.14,.12,.12,AMBER,METAL,'seed',5)


def fish(g):
    # A gilded koi rises from a scrolled tail to an open, trumpet-like mouth.
    # Outstretched pectoral fins read from above, and the mouth feeds the jet.
    body=[(0,.06,-2.64,.69,.81),(-.22,.63,-2.11,.89,1.23),(-.49,1.43,-1.82,1.31,1.52),
          (-.67,2.43,-1.62,1.76,1.92),(-.81,3.73,-1.29,2.14,2.04),(-.69,4.96,-.91,2.34,2.08),
          (-.51,6.12,-.38,2.24,1.85),(-.22,7.16,.19,1.85,1.67),
          (-.03,8.19,.67,1.32,1.21),(0,8.67,.93,.91,.83)]
    g.tiers(body,14,[BRONZE,AMBER,SUN,AMBER,BUFF,SUN,AMBER,SUN,BUFF,AMBER],
            METAL,'gilded koi',smooth=True)
    g.tiers([(0,8.46,.84,.92,.79),(0,8.91,.96,1.13,.92),(0,9.04,.97,.74,.59)],
            12,[BRONZE,SUN,CREAM],METAL,'open mouth')
    g.disk((0,9.05,.97),Y,.61,.49,.061,TEAL,STONE,'spout',10)
    for s in SIDES:
        # Bulging eyes, iris rings and cheek inlays.
        eye=V((-.29+s*1.84,6.96,.33))
        normal=(s*X+Y*.36+Z*.21).normalized()
        for r,offset,material_id,tint in ((.71,0.,METAL,BRONZE),(.58,.18,METAL,WHITE),
                                          (.46,.39,STONE,AZURE),(.23,.53,CRYSTAL,ICE)):
            g.disk(eye+normal*offset,normal,r,r,.25,tint,material_id,'opal eye',7)
        g.tube([(-.11+s*.71,8.31,1.44),(s*1.39,7.85,1.84),
                (s*2.49,7.34,1.74),(s*3.34,7.93,1.58),(s*3.09,8.81,1.52)],
               [.14,.15,.12,.091,.028],AMBER,METAL,6,'whisker')
        # Raised plumes, twisted outwards from the body and raked back.
        for j in range(4):
            tip=V((s*(3.76+.41*j),4.91-j*.26,-3.31-j*.53))
            g.tube([(-.68+s*1.41,4.89,.13),(-.57+s*(2.39+j*.41),5.29,-.23),
                    tip+V((s*.17,.61,1.67)),tip],[.23,.54,.42,.061],
                   SUN if j%2 else BRONZE,METAL,6,'pectoral fin',wide=1.43)
        for j in range(4):
            g.tube([(.07,.37,-2.46),(s*.87,1.3,-3.49),(s*(1.61+.29*j),1.58+j*.19,-4.36),
                    (s*(2.86+.46*j),2.66+j*.61,-4.91-j*.33)],
                   [.24,.59,.41,.031],AMBER if j%2 else SUN,METAL,6,'split tail')
    for k in range(3,7):
        x,y,z,w,d=body[k]
        for j in range(6):
            a=tau*(j+.5*(k%2))/6
            v=wind(a)
            q=V((x+w*v.x,y,z+d*v.z))
            cross=Y.cross(v)
            g.tube([q+cross*t+Y*h+v*.09 for t,h in
                    ((-.71,.16),(-.46,-.23),(0.,-.41),(.46,-.23),(.71,.16))],
                   .089,BRONZE,METAL,4,'raised scale')
    for j in range(5):
        v=V(body[j+1][:3])-Z*body[j+1][4]
        g.tube([v+Z*.29,v-Y*.13-Z*.98,v+Y*.47-Z*1.72],
               [.19,.41,.036],BRONZE if j%2 else SUN,METAL,5,'dorsal fin')


def splash(g,p,radius,seed):
    for j in range(9):
        a=tau*j/9+seed
        v=wind(a)
        u=radius*(.94+.17*cos(a*3.25))
        g.tube([p-Y*.17,p+v*.51*u+Y*.87*u,p+v*u+Y*(u*.79)],
               [.34,.21,.043],MILK,FOAM,5,'foam horn')
        g.disk(p+v*u*1.14+Y*u*1.06,Y,.19,.17,.23,ICE,FOAM,'droplet',5)
    for j in range(2):
        path=[p+wind(i*tau/22)*(radius*(1.68+.46*j+.08*sin(1.78*i))) for i in range(23)]
        g.tube(path,.13 if j==0 else .068,ICE if j==0 else CYAN,FOAM,4,'ripple')


def jet(g,source,target,peak,radius):
    path=[]
    for j in range(20):
        t=j/19.
        path.append(source.lerp(target,t)+Y*(peak*4*t*(1.-t)))
    g.tube(path,[radius*(1.-.61*j/19) for j in range(20)],
           TURQUOISE_LIT,WATER,7,'parabolic spray')
    g.tube([q+X*radius*.46+Z*radius*.29 for q in path],
           [radius*.34*(1.-.71*j/19) for j in range(20)],MILK,FOAM,4,'spray highlight')
    for j in range(10,19,2):
        g.disk(path[j]+wind(j*2.51)*radius*1.51,Y,.17,.17,.29,ICE,FOAM,'droplet',5)
    splash(g,target+Y*.38,1.14,peak)


def fountain(g,kind):
    # The two basins have a different rhythm. Two returning koi cross their
    # silvery water jets, while the other high central spout splits in three.
    g.tiers([(0,y,0,r,r) for y,r in ((3.11,5.61),(3.6,5.31),(4.06,4.71),(4.77,3.87),
             (5.29,4.07),(5.49,3.87))],18,[AZURE,TEAL,TURQUOISE,CREAM,SAND,WHITE],
            detail='fountain plinth')
    for j in range(10):
        a=j*tau/10
        g.tube([wind(a)*3.2+Y*4.,wind(a)*4.64+Y*4.74,wind(a)*5.4+Y*5.92],
               [.21,.91,.061],SUN if j%2 else AMBER,METAL,6,'basin lip',wide=1.42)
    if kind<0:
        for s in SIDES:
            with g.at(s*2.17,5.21,0,-s*pi/2,.71):
                fish(g)
            origin=V((s*(2.17-.97*.71),5.21+9.*.71,0))
            jet(g,origin,V((-s*9.43,WET,-s*5.33)),6.33+s*.87,.54)
    else:
        with g.at(0,5.24,0,-.46,1.03):
            fish(g)
        origin=V((-.45,14.47,.91))
        for i in range(3):
            jet(g,origin,wind(i*tau/3+.04)*11.85+Y*WET,5.12+.86*i,.37)


def bowl(g,kind):
    step_rim(g,kind)
    surface(g,kind)
    fountain(g,kind)
    for i,(a,d) in enumerate(((1.51,13.33),(2.82,14.16),(5.03,12.36))):
        angle=a*kind+.22
        p=wind(angle)*d+Y*3.61
        for j in range(4):
            adj=wind(angle+.87*(j-1.52))*2.33
            lily_pad(g,p+adj+Y*(j*.026),1.67+.24*sin(i+j),angle+1.26*j)
        lotus(g,p,.92+.27*cos(i*2.34),PINK if (i+kind)%2 else PURPLE)


def stair(g):
    # Alternating stone treads, centered on the compass roses between hedges.
    for i in range(8):
        g.block(0,2.06+i*.224,24.76-i*.94,9.02+.24*i,.67,1.16,
                WHITE if i%2 else BUFF,'processional stair')
        g.block(0,2.34+i*.224,25.26-i*.94,8.93+.24*i,.09,.19,BRONZE,'tread inlay',METAL)
    # The final steps project just beyond the stone lip onto the grass.
    g.block(0,1.1,47.87,10.3,2.23,2.8,CREAM,'landing')
    for i in range(6):
        height=2.245-i*.36
        g.block(0,height*.5-.04,49.09+i*.86,9.67-.2*i,height+.08,1.,CREAM,'garden flight')
    for side in SIDES:
        for z in (25.14,44.31):
            with g.at(side*5.06,0,z):
                g.tiers([(0,h,0,r,r) for h,r in
                         ((2.,1.59),(2.61,1.43),(3.27,1.14),(5.39,.61),(6.23,1.03),(6.59,1.12))],
                        7,[SAND,WHITE,BUFF,CREAM,BRONZE,SUN],detail='garden lantern')
                g.tiers([(0,h,0,r,r) for h,r in
                         ((6.57,.54),(7.23,1.13),(8.27,.71),(9.58,.04))],
                        7,[TEAL,CYAN,ICE,WHITE],CRYSTAL,'lotus flame')
                for i in range(5):
                    v=wind(i*tau/5)
                    g.tube([Y*6.35,v*1.11+Y*6.97,v*1.56+Y*7.79],
                           [.27,.53,.043],SUN,METAL,5,'gilt petals')


def crossing(g):
    def rise(t):
        return 4.04+3.73*sin(pi*t)**1.47
    def station(t):
        return V((0,rise(t),-18.61+37.22*t))
    # A narrow rill joins the two bowls under the middle of the bridge.
    g.tiers([(0,y,0,10.44,d) for y,d in ((2.08,4.39),(3.44,4.02))],18,
            [TEAL,CYAN],WATER,'channel')
    for s in SIDES:
        g.block(0,2.81,4.03*s,19.33,1.37,.78,WHITE,'channel stone')
        g.block(0,3.63,4.03*s,19.33,.36,.95,SUN,'channel belt',METAL)
    path=[station(i/24) for i in range(25)]
    g.piece([[p+V((x,h,0)) for x,h in ((-5.03,0),(5.03,0),(5.19,-.28),(5.01,-.72),
             (4.71,-1.11),(-4.71,-1.11),(-5.01,-.72),(-5.19,-.28))] for p in path],
            lambda j,i,p:(CREAM,WHITE,AMBER,TEAL,BUFF,SAND,TEAL,SUN)[i],STONE,'moon crossing')
    for i in range(24):
        p,q=path[i],path[i+1]
        for side in SIDES:
            tessera(g,p+X*(2.31*side)+Y*.071,q+X*(2.31*side)+Y*.071,
                    q+X*(3.51*side)+Y*.071,p+X*(3.51*side)+Y*.071,
                    TURQUOISE if i%2 else AZURE,'bridge inlay')
        if i<10 or i>13:
            tessera(g,p+Y*.09,p.lerp(q,.5)+X*1.64+Y*.09,q+Y*.09,
                    p.lerp(q,.5)-X*1.64+Y*.09,AMBER if i%2 else WHITE,'tread lozenge')
    for s in SIDES:
        for i in range(0,25,2):
            p=path[i]+X*4.69*s
            g.roll(p.x,p.y,p.z,.29,2.67,CREAM,'baluster',STONE,5)
            if not i%4:
                g.disk(p+Y*2.78,Y,.57,.58,.57,AMBER,METAL,'gilt ball',6)
            if i in (0,4,20,24):
                g.roll(p.x,2.,p.z,.61,p.y-1.94,BUFF,'arch pier',STONE,7)
        for h,r,shade in ((.9,.18,WHITE),(2.46,.29,SUN)):
            g.tube([p+X*(4.69*s)+Y*h for p in path],r,shade,METAL,5,'bronze rail')
        g.tube([p+X*(4.76*s)-Y*(.89+2.09*((i-12)/12)**2) for i,p in enumerate(path)],
               .52,TEAL,STONE,6,'bowed arch')
        # Hand-cut leaf ornaments follow the arch and leave the centre open.
        for i in range(1,24,2):
            p=path[i]+X*4.69*s
            for j in SIDES:
                g.tube([p+Y*.91,p+Z*.88*j+Y*1.44,p+Y*2.41],
                       [.09,.22,.07],AMBER,METAL,4,'gilt leaf')
    knot(g,0,7.85,0.,2.77,10,AZURE)


def sculpt():
    g=Mason('The Echo Pools • seventh and ninth lotus')
    foundation(g)
    parterre(g)
    with g.at(0.,0.,0.,ROT):
        for kind in SIDES:
            with g.at(kind*24.21,0.,kind*1.69):
                bowl(g,kind)
            with g.at(0.,0.,0.,pi if kind<0 else 0.):
                flowerbed(g,kind)
                stair(g)
        crossing(g)
    return g


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g=sculpt()
    obj=g.finish([material('Sandstone, ivory and enamel mosaic',.69),
                  material('Antique gold leaf',.32,.39),
                  material('Jade opal',.24,.04,(.014,.22,.28)),
                  material('Garden foliage',.81),
                  material('Sun caustics',.19,.08,(.31,.79,.98)),
                  material('Reflected sky',.13,.14,(.006,.129,.17))],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    radius=max(sqrt((p.co.x/83.)**2+(p.co.y/70.)**2) for p in obj.data.vertices)
    path=ART/'pools.glb'
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'pools.blend'))=={'FINISHED'}
    audit={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts),'max_normalized_radius':radius,
           'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('Echo Pools',audit['triangles'],'triangles',radius,audit['min'],audit['max'],flush=True)
    assert radius<=.765 and audit['max'][1]<=23. and audit['triangles']<=85000
    print('PASS Echo Pools, island eight',flush=True)


if __name__=='__main__':
    build()
