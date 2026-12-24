"""The Willow Gate, a willow and flower arch of the sheep procession.

Local Godot metres. Y=0 marks the plinth, Z positive faces arriving riders.
The woven span ties the two crooked timber piers together at Y=84.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, blend, material, tone
from meadow_harvest import (Carver, cloth, WOOD, FLEECE, SILK, BRASS, HONEY,
                            GOLD, GILT, SUN, INK, MILK, CREAM, SHADE, RUBY,
                            BURGUNDY, BARK, OAK, BURNT, NAVY, SEA, JADE,
                            LIME, SKY, BLUE, COBALT, SCARLET, SIDES)
from tour_paint import painted_glb

PATH = ROOT/'godot/art/meadow/garland.glb'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/meadow_garland'
STRAW, HAZEL, IVY, PINE = 'ffd679', 'c87d39', '589639', '104c3a'
LAPIS, TURQUOISE, WHITE, MAUVE = '2051b9', '35c6d3', 'fffbe3', '9149a6'


def footing(g):
    # Modeled in the +X frame and mirrored about X by the caller.
    for sx in SIDES:
        for sz in SIDES:
            g.tiers([(67+sx*x,h,sz*z,r,r) for x,z,h,r in
                     ((8.7,6.8,-41.,2.89),(8.2,6.51,-33.,3.81),
                      (7.61,5.78,-1.,4.71),(7.11,5.65,6.,5.03))],
                    9,[BARK,BURNT,OAK,HAZEL],WOOD,'piles',phase=.21)
    # The profile is bevelled at every corner. Cream render is banded in cedar.
    sections = [(-26,10.2,8.2,BURNT),(-17,11.1,9.1,OAK),(-5,13.1,11.1,SHADE),
                (-.2,13.1,11.1,CREAM),(.6,13.9,11.8,HAZEL),(2.,13.9,11.8,OAK),
                (2.77,12.,10.,BURNT),(4.51,12.,10.,CREAM),(15.,10.67,9.1,WHITE),
                (15.54,12.2,10.1,JADE),(16.55,12.2,10.1,SEA),(17.,11.1,9.1,NAVY),
                (18.,11.,8.9,GILT),(20.67,10.,8.4,HONEY),(21.56,10.4,8.95,BARK)]
    rings = []
    for h, w, d, _ in sections:
        rings.append([V((67+x*w,h,z*d)) for x,z in
                      ((-.81,-1),(.81,-1),(1,-.72),(1,.72),(.81,1),(-.81,1),(-1,.72),(-1,-.72))])
    g.piece(rings,lambda j,i,p: sections[j][3],WOOD,'limewashed footing')
    for side in SIDES:
        g.tiers([(67+side*x,y,0,w,d) for x,y,w,d in
                 ((9.44,2.8,2.,9.7),(8.44,8.2,1.7,10.),(7.7,15.5,1.57,9.61))],
                8,[BURNT,HAZEL,HONEY],WOOD,'heel')
        for z in SIDES:
            g.tube([(67+side*7.7,3.4,z*10.2),(67+side*6.9,15.,z*9.32)],
                   [1.04,.91],OAK,WOOD,5,'heel carving')
    for face in SIDES:
        p = V((67,9.31,9.8*face))
        for z,r,c,m in ((0,5.52,NAVY,WOOD),(.72,4.71,GOLD,BRASS),(1.26,4.,JADE,SILK)):
            g.disk(p+Z*face*z,Z*face,r,r,.88,c,m,'medallion',n=14)
        g.bloom(p+Z*face*1.93,Z*face,3.43,True)
    # White panels and dark braces behind the ornamented stalks.
    g.tiers([(67.,19.,0,9.76,7.63),(66.13,32.,0,7.9,6.37),(67.3,46.,0,7.7,6.),
             (67.,66.,0,8.2,6.31),(67.,78.,0,8.72,7.68),(67,84,0,9.23,8.42)],10,
            [SHADE,CREAM,WHITE,CREAM,SHADE,'ad6638'],WOOD,'lime plaster',phase=pi/10)
    for i in SIDES:
        for k in SIDES:
            path = [(67+i*x,y,k*z) for x,y,z in ((8.2,19.,6.7),(7.8,28.,6.1),
                    (6.62,43.,5.7),(6.69,53.,5.67),(7.61,74.,6.5),(7.8,84.,6.63))]
            g.tube(path,[1.61,1.38,1.11,1.19,1.28,1.74],BARK,WOOD,7,'curved stile')
            g.tube([(x+.68*i,y,z+.72*k) for x,y,z in path],.32,HONEY,WOOD,5,'molding')
    for face in SIDES:
        for h in (22.,41.,60.):
            for s in SIDES:
                g.tube([(67+s*6.9,h,face*6.75),(67.,h+8.9,face*7.24),
                        (67-s*6.9,h+17.93,face*6.77)],
                       [1.15,.92,1.25],OAK,WOOD,5,'half timber')
            g.disk((67,h+8.91,face*8.1),Z*face,1.13,1.19,.69,GILT,BRASS,'rivet',n=7)
            g.disk((67,h+8.91,face*8.7),Z*face,.8,.83,.32,SUN,BRASS,'rivet',n=7)
    for h in (22.,41.,60.,78.):
        g.tiers([(67,h+y,0,w,r) for y,w,r in
                 ((-1.5,9.86,7.53),(-1.,10.65,8.61),(.66,10.66,8.65),(1.37,9.64,7.66))],
                14,[BARK,GOLD,HONEY,BURNT],WOOD,'stave ring')
        for j in range(4):
            a = pi*j/2+pi/4
            g.disk((67+9.63*cos(a),h,8.12*sin(a)),(cos(a),0,sin(a)),.91,.91,
                   .66,GOLD,BRASS,'cap nut',n=7)


def willow(u):
    """Centreline and local radial direction of the elliptic arch."""
    return (V((67.*sin(u),84.+51.*cos(u),0)),
            V((51.*sin(u),67.*cos(u),0)).normalized())


def span(g):
    # Lower wooden intrados, lintel, folded outer plait and two fillets.
    for r,w,z,c in ((-6.4,2.66,0.,BARK),(0.,6.42,0.,OAK),(6.6,2.72,0.,BARK),
                    (-8.67,.81,0.,GOLD),(8.55,.92,0.,GOLD)):
        path = []
        for i in range(55):
            p,n = willow(pi*(i/54.-.5))
            path.append(p+r*n+Z*z)
        g.tube(path,w,c,WOOD,8,'willow core',wide=1.08)
    # Twill with alternating over and under passes, woven all the way from one
    # pier to the next. Fibres bend outwards as they cross the carved keystone.
    for side in SIDES:
        for j in range(6):
            path = []
            for i in range(115):
                t = i/114.
                p,n = willow(pi*(t-.5))
                a = tau*(j/6.+side*4.5*t)
                r = 7.45+side*.68*cos(54.*pi*t)
                path.append(p+r*(cos(a)*n+sin(a)*Z))
            g.tube(path,1.31,(OAK,HAZEL,HONEY)[(j+(side==1))%3],WOOD,5,'woven willow')
    for i in range(19):
        p,n = willow(pi*(i/18.-.5))
        ring = [p+9.35*(cos(j*tau/16)*n+sin(j*tau/16)*Z) for j in range(17)]
        g.tube(ring,.71, BURGUNDY if i%3 else GILT,WOOD,6,'woven binding')
        if i%3==0:
            for z in SIDES:
                g.disk(p+9.6*Z*z,Z*z,1.17,1.34,.85,GOLD,BRASS,'arch rivet',n=7)


def sprays(g):
    # Hops, leaves, poppies, blue cornflowers and two cascades of ripe grapes.
    for side in SIDES:
        for i in range(7):
            p = V((67.+5.03*sin(i*1.08),24.76+i*7.81,8.21*side))
            normal = V((.18*cos(i*.85),-.06,side))
            g.bloom(p,normal,4.66-.36*cos(i),i%3==1)
            for s in SIDES:
                g.leaf(p+Z*.33*side,(5.3*s,3.94*s,.94*side),1.72,PINE,LIME,Z*side)
            nxt = V((67.+5.03*sin((i+1)*1.08),24.76+(i+1)*7.81,8.21*side))
            g.tube(bez(p,p+X*1.35+Y*2.87,nxt-X*2.21-Y*2.,nxt,n=4),
                   1.07,IVY,SILK,5,'vines')
        for j in range(8):
            row = j//3
            g.plum((62.2+(j%3)*1.53+.5*(row%2),76.33-1.76*row,10.59*side),
                   (1.11,1.34,1.24),MAUVE if j%2 else LAPIS,'black grape',
                   n=6,rows=4)
        g.plum((64.2,71.,10.71*side),(.92,1.26,1.14),MAUVE,'grape',n=6,rows=4)
    # The outer sheaves are tall enough to break silhouette against the hillside.
    for i in range(7):
        d = (i-3)/3.
        z = 4.51*sin(i*2.16)
        p = V((76.42+1.67*d,55.1,z*.65))
        q = V((77.82+4.46*d,91.66+6.08*cos(i*1.94),z))
        axis = V((.133*d,1.,z*.019)).normalized()
        g.tube([p,p+Y*13-X*1.88,q,q+axis*12.33],[.95,.67,.49,.21],HONEY,WOOD,6,'corn stalk')
        for j in range(8):
            w = V((.93 if j%2 else -.93,1.,sin(i+j)*.68))
            r = q+axis*j*1.47
            g.leaf(r,w*2.35,1.17,GILT,SUN,Z,'wheat grain')
            if j>3:
                g.tube([r+w*2.,r+w*2.45+axis*3.7],[.18,.054],GOLD,BRASS,4,'awn')
        g.leaf(p+Y*14,(6.*d,21.72,.75*z),1.42,IVY,LIME)
    for j in range(4):
        g.tube([(75.6+3.65*cos(a),68.+j*1.2+.38*sin(a),5.6*sin(a))
                for a in (i*tau/16 for i in range(17))],.82,
               SCARLET if j%3 else BURGUNDY,SILK,5,'sash')
    for s in SIDES:
        g.tube(bez((76.17,68.36,5.8*s),(84.54,59.63,6.84*s),(74.88,52.63,11.33*s),
                   (80.61,46.,11.6*s),n=11),
               [1.3,1.63,1.74,1.75,1.83,1.81,1.84,1.9,2.,1.94,1.16,.29],RUBY,
               SILK,5,'silk tails',wide=.28)


def garland(g):
    for z in SIDES:
        for i in range(17):
            u = .228+i*.083
            p,n = willow(u)
            p += n*(2.67*sin(i*1.13)) + Z*9.37*z
            axis = (n*.37*sin(i)+Z*z).normalized()
            tangent = V((n.y,-n.x,0))
            g.bloom(p,axis,3.94+.65*sin(i*1.78),i%3==1)
            for d in SIDES:
                g.leaf(p+axis*.13,d*n*6.87+2.76*tangent,1.92,PINE,LIME,Z*z)
            if i%2:
                g.plum(p+axis*.75+n*3.12+tangent*2.36,(1.43,1.26,1.31),STRAW,
                       'rosebud',n=7,rows=4)
        # A string of hand-stitched patchwork triangles overlays the braid.
        # Close to the trunk they turn upright with the tangent of the arch.
        for j in range(5):
            p0,n0 = willow(.257+j*.133)
            p1,n1 = willow(.379+j*.133)
            cloth(g,p0+n0*3.91+Z*(11.7*z),p1+n1*3.91+Z*(11.7*z),
                  7.55, [RUBY,JADE,GOLD,COBALT,SCARLET][j],1 if j%2 else -1)
        g.tube([willow(t)[0]+willow(t)[1]*3.94+Z*11.75*z
                for t in (.21+j*.042 for j in range(19))],.41,STRAW,WOOD,5,'cord')


def bell(g,x,y,z,k):
    # Lip and inset dark throat leave a distinct crescent beneath the bell.
    g.tiers([(x,y+h*k,z,r*k,r*k) for h,r in
             ((0.,3.36),(.36,3.87),(1.04,3.87),(1.55,3.24),(2.27,2.8),
              (4.89,2.43),(6.03,1.61),(6.37,.82))],14,
            [BURNT,GOLD,SUN,HONEY,GILT,GOLD,SUN,HONEY],BRASS,'chime')
    g.disk((x,y,z),-Y,3.22*k,3.22*k,.18*k,BARK,WOOD,'bell mouth',n=14)
    g.plum((x,y-.55*k,z),(.88*k,1.09*k,.88*k),HONEY,'clapper',n=8,rows=5,mat=BRASS)
    g.tube([(x,y+6.13*k,z),(x,y+10.58*k,z)],[.36*k,.65*k],BURGUNDY,WOOD,6,'lanyard')
    for j in range(8):
        a = j*tau/8
        g.disk((x+2.68*k*cos(a),y+3.76*k,z+2.68*k*sin(a)),(cos(a),0,sin(a)),
               .32*k,.65*k,.23*k,STRAW,BRASS,'chime inlay',n=5)


def swags(g):
    # Heavy gathered bunting. Depth and hems follow the same catenary fold.
    for side in SIDES:
        for j in range(3):
            edge = []
            sections = []
            for i in range(20):
                t = i/19.
                a = pi*t
                full = sin(a)
                x = 65.15-9.14*full+1.15*sin(2.*a)+.45*j
                y = 91.3-31.3*t-j*14.7
                z = (7.86+.73*sin(8*a)+1.66*full)*side
                p = V((x,y,z))
                width = .76+3.35*full
                sections.append([p+X*width*u+Z*side*d for u,d in
                                 ((-.93,.12),(-.35,.83),(.63,.43),(1.,.03),
                                  (.37,-.56),(-.37,-.48))])
                edge.append(p-X*width*.95+Z*.18*side)
            base = (RUBY,JADE,SCARLET)[j]
            g.piece(sections,lambda n,i,p: tone(base,.86+.21*sin(n*1.26)+.1*cos(i*.84)),
                    SILK,'gathered bunting',smooth=True)
            g.tube(edge,.34,SUN,BRASS,5,'piped hem')
        for j in range(4):
            g.disk((65.71,90.8-14.7*j,8.89*side),Z*side,1.72,2.4,1.48,
                   GOLD,BRASS,'tie clasp',n=10)
    for x,y,z,k in ((45.71,106.5,0.,1.02),(26.5,115.7,0.,1.07)):
        bell(g,x,y,z,k)


def sunflower(g):
    # Two ranks of pressed petals and a seed board arranged in paired spirals.
    p = V((0.,136.,7.2))
    for j in range(2):
        for i in range(17):
            a = tau*(i+.5*j)/17.
            d = X*cos(a)+Y*sin(a)
            tangent = Y*cos(a)-X*sin(a)
            path = []
            for r,w,h,bend in ((4.4,.55,.1,.0),(8.4,1.89,.83,.12),
                               (11.99,2.02,1.84,.8),(14.51,.13,1.93,1.55)):
                w *= 1. if j else 1.21
                q = p+d*r*(1.-.192*j)+tangent*bend+Z*(1.33*j+h)
                path.append([q+tangent*w*u+Z*v for u,v in
                             ((-1.,.08),(-.36,.56),(0.,.21),(.51,.6),(1.,.1),(0.,-.59))])
            shades = (OAK,HONEY,GOLD,SUN) if j else (BURNT,GILT,HONEY,GOLD)
            g.piece(path,lambda k,u,q:tone(shades[k],1.16 if u in (1,3) else .94),
                    BRASS,'sunray')
    g.disk(p+Z*1.63,Z,8.65,8.4,2.35,BARK,WOOD,'sunflower heart',n=30)
    for j in range(62):
        a = 2.4*j
        r = 7.58*((j+1)/62.)**.5
        g.disk(p+Z*(4.2-r*.16)+r*(X*cos(a)+Y*sin(a)),Z,.71,.87,.46,
               HONEY if j%3 else GILT,BRASS,'seed',n=5)


def swallow(g):
    # A blue-and-white songbird perched on the harvest bell with spread wings.
    # Each cobalt primary is fluted, asymmetrical and tipped in turquoise.
    for s in SIDES:
        for i in range(10):
            a = i/9.
            start = V((s*(2.49+.72*a),136.13-3.64*a,11.56))
            goal = V((s*(25.62-9.18*a**1.88),147.4-19.4*a,9.83+2.11*a))
            spine = bez(start,start+V((s*7.1,6.-12.3*a,1.81)),
                        goal+V((-s*7.67,-6.52+4.1*a,.32)),goal,n=9)
            rings = []
            for j, q in enumerate(spine):
                t = j/9.
                tangent = spine[min(j+1,9)]-spine[max(0,j-1)]
                axis = Z.cross(tangent).normalized()*s
                w = (.13+1.49*sin(pi*t)**.72)*(1.-.36*a)
                rings.append([q+axis*u*w+Z*v*w for u,v in
                              ((-1.,0.),(-.51,.23),(.1,.41),(.55,.33),(1.,0.),(.05,-.36))])
            tint = LAPIS if i%2 else COBALT
            g.piece(rings,lambda j,k,q:tone(blend(tint,TURQUOISE,(j/9.)**1.67),
                    (.61,.91,1.2,1.12,.84,.48)[k]),SILK,'primary')
            g.tube([p+Z*.47 for p in spine[4:]],
                   [.19,.194,.17,.11,.08,.019],SKY,BRASS,5,'quill')
        for i in range(7):
            p = V((s*2.16,135.6,12.74))
            g.leaf(p,(s*(13.42-i*.67),5.23-i*1.9,.12),1.22,SEA,SKY,Z,'covert')
        g.tube(bez((1.63*s,131.2,12.09),(3.01*s,127.4,11.6),
                   (7.29*s,125.93,12.1),(11.72*s,121.93,12.4),n=7),
               [.62,1.,1.41,1.59,1.29,.93,.7,.08],LAPIS,SILK,7,'streamer',wide=.4)
    g.tiers([(0,127.54,11.77,.83,.67),(0,129.42,11.65,2.21,1.72),
             (0,134.3,11.31,3.97,2.18),(0,137.71,11.33,3.68,2.37),
             (0,141.14,11.79,2.81,1.72)],15,
            [COBALT,LAPIS,SKY,TURQUOISE,BLUE],FLEECE,'bluebird',smooth=True)
    g.plum((0,133.57,13.42),(2.71,4.48,1.15),WHITE,'breast',n=13,rows=7)
    g.plum((0,139.17,12.11),(3.55,3.95,2.42),LAPIS,'head',n=14,rows=7)
    for i in range(3):
        g.leaf((.14*i,141.59,12.99),(-2.77+i*1.75,3.18+.65*i,-.79),
               .91,COBALT,SKY,Z,'tuft')
    for s in SIDES:
        g.plum((s*1.67,139.61,14.03),(.91,1.15,.56),INK,'eye',n=10,rows=5)
        g.disk((s*1.64-.2,139.91,14.51),Z,.3,.34,.17,MILK,FLEECE,'catchlight',n=8)
        g.plum((s*2.12,137.73,13.58),(.8,.39,.34),WHITE,'cheek',n=7,rows=4)
    g.tube([(0,138.32,14.03),(0,138.,14.99),(0,137.63,16.51)],
           [1.18,1.03,.083],GOLD,BRASS,6,'bill')


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    PATH.parent.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Carver('The Willow Gate')
    span(g)
    for s in SIDES:
        g.place = lambda p: V((s*p[0],p[1],p[2]))
        footing(g)
        sprays(g)
        swags(g)
        garland(g)
        g.place = lambda p: V((p[0],p[1],s*p[2]))
        sunflower(g)
    g.place = V
    swallow(g)
    bell(g,0.,122.29,0.,1.24)
    # The centre brooch and beak have volume within the same depth budget.
    # Retain an undistorted arch silhouette and an exact 171 m overall span.
    # Fit just the tips of wheat at the outer edges. The posts remain at ±67.
    xscale = 9.5/(max(abs(x) for x,_,_ in g.vertices)-76.)
    def fit(x):
        return x if abs(x)<=76. else (1 if x>0 else -1)*(76.+(abs(x)-76.)*xscale)
    zscale = 14./max(abs(z) for _,z,_ in g.vertices)
    g.vertices = [(fit(x),z*zscale,y) for x,z,y in g.vertices]
    limits = [min(y for x,_,y in g.vertices if abs(x)<=w) for w in (51.,8.)]
    assert limits[0]>=99. and limits[1]>=120., limits
    mats = [material('Striped willow',.78),material('Hammered gold leaf',.34,.41),
            material('Painted porcelain',.61),material('Stitched flowers',.75)]
    count = sum(len(f)-2 for f in g.faces)
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    painted_glb(obj,PATH)
    with PATH.open('rb') as stream:
        magic,ver,length,n,fmt = struct.unpack('<4sIII4s',stream.read(20))
        assert (magic,ver,length,fmt)==(b'glTF',2,PATH.stat().st_size,b'JSON')
        meta = json.loads(stream.read(n))
    prims = meta['meshes'][0]['primitives']
    assert len(prims)==len(mats)
    assert sum(meta['accessors'][r['indices']]['count'] for r in prims)==count*3
    positions = [meta['accessors'][r['attributes']['POSITION']] for r in prims]
    low = [min(m['min'][i] for m in positions) for i in range(3)]
    high = [max(m['max'][i] for m in positions) for i in range(3)]
    summary = dict(file=PATH.name,bytes=length,triangles=count,parts=dict(g.parts),
                   min=low,max=high,opening_y_at_halfwidth_51_and_8=limits,
                   column_center=67.,draws=len(prims))
    print('PASS',PATH.name,count,'triangles',low,high,'clearance',limits,flush=True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meadow_garland.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')


if __name__ == '__main__':
    build()
