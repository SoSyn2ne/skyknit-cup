"""The feather house of the high isles. Original architectural trim and swift.

The flag flies along +X. Local +Y is up. The swift faces Godot -Z.
Export with tools/world_tour_blender.ps1 -Model whale_banners.
"""
from math import pi, sin, cos, tau, hypot
from pathlib import Path
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, Y, Z, material, tone, blend
from tour_paint import painted_glb

ART = ROOT/'godot/art/whale'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_banners'
IVORY, BRASS, GLASS = range(3)
STONE, SHADE, MARBLE, CREAM, WHITE = 'efc7a0','b48576','fff2d6','ffebc3','fffdf0'
RUST, OCHRE, COPPER, GILT, GOLD = '8a4025','bf6424','de763b','f5ad32','ffd25a'
SUN, LEMON, ICE, LAKE, JADE = 'ffe27a','fff2a3','a5f3ea','0c8588','34c5af'
INK, SEA, REEF = '0b2541','315585','066376'
RED, RUBY, PERSIMMON, ORANGE = 'db3412','c91223','fd6a11','ff951a'
SIDES = (-1,1)


def slab(g,y,w,h,d,color,name):
    g.piece([[(x*w*.5,y+j*h*.5,s*d*.5) for x,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
             for s in SIDES],lambda k,i,p:tone(color,.84 if i<2 else 1.),IVORY,name)


def crest(g,x,y,s,scale=1.,enamel=False):
    # A hummingbird in profile. Its two chased, swept feathers part above
    # the breast and the tail curls back behind the support.
    def point(a,b,c):
        return V((x+a*s*scale,y+b*scale,c*scale))
    color = LAKE if enamel else GILT
    top = ICE if enamel else SUN
    g.tiers([(*point(a,b,0),w*scale,d*scale) for a,b,w,d in
             ((.16,-.49,.29,.19),(.06,-.08,.47,.29),(-.12,.29,.42,.34),
              (-.34,.53,.31,.27),(-.38,.78,.21,.15))],6,
            [RUST,color,top,color,top],BRASS,'hummingbird')
    g.tube([point(-.54,.54,0),point(-1.26,.71,0)],[.115*scale,.018*scale],
           OCHRE,BRASS,4,'beak')
    for k in SIDES:
        g.tube([point(-.4,.56,.23*k),point(-.4,.56,.32*k)],
               [.071*scale,.05*scale],INK,BRASS,3,'eye')
        g.tube([point(.14,-.28,0),point(.76,-.42,k*.26),point(1.23,-.27,k*.35)],
               [scale*.16,scale*.19,scale*.04],color,BRASS,3,'tail',wide=.47)
        for i in range(2):
            p = [point(.05,-.09,k*.25),point(.34,.47,k*.39),
                 point(.81,.91-i*.22,k*.46),point(1.07+i*.29,1.43-i*.38,k*.44)]
            g.tube(p,[.15*scale,.32*scale,.24*scale,.023*scale],
                   GILT if i==0 else top,BRASS,4,'swept wing',wide=.39)


def vane(g):
    g.tiers([(0.,y,0.,w,w) for y,w in
             ((-2.,2.43),(.34,2.6),(.67,2.49),(1.11,2.08),(2.12,1.42),
              (2.46,1.53),(3.27,.76),(6.67,.58),(15.24,.38),(23.72,.29),
              (24.11,.49),(24.57,.69))],8,
            [SHADE,MARBLE,STONE,GILT,REEF,GOLD,COPPER,RUST,OCHRE,RUST,COPPER,GILT],
            BRASS,'pennant staff')
    for y,w in ((2.56,1.44),(3.06,1.21),(14.3,.53),(18.61,.48),(23.37,.47)):
        g.tiers([(0.,y-.11,0.,w,w),(0.,y+.14,0.,w,w)],7,[OCHRE,SUN],BRASS,'gilt sleeve')
    crest(g,0.,25.18,1,1.27)

    def fold(x,t,main):
        # x is distance along the cloth. t ranges from lower to upper selvedge.
        q = x/20.
        h = (5.48 if main else 2.41)*(1.-.87*q**1.7)
        y = (20.82 if main else 15.47)-1.29*q+sin(.52*x)*(.31+.57*q)
        z = (1.33 if main else -1.13)*sin(.46*x)*(.43+.64*q)+.34*sin(.89*x)
        return V((x,y+t*h,z+t*.44*cos(.51*x)))
    for main,length,count in ((True,20.,12),(False,15.48,8)):
        widths = (.42,1.) if main else (.53,.79)
        points = [(.24+(length-.24)*i/count) for i in range(count+1)]
        colors = (RUBY,RED,PERSIMMON) if main else (RED,ORANGE,GOLD)
        rings = []
        for x in points:
            rings.append([fold(x,t,main)+Z*z for t,z in
                          ((-.5,-.061),(-.5,.061),(0.,.102),(.5,.064),(.5,-.064),(0.,-.102))])
        g.piece(rings,lambda j,i,p:tone(colors[(0,0,1,2,2,1)[i]],.81+.22*sin(.79*j+1.2)),
                IVORY,'flying silk',smooth=True)
        for s in SIDES:
            g.tube([fold(x,s*.504,main) for x in points],
                   [.108*widths[1] if i<count else .067*widths[0] for i in range(count+1)],
                   GOLD,BRASS,3,'gold edging')
    # Finely folded cream wing emblem lies on both faces of the large silk.
    for s in SIDES:
        def emblem(x,t):
            return fold(x,t,True)+Z*.215*s
        g.tube([emblem(2.+i*1.12,-.35+i*.066) for i in range(10)],
               [.11,.146,.16,.17,.18,.17,.15,.122,.087,.037],WHITE,IVORY,3,'rachis')
        for i in range(5):
            x = 2.34+1.59*i
            y = -.32+.094*i
            for k in SIDES:
                if k<0 and i<1:
                    continue
                points = [emblem(x,y),emblem(x+.62,y+.043+k*.09),
                          emblem(x+1.3,y+.14+k*.12),emblem(x+2.,y+.27+k*.089)]
                g.tube(points,[.11,.31,.236,.022],CREAM,IVORY,3,'cream barb',wide=.26)


def rail(g):
    slab(g,-.58,32.,1.84,3.2,SHADE,'plinth')
    slab(g,.31,32.,.43,3.,MARBLE,'base moulding')
    slab(g,.57,32.,.13,2.83,GILT,'base inlay')
    for i in range(7):
        x = -14.25+i*4.75
        g.tiers([(x,h,0,w,d) for h,w,d in
                 ((.58,.87,1.21),(.84,.89,1.24),(1.07,.56,.68),
                  (2.14,.46,.54),(2.35,.54,.68),(2.53,.84,.92),(2.74,.91,.96))],
                6,[STONE,MARBLE,STONE,MARBLE,JADE,GOLD,STONE],IVORY,'fluted pier',phase=.24)
        if i==6:
            break
        # The curved soffits and transom form one closed shell over each void.
        rings = []
        for j in range(9):
            a = pi*j/8.
            floor = 2.66+1.22*sin(a)
            xx = x+2.375*(1.-cos(a))
            rings.append([(xx,h,z) for h,z in ((floor,-.83),(floor,.83),
                          (floor+.13,.91),(4.24,.91),(4.24,-.91),(floor+.13,-.91))])
        g.piece(rings,lambda j,k,p:(OCHRE,GILT,STONE,MARBLE,MARBLE,STONE)[k],
                IVORY,'pierced arcade')
    slab(g,4.31,32.,.22,2.38,REEF,'teal braid')
    slab(g,4.48,32.,.18,2.69,GOLD,'gilt lip')
    slab(g,4.69,32.,.32,2.78,WHITE,'handrail')
    for s in SIDES:
        x = s*14.6
        g.tiers([(x,h,0,w,w) for h,w in ((4.73,1.18),(4.94,1.22),(5.08,.74))],
                7,[STONE,GILT,LAKE],IVORY,'corner cap')
        crest(g,x,5.24,s,.53,True)
        g.tiers([(s*15.16,h,0,w,d) for h,w,d in
                 ((.61,.84,1.25),(.91,.81,1.19),(3.87,.69,1.01),(4.21,.84,1.22))],
                6,[GILT,MARBLE,STONE,JADE],IVORY,'terminal')


def petal(g,angle,upper):
    axis = V((cos(angle),0,sin(angle)))
    side = axis.cross(Y)
    if upper:
        profile = [(28.11,3.3,.6),(29.31,4.41,1.34),(31.,5.12,1.71),
                   (33.06,5.91,1.61),(34.77,6.64,.99),(36.28,6.71,.57),(38.34,6.14,.089)]
        base,tip = REEF,JADE
    else:
        profile = [(.21,7.54,.62),(2.39,6.12,1.69),(5.11,5.46,1.43),
                   (8.62,4.71,1.08),(11.38,4.26,.48),(13.55,4.03,.09)]
        base,tip = STONE,WHITE
    rings = []
    rib = []
    for j,(h,r,w) in enumerate(profile):
        mid = Y*h+axis*r+side*(.78*sin(j*.48))
        rings.append([mid+w*(side*a+axis*b) for a,b in
                      ((-1.,0.),(-.65,.19),(0.,.53),(.71,.17),(1.,0.),(.07,-.31))])
        rib.append(mid+axis*w*.54)
    g.piece(rings,lambda j,i,p:tone(blend(base,tip,j/(len(rings)-1)),
            (.82,1.08,1.,.78,.72,.68)[i]),IVORY,'porcelain keel')
    g.tube(rib,[.121]*(len(rib)-1)+[.062],GOLD,BRASS,3,'keel inlay')


def mooring(g):
    profile = [(-6.,7.35,SHADE),(-.64,7.97,STONE),(.55,7.81,MARBLE),
               (1.03,7.66,GOLD),(1.48,6.84,OCHRE),(2.09,6.23,REEF),
               (4.24,5.16,LAKE),(6.41,4.79,REEF),(9.81,4.11,SEA),
               (12.6,3.89,LAKE),(13.27,4.01,GILT),(13.91,3.42,STONE),
               (18.8,2.81,MARBLE),(23.7,2.31,STONE),(25.3,2.41,OCHRE),
               (27.2,3.18,JADE),(28.21,4.39,REEF),(28.51,4.32,GILT),
               (29.11,3.81,GOLD),(29.71,3.36,SEA)]
    g.tiers([(0,h,0,r,r) for h,r,tint in profile],14,[c for h,w,c in profile],
            IVORY,'telescoping porcelain')
    for i in range(8):
        a = tau*i/8.
        petal(g,a,False)
        petal(g,a+.26,True)
        d = V((cos(a),0,sin(a)))
        g.tube([Y*29.19+d*3.23,Y*31.91+d*3.34,Y*35.26+d*3.38,Y*37.09+d*2.74],
               [.26,.16,.16,.29],GOLD,BRASS,5,'lantern stile')
        g.disk(d*4.09+Y*13.01,d,.46,.89,.34,ICE,GLASS,'riveted light',n=7)
    # A small hanging garden of flame-shaped cypresses between the lower keels.
    for i in range(4):
        a = i*pi/2.+pi/8.
        x,z = 6.65*cos(a),6.65*sin(a)
        g.tiers([(x,h,z,w,w) for h,w in ((.44,.67),(1.61,.89),(1.84,1.06),(2.03,1.04))],
                6,[OCHRE,MARBLE,GILT,GOLD],IVORY,'planter')
        g.tiers([(x,h,z,w,w) for h,w in ((1.76,.76),(3.23,1.21),(5.21,.93),
                 (6.62,.79),(8.11,.48),(9.61,.13))],8,
                ['135344','147555','398942','6ca33c','73bd54','badf66'],
                IVORY,'cypress',phase=a,rough=.087)
    for sign in SIDES:
        spiral = []
        for i in range(47):
            t = i/46.
            angle = pi*4.66*t+sign*pi*.5
            radius = 6.16*(1.-t)+3.67*t+.29*sin(pi*t*3.)
            spiral.append((radius*cos(angle),4.11+t*23.4,radius*sin(angle)))
        g.tube(spiral,.39,lambda j,k,p: (COPPER,GILT,GOLD,SUN,OCHRE,RUST)[k],
               BRASS,6,'double helix')
    for h,r in ((4.17,6.81),(10.51,5.95),(17.11,4.99),(23.52,4.35),(27.67,4.12)):
        g.tiers([(0,h-.17,0,r-.07,r-.07),(0,h+.17,0,r,r)],14,
                [COPPER,GOLD],BRASS,'brass collar')
    g.tiers([(0,h,0,r,r) for h,r in ((29.63,2.23),(31.62,3.14),(33.4,3.24),
              (35.37,2.93),(36.99,2.01))],12,[JADE,ICE,LEMON,ICE,JADE],
            GLASS,'limelight',smooth=True)
    g.tiers([(0,h,0,r,r) for h,r in ((36.81,2.95),(37.29,3.63),(37.61,3.64),
              (38.84,2.16),(39.51,1.09),(41.21,.71),(44.,.42),(46.,.041))],
            12,[RUST,GOLD,COPPER,OCHRE,GOLD,OCHRE,GOLD,SUN],BRASS,'needle')


def bird(g):
    # Continuous breast and head, with swept hamuli on the two long sickle wings.
    g.tube([(0,-.31,1.89),(0,-.13,.91),(0,0,-.46),(0,.18,-1.31),
            (0,.26,-1.94),(0,.17,-2.24)],[.14,.37,.53,.51,.4,.21],
           lambda j,i,p:(PERSIMMON,GILT,GOLD,SUN,GOLD,LEMON)[j],IVORY,6,'swift')
    g.tube([(0,.15,-2.16),(0,.13,-2.7)],[.23,.027],OCHRE,IVORY,4,'bill')
    for s in SIDES:
        g.tube([(s*.31,.36,-1.91),(s*.45,.36,-1.91)],.091,INK,IVORY,4,'eye')
        # Elliptical wing sections vary camber across the wrist and tips.
        rings = []
        for x,y,z,w,h in ((.15,.12,-.92,.68,.25),(1.3,.58,-1.04,.76,.22),
                           (2.28,1.06,-.56,.53,.13),(3.26,.97,.4,.36,.11),
                           (4.,.73,1.62,.09,.034)):
            rings.append([(x*s,y+dy*h,z+dz*w) for dy,dz in
                          ((0.,-1.),(1.,-.48),(.78,.2),(.11,1.),(-.46,.27),(-.51,-.54))])
        g.piece(rings,lambda j,i,p:tone((GOLD,SUN,GOLD,GILT,ORANGE)[j],
                (.91,1.17,1.03,.76,.82,.63)[i]),IVORY,'gliding wing')
        for i in range(4):
            g.tube([(s*(1.08+i*.55),.53+.16*i,-.84+.31*i),
                    (s*(1.51+i*.52),.61+.14*i,.15+.27*i),
                    (s*(2.04+i*.52),.48+.066*i,1.19+.15*i)],
                   [.23,.31,.035],ORANGE if i%2 else GILT,IVORY,3,'primary',wide=.36)
        g.tube([(s*.13,-.08,.82),(s*.21,-.28,1.38),(s*.51,-.71,2.09),
                (s*.98,-1.2,2.7)],[.28,.3,.21,.047],
               lambda j,i,p:(GOLD,GILT,ORANGE,PERSIMMON)[j],IVORY,4,'fork',wide=.33)
        g.tube([(s*.36,.29,-1.16),(s*1.38,.81,-1.38),(s*2.32,1.18,-.77)],
               [.12,.17,.04],CREAM,IVORY,3,'wing flash',wide=.52)


def export(name,sculpt,limit,mats,offset):
    g = Carving(name)
    sculpt(g)
    count = sum(len(f)-2 for f in g.faces)
    assert count<=limit,(name,count,limit)
    # The origin of the bird is the flight pivot. For the instruments the
    # attachment stays at ground level, including the off-centre vane.
    low = [min(v[i] for v in g.vertices) for i in range(3)]
    high = [max(v[i] for v in g.vertices) for i in range(3)]
    if name=='bird':
        sx,sy,sz = [extent/max(abs(a),abs(b)) for extent,a,b in
                    zip((4.,2.7,1.2),low,high)]
        g.vertices = [(x*sx,y*sy,z*sz) for x,y,z in g.vertices]
    elif name=='mooring':
        ratio = 8./max(hypot(x,y) for x,y,z in g.vertices)
        g.vertices = [(x*ratio,y*ratio,z) for x,y,z in g.vertices]
    elif name=='vane':
        # The thread edging projects a few centimetres beyond the silk.
        stretch = 17.4/(high[0]-2.6)
        g.vertices = [(x if x<=2.6 else 2.6+(x-2.6)*stretch,y,z*27./high[2] if z>0. else z)
                      for x,y,z in g.vertices]
    else:
        g.vertices = [(x,y,z*6./high[2] if z>0. else z) for x,y,z in g.vertices]
    radius = max(hypot(x,y) for x,y,z in g.vertices)
    used = sorted({i for i,_ in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    obj = g.finish([mats[i] for i in used],release_geometry=True)
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    with path.open('rb') as stream:
        magic,ver,size,n,kind = struct.unpack('<4sIII4s',stream.read(20))
        assert (magic,ver,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        meta = json.loads(stream.read(n))
    prims = meta['meshes'][0]['primitives']
    assert len(prims)==len(used)
    assert sum(meta['accessors'][p['indices']]['count'] for p in prims)==3*count
    attrs = [meta['accessors'][p['attributes']['POSITION']] for p in prims]
    low = [min(m['min'][i] for m in attrs) for i in range(3)]
    high = [max(m['max'][i] for m in attrs) for i in range(3)]
    if name=='mooring':
        assert abs(radius-8.)<.001 and low[1]==-6. and high[1]==46.
    elif name=='vane':
        assert abs(low[0]+2.6)<.001 and high[0]==20. and low[1]==-2. and high[1]==27.
    elif name=='rail':
        assert all(abs(a-b)<.001 for a,b in
                   zip(low+high,[-16.,-1.5,-1.6,16.,6.,1.6]))
    else:
        assert all(abs(max(-low[i],high[i])-d)<.001 for i,d in enumerate((4.,1.2,2.7)))
        assert low[2]<-2.62 and high[2]>2.62
    obj.location.x = offset
    print('PASS',name,count,low,high,flush=True)
    return dict(file=path.name,triangles=count,budget=limit,draws=len(used),
                min=low,max=high,radius=radius,bytes=size,parts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    mats = [material('Ivory, enamel and silk',.67),material('Chased brass',.34,.39),
            material('Glass beacon',.27,0.,(.36,.73,.66))]
    stats = [export(name,fn,budget,mats,x) for name,fn,budget,x in (
        ('vane',vane,1550,0.),('rail',rail,2000,39.),
        ('mooring',mooring,5500,67.),('bird',bird,480,82.))]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_banners.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')


if __name__=='__main__':
    build()
