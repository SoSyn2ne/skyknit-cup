"""Three lantern houses on the low canal. Original Korean-inspired carving.

Local game coordinates use Y up and +Z towards incoming riders. The low
route passes under the painted soffits, the high route sees three different
ridgelines and glazed roof profiles. No new textures or dependencies.
Run tools/world_tour_blender.ps1 -Model lantern_passage.
"""
import json
from math import cos, sin, tau, pi, sqrt
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, bez
from meadow_mill import Joinery
from tour_paint import painted_glb

ART = ROOT / 'godot/art/lantern'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/lantern_passage'
STONE, BRASS, PAINT, SILK, GLAZE, WARM, GLOW = range(7)
PEARL, LILAC, SHADOW = 'ffe3c2', 'aca2b3', '564b72'
ROSE, PINK, BLUSH, RED = 'c42954', 'f15d75', 'ff9b88', 'b63430'
CHERRY = 'ed4738'
WINE, BEAN, INK, WHITE = '6f152b', '421d32', '121f44', 'fff4d0'
MARINE, COBALT, CELADON, MOSS = '103661', '275eb0', '4bbba7', '194346'
TEAL, JADE, ICE, NIGHT = '105957', '248c7d', '9ae0ce', '13293f'
COPPER, GOLD, SUN, HONEY = 'aa5529', 'f9a630', 'ffdd76', 'ff8737'
ROOF = ['166275','247c88','226476','1a5166','1d7481']
SIDES = (-1,1)
ACCENT = {'blossom':PINK, 'drum':HONEY, 'silk':ICE}


def leaf(g, start, end, across, width, curve, color, mat=PAINT, label='leaf'):
    # Convex split midrib. The tip bends away from the plane of its root.
    start, end, n, curve = map(V, (start,end,across,curve))
    n.normalize()
    out = n.cross(end-start).normalized()
    ribs = []
    for h,w in ((0.,.08),(.37,.86),(.64,1.),(1.,.038)):
        c = start.lerp(end,h)+curve*(4*h*(1.-h))
        ribs.append([c+width*w*(a*n+b*out) for a,b in
                     ((-1.,0.), (0.,.39), (1.,0.), (0.,-.23))])
    g.piece(ribs,lambda j,k,p: tone(color,(.68,1.13,1.,.76)[k]),mat,label)


def rosette(g, center, facing, r, colors, petals=8, lit=False):
    # Applied carvings for both the principal beam and the underside.
    center = V(center)
    across = X if abs(facing.x)<.5 else Z
    up = facing.cross(across)
    for i in range(petals):
        a = tau*i/petals
        d = across*cos(a)+up*sin(a)
        side = facing.cross(d)
        leaf(g, center+d*r*.1, center+d*r, side, r*.216, facing*r*.068,
             colors[i%len(colors)], PAINT,'dancheong')
    g.disk(center+facing*.13, facing, .31*r,.31*r,.14*r,
           SUN, GLOW if lit else BRASS,'stamen',8)


def column(g,x,z,grand):
    g.box(x,.38,z,6.9,4.66,6.84,SHADOW,STONE,'stone footing')
    g.box(x,2.31,z,7.33,.82,7.22,LILAC,STONE,'flagstone')
    g.tiers([(x,y,z,r,r) for y,r in ((2.62,3.32),(3.,3.29),(3.52,2.73),
                                      (3.84,2.44),(4.83,2.85),(5.16,2.45))],
            10,[LILAC,PEARL,LILAC,SHADOW,PEARL,LILAC],STONE,'carved base')
    if grand:
        for j in range(8):
            a = j*pi*.25
            p = V((x,3.46,z))
            axis = X*cos(a)+Z*sin(a)
            leaf(g,p+axis*2.4,p+Y*2.02+axis*3.,Y.cross(axis),.93,
                 axis*.56,PEARL,STONE,'lotus pedestal')
    g.tiers([(x,y,z,r,r) for y,r in ((5.,2.61),(5.45,2.63),(5.81,2.18),
                                      (8.,2.01),(13.,2.18),(21.5,1.97),(23.56,2.13),
                                      (24.,2.37),(25.,2.4),(25.34,2.08),(26.,2.02))],
            12,[WINE,HONEY,WINE,RED,RED,WINE,RED,BEAN,JADE,HONEY,TEAL],
            PAINT,'entasis',smooth=True)
    g.tube([(x,22.83,z),(x,23.13,z)],2.18,GOLD,BRASS,12,'neck ferrule')
    g.box(x,25.71,z,4.48,1.43,4.48,JADE)
    for i in range(3):
        y = 26.5+i*.91
        r = 5.22+2.45*i
        g.box(x,y,z,r,.85,2.36,[MOSS,RED,JADE][i],PAINT,'interlocking bracket')
        g.box(x,y+.21,z,2.64,.78,r,[HONEY,TEAL,RED][i],PAINT,'bearing block')
        for s in SIDES:
            g.box(x+r*.39*s,y+.52,z,1.12,.55,2.21,GOLD,BRASS,'scroll tip')
    front = 1. if z>0 else -1.
    if grand:
        rosette(g,V((x,25.74,z+front*2.28)),front*Z,1.11,(HONEY,ICE),6)
        g.box(x,1.87,z+front*3.44,5.48,.48,.23,PEARL,STONE,'foundation key')


def rail(g, x, z, count, span, h):
    # Small fretwork spans, each fixed to a carved square post at each end.
    g.box(x,h,z,span+.59,.63,.82,TEAL)
    g.box(x,h+3.12,z,span+.87,.61,.96,JADE)
    g.box(x,h+3.49,z,span+1.,.24,.9,GOLD,BRASS)
    spacing = span/count
    for i in range(count+1):
        a = x-span*.5+spacing*i
        g.box(a,h+1.68,z,.65,4.61,.7,RED)
        g.box(a,h+4.07,z,.91,.53,.99,GOLD,BRASS)
        if i<count:
            u = a+spacing*.5
            g.box(u,h+1.42,z,spacing,.31,.47,JADE)
            for s in SIDES:
                g.box(u+s*spacing*.22,h+1.63,z,.31,2.85,.45,CELADON)


def side_terraces(g, style):
    for side in SIDES:
        x = 34.5*side
        g.box(x,-.45,0.,26.,4.41,34.7,SHADOW,STONE,'granite pier')
        g.box(x,1.84,0.,26.8,.8,35.57,LILAC,STONE,'quay')
        for z in (-14.,0.,14.):
            column(g,25.*side,z,abs(z)>1.)
        for z in (-14.,14.):
            column(g,43.*side,z,False)
        for face in SIDES:
            rail(g,x,17.96*face,4,23.88,2.31)
        if style=='blossom':
            g.box(x,11.,0.,22.74,1.42,33.58,TEAL,PAINT,'admiring deck')
            g.box(x,11.82,0.,22.9,.4,34.13,RED)
            for face in SIDES:
                rail(g,x,16.61*face,4,19.93,12.21)
        elif style=='drum':
            # Timber backing and crossed braces of the platform.
            g.box(x,7.31,0.,24.,1.48,33.75,WINE)
            for face in SIDES:
                for s in SIDES:
                    g.beam((x+s*6.,2.,13.*face),(x-s*5.3,7.,13.*face),.92,1.22,RED)
                    g.beam((x+s*5.,7.82,13.*face),(x+s*7.1,12.,13.*face),1.44,1.5,GOLD,BRASS)
        else:
            # A narrow boardwalk projects over the water behind silk screens.
            for face in SIDES:
                g.beam((x-8.,2.,face*9.),(x+8.,8.,face*9.),1.04,.92,RED)
                g.beam((x+8.,2.,face*9.),(x-8.,8.,face*9.),1.04,.92,RED)
            g.box(x,8.3,0.,23.76,1.3,32.27,TEAL)
            g.box(x,9.,0.,24.05,.31,32.84,GOLD,BRASS)
            g.box(x,18.,0.,16.,18.,.83,MARINE)
        g.box(24.7*side,28.33,0.,4.32,3.15,35.84,MOSS)
        g.box(43.*side,28.28,0.,3.42,2.51,33.72,RED)
        for i in range(6):
            z = -13.+5.2*i
            g.box(34.5*side,29.64,z,22.,1.01,1.54,JADE)
            g.box(34.5*side,29.04,z,16.5,.25,1.1,RED)


def ceiling(g,style):
    # Patterns are actual raised solids. A local warm emissive material in
    # the centre preserves the painted radial silhouette on the shaded side.
    accent = ACCENT[style]
    g.box(0.,30.28,0.,89.,1.44,34.8,INK,PAINT,'canopy')
    for s in SIDES:
        g.box(s*20.,28.47,0.,1.36,2.48,34.8,TEAL)
        g.box(s*20.,27.35,0.,1.87,.48,35.,GOLD,BRASS)
    for row,z in enumerate((-10.,0.,10.)):
        g.box(0.,29.39,z,39.33,.83,9.66,MARINE if row!=1 else TEAL,PAINT,'coffer')
        for a in SIDES:
            g.box(0.,28.81,z+a*4.28,37.73,.35,.51,accent)
            g.box(a*17.92,28.42,z,.44,1.07,8.63,SUN,BRASS)
        rosette(g,V((0.,28.76,z)),-Y,4.08,(PINK,accent,GOLD),12,True)
        for side in SIDES:
            x = 10.67*side
            g.disk((x,29.,z),-Y,4.71,3.94,.53,MOSS,PAINT,'coffer field',12)
            rosette(g,V((x,28.41,z)),-Y,3.43,(ICE,accent,HONEY),8,True)
            for q in SIDES:
                g.grain((x+q*3.1,28.35),(x+q*5.17,28.35),.29,z,GOLD)
    for z in (-15.,-5.,5.,15.):
        g.box(0.,28.91,z,89.,3.6,1.56,MOSS,PAINT,'lintel')
        g.box(0.,27.11,z,90.,.65,2.12,RED)
        g.box(0.,26.71,z,90.,.33,1.77,GOLD,BRASS)
        for i in range(-5,6):
            x = i*3.47
            g.box(x,26.44,z,1.22,.46,1.13,accent)
    for face in SIDES:
        z = face*17.01
        g.box(0.,28.6,z,91.,4.92,1.75,MARINE,PAINT,'dancheong beam')
        for y,c in ((26.09,GOLD),(26.57,TEAL),(30.59,HONEY),(31.,JADE)):
            g.box(0.,y,z+face*.61,91.83,.35,1.12,c)
        for k in range(-5,6):
            x = k*8.1
            if abs(k)%2==0:
                rosette(g,V((x,28.64,z+face*.91)),Z*face,2.16,
                        (accent,HONEY,ICE),8,k==0)
            else:
                for side in SIDES:
                    g.grain((x-.18*side,27.),(x+side*3.35,29.88),
                            .87,z+face*1.28,accent,PAINT)
                    g.grain((x+.81*side,27.),(x+side*3.68,28.33),
                            .38,z+face*1.28,SUN,BRASS)
        for j in range(-15,16):
            x = j*2.91
            y = 30.72+1.74*(x/46.)**4
            g.beam((x,30.,z-.75*face),(x,y,face*21.12),1.42,.86,
                   HONEY if j%2 else RED,PAINT,'exposed rafter')
            g.box(x,y,face*21.11,1.41,.77,.53,TEAL)
            g.box(x,y,face*21.45,.68,.49,.25,GOLD,BRASS)


def roof_plane(g,at,count,straight=False):
    # Closed ceramic sheet, separate curved convex cover tiles and a round
    # painted maksae at each tile's exposed nose.
    steps = 3 if straight else 4
    rows = []
    for i in range(count+1):
        u = i*2/count-1.
        row = [at(u,j/steps) for j in range(steps+1)]
        rows.append(row+[p-Y*.77 for p in reversed(row)])
    g.piece(rows,lambda j,i,p: ROOF[(2*j+1)%len(ROOF)] if i<=steps else TEAL,
            GLAZE,'glazed tile field')
    for i in range(count):
        u = (2*i+1)/count-1.
        ridge = [at(u,j/steps)+Y*.27 for j in range(steps+1)]
        g.tube(ridge,.47,ROOF[(3*i+2)%len(ROOF)],GLAZE,6,'convex tile')
        tip = (ridge[0]-ridge[1]).normalized()
        g.tube([ridge[0]-tip*.1,ridge[0]+tip*.31],[.54,.46],
               ICE if i%3 else SUN,GLAZE,7,'eave cap')
    eave = [at(j*2/count-1.,0.) for j in range(count+1)]
    g.tube([p-.74*Y for p in eave],.54,TEAL,PAINT,6,'eave timber')
    g.tube([p-1.16*Y for p in eave],.24,GOLD,BRASS,5,'eave edge')


def hip_roof(g,x0,w,d,y,h,top,up,full):
    # Crosswise and longitudinal slopes meet along curved hip ridges.
    def level(u,v):
        return y+h*v**1.53 + up*u**4*(1.-v)**1.51 + .48*u*u*v

    def side(u,v):
        return V((x0+sign*(w*(1.-v)+top*v),level(1.,v)-.37*(1.-v)*(1.-u*u),
                  u*(d*(1.-v)+.28*v)))

    def face(u,v):
        return V((x0+u*(w*(1.-v)+top*v),level(u,v),sign*(d*(1.-v)+.28*v)))

    n = 36 if full else max(9,round(w*.44))
    for sign in SIDES:
        roof_plane(g,face,n,not full)
        roof_plane(g,side,9 if full else 5,True)
        for wing in SIDES:
            rib = [face(wing,i/10.)+Y*.35 for i in range(11)]
            g.tube(rib,.76,MOSS,GLAZE,7,'hip')
            g.tube([p+Y*.61 for p in rib],.24,GOLD,BRASS,5,'painted hip')
    spine = [V((x0+top*j/12,y+h+.39+.48*(j/12.)**2,0.)) for j in range(-12,13)]
    g.tube(spine,.97,NIGHT,GLAZE,8,'ridge')
    g.tube([p+Y*.69 for p in spine],.34,ICE,GLAZE,6,'ridge cap')
    for sign in SIDES:
        for pos,c,r in ((0.,GOLD,.73),(1.,SUN,.49)):
            tip = (x0+sign*(top+pos), y+h+.88+pos, 0.)
            g.disk(tip,Y,r,r,r,c,BRASS,'ridge bell',8)


def crook(g,side,face,start,control,end,color):
    # A bronze curling tail and its three feathers along a flying corner.
    def pose(x,y,z):
        return V((x*side,y,z*face))
    a,b,c = (pose(*p) for p in (start,control,end))
    crest = bez(a,a.lerp(b,.86),b,c,8)
    g.tube(crest,[1.04,1.13,1.18,1.16,1.11,.97,.66,.41,.11],
           color,BRASS,6,'swallow horn')
    for j in range(3):
        leaf(g,crest[j+2],crest[j+4]+Y*(2.14-j*.23)-X*side*.49,
             X,.49,Z*face*.17,SUN if j%2 else GOLD,BRASS,'horn feather')


def transverse_gable(g):
    # The drum pavilion has a front-facing triangular gable with exposed
    # trusswork instead of a long ridge. Two low hipped wings project out.
    for s in SIDES:
        hip_roof(g,35.*s,14.5,20.54,31.67,4.09,7.6,2.9,False)

    def plane(u,v):
        return V((sign*(25.3-25.17*v),31.8+7.75*v**1.26+1.04*u**4*(1.-v),
                  u*(20.71+1.15*v)))
    for sign in SIDES:
        roof_plane(g,plane,19)
        z = 19.81*sign
        g.panel([(-24.9,31.1),(-12.,34.88),(0.,39.5),(12.,34.88),(24.9,31.1)],
                z-.87,z+.87,MARINE)
        for side in SIDES:
            a = V((0.,39.16,z+sign*.9))
            b = V((25.4*side,31.53,z+sign*.9))
            g.beam(a,b,1.37,1.4,RED)
            g.beam(a+Y*.51,b+Y*.51,.36,1.62,GOLD,BRASS)
            g.beam((0.,31.41,z+sign),(side*9.,35.76,z+sign),1.07,.83,JADE)
            for j in range(6):
                x = side*(4.8+2.56*j)
                g.box(x,32.,z+sign*.68,.68,2.4,1.02,HONEY)
        g.box(0.,34.48,z+.92*sign,1.2,8.06,1.2,GOLD,BRASS)
        g.tube([(0.,34.73,z+sign*.62),(0.,34.73,z+sign*1.93)],3.44,TEAL,
               PAINT,24,'roundel')
        rosette(g, V((0.,34.73,z+sign*1.98)), sign*Z,3.15,(RED,HONEY,ICE),9,True)
    g.tube([(0.,39.89,-22.),(0.,39.89,22.)],.98,TEAL,GLAZE,10,'front ridge')
    for face in SIDES:
        g.disk((0.,39.86,22.*face),Z*face,1.29,1.27,.92,GOLD,BRASS,'gilded finial',12)


def flying_roof(g):
    hip_roof(g,0.,49.32,21.94,31.59,3.76,33.,4.49,True)
    # A fitted smaller upper tier and long gilded swallowtail finials.
    g.box(0.,35.36,0.,57.,3.15,20.3,RED)
    for f in SIDES:
        g.box(0.,35.73,10.22*f,58.74,1.13,1.08,TEAL)
        for i in range(-8,9):
            g.box(3.43*i,35.88,10.69*f,.8,1.46,.68,SUN,BRASS)
    hip_roof(g,0.,32.81,13.6,37.09,2.31,19.51,1.93,False)
    for s in SIDES:
        for f in SIDES:
            crook(g,s,f,(43.,34.91,20.74),(47.,35.43,21.64),
                  (50.83,40.2,22.91),GOLD)


def lantern(g,tip,scale,style):
    """Single hand-painted lantern suspended below tip, with a warm ribbed core."""
    p = V(tip)
    center = p-3.35*scale*Y
    g.tube([p,center+1.16*scale*Y],.105*scale,GOLD,BRASS,5,'silk cord')
    if style=='blossom':
        for i in range(7):
            a = i*tau/7.
            n = cos(a)*X+sin(a)*Z
            leaf(g,center-scale*.98*Y,center+scale*(1.8*n+.79*Y),Y.cross(n),
                 .66*scale, scale*(.27*n-.23*Y),
                 BLUSH if i%2 else PINK,WARM,'lotus light')
        g.disk(center,Y,1.17*scale,1.17*scale,1.81*scale,
               WHITE,GLOW,'lotus wick',9)
        offset = 1.12
    else:
        h = 1.69 if style=='drum' else 1.23
        w = 1.32 if style=='drum' else 1.17
        g.tiers([(center.x, center.y+y*h*scale, center.z,w*r*scale,w*r*scale)
                 for y,r in ((-1.,.63),(-.8,.95),(0.,1.13),(.8,.95),(1.,.63))],
                8,[RED,BLUSH,WHITE,BLUSH,CHERRY] if style=='silk'
                else [RED,HONEY,WHITE,HONEY,RED],WARM,'painted lantern',smooth=True)
        if style=='drum':
            for a in (0.,pi*.5,pi,pi*1.5):
                n = X*cos(a)+Z*sin(a)
                g.tube([center+scale*(w*r*n+y*h*Y) for y,r in
                        ((-1.,.63),(-.8,.95),(0.,1.13),(.8,.95),(1.,.63))],
                       scale*.061,COPPER,BRASS,4,'wire')
        offset = h
    for side in SIDES:
        y = offset*side
        g.tube([center+scale*(y-.1)*Y,center+scale*(y+.16)*Y], .69*scale,
               GOLD, BRASS,8,'shade cap')
    tie = center-offset*scale*Y
    g.tube([tie+scale*y*Y for y in (-.15,-.58,-.89,-2.25)],
           [scale*.13,scale*.29,scale*.17,scale*.31],RED,SILK,6,'tassel')


def blossom(g):
    hip_roof(g,0.,49.83,22.15,31.88,4.37,27.16,3.73,True)
    # Copper petals arc upwards from the ridge. From above they read as
    # complete lotuses. Profile retains the layered bud seen on approach.
    for cx,scale in ((-20.,.49),(0.,1.),(20.,.49)):
        center = V((cx,36.49,0.))
        for j in range(11):
            angle = j*tau/11
            n = X*cos(angle)+Z*sin(angle)
            leaf(g, center, center+scale*(6.87*n+3.26*Y), Y.cross(n), scale*1.86,
                 scale*(.93*n-.67*Y),PINK if j%2 else BLUSH,WARM,'ridge petals')
            if not cx:
                leaf(g, center, center+scale*(3.64*n+4.77*Y), Y.cross(n), scale*1.07,
                     scale*.76*n, SUN,BRASS,'golden corolla')
        g.disk(center+Y*scale,Y,1.94*scale,1.94*scale,3.65*scale,GOLD,GLOW,'corolla wick',10)
    for s in SIDES:
        for f in SIDES:
            crook(g,s,f,(44.69,34.1,20.73),(47.,34.83,21.67),
                  (50.55,38.08,22.46),COPPER)
            g.box(s*32.1,25.64,f*15.1,15.81,.57,1.24,GOLD,BRASS)
            lantern(g,(s*34.23,25.51,f*15.1),1.59,'blossom')
        for z in (-15.79,0.,15.79):
            # The hangers reach inwards, but the minimum through width
            # stays over 36 metres along the entire length of the building.
            g.box(22.*s,25.84,z,5.77,.42,.92,MOSS)
            lantern(g,(s*21.43,25.76,z),1.37,'blossom')


def vortex(g,c,face,r):
    # A two-colour taegeuk inset in the drum skin. The curved join between
    # halves is made from opposing arcs meeting at the centre.
    for sign in SIDES:
        rim = []
        for j in range(1,20):
            a = j*pi/20.
            u = r*cos(a)
            v = r*sin(a)*sign
            w = sqrt(max(.0, (r*.5)**2-(abs(u)-r*.5)**2))
            join = (.98*w if u>0 else -.98*w) if abs(u)>.01 else .0
            rim.append([c+u*X+y*Y+z*face*Z for y,z in
                        ((v,0.),(v,.19),(join,.19),(join,0.))])
        g.piece(rim,CHERRY if sign>0 else COBALT,PAINT,'taegeuk')


def barrel(g,x,z):
    face = 1 if z>0. else -1
    c = V((x,16.24,z))
    # Solid body, lacquered wood, brass hoops and chromatic hide.
    profile = [(-4.94,5.91),(-4.44,6.24),(-3.8,6.56),(0.,7.14),
               (3.8,6.56),(4.44,6.24),(4.94,5.91)]
    g.piece([[c+face*d*Z+r*(X*cos(j*tau/28.)+Y*sin(j*tau/28.))
              for j in range(28)] for d,r in profile],
            lambda i,k,p: [BEAN,GOLD,WINE,RED,WINE,GOLD,BEAN][i],
            PAINT,'drum body')
    for i in range(14):
        a,b = i*tau/14.,(i+.5)*tau/14.
        g.tube([c+z*Z*face+r*(cos(h)*X+sin(h)*Y) for z,r,h in
                ((-4.11,6.52,a),(.0,7.21,b),(4.11,6.52,a))],
               .11, HONEY, BRASS,5,'drum hoop lacing')
    front = c+face*Z*5.
    for d,r,col,mat in ((-.28,6.61,GOLD,BRASS),(.1,6.31,RED,PAINT),
                        (.35,5.91,PEARL,STONE),(.5,4.9,TEAL,PAINT),(.64,4.44,SUN,BRASS)):
        g.tube([front+face*Z*(d-.42),front+face*Z*d],r,col,mat,28,'hide and hoops')
    vortex(g,front+face*Z*.68,face,4.11)
    for i in range(16):
        a = i*tau/16.
        b = front+face*Z*.39+5.48*(cos(a)*X+sin(a)*Y)
        g.tube([b-.15*Z*face,b+.23*Z*face],.22,COPPER,BRASS,6,'tacks')


def drum(g):
    transverse_gable(g)
    for side in SIDES:
        for face in SIDES:
            barrel(g,side*34.,face*11.41)
            for x in (28.6,40.4):
                g.box(side*x,24.57,face*16.9,3.19,.73,4.79,TEAL)
                lantern(g,(side*x,24.39,face*18.63),.87,'drum')
        for z in (-15.,-5.,5.,15.):
            g.box(side*22.,25.52,z,5.82,.66,.87,TEAL)
            lantern(g,(side*21.17,25.51,z),1.06,'drum')


def screen(g,x,z,side):
    # A vertical silk scroll folds in the breeze between the posts.
    def at(u,t):
        length = 15.6 if side==1 else 13.44
        return V((x+3.11*u+.25*sin(4*t),26.14-t*length+.74*t*sin(2.6*u+2.2*t),
                  z+.58*t*sin(5*u+5*t)+.66*sin(7*t)))
    for lo,hi,c in ((-1.,-.92,GOLD),(-.92,-.73,RED),(-.73,.73,PEARL),
                    (.73,.92,RED),(.92,1.,GOLD)):
        rows = []
        for j in range(7):
            t = j/6.
            a = [at(lo+(hi-lo)*i/2.,t) for i in range(3)]
            rows.append(a+[p-.11*Z for p in reversed(a)])
        g.piece(rows,lambda j,i,p: tone(c,1.-.39*sin(.175*j)**2),SILK,'scroll')
    for t in (0.,1.):
        g.tube([at(j/4.,t) for j in range(-5,6)],.23,GOLD,BRASS,5,'mounting dowel')
    stem = [at(.21*sin(t*4.),t) for t in (.16,.47,.65,.83)]
    g.tube([v+side*.4*Z for v in stem],.13,TEAL,PAINT,5,'bamboo')
    for t in (.35,.53,.67):
        for f in SIDES:
            leaf(g,at(.12,t)+side*.44*Z,at(.63*f,t-.1)+side*.44*Z,
                 Y,.33,side*.19*Z,JADE,PAINT,'bamboo leaf')


def fan(g,x,face):
    # A scalloped paper fan with carved spines and a separate gold border.
    pivot = V((x,11.86,19.17*face))
    top = 2.48
    def at(u,r):
        a = -top*.5+u*top
        return pivot+V((r*sin(a),r*cos(a),.44*face*cos(24*pi*u)*r/9.))
    for j in range(12):
        u = j/12.
        for inner,outer,c in ((2.34,4.,RED),(4.,8.23,PEARL if j%2 else BLUSH),
                              (8.23,8.86,GOLD),(8.86,9.8,TEAL)):
            rows = []
            for k in range(3):
                a = u+k/24.
                out = outer+(.28 if k==1 and outer>9. else 0.)
                rows.append([at(a,r)+Z*d for r,d in
                            ((inner,-.09),(inner,.09),(out,.09),(out,-.09))])
            g.piece(rows,c,BRASS if c==GOLD else SILK,'folded paper')
    for j in range(13):
        g.beam(pivot+face*.18*Z,at(j/12.,10.)+face*.19*Z,.19,.24,COPPER,BRASS)
    g.disk(pivot+face*.41*Z,Z*face,1.33,1.33,.83,SUN,BRASS,'pivot',10)
    g.tube([pivot-Y*2.74,pivot],.21,GOLD,BRASS,6,'handle')


def silk(g):
    flying_roof(g)
    for face in SIDES:
        # A shallow garland dipping no lower than the flight opening.
        festoon = [V((j*1.29,27.46+2.27*sin(j*.208+.44)**2,19.68*face))
                   for j in range(-16,17)]
        g.tube(festoon,.14,GOLD,BRASS,5,'festoon')
        for j in range(1,33,3):
            p = festoon[j]
            # Small pin lights above the passage, full lanterns on the sides.
            g.disk(p-Y*.76,Y,.69,.69,1.11,BLUSH if j%4 else WHITE,
                   WARM if j%4 else GLOW,'swag light',7)
            g.tube([p-.82*Y,p-Y*1.42],.09,RED,SILK,4,'pendant')
        for s in SIDES:
            fan(g,s*34.,face)
            screen(g,s*29.41,face*11.,face)
            screen(g,s*38.86,face*11.,face)
            cord = [V((s*(20.88+i*2.72),28.87-2.36*sin(i*.62+.76)-1.37*i/10.,
                       face*(19.65+.7*sin(.69*i)))) for i in range(11)]
            g.tube(cord,.21,COPPER,BRASS,5,'staggered lights')
            for i in range(0,11,2):
                lantern(g,cord[i],.88 if i%4 else 1.18,'silk')
    for s in SIDES:
        for z in (-7.17,7.17):
            g.box(s*22.1,26.63,z,5.,1.2,1.33,JADE)
            lantern(g,(s*21.39,25.98,z),1.22,'silk')


def clearance(g):
    # Each triangle belongs to a closed polygon. Testing the bounds of each
    # full face also catches long beams that span over an empty vertex range.
    height = 42.
    width = 52.
    for face in g.faces:
        x, _, y = zip(*(g.vertices[i] for i in face))
        if max(x)>-18. and min(x)<18.:
            height = min(height,min(y))
        if min(y)<25. and max(y)>0.:
            width = min(width,max(min(x),-max(x)))
    assert width>=18. and height>=25., (width,height)
    return (width,height)


def export(style,make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Joinery(style.title()+' Pavilion')
    side_terraces(g,style)
    ceiling(g,style)
    make(g)
    width,height = clearance(g)
    count = sum(len(face)-2 for face in g.faces)
    print(style, count, 'triangles',width,height,flush=True)
    assert 40000<=count<=61000, (count,g.parts)
    mats = [material('Water-worn granite',.76),
            material('Gilded bronze',.34,.46,(.061,.018,.004)),
            material('Painted pine',.71,0.,(.019,.007,.005)),
            material('Brocade',.76,0.,(.027,.012,.006)),
            material('Celadon glaze',.35,.11,(.003,.011,.017)),
            material('Oiled paper',.63,0.,(.72,.155,.042)),
            material('Flame',.44,0.,(1.46,.54,.132))]
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),shade) for i,shade in g.materials]
    obj = g.finish([mats[i] for i in used],release_geometry=True)
    g.pigment.clear()
    obj['half_width_m'],obj['headroom_m'] = width,height
    obj['incoming_axis'] = '+Z'
    path = ART/(style+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as src:
        magic,ver,size,length,kind = struct.unpack('<4sIII4s',src.read(20))
        assert (magic,ver,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(src.read(length))
    draws = scene['meshes'][0]['primitives']
    acc = scene['accessors']
    assert len(draws)==len(used)
    assert sum(acc[d['indices']]['count'] for d in draws)==3*count
    points = [acc[d['attributes']['POSITION']] for d in draws]
    bottom = [min(p['min'][i] for p in points) for i in range(3)]
    top = [max(p['max'][i] for p in points) for i in range(3)]
    assert max(top[2],-bottom[2])<=24. and max(top[0],-bottom[0])<=51.5, (bottom,top)
    assert top[1]<=42. and bottom[1]>=-2.7, (bottom,top)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(style+'.blend')))=={'FINISHED'}
    summary = dict(file=path.name,bytes=size,draws=len(draws),triangles=count,
                   min=bottom,max=top,min_half_width=width,min_height=height,parts=dict(g.parts))
    print('PASS',style,count,bottom,top,'aperture',width,height,flush=True)
    return summary


def main():
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    audit = {n:export(n,fn) for n,fn in [('blossom',blossom),('drum',drum),('silk',silk)]}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')


if __name__ == '__main__':
    main()
