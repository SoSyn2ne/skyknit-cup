"""Hand-modelled orchard, windbreaks and the swallow cliffs.

Godot metres, +Y up. +Z faces the flier. The grottos are deep recesses in
one continuous limestone escarpment. No textures or hidden backing planes.
Run tools/world_tour_blender.ps1 -Model meadow_orchard.
"""
from pathlib import Path
from math import cos, sin, pi, tau, hypot, sqrt
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, material, tone, blend
from tour_paint import painted_glb

ART = ROOT / 'godot/art/meadow'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_orchard'
SUN, LIME, PEAR, OLIVE = 'f1e650', 'bcd931', '85bb26', '75951b'
FERN, LEAF, PINE, SHADE = '4a931d', '39751d', '1d5532', '143835'
LAUREL, MINT, DEEP = '2e7347', '6ba82d', '093239'
GOLD, APRICOT, ROSE, RED = 'ffa21f', 'ff8335', 'ff3623', 'b41a20'
YELLOW, WHITE, CORAL = 'ffe459', 'fff7ca', 'ff4864'
HEART, CIDER, BARK, ROOTS = 'b87839', '96532a', '643733', '39232b'
CHALK, CREAM, SHELL = 'fff5d9', 'ffe8bd', 'e1d5c3'
BLUE, SLATE, SHADOW, MOTTLING = 'acacc0', '767781', '404454', 'c9b499'
MARL, TURF = 0, 1


def crown(g,x,y,z,r,h,seed,n=8,palette=(PINE,LEAF,PEAR,LIME,SUN),mat=0):
    # Each lobe grows towards the light at a different angle. Lighter tips
    # gather on the upper part and lower folds retain the green reflection.
    rings = []
    for j,(t,k) in enumerate(((-.91,.41),(-.43,.91),(.1,1.),(.67,.73),(1.,.26))):
        ring = []
        for i in range(n):
            a = tau*i/n+seed+.055*sin(j*1.52+seed)
            wave = 1.+.083*sin(3*a+.23*j)+.057*cos(7*a+seed)
            rib = .057*h*sin(2*a+1.07*j) if j not in (0,4) else 0.
            ring.append((x+r*k*wave*cos(a)+t*.133*r*cos(seed),y+h*t+rib,
                         z+r*k*wave*sin(a)*.92+t*.147*r*sin(seed)))
        rings.append(ring)
    g.piece(rings,lambda j,i,p: tone(palette[j],.96+.11*cos(i*2.17+seed)+.07*sin(j+i*4)),
            mat,'bough')


def apple(g):
    # Pollarded trunk and a low fork on the sunny side.
    g.tiers([(0,-3,0,1.32,1.31),(0,.2,0,1.4,1.19),(-.26,1.7,.22,.87,.96),
             (-.57,3.36,.31,.81,.77),(-.32,4.26,.17,.99,.78),(.48,6.92,-.32,.76,.61),
             (.86,8.43,-.41,.79,.57),(.85,10.67,-.75,.45,.49),(.35,14.48,-.21,.21,.28)],
            8,[ROOTS,BARK,CIDER,BARK,HEART,CIDER,BARK,HEART,CIDER],
            detail='pollard',rough=.12)
    for i in range(4):
        a = i*tau/4+.43
        g.tube([(-.41,2.79,.31),(.76*cos(a),1.03,.74*sin(a)),
                (1.68*cos(a),.29,1.52*sin(a)),(2.74*cos(a),-.38,2.69*sin(a))],
               [.46,.62,.38,.19],BARK,0,5,'root')
    crown(g,.16,14.75,-.69,4.11,4.25,.51,9)
    for i,(a,r,h,w,k) in enumerate(((.23,4.27,11.73,3.47,3.69),(1.37,4.21,10.7,3.67,3.09),
                                    (2.62,4.37,12.82,3.24,3.83),(3.76,4.14,10.27,3.34,3.02),
                                    (4.97,4.29,12.56,3.42,3.87))):
        u = V((cos(a),0,sin(a)))
        v = V((-sin(a),0,cos(a)))
        p = V((0,h,0))+u*r
        mid = p*.62+v*.74
        mid.y -= .81
        elbow = p-u*.95-v*.42
        elbow.y -= 2.77
        g.tube([(-.37,4.08,.22),mid,elbow,p],[.68,.52,.43,.18],
               CIDER if i%2 else HEART,0,5,'spur')
        fork = p+v*1.91-u*.78
        fork.y += 1.58
        g.tube([mid,elbow+v*1.16,fork],[.38,.31,.19],BARK,0,4,'fork')
        crown(g,*p,w,k,a+1.,8,(PINE,LEAF,PEAR,LIME,SUN) if i%2 else
              (SHADE,LEAF,FERN,PEAR,LIME))
        crown(g,*fork,w*.66,k*.69,a,6,(PINE,FERN,MINT,LIME,SUN))
        # Scarlet peel, a warm shoulder and a shallow dimple on the top.
        for j in range(4):
            t = -.94+.605*j+.1*sin(i)
            lift = (-.48,-.22,.22,-.39)[(i+j)%4]
            f = p+(u*cos(t)+v*sin(t))*w*(.98-.39*lift*lift)
            x,y,z = f.x,h+k*lift,f.z
            d = .414+.074*cos(3.1*j+1.07*i)
            g.tiers([(x,y-d,z,.44*d,.44*d),(x,y,z,d,d),
                     (x+.08,y+.78*d,z,.63*d,.63*d)],5,
                    [RED,ROSE,APRICOT if j%2 else GOLD],detail='apple',phase=t)


def cypress(g):
    # Narrow, flame-shaped crowns break into leaning sprays along the shaft.
    g.tiers([(0,-3,0,.68,.68),(0,1.1,0,.57,.52),(.08,5.29,-.17,.37,.39)],
            6,[ROOTS,BARK,HEART],detail='stem')
    g.tiers([(0,2.18,0,1.18,1.16),(.06,4.02,-.12,2.08,2.16),
             (-.16,8.32,.02,2.27,2.31),(-.28,11.57,.04,2.36,2.18),
             (.09,15.8,.07,1.79,1.86),(.33,20.31,-.02,1.4,1.33),
             (.74,23.7,-.23,.83,.63),(1.06,26,-.34,.09,.09)],10,
            [DEEP,SHADE,PINE,LAUREL,LEAF,FERN,MINT,LIME],detail='spire',rough=.06)
    for i in range(10):
        a = 2.41*i
        y = 2.98+i*1.43
        r = 1.81 if i<6 else 1.58-.14*(i-6)
        h = 5.78+.91*sin(i*1.78)
        axis = V((cos(a),0,sin(a)))
        g.tiers([(*(axis*(r-.4)+V((0,y,0))),.28,.32),
                 (*(axis*r+V((0,y+h*.41,0))),.88,.79),
                 (*(axis*(r+.14)+V((.05,y+h*.77,.03))),.59,.55),
                 (*(axis*(r+.44)+V((.2,y+h,0))),.09,.09)],5,
                [SHADE,PINE if i%2 else LEAF,FERN,MINT if i<6 else PEAR],
                detail='spray',phase=a)
    for s in (-1,1):
        g.tiers([(.32,19.74,s*.8,.58,.48),(.67,21.31,s*.97,.69,.59),
                 (.81,22.85,s*1.03,.39,.34),(1.11,24.35,s*1.04,.08,.08)],
                5,[PINE,LAUREL,FERN,LIME],detail='leader')


def hedge(g):
    rows = []
    for i in range(10):
        x = -8.5+17*i/9
        d = .85 if i in (0,9) else 1.+.054*cos(i*4.6)
        y = .29*cos(i*1.46)-.17*sin(i*.75)
        rows.append([(x,h+(y if h>0. else 0.),z*d) for h,z in
                     ((-3.,-1.9),(-3.,1.9),(1.91,2.39),(3.71,2.34),
                      (4.46,1.7),(4.79,.09),(4.53,-1.64),(3.68,-2.33),(1.91,-2.41))])
    colors = (DEEP,DEEP,LEAF,FERN,PEAR,LIME,PEAR,FERN,LEAF)
    g.piece(rows,lambda j,i,p:tone(colors[i],.92+.16*sin(j*3.11+i*.4)),0,'box hedge')
    for i in range(10):
        side = -1 if i%3==1 else 1
        x = -7.59+1.68*i
        y = 2.37+1.17*(.5+.5*sin(5.24*i))
        r = .37+.06*sin(i)
        rings = [[(x+r*k*cos(t),y+r*k*sin(t),side*z)
                  for t in (tau*j/5 for j in range(5))]
                 for z,k in ((2.04,.47),(2.53,1.),(2.65,.44))]
        g.piece(rings,lambda j,k,p:(PINE,CORAL if i%3 else WHITE,YELLOW)[j],0,'rose')


def copse(g):
    # Individual trees lean away from the prevailing wind. Breaks between
    # the crowns keep distant hilltop paths and the sky visible.
    for i,(x,z,h,r) in enumerate(((-19.,2.,18.72,6.38),(-10.,-4.,23.95,7.45),
                                  (2.,1.,16.3,6.6),(11.,-2.,20.31,7.77),
                                  (20.17,.74,14.22,5.53))):
        g.tiers([(x,-3.,z,1.11,.93),(x-.31,h*.21,z+.46,.69,.7),
                 (x+.66,h*.53,z,.58,.45)],5,[ROOTS,BARK,CIDER],detail='stem')
        for s in (-1,1):
            g.tube([(x,h*.23,z),(x+.57+s*r*.42,h*.35,z-.61*s),
                    (x+.75+s*.64*r,h*.55,z-.84*s)],[.57,.41,.22],BARK,0,4,'branch')
        crown(g,x+.46,h*.69,z,r*.72,h*.31,i*.71,7)
        for s in (-1,1):
            crown(g,x+.52+s*r*.52,h*(.53+.048*s),z-.9*s,r*.56,h*.23,2*i+s,6,
                  (SHADE,LEAF,FERN,PEAR,LIME))


# Two drowned sea caves. Each entry is (X, half width, spring, rise).
CAVES = ((-21.,15.7,14.8,24.1),(28.1,10.41,10.21,15.5))


def crest(x):
    # Raise the entire cornice as one surface, so the turf, flutes and
    # flowers meet at the same 91.6 m summit without moving the cave mouths.
    return 72.+17.*(x+61.)/122.+1.63*sin(x*.097+.4)+.87*cos(x*.251)


def erosion(x,y):
    depth = 0.
    for center,r,spring,rise in CAVES:
        u = (x-center+.44*sin(.32*y)+.72*cos(.13*y))/r
        v = max(0.,y-spring+.47*cos(.63*x))/rise
        f = max(0.,min(1.,(1.106-sqrt(u*u+v*v))/.31))
        depth = max(depth,f*f*(3.-2.*f))
    return depth


def face(x,y):
    ripple = 1.2*cos(x*.34+.82*sin(y*.071))+.45*sin(x*.93+.017*y)
    z = 13.66+ripple+.69*sin(y*.18)+.47*sin(.63*y+x*.088)
    return z-31.*erosion(x,y)


def bed(g):
    # The top rises from west to east. Each section includes the underside,
    # eroded cave, bevelled lip and the fractured rock on the inland side.
    rows,paint = [],[]
    for ix in range(65):
        x = -59.36+118.72*ix/64
        top = crest(x)
        ring,colors = [],[]
        for j in range(32):
            y = -20.+(top+20.)*j/31
            if j not in (0,31):
                y += .41*cos(.35*x+1.13*j)+.27*sin(.17*x+1.74*j)
            z = face(x,y)
            d = erosion(x,y)
            c = (SHELL if j%7 in (0,1) else CREAM if j%4==1 else CHALK)
            c = blend(c,BLUE,max(0.,.77-y*.022))
            c = blend(c,SHADOW,.87*d)
            if j==31:
                c = MOTTLING
            ring.append((x,y,z))
            colors.append(tone(c,.91+.082*sin(ix*2.39+j*.17)+.09*cos(y*.43)))
        for z,y,c in ((7.,top+.1,SHELL),(-7.,top-.31,MOTTLING),(-22.,top-.73,CREAM),
                      (-25.6,top-5.32,SHELL),(-26.98,top*.72,CHALK),(-25.91,top*.48,SHELL),
                      (-26.93,19.,BLUE),(-26.39,-20.,SLATE)):
            ring.append((x,y,z+.81*sin(x*.21+y*.08)))
            colors.append(c)
        rows.append(ring)
        paint.append(colors)
    g.piece(rows,lambda j,i,p:paint[j][i],MARL,'eroded heart')


def arches(g):
    # Recessed, sloping lips show the thickness of the rock when viewed
    # nearly along the cliff face. The ledges are not ornamental keystones.
    for index,(x,r,h,rise) in enumerate(CAVES):
        for q,w,depth,ink in ((.875,1.04,-1.8,SLATE),(1.007,2.2,2.1,SHELL)):
            path = []
            for i in range(6):
                path.append((-1.,0.,-14.+i*(14.+h)/6))
            for i in range(19):
                a = pi-pi*i/18
                path.append((cos(a),sin(a),h))
            for i in range(1,7):
                path.append((1.,0.,h-i*(14.+h)/6))
            rings = []
            for j,(u,v,y) in enumerate(path):
                xx = x+u*r*q+.31*cos(.86*j)
                yy = y+v*rise*q+.45*sin(.93*j)
                zz = face(xx,yy)+depth
                t = w*(.75+.18*cos(1.12*j)+.25*sin(.79*j))
                # Horizontal clefts remain visible where the pillar meets
                # the arch. The deeper inner ridge remains in cool shadow.
                rings.append([(xx+u*a*t,yy+v*a*t,zz+b) for a,b in
                              ((-.87,-4.5),(-1.,-.18),(-.43,1.67),(.22,2.52),
                               (.93,1.25),(1.,-1.39),(.76,-4.2))])
            g.piece(rings,lambda j,i,p:tone(ink,(.55,.68,.89,.99,1.14,.91,.71)[i]
                                           *(.96+.12*sin(j*.9+index))),MARL,'wave cut')
        # Pale rockfall just inside the mouth catches reflected light.
        for s in (-1,1):
            for j in range(4):
                a = s*(.7-.119*j)
                xx,zz = x+a*r,9.13-1.74*j+1.13*s
                y = 8.1-1.63*j+.38*cos(2.42*j)
                g.tiers([(xx,-3.,zz,3.81,4.1),(xx+.38,y*.71,zz-.31,3.18,3.44),
                         (xx-.72,y,zz-.14,2.04,1.94)],7,
                        [SLATE,BLUE,SHELL],detail='cave talus',rough=.18,phase=j*.76)


def spray(g,x,y,z,r,seed):
    # Tufts of stiff sea thrift, with a few nodding flowers above the grass.
    for j in range(5):
        a = tau*j/5+seed*.82
        u,v = cos(a),sin(a)
        dx,dz = r*u,r*v
        t = r*(.68+.25*sin(2.43*j+seed))
        rings = []
        for f,k,h in ((0.,.21,-.27),(.51,.27,.71),(.96,.038,1.)):
            rings.append([(x+dx*(f+b*k)-dz*s*k,y+t*h,z+dz*(f+b*k)+dx*s*k)
                          for s,b in ((-1.,0.),(.29,.41),(1.,0.))])
        g.piece(rings,lambda m,i,p:(PINE,LEAF,LIME if j%2 else PEAR)[m],TURF,'thrift')
    xx,zz = x+r*.39*cos(seed),z+r*.42*sin(seed)
    k = r*.23
    g.tiers([(xx,y+.24*r,zz,.18,.18),(xx+.11,y+.77*r,zz,.09,.09),
             (xx+.17,y+.97*r,zz,k,k),(xx+.21,y+1.07*r,zz,.52*k,.44*k)],
            4,[LEAF,OLIVE,CORAL if sin(seed)>0. else WHITE,YELLOW],TURF,'blossom',phase=seed)


def cap(g):
    # Turf curls over the seaward lip, revealing the root mat below.
    rows = []
    for i in range(53):
        x = -60.+120.*i/52
        y = crest(x)
        edge = 15.48+1.48*sin(x*.27)+.73*cos(x*.43)
        row = []
        for k,(z,h) in enumerate(((edge-1.,-2.11),(edge+1.35,-1.7),(edge+2.19,-.68),
                                  (edge+2.06,.47),(edge+1.34,1.26),(edge-.7,2.14),
                                  (8.,2.89),(1.,3.74),(-6.,4.16),(-14.,4.33),(-21.,3.26),
                                  (-25.2,1.32),(-26.57,-.44),(-25.34,-2.86))):
            wave = .52*cos(x*.29+k*.56)+.38*sin(x*.082+k*.74)
            row.append((x,min(92.,y+h+wave),z))
        rows.append(row)
    colors = (BARK,ROOTS,HEART,LEAF,FERN,PEAR,LIME,PEAR,PEAR,LIME,PEAR,FERN,LEAF,BARK)
    g.piece(rows,lambda j,i,p:tone(colors[i],.9+.14*sin(j*.53+.57*i)),TURF,'turf lip')
    for j in range(11):
        x = -54.+9.67*j+1.8*cos(3.71*j)
        z = 13.68+1.72*sin(j*.91)
        y = crest(x)+2.02
        spray(g,x,y,z,1.42+.26*sin(j*.71),j*.71)


def pilasters(g):
    # Heights are chosen individually. Columns over a cave terminate on
    # its arch, leaving the shadowed vault recessed by more than 25 metres.
    spurs = [
        (-57.21,-20.,5.64,16.7),(-51.17,-16.,4.62,19.),(-44.52,-19.,5.17,14.2),
        (-39.23,-18.,3.99,16.9),(-34.32,36.8,4.5,15.4),(-28.,43.2,5.12,16.4),
        (-21.43,45.2,5.12,15.85),(-15.08,43.7,4.61,16.02),(-9.56,38.81,4.13,15.86),
        (-3.08,19.4,4.73,17.16),(1.9,-18.,5.51,17.22),(8.16,-20.,5.38,19.31),
        (14.82,-18.,4.58,17.61),(19.41,27.01,3.87,15.3),(25.72,31.65,4.96,16.3),
        (32.02,29.06,4.39,17.91),(37.75,23.7,4.73,17.85),(43.22,-17.,5.19,17.22),
        (49.16,-19.,4.86,17.24),(55.92,-20.,6.16,15.82)]
    for i,(x,base,w,z) in enumerate(spurs):
        top = crest(x)+.42*sin(i*1.61)
        depth = 5.9+.93*cos(i*1.31)
        def stem(f,a):
            drift = .74*sin(4.27*f+i*.9)+.3*cos(8.1*f+i)
            swell = 1.+.091*sin(12.2*f+i)+.034*cos(38.*f)-.15*f
            return (max(-64.,min(64.,x+drift+w*swell*cos(a))),
                    base+(top-base)*f,
                    z+depth*swell*sin(a)+sin(i+7.2*f))
        rings = []
        colors = (SLATE,BLUE,SHELL,CHALK,SHELL,MOTTLING,CREAM,CHALK,SHELL,
                  BLUE,SHELL,CHALK,CREAM,SHELL,MOTTLING)
        for k,t in enumerate((0.,.046,.17,.261,.315,.334,.352,.49,.58,.602,.615,.73,.87,.966,1.)):
            ring = []
            for j in range(9):
                a = tau*j/9+.27*i
                xx,yy,zz = stem(t,a)
                if k not in (0,14):
                    yy += .21*sin(2*a+.27*i)+.29*sin(1.75*t+a)
                zz += .33*cos(a*4+1.88*t+i)
                ring.append((xx,yy,zz))
            rings.append(ring)
        g.piece(rings,lambda j,k,p:tone(colors[j],.91+.099*cos(k*2.6+i)),MARL,'chalk flute')
        # Narrow mineral fissures run down from the water-stained seams.
        for j in range(2):
            f = (.95 if j else .61)-.073*sin(2.*i)
            pts = []
            for k in range(6):
                a = 1.18+j*.58+.094*sin(3.37*k+i)+.06*cos(.5*k)
                xx,yy,zz = stem(f-.071*k,a)
                pts.append((xx,yy,zz+.18))
            g.tube(pts,[.17,.18,.21,.14,.086,.036],
                   BLUE if j else MOTTLING,MARL,3,'fissure')
        # A narrow return of green over a lower bed of crumbly flint.
        h = top-.64+.71*sin(i*2.33)
        g.tiers([(x,h-3.07,z,w*.89,depth*.91),(x,h-1.38,z+.17,w*.99,depth*1.01),
                 (x,h-.51,z,w,depth*1.03),(x,h+.38,z-.27,w*.93,depth),
                 (x,h+1.46,z-.75,w*.74,depth*.77)],10,
                [HEART,ROOTS,LEAF,FERN,PEAR],TURF,'buttress turf',phase=.4*i,rough=.055)
        if i%2==0:
            spray(g,x+.57,h+1.25,z+1.74,1.48,i)
        if i%3!=1:
            # Interrupt the vertical rhythm with detaching blade-like flakes.
            h = base+.4*(top-base)+3.17*sin(i)
            g.tiers([(x,base,20.,w*.63,3.61),(x-.85,base+.21*(h-base),20.,w*.62,4.34),
                     (x-.31,h-2.,20.12,w*.51,4.11),(x+.6,h,20.3,w*.42,2.16),
                     (x+.56,h+.67,20.27,w*.36,1.98)],8,
                    [BLUE,SHELL,CREAM,CHALK,OLIVE],MARL,'fissured spur',rough=.07,phase=i*.34)


def chalk(g):
    bed(g)
    arches(g)
    pilasters(g)
    cap(g)
    # Short terraces of fractured stone and hanging turf interrupt the cliff.
    for i,(x,y,z,r) in enumerate(((-51.,35.,23.,8.1),(-44.,26.,20.,5.28),(-34.,57.,19.,9.61),
                                  (-15.,51.,20.4,7.58),(-3.,39.,22.51,5.68),(6.,23.,22.17,6.35),
                                  (16.,30.,21.6,7.32),(27.,46.,20.24,6.11),(42.,43.,21.44,7.16),
                                  (48.,28.,20.45,5.23),(54.,64.,21.52,5.81))):
        g.tiers([(x-.54,y-5.74,z-2.1,r*.37,2.09),(x+.41,y-2.11,z-1.23,r*.73,4.74),
                 (x,y-.86,z-.42,r,4.11),(x+.27,y,z-.52,r*.94,4.3),(x,y+.66,z-.54,r*.81,3.81)],
                10,[SLATE,CREAM,SHELL,HEART,LEAF],MARL,'shelf',phase=i*.38,rough=.12)
        crown(g,x+.39,y+1.5,z-.51,r*.4,1.72,i,7,(PINE,LEAF,MINT,PEAR,LIME),TURF)
        spray(g,x-r*.41,y+.54,z+.49,1.31,i*.76)


def export(sculpt,materials,budget,x_limit,y_limit,z_limit):
    name = sculpt.__name__
    g = Carving(name)
    sculpt(g)
    tri_count = sum(len(face)-2 for face in g.faces)
    radius = max(hypot(x,z) for x,z,y in g.vertices)
    print(name,tri_count,'triangles, radius',radius,flush=True)
    assert tri_count<=budget
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        meta = json.loads(f.read(length))
    parts = meta['meshes'][0]['primitives']
    assert len(parts)==len(materials) and len(meta['nodes'])==1
    assert sum(meta['accessors'][p['indices']]['count'] for p in parts)==3*tri_count
    assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in parts)
    points = [meta['accessors'][p['attributes']['POSITION']] for p in parts]
    low = [min(a['min'][i] for a in points) for i in range(3)]
    high = [max(a['max'][i] for a in points) for i in range(3)]
    print(name,'Y-up bounds',low,high,flush=True)
    assert max(abs(low[0]),abs(high[0]))<=x_limit
    assert max(abs(low[2]),abs(high[2]))<=z_limit
    assert low[1]==(-20. if name=='chalk' else -3.)
    assert y_limit-2.5<=high[1]<=y_limit
    return obj,dict(file=path.name,bytes=size,triangles=tri_count,draws=len(parts),
                    min=low,max=high,radius=radius,parts=dict(g.parts))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    leaves = material('Orchard · boughs and fruit',.79)
    rock = material('Orchard · ancient limestone',.87)
    parts = ((apple,1900,8.7,19.,8.7,-50.),(cypress,670,2.93,26.,2.93,-32.),
             (hedge,455,8.51,5.29,2.67,-13.),(copse,1320,28.,24.,13.,29.),
             (chalk,25100,64.1,92.,28.,0.))
    audit = {}
    for sculpt,budget,x,y,z,offset in parts:
        mats = [rock,leaves] if sculpt is chalk else [leaves]
        obj,audit[sculpt.__name__] = export(sculpt,mats,budget,x,y,z)
        # Keep the five original meshes apart in the editable scene.
        obj.location.x = offset
        obj.location.y = 62. if sculpt is chalk else 0.
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meadow_orchard.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('PASS meadow orchard',len(audit),'meshes',flush=True)


if __name__ == '__main__':
    main()
