"""The Astrarium, a five-part clock for the suspended port.

Run python -B tools/world_tour_blender.py clockwork_dial. Axes are Godot
metres, +Z outward from the facade. Place the clock hands at local Z=3.65
and Z=4.65. At zero rotation both point to XII. Clockwise is negative Z.
"""
from math import cos, exp, pi, sin, sqrt, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, Carving, blend, material, tone
from tour_paint import painted_glb

ART = ROOT / 'godot/art/clockwork'
ENAMEL, BRASS, AMBER = range(3)
INK, BLUE, VIOLET, AZURE = '110e28', '161348', '322872', '4f598c'
WINE, DARK, BRONZE, RUST = '510f22', '301525', '7a3016', 'b64d16'
OCHRE, GOLD, HONEY, GLINT = 'd67c1f', 'f5a72a', 'ffce58', 'ffeb92'


def spin(x,y,a):
    return x*cos(a)+y*sin(a), y*cos(a)-x*sin(a)


def polar(r,a,z):
    return V((r*sin(a),r*cos(a),z))


class Lathe(Carving):
    def turn(self, profile, n=80, slot=BRASS, half=False, name='turning'):
        """Revolve a painted bevel section around the clock axis."""
        start, size = len(self.vertices), len(profile)
        rings = []
        for j in range(n+int(half)):
            a = pi*(j/n-.5) if half else tau*j/n
            rings.append([polar(r,a,z) for r,z,_ in profile])
        self.piece(rings, lambda j,i,p:profile[i][2],slot,name)
        if not half:
            # Weld the seam instead of capping a cut down the twelve o'clock mark.
            del self.faces[-2:]
            del self.materials[-2:]
            end = start+size*(n-1)
            for i in range(size):
                k = (i+1)%size
                self.faces.append((end+i,end+k,start+k,start+i))
                self.materials.append((slot,False))

    def coin(self, x, y, rings, n, slot=BRASS, smooth=False):
        sections = [[V((x+r*sin(a),y+r*cos(a),z)) for a in (tau*i/n for i in range(n))]
                    for r,z,_ in rings]
        self.piece(sections,lambda j,i,p:rings[j][2],slot,'coin',smooth)

    def emboss(self, polygon, low, high, face, angle=0., slot=BRASS,
               edge=BRONZE, bevel=0., name='inlay'):
        outline = [V(spin(x,y,angle)) for x,y in polygon]
        center = sum(outline,V((0,0)))/len(outline)
        sections = [(low,1.,edge)]
        if bevel:
            sections.append((high-(high-low)*.29,1.,edge))
        sections.append((high,1.-bevel,face))
        rings = [[V((*(center+(p-center)*s),z)) for p in outline] for z,s,_ in sections]
        self.piece(rings,lambda j,i,p:sections[j][2],slot,name)

    def bar(self, a, b, width, low, high, face, angle=0., slot=BRASS):
        s, t = V(a),V(b)
        d = (t-s).normalized()
        n = V((-d.y,d.x))*width*.5
        self.emboss([s-n,s+n,t+n,t-n],low,high,face,angle,slot)


def bezel(g):
    # Enamel dial, machined outer rail, illuminated chapter ring and fine
    # cast brass lips. Radius 41 is measured at the widest part of the bevel.
    g.coin(0,0,[(39.7,0.,DARK),(40.85,.49,BRONZE),(40.85,1.,RUST),
                (40.1,1.19,BLUE),(27.2,1.19,INK),(26.,1.25,BLUE),
                (19.,1.25,VIOLET),(11.,1.25,BLUE)],96,ENAMEL)
    g.turn([(38.4,.85,DARK),(40.9,.82,BRONZE),(41.,1.41,OCHRE),
            (40.78,2.28,HONEY),(40.12,2.64,GLINT),(39.46,2.64,GOLD),
            (39.07,2.12,BRONZE),(38.62,2.12,GOLD),(38.35,1.72,RUST)],96)
    g.turn([(27.16,1.08,RUST),(35.98,1.08,GOLD),(35.98,1.42,'ff9925'),
            (34.8,1.52,'ffda61'),(30.8,1.52,'ffcc4e'),(27.16,1.46,'f89126')],96,AMBER)
    g.turn([(35.38,1.2,DARK),(36.93,1.15,BRONZE),(36.92,1.9,OCHRE),
            (36.37,2.28,GLINT),(35.87,2.21,GOLD),(35.38,1.79,BRONZE)],96)
    g.turn([(26.16,1.13,DARK),(27.88,1.19,BRONZE),(27.8,1.85,OCHRE),
            (27.32,2.26,GLINT),(26.70,2.18,HONEY),(26.1,1.81,RUST)],96)
    g.turn([(19.13,1.21,RUST),(19.47,1.19,BRONZE),(19.44,1.5,GOLD),
            (19.23,1.69,HONEY)],72)
    for i in range(60):
        a = tau*i/60
        major = i%5==0
        w = .34 if major else .15
        g.emboss([(-w,36.77),(w,36.77),(w,38.62),(-w,38.62)],
                 1.14,1.98,HONEY if major else OCHRE,a)
        if major:
            x,y = spin(0,39.78,a)
            g.coin(x,y,[(.93,2.49,BRONZE),(.88,2.78,HONEY),(.59,3.01,GLINT)],8)
        elif i%5 in (2,3):
            g.bar((0,34.55),(0,35.43),.14,1.4,1.59,RUST,a)


def romans(g):
    """Radial inscriptions with flared terminals and split-stroke X and V."""
    y0, y1 = 28.38,34.95
    widths = {'X':4.42,'V':4.26,'I':1.68}
    hours = ('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')
    for k,text in enumerate(hours):
        a = k*tau/12
        divider = a+pi/12
        g.bar((0,27.72),(0,35.51),.145,1.39,1.65,OCHRE,divider)
        g.emboss([(0.,30.44),(.52,31.59),(0.,32.74),(-.52,31.59)],
                 1.46,1.81,RUST,divider,edge=BRONZE,bevel=.13)
        g.emboss([(0.,30.97),(.22,31.59),(0.,32.21),(-.22,31.59)],
                 1.78,1.97,HONEY,divider,AMBER)
        for r,sign in ((27.72,1.),(35.55,-1.)):
            g.emboss([(-.76,r),(.76,r),(0.,r+sign*1.18)],1.45,1.91,
                     GOLD,divider,edge=RUST,bevel=.17)
        left = -.5*sum(widths[c] for c in text)
        for glyph in text:
            x = left+widths[glyph]*.5
            left += widths[glyph]
            if glyph=='I':
                path = [(-.75,0),(.75,0),(.75,.24),(.36,.48),(.36,6.1),(.75,6.33),
                        (.75,6.57),(-.75,6.57),(-.75,6.33),(-.36,6.1),(-.36,.48),(-.75,.24)]
                g.emboss([(x+u,y0+v) for u,v in path],1.48,1.97,WINE,a,ENAMEL,DARK)
                continue
            for side in (-1,1):
                top = x+side*1.59
                bottom = x-side*(1.47 if glyph=='X' else .03)
                width = .36 if side==1 else .44
                path = [(bottom-width,y0),(bottom+width,y0),(top+width,y1-.46),
                        (top+.58,y1-.23),(top+.58,y1),(top-.67,y1),
                        (top-.67,y1-.23),(top-width,y1-.46)]
                g.emboss(path,1.46,1.98+side*.014,WINE,a,ENAMEL,DARK)
                if glyph=='X':
                    g.emboss([(bottom-.66,y0),(bottom+.66,y0),(bottom+.48,y0+.33),
                              (bottom-.48,y0+.33)],1.42,1.94,WINE,a,ENAMEL,DARK)


def star(g,r,a,size):
    points = [(size*u,r+size*v) for u,v in
              [(0,1.25),(.23,.23),(1.,0),(.23,-.23),(0,-1.25),(-.23,-.23),(-1.,0),(-.23,.23)]]
    g.emboss(points,1.22,1.60,GLINT,a,AMBER)


def heavens(g):
    # Twelve wax and wane medallions fill the spaces between the long rays.
    for i in range(12):
        a = tau*(i+.5)/12
        x,y = spin(0,22.92,a)
        g.coin(x,y,[(2.36,1.18,RUST),(2.31,1.64,GOLD),(2.09,1.71,HONEY),
                    (2.00,1.74,INK)],16)
        if i:
            phase = cos(tau*i/12)
            side = 1 if i<=6 else -1
            sections = []
            for j in range(12):
                b = (j/11-.5)*(pi-.10)
                h = 1.98*sin(b)
                width = side*1.98*cos(b)
                sections.append([V((x+width*u,y+h,z)) for u,z in
                                 ((phase,1.68),(1.,1.68),(1.,1.94),(phase,1.94))])
            g.piece(sections,lambda j,k,p: GLINT if k==2 else HONEY,BRASS,'moon')
        # Alternating offset constellations leave the Roman numerals uncluttered.
        for j in range(3):
            angle = a+(-1 if (i+j)%2 else 1)*(.157+.012*j)
            r = 21.6+1.54*j+.37*sin(i*1.2)
            size = .31+.28*(.5+.5*cos(i*1.8+j))
            star(g,r,angle,size)
        # Hairline star charts nest between the hammered sunbeams.
        side = (-1 if i%2 else 1)
        field = [(13.15+.42*sin(2.4*i),a+side*.136),
                 (16.0+.38*cos(1.74*i),a+side*.168),
                 (18.17,a+side*(.093+.026*cos(2.85*i)))]
        for j,(r,b) in enumerate(field):
            star(g,r,b,(.31,.58,.37)[j])
            if j:
                last_r,last_b = field[j-1]
                g.bar(spin(0,last_r,last_b),spin(0,r,b),.069,1.21,1.40,OCHRE)
    for i in range(24):
        a = i*tau/24
        # Hammered ridges on straight major rays and unfurling flame rays.
        length = 25.9 if i%2==0 else 17.6
        cross = []
        for u,w in ((0.,1.04),(.18,.94),(.42,.65),(.65,.44),(.82,.28),(1.,.043)):
            x = sin(u*tau)*.72 if i%2 else 0.
            y = 5.3+u*(length-5.3)
            cross.append([V((*spin(x+dx*w,y,a),z)) for dx,z in
                          ((-1.,1.54),(-.32,2.35),(0.,2.54),(1.,1.64),(0.,1.21))])
        g.piece(cross,lambda j,k,p:(OCHRE,HONEY,GLINT,GOLD,BRONZE)[k],BRASS,'ray')


def sun_height(x,y):
    def lump(u,v,w,h):
        return exp(-((abs(x)-u)/w)**2 - ((y-v)/h)**2)
    crown = sqrt(max(0.,1.-(x*x+y*y)/36.))
    return (6.27+1.85*crown+.28*lump(2.68,-.53,1.4,1.43)
            +.39*lump(2.,1.57,1.54,.51)-.38*lump(2.12,.48,1.26,.68)
            +.63*lump(0.,.04,.58,1.55)+.96*lump(.07,-.71,.76,.51)
            +.24*lump(0.,-2.05,1.56,.83)+.24*lump(0.,-3.45,1.83,.82))


def sun(g):
    # A fixed solar mask sits in front of the hands. Its pin passes through
    # the open pivot bores, leaving both rotating leaves free of the rays.
    g.coin(0,0,[(1.02,1.12,RUST),(1.02,5.64,BRONZE)],20)
    g.coin(0,0,[(6.81,5.24,BRONZE),(7.16,5.71,GOLD),(7.15,6.34,HONEY),
                (6.74,6.65,GLINT),(6.32,6.61,GOLD),(6.02,6.13,RUST)],48)
    rings = [[polar(6.08,tau*i/48,6.09) for i in range(48)]]
    for r in [5.98,5.83,5.59,5.23,4.77,4.3,3.8,3.3,2.8,2.34,1.84,1.37,.93,.51,.12]:
        row = []
        for i in range(48):
            x,y = spin(0.,r,tau*i/48)
            row.append(V((x,y,sun_height(x,y))))
        rings.append(row)

    def pigment(j,i,p):
        rim = min(1., .16+.28*(p.z-6.)+.042*p.y)
        return blend('db6318','ffde64',max(0.,rim))

    g.piece(rings,pigment,BRASS,'solar mask',smooth=True)

    def trace(path,widths,tint,material_id=BRASS):
        pts = [(x,y,sun_height(x,y)+.06) for x,y in path]
        g.tube(pts,widths,tint,material_id,6,'face chasing',wide=1.05)

    for side in (-1,1):
        eye = []
        for j in range(9):
            t = j/8
            x = side*(.91+t*2.49)
            w = .053+.49*sin(pi*t)
            row = []
            for h,d in [(-1.,0.),(0.,.21),(1.,0.),(0.,-.17)]:
                y = .42+w*h+.16*t
                row.append(V((x,y,sun_height(x,y)+.075+d)))
            eye.append(row)
        g.piece(eye,HONEY,BRASS,'eye',True)
        x = side*2.09
        z = sun_height(x,.49)
        g.disk((x,.49,z+.25),Z,.385,.43,.15,DARK,ENAMEL,'iris',10)
        g.disk((x-.11,.64,z+.39),Z,.101,.092,.066,GLINT,BRASS,'glint',6)
        for direction in (-1,1):
            path = [(side*(.91+2.49*t),.42+(.053+.49*sin(pi*t))*direction+.16*t)
                    for t in (j/8 for j in range(9))]
            trace(path,.089 if direction<0 else .15,BRONZE)
        trace([(side*x,y) for x,y in [(.67,1.11),(1.39,1.65),(2.27,1.82),(3.22,1.64),(4.,1.06)]],
              [.08,.205,.23,.18,.041],RUST)
        trace([(side*x,y) for x,y in [(.23,-1.01),(.56,-.90),(.91,-1.07),(1.06,-.79)]],
              [.051,.118,.10,.041],BRONZE)
        trace([(side*x,y) for x,y in [(.62,1.35),(.53,.61),(.58,-.15),(.86,-.64)]],
              [.044,.079,.092,.047],OCHRE)
    trace([(-1.73,-1.88),(-1.1,-2.18),(-.53,-2.16),(0.,-2.24),(.53,-2.16),(1.1,-2.18),(1.73,-1.88)],
          [.05,.13,.16,.14,.16,.13,.05],BRONZE)
    trace([(-1.07,-2.47),(0.,-2.64),(1.07,-2.47)],[.052,.17,.052],HONEY)
    g.emboss([(0.,2.38),(.51,3.44),(0.,4.5),(-.51,3.44)],7.41,8.06,GLINT,
             bevel=.29,edge=OCHRE)
    g.emboss([(0.,2.88),(.29,3.44),(0.,4.1),(-.29,3.44)],8.,8.22,
             HONEY,slot=AMBER,bevel=.23,edge=RUST)


def dial():
    g = Lathe('dial')
    bezel(g)
    romans(g)
    heavens(g)
    sun(g)
    return g


def hand(long):
    g = Lathe('minute' if long else 'hour')
    width, length, eye = (.64,34.72,26.33) if long else (1.08,25.36,16.47)
    g.turn([(1.14,-.33,RUST),(2.46,-.33,DARK),(2.5,.26,GOLD),
            (1.57,.38,HONEY),(1.14,.3,BRONZE)],20)
    for sign, end in ((1,eye-1.51),(-1,8.71)):
        g.emboss([(-width*1.66,sign*1.71),(width*1.66,sign*1.71),
                  (width*1.13,sign*end),(-width*1.13,sign*end)],-.29,.09,INK,slot=ENAMEL)
        g.emboss([(-width*1.15,sign*1.75),(width*1.15,sign*1.75),
                  (width*.61,sign*end),(-width*.61,sign*end)],.03,.29,HONEY,
                 edge=OCHRE,bevel=.1)
    # The pierced fleur-de-lis and separate shoulders cast a distinct shape
    # even when both hands lie directly over the gold rays of the sundial.
    for side in (-1,1):
        blade = [(0.,length),(1.48,length-4.53),(2.11,eye+1.53),
                 (2.38,eye-.2),(1.05,eye-2.02),(.31,eye-2.35),
                 (.41,eye-1.46),(1.31,eye),(1.02,eye+1.09),(.0,eye+2.)]
        outline = [(side*x,y) for x,y in blade]
        g.emboss(outline,-.25,.115,INK,slot=ENAMEL)
        g.emboss([(side*x*.87,eye+(y-eye)*.965) for x,y in blade],
                 .105,.31,HONEY,edge=OCHRE,bevel=.08)
        if not long:
            g.emboss([(side*x,y) for x,y in [(1.2,eye+.5),(3.73,eye+2.89),
                      (3.03,eye+.02),(.44,eye-2.1)]],-.22,.26,GOLD,edge=RUST,bevel=.13)
    g.emboss([(0.,length-.32),(.42,eye+3.67),(0.,eye+2.34),(-.42,eye+3.67)],
             .24,.37,GLINT,edge=HONEY)
    g.emboss([(-1.37,eye-1.43),(1.37,eye-1.43),(.95,eye-2.66),(-.95,eye-2.66)],
             -.23,.32,HONEY,edge=BRONZE,bevel=.18)
    g.coin(0,-8.9,[(1.5,-.29,BRONZE),(1.77,.08,GOLD),(1.38,.26,HONEY),(.97,.33,GLINT)],14)
    g.coin(0,-8.9,[(.89,.30,BLUE),(.77,.39,VIOLET)],12,ENAMEL)
    return g


def tooth(g, angle, root, radius, width, back, front):
    # Slightly splayed roots with a square milled outer land and a bevel on
    # both faces. The two outer corners, not the land centre, set the radius.
    y = sqrt(radius*radius-width*width)
    profile = [(-width*1.28,root),(width*1.28,root),(width*1.1,root+.8),
               (width,y),(-width,y),(-width*1.1,root+.8)]
    sections = []
    for s,z in ((.82,back),(1.,back+.29),(1.,front-.37),(.82,front)):
        sections.append([V((*spin(x*s,(v-root)*s+root+(1.-s)*.45,angle),z))
                         for x,v in profile])
    g.piece(sections,lambda j,k,p: (OCHRE,BRONZE,GOLD,HONEY)[j],BRASS,'tooth')


def gear():
    g = Lathe('gear')
    g.turn([(12.05,-1.84,DARK),(12.63,-2.3,GOLD),(15.17,-2.3,HONEY),
            (15.73,-1.73,GOLD),(15.73,1.73,OCHRE),(15.17,2.3,HONEY),
            (12.63,2.3,GOLD),(12.05,1.84,BRONZE)],64)
    for i in range(24):
        tooth(g,tau*i/24,14.98,18.5,1.12,-1.91,1.91)
    # Pierced web. Each tapered spoke flares into the turning at both ends.
    for i in range(8):
        a = tau*i/8
        rings = []
        for r,w in [(3.6,1.85),(5.3,1.19),(9.35,.79),(11.45,1.11),(12.88,1.92)]:
            rings.append([V((*spin(x*w,r,a),z)) for x,z in
                          [(-1.,-.83),(-.71,-1.29),(.71,-1.29),(1.,-.83),
                           (1.,.83),(.71,1.29),(-.71,1.29),(-1.,.83)]])
        g.piece(rings,lambda j,k,p:(BRONZE,GOLD,HONEY,OCHRE,BRONZE,HONEY,GOLD,RUST)[k],BRASS,'spoke')
        for side in (-1,1):
            g.emboss([(-.19,5.14),(.19,5.14),(.15,11.17),(-.15,11.17)],
                     1.21*side,1.34*side,DARK,a,ENAMEL)
            x,y = spin(0,13.82,a)
            g.coin(x,y,[(.68,side*2.2,RUST),(.58,side*2.45,GOLD),(.42,side*2.58,GLINT)],6)
    for side in (-1,1):
        g.turn([(13.27,side*2.22,BRONZE),(14.32,side*2.22,BRONZE),
                (14.26,side*2.34,GOLD),(13.34,side*2.34,RUST)],64)
        g.coin(0,0,[(4.69,0.,DARK),(4.71,side*1.75,BRONZE),(4.26,side*2.05,HONEY),
                    (3.68,side*2.21,GOLD),(3.29,side*2.21,BRONZE),
                    (2.91,side*2.54,HONEY),(2.41,side*2.71,GLINT)],32)
        g.coin(0,0,[(2.32,side*2.59,DARK),(2.14,side*2.78,INK)],24,ENAMEL)
        g.coin(0,0,[(1.83,side*2.65,BRONZE),(1.84,side*2.83,GOLD),(1.53,side*3.,HONEY)],8)
    return g


def rim():
    g = Lathe('rim')
    # The 55.08 m lip preserves a full 55 m clear radius even along the chords.
    g.turn([(55.08,-1.16,DARK),(55.69,-1.7,BRONZE),(59.84,-1.7,RUST),
            (60.53,-1.08,OCHRE),(60.53,2.85,GOLD),(60.11,3.73,HONEY),
            (59.46,3.73,GOLD),(59.,3.33,OCHRE),(56.75,3.33,GOLD),
            (56.45,3.84,GLINT),(55.94,3.84,HONEY),(55.08,3.,RUST)],80,half=True)
    g.turn([(55.04,-.7,DARK),(55.1,-.7,DARK),(55.1,1.68,INK),
            (55.04,1.68,DARK)],80,ENAMEL,True,'undercut')
    for i in range(23):
        a = pi*((i+.5)/23-.5)
        tooth(g,a,59.68,65.,2.15,-1.07,3.09)
        x,y = spin(0,57.83,a)
        g.coin(x,y,[(.83,3.27,DARK),(.82,3.61,BRONZE),(.61,3.74,RUST)],8)
        g.coin(x,y,[(.6,3.6,OCHRE),(.58,4.19,GOLD),(.43,4.51,GLINT)],6)
        if i==22:
            continue
        a += pi/46
        g.bar((0.,56.49),(0.,59.43),.33,3.18,3.52,DARK,a,ENAMEL)
        g.bar((0.,56.75),(0.,59.1),.11,3.48,3.62,HONEY,a+.004)
    return g


def build():
    ART.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [material('Astrarium · star enamel',.38,.08),
            material('Astrarium · polished brass',.33,.43),
            material('Astrarium · amber glass',.29,.07,(.169,.063,.003))]
    total = 0
    for make in (dial,lambda:hand(False),lambda:hand(True),gear,rim):
        g = make()
        obj = g.finish(mats if g.name=='dial' else mats[:2],release_geometry=True)
        m = obj.data
        m.calc_loop_triangles()
        count = len(m.loop_triangles)
        total += count
        print(g.name,count,'triangles, min area',min(t.area for t in m.loop_triangles),flush=True)
        painted_glb(obj,ART/(g.name+'.glb'))
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.meshes.remove(m)
    print('Total',total,'triangles',flush=True)
    assert total<52000


if __name__=='__main__':
    build()
