"""Raven King's Tidehall, the festival quay of the Viking archipelago.
Build with tools/world_tour_blender.ps1 -Model fjord_hall. Local metres, Y up,
+Z through the front arcade, water at the origin. No external mesh or textures.
"""
from contextlib import contextmanager
from math import cos, sin, hypot, pi, tau, radians
from pathlib import Path
from random import Random
import struct
import json

import bpy
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT/'godot/art/fjord/meadhall.glb'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/fjord_hall'
R = Random(15864)

# sRGB swatches. Blender exports its vertex colour attribute in linear light.
OAK = ['8E4224','9A4E2C','A24F27','813919','76351E','995330','AB5933']
TAR, SHADOW, CHERRY, REDWOOD, BIRCH = '311B24','241324','662924','B65A29','D88945'
IRON, MOSS = '2F3446','354A51'
SLATES = ['273851','2D415E','354762','394E66','293954','425873','2D3C56']
GILT, GOLD, SUN, OLD = 'DD8622','FFBC38','FFDE7A','98511B'
RUBY, VELVET, CLARET, STITCH = 'D1102D','AF1029','770D2C','FFCB49'
GLASS, HONEY, FIRE, HOT = 'FF7F13','FFB722','FF9616','FFEB78'
BRASS = {GILT, GOLD, SUN, OLD}
LIT = {GLASS, HONEY, FIRE, HOT}
FABRIC = {RUBY, VELVET, CLARET, STITCH}

vertices, faces, pigments = [], [], []
frame = 0., 0., 1., 0.
stages = {}


@contextmanager
def local(x=0., z=0., yaw=0.):
    """Set out a new facade, rotating its normal toward local +X."""
    global frame
    old = frame
    xx, zz, u, v = old
    c, s = cos(radians(yaw)), sin(radians(yaw))
    frame = (xx+x*u+z*v, zz-x*v+z*u, c*u-s*v, s*u+c*v)
    try:
        yield
    finally:
        frame = old


def v(x, y, z):
    xx, zz, c, s = frame
    vertices.append((xx+x*c+z*s, -(zz-x*s+z*c), y))
    return len(vertices)-1


def face(indices, paint):
    faces.append(indices)
    pigments.append(paint)


def stage(name):
    count = sum(len(f)-2 for f in faces)-sum(stages.values())
    stages[name] = count


def glue(back, front, color):
    for j in range(len(front)):
        paint = color[j % len(color)] if isinstance(color, list) else color
        face([back[j-1],back[j],front[j],front[j-1]],paint)


def panel(coords, z, thick, color, sides=None):
    # Carved relief extruded back from the given face.
    if sum((p[0]*coords[j-1][1]-p[1]*coords[j-1][0]) for j,p in enumerate(coords))>0:
        coords = coords[::-1]
    front = [v(x,y,z) for x,y in coords]
    face(front,color)
    if thick:
        back = [v(x,y,z-thick) for x,y in coords]
        face(back[::-1],color)
        glue(back,front,sides or color)


def box(x,y,z,w,h,d,color,sides=None):
    w,h = w*.5,h*.5
    panel([(x-w,y-h),(x+w,y-h),(x+w,y+h),(x-w,y+h)],z+d*.5,d,color,sides)


def stroke(path, z, width, color, thick=0., sides=None):
    # Raised continuous interlace, mitred across all its bends.
    last = None
    for j,(x,y) in enumerate(path):
        ia, ib = path[max(0,j-1)],path[min(len(path)-1,j+1)]
        dx,dy = ib[0]-ia[0],ib[1]-ia[1]
        half = .5*width/hypot(dx,dy)
        ax,ay = x+dy*half,y-dx*half
        bx,by = x-dy*half,y+dx*half
        ring = [v(ax,ay,z),v(bx,by,z)]
        if thick: ring = [ring[1],ring[0],v(ax,ay,z-thick),v(bx,by,z-thick)]
        if last:
            if thick:
                glue(last,ring,[sides or color,color,sides or color,sides or color])
            else:
                face([last[0],ring[0],ring[1],last[1]],color)
        elif thick:
            face(ring[::-1],sides or color)
        last = ring
    if thick: face(last,sides or color)


def beam(a,b,z,width,depth,color):
    x,y = a
    dx,dy = b[0]-x,b[1]-y
    f = width*.5/hypot(dx,dy)
    r,s = f*dy,-f*dx
    panel([(x+r,y+s),(b[0]+r,b[1]+s),(b[0]-r,b[1]-s),(x-r,y-s)],z,depth,color)


def post(x,z,profile,n=8):
    # Profile = [height, radius, colour rising to this section].
    prev = None
    for h,r,color in profile:
        rim = [v(x+r*sin((i+.5)*tau/n),h,z+r*cos((i+.5)*tau/n)) for i in range(n)]
        if prev: glue(prev,rim,color)
        else: face(rim[::-1],TAR)
        prev = rim
    face(prev,color if isinstance(color,str) else color[0])


def jewel(x,y,z,w,h,color,n=6):
    rim = [v(x+w*cos(i*tau/n),y+h*sin(i*tau/n),z) for i in range(n)]
    knob = v(x,y,z+min(w,h)*.53)
    for i in range(n): face([rim[i-1],rim[i],knob],color)


def knot(x,y,z,width,height,color=GOLD):
    # A closed double figure-eight with a rhombus clasp.
    points = [(x+width*.47*sin(2*i*pi/18),y+height*.48*sin(i*pi/18)) for i in range(37)]
    stroke(points,z,min(height,width)*.072,color)
    points = [(x+u*width,y+t*height) for u,t in [(0.,.35),(.34,0.),(0.,-.35),(-.34,0.),(0.,.35)]]
    stroke(points,z+.03,min(height,width)*.076,color)
    jewel(x,y,z+.06,width*.1,height*.085,SUN,4)


def arc(x,y,r,h,steps=16):
    return [(x+r*cos(pi*i/steps),y+h*sin(pi*i/steps)) for i in range(steps+1)]


def arch_span(x, spring, z, r, h, thick, color, detail=False):
    line = arc(x,spring,r,h)
    stroke(line,z,r*.155,color,thick,SHADOW)
    stroke(line,z+.025,r*.047,GILT)
    # The voussoirs plunge down to the capital and meet a central keystone.
    for i in [2,5,8,11,14]:
        a,b = line[i]
        jewel(a,b,z+.05,r*.121,r*.121, GOLD if i==8 else BRASS_COLOR,4)
    if detail:
        for side in [-1,1]:
            rail = [(x+side*r*cos(t),spring+h*sin(t)) for t in [i*pi/32 for i in range(17)]]
            stripe = [(px+side*r*.05*cos(k*pi/32)*sin(k*pi*.5),py+h*.06*sin(k*pi/32)*sin(k*pi*.5))
                      for k,(px,py) in enumerate(rail)]
            stroke(stripe,z+.075,.23,SUN)


BRASS_COLOR = 'A95A23'


def banner(x,z,y,length,wide):
    def point(t,u):
        return (x+u*wide*.5 + .45*sin(7*t)*t,
                y-length*t+length*.22*t**6*(1.-abs(u)),
                z+.43*t*sin(9*t)+.15*sin(7*u+t*2.4)+.9*t**3)
    rim = [-1,-.91,-.72,-.41,0.,.41,.72,.91,1]
    prev = None
    for t in [0,.14,.27,.44,.55,.69,.8,.92,.96,1]:
        row = [v(*point(t,u)) for u in rim]
        if prev:
            for j in range(1,len(row)):
                p = STITCH if j in (1,8) or t==1 else [CLARET,VELVET,RUBY,VELVET][j%4]
                face([prev[j-1],row[j-1],row[j],prev[j]],p)
        prev = row
    box(x,y+.1,z,wide+1.2,.42,.49,GILT)
    knot(x,y-length*.36,z+.28,wide*.78,length*.52,STITCH)
    jewel(x,y-length*.74,z+.36,wide*.14,wide*.19,SUN,4)


def brazier(x,z,y,scale=1.):
    sections = [(-.35,.71,TAR),(.24,.82,GILT),(.74,.39,IRON),(2.7,.32,OAK),
                (3.1,1.2,OLD),(3.32,1.32,GOLD),(5.5,1.81,HONEY),(5.81,2.07,IRON),
                (5.96,2.07,GOLD),(6.1,1.26,HOT),(6.83,.76,FIRE),(7.98,.09,HOT)]
    post(x,z,[(y+h*scale,r*scale,m) for h,r,m in sections])
    for k in range(8):
        with local(x,z,k*45):
            beam((0.,y+3.*scale),(0.,y+5.96*scale),1.87*scale,.28*scale,.41*scale,IRON)


def rail(x,y,z,length,height):
    box(x,y+.32,z,length,.65,.86,CHERRY)
    box(x,y+height-.3,z,length,.42,.81,GILT)
    box(x,y+height+.03,z,length,.22,.9,BIRCH)
    n = max(1,round(length/4.5))
    w = length/n
    for k in range(n):
        px=x-w*n*.5+w*(k+.5)
        beam((px+w*.47,y+.51),(px-w*.47,y+height-.54),z-.14,.23,.24,REDWOOD)
        beam((px-w*.47,y+.51),(px+w*.47,y+height-.54),z+.14,.23,.24,GILT)
        jewel(px,y+height*.5,z+.21,.42,.57,GOLD,4)


def arcade(r, n, outer):
    # Ground profile projected at z=0. The outer arcade is cut from laminated oak.
    span=2.*r/n
    for i in range(n+1):
        x = -r+i*span
        post(x,0,[(-6,1.59,IRON),(.55,1.59,IRON),(1.26,1.84,MOSS),
                  (1.86,1.61,IRON),(2.35,1.63,GILT),(2.43,1.2,OLD),
                  (9.95,1.08,OAK),(10.32,1.53,IRON),(10.87,1.53,GILT),
                  (11.47,1.21,CHERRY),(18.64,1.28,OAK),(19.48,1.92,OLD),
                  (20.26,1.92,REDWOOD)],n=8)
        box(x,20.7,.6,3.27,1.61,3.73,TAR)
        box(x,21.22,2.56,2.72,.57,.37,GILT)
        if i<n:
            middle=x+span*.5
            arch_span(middle,10.55,.43,span*.5-1.15,8.94,1.21,REDWOOD)
            for side in [-1,1]:
                beam((middle+side*span*.455,13.5),(middle+side*span*.2,20.73),1.12,.75,.96,CHERRY)
            rail(middle,22,2.55,span-1.1,3.76)
        marker = i%2==0
        box(x,24.09,2.54,1.19,4.14,1.19,REDWOOD)
        box(x,26.24,2.54,1.53,.39,1.46,GOLD)
        if marker:
            brazier(x,2.48,26.4,1.17 if outer and i in (2,6) else .85)
        else:
            banner(x,3.28,25.46,15.86 if outer else 12.7,4.06)
        if outer and marker:
            knot(x,6.57,1.38,1.49,5.2)
    for height,material in [(18.86,TAR),(19.96,REDWOOD),(20.82,OLD)]:
        box(0,height,0,2*r+2.5,1.14,2.87,material)
    for x in [-r+span*.5, r-span*.5]:
        for i in [-1,1]:
            beam((x+i*span*.41,2.65),(x-i*span*.41,10.55),-.87,1.12,1.01,IRON)


def quay():
    # Outer tips x=78, z=42. Rail, braziers and streamers project beyond.
    box(0,21.03,0,158.7,1.36,86.3,CHERRY)
    box(0,21.63,0,159.6,.76,86.8,REDWOOD)
    for j in range(55):
        z = (j-27)*1.56
        split = R.uniform(-19,19)
        for lo,hi in [(-79.4,split),(split,79.4)]:
            box((lo+hi)*.5,22.,z,hi-lo-.085,.29,1.49,R.choice(OAK))
    for yaw in [0,180]:
        with local(0,39*yaw_sign(yaw),yaw):
            arcade(75.,8,True)
    for yaw in [-90,90]:
        with local(75*(1 if yaw>0 else -1),0,yaw):
            arcade(39.,4,False)
    # Piles and scorched lateral braces below the decking, visible from the water.
    for px in [-60.,-30.,0.,30.,60.]:
        box(px,19.32,0,2.92,2.15,81.,TAR)
        for i in [-1.,1.]:
            post(px,i*18,[(-6,1.81,CHERRY),(17.12,1.7,OAK),(18.72,2.31,OLD)])
            with local(px,i*18,90):
                for s in [-1.,1.]: beam((0,11.),(s*9.,19.5),.35,1.3,.93,CHERRY)
    stage("water_arcade")


def yaw_sign(yaw):
    return 1 if yaw==0 else -1


def dragon(y,z,k,bright=True):
    # An original pierced serpent in profile. A deep cut under the jaw and
    # parted teeth separate the gilded skull from the stream of the throat.
    def contour(path):
        return [(x*k,y+h*k) for x,h in path]
    dragon = [(-1.46,-1.3),(-1.18,1.45),(-.54,3.51),(.45,5.23),(.63,6.41),
              (-.59,7.71),(.91,7.53),(1.77,6.95),(3.79,7.62),(3.26,6.39),
              (4.33,5.78),(6.88,5.46),(7.37,6.04),(7.62,4.52),(7.09,3.75),
              (5.78,3.82),(4.41,4.13),(3.52,3.67),(4.07,2.81),(5.1,2.47),
              (6.31,2.15),(5.62,1.44),(4.37,1.45),(3.16,1.84),(2.13,2.74),
              (1.46,1.64),(.94,-1.31)]
    panel(contour(dragon),z+1.04*k,2.08*k,GILT,OLD)
    panel(contour([(-.32,.6),(-.79,2.31),(-2.5,4.5),(-.72,3.94),(-.3,5.83),
                   (.94,4.6),(1.89,3.07),(.41,.4)]),z+.36*k,.72*k,GOLD,OLD)
    for sign in [-1,1]:
        front = z+sign*1.053*k
        stroke(contour([(0.,-.83),(.23,1.52),(1.23,3.73),(1.37,5.48),
                        (2.27,6.24),(3.98,5.4),(7.23,4.9)]),front,k*.49,CHERRY)
        stroke(contour([(0.,-1.2),(.47,1.39),(2.1,3.71),(2.98,4.2),
                        (4.09,4.53),(6.67,4.41)]),front+sign*.04*k,k*.19,SUN)
        stroke(contour([(1.42,6.14),(2.39,6.52),(3.73,5.68)]),front+sign*.061*k,k*.26,GOLD)
        if sign>0:
            jewel(2.66*k,y+5.17*k,front+.03*k,k*.93,k*.7,TAR,8)
            jewel(2.82*k,y+5.3*k,front+.58*k,k*.41,k*.45,HONEY if bright else SUN,6)
            jewel(6.45*k,y+4.98*k,front+.13*k,k*.29,k*.25,SHADOW)
        else:
            panel(contour([(2.1,5.14),(2.74,5.6),(3.32,5.13),(2.75,4.68)]),front,.11,GLASS)
    for a in (4.38,5.55,6.38):
        panel(contour([(a,4.32),(a+.49,4.21),(a+.24,3.21)]),z+.38*k,.76*k,SUN)


def window(x,y,z,w,h,style='single'):
    # Tracery inset in a pointed arch. Clipped diamond laths hug the glass.
    curve = [(0.,1.),(.33,.86),(.455,.738),(.5,.635),(.5,0.)]
    outline = [(-u,t) for u,t in curve[::-1]]+curve[1:]
    def scaled(rise):
        return [(x+u*(w+rise*1.68),y-rise+t*(h+rise*2.35)) for u,t in outline]
    panel(scaled(.68),z,.55,REDWOOD,OLD)
    panel(scaled(.38),z+.13,.38,TAR)
    panel(scaled(0.),z+.2,.22,R.choice([GLASS,HONEY,HONEY]),GILT)
    stroke(scaled(.68),z+.1,.24,GILT)
    stroke(scaled(.025),z+.28,.19,OLD)
    box(x,y-.12,z+.23,w+1.3,.59,.9,GILT)
    if style=='single':
        # Lattice is geometry, so it stays crisp on approaching the quay.
        for side in [-1,1]:
            for row in range(-1,6):
                start = row*.19
                left,right = max(-.5,-start/.64-.5),min(.5,(.94-start)/.64-.5)
                if left>=right-.005: continue
                def point(u):
                    return (x+w*u*side,y+min(.96-.6*abs(u),start+(u+.5)*.64)*h)
                mid = (.96-start-.32)/1.24
                path = [point(left)]
                if left+.01<mid<right-.01: path.append(point(mid))
                path.append(point(right))
                stroke(path,z+.31,.17,CHERRY)
        stroke([(x,y),(x,y+h*.98)],z+.33,.29,CHERRY)
        jewel(x,y+h*.72,z+.37,w*.14,h*.08,GILT,4)
    else:
        for u in [-.22,.22]:
            stroke([(x+w*u,y),(x+w*u,y+h*.83)],z+.35,.21,CHERRY)
        stroke([(x-w*.46,y+.55*h),(x+w*.46,y+.55*h)],z+.36,.2,TAR)


def wall(x,z,y,w,h,n,formal=True):
    # Recessed cloves and ablaze clerestory. Reverse facades face the homeward bend.
    box(x,y+h*.5,z-.63,w,h,1.05,CHERRY)
    span=w/n
    for i in range(n):
        px = x-w*.5+span*(i+.5)
        for j in [-1,0,1]:
            box(px+j*span/3,y+h*.5,z-.095,span/3-.087,h,.19,R.choice(OAK))
        window(px,y+h*.21,z+.39,span*.51,h*.65,'single' if formal else 'beam')
        if formal:
            stroke([(px-span*.425,y+h*.57),(px-span*.35,y+h*.774),
                    (px,y+h*.932),(px+span*.35,y+h*.774),(px+span*.425,y+h*.57)],
                   z+.87,.53,OLD,.62,CHERRY)
            for s in [-1,1]:
                beam((px,y+h*.02),(px+s*span*.47,y+h*.151),z+.47,.44,.45,REDWOOD)
    for i in range(n+1):
        a=x-w*.5+span*i
        box(a,y+h*.5,z+.38,1.13,h,1.43,SHADOW,CHERRY)
        box(a,y+h*.5,z+1.11,.32,h,.21,GILT)
        box(a,y+h*.84,z+.8,1.62,1.22,1.53,OLD)
        box(a,y+1.,z+.7,1.63,1.79,1.57,TAR)
        if formal: jewel(a,y+h*.83,z+1.59,.52,.47,SUN,4)
    for a in [.09,.947]:
        box(x,y+h*a,z+.36,w+1.37,.71,1.88,TAR)
        box(x,y+h*a+.21,z+1.41,w+1.56,.21,.55,GOLD)


def hall(base,w,d,height,nx,nz,formal=False):
    # Four different elevations are assembled in their own frames.
    for sign in [-1,1]:
        with local(0,sign*d*.5,0 if sign>0 else 180):
            wall(0,0,base,w,height,nx,formal)
        with local(sign*w*.5,0,sign*90):
            wall(0,0,base,d,height,nz,formal)
    box(0,base+.13,0,w,.52,d,TAR)
    box(0,base+height-.23,0,w+.9,.74,d+.9,CHERRY)


def roof(w,d,eave,peak,rows,across,k=1.,ornate=1):
    # Front gables at ±Z. Compound curvature of the eaves and pitch is
    # sampled directly so the outline survives at a distance.
    def height(t,u):
        return (eave+(peak-eave)*(1.-t)**1.58
                +(1.17*k*t**12+2.95*k*t)*abs(u)**5)
    def coord(t,u,offset=0):
        return (w*t,height(t,u)+offset,d*u)
    for side in [-1,1]:
        for row in range(rows):
            h,hh=row/rows,(row+1.)/rows
            # Alternating seams and overlapping lips. Underlay catches shadows.
            us=[-1.]+[-1.+(j+.5*(row%2))*2./across for j in range(1-(row%2),across)]+[1.]
            last=None
            for u in us:
                a,b,c=coord(h,u,.09),coord(hh,u,.29),coord(hh,u,-.07)
                ring=[v(side*p[0],p[1],p[2]) for p in (a,b,c)]
                if last:
                    up=[last[0],ring[0],ring[1],last[1]]
                    lip=[last[1],ring[1],ring[2],last[2]]
                    face(up if side>0 else up[::-1],R.choice(SLATES))
                    face(lip if side>0 else lip[::-1],TAR)
                last=ring
        # A continuous soffit with a gilt fascia, and separate end brackets.
        line_count=12
        for j in range(line_count):
            start,end=(j/line_count-.5)*2,((j+1)/line_count-.5)*2
            for i in range(6):
                q=[]
                for t,u in [(i/6,start),((i+1)/6,start),((i+1)/6,end),(i/6,end)]:
                    x,y,z=coord(t,u,-1.15*k)
                    q.append(v(side*x,y,z))
                face(q if side>0 else q[::-1],R.choice(OAK))
            for a,b,col in [(-1.23*k,-.22*k,CHERRY),(-.22*k,.43,GILT)]:
                q=[v(w*side,height(1.,u)+off,d*u) for u,off in [(start,a),(start,b),(end,b),(end,a)]]
                face(q if side>0 else q[::-1],col)
        for j in range(-across//2+1,across//2):
            u=j*2./across
            box(side*(w-.32),height(1.,u)-1.28*k,d*u,.72*k,.94*k,.72*k,OLD)
    # Central ridge inlaid with gold. Smaller carved teeth repeat below the head.
    box(0,peak-.21,0,2.03*k,2.15*k,2*d,REDWOOD)
    box(0,peak+.42,0,2.44*k,.49*k,2*d,GOLD)
    for sign in [-1,1]:
        with local(0,sign*d,0 if sign>0 else 180):
            with local(yaw=-90):
                dragon(peak,0.,k)
            for s in [-1,1]:
                points=[(s*w*t,height(t,1.)) for t in [i/16 for i in range(17)]]
                stroke(points,.41,2.52*k,OLD,1.25*k,CHERRY)
                stroke(points,.49,1.31*k,GOLD)
                stroke(points,.52,.41*k,SUN)
                if ornate:
                    pts=[(x,y-.82*k) for x,y in points]
                    stroke(pts,.58,.19*k,SUN)
                    for x,y in points[2:-1:3]: jewel(x,y,.55,.45*k,.45*k,CHERRY,4)
                end=points[-1]
                crest=[(end[0]-s*2*k,end[1]-.73*k),end,
                       (end[0]+s*1.2*k,end[1]+1.25*k),(end[0]+s*1.12*k,end[1]+3.12*k)]
                stroke(crest,.63,1.08*k,GILT,1.22*k,OLD)
                jewel(crest[-1][0],crest[-1][1],.71,.63*k,k,SUN,4)
            # Recess the gable behind its bargeboard.
            start=eave-1.03*k
            for i in range(-10,10):
                a,b=i/10.,(i+1)/10.
                panel([(w*a,start),(w*b,start),(w*b,height(abs(b),1.)-.44*k),
                       (w*a,height(abs(a),1.)-.44*k)],-.33*k,.48*k,R.choice(OAK))
            span=w*.65
            beam((-w*.94,start+.4),(w*.94,start+.4),.08,.97*k,1.01*k,CHERRY)
            # The angled trusses support an inner fan of leaded lights.
            for s in [-1,1]:
                beam((s*span,start),(0,peak-2*k),-.01,.64*k,.92*k,GILT)
            axis_height=(peak-start)*.76
            if ornate:
                for i in range(-2,3):
                    ii=abs(i)
                    hh=(peak-start)*[.71,.503,.35][ii]
                    if hh>3.:
                        window(i*w*.145,start+.6*k,-.19*k,w*.09,hh,'beam')
            else:
                beam((0,start),(0,peak-.58*k),.07,.97*k,.51*k,GOLD)
                knot(0,start+axis_height*.43,.48,w*.49,axis_height*.73)


def portico():
    # A deep, open vestibule with triple ribs, inner arcade and gilded timber knots.
    # No wall across the entrance. Planks extend underneath to the inner doors.
    for z in (0.,-5.9,-11.7):
        for side in (-1.,1.):
            x=side*18.16
            post(x,z,[(21.98,1.59,TAR),(23.44,1.96,OLD),(24.1,1.45,BRASS_COLOR),
                      (24.59,1.04,GILT),(37.41,1.15,OAK),(38.07,1.45,IRON),
                      (38.71,1.61,GOLD),(45.2,1.05,CHERRY),(52.57,1.36,REDWOOD)])
            if z==0:
                knot(x,31.17,1.15,2.04,11.23)
                banner(x+1.57*side,.61,47.,12.,2.58)
        arch_span(0.,37.11,z+1.,18.06,15.2,1.63,REDWOOD,True)
        box(0,53.08,z,39.4,1.63,1.79,CHERRY)
        for side in [-1.,1.]:
            beam((side*17.66,44.41),(side*9.72,53.1),z+.33,1.47,1.37,GOLD)
    line=arc(0,37.1,18.12,15.12,36)
    for s in [-1.,1.]:
        profile=[(x+s*.78*cos(j*pi/36)*sin(j*pi*.55),
                  y+s*.78*sin(j*pi/36)*sin(j*pi*.55)) for j,(x,y) in enumerate(line)]
        stroke(profile,1.16,.24,SUN)
    for h in [0.,1.,2.]:
        box(0.,22.5+.96*h,2.-1.26*h,25.4-h*1.4,.98,2.86,REDWOOD)
        box(0.,22.91+.96*h,3.5-1.26*h,25.5-h*1.4,.21,.31,GOLD)
    for sign in [-1,1]:
        brazier(sign*14.08,1.25,22.11,1.2)
    # A bright channel in the far doors, surrounded by carved serpent heads.
    panel([(-8,22.3),(8,22.3),(8,37.3),(5,41.),(0,43.),(-5,41.),(-8,37.3)],-11.62,.72,TAR)
    for s in [-1.,1.]:
        panel([(s*.53,24),(s*7.36,24),(s*7.36,37),(s*3.5,40.32),(s*.53,41.84)],
              -11.46,.39,REDWOOD)
        knot(s*3.84,32.83,-11.1,5.98,13.15)
        for h in (26,36.):
            box(s*5.73,h,-11.18,3.31,.75,.39,IRON)
            jewel(s*4.37,h,-10.91,.52,.47,GILT,8)
    box(0.,32.92,-11.03,.64,17.78,.27,HONEY)


def lodge():
    # Longitudinal feast room and stepped side gables. Small offsets keep
    # the eaves on different tiers when seen from below or from the high ridge.
    with local(0,-4.):
        hall(22.,114.,44.,23.,11,4,True)
        with local(yaw=90):
            roof(27.,62.,44.2,65.7,11,46,1.08,1)
    stage("great_hall")
    with local(-16.,31.6):
        # Outside entrance plane 37.6, innermost rib 25.9.
        with local(0,6.0):
            for s in [-1,1]:
                with local(s*18.08,-8.7,90*s):
                    wall(0,0,22.,17.6,30.4,2,True)
            portico()
            with local(0,-9.6):
                # A continuous pitched covering between the portal and nave.
                roof(21.93,10.45,53.48,78.,11,9,.98,1)
    for x,z,yaw,w,d,base,top in [
            (37.,14.1,0.,17.17,11.41,46.9,68.63),(-47.,-15.1,180.,14.76,17.31,49.1,68.93),
            (17.,-22.5,180.,23.24,13.03,51.5,78.6)]:
        with local(x,z,yaw):
            hall(22.,2*w-6.6,2*d-5.7,base-22.,3,2,True)
            roof(w,d,base-.22,top,11,11,.91,1)
            for side in (-1,1):
                beam((side*(w-2.11),base-12.2),(side*(w-.83),base+2.01),
                     d-.14,1.27,1.31,OLD)
            arch_span(0,base-10.8,d-1.01,w-1.48,11.21,1.16,CHERRY,True)
    stage("carved_portals")
    with local(1.8,-3.6):
        hall(48.3,71.,32.,22.35,9,4,True)
        with local(yaw=90):
            roof(19.12,40.65,68.55,84.34,10,31,.91,0)
        with local(1.,.27):
            hall(70.,37.,27.9,19.04,5,3,False)
            roof(22.1,19.,88.62,115.4,15,14,.98,1)
    stage("upper_beacon")


def material(name, rough, metal=0., light=None):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    net=mat.node_tree
    channel=net.nodes.new('ShaderNodeVertexColor')
    channel.layer_name='Gouache'
    surface=net.nodes.get('Principled BSDF')
    net.links.new(channel.outputs['Color'],surface.inputs['Base Color'])
    surface.inputs['Roughness'].default_value=rough
    surface.inputs['Metallic'].default_value=metal
    if light:
        surface.inputs['Emission Color'].default_value=(*light,1.)
        surface.inputs['Emission Strength'].default_value=1.82
    return mat


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    DEST.parent.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    quay()
    lodge()
    mesh=bpy.data.meshes.new('Woven oak on the crown pier')
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    obj=bpy.data.objects.new('Raven Kings Tidehall',mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    paint=mesh.color_attributes.new(name='Gouache',type='BYTE_COLOR',domain='CORNER')
    for args in [('Heartwood',.67), ('Engraved gold',.29,.33), ('Stave windows',.33,0.,(1.,.246,.018)),
                 ('Silk',.53), ('Raven slate',.61,.08), ('Embers',.42,0.,(1.,.523,.106))]:
        mesh.materials.append(material(*args))
    palette = {c: (*[i/255. for i in bytes.fromhex(c)],1.) for c in set(pigments)}
    for f,c in zip(mesh.polygons,pigments):
        idx = 1 if c in BRASS else 2 if c in LIT else 3 if c in FABRIC else 4 if c in SLATES else 0
        if c in {HOT,FIRE}: idx=5
        f.material_index=idx
        for slot in f.loop_indices:
            paint.data[slot].color_srgb=palette[c]
    mesh.calc_loop_triangles()
    minimum = min(t.area for t in mesh.loop_triangles)
    print("LAYOUT",stages,"TOTAL",len(mesh.loop_triangles),"min area",minimum,flush=True)
    for t in mesh.loop_triangles:
        if t.area<1.e-6:
            print("Bad polygon",t.polygon_index,[vertices[i] for i in t.vertices],flush=True)
            raise ValueError('zero area')
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'fjord_hall.blend'),compress=True)
    result=bpy.ops.export_scene.gltf(filepath=str(DEST),export_format='GLB',export_yup=True,
                                      export_cameras=False,export_lights=False)
    assert result=={'FINISHED'}


def verify():
    """Read back binary accessors and triangles. Do not infer shape from object names."""
    data=DEST.read_bytes()
    magic,version,sz,length=struct.unpack_from('<4sIII',data)
    assert magic==b'glTF' and version==2 and sz==len(data)
    doc=json.loads(data[20:20+length])
    buffer=memoryview(data)[28+length:]
    def read(i):
        row=doc['accessors'][i]
        view=doc['bufferViews'][row['bufferView']]
        dtype=np.dtype({5121:'<u1',5123:'<u2',5125:'<u4',5126:'<f4'}[row['componentType']])
        n={'SCALAR':1,'VEC3':3,'VEC4':4}[row['type']]
        step=view.get('byteStride',dtype.itemsize*n)
        origin=row.get('byteOffset',0)+view.get('byteOffset',0)
        return np.ndarray((row['count'],n),dtype,buffer=buffer,offset=origin,strides=(step,dtype.itemsize))
    assert len(doc['meshes'])==len(doc['nodes'])==1
    assert not (set(doc['nodes'][0]) & {'matrix','rotation','translation','scale'})
    assert not doc.get('images')
    batches=doc['meshes'][0]['primitives']
    points=[]
    totals=[]
    area=1e10
    for surface in batches:
        p=read(surface['attributes']['POSITION'])
        c=read(surface['attributes']['COLOR_0'])
        n=read(surface['attributes']['NORMAL'])
        ix=read(surface['indices']).reshape(-1,3)
        assert np.isfinite(p).all() and ix.max()<len(p)
        assert np.isfinite(c).all() and 0<=c.min() and c.max()<=1.001
        assert np.isfinite(n).all() and abs(np.linalg.norm(n,axis=1)-1.).max()<.002
        a,b,d=p[ix].transpose(1,0,2)
        area=min(area,float(np.linalg.norm(np.cross(b-a,d-a),axis=1).min())*.5)
        totals.append(len(ix))
        points.append(p)
    points=np.concatenate(points)
    bounds=np.stack([points.min(axis=0),points.max(axis=0)],axis=0)
    angle=radians(-56)
    world_x=132.+cos(angle)*points[:,0]+sin(angle)*points[:,2]
    stats={'bytes':sz,'draws':len(batches),'triangles':sum(totals),'primitives':totals,
           'bounds_y_up':bounds.tolist(),'minimum_triangle_area':area,'materials':len(doc['materials']),
           'cleared_x_from_flight_lane':float(world_x.min()),'stages':stages}
    (QA/'geometry.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print("GLB",stats,flush=True)
    assert stats['triangles']<195000 and len(batches)<13 and area>1.e-6
    assert max(abs(bounds[:,0]))<=80.01 and max(abs(bounds[:,2]))<=47.01
    assert bounds[0,1]==-6. and 121.<bounds[1,1]<123.01 and world_x.min()>46.


if __name__=='__main__':
    build()
    verify()
