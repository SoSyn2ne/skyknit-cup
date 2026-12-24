"""Orchard, street and water props of the moon festival.

All meshes are original, in local Y-up game metres. Rebuild in background
with tools/world_tour_blender.ps1 -Model lantern_garden.
"""
import json
from math import cos, pi, sin, tau, hypot
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, X, Y, Z, bez, blend, material, tone
from tour_paint import painted_glb

ART = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_garden'
WOOD, FLOWER, CANDLE, LEAF, PAPER = range(5)
BARK, INK, BRANCH, TWIG = '451e33','28192f','80403c','a85e49'
CEDAR, GILT, GOLD, CREAM = '7d2931','d27d2e','ffc14c','fff2bb'
ROSE, RED, LAC = 'f45187','bd3658','7a254f'
APRICOT, BLUSH, BLOSSOM, PEARL = 'ffa078','ff9cc1','ffbbd3','fff0ed'
PINE, TEAL, JADE, SAGE, LIME = '103538','166457','288957','65a546','b9d644'
SLATE, BLUE, GLASS, MINT = '263355','346494','34bbd1','98e7bb'


def wood(j,i,p):
    return tone(blend(INK,BRANCH,.38+.39*sin(p.y*.52+i*1.29)),.87+.14*cos(i))


def trunk(g,knots,radii):
    g.tube(knots,radii,wood,WOOD,8,'twisted heartwood',wide=.89)
    for i in range(5):
        a = i*tau/5+.36
        r = V((cos(a),0,sin(a)))
        q = V((sin(a),0,-cos(a)))
        g.tube([V(knots[1])+Y*4.36,r*2.49+q*.56+Y*1.61,r*4.19+q*.74-Y*.01,
                r*(5.14+cos(i*.64))-q*.2-Y*1.25],[1.07,1.44,.92,.21],
               wood,WOOD,5,'raised root')


def petals(g,p,w,h,d,angle,shade,n=8,dense=True,sway=.12):
    # Each spray has a dark heart, a crimped fringe and a rim lit by the moon.
    # Shift the top outwards from its branch and break the radial lobes by hand.
    p = V(p)
    rings = []
    profile = ((-.85,.22),(-.19,.92),(.4,1.),(.94,.37)) if dense else (
        (-.93,.23),(.09,1.),(.94,.39))
    for j,(y,r) in enumerate(profile):
        ring = []
        for i in range(n):
            a = angle+i*tau/n
            lobe = 1.+.16*sin(3*a+angle)+.12*cos(i*3.1+.51*j)
            pitch = y+.153*cos(a*3.4+j)+.115*sin(5.4*a-angle)
            ring.append(p+V(((cos(a)*lobe*r+sway*y)*w,h*pitch,d*sin(a)*r*lobe)))
        rings.append(ring)
    def color(j,i,v):
        t = j/(len(profile)-1)
        pigment = blend(shade[0],shade[1],t**1.22)
        return tone(pigment,.85+.23*sin(i*3.82+j*2.51+angle))
    g.piece(rings,color,FLOWER,'hanging raceme' if not dense else 'blossom spray')


def plum(g):
    knots = [(0,-3,0),(.28,.12,0),(-.66,4.4,.2),(-2.3,7.76,.4),(-2.,11.6,-.5),
             (1.4,14.71,-.5),(4.12,16.51,.3),(5.46,19.2,.62),
             (4.84,22.61,.8),(3.02,24.09,.26),(.77,26.18,.11),(1.33,28.61,.4)]
    trunk(g,knots,[2.29,2.92,2.19,2.02,1.72,1.44,1.65,1.36,.97,.78,.61,.36])
    # The lowest bough sweeps over the canal before turning back up.
    crowns = [
        (4,(-6,10,4),(-9,9,7),(-9.7,13.72,9),4.9,3.37),
        (5,(-5.1,15,-3),(-9,14.4,-3),(-12.8,17.7,-.8),5.28,4.25),
        (5,(4,14.2,-4),(10,13.6,-8),(12.4,17.,-6.1),5.37,3.31),
        (6,(7,16.2,4),(7.71,18.81,10),(9.11,21.,10.51),6.08,3.5),
        (7,(5,19.8,-4),(1.1,19.7,-10),(-1.76,24.,-11.25),6.51,4.2),
        (8,(8.2,23.2,.28),(12.36,22.2,.11),(13.5,26.,-.4),5.4,3.86),
        (9,(-3.41,23.,1.21),(-7.65,21.61,3.4),(-11.,24.75,4.5),6.14,4.54),
        (10,(.11,27.1,1.),(3.2,28.15,2.8),(1.71,30.11,3.71),8.49,4.57)]
    for i,(base,b,c,d,w,h) in enumerate(crowns):
        branch = bez(knots[base],b,c,d,n=5)
        g.tube(branch,[1.21,1.09,.88,.63,.37,.18],wood,WOOD,5,'flowering bough')
        yaw = i*2.31
        side = V((cos(yaw),0,sin(yaw)))
        p = V(d)
        g.tube([branch[2],branch[3]+side*2.41,p+side*w*.89-Y*1.71],
               [.53,.27,.14],BRANCH if i%2 else TWIG,WOOD,4,'spur')
        petals(g,p,w,h,w*.81,yaw,(LAC,PEARL if i%3 else BLOSSOM),9)
        for sign in (-1,1):
            q = p+side*w*.73*sign-Y*h*.39
            petals(g,q,w*.64,h*.81,w*.5,yaw+sign,(RED,BLOSSOM),6,False,.37*sign)
            petals(g,q-Y*h*.67+side*.82,w*.31,h*.66,w*.29,yaw-sign,
                   (LAC,BLUSH if sign>0 else ROSE),5,False,.24)
    # Rosy buds on the oldest junctions catch the light below the canopy.
    for i in (3,5,6,7):
        petals(g,V(knots[i])+Z*1.73,1.24,.89,1.31,i,(RED,BLUSH),5,False,.1)


def willow(g):
    knots = [(0,-3,0),(-.6,.12,0),(.6,4.25,-.57),(2.64,10.5,-.19),
             (1.48,18.7,-.74),(-.62,22.21,.12),(-1.,25.73,1.36),
             (1.66,31.2,1.82),(-1.35,34.8,1.22),(-2.04,39.9,.2)]
    trunk(g,knots,[3.14,3.69,3.08,2.34,2.41,2.13,1.84,1.31,1.04,.47])
    for j in range(7):
        a = j*tau/7.+.58
        r = V((cos(a),0,sin(a)))
        q = r.cross(Y)
        base = V(knots[4+j%4])
        p = r*(11.01+cos(2.9*j)*1.66)+Y*(33.5+4.42*sin(j*5.81))
        branch = bez(base,base+r*5.52+Y*3.,p-r*6.54+Y*5.11,p,n=5)
        g.tube(branch,[1.61,1.32,1.13,.88,.76,.32],wood,WOOD,5,'curving arm')
        g.tiers([(p.x,p.y+h,p.z,w,w*.84) for h,w in
                 ((-2.24,3.2),(.57,7.67),(4.35,6.43),(6.52,2.24))],8,
                [PINE,TEAL,JADE,SAGE],LEAF,'leaf canopy',phase=a,rough=.24)
        for i in range(4):
            t = i/3.-.5
            start = p+q*t*10.91+r*(2.22+2.63*sin(.51+i))+Y*(2.+cos(j*1.57+i))
            length = 18.+3.41*sin(i*1.37-j*4.61)+5.82*sin(a)+3.9*cos(i*3.09+j)
            rings = []
            for k in range(9):
                v = k/8.
                center = start+r*(3.33*sin(pi*v**.72)+1.39*v)-Y*length*v+q*sin(v*8.1+j)
                w = 2.82*(1.-v)**.68+.14
                edge = .75+.22*sin(7.83*v+i)
                rings.append([center+(u*q+z*r*edge)*w for u,z in
                              ((-1.,0.),(-.21,.61),(.27,.41),(1.,-.12),(-.04,-.58))])
            def silk(row,idx,v):
                lit = blend(SAGE,LIME,row*.09) if (j+i)%3 else blend(TEAL,SAGE,row*.12)
                return tone(lit,(.69,.86,1.11,.62,.34)[idx])
            g.piece(rings,silk,LEAF,'drooping sprays')
            # Narrow hanging pairs of leaves alternate along the outer rills.
            if i in (0,2):
                for k in (3,5,6):
                    s = 1 if (k+i+j)%2 else -1
                    c = rings[k][0 if s<0 else 3]
                    tip = c+q*s*1.65-Y*3.98
                    g.tube([c,(c+tip)*.5+q*s*.42,tip],[.14,.58,.042],LIME if k==5 else SAGE,
                           LEAF,3,'willow leaf',wide=.45)
    g.tiers([(-1.,35.61,.1,6.,4.3),(-2.,38.9,.22,11.71,10.1),
             (-1.6,43.74,.45,9.23,7.8),(-2.,46.,.52,3.4,3.9)],
            10,[TEAL,JADE,SAGE,LIME],LEAF,'crown',rough=.18)


def grove(g):
    # Broad, distant shoreline clusters. Each crown follows a different trunk
    # inclination and divides into three painted branches, sharing two draws.
    for j,(x,y,z,sway) in enumerate([(-27.,23.,-2.,-2.9),(-18.,31.,7.,3.44),
                                    (-11.,26.,-9.,-1.84),(2.,33.,-2.,-4.21),
                                    (8.,21.,9.,2.14),(17.,29.,-8.,2.81),
                                    (25.,22.,4.,3.74)]):
        base = V((x,0,z))
        top = V((x+sway,y,z+.11*y*sin(j)))
        path = [base-Y*3.,base,base+Y*y*.24-X*sway*.44,top-Y*y*.46,
                top-Y*y*.19-X*1.48,top]
        g.tube(path,[2.73,2.26,1.95,1.3,.98,.35],wood,WOOD,4,'orchard trunk')
        for i in range(3):
            a = i*tau/3.+j*1.33
            d = V((cos(a),0,sin(a)))
            p = top+d*(7.57-i)-Y*(3.2+i*2.19)
            g.tube([path[3],path[3]+d*3.5,p-d*2.17-Y*.51,p],[1.01,.71,.47,.26],
                   BRANCH,WOOD,3,'fork')
            petals(g,p,7.12,4.31,6.95,a,(LAC,BLUSH if (i+j)%3 else PEARL),6)
            petals(g,p+d*3.86-Y*2.52,3.72,3.46,3.06,a,(RED,ROSE),5,False)
        petals(g,top,7.36,4.5,6.53,j,(LAC,BLOSSOM),5)


def lotus(g):
    # Cupped pads catch moonlight on the crease and turn down at the notch.
    for k,(x,z,y,r) in enumerate([(-2.62,-.34,.28,1.52),(-.7,-1.56,.54,1.81),
                                (2.03,-1.17,.25,1.72),(2.41,1.,.39,1.47),
                                (.27,1.95,.18,1.41),(-1.84,1.46,.36,1.44)]):
        rings = []
        for j,(w,h) in enumerate(((.72,-.09),(1.,.16),(.21,.04))):
            ring = []
            for i in range(8):
                a = i*tau/8.+k*1.48
                d = r*w*(.52 if i==0 else 1.)
                ring.append((x+d*cos(a),y+h+.114*sin(2.*a+j),z+.84*d*sin(a)))
            rings.append(ring)
        g.piece(rings,lambda j,i,p: tone((PINE,SAGE,JADE)[j],1.+.19*cos(i*4.01)),
                LEAF,'lotus pad')
        g.tube([(x*.91,-.35,z*.91),(x,y,z)],.083,TEAL,LEAF,3,'stem')
    g.tube([(.15,-.35,.22),(.1,.53,.07),(-.22,1.41,.04),(-.15,1.74,.15)],
           [.096,.11,.106,.077],JADE,LEAF,3,'stalk')
    for row in range(2):
        count = 8 if row==0 else 5
        for i in range(count):
            a = i*tau/count+.57+row*.44
            d = V((cos(a),0,sin(a)))
            u = Y.cross(d)
            rings = []
            for r,h,w in ((.07,1.61,.13),(.44,1.76,.51),(.84,2.04,.48),(1.47,2.49,.065)):
                center = V((-.15,h+row*(h-1.6)*.54,.16))+d*r*(1.-.51*row)
                rings.append([center+w*(u*b+d*s)-Y*w*m for b,s,m in
                              ((-1.,0.,0.),(.0,.26,.08),(1.,0.,0.),(.0,-.18,.16))])
            g.piece(rings,lambda j,k,p:(RED,BLUSH,BLOSSOM,PEARL)[j],FLOWER,'petal')
    g.tiers([(-.15,1.84,.16,.2,.2),(-.15,2.21,.16,.41,.41),
             (-.15,2.42,.16,.31,.31)],8,[GILT,GOLD,CREAM],CANDLE,'glowing seed')
    g.tiers([(-1.92,-.35,-.67,.11,.11),(-1.66,1.21,-.68,.26,.26),
             (-1.62,1.51,-.7,.31,.31),(-1.59,1.94,-.71,.06,.07)],
            6,[JADE,RED,ROSE,BLOSSOM],FLOWER,'lotus bud')


def wish(g):
    # Open-bottom, eight-facet sky lantern with hand-bound ribs and tail strips.
    profile = [(-.94,.87),(-.52,1.11),(.34,1.36),(1.58,1.42),(2.,1.17)]
    g.tiers([(0,h,0,r,r) for h,r in profile],8,
            ['ff944d','ffe4a1','ffb966','fa6542','d22c46'],PAPER,'dyed paper')
    for h,r in ((-.98,.93),(1.9,1.29)):
        g.tiers([(0,h,0,r,r),(0,h+.1,0,r-.03,r-.03)],8,
                [CEDAR,GOLD],WOOD,'bamboo rim')
    g.tiers([(0,-1.29,0,.23,.23),(.18,-1.04,0,.53,.53),(.02,-.17,.08,.28,.26),
             (-.23,.25,.11,.05,.04)],6,[GOLD,CREAM,APRICOT,ROSE],CANDLE,'oil flame')
    for i in range(4):
        a = i*pi/2.
        d = V((cos(a),0,sin(a)))
        g.tube([d*(r+.014)+Y*h for h,r in profile],.031,CEDAR,WOOD,3,'stay')
        g.tube([-Y*1.19,d*.94-Y*.95],.053,GILT,WOOD,3,'wick ring')
        if i%2==0:
            g.tube([d*.87-Y*.95,d*.92-Y*1.43+Z*.13,d*.76-Y*2.+Z*.08],
                   [.14,.11,.048],RED,WOOD,3,'silk tail',wide=.31)


def lamp(g):
    # An octagonal stone footing rises into three stalk nodes. A hollow eave
    # rings the golden panes and turns up in six little swallowtail corners.
    g.tiers([(0,h,0,r,r) for h,r in ((-.7,1.14),(.24,1.16),(.39,.97),(.7,.97),
               (.78,.78),(1.27,.53),(1.54,.61),(1.74,.53),(3.27,.43),(3.49,.54),
               (3.69,.41),(5.37,.48),(5.66,.78),(5.87,.91))],8,
            [SLATE,BLUE,MINT,TEAL,SLATE,BLUE,MINT,TEAL,SLATE,GOLD,TEAL,BLUE,JADE,SLATE],
            WOOD,'bamboo relief',phase=pi/8)
    g.tiers([(0,h,0,r,r) for h,r in ((5.58,.84),(5.83,1.24),(6.1,1.53),
                                     (6.24,1.52),(6.45,1.12))],6,
            [SLATE,TEAL,BLUE,GOLD,CEDAR],WOOD,'bowl',phase=pi/6)
    g.tiers([(0,h,0,r,r) for h,r in ((6.34,1.04),(6.59,1.1),(7.35,1.17),
                                     (8.14,1.1),(8.31,1.08))],6,
            [GOLD,APRICOT,CREAM,APRICOT,GILT],CANDLE,'paper panes',phase=pi/6)
    roof = []
    for h,r,s in ((8.11,1.11,0.),(8.34,1.81,.35),(8.42,2.05,.49),
                  (8.81,1.3,.04),(9.54,.53,0.)):
        roof.append([(r*cos(a),h+(s if j%2==0 else 0.),r*sin(a))
                     for j,a in enumerate(tau*i/12.+pi/6 for i in range(12))])
    g.piece(roof,lambda j,i,p: (INK,TEAL,GOLD,BLUE,SLATE)[j],WOOD,'upturned eaves')
    for i in range(6):
        a = i*tau/6.+pi/6.
        d = V((cos(a),0,sin(a)))
        c = V((cos(a+pi/6.),0,sin(a+pi/6.)))
        g.tube([d*1.14+Y*6.21,d*1.17+Y*8.49],.12,CEDAR,WOOD,4,'frame')
        g.tube([d*.37+Y*9.53,d*1.29+Y*8.93,d*2.12+Y*8.92],
               [.073,.094,.14],GLASS,WOOD,4,'eave ribs')
        for h in (7.05,7.68):
            g.tube([c*1.04+Y*7.36+c.cross(Y)*.25,c*1.04+Y*h,
                    c*1.04+Y*7.36-c.cross(Y)*.25],.041,BARK,WOOD,3,'lattice')
    g.tiers([(0,h,0,r,r) for h,r in ((9.45,.54),(9.72,.56),(9.89,.28),
              (10.21,.38),(10.59,.21),(11.,.049))],7,
            [INK,JADE,GOLD,GLASS,GILT,CREAM],WOOD,'dew finial')


def export(name,sculpt,limit,box,materials,offset):
    g = Carving(name)
    sculpt(g)
    count = sum(len(face)-2 for face in g.faces)
    assert count <= limit,(name,count,limit)
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    # Keep +Y ground (or centre of the paper balloon) at the game pivot.
    # A grove has a rectangular footprint, isolated trees have circular ones.
    x_size,height,z_size = box
    top = max(v[2] for v in g.vertices)
    if name in ('plum','willow'):
        sx = sz = x_size*.5/max(hypot(x,y) for x,y,z in g.vertices)
        cx = cz = 0.
    else:
        ll = [min(p[i] for p in g.vertices) for i in range(2)]
        ur = [max(p[i] for p in g.vertices) for i in range(2)]
        cx,cz = [(a+b)*.5 for a,b in zip(ll,ur)]
        sx = x_size/(ur[0]-ll[0])
        sz = z_size/(ur[1]-ll[1])
    bottom = min(v[2] for v in g.vertices)
    ground = {'wish':-2.,'lotus':-.35,'lamp':-.7}.get(name,-3.)
    g.vertices = [((x-cx)*sx,(y-cz)*sz,z*height/top if z>0 else z*ground/bottom)
                  for x,y,z in g.vertices]
    radius = max(hypot(x,y) for x,y,z in g.vertices)
    obj = g.finish([materials[i] for i in used],release_geometry=True)
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as stream:
        magic,version,length,size,kind = struct.unpack('<4sIII4s',stream.read(20))
        assert (magic,version,length,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        meta = json.loads(stream.read(size))
    primitives = meta['meshes'][0]['primitives']
    assert len(primitives)==len(used)
    assert sum(meta['accessors'][p['indices']]['count'] for p in primitives)==3*count
    attrs = [meta['accessors'][p['attributes']['POSITION']] for p in primitives]
    lower = [min(a['min'][i] for a in attrs) for i in range(3)]
    upper = [max(a['max'][i] for a in attrs) for i in range(3)]
    assert abs(upper[1]-height)<1.e-4 and abs(lower[1]-ground)<1.e-4
    if name in ('plum','willow'):
        assert abs(radius-.5*x_size)<.001
    else:
        assert abs(upper[0]-lower[0]-x_size)<.001 and abs(upper[2]-lower[2]-z_size)<.001
    obj.location.x = offset
    print('PASS',name,count,'triangles',lower,upper,flush=True)
    return dict(file=path.name,bytes=length,triangles=count,budget=limit,draws=len(used),
                radius=radius,min=lower,max=upper,parts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    materials = [material('Painted cedar and slate',.74),
                 material('Moonlit pink blossoms',.79,0.,(.056,.009,.029)),
                 material('Warm wick and seed cup',.48,0.,(1.37,.57,.12)),
                 material('Leaves by the canal',.72,0.,(.005,.022,.009)),
                 material('Firelit paper',.69,0.,(.35,.081,.018))]
    stats = [export(name,fn,limit,size,materials,x) for name,fn,limit,size,x in (
        ('plum',plum,2700,(34.,34.,34.),0.), ('willow',willow,4500,(36.,46.,36.),43.),
        ('lotus',lotus,800,(8.,3.,6.),71.), ('wish',wish,350,(2.84,2.,2.84),79.),
        ('lamp',lamp,960,(4.1,11.,4.1),86.), ('grove',grove,2500,(74.,37.,38.),135.))]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_garden.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')


if __name__=='__main__':
    build()
