"""Hesperides, the wind gardens on the white marble shelves.

All coordinates are in Y-up game metres. The cliff garden hangs from Y=0
with +Z pointing out of the rock. The individual trees have circular bounds.
Export via tools/world_tour_blender.ps1 -Model whale_orchard.
"""
import json
from math import cos, sin, pi, tau, hypot
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, X, Y, Z, material, tone, bez
from tour_paint import painted_glb

ART = ROOT/'godot/art/whale'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_orchard'
SHADE, BARK, CEDAR = '442035','632f25','a3552d'
MYRTLE, PINE, LEAF, MOSS, PEAR, LIME = '103934','1b542e','458420','77a124','a9c92b','cfdb46'
BURNT, TANGERINE, GOLD, SUN, BUTTER = 'ae390c','ff790d','ffac13','ffe455','fff190'
PLUM, CRIMSON, CORAL, PEACH, BLUSH = '8d3056','ce4662','ff7c65','ffb7a4','ffe1dd'
IVORY, PALE, MAUVE, PURPLE = 'fff7e4','f4c9ff','ce71f1','8540ae'
GREEN = (MYRTLE,PINE,MOSS,PEAR)
ROSE = (PLUM,CRIMSON,PEACH,BLUSH)
SIDES = (-1,1)


def wood(row,i,p):
    return tone(BARK if i%3 else CEDAR,.87+.22*sin(p.y*1.43+i*2.78))


def cloud(g,p,w,h,d,phase,colors=GREEN,n=7,full=True):
    # Sun-facing planes open into shallow lobes, with a darker, broken edge
    # below. Each crown curls towards the lee side of its own branch.
    profile = ((-.81,.45),(-.33,.98),(.39,1.),(.93,.45)) if full else (
        (-.8,.44),(.04,1.),(.96,.48))
    rings = []
    for row,(y,r) in enumerate(profile):
        ring = []
        for i in range(n):
            a = i*tau/n+phase+.11*row
            t = r*(1.+.17*sin(4.7*a+row*.19)+.095*cos(i*3.1+phase))
            elev = y+.155*sin(4.6*a)+.104*cos(3.01*i+row)
            ring.append(p+V(((t*cos(a)+.13*elev)*w,elev*h,t*sin(a)*d)))
        rings.append(ring)
    def wash(j,i,v):
        c = colors[j if full else (0,2,3)[j]]
        return tone(c,.91+.19*sin(4.29*i+phase)+.15*cos(2.96*j+i))
    g.piece(rings,wash,detail='blossom crown' if colors[0]==PLUM else 'layered leaves')


def blade(g,p,direction,w,deep=PINE,lit=PEAR,axis=Z):
    side = direction.cross(axis).normalized()
    rings = []
    for t,r,k in ((0.,.093,0.),(.56,1.,.29),(1.,.051,-.06)):
        o = p+direction*t+axis*w*k
        rings.append([o+w*r*(side*x+axis*z) for x,z in ((-1.,0.),(.06,.43),(.95,-.13))])
    g.piece(rings,lambda j,i,v: lit if j==2 or i==1 else deep,detail='leaf blade')


def trunk(g,knots,widths):
    g.tube(knots,widths,wood,0,8,'trunk',wide=.91)
    for j in range(4):
        a = .57+j*pi/2.
        d = X*cos(a)+Z*sin(a)
        # Exposed roots arch before entering the earth.
        g.tube([V(knots[2]),Y*.66+d*1.81,d*(3.63+.61*cos(a*3.))-Y*.67],
               [1.13,.91,.17],wood,0,4,'root')


def fruit(g,p,r,heading,anchor,far=False):
    unit = V((cos(heading),0,sin(heading)))
    g.tube([p+Y*.53*r,anchor.lerp(p,.36)],[.076*r,.13*r],PINE,0,3,'stem')
    shape = ((-.88,.41),(-.29,.96),(.59,.85),(.91,.39))
    if far:
        shape = ((-.87,.47),(.09,1.),(.88,.41))
    g.tiers([(*(p+Y*h*r),w*r,w*r*.92) for h,w in shape],5 if far else 6,
            [BURNT,TANGERINE,SUN] if far else [BURNT,TANGERINE,GOLD,SUN],
            detail='mandarin',phase=heading,smooth=True)
    blade(g,p+Y*.81*r,unit*1.46*r+Y*.38*r,.56*r,LEAF,LIME,Y)


def orange(g):
    knots = [(0,-3,0),(.03,0,0),(.37,2.89,-.52),(-.44,5.61,-.44),
             (.52,8.21,.37),(1.31,11.28,.72),(.23,14.21,.36),(-.27,18.93,-.87)]
    trunk(g,knots,[2.19,2.34,1.62,1.4,1.08,.83,.61,.37])
    branches = [(3,(-5.4,7.1,1.6),(-7.33,9.84,4.81),(-8.47,13.32,4.58),5.39),
                (3,(4.23,6.32,2.47),(5.41,11.09,8.42),(6.61,12.37,7.92),5.64),
                (4,(1.37,10.81,-4.53),(-3.62,12.41,-7.22),(-3.49,15.43,-8.46),5.69),
                (4,(7.71,11.1,-1.13),(7.17,13.32,-3.12),(9.76,15.64,-2.7),6.2),
                (5,(-2.48,12.71,1.43),(-2.36,15.41,7.3),(-2.11,16.58,7.94),5.71),
                (5,(-5.14,13.81,-1.33),(-4.76,16.67,-3.4),(-8.24,17.46,-2.55),5.76)]
    for i,(base,a,b,c,w) in enumerate(branches):
        p = V(c)
        r = V((p.x,0.,p.z)).normalized()
        side = r.cross(Y)
        path = bez(knots[base],a,b,c,n=4)
        g.tube(path,[.89,.81,.56,.36,.18],wood,0,5,'orchard limb')
        g.tube([path[2],path[3]-2.56*side,p-3.43*side-1.49*Y],
               [.47,.34,.11],CEDAR,0,4,'spur')
        cloud(g,p,w,3.66,w*.84,i*1.54,n=9)
        cloud(g,p-side*w*.57-Y*1.68,w*.62,2.21,w*.53,i*.77,n=6,full=False)
        # Mandarins alternate high and low along the exposed lip of each spray.
        for j in range(3):
            q = p+side*w*((j-1)*.55)+r*w*(.57+.27*sin(j*2.2))-Y*(1.55+.81*cos(j*3.31+i))
            fruit(g,q,.98+.13*sin(i+j*1.71),i*.79+j*2.01,p)
        for j in range(4):
            q = p+r*w*.7+side*w*(j*.34-.49)-Y*.36
            blade(g,q,r*2.13+side*(j-1.5)*.55-Y*(1.83+.48*cos(j)),.96,LEAF,LIME)
        for j in SIDES:
            q = p+r*w*.69+side*w*j*.33+Y*1.27
            g.tiers([(*(q+Y*h),r0,r0) for h,r0 in ((-.48,.21),(0.,.65),(.48,.24))],
                    5,[MOSS,IVORY,BUTTER],detail='orange blossom')
    cloud(g,V((-1.71,20.1,-.46)),7.96,4.13,7.52,.45,n=8)
    cloud(g,V((4.57,18.84,2.36)),5.89,3.57,5.69,.16,n=8)


def flower(g,p,r,direction,pigment):
    f = direction.normalized()
    u = f.cross(X if abs(f.x)<.88 else Z).normalized()
    v = f.cross(u)
    for i in range(5):
        a = i*tau/5.
        stem = p+(u*cos(a)+v*sin(a))*.96*r
        g.tube([p,stem+f*.33*r],[.11*r,.52*r],pigment,0,3,'petal',wide=.44)
    g.tube([p-f*.13*r,p+f*.42*r],[.38*r,.26*r],GOLD,0,3,'anthers')


def rose(g):
    knots = [(0,-4,0),(-.08,-.28,-.44),(-.11,3.87,-.91),(.71,6.66,-1.29),
             (3.44,8.78,-1.36),(4.67,11.82,-1.36),(4.37,15.75,.32),
             (6.41,19.23,.87),(7.53,21.71,-.64),(7.08,25.13,-.41)]
    trunk(g,knots,[2.2,2.54,1.88,1.77,1.47,1.49,1.37,1.01,.66,.39])
    crowns = [(3,(-4.16,9.7,3.2),(-8.48,8.81,5.3),(-12.4,15.3,5.7),5.96),
              (4,(5.14,12.26,-5.43),(12.21,12.1,-9.13),(14.2,16.57,-8.16),6.84),
              (5,(2.64,13.7,7.19),(1.72,12.08,10.5),(-1.43,18.74,12.04),7.39),
              (5,(-1.88,14.91,-6.59),(-6.29,14.63,-8.41),(-8.59,20.65,-9.44),7.1),
              (6,(7.79,16.19,3.71),(12.74,16.29,6.21),(15.4,21.63,5.18),7.02),
              (7,(1.17,19.81,-.87),(-2.34,23.51,3.6),(-5.78,24.38,2.4),8.85),
              (8,(5.71,23.45,-2.04),(6.16,24.91,-3.87),(5.17,27.31,-3.14),8.07)]
    for i,(base,a,b,c,w) in enumerate(crowns):
        path = bez(knots[base],a,b,c,n=5)
        g.tube(path,[1.11,.92,.83,.66,.44,.21],wood,0,5,'rose limb')
        p = V(c)
        r = V((p.x,0.,p.z)).normalized()
        side = Y.cross(r)
        cloud(g,p,w,4.35,w*.79,i*.46,ROSE,8)
        for sign in SIDES:
            q = p+side*sign*w*.7-Y*1.92
            g.tube([path[2],path[3]+side*sign*2.31,q],[.51,.37,.16],BARK,0,4,'twig')
            cloud(g,q,w*.61,3.4,w*.54,sign+i,ROSE,6,False)
            cloud(g,q-side*sign*2.84+r*4.12+Y*1.41,w*.41,2.63,w*.38,i*2.71,
                  (PLUM,CORAL,BLUSH,IVORY),6,False)
            flower(g,q+r*w*.42+Y*.37,1.36,r+Y*.14,BLUSH if i%3 else IVORY)
        # Short shoots dangling from the windward side of the crown.
        g.tube([path[3],p+r*w*.41-Y*2.3,p+r*w*.47-Y*4.76],
               [.39,.27,.11],CEDAR,0,4,'bud spur')
        cloud(g,p+r*w*.49-Y*4.29,1.66,1.89,1.44,i*.64,ROSE,5,False)


def citrus(g):
    for j,(x,z,h,s) in enumerate(((-17.4,-2.29,15.37,-1.),(-6.33,3.88,12.55,1.),
                                   (4.71,-3.87,17.34,-1.),(15.37,4.36,14.42,1.))):
        p = V((x,0.,z))
        q = p+X*2.28*s+Y*h
        path = [p-Y*4.,p,p+X*.72*s+Y*h*.36,q-Y*h*.27,q]
        g.tube(path,[1.87,1.81,1.07,.74,.24],wood,0,5,'citrus bole')
        for side in SIDES:
            g.tube([path[2]-Y*2.47,p+X*2.77*side-Y*.32],[.69,.31],BARK,0,3,'root')
        for i in range(3):
            a = j*.55+i*tau/3.
            v = X*cos(a)+Z*sin(a)
            tip = q+v*4.52-Y*(2.87+cos(i*3.1))
            g.tube([path[2],.5*(path[2]+tip)+v*1.17,tip],[.88,.53,.19],BARK,0,3,'citrus fork')
            cloud(g,tip,4.86,3.32,4.19,j+i*.24,n=7,full=False)
            for sign in SIDES:
                fruit(g,tip+v*3.61+v.cross(Y)*1.74*sign-Y*1.41,1.06,a+.37*sign,tip,True)
        cloud(g,q,5.91,3.64,5.59,j*1.72,n=8,full=False)


def daisy(g,p,axis,r,pigment):
    f = V(axis).normalized()
    u = f.cross(X).normalized()
    v = f.cross(u)
    rings = []
    for scale,h in ((.19,-.26),(1.,.24),(.42,.12)):
        rings.append([p+r*(f*(h+.13*sin(3.24*i))+scale*(1. if i%2 else .71)*
                      (u*cos(i*pi/3.)+v*sin(i*pi/3.))) for i in range(6)])
    g.piece(rings,lambda j,i,q: (TANGERINE,pigment,IVORY)[j],detail='daisy fan')
    g.tube([p,p+f*.47*r],[.43*r,.31*r],GOLD,0,4,'pollen')


def flowers(g):
    # The rosette of grass is the foreground. No upright camera-facing cards.
    cloud(g,V((0.,.16,-.39)),6.14,.63,2.26,.37,n=6,full=False)
    for i,(x,h,z) in enumerate(((-6.89,1.07,-.41),(-4.11,1.57,1.18),
                                (-2.83,2.17,-2.),(.13,.96,1.8),
                                (1.61,1.74,-1.44),(4.52,2.14,.24),(6.25,1.34,-1.22))):
        p = V((x,h,z))
        foot = V((x*.92,-.28,z*.81))
        g.tube([foot,p],[.14,.093],LEAF,0,3,'stem')
        daisy(g,p,(.43*sin(i*4.42),1.,.52+.21*cos(i)),1.03+.27*sin(i*1.64),
              (IVORY,SUN,IVORY,CORAL,IVORY,BUTTER,BLUSH)[i])
        for side in SIDES:
            blade(g,foot,V((side*(1.12+.47*sin(i)),.87+.64*cos(i*2.03),1.45)),
                  .65,LEAF,PEAR,Y)


def fallvine(g):
    # An upper mat of shrubs rolls across the lip. The longest strand below
    # them narrows into a woody corkscrew, exposing light between the fingers.
    for i in range(3):
        cloud(g,V((-8.1+i*8.,1.46,-.46)),6.51,3.56,4.71,.93*i,n=6,full=False)
    for j,(x,length,bend) in enumerate(((-11.4,17.,2.8),(-7.55,31.,-3.21),
                                        (-2.13,45.5,1.07),(3.94,26.83,2.4),(9.63,36.22,-2.17))):
        path = []
        for k in range(9):
            t = k/8.
            drift = 1.51*sin(8.42*t+j*2.89)+bend*t
            path.append(V((x+drift,1.-length*t,2.14+5.04*sin(pi*(.69*t+.03))+.91*cos(9.43*t+j))))
        g.tube(path,[1.28,.97,.83,.62,.49,.38,.29,.24,.09],
               lambda k,i,p: (LEAF,MYRTLE,MYRTLE,PINE,BARK,CEDAR,BARK,BARK,SHADE)[k],
               0,4,'trailing root')
        rings = []
        for k in range(6):
            w = .19+3.36*(1.-k/5.)**.74
            rings.append([path[k]+w*(X*a+Z*b) for a,b in
                         ((-1.,0.),(-.32,.77),(.07,.95),(.82,.21),(.23,-.7))])
        g.piece(rings,lambda k,i,q:(PINE,MOSS,LEAF,MYRTLE,PINE)[i],
                detail='hanging ivy')
        for k in range(1,5):
            for side in SIDES:
                tip = V((side*1.73,-2.51-.77*sin(j+k),1.04))
                blade(g,path[k]+X*side*.66+Z*.93,tip,.99,PINE,PEAR)
        for k in (1,2,3):
            p = path[k]+Z*(2.14-.22*k)+Y*(.35*sin(j+k))
            color = (PLUM,PURPLE,MAUVE,PALE) if j%2 else GREEN
            cloud(g,p,1.35,2.18,1.03,j+k,color,5,False)
        daisy(g,path[1]+Z*2.77+X*.46,(.32*cos(j),.18,1.),1.31,IVORY if j%2 else BUTTER)
        if j in (0,2,4):
            daisy(g,path[0]+Z*2.11+Y*1.33,(-.26,.71,1.),1.64,IVORY)


def export(name,sculpt,box,budget,material_paint,display_x):
    g = Carving(name)
    sculpt(g)
    triangles = sum(len(f)-2 for f in g.faces)
    assert triangles<=budget,(name,triangles)
    xlim,base,height,back,front = box
    lo = [min(p[i] for p in g.vertices) for i in range(3)]
    hi = [max(p[i] for p in g.vertices) for i in range(3)]
    if back is None:
        sx = sz = xlim/max(hypot(x,y) for x,y,z in g.vertices)
        dx = dz = 0.
    else:
        sx,sz = 2*xlim/(hi[0]-lo[0]),(front-back)/(hi[1]-lo[1])
        dx,dz = -xlim-lo[0]*sx,-front-lo[1]*sz
    # Carving has already converted local +Y to Blender Z. Independently
    # fitting roots and canopy keeps every model's planting anchor at Y=0.
    g.vertices = [(x*sx+dx,y*sz+dz,z*height/hi[2] if z>=0. else z*base/lo[2])
                  for x,y,z in g.vertices]
    radius = max(hypot(x,y) for x,y,z in g.vertices)
    obj = g.finish([material_paint],release_geometry=True)
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as stream:
        magic,version,length,n,kind = struct.unpack('<4sIII4s',stream.read(20))
        assert (magic,version,length,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(stream.read(n))
    prims = scene['meshes'][0]['primitives']
    assert len(prims)==1
    assert scene['accessors'][prims[0]['indices']]['count']==3*triangles
    pos = scene['accessors'][prims[0]['attributes']['POSITION']]
    low,high = pos['min'],pos['max']
    if back is None:
        assert abs(radius-xlim)<.001
        assert abs(low[1]-base)<.001 and abs(high[1]-height)<.001
    else:
        assert all(abs(a-b)<.001 for a,b in zip(low+high,[-xlim,base,back,xlim,height,front]))
    obj.location.x = display_x
    print('PASS',name,triangles,low,high,flush=True)
    return dict(file=path.name,bytes=length,triangles=triangles,budget=budget,draws=1,
                min=low,max=high,radius=radius,parts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    paint = material('Sunlit orchard',.79)
    rows = [export(name,sculpt,limits,budget,paint,x) for name,sculpt,limits,budget,x in (
        ('orange',orange,(13.,-3.,24.,None,None),3400,0.),
        ('rose',rose,(17.,-4.,32.,None,None),3400,35.),
        ('citrus',citrus,(24.,-4.,21.,-13.,13.),2200,81.),
        ('flowers',flowers,(8.,-.28,2.5,-4.,4.),620,117.),
        ('fallvine',fallvine,(13.,-46.,5.,-5.,10.),2150,142.))]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_orchard.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')


if __name__ == '__main__':
    build()
