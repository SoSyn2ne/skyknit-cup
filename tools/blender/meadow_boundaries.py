"""Chalk enclosure, golden wheel fence and apple-picking tools.

Y up, ground at zero, village road facing +Z. The fence and the wall
continue along X. Run tools/world_tour_blender.ps1 -Model meadow_boundaries.
"""
import json
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Z, material, tone
from meadow_mill import Joinery, PAINT, STONE, BRASS, CLOTH
from tour_paint import painted_glb

ART = ROOT / "godot/art/meadow"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/meadow_boundaries"
SIDES = (-1, 1)
LIME,CHALK,SAND,OCHRE = "fff3ce","eee2ba","d0a479","a17646"
STRAW,SUN,LEMON,FLAX = "eca542","ffc832","ffed79","f7d388"
MOSS,LEAF,HERB = "587129","9dbf32","36702b"
OAK,TEAK,LARCH,UMBRA = "8e4520","b65a25","e59e4b","442427"
DEEP,AZURE,SEA,IRON = "17384a","0764a1","27a1a0","30313a"
RUBY,CRIMSON,SCARLET = "9f1320","d31a24","fa3832"


def drystone(g):
    # Tapered rubble heart. A footing below the grass closes the gaps on slopes.
    rng = Random(231)
    g.box(0,-.245,0,14.,5.51,1.19,"75634b",STONE,"rubble")
    beds = [
        (-.89,.52,1.09,[-7,-5.25,-1.74,1.10,4.46,7]),
        (.49,1.41,.998,[-7,-3.92,.06,3.32,7]),
        (1.39,2.32,.931,[-7,-5.76,-2.88,-.7,1.78,4.58,7]),
        (2.28,2.96,1.038,[-7,-3.81,-1.06,2.79,5.37,7])]
    palette = ("c4ad8b","f2d9a9","b39d7c","f1e2c5","d1b68a","ac9a80")
    for row,(lo,hi,d,edges) in enumerate(beds):
        for i,(a,b) in enumerate(zip(edges,edges[1:])):
            corners = ((a+.23,d),(b-.28,d),(b,d-.19),(b,-d+.21),
                       (b-.20,-d),(a+.17,-d),(a,-d+.32),(a,d-.21))
            h = rng.uniform(.002,.102) if row==3 else 0.
            rings = []
            for frac,scale in ((0,.892),(.41,1.),(1.,.91)):
                points = []
                for x,z in corners:
                    cx = (a+b)*.5
                    px = cx+(x-cx)*scale
                    py = lo+(hi-h-lo)*frac+rng.uniform(-.047,.035)
                    points.append((px,py,z*scale+rng.uniform(-.061,.061)))
                rings.append(points)
            tint = rng.choice(palette) if row<3 else ("e4d5ab" if i%2 else CHALK)
            def chalk(j,k,p):
                color = tint
                if j==2 and ((k+i*3+row*5)%9==3 or row==3 and i==2 and k in (0,4,7)):
                    color = "8a9d42"
                return tone(color,(.64,.96,1.1)[j])
            g.piece(rings,chalk,STONE,"spalled chalk")
    for j,(x,y,s) in enumerate(((-5.7,.44,1),(-4.98,.55,1),(-3.33,1.43,-1),
                                (-3.81,1.32,-1),(-.92,2.19,1),(1.19,2.21,1),
                                (4.02,.48,-1),(5.29,1.33,1))):
        z = s*(.945 if y<1. else .85)
        g.tiers([(x,y-.19,z,.24,.122),(x+.05,y+.03,z,.53,.185),
                 (x+.17,y+.25,z,.28,.12)],4,[MOSS,"94a635",LEAF],STONE,"lichen",j)


def fence(g):
    x = -6.57
    for y in (1.14,2.49):
        g.box(0,y,-.197,16.,.41,.37,"435634",PAINT,"oak rail")
        g.box(0,y+.182,-.179,16.,.073,.397,"818a52",PAINT,"worn edge")
    # White hewn oak with a scalloped shoulder and a chisel-cut cap.
    rings = []
    for y,w,d in ((-2.,.46,.39),(.17,.48,.41),(.49,.36,.33),(3.10,.37,.31),
                  (3.30,.49,.36),(4.01,.49,.36),(4.32,.33,.27),(4.69,.075,.15)):
        rings.append([(x+u*w,y,v*d) for u,v in
                      ((-.76,1),(.76,1),(1,.69),(1,-.69),(.76,-1),(-.76,-1),(-1,-.69),(-1,.69))])
    g.piece(rings,lambda j,i,p:(OCHRE,SAND,CHALK,LIME,SAND,LIME,CHALK,LIME)[j],PAINT,"cap post")
    for y in (1.14,2.49):
        g.tube([(x,y,.325),(x,y,.421)],.104,IRON,PAINT,6,"bolt")
    g.box(x,2.76,0,1.,.52,.79,STRAW,PAINT,"ribbon")
    for d in SIDES:
        rows = []
        for i,(dx,dy,w) in enumerate(((.1,.08,.24),(.91,.29,.2),(1.68,.13,.24),
                                      (2.26,-.09,.23),(3.01,-.37,.16))):
            rows.append([(x+dx,2.6+dy+(s*w if d>0 else -.56*dx+s*w),.24+.052*sin(i)+q*.046)
                         for s,q in ((-1,-1),(-1,1),(1,1),(1,-1))])
        g.piece(rows,lambda j,i,p:(STRAW,FLAX,LEMON,STRAW,SUN)[j],PAINT,"straw streamers")
    # Alternating folded vanes, with a pin set through the white post.
    for i in range(8):
        a = i*pi/4.
        rings = []
        for u,v,w,h in ((.116,-.052,.09,.48),(.805,.131,.29,.522),(1.12,.69,.037,.425)):
            rings.append([(x+u*cos(a)-(v+k*w)*sin(a),3.57+u*sin(a)+(v+k*w)*cos(a),h+j*.081)
                          for k,j in ((-1,0),(0,1),(1,0),(0,-.56))])
        g.piece(rings,lambda j,k,p: (LEMON if k==1 else SUN if i%2 else "fc7925"),PAINT,"wheel vane")
    g.disk((x,3.57,.457),Z,.317,.317,.177,"c66021",PAINT,"sun face",n=8)
    g.tube([(x,3.57,.58),(x,3.57,.647)],.149,LEMON,PAINT,6,"sun pin")


def pippin(g, p, radius, seed, leaf=False):
    x,y,z = p
    colors = [(RUBY,CRIMSON,SCARLET,"ff9551"),("b83916","ea651f","fab92a","ffcd45"),
              ("751227","bc172a","ef1e31","ff8228"),("6f9317","97bd1d","d1da35","ffde65")]
    g.tiers([(x,y-.9*radius,z,.45*radius,.45*radius),
             (x,y-.22*radius,z,.89*radius,.89*radius),
             (x+.037,y+.35*radius,z,1.02*radius,.98*radius),
             (x+.02,y+.856*radius,z,.49*radius,.49*radius)],
            6,list(colors[(seed*5+seed//3)%4 if seed%7==0 else seed%3]),
            PAINT,"apple",phase=seed*.71,rough=.061,smooth=True)
    if leaf:
        g.tube([(x,y+.72*radius,z),(x+.13,y+1.23*radius,z-.043)],.054,UMBRA,PAINT,4,"stem")
        rows = []
        for t,r in ((.02,.043),(.45,.174),(1.,.021)):
            u = x+.12+.52*t*cos(seed)
            h = y+1.1*radius+t*.17
            d = z+.52*t*sin(seed)
            rows.append([(u-r*m*sin(seed),h+v*r,d+r*m*cos(seed))
                         for m,v in ((-1,0),(0,.73),(1,0),(0,-.36))])
        g.piece(rows,lambda j,i,p:LEAF if i==1 else HERB,PAINT,"leaf")


def wheel(g, x, z, r, outward, n):
    hub = r+.005
    for i in range(n):
        a = i*tau/n
        y = hub+r*.856*sin(a)
        g.beam((x,hub,z),(x+r*.856*cos(a),y,z),.101*r,.121*r,
               TEAK if i%2 else LARCH,PAINT,"spoke")
        rings = []
        for offset in (-.5,0,.5):
            b = a+offset*tau/n
            rings.append([(x+k*r*cos(b),hub+k*r*sin(b),z+r*t*outward)
                          for k,t in ((.81,-.101),(.968,-.111),(1.,-.079),
                                      (1.,.072),(.963,.126),(.81,.108))])
        g.piece(rings,lambda j,k,p:(OAK,IRON,IRON,IRON,"b44824",LARCH)[k],PAINT,"felly")
        if i%2==0:
            g.tube([(x+r*.902*cos(a),hub+r*.902*sin(a),z+outward*v*r)
                    for v in (.106,.145)],.041*r,SUN,BRASS,4,"brass cleat")
    g.tube([(x,hub,z+t*outward*r) for t in (-.21,-.104,.139,.195)],
           [r*.177,r*.223,r*.208,r*.15],DEEP,PAINT,9,"hub")
    g.disk((x,hub,z+r*.196*outward),Z*outward,r*.159,r*.159,r*.088,SUN,BRASS,"axle nut",n=8)


def sack(g, x, z, h, r, seed):
    # Bulging sacks with an offset, puckered neck and a stitched seam.
    sections = [(0,.75,SAND),(.13,.93,FLAX),(.35,1.,LIME),(.39,1.01,CRIMSON),
                (.449,1.012,CRIMSON),(.49,1.,LIME),(.68,.95,CHALK),
                (.80,.69,FLAX),(.893,.237,OCHRE),(1.,.47,CHALK)]
    def center(t):
        return x+.33*t*t*sin(seed),3.01+h*t,z+.18*t*t*cos(seed)
    g.tiers([(*center(t),w*r,w*r*.97) for t,w,c in sections],10,
            [c for t,w,c in sections],CLOTH,"miller's sack",phase=.36*seed,rough=.058,smooth=True)
    a,b,c = center(.893)
    g.tiers([(a,b-.16,c,.429*r,.429*r),(a,b+.11,c,.331*r,.331*r)],9,
            OAK,PAINT,"binding")
    g.tube([(a,b,c+.22),(a+.61,b-.19,c+.57),(a+.43,b-.96,c+1.13)],.069,
           OCHRE,PAINT,5,"cord")
    d = 1. if z>0 else -1.
    for t in (.48,.54,.6,.66,.72,.77):
        a,b,c = center(t)
        p = c+d*r*(1.009-max(t-.64,0.)*1.93)
        g.beam((a-.16,b-.08,p),(a+.16,b+.09,p),.083,.11,DEEP,PAINT,"thread")


def farmcart(g):
    # Broad rear wheels and a small swivelling wheel under the shafts.
    for side in SIDES:
        wheel(g,-2.21,side*3.12,2.37,side,10)
    wheel(g,4.86,0,1.59,1,8)
    g.tube([(-2.21,2.376,-3.14),(-2.21,2.376,3.14)],.315,IRON,PAINT,8,"through axle")
    g.tube([(4.86,1.595,-.79),(4.86,1.595,.79)],.182,IRON,PAINT,8,"kingpin")
    for side in SIDES:
        g.beam((4.86,1.55,side*.56),(3.51,2.78,side*.56),.41,.37,DEEP,PAINT,"fork")
        g.beam((-6.02,2.37,side*1.58),(3.71,2.56,side*1.58),.544,.41,UMBRA,PAINT,"keel")
        path = [(1.67,2.54,side*1.59),(3.41,2.65,side*1.59),
                (5.27,3.51,side*1.89),(6.87,3.48,side*2.16)]
        g.tube(path,[.278,.291,.238,.197],LARCH,PAINT,6,"shafts")
        g.tube([(5.68,3.48,side*1.93),(6.15,3.49,side*2.01),
                (6.83,3.48,side*2.15)],[.234,.246,.284],DEEP,PAINT,6,"handgrip")
    g.box(3.4,2.55,0,.57,.62,3.74,TEAK,PAINT,"bolster")
    for i in range(8):
        g.box(-1.17,2.895,-2.17+i*.62,9.81,.361,.612,OAK if i%2 else TEAK,PAINT,"floorboard")
    for face in SIDES:
        for i,c in enumerate((DEEP,AZURE,SEA)):
            g.box(-1.18,3.33+.577*i,face*(2.31+i*.066),9.75,.546,.224,c,PAINT,"painted panel")
        g.box(-1.18,4.898,face*2.47,9.96,.301,.332,STRAW,PAINT,"rim")
        for u in (-5.83,-3.65,-.89,1.47,3.51):
            g.beam((u,2.823,face*2.36),(u,5.27,face*2.588),.277,.258,
                   LARCH,PAINT,"stake")
            g.tube([(u,4.49,face*2.59),(u,4.49,face*2.741)],.126,SUN,BRASS,6,"rivet")
        for u in (-4.76,.25,2.44):
            # Little stylised ears painted on both outboards.
            g.grain((u,3.07),(u,4.58),.186,face*2.61,SUN,BRASS)
            for d in SIDES:
                g.grain((u,3.36),(u+d*.56,4.28),.19,face*2.63,FLAX,BRASS)
    g.box(3.54,3.75,0,.36,1.83,4.59,TEAK,PAINT,"nose board")
    # Load rack leans back. Clear sight through the rungs from either side.
    for face in SIDES:
        g.beam((-5.87,2.66,face*2.18),(-6.63,7.73,face*2.46),.374,.359,
               OAK,PAINT,"ladder stiles")
    for i in range(6):
        g.box(-5.99-i*.132,3.43+i*.818,0,.35,.324,4.78+.086*i,LARCH,PAINT,"rack rung")
    g.box(-1.63,3.91,0,.25,1.82,4.77,OAK,PAINT,"apple bin")
    g.box(1.,4.36,0,4.83,.39,4.47,"b33523",PAINT,"fruit beneath")
    for i,(x,z,h,r) in enumerate(((-4.81,-.97,4.34,1.1),(-4.69,1.05,4.79,1.18),
                                  (-2.82,.16,3.91,1.17))):
        sack(g,x,z,h,r,2.1+i*1.51)
    for layer in range(3):
        for i in range(5-layer):
            for j in range(4-layer):
                key = i*4+j+layer*5
                p = (-1.016+i*.962+layer*.481,4.879+.749*layer+.061*cos(key),
                     -1.516+j*1.014+layer*.507)
                pippin(g,p,.525+.021*sin(key),key,leaf=layer==2 or key%3==0)


def ladder(g):
    # A splayed orchard ladder with tenoned rungs. Top leans away from camera.
    def point(side,t):
        return (side*(1.683-.706*t),.12+15.71*t,1.13-4.7*t)
    for side in SIDES:
        g.beam(point(side,0),point(side,1),.413,.431,LARCH,PAINT,"stile")
        for t in (.015,.712,.947):
            g.beam(point(side,t-.01),point(side,t+.01),.48,.495,
                   DEEP if t<.2 else SEA,PAINT,"binding")
    for i in range(11):
        t = .067+i*.084
        a,b = point(-1,t),point(1,t)
        g.beam(a,b,.327,.483,TEAK if i%3 else LARCH,PAINT,"tenon rung")
        for x,y,z in (a,b):
            g.tube([(x,y,z+.142),(x,y,z+.285)],.104,UMBRA,PAINT,5,"pegs")
    # A hazel basket stands against the feet on the sunny side.
    x,z = .19,2.56
    g.tiers([(x,.011,z,.924,.924),(x,.213,z,1.,1.),(x,1.21,z,1.213,1.213),
             (x,1.74,z,1.242,1.242)],12,[OAK,STRAW,LARCH,OAK],PAINT,"willow basket")
    for y,r in ((.322,1.063),(.81,1.163),(1.34,1.256),(1.68,1.311)):
        g.tiers([(x,y-.058,z,r,r),(x,y+.058,z,r,r)],12,FLAX,PAINT,"woven rim")
    for i in range(12):
        a = i*tau/12.
        g.beam((x+.989*cos(a),.23,z+.989*sin(a)),(x+1.27*cos(a),1.76,z+1.27*sin(a)),
               .121,.115,STRAW,PAINT,"willow rib")
    g.tube([(x+1.219*cos(i*pi/12.),1.62+1.724*sin(i*pi/12.),z+.246*sin(i*pi/12.))
            for i in range(13)],.082,OAK,PAINT,5,"basket handle")
    for j in range(7):
        a = j*tau/7.
        pippin(g,(x+.756*cos(a),1.898,z+.756*sin(a)),.371,j,j%2==1)
    for j in range(3):
        a = j*tau/3.
        pippin(g,(x+.372*cos(a),2.294,z+.372*sin(a)),.386,31+j,True)
    # A linen wrap marks the upper end when seen against the foliage.
    for j in range(2):
        g.tube([(1.19,11.39,-2.27),(1.72,11.08,-2.03),
                (1.69-j*.34,10.61,-1.98),(1.56-j*.43,9.86,-2.36)],
               [.152,.191,.182,.093],FLAX if j else SCARLET,PAINT,4,"ribbon",wide=.55)


# Keep one draw call per repeating element and reserve brass and sailcloth
# for the cart, which is seen much closer during the tree-top turn.
ASSETS = [
    ("drystone",drystone,1099,(-7.,-3.,-1.2),(7.,3.,1.2)),
    ("fence",fence,585,(-8.,-2.,-.65),(8.,5.,.65)),
    ("farmcart",farmcart,8500,(-7.,0.,-4.),(7.,8.,4.)),
    ("ladder",ladder,1960,(-2.,0.,-4.),(2.,16.,4.))]


def export(name, sculpt, budget, lower, upper, materials):
    g = Joinery(name)
    sculpt(g)
    slots = sorted({m for m,smooth in g.materials})
    g.materials = [(slots.index(m),smooth) for m,smooth in g.materials]
    obj = g.finish([materials[k] for k in slots],release_geometry=True)
    g.pigment.clear()
    path = ART / (name+".glb")
    painted_glb(obj,path)
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size==path.stat().st_size
        doc = json.loads(src.read(n))
    groups = doc["meshes"][0]["primitives"]
    acc = doc["accessors"]
    positions = [acc[p["attributes"]["POSITION"]] for p in groups]
    triangles = sum(acc[p["indices"]]["count"]//3 for p in groups)
    lo = [min(p["min"][i] for p in positions) for i in range(3)]
    hi = [max(p["max"][i] for p in positions) for i in range(3)]
    assert len(groups)==len(slots) and 0<triangles<=budget, (name,triangles)
    assert all(lower[i]-.001<=lo[i]<hi[i]<=upper[i]+.001 for i in range(3)), (name,lo,hi)
    print("PASS",name,triangles,"triangles",lo,hi,flush=True)
    return obj,dict(file=path.name,bytes=size,triangles=triangles,draws=len(groups),
                    min=lo,max=hi,parts=dict(g.parts))


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    materials = {
        STONE:material("Chalk and lichen",.87),
        BRASS:material("Studs and inlaid brass",.34,.32),
        PAINT:material("Orchard joinery",.61),
        CLOTH:material("Stitched linen",.86)}
    stats = {}
    for i,spec in enumerate(ASSETS):
        obj,stats[spec[0]] = export(*spec,materials)
        # Line up independent assets for inspection in the original file.
        obj.location.x = (i-1.5)*17.
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"meadow_boundaries.blend"))=={"FINISHED"}
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS hillside paddock and harvest tools",flush=True)


if __name__=="__main__":
    build()
