"""Pearl amphitheatre, the shell shrine on the whale's flight path.

All positions are in Godot metres, +Y up and +Z towards the orchestra steps.
The main nacre spiral leans into the approach from the left. Both the gallery
and the rear of the shell are fully modelled for the overflight.
"""
import json
from pathlib import Path
from math import pi,tau,sin,cos,exp
import sys

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, V, X, Y, Z, bez, blend, bpy, inspect, material,
                          tone, SLATE as STONE, METAL, LIGHT as OPAL)
from tour_paint import painted_glb

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_shrine'
OUT = ROOT/'godot/art/whale'
ENAMEL,NACRE = 3,4
MARBLE,CREAM,PEACH,BLUSH = 'ffecd3','fffed9','ffd1ac','f4b38e'
WHITE,OPALINE,SHADOW = 'fffdf0','bbe4ee','836f8a'
GILT,BRONZE,LEMON,COPPER = 'e8a02a','97502e','fff388','be7031'
AQUA,MINT,JADE,CYAN = '00d5ca','adffe2','0b917e','6fcdd7'
NAVY,DEEP,INK,REEF = '073d62','132642','1d4262','127990'
RED,CORAL = 'bb3520','ff5134'
# The pearl is above the dome. The spiral faces 16.5 degrees to port.
FOCUS = V((-7.,123.5,-21.))
FRONT = V((-sin(.288),0,cos(.288)))
RIGHT = Y.cross(FRONT)
BASE = V((0,0,-21.))
SIDES = (-1,1)


def radial(a):
    return V((sin(a),0.,cos(a)))


def tiers(g,p,profile,cols,detail,mat=STONE,n=24,depth=1.):
    g.tiers([(p.x,p.y+y,p.z,r,r*depth) for y,r in profile],n,cols,mat,detail,pi/n)


def band(g,p,rad,width,col,detail,depth=1.,mat=METAL,n=40):
    g.tube([p+V((rad*sin(tau*j/n),0.,depth*rad*cos(tau*j/n))) for j in range(n+1)],
           width,col,mat,5,detail)


def slab(g,p,u,n,w,h,d,col,name,mat=STONE):
    a,b,c = u*(w*.5),Y*(h*.5),n*(d*.5)
    g.piece([[p+k+l+m for l,m in ((-a,-b),(a,-b),(a,b),(-a,b))] for k in (-c,c)],
            col,mat,name)


def petal(g,base,tip,mid,width,keel,colour,rim,name,mat=STONE):
    # Eight triangles with a raised crest. Both faces remain solid at grazing angles.
    g.parts[name] += 1
    start = len(g.vertices)
    for p,c in ((base,colour),(tip,rim),(mid+width,colour),(mid+keel,rim),
                (mid-width,colour),(mid-keel,rim)):
        g.vertices.append((p.x,-p.z,p.y))
        g.pigment.append((*tone(c,1.),1.))
    for i in range(2,6):
        j = i+1 if i<5 else 2
        g.faces.extend(((start,start+i,start+j),(start+1,start+j,start+i)))
        g.materials.extend(((mat,False),(mat,False)))


def halo(t,angle):
    # Each whorl has a convex back and a rippled lip. The gold sutures follow
    # the growth direction of the shell instead of a circular ring.
    phase = 7.73-8.54*t + .123*sin(angle)*sin(t*pi)
    radius = 16.*exp(1.3*t)
    breadth = radius*(.273+.077*t)
    inflation = 1.+.047*sin(pi*24*t)**2
    r = radius+breadth*cos(angle)*inflation
    depth = breadth*sin(angle)*inflation
    return FOCUS+RIGHT*(1.14*r*cos(phase))+Y*(r*sin(phase))+FRONT*depth


def nautilus(g):
    # Each chamber is a separate rounded ivory rib. The enamel joins are
    # thinner near the apex and broaden into a flared bronze bell at the mouth.
    count = 24
    for j in range(count):
        def tint(k,i,p):
            v = tau*i/20
            hue = blend(WHITE,OPALINE,.214+.17*cos(3.*v+j*.73))
            shine = .08+.25*sin(v+pi*j/5.)**2
            hue = blend(hue,PEACH,shine)
            return blend(hue,SHADOW,[.38,.12,0.,.01,.059,.31][k])
        rings = [[halo((j+k/5)/count,tau*i/20) for i in range(20)] for k in range(6)]
        g.piece(rings,tint,NACRE,'nautilus chamber',True)
    for j in range(count+1):
        t = j/count
        seam = [halo(t,tau*i/20) for i in range(21)]
        g.tube(seam,.117+t*.291,GILT,METAL,5,'chamber suture')
        if j:
            light = halo(t,1.42)
            g.disk(light,FRONT,.421+t*.419,.337+t*.223,.456+t*.175,
                   AQUA if j%3 else CORAL,ENAMEL,'cloisonne bead',6)
    for middle in (0.,pi):
        for s in SIDES:
            thread = []
            for k in range(121):
                t = k/120.
                # The two cords cross over and under one another.
                a = middle+s*.091*sin(t*tau*11)
                thread.append(halo(t,a)+FRONT*(.301*s*cos(t*tau*11)))
            g.tube(thread,[.273+.516*k/120. for k in range(121)],
                   LEMON if s==1 else BRONZE,METAL,6,'twisted gilt edge')
    for a,col in ((.37,REEF),(pi-.396,RED)):
        g.tube([halo(k/120.,a) for k in range(121)],
               [.245+.512*k/120. for k in range(121)],col,ENAMEL,5,'enamel ribbon')
    # Bell-shaped aperture: two nacre collars, a scalloped dark interior.
    c = (halo(1.,0.)+halo(1.,pi))*.5
    d = (c-(halo(.992,0.)+halo(.992,pi))*.5).normalized()
    rim = [halo(1.,tau*i/24)-c for i in range(24)]
    rings = [[c+d*dist+v*r for v in rim]
             for r,dist in ((.96,-.53),(1.12,1.978),(1.074,2.811),(.892,2.87),(.729,.39))]
    g.piece(rings,lambda j,i,p:[COPPER,GILT,LEMON,RED,NAVY][j],METAL,'aperture enamel')
    g.disk(c+d*.68,d,10.,10.,1.824,INK,ENAMEL,'conch throat',16)


def pearl(g):
    p = FOCUS+FRONT*17.1
    radius = 12.56
    # Iridescence varies down the sphere and across the caustic on the left.
    rows = []
    for i in range(17):
        a = -.491*pi+.982*pi*i/16
        rows.append([p+radius*(cos(a)*radial(tau*k/32)+Y*sin(a)) for k in range(32)])
    def tint(j,i,q):
        d = (q-p)/radius
        pearly = blend(JADE,AQUA,.5+.5*d.y)
        spot = max(0.,d.dot((FRONT*.727-RIGHT*.438+Y*.536).normalized()))
        return blend(pearly,WHITE,min(.998,.452*(.5+.5*d.y)+spot**15))
    g.piece(rows,tint,OPAL,'lagoon pearl',True)

    # Folded valves come up from below. Ribs form the fan of a real scallop
    # and leave a large clear window in front of the pearl.
    for s in SIDES:
        def valve(t,q):
            a = .349+q*1.714
            extent = t*(20.+6.*sin(q*pi)+1.14*sin(q*7.*pi))
            x = 2.73+extent*cos(a-.82)*.954
            y = -14.3+extent*sin(a-.82)*1.17
            z = -3.73+sin(t*pi)*3.47+extent*(.443-.66*q)+.74*cos(q*tau*7.)*t
            return p+RIGHT*(s*x)+Y*y+FRONT*z
        for k in range(14):
            rings = []
            for j in range(8):
                t = .027+.973*j/7
                a,b = valve(t,k/14),valve(t,(k+1)/14)
                h = FRONT*(.553-.21*t)
                rings.append([a+h,b+h,b-h,a-h])
            g.piece(rings,lambda j,i,q:blend(PEACH,WHITE,j/8.) if i<2 else OPALINE,
                    NACRE,'scallop fan')
            if k%2==0:
                g.tube([valve(.034+.966*i/7,k/14) for i in range(8)],
                       [.558,.473,.439,.421,.412,.365,.29,.206],
                       GILT,METAL,5,'scallop rib')
        g.tube([valve(1.,i/28) for i in range(29)],.403,GILT,METAL,6,'scalloped lip')
    cup = p-Y*14.2-FRONT*3.68
    tiers(g,cup,[(-5.,5.46),(-3.31,7.297),(-1.618,8.429),(.18,10.849),(1.67,11.098),
            (2.31,10.427)], [BRONZE,GILT,REEF,GILT,LEMON,MINT],'pearl cup',METAL,24,.873)
    for j in range(12):
        n = radial(j*tau/12)
        petal(g,cup-Y*2.8+n*6.981,cup+Y*4.119+n*12.741,cup+n*10.477,
              Y.cross(n)*2.112,n*1.156,JADE,MINT,'sea glass calyx',ENAMEL)

    # Graceful Art Nouveau supports rise from the dome to embrace the cup.
    for s in SIDES:
        root = BASE+Y*69.+X*(s*29.3)
        path = bez(root,root+Y*27.+Z*17.,cup+RIGHT*(s*29.)-Y*9.,cup+RIGHT*(s*3.),20)
        g.tube(path,[4.427-2.063*i/20 for i in range(21)],PEACH,NACRE,9,'shell support')
        g.tube([q+FRONT*(4.277-2.073*i/20) for i,q in enumerate(path)],.82,GILT,METAL,6,
               'flared mounting')
        g.tube([q+FRONT*(3.73-2.002*i/20)+RIGHT*(s*1.37) for i,q in enumerate(path)],
               .575,RED,ENAMEL,5,'vermilion stem')


def bell(g,top,size):
    c = top-Y*(2.156*size)
    g.tube([top,c],.119*size,GILT,METAL,5,'chime wire')
    tiers(g,c,[(y*size,r*size) for y,r in [(0.,.451),(-.634,1.17),(-1.095,1.39),
          (-2.188,1.468),(-3.04,1.794),(-3.588,2.02),(-3.95,2.27),(-4.234,2.077)]],
          [LEMON,GILT,BRONZE,GILT,GILT,COPPER,LEMON,GILT],'bell',METAL,10)
    g.tube([c-Y*(3.954*size),c-Y*(6.742*size)],.123*size,BRONZE,METAL,5,'clapper line')
    g.disk(c-Y*(4.537*size),-Y,.511*size,.511*size,.693*size,LEMON,METAL,'clapper',6)
    g.disk(c-Y*(6.513*size),-Y,.887*size,.899*size,1.534*size,AQUA,OPAL,'glass drop',7)


def column(g,p,h,r):
    # Ten deep flutes widen towards the entasis. Red enamel and gilded
    # collars sit between independently moulded foot and capital.
    curve = [(0.,1.41),(.039,1.471),(.057,1.31),(.106,1.124),(.122,1.114),
             (.153,.88),(.438,.883),(.829,.699),(.863,1.017),(.91,1.083),
             (.954,1.494),(1.,1.554)]
    rings = []
    for i,(y,factor) in enumerate(curve):
        ring = []
        for j in range(20):
            d = .814 if i in (5,6,7) and j%2 else 1.
            ring.append(p+Y*(y*h)+radial(j*tau/20)*(d*factor*r))
        rings.append(ring)
    def tint(i,j,q):
        if i in (5,6,7):
            return OPALINE if j%2 else WHITE
        return [SHADOW,PEACH,WHITE,COPPER,GILT,None,None,None,GILT,NAVY,GILT,WHITE][i]
    g.piece(rings,tint,STONE,'fluted marble')
    for j in range(6):
        n = radial(j*tau/6.)
        petal(g,p+Y*(h*.877)+n*(r*.929),p+Y*(h*.984)+n*(r*1.873),
              p+Y*(h*.949)+n*(r*1.532),Y.cross(n)*r*.638,n*r*.314,
              NAVY,GILT,'acanthus',ENAMEL)


def arch(g,a,b,lift,scale,chime):
    d = (b-a).normalized()
    n = d.cross(Y).normalized()
    # A dipping continuous lintel with a raised foliole at the key.
    def vault(t):
        q = t*pi
        return a.lerp(b,.5-.5*cos(q))+Y*(sin(q)*lift)
    line = [vault(k/14) for k in range(15)]
    g.tube(line,scale*1.53,MARBLE,STONE,6,'arcade')
    for s,c in ((1,GILT),(-1,COPPER)):
        g.tube([p+n*(s*scale*1.43) for p in line],scale*.332,c,METAL,5,'gilt archivolt')
    if chime:
        bell(g,line[7]-Y*.742*scale,scale)
    g.disk(line[7]+n*scale,n,1.029*scale,1.42*scale,.743*scale,RED,ENAMEL,
           'enamel key',7)


def dome(g):
    # The central rotunda floats above the terraced orchestra. Its torus uses
    # green enamel and coral. The crown ridges follow the taper of the panels.
    tiers(g,BASE,[(-21.51,32.),(13.,33.),(18.,34.),(18.482,35.684),(19.31,35.747),
            (20.001,34.405),(21.528,34.203),(22.,35.971)],
          [INK,OPALINE,BLUSH,PEACH,MARBLE,JADE,CYAN,GILT],'orchestra pedestal',n=32)
    base = BASE+Y*21.96
    count = 12
    posts = [base+radial((i+.5)*tau/count)*29.117 for i in range(count)]
    for i,p in enumerate(posts):
        column(g,p,35.6,2.735)
        # The clear front bay frames a smaller blue centre behind it.
        arch(g,posts[i-1]+Y*27.64,p+Y*27.64,7.674,.912,i%3==1)
    tiers(g,BASE,[(56.51,32.391),(57.027,33.163),(58.748,35.281),
            (61.491,35.604),(62.288,36.164),(63.32,35.728)],
          [COPPER,WHITE,RED,INK,GILT,CREAM],'rotunda entablature',n=40)
    for y,r,col in [(57.73,34.012,COPPER),(61.461,35.824,LEMON)]:
        band(g,BASE+Y*y,r,.363,col,'gilt torus')
    for i in range(24):
        n = radial((i+.5)*tau/24.)
        u = Y.cross(n)
        c = BASE+n*35.496+Y*60.216
        for s in SIDES:
            wave = [c+u*(s*x)+Y*y-n*(x*x*.014) for x,y in
                    [(0.,-.907),(1.049,-.014),(2.238,.675),(3.041,.725),
                     (3.927,.26),(3.781,-.413),(3.247,-.485),(3.233,-.093)]]
            g.tube(wave,.225,GILT,METAL,4,'marine scroll')
        g.disk(c+n*.328,n,.643,.832,.526,AQUA,ENAMEL,'aquamarine',6)
    # Twenty-four fan-shaped ribs, each with a tiny glazed valley between.
    def canopy(a,t):
        r = 35.27*(1.-.899*t**1.643)
        h = 63.168+25.792*(sin(t*1.489)**.929)
        return BASE+radial(a)*r+Y*h
    for i in range(24):
        a,b = i*tau/24,(i+1)*tau/24
        rings = []
        for j in range(11):
            l,r = canopy(a,j/10),canopy(b,j/10)
            inset = (radial((a+b)*.5)*.53+Y)*1.157
            rings.append([l,r,r-inset,l-inset])
        g.piece(rings,lambda j,k,p: blend(MARBLE,WHITE,j/10.) if k<2 else OPALINE,
                NACRE,'dome panel',True)
        g.tube([canopy(a,j/10) for j in range(11)],
               [1.217-j*.091 for j in range(11)],
               GILT if i%3==0 else PEACH,METAL if i%3==0 else STONE,5,'dome rib')
    tiers(g,BASE,[(87.14,5.278),(88.826,6.018),(89.912,5.817),(92.218,4.418),
                  (95.514,1.786),(98.157,.46)],
          [COPPER,LEMON,GILT,JADE,MINT,GILT],'crown',METAL,16)
    # A translucent-looking core reflected through the clear bays.
    tiers(g,BASE,[(22.,11.34),(23.016,10.836),(23.719,8.86),(25.56,7.523),
          (28.599,6.22)],[GILT,NAVY,JADE,PEACH,WHITE],'votive stand',n=16)
    g.disk(BASE+Y*33.573,Y,8.06,8.06,9.838,AQUA,OPAL,'votive light',24)


def porch(g,side):
    # Receding arcades sweep back from the two horns of the amphitheatre,
    # rising as they approach the sanctuary. Origin and tangent of each rib.
    def section(t):
        x = 86.1+8.6*t-57.33*t*t
        z = 29.6-84.35*t+23.67*t*t
        tangent = V((side*(8.6-114.66*t),0.,-84.35+47.34*t)).normalized()
        return V((side*x,26.,z)),tangent.cross(Y)*side,tangent

    def sweep(t,w,y):
        p,u,_ = section(t)
        return p+u*w+Y*y

    # The stone sidewall continues down into the terraces.
    profile = [(-10.16,-20.),(10.16,-20.),(10.16,-3.82),(11.31,-2.68),
               (11.31,-.924),(10.694,0.),(-10.694,0.),(-11.31,-.924),
               (-11.31,-2.68),(-10.16,-3.82)]
    g.piece([[sweep(j/12,w,y) for w,y in profile] for j in range(13)],
            lambda j,k,p:[SHADOW,SHADOW,PEACH,CREAM,GILT,WHITE,WHITE,GILT,CREAM,PEACH][k],
            STONE,'curved arcade podium')
    for i in range(4):
        t = i/3
        p,u,d = section(t)
        for edge in SIDES:
            base = p+u*(8.*edge)
            column(g,base,29.07+10.*t,1.828)
            if i>0:
                a = sweep((i-1)/3,8.*edge,21.18+10.*(i-1)/3)
                b = sweep(t,8.*edge,21.18+10.*t)
                arch(g,a,b,8.04,.91,i==2)
        if i in (0,3):
            arch(g,p-u*8.+Y*(21.18+10.*t),p+u*8.+Y*(21.18+10.*t),8.02,.924,True)
    # A quill-like half barrel vault. Its crown lifts at both ends and folds
    # into gold-edged wings where the arcade meets the open air.
    def vault(t,q):
        k = 1.-q*q
        wave = (1.-t)**5*8.71+t**4*3.53
        return sweep(t,10.78*q,29.367+t*10.+k*7.561+wave*(k+.224))
    for i in range(8):
        a,b = i/4-1.,(i+1)/4-1.
        rings = []
        for j in range(13):
            l,r = vault(j/12,a),vault(j/12,b)
            rings.append([l,r,r-Y*1.452,l-Y*1.452])
        g.piece(rings,lambda j,k,p: WHITE if k<2 else PEACH,NACRE,'porch vault',True)
        if i%2==0:
            g.tube([vault(j/12,a) for j in range(13)],.558,
                   GILT if i%4==0 else JADE,METAL,5,'porch rib')
    for s in SIDES:
        g.tube([vault(j/12,s)-Y*.736 for j in range(13)],1.033,GILT,METAL,7,'gilt eave')
    for t in (0.,1.):
        g.tube([vault(t,j/8.-1.) for j in range(17)],.544,LEMON,METAL,6,'ridge roll')
    # Curl back over the entrance with an asymmetrical ocean wave and its foam.
    p,u,d = section(0.)
    c = p+Y*32.74-d*1.189
    outline = [(-10.,-1.06),(-12.16,5.47),(-10.8,12.9),(-6.51,18.21),
               (-.13,20.216),(6.67,18.9),(11.13,14.81),(12.88,9.59),
               (11.64,5.171),(7.98,2.83),(4.68,4.03),(3.41,6.646),
               (4.27,9.611),(6.57,10.57),(8.563,8.77)]
    curl = [c+u*x+Y*y for x,y in outline]
    widths = [3.6,3.8,3.7,3.31,3.1,2.86,2.8,2.37,2.15,1.86,1.62,1.28,.97,.73,.29]
    g.tube(curl,widths,REEF,ENAMEL,9,'breaking crest')
    for tint,off in ((GILT,-.82),(CORAL,.0),(LEMON,.83)):
        g.tube([q-d*(r*.896)+u*(off*r*.42) for q,r in zip(curl,widths)],
               [.229+r*.106 for r in widths],tint,METAL,5,'gilt spray')
    for j in range(5):
        at = curl[j+1]
        tip = at-u*(7.921-j*.73)+Y*(4.93+j*.724)
        petal(g,at,tip,at.lerp(tip,.468)+Y*1.041,Y*1.55,d*.953,
              OPALINE,WHITE,'wave foam',NACRE)
        g.disk(tip-u*1.52-d*.412,-d,.813,1.26,.79,MINT,OPAL,'sea droplet',7)


def theatre(g):
    # A fan of eight curving rows wraps the Naumachia. The front opens
    # onto a coral compass inlaid between two pearl-white stair strings.
    tiers(g,Z*3.,[(-22.,95.),(-6.527,103.),(-2.,105.279),(.3,107.746),
          (3.142,108.28),(4.54,109.985),(5.484,110.479),(6.38,110.432),
          (7.371,109.878),(8.07,108.838)],
          [DEEP,INK,SHADOW,BLUSH,PEACH,WHITE,GILT,JADE,OPALINE,CREAM],
          'shore retaining wall',STONE,56,.466)
    band(g,Y*6.717+Z*3.,110.29,.51,GILT,'gilt plinth',.466,n=56)
    def stone(a,r,h):
        return V((sin(a)*r,h,7.-.535*cos(a)*r))
    for i in range(8):
        r = 37.84+i*7.922
        h = 10.223+i*2.239
        row = [(r,7.67),(r+8.05,7.64),(r+8.05,h-.177),(r+7.66,h),
               (r+.22,h),(r-.25,h-.28),(r-.24,h-1.128)]
        rings = [[stone((j/40-.5)*3.94,w,y) for w,y in row] for j in range(41)]
        g.piece(rings,lambda j,k,p: [SHADOW,SHADOW,BLUSH,WHITE,MARBLE,PEACH,
                REEF if i%2 else RED][k],STONE,'tiered white marble bench')
        g.tube([stone((j/40-.5)*3.94,r-.21,h-.36) for j in range(41)],.239,
               GILT,METAL,4,'gold seat edge')
        for a in (-1.167,-.419,.419,1.167):
            n = V((sin(a),0.,-.535*cos(a))).normalized()
            u = Y.cross(n)
            slab(g,stone(a,r+3.86,h+.043),u,n,4.174,.16,7.123,BLUSH,'aisle stone')
    for i in range(14):
        h = 8.221*(i+1)/14
        slab(g,Y*(h*.5)+Z*(61.694-i*1.406),X,Z,51.44,h,1.447,
             PEACH if i%3==0 else CREAM,'orchestra steps')
    for s in SIDES:
        p = V((s*26.25,.543,61.149))
        q = V((s*26.25,8.83,43.021))
        g.tube([p,q],1.147,PEACH,STONE,6,'stairs curb')
        g.tube([p+Y*2.224,q+Y*2.224],.361,GILT,METAL,6,'stairs brass')
        for i in range(7):
            x = p.lerp(q,i/6)
            g.tube([x,x+Y*2.682],.341,COPPER,METAL,5,'newel')
            g.disk(x+Y*2.618,Y,.719,.719,.815,MINT,OPAL,'newel pearl',7)
    # Inlaid tidal compass directly below the pearl, seen clearly from above.
    origin = Y*8.149+Z*29.417
    tiers(g,origin,[(-.27,14.72),(.0,14.563),(.108,13.744)],
          [GILT,LEMON,NAVY],'compass tablet',ENAMEL,32)
    for k in range(16):
        n = radial(k*tau/16)
        u = Y.cross(n)
        r = 13.6 if k%2==0 else 9.38
        petal(g,origin+n*1.291+Y*.18,origin+n*r+Y*.21,
              origin+n*5.841+Y*.38,u*1.146,Y*.292,
              GILT if k%2 else CORAL,LEMON,'compass flame',METAL)
    g.disk(origin+Y*.418,Y,2.172,2.172,.638,AQUA,OPAL,'compass pearl',16)


def cradles(g):
    # Different loads fall on the horn and apex sides of the shell. These
    # flying braces land on the corresponding gallery roofs, not in free air.
    for s in SIDES:
        foot = V((s*63.37,68.76,-18.42))
        end = halo(.442,0.) if s<0 else halo(.99,-1.07)
        path = bez(foot,foot+Y*(23.61 if s<0 else 13.071)+X*(s*3.),
                   end+X*(s*11.48)-Y*3.47,end,14)
        g.tube(path,[2.796+1.246*cos(tau*j/14) for j in range(15)],
               MARBLE,NACRE,8,'flying cradle')
        for side,col in ((1,GILT),(-1,RED)):
            g.tube([p+Z*side*(2.784+1.091*cos(tau*j/14)) for j,p in enumerate(path)],
                   .629,col,METAL,5,'cradle gilding')
        for j in (2,6,10):
            g.disk(path[j]+Z*2.742,Z,.86,.917,.775,AQUA,ENAMEL,'cradle stud',6)


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Carving('shrine')
    sections = {}
    for operation in (theatre,dome,porch,cradles,nautilus,pearl):
        start = len(g.faces)
        if operation==porch:
            for side in SIDES:
                porch(g,side)
        else:
            operation(g)
        sections[operation.__name__] = sum(len(f)-2 for f in g.faces[start:])
    triangles = sum(sections.values())
    print('Pearl shrine sections',sections,'triangles',triangles,flush=True)
    assert triangles<=92000
    mats = [material('Shell marble',.668,.043),
            material('Braided brass',.271,.469),
            material('Living pearl',.137,.131,(.031,.281,.227)),
            material('Marine enamel',.216,.143),
            material('Nacre leaf',.317,.107)]
    obj = g.finish(mats,release_geometry=True)
    details = g.parts
    del g
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    target = OUT/'shrine.glb'
    painted_glb(obj,target)
    audit = inspect(target,details)
    assert audit['primitives']==len(mats) and audit['triangles']==triangles
    for actual,lo,hi in zip(audit['bounds'],(-115,-22,-63),(115,186,63)):
        assert actual[0]>=lo and actual[1]<=hi, audit['bounds']
    audit['sections'] = sections
    audit['pearl'] = list(FOCUS+FRONT*17.1)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Pearl Amphitheatre.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS pearl shrine',triangles,'triangles',flush=True)


if __name__=='__main__':
    build()
