"""The astronomers' bazaar of Star Sand, in local Godot metres, +Z front.

Run with tools/world_tour_blender.ps1 -Model dunes_market. The terrace,
roadside caravan court and windcatcher have individual ground-level pivots.
"""
import json
from math import cos, sin, pi, tau, tan
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import frost_village as g
from frost_village import Frame, face, join
from falls_hamlet import geometry_audit

ART = g.ROOT / 'godot/art/dunes'
QA = g.ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_market'

IVORY, MILK, SUNSTONE, OCHRE = 'FFDEB0', 'FFF1CE', 'EAB282', 'C78560'
CLAY, WINE, CEDAR, DUSK = 'AD6249', '833D3D', '603132', '271F3B'
COPPER, ROSE, BRASS, GOLD, GILT = 'B6573B', 'E68558', 'CF7835', 'FFB93F', 'FFE593'
LAPIS, ENAMEL, JADE = '233472', '087684', '32C4BC'
SAFFRON, HONEY = 'FFAB22', 'FFE690'
SEA = ('058D9E', '06A0AC', '0B6273')
DATES = ('BB374A', 'E14F47', '88243F')
INDIGO = ('3E4D9B', '5661AF', '313B72')
HEM = 'FFD26B'
FRONDS = ('24553E','3D743E','77A449','A8BE52')


def terrace(f, w, d, bottom, top, color, cut=1.0, taper=0.):
    """Clipped sandstone corners and a battered foot below the plaster."""
    def course(y, lip):
        a, b = w/2+lip, d/2+lip
        return [f.v(x,y,z) for x,z in ((a-cut,b),(a,b-cut),(a,cut-b),(a-cut,-b),
                                       (cut-a,-b),(-a,cut-b),(-a,b-cut),(cut-a,b))]
    lo, hi = course(bottom,taper), course(top,0.)
    face(lo[::-1], CLAY)
    join(lo,hi,color)
    face(hi,SUNSTONE)


def star(f, r, color=GILT):
    # Turn the long cardinal rays into a compass rose.
    radii = [1., .25, .66, .25]*4
    f.prism([(r*k*cos(i*pi/8), r*k*sin(i*pi/8)) for i,k in enumerate(radii)],
            -.035*r,.043*r,color,BRASS)


def lancet(radius, spring):
    # Two lobes meet at a point above the springing line.
    arc = [(.00,1.23),(.39,.98),(.72,.72),(.92,.4),(1.,0.)]
    return [(s*x*radius,spring+y*radius) for s in (-1,1)
            for x,y in (arc[:0:-1] if s<0 else arc)]


def window(f, w, h, lit=False, tracery=False):
    r, spring = w*.5, h-w*.615
    for scale, z, paint in [(1.18,.19,IVORY),(1.05,.33,CEDAR),
                            (.89,.41,HONEY if lit else DUSK)]:
        a = scale*r
        f.prism([(-a,0.)]+lancet(a,spring)+[(a,0.)], -.08,z,paint,
                OCHRE if scale>1 else BRASS)
    f.box(0,0,.28,w*1.36,.14*w,.94,IVORY,SUNSTONE)
    if tracery:
        for side in (-1,1):
            f.beam((side*.6*r,0),(side*.6*r,spring+.37*r),r*.076,.46,.13,BRASS)
            f.beam((0,spring+.79*r),(side*.8*r,spring-.12*r),.094*r,.46,.14,CEDAR)
            f.beam((side*.8*r,spring-.12*r),(0,spring-.97*r),.094*r,.46,.14,CEDAR)
            f.beam((0,spring-.97*r),(side*.8*r,spring-1.79*r),.094*r,.46,.14,CEDAR)
        star(f.offset(y=spring-.12*r,z=.55),.39*r,GOLD)


def arcade(f, span, h, thick, detailed=False, first=True):
    """A through-opening with a standing arch and ashlar spandrels."""
    r = span*.422
    spring = h-1.75*r
    path = lancet(r,spring)
    outside = lancet(1.26*r,spring)
    # Adjacent bays share one pier. Closed galleries already have the first.
    for side in ((-1,1) if first else (1,)):
        x = side*span*.5
        f.lathe(8,(0,r*.24),[(.12*h,r*.24,SUNSTONE),(.15*h,r*.17,IVORY),
                              (spring*.79,r*.132,IVORY),(spring*.85,r*.19,GOLD),
                              (spring*.9,r*.2,IVORY),(spring,r*.25,MILK)],x=x)
        f.box(x,spring,.0,.55*r,.12*r,thick*1.18,IVORY)
    for side in (-1,1):
        outline = [(0,h),(span*.5,h),(span*.5,spring)]
        outline.extend(path[4:][::-1])
        f.prism([(side*a,b) for a,b in outline],-thick*.5,thick*.5,SUNSTONE,IVORY)
    for k in range(len(path)-1):
        section = [path[k],outside[k],outside[k+1],path[k+1]]
        f.prism(section,-thick*.56,thick*.56,(MILK,IVORY)[k%2],OCHRE)
        if detailed:
            f.beam(path[k],path[k+1],r*.078,.59*thick,.12*thick,GOLD,BRASS)
            f.beam(outside[k],outside[k+1],r*.05,.584*thick,.11*thick,BRASS)
    if detailed:
        for s in (-1,1):
            star(f.offset(s*.83*r,h-.44*r,.59*thick),.26*r,GOLD)


def dome(f,r,rich=False):
    """Ribbed copper cap. The golden meridians follow the curved crown."""
    sections = [(-.15,.93),(-.111,1.016),(-.045,1.026),(0,.984),
                (.151,.972),(.325,.919),(.477,.833),(.62,.7),
                (.744,.53),(.833,.33),(.888,.12),(.905,.049)]
    n = 16 if rich else 10
    blush = [COPPER,ROSE,'CE634C','E68A60','B95342','EC8359']
    f.lathe(n*3,(r*sections[0][0],r*sections[0][1]),
            [(y*r,x*r,[BRASS,GOLD,BRASS][i] if i<3 else blush)
             for i,(y,x) in enumerate(sections[1:])])
    for i in range(n):
        meridian = f.offset(yaw=i*tau/n-pi*.5)
        for (y,x),(yy,xx) in zip(sections[3:],sections[4:]):
            meridian.beam((r*x,r*y),(r*xx,r*yy),.024*r,0,.022*r,GOLD,BRASS)
        if rich:
            side = f.offset(yaw=(i+.5)*tau/n)
            star(side.offset(y=r*.113,z=r*.98),.061*r)
            for s in (-1,1):
                side.box(s*.11*r,.081*r,r*.974,.017*r,.018*r,.012*r,GOLD)
    f.lathe(12,(.88*r,.13*r),[(.95*r,.14*r,BRASS),(.99*r,.07*r,GOLD),
                               (1.06*r,.103*r,BRASS),(1.14*r,.052*r,GOLD),
                               (1.22*r,.012*r,GILT)])


def silk(f, length, width, paint=SEA, hanging=False):
    # Double-sided dyed panels. The hem and compass bend with the same folds.
    def point(t,u,bias=0.):
        flutter = sin(8.8*t+1.25*u)*t
        if hanging:
            x = width*(u+.72*t*t)
            y = -length*t+width*(.15*flutter-.32*abs(u)*t**5)
            z = width*(.27+1.12*t+.3*sin(4.6*t+u)+.29*flutter)
        else:
            x = length*t
            y = width*(u-.29*sin(pi*t)-.38*t+.12*flutter-.34*abs(u)*t**5)
            z = width*(.49*flutter+.21*sin(t*4.4+u))
        return f.v(x,y,z+bias)
    cols = [-.5,-.474,-.442,-.389,-.18,0.,.18,.389,.442,.474,.5]
    rows = [[point(t/20,u) for u in cols] for t in range(21)]
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        for j in range(len(a)-1):
            shade = HEM if j in (1,8) or i==18 else paint[(j+i//4)%2]
            if j in (0,9):
                shade = paint[2]
            face([a[j],b[j],b[j+1],a[j+1]],shade)
    center = point(.313,0,.05)
    rim = []
    for i,r in enumerate([.343,.081,.207,.081]*4):
        rim.append(point(.313+r*cos(i*pi/8)*width/length,r*sin(i*pi/8),.065))
    for i,p in enumerate(rim):
        face([center,rim[i-1],p],HEM)


def pennant(f, h, length, width, paint=SEA):
    f.lathe(8,(0,.43),[(.09*h,.54,BRASS),(.17*h,.25,GOLD),
                        (.95*h,.146,BRASS),(.963*h,.48,GOLD),(h,.046,GILT)])
    silk(f.offset(y=h-width*.57-1.),length,width,paint)


def orrery(f, r):
    # Brass ecliptic, inclined equator, meridian and the brass counterweight.
    for yaw, tilt, flat in [(0,.28,.32),(.21,1.13,.83),(1.21,-.27,1.)]:
        frame = f.offset(yaw=yaw)
        def orbit(a):
            x, y = r*cos(a),r*flat*sin(a)
            return (x*cos(tilt)-y*sin(tilt),x*sin(tilt)+y*cos(tilt))
        for i in range(36):
            frame.beam(orbit(i*tau/36),orbit((i+1)*tau/36),.043*r,.0,.05*r,GOLD,BRASS)
        x,y=orbit(.91)
        frame.lathe(8,(y-.1*r,.029*r),[(y,.112*r,ROSE),(y+.1*r,.029*r,GOLD)],x=x)
    star(f,r*.62)
    star(f.offset(yaw=pi/2),r*.54,GOLD)
    f.lathe(8,(-1.38*r,.31*r),[(-r,.089*r,GOLD),(r,.04*r,BRASS),(1.17*r,.01*r,GILT)])


def loggia(f, radius, height, n, detailed=False):
    for i in range(n):
        bay = f.offset(yaw=i*tau/n).offset(z=radius)
        arcade(bay,2*radius*tan(pi/n),height,radius*.163,detailed,first=False)


def observatory(f):
    # The shadowed drum steps out over the market roof, then recedes to
    # open an all-round view through the vaulted gallery at flight height.
    n = 8
    f.lathe(n,(8.,25.5),[(16.,24.7,OCHRE),(18.,25.3,IVORY),(20.,23.8,SUNSTONE),
                          (38.,22.8,IVORY),(39.,24.,OCHRE),(41.,24.4,IVORY),
                          (42.,21.5,ENAMEL),(61.,21.5,SUNSTONE),(63.,23.7,OCHRE),
                          (64.,23.7,MILK),(65.,23.2,ENAMEL),(66.,24.,GOLD),
                          (67.,24.,MILK)],phase=pi/n)
    for i in range(n):
        wall = f.offset(yaw=i*tau/n)
        for dx in (-4.06,4.06):
            window(wall.offset(dx,23.1,21.57),5.32,12.65,i%3!=1,True)
        for dx in (-5.,0.,5.):
            window(wall.offset(dx,46.,19.845),3.51,11.4,(i+int(dx))%3!=0)
        for x in (-7.52,7.52):
            wall.box(x,51.5,20.08,.78,19.22,1.2,IVORY)
        if i in (0,2,4,6):
            wall.box(0,61.32,21.2,15.,.62,.8,GOLD)
            silk(wall.offset(y=61.,z=21.63),24.,12.,hanging=True)
        for x in (-7.5,-4.5,-1.5,1.5,4.5,7.5):
            wall.box(x,67.85,21.2,.72,2.32,.98,IVORY)
        wall.box(0,69.09,21.2,17.8,.63,1.2,GOLD,BRASS)
    loggia(f.offset(y=67.),18.,22.,8,True)
    orrery(f.offset(y=78.5),8.46)
    f.lathe(24,(88.3,20.55),[(89.6,21.65,IVORY),(90.,21.,GOLD),(91.,20.5,SUNSTONE)])
    dome(f.offset(y=93.2),21.,True)
    pennant(f.offset(y=115.),9.9,39.,7.95)


def lamp(f, h):
    f.lathe(8,(0,.17*h),[(.12*h,.27*h,BRASS),(.23*h,.23*h,GOLD),
                          (.69*h,.23*h,SAFFRON),(.76*h,.29*h,GOLD),
                          (.86*h,.17*h,COPPER),(h,.025*h,GOLD)],phase=pi/8)
    for i in range(6):
        f.offset(yaw=i*tau/6).box(0,.45*h,.22*h,.036*h,.51*h,.036*h,BRASS)


def stall(f, w, d, color):
    """Wind-scooped awning, scalloped valance and baskets of piled spices."""
    h = w*.63
    for x in (-.46*w,.46*w):
        f.box(x,.43*h,d,.19,.86*h,.19,CEDAR)
        f.box(x,.82*h,d,.32,.53,.32,GOLD)
        f.box(x,.53*h,0,.25,1.06*h,.25,CEDAR)
    f.box(0,.786*h,d,w,.18,.19,BRASS)
    def canopy(t,u):
        y = (1.-.2*t-.129*sin(t*pi)-.055*cos(pi*u))*h
        return f.v(u*w,y,d*t)
    for k in range(7):
        u,v = k/7-.5,(k+1)/7-.5
        shade = color[k%2] if k%3 else HEM
        a,b=canopy(0,u),canopy(0,v)
        for i in range(1,7):
            c,e = canopy(i/6,u),canopy(i/6,v)
            face([a,c,e,b],shade)
            a,b=c,e
        face([a,f.v(u*w,.68*h,d),f.v((u+v)*.5*w,.623*h,d),
              f.v(v*w,.68*h,d),b],shade)
    f.box(0,.124*h,d*.61,w*.93,h*.25,d*.55,CLAY,CEDAR)
    f.box(0,.246*h,d*.61,w*.97,.16,d*.61,SUNSTONE)
    for i,spice in enumerate(('F18D1E','BD3A25','CEAD4B','7D9E4B','BD4A23')):
        a = w*.075
        f.lathe(8,(.25*h,a*.82),[(.25*h+a*.68,a,CEDAR),(.25*h+a*.79,a,GOLD),
                                  (.25*h+a*1.62,a*.19,spice)],
                x=(i-2)*.166*w,z=d*.69)
    lamp(f.offset(-w*.36,h*.53,d),h*.207)


def hall(f,w,d,h,paint=SUNSTONE):
    terrace(f,w,d,0,h,paint,1.1)
    terrace(f,w+.62,d+.62,h-.99,h-.46,ENAMEL,.94)
    terrace(f,w+1.04,d+1.04,h-.46,h+.28,IVORY,1.)
    for dx,dz,yaw in [(w,d,0),(w,d,pi),(d,w,pi*.5),(d,w,-pi*.5)]:
        wall = f.offset(yaw=yaw).offset(z=dz*.5)
        n = max(1,int(dx/5.9))
        for i in range(n):
            x = (i-(n-1)*.5)*(dx-1.8)/n
            window(wall.offset(x=x,y=h*.2),min(3.48,dx*.49/n),h*.56,i%3!=0)
        wall.box(0,h+.66,-.24,dx-1.94,.86,.58,IVORY)
        for i in range(n+1):
            x = (i/n-.5)*(dx-2.2)
            wall.box(x,h+1.17,-.21,.78,.86,.76,SUNSTONE)


def lantern_house(f, radius, height, rich):
    n = 8
    body = radius/cos(pi/n)*.88
    f.lathe(n,(0,body),[(height*.11,body,ENAMEL),(height*.13,body*1.043,GOLD),
                         (height*.17,body,IVORY),(height,body,IVORY)],phase=pi/n)
    for i in range(n):
        bay = f.offset(yaw=i*tau/n).offset(y=height*.213,z=radius*.88)
        window(bay,radius*.428,height*.654,True,rich)
        if rich:
            bay.box(radius*.345,height*.318,.27,.68,height*.8,1.,SUNSTONE)
            star(bay.offset(radius*.268,height*.624,.61),radius*.076,GOLD)
    dome(f.offset(y=height+radius*.098),radius,rich)


def windcatcher(f):
    """Four deeply cut wind scoops above a tapered, tiled ventilation shaft."""
    terrace(f,11.,11.,-.45,20.3,SUNSTONE,.49,1.37)
    terrace(f,12.4,12.4,18.91,19.74,ENAMEL,.53)
    terrace(f,13.3,13.3,19.74,20.64,IVORY,.61)
    terrace(f,12.1,12.1,20.64,34.74,DUSK,.66)
    terrace(f,13.5,13.5,34.68,35.46,BRASS,.73)
    terrace(f,14.,14.,35.46,36.76,IVORY,.87)
    for i in range(4):
        wall = f.offset(yaw=i*pi*.5)
        for x in (-3.,0.,3.):
            window(wall.offset(x,9.,5.96),1.88,7.6,x==0)
        for x in (-5.4,-1.8,1.8,5.4):
            wall.prism([(x-.47,20.56),(x+.47,20.56),(x+.31,34.88),(x-.31,34.88)],
                       5.88,7.22,IVORY,OCHRE)
            wall.box(x,34.36,6.55,1.44,.7,1.68,GOLD)
            wall.box(x,37.47,6.49,1.16,1.43,1.2,IVORY)
        for j in range(5):
            wall.box(0,22.+j*2.45,6.23,10.5,.225,.3,CLAY)
        wall.box(0,33.25,6.68,10.43,.33,1.23,SUNSTONE)
        star(wall.offset(y=5.21,z=6.88),2.03,ENAMEL)
    f.lathe(8,(36.,5.3),[(37.49,4.96,ENAMEL),(39.14,3.88,JADE),
                          (40.41,1.25,GOLD),(41.,.47,COPPER)])


def stairs(f, w, h, d, n):
    for i in range(n):
        top = h*(1-i/n)
        f.box(0,top*.5,(i+.5)*d/n,w,top,d/n+.03,SUNSTONE,IVORY)
    for side in (-1,1):
        sidewall = f.offset(x=side*(.5*w+.43),yaw=-pi*.5)
        sidewall.prism([(0,0),(d,0),(d,1.53),(0,h+1.53)],-.47,.47,IVORY)
        sidewall.beam((0,h+1.54),(d,1.54),.3,0.,1.12,GOLD)
        lamp(f.offset(x=side*(.5*w+.43),y=h+1.62),2.82)


def date_palm(f,h):
    # Crooked leaf-scarred stems, folded fans and pendulous bunches of dates.
    f.lathe(9,(0,h*.067),[(h*.109,h*.07,OCHRE),(h*.142,h*.061,ENAMEL),
                           (h*.156,h*.065,GOLD),(h*.177,h*.069,SUNSTONE)])
    crown = lambda t: .149*h*t*t
    for i in range(13):
        t,u = i/13,(i+1)/13
        r = (.032-.014*t)*h
        f.beam((crown(t),t*h),(crown(u),u*h),r*1.51,0,r*1.44,CEDAR,CLAY)
        f.box(crown(t),t*h,0,1.9*r,.019*h,1.88*r,OCHRE,CLAY)
    apex = f.offset(crown(1.),h,0.)
    for i in range(14):
        a = apex.offset(yaw=2.402*i)
        length = h*(.36+.063*sin(4.2*i))
        arch = h*(.38-.016*i)
        prev=None
        for j in range(9):
            t=j/8
            x=length*t
            y=arch*t-h*(.224+.013*i)*t*t
            w=length*(.028+.118*sin(pi*t))*(.64 if j%2 else 1.)
            row=[a.v(x,y-.51*abs(z),z) for z in (-w,0,w)]
            if prev:
                face([prev[0],row[0],row[1],prev[1]],FRONDS[(i+j//4)%3])
                face([prev[1],row[1],row[2],prev[2]],FRONDS[1+(i+j//4)%3])
            prev=row
        if i<4:
            a.lathe(6,(-.13*h,.006*h),[(-.08*h,.031*h,COPPER),(-.023*h,.024*h,ROSE),
                                       (.0,.009*h,BRASS)],x=.036*h)


def frieze(f, length, n):
    # Paired lapis lozenges are repeated across the plaster lintel.
    f.box(0,0,0,length,1.26,.23,LAPIS)
    for y in (-.73,.73):
        f.box(0,y,.03,length+.18,.24,.32,IVORY)
    for i in range(n):
        x=(i+.5-n/2)*length/n
        a=length/(2*n)
        f.prism([(x-a,0),(x,.58),(x+a,0),(x,-.58)],.1,.22,ENAMEL)
        f.prism([(x-a*.53,0),(x,.35),(x+a*.53,0),(x,-.35)],.2,.26,GOLD if i%3==0 else JADE)


def market(f):
    terrace(f,119.,87.,-18.,7.3,CLAY,11.3,4.3)
    terrace(f,121.,89.,5.92,7.46,SUNSTONE,11.)
    terrace(f,122.,90.,7.46,8.24,ENAMEL,11.1)
    terrace(f,123.,91.,8.24,10.,IVORY,11.22)
    stairs(f.offset(z=45.38),15.8,10.,12.4,18)
    observatory(f.offset(-19.,0,-7.))
    # The freemen's court behind the dome steps up to a windcatcher.
    hall(f.offset(22.,10.,-28.),42.,23.,16.)
    hall(f.offset(28.,26.,-28.),25.,18.,10.75,IVORY)
    windcatcher(f.offset(28.,36.9,-28.))
    pennant(f.offset(28.,77.,-28.),9.1,20.,5.4,INDIGO)
    hall(f.offset(-49.,10.,-.43),15.,55.,18.,OCHRE)
    hall(f.offset(-49.,28.,-12.),13.,19.,11.,IVORY)
    lantern_house(f.offset(-49.,39.,-12.),6.68,10.,False)
    # Three inhabited wings enclose the forecourt. The two different roof
    # heights keep the lower copper lantern visible in silhouette.
    hall(f.offset(-29.,10.,25.7),39.,18.3,15.6)
    hall(f.offset(-28.,25.7,25.),30.,14.,11.,IVORY)
    for j in range(3):
        arcade(f.offset(-37.+j*9.,36.89,30.),9.,8.,1.6,True,first=j==0)
    terrace(f.offset(-28.,0.,29.),29.,4.3,44.84,45.59,IVORY,.64)
    pennant(f.offset(-40.,45.6,29.),12.9,24.,6.88)
    hall(f.offset(31.,10.,2.1),42.,34.,19.2,IVORY)
    lantern_house(f.offset(32.,29.4,3.),15.,19.,True)
    hall(f.offset(28.,10.,27.),39.,16.,12.)
    pennant(f.offset(14.,22.1,31.),13.7,20.,5.6)
    for i,shade in enumerate([SEA,DATES,INDIGO,SEA,DATES,SEA,INDIGO,DATES]):
        side = -1 if i<4 else 1
        x = side*(14.7+9.2*(i%4))
        stall(f.offset(x,10.,35.19),9.03,7.44,shade)
    for i,shade in enumerate([INDIGO,SEA,DATES,SEA]):
        stall(f.offset(52.05,10.,14.17-8.3*i,pi*.5),8.19,7.13,shade)
    for side in (-1,1):
        for j in range(4):
            x = side*(13.7+j*10.67)
            window(f.offset(x,.12,43.9),5.49,5.48,j%2==0)
            lamp(f.offset(x,10.,44.19),2.68)
    for i in range(6):
        lamp(f.offset(60.1,10.,-31.+i*12.54),3.36)
    frieze(f.offset(-29.,23.74,34.91),36.,16)
    frieze(f.offset(28.,20.14,35.08),36.,16)
    frieze(f.offset(52.08,27.27,2.1,pi*.5),31.6,15)
    for x,y,z,yaw,h in [(-53.,28.31,18.,.12,27.),(-17.,37.05,22.,-.9,17.),
                        (17.,22.3,24.,.38,21.),(41.,22.3,29.,2.3,24.),
                        (48.,29.6,-10.,-.82,28.),(11.,26.3,-31.,1.1,17.)]:
        date_palm(f.offset(x,y,z,yaw),h)


def caravan(f):
    """Long courtyard inn with a roofed entrance, guest rooms and feed stalls."""
    terrace(f,33.,26.,-8.,1.62,CLAY,2.36,1.45)
    terrace(f,34.8,27.1,1.4,2.2,IVORY,2.43)
    hall(f.offset(0,2.2,-7.55),29.1,9.83,12.4)
    for side in (-1,1):
        hall(f.offset(side*10.78,2.2,3.89),7.62,13.42,8.34,IVORY)
        stall(f.offset(side*10.78,10.81,-.19),6.4,8.96,DATES if side<0 else SEA)
        lamp(f.offset(side*4.85,2.2,11.86),2.37)
    arcade(f.offset(y=2.2,z=9.49),13.65,10.88,2.56,True)
    terrace(f.offset(z=9.49),15.,3.38,13.,13.66,IVORY,.54)
    frieze(f.offset(y=12.98,z=11.31),14.,8)
    lantern_house(f.offset(-4.62,14.72,-7.),5.55,6.97,False)
    pennant(f.offset(-4.62,27.7,-7.),8.11,16.4,3.9)
    for i in range(3):
        lamp(f.offset(3.6+i*3.65,14.86,-6.),2.3)


def windtower(f):
    terrace(f,31.7,25.6,-8.,2.4,OCHRE,3.5,1.63)
    terrace(f,33.,26.,1.9,3.04,IVORY,3.54)
    hall(f.offset(-4.,3.04,-2.68),18.34,18.12,14.72,IVORY)
    hall(f.offset(9.,3.04,-4.),9.47,13.47,10.3)
    stall(f.offset(8.94,3.04,2.88),9.31,8.08,INDIGO)
    windcatcher(f.offset(-4.,17.93,-2.68))
    pennant(f.offset(-4.,58.17,-2.68),6.31,16.,4.13)
    f.box(-4.,36.8,4.52,7.3,.43,.46,GOLD)
    silk(f.offset(-4.,36.61,4.76),14.4,5.92,hanging=True)
    for i in range(2):
        arcade(f.offset(-8.+i*8.2,3.04,10.48),8.2,8.2,1.76,first=i==0)
    terrace(f.offset(-3.9,0.,9.13),17.66,6.13,11.12,11.72,ENAMEL,.65)
    for x in (-11.4,-4.,3.4):
        lamp(f.offset(x,11.72,11.),2.29)


def finishes():
    mats = [g.paint('Star Sand · limestone and tile'),
            g.paint('Star Sand · hammered copper'),
            g.paint('Star Sand · lit glass',(1.,.41,.065)),
            g.paint('Star Sand · silk and palm fronds')]
    metal=mats[1].node_tree.nodes['Principled BSDF']
    metal.inputs['Roughness'].default_value=.31
    metal.inputs['Metallic'].default_value=.49
    mats[3].use_backface_culling=False
    return mats


def export(builder, mats):
    for buffer in (g.points,g.faces,g.colors):
        buffer.clear()
    builder(Frame())
    name=builder.__name__
    mesh=bpy.data.meshes.new('Star Sand · '+name)
    mesh.from_pydata(g.points,[],g.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    assert len(mesh.polygons)==len(g.colors)
    for m in mats:
        mesh.materials.append(m)
    paint=mesh.color_attributes.new(name='Paint',type='BYTE_COLOR',domain='CORNER')
    for poly,color in zip(mesh.polygons,g.colors):
        if color in (COPPER,ROSE,BRASS,GOLD,GILT):
            poly.material_index=1
        elif color in (SAFFRON,HONEY):
            poly.material_index=2
        elif color in SEA+DATES+INDIGO+FRONDS+(HEM,):
            poly.material_index=3
        grain=.972+.028*sin(poly.index*1.483)
        rgb=tuple(v*grain/255. for v in bytes.fromhex(color))+(1.,)
        for k in poly.loop_indices:
            paint.data[k].color_srgb=rgb
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    output=ART/(name+'.glb')
    assert bpy.ops.export_scene.gltf(filepath=str(output),export_format='GLB',use_selection=True,
        export_yup=True,export_cameras=False,export_lights=False)=={'FINISHED'}
    audit=geometry_audit(output)
    assert audit['triangles'] <= (180000 if builder is market else 25000)
    assert audit['draws']<=4
    x,y,z = (64.,125.,58.) if builder is market else (18.,65.,15.)
    lo,hi=audit['min'],audit['max']
    assert lo[0]>=-x and hi[0]<=x and lo[2]>=-z and hi[2]<=z
    assert lo[1]==(-18. if builder is market else -8.) and 35.<=hi[1]<=y
    return obj,audit


if __name__=='__main__':
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    materials=finishes()
    summary=[]
    for builder,x in [(market,0.),(caravan,96.),(windtower,140.)]:
        obj,result=export(builder,materials)
        summary.append(result)
        obj.location.x=x
    (QA/'glb-audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_market.blend'))
