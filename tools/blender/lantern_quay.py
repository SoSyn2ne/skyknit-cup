"""Moon-facing quays with a market landing and a quiet mooring.

Godot +Z faces the water. Each wall meets its neighbour at x=±25.
The paving is at y=6 and waterline at y=0. The old footings reach y=-6.
Run tools/world_tour_blender.ps1 -Model lantern_quay.
"""
import json
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, X, Y, Z, material, tone
from tour_paint import painted_glb

ART = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_quay'
WOOD, LANTERN = range(2)
SLATE, VIOLET, DUSK, WHITE = '5b597a','857b98','aea3b2','ffe5cb'
BLOCKS = ('988da6','aea2ab','8f849e','a29ab0','9d91a2','baadae','8b8098')
PINE, TEAL, JADE, MINT = '135261','187689','35b1a8','a1e4d0'
SEA, CYAN, INK, CHINA = '314f83','42c9e4','14203d','eaf2dc'
RED, WINE, BERRY, BLOOM = 'c63739','731936','c53265','ff89a8'
FLAME, TANGERINE, SUN, OCHRE = 'fff0ae','ff8341','ffdf7b','c0813b'
ROOTWOOD, CEDAR, PLANK, ROPE = '492431','924535','b46843','d79154'
SIDES = (-1,1)


class Landing(Carving):
    def block(self,x,y,z,width,height,depth,tint,name,mat=WOOD):
        # A subtly different wash on each corner breaks up flat masonry.
        rings = [[(x+i*width*.5,y+j*height*.5,z+k*depth*.5)
                  for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))] for k in SIDES]
        self.piece(rings,lambda h,i,p: tone(tint,(.77,.8,1.,1.15)[i]+.06*h),mat,name)

    def post(self,x,z,profile,name,mat=WOOD):
        self.tiers([(x,h,z,r*sqrt(2.),r*sqrt(2.)) for h,r,_ in profile],4,
                   [c for h,r,c in profile],mat,name,phase=pi*.25)

    def fin(self,tri,z,tint,name):
        self.piece([[(x,y,z+d) for x,y in tri] for d in (-.071,.072)],tint,WOOD,name)

    def leaf(self,p,d,width,tint,light,name):
        start = V(p)
        side = Z.cross(d).normalized()
        rings = []
        for t,w in ((0.,.14),(.57,1.),(1.,.11)):
            c = start+d*t
            rings.append([c+width*w*(side*x+Z*z) for x,z in
                          ((-1.,-.12),(.12,.48),(1.,-.16))])
        self.piece(rings,lambda j,i,v: light if j==2 or i==1 else tint,WOOD,name)

    def boxlight(self,x,h,z):
        self.post(x,z,[(h,.96,ROOTWOOD),(h+.21,1.,OCHRE),(h+.39,.78,ROOTWOOD)],'lamp shoe')
        self.post(x,z,[(h+.27,.71,TANGERINE),(h+1.13,.81,FLAME),
                       (h+2.04,.74,SUN)],'silk lampshade',LANTERN)
        for a in SIDES:
            for b in SIDES:
                self.tube([(x+a*.74,h+.22,z+b*.74),(x+a*.74,h+2.16,z+b*.74)],
                          .094,CEDAR,WOOD,3,'lamp frame')
        self.post(x,z,[(h+2.,.9,ROOTWOOD),(h+2.17,1.08,SUN),
                       (h+2.29,1.08,TEAL),(h+2.64,.2,JADE)],'lamp cap')


def medallion(g,x):
    p = V((x,3.06,.02))
    g.tube([p-Z*.09,p+Z*.12,p+Z*.26],[1.91,1.88,1.57],
           lambda j,i,v: (SLATE,DUSK,TEAL)[j],WOOD,9,'stone roundel')
    for j in range(5):
        a = tau*j/5.
        g.leaf(p+Z*.31,X*(1.44*sin(a))+Y*(1.44*cos(a)),.57,DUSK,WHITE,'plum carving')
    g.tube([p+Z*.29,p+Z*.63],[.47,.29],SUN,WOOD,5,'gilt centre')


def wall(g,stalls):
    # Staggered joints in the retaining face above a darker flood course.
    g.block(0,-.1,-3.62,50.,11.8,6.76,'484259','wall core')
    g.block(0,-2.95,-.61,50.,6.1,1.22,SLATE,'submerged wall')
    for j,edges in enumerate(([-25,-18,-11,-4,4,12,19,25],
                              [-25,-15,-8,-.5,7,15,25],
                              [-25,-20,-13,-5,2,10,18,25])):
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            left = a if a==-25 else a+.032
            right = b if b==25 else b-.032
            g.block((left+right)*.5,.95+j*1.77,-.47-.025*sin(2.57*i+j),
                    right-left,1.696,.89,BLOCKS[(i+3*j)%7],'dressed basalt')
    for i in range(7):
        a,b = -25+50.*i/7.,-25+50.*(i+1)/7.
        g.block((a+b)*.5,5.702,-3.43,b-a,.596,7.14,BLOCKS[(3*i+1)%7],'worn coping')
    g.block(0,5.24,-.18,50.,.23,.55,SLATE,'shadow line')
    for x in ((-18.81,5.,19.4) if stalls else (-21.5,-4.71,14.)):
        medallion(g,x)


def rail(g,start,end,n,lights):
    z = -.66
    width = (end-start)/n
    for i in range(n+1):
        x = start+i*width
        g.post(x,z,[(5.94,.73,SLATE),(6.5,.71,DUSK),(6.82,.48,VIOLET),
                    (8.31,.49,DUSK),(8.63,.71,WHITE),(8.96,.52,SLATE)],'baluster')
        if i in lights:
            g.boxlight(x,8.93,z)
        if i==n:
            continue
        mid = x+width*.5
        g.block(mid,6.44,z,width,.6,.72,VIOLET,'rail foot')
        g.block(mid,8.26,z,width,.57,.85,DUSK,'cap rail')
        # Split lozenge in the opening, splayed ends buried in the stone rails.
        for side in SIDES:
            g.tube([(mid+side*width*.32,6.48,z),(mid,7.39,z),
                    (mid+side*width*.32,8.21,z)],.22,WHITE,WOOD,4,'openwork')


def stairs(g):
    for i in range(8):
        top = 5.53-i*.804
        g.block(-7.,(top-2.)*.5,.5+i,11.,top+2.,1.,
                BLOCKS[(i+1)%7],'landing tread')
        g.block(-7.,top-.11,.89+i,11.,.16,.21,DUSK,'rounded nosing')
    for side in SIDES:
        x = -7.+side*5.73
        g.piece([[(x+dx,h,z) for dx,h in ((-.48,-1.75),(.48,-1.75),
                  (.48,top),(-.48,top))] for z,top in ((0.,6.62),(7.88,.63))],
                lambda j,i,p: DUSK if i>1 else SLATE,WOOD,'stair cheek')
        g.tube([(x,6.72,.17),(x,.96,7.6)],.38,WHITE,WOOD,4,'step coping')
        g.post(x,7.21,[(-1.41,.59,SLATE),(.81,.59,DUSK),(1.33,.65,WHITE),
                       (1.65,.37,VIOLET)],'step bollard')


def fish(g,x,y,tint,sign):
    # Painted ceramic fish lean into the wind, hanging from the awning by the tail.
    z = 1.24
    g.tube([(x-.23*sign,y+1.45,z),(x-.23*sign,14.53,z)],.043,OCHRE,WOOD,3,'silk cord')
    g.tiers([(x+.15*sign,y-1.29,z,.24,.21),(x,y-.81,z,.71,.43),
             (x-.16*sign,y+.24,z,.67,.38),(x-.26*sign,y+1.08,z,.18,.12)],
            6,[WHITE,tint,tint,SUN],WOOD,'carp')
    for d in SIDES:
        g.fin([(x-.31*sign,y+.78),(x+.86*d,y+1.86),(x-.16*sign,y+1.37)],
              z,tint,'forked fin')
        g.fin([(x+.41*d,y-.54),(x+.99*d,y+.57),(x+.38*d,y+.14)],z+.04,SUN,'pectoral')
    g.tube([(x+.19*sign,y-.83,z+.32),(x+.19*sign,y-.83,z+.54)],
           [.21,.16],INK,WOOD,5,'black eye')


def stall(g):
    for x in (5.61,22.89):
        for z in (-5.97,.23):
            g.post(x,z,[(5.92,.39,ROOTWOOD),(6.71,.35,RED),(14.45,.31,CEDAR),
                        (14.91,.46,OCHRE)],'shop upright')
        g.tube([(x,14.52,-6.35),(x,17.42,-3.21),(x,14.51,1.47)],
               .27,SUN,WOOD,4,'bow')
    g.block(14.25,14.33,.83,19.86,.48,.71,WINE,'awning beam')
    g.block(14.25,14.67,.87,20.13,.28,.8,SUN,'pinstripe')
    # A sagging ridge, striped canvas and individually cut scallops.
    for j in range(7):
        x = 4.24+j*2.86
        c = (RED,BERRY,WINE)[j%3] if j%2==0 else WHITE
        rings = []
        for z,h in ((-6.76,14.68),(-4.86,16.68),(-3.21,17.71),(-.55,16.31),(1.66,14.73)):
            rings.append([(x+i*2.86,h-.38*sin((j+i)*pi/7.)+v,z)
                          for i,v in ((0,-.15),(1,-.15),(1,0),(0,0))])
        g.piece(rings,lambda k,i,p: tone(c,.81+.19*sin(k*1.08)),WOOD,'striped canopy')
        g.piece([[(x+u,14.57+h,z) for u,h in ((.01,.03),(2.85,.03),
                 (2.73,-.91),(1.39,-1.32),(.12,-.94))] for z in (1.51,1.73)],c,WOOD,'scallop')
    g.block(14.25,17.56,-3.21,20.24,.28,.41,JADE,'ridge pole')
    for j,c in enumerate((TANGERINE,CYAN,RED,MINT)):
        fish(g,9.04+3.48*j,11.53+.24*sin(j*2.93),c,1 if j%2 else -1)
    for x in (5.77,22.71):
        g.tube([(x,12.81,1.34),(x,14.49,1.34)],.089,SUN,WOOD,3,'lantern sling')
        g.tiers([(x,h,1.32,w,w) for h,w in ((10.1,.63),(10.71,1.03),(12.56,1.07),(13.23,.54))],
                8,[TANGERINE,SUN,FLAME,TANGERINE],LANTERN,'melon light')
        g.tube([(x,9.01,1.34),(x,10.32,1.34)],[.27,.14],RED,WOOD,4,'tassel')
    for i in range(6):
        g.block(6.91+i*2.94,7.16,-.45,2.9,2.47,2.73,
                CEDAR if i%2 else ROOTWOOD,'counter')
    g.block(14.25,8.44,-.31,18.07,.36,3.42,PLANK,'countertop')
    g.block(14.25,6.36,.88,17.93,.22,.24,OCHRE,'counter trim')
    for i,x in enumerate((8.64,14.25,19.86)):
        g.tiers([(x,8.59,-.32,1.43,.72),(x,8.96,-.32,1.81,.92),
                 (x,9.47,-.32,2.16,1.19),(x,9.65,-.32,2.18,1.21)],
                7,[ROOTWOOD,ROPE,PLANK,SUN],WOOD,'market basket')
        for j in range(4):
            center = V((x+(j-1)*1.14,9.79,-.12)) if j<3 else V((x,10.41,-.55))
            g.tube([center-Y*.51,center,center+Y*.48],[.31,.64,.21],
                   (TANGERINE,MINT,BLOOM)[i],WOOD,4,'produce')


def dock(g):
    for j in range(12):
        g.block(-15.8+j*2.,1.27,3.88,1.95,.44,7.76,
                (PLANK,CEDAR,'bd7945','9d5d32')[j%4],'seasoned deck')
    for z in (.47,6.47):
        g.block(-4.8,.76,z,24.,.77,.74,ROOTWOOD,'deck joist')
    for x in (-15.78,-4.8,6.18):
        for z in (.75,7.09):
            height = 4.42+.23*sin(x*1.04+z)
            g.tiers([(x,h,z,r,r) for h,r in ((-3.47,.52),(1.22,.49),
                     (height-.32,.55),(height,.46))],6,
                    [ROOTWOOD,CEDAR,ROOTWOOD,ROPE],WOOD,'mooring pile',phase=.31)
        # Each turn crosses over the next below the cap.
        g.tube([(x+.54*cos(a),3.13+.36*a/tau,7.09+.54*sin(a))
                for a in (tau*j/5. for j in range(11))],.139,ROPE,WOOD,3,'coil')
    for x in (-15.78,-4.8):
        g.tube([(x+t*10.98,3.41-1.36*sin(pi*t),7.08+.11*sin(pi*t))
                for t in (n/8. for n in range(9))],.13,'ffbc6b',WOOD,5,'mooring rope')
    for j in range(6):
        g.block(-10.46,5.41-j*.74,.51+j*.76,4.97,.36,.87,
                PLANK if j%2 else CEDAR,'dock step')
    for x in (-12.67,-8.25):
        g.tube([(x,5.68,-.17),(x,1.31,4.48)],.27,ROOTWOOD,WOOD,4,'stair stringer')
    for x in (-1.3,2.12):
        g.tiers([(x,1.49,2.41,.72,.69),(x,2.14,2.41,1.12,1.08),
                 (x,2.88,2.41,.88,.81),(x,3.01,2.41,1.,.93)],8,
                [ROOTWOOD,ROPE,CEDAR,OCHRE],WOOD,'creel')


def bench(g):
    for x in (9.4,16.7):
        g.post(x,-3.94,[(6.,1.12,VIOLET),(6.51,.82,DUSK),
                         (7.24,.72,VIOLET),(7.59,1.16,WHITE)],'bench support')
    g.block(13.07,7.74,-3.94,10.83,.66,3.,DUSK,'seat')
    g.block(13.07,8.13,-3.94,11.12,.26,3.07,WHITE,'polished seat')
    g.tiers([(21.22,h,-3.73,r,r) for h,r in ((6.,1.03),(6.2,1.14),(6.7,1.43),
             (7.77,1.85),(8.87,1.38),(9.01,.73),(9.58,.92))],9,
            [TEAL,JADE,CHINA,SEA,CHINA,TEAL,SUN],WOOD,'celadon vase')
    for j in range(6):
        a = j*tau/6.
        p = V((21.22,9.34,-3.73))
        q = V((1.64*cos(a),1.94+.62*sin(j*3.1),1.57*sin(a)))
        g.leaf(p,q,.57,PINE,MINT,'reed')
        if j%2==1:
            for k in range(5):
                b = tau*k/5.
                g.leaf(p+q*.81,X*cos(b)*.91+Y*sin(b)*.82,.34,BERRY,BLOOM,'camellia')


def market(g):
    wall(g,True)
    stairs(g)
    rail(g,-23.86,-13.34,2,(0,2))
    rail(g,-.43,4.5,1,(0,))
    stall(g)


def embankment(g):
    wall(g,False)
    rail(g,-23.86,-13.63,2,(0,2))
    rail(g,-7.17,23.86,6,(0,6))
    dock(g)
    bench(g)


def export(name,fn,mats,offset):
    g = Landing(name)
    fn(g)
    triangles = sum(len(f)-2 for f in g.faces)
    assert triangles<=3800,(name,triangles)
    mesh = g.finish(mats,release_geometry=True)
    path = ART/(name+'.glb')
    painted_glb(mesh,path)
    with path.open('rb') as f:
        magic,version,length,n,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,length,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(n))
    primitives = doc['meshes'][0]['primitives']
    assert len(primitives)==2
    assert sum(doc['accessors'][p['indices']]['count'] for p in primitives)==triangles*3
    pts = [doc['accessors'][p['attributes']['POSITION']] for p in primitives]
    low = [min(a['min'][i] for a in pts) for i in range(3)]
    high = [max(a['max'][i] for a in pts) for i in range(3)]
    assert low[0]==-25. and high[0]==25. and low[1]==-6. and low[2]==-7.
    assert high[1]<19. and high[2]<=8.001
    mesh.location.x = offset
    print('PASS',name,triangles,low,high,flush=True)
    return dict(file=path.name,bytes=length,draws=len(primitives),triangles=triangles,
                min=low,max=high,counts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    mats = [material('Dressed stone, lacquer and silk',.72),
            material('Window paper',.42,0.,(1.16,.44,.076))]
    stats = [export('quay',market,mats,0.),export('embankment',embankment,mats,50.)]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_quay.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')


if __name__=='__main__':
    build()
