"""Karst gardens and water votives for the Moonlit Lantern Canal.

Positive Z faces the near bank. Keep the soil anchor of the small island at
local (0,2,0). The squat pine stands off centre so a tall blossom can be added.
"""
from math import cos, pi, sin, tau, hypot
from pathlib import Path
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, Y, material, tone
from tour_paint import painted_glb

ART = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_rocks'
STONE, GLOW, SILK = range(3)
ABYSS, INDIGO, SLATE = '132747','293d72','5774a6'
SHALE, SILVER, WET, GRANITE = '7288b7','a3b9c9','275275','6b679a'
PINE, TEAL, JADE, JUNIPER, SAGE = '0b3850','0b5c63','1f9384','52b696','78ba66'
BARK, CEDAR = '41253c','7f4b45'
CREAM, GOLD, AMBER, LACQUER, RED = 'fff2b5','fec153','f18e36','9a293e','f0384a'
ROSE, BLOSSOM, THISTLE = 'f85199','ffc2db','c284f8'


def tuft(g,x,y,z,w,s,phase):
    # A single branch that bends out towards the water before turning upwards.
    def p(a,b,c):
        return (x+w*a*s,y+w*b,z+w*c)
    g.tube([p(0,-.28,0),p(-.06,.16,.02),p(.12,.42,-.04),
            p(.17,.66,0),p(.48,.72,.09),p(.42,.91,.18)],
           [w*r for r in (.09,.077,.063,.056,.038,.021)],BARK,STONE,4,'cliff pine')
    for side in (-1,1):
        g.tube([p(.13,.51,0),p(.2+side*.24,.61,.04),p(.24+side*.4,.64,.11)],
               [w*.052,w*.037,w*.02],CEDAR,STONE,3,'crook')
    for a,b,c,k in ((-.17,.67,.14,.39),(.65,.67,.1,.46),(.38,.93,.18,.52)):
        g.tiers([(*p(a,b+h,c),w*k*r,w*k*r*.79) for h,r in
                 ((-.088,.67),(0.,1.),(.139,.57))],5,
                [PINE,TEAL,JUNIPER],STONE,'pine pad',phase=phase,rough=.17)


def peak(g,x,z,w,d,h,shear,phase,major):
    # Clefts run vertically through offset terraces. The mineral wash follows
    # each rib around the buttress, with a narrow moss edge above the rock.
    sections = [(-22.,1.34,0.,ABYSS),(-.05,1.12,.04,WET),
                (.32*h,.934,.24,INDIGO),(.74*h,.918,.82,SLATE),
                (.89*h,.786,1.06,SHALE),(.963*h,.74,1.,PINE),(h,.43,.94,JADE)]
    if not major:
        sections.pop(2)
    n = 12 if major else 8
    rings = []
    for k,(y,r,f,_) in enumerate(sections):
        ring = []
        for i in range(n):
            a = i*tau/n+phase
            cleft = .72 if i in (2,n-2) else 1.
            width = r*cleft*(1.+.145*sin(5*a+.13*k)+.077*cos(3*a-k*.21))
            a += .057*sin(.73*k+phase)
            height = y if not k else y+h*.031*sin(i*1.83+k*.91)
            ring.append((x+f*shear+w*width*cos(a),height,z+f*2.72+d*width*sin(a)))
        rings.append(ring)
    def tint(row,i,p):
        wash = .54 if i in (2,n-2) else .93+.21*sin(2.31*i+phase)
        return tone(sections[row][3],wash)
    g.piece(rings,tint,STONE,'karst towers' if major else 'shoulder')


def crag(g):
    # An asymmetric saddle between a split overhang and a distant narrow spire.
    profile = [(-21.,-4.,16.8,17.3,56.6,-6.,.87),
               (-4.3,-8.,19.6,18.1,66.8,4.32,.39),
               (25.7,-2.8,11.39,15.74,51.25,6.8,.61),
               (-38.8,1.54,10.74,13.26,25.6,.83,.54),
               (-13.4,12.71,11.86,11.73,36.6,-4.3,.26),
               (3.92,11.7,7.86,10.7,46.8,3.03,.31),
               (17.2,13.38,13.62,14.88,20.61,-1.38,.61),
               (38.45,2.03,10.47,12.9,30.3,1.15,.83),
               (-1.37,20.14,11.6,10.58,14.4,-.8,.54),
               (13.48,-14.4,12.47,8.9,34.01,3.4,.31)]
    for i,fields in enumerate(profile):
        peak(g,*fields,i<3)
    for j in (0,1,2,3,4,6,8):
        x,z,w,d,h,shear,phase = profile[j]
        tuft(g,x+shear*.96,h-.94,z+2.46,10.62+2.9*cos(1.84*j),1 if j%2 else -1,phase)
    # Fractured limestone wedges partly emerging from the lower strata.
    for i in range(10):
        x = -39.+i*8.43
        z = 16.4+6.6*sin(i*.33)
        k = 7.26+4.53*cos(2.5*i)
        g.tiers([(x,-8.,z,7.,5.),(x+.88,1.3,z-.98,6.3,4.81),
                 (x+(.54*i-2.65),k,z-1.87,2.6,2.11)],5,
                [ABYSS,INDIGO,SILVER if i%3==0 else GRANITE],STONE,'scree',
                phase=.36*i,rough=.25)


def rock(g,x,y,z,w,h,d,phase,large):
    profile = [(-1.,1.12,ABYSS),(.16,1.,WET),(.77,.78,SHALE),(.93,.41,JUNIPER)]
    if not large:
        profile.pop(1)
    g.tiers([(x+k*w*.17*sin(phase),y+k*h,z+k*d*.21*cos(phase),w*r,d*r)
             for k,r,_ in profile],8 if large else 5,
            [c for k,r,c in profile],STONE,'rounded granite',phase=phase,rough=.22)


def rushes(g,x,y,z,w,angle):
    p = V((x,y,z))
    for i in range(4):
        a = angle+i*2.47
        v = V((cos(a),0,sin(a)))
        side = Y.cross(v)
        height = w*(.82+.24*sin(i+angle))
        rings = []
        for t,q,r in ((0.,.06,.66),(.62,.19,1.),(1.,.51,.06)):
            c = p+Y*height*t+v*w*q
            rings.append([c+r*w*(side*u+v*b) for u,b in
                         ((-.093,0.),(.061,.039),(.11,-.061))])
        g.piece(rings,lambda j,k,v: (PINE,JADE,SAGE)[j],STONE,'water iris')
    for i in range(2):
        a = angle+i*2.68
        q = p+V((.38*w*cos(a),w*(.81+.24*i),.38*w*sin(a)))
        g.tube([p,q],[w*.037,w*.022],TEAL,STONE,3,'iris stem')
        g.tiers([(q.x,q.y+h*w,q.z,r*w,r*w) for h,r in
                 ((-.05,.032),(.063,.145),(.161,.089))],4,
                [LACQUER,THISTLE if i else ROSE,BLOSSOM],STONE,'iris')


def bank(g):
    for i,(x,y,z,w,h,d) in enumerate(((-23.,-.1,-2.,6.1,3.67,6.82),
        (-15.65,.14,.61,6.85,4.1,6.16),(-7.27,-.03,-2.58,5.47,2.88,5.63),
        (1.24,.27,-1.24,7.4,5.58,6.4),(11.36,-.18,-.37,8.23,3.33,5.56),
        (21.42,.23,-.16,7.69,4.43,5.78))):
        rock(g,x,y,z,w,h,d,i*2.04,True)
    for i in range(10):
        rock(g,-24.+i*5.41,-.38,4.32+.93*cos(i),2.82+cos(i*4.2),1.86+.73*sin(i),
             2.63,i*.84,False)
    for i,(x,h,z,w) in enumerate(((-16.23,1.11,2.1,3.47),(-11.06,1.74,-.43,4.76),
                                  (-4.2,.33,3.28,3.7),(1.76,3.41,-.35,4.69),
                                  (15.91,1.73,-.47,5.4))):
        rushes(g,x,h,z,w,i*1.24)
    g.tiers([(0,-7.,0,27.,5.),(.42,.54,0,25.78,4.7)],8,
            [ABYSS,WET],STONE,'water ledge')


def trained_pine(g):
    # Three contorted knuckles define the long bough above the retaining stones.
    path = [(11.27,1.05,-2.74),(11.91,2.51,-2.34),(13.39,4.63,-1.19),
            (13.91,5.66,.41),(13.16,7.09,1.16),(10.41,8.37,1.19),
            (9.27,10.07,.41),(9.84,12.03,-.11),(12.2,13.04,-.64)]
    g.tube(path,[1.23,1.44,.98,1.12,.89,.69,.61,.43,.18],
           lambda j,i,p: tone(CEDAR,.68+.31*cos(i*3.16+j*.3)),STONE,8,'old heartwood')
    for j in range(4):
        a = tau*j/4.
        d = V((cos(a),0,sin(a)))
        g.tube([V(path[2]),V(path[1])+d*1.22,V(path[0])+d*3.56],
               [.57,.72,.13],BARK,STONE,4,'ground root')
    sprays = [(3,(14.86,6.07,4.93),3.61),(4,(13.39,8.06,-5.26),3.93),
              (5,(7.61,8.7,6.66),4.21),(6,(6.74,11.73,-3.1),3.21),
              (7,(11.17,13.61,.47),4.41)]
    for i,(idx,p,r) in enumerate(sprays):
        v = V(p)
        a = V(path[idx])
        g.tube([a,a.lerp(v,.33)+Y*.31,a.lerp(v,.77)-Y*.42,v],
               [.47,.36,.27,.16],CEDAR,STONE,5,'arm')
        for j in range(2):
            o = v if not j else v+V((r*.48,.64,-r*.41))
            width = r if not j else r*.64
            g.tiers([(o.x,o.y+h,o.z,width*w,width*w*.79)
                     for h,w in ((-.58,.66),(-.03,1.),(.76,.88),(1.19,.39))],7,
                    [PINE,TEAL,JADE,JUNIPER],STONE,'tuft of needles',phase=i*.45+j,
                    rough=.21)


def isle(g):
    # The central disc remains planar to receive a full-size planted willow.
    g.tiers([(0,-10.,0,15.62,14.68),(0,-2.11,0,17.38,16.68),(0,.37,0,16.27,16.41),
             (0,1.28,0,15.22,15.36),(0,1.97,0,14.66,14.43),(0,2.,0,12.58,12.42)],
            20,[ABYSS,WET,GRANITE,SAGE,TEAL,TEAL],STONE,'moss bed',rough=.038)
    for j in range(13):
        a = j*tau/13.
        rock(g,15.*cos(a),-.88,14.98*sin(a),2.83+.17*sin(4.17*j),
             3.32+.47*cos(2.49*j),2.42,j*.71,False)
    for i in range(5):
        a = .74+i*1.25
        rushes(g,14.33*cos(a),.93,14.*sin(a),1.85,i*.87)
    trained_pine(g)


def votive(g):
    g.tiers([(0,h,0,r,r) for h,r in ((-.4,.81),(.05,1.27),(.38,1.14))],
            8,[LACQUER,AMBER,GOLD],STONE,'lotus bowl')
    for j in range(2):
        for i in range(8 if j==0 else 4):
            a = tau*i/(8 if j==0 else 4)+j*pi/8
            f = V((cos(a),0,sin(a)))
            u = Y.cross(f)
            rings = []
            for r,h,w in ((.61,.15,.16),(1.03,.47,.54),(1.86,1.17,.089)):
                center = f*r*(1.-j*.34)+Y*h*(1.+j*.37)
                rings.append([center+w*(u*x+f*z+Y*y) for x,z,y in
                              ((-1.,-.15,.06),(.09,.33,-.16),(.96,-.19,.11))])
            g.piece(rings,lambda k,s,p: (LACQUER,ROSE,BLOSSOM if not j else CREAM)[k],
                   SILK,'folded lotus')
    g.tiers([(0,h,0,r,r) for h,r in ((.42,.67),(1.08,.89),(2.37,.86),(2.57,.68))],
            6,[AMBER,CREAM,GOLD,RED],GLOW,'lit rice paper')
    for i in range(6):
        v = V((cos(i*pi/3),0,sin(i*pi/3)))
        g.tube([v*.89+Y*.96,v*.87+Y*2.6],.052,LACQUER,STONE,3,'canes')
    g.tiers([(0,2.47,0,.93,.93),(0,2.61,0,.96,.96),(0,2.86,0,.39,.39)],
            6,[LACQUER,GOLD,TEAL],STONE,'cover')
    g.tiers([(0,2.77,0,.09,.09),(0,2.89,0,.21,.21),(0,3.,0,.12,.12)],
            5,[RED,GOLD,CREAM],GLOW,'finial')


def export(name,fn,budget,limits,mats,offset):
    g = Carving(name)
    fn(g)
    count = sum(len(face)-2 for face in g.faces)
    assert count<=budget,(name,count,budget)
    radius = max(hypot(x,y) for x,y,z in g.vertices)
    if name=='isle':
        w = 18./radius
        g.vertices = [(x*w,y*w,z) for x,y,z in g.vertices]
    else:
        mx,my,mz,depth = limits
        lo = [min(p[i] for p in g.vertices) for i in range(3)]
        hi = [max(p[i] for p in g.vertices) for i in range(3)]
        cx,cy = [(lo[i]+hi[i])*.5 for i in range(2)]
        sx,sy = 2.*mx/(hi[0]-lo[0]),2.*mz/(hi[1]-lo[1])
        g.vertices = [((x-cx)*sx,(y-cy)*sy,z*my/hi[2] if z>=0. else -z*depth/lo[2])
                      for x,y,z in g.vertices]
    radius = max(hypot(x,y) for x,y,z in g.vertices)
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    obj = g.finish([mats[i] for i in used],release_geometry=True)
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,length,n,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,length,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(n))
    prims = doc['meshes'][0]['primitives']
    assert len(prims)==len(used)
    assert sum(doc['accessors'][p['indices']]['count'] for p in prims)==3*count
    attrs = [doc['accessors'][p['attributes']['POSITION']] for p in prims]
    low = [min(m['min'][i] for m in attrs) for i in range(3)]
    high = [max(m['max'][i] for m in attrs) for i in range(3)]
    if name=='isle':
        assert abs(radius-18.)<1.e-4 and low[1]==-10.
    else:
        assert all(abs(x-y)<.001 for x,y in zip(low+high,[-mx,-depth,-mz,mx,my,mz]))
    obj.location.x = offset
    print('PASS',name,count,low,high,flush=True)
    return dict(file=path.name,triangles=count,budget=budget,draws=len(prims),radius=radius,
                bytes=length,min=low,max=high,parts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    mats = [material('Wet slate and jade pines',.76),
            material('Votive heart',.32,0.,(1.32,.48,.075)),
            material('Dyed silk',.61,0.,(.19,.005,.022))]
    stats = [export(name,fn,limit,box,mats,x) for name,fn,limit,box,x in (
        ('crag',crag,2800,(54.,76.,33.,22.),0.),
        ('bank',bank,1250,(29.,8.,9.,7.),91.),
        ('isle',isle,2400,None,146.),
        ('float',votive,380,(1.85,3.,1.85,.4),176.))]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_rocks.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')


if __name__=='__main__':
    build()
