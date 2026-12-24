"""The rising causeway and the secondary cable-free links of Whale Island.

The long viaduct is exported in world coordinates. The second bridge is
centred locally with its path along X. Both use Godot Y up. Rebuild with
tools/world_tour_blender.ps1 -Model whale_bridges.
"""

import json
from functools import lru_cache
from math import cos, sin, pi, tau, sqrt
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend, bez
from whale_gate import Dawn, LIME, BRASS, ENAMEL, MARBLE, LIGHT, SILK
from tour_paint import painted_glb

ART = ROOT/"godot/art/whale"
QA = ROOT/"artifacts/grand-prix/world-tour/qa/whale_bridges"
SIDES = (-1,1)
INK, DEEP, SKY, LAKE = "10263a","195266","1e87a8","107d8c"
JADE, TEAL, FOAM = "32d5b5","10abb5","a4ffeb"
PINE, LEAF, GREEN, SPRING = "193d36","266034","599341","a4c954"
SHALE, GREY, SAND, BLUSH, IVORY, WHITE = "696572","aca3a0","b98958","e8c394","fff0ca","fff8e5"
WOOD, BARK, BRONZE, COPPER = "481f2b","72351f","a95724","d27321"
FLAME, RED, AMBER, GOLD, SUN = "ff671d","db3013","fa8c12","ffb435","ffec8d"

# Position and derivative of each Hermite knot, measured in metres.
LANDINGS = (
    (0.,(109.,178.,-215.),(-.131,.22,-.99)),
    (58.,(92.,193.,-270.),(-.427,.33,-.91)),
    (115.,(67.,213.,-321.),(0.,.471,-1.)),
    (174.,(84.,245.,-377.),(.475,.425,-.861)),
    (215.,(108.,258.,-410.),(.64,.28,-.766)),
)


@lru_cache(maxsize=3072)
def frame(s):
    if s<=0. or s>=215.:
        u,pos,vel = LANDINGS[0 if s<=0. else -1]
        tangent = V(vel)
        center = V(pos)+tangent*(s-u)
    else:
        j = next(i for i,r in enumerate(LANDINGS) if r[0]>=s)
        u,a,p = LANDINGS[j-1]
        v,b,q = LANDINGS[j]
        a,b,p,q = map(V,(a,b,p,q))
        t = (s-u)/(v-u)
        center = ((1.+2.*t)*(1.-t)**2*a+t*t*(3.-2.*t)*b+
                  (v-u)*(t*(1.-t)**2*p-t*t*(1.-t)*q))
        tangent = 6.*t*(1.-t)*(b-a)/(v-u)+(1.-4.*t+3.*t*t)*p+(3.*t*t-2.*t)*q
    return center,Y.cross(tangent).normalized()


def rising(p):
    center,n = frame(float(p[0]))
    return V((center.x,p[1],center.z))+n*p[2]


def deck(s,small):
    return 10.*(1.-(s/60.)**2) if small else frame(float(s))[0].y


def path(g,small):
    left,right,n,w = (-60.,60.,24,6.04) if small else (0.,215.,76,7.38)
    profile = ((-.83,-4.26,GREY),(.83,-4.26,BLUSH),(.965,-3.77,IVORY),
               (.965,-2.23,SAND),(1.,-2.1,WHITE),(1.,-.82,BLUSH),(.93,0.,IVORY),
               (-.93,0.,WHITE),(-1.,-.82,BLUSH),(-1.,-2.1,WHITE),(-.965,-2.23,SAND),
               (-.965,-3.77,IVORY))
    stations = [left+(right-left)*i/n for i in range(n+1)]
    if not small:
        stations = sorted(set(stations).union(s for s,_,_ in LANDINGS))
    g.piece([[(u,deck(u,small)+dy,d*w) for d,dy,c in profile] for u in stations],
            lambda i,k,p:profile[k][2],MARBLE,"pitched promenade")
    if small:
        # Leave room for the end caps of the rolled edge.
        stations[0]+=.25
        stations[-1]-=.25
    for d in SIDES:
        g.tube([(u,deck(u,small)-2.61,d*w*.971) for u in stations],.52,TEAL,ENAMEL,5,"glazed course")
        if not small:
            for x,y,r,c in ((.945,-3.49,.276,GOLD),(.607,-.023,.155,COPPER)):
                g.tube([(u,deck(u,small)+y,d*w*x) for u in stations],r,c,BRASS,4,"gilt string course")
    if not small:
        for j,u in enumerate(stations[1:-1:2]):
            g.bar((u,deck(u,False)-.04,-4.28),(u,deck(u,False)-.04,4.28),
                  .149,.34,BLUSH if j%2 else GREY,LIME,"tread joint")


def pier(g,s,bottom,small):
    h = deck(s,small)
    w = 3.62 if small else 5.48
    d = 6.48 if small else 8.13
    l = h-bottom
    # From the suspended gold needle to the cornice of a flared capital.
    g.octagonal(s,0.,[(bottom,.051,.051,BRONZE),(bottom+l*.11,w*.33,d*.37,GOLD),
                      (bottom+l*.14,w*.71,d*.61,AMBER),(bottom+l*.21,w*.39,d*.47,JADE),
                      (bottom+l*.33,w*.53,d*.58,LAKE),(bottom+l*.45,w*.71,d*.68,IVORY),
                      (bottom+l*.51,w*.885,d*.82,SAND),(bottom+l*.56,w*.81,d*.72,IVORY),
                      (h-10.3,w*.83,d*.84,BLUSH),(h-8.4,w,d,IVORY),
                      (h-6.37,w,d,BLUSH),(h-5.54,w*.911,d*.97,SAND),
                      (h-4.61,w,d,WHITE),(h-2.32,w,d,GREY)],LIME,"suspended pier")
    for t,r,z in ((.229,.52,.58),(.52,.96,.88)):
        y = bottom+l*t
        g.octagonal(s,0.,[(y-.671,w*r*.94,d*z*.951,BRONZE),(y,w*r,d*z,GOLD),
                          (y+.471,w*r,d*z,SUN)],BRASS,"pendant collar")
    for face in SIDES:
        g.leaf((s,bottom+.093*l,d*.42*face),(s,bottom+.455*l,d*.704*face),
               .4*w,face*.62,FOAM,ENAMEL,"pier inlay")
        if not small:
            for side in SIDES:
                g.leaf((s,bottom+.15*l,face*.564*d),(s+side*w*.636,bottom+.491*l,face*.79*d),
                       .91,face*.469,GOLD,bend=side*1.15)
            g.disk((s,bottom+.365*l,face*d*.61),Z*face,.849,1.623,.694,FOAM,LIGHT,"pier light",n=8)


def scroll(g,x,y,z,w,side,face):
    center = V((x,y,z))
    def at(a,b,c):
        return center+V((a*w*side,b*w,face*c))
    points = bez(at(-2.54,-1.31,0.),at(-.7,-1.,.28),at(-1.28,1.12,.49),at(.06,.97,.49),n=7)
    for i in range(1,12):
        angle = pi*.5-i*tau/13.
        points.append(at(.06+(1.-i*.066)*cos(angle),(1.-i*.069)*sin(angle),.49))
    g.tube(points,[w*(.12+.11*sin(j*pi/18.)) for j in range(19)],GOLD,BRASS,5,"curl")
    g.leaf(at(-1.3,.31,.62),at(-1.41,1.66,.71),.24*w,.34*face,SUN)


def bow(g,left,right,drop,small):
    mid,r = (right+left)*.5,(right-left)*.5-(2.68 if small else 3.59)
    w = 4.86 if small else 5.89
    n = 18 if small else 26
    def at(a,v=0.,z=0.):
        s = mid-r*cos(a)
        h = deck(s,small)-8.11-drop*(1.-sin(a))
        return V((s,h+v,z))
    profile = ((0.,-w,BLUSH),(0.,w,IVORY),(.41,w+.63,WHITE),
               (1.13,w+.63,IVORY),(1.41,w,LAKE),(3.67,w,TEAL),
               (3.97,w+.79,BLUSH),(4.92,w+.79,WHITE),(5.31,w,SAND),
               (5.31,-w,IVORY),(4.92,-w-.79,WHITE),(3.97,-w-.79,BLUSH),
               (3.67,-w,TEAL),(1.41,-w,LAKE),(1.13,-w-.63,IVORY),(.41,-w-.63,WHITE))
    g.piece([[at(i*pi/n,h,z) for h,z,c in profile] for i in range(n+1)],
            lambda j,k,p:profile[k][2],MARBLE,"pierced vault")
    for face in SIDES:
        g.tube([at(i*pi/n,1.58,face*(w+.19)) for i in range(n+1)],
               .37,GOLD,BRASS,4,"gilded arch")
        if not small:
            g.tube([at(i*pi/n,4.89,face*(w+.79)) for i in range(n+1)],
                   .271,COPPER,BRASS,4,"arch trim")
            for i in range(1,n,2):
                g.disk(at(i*pi/n,2.694,face*(w+.083)),face*Z,.468,.591,
                       .501,SUN,BRASS,"rosette",n=6)
        for side in SIDES:
            # An inverted rib springs out of each haunch to support the sill.
            a = .43 if side<0 else pi-.43
            b = .93 if side<0 else pi-.93
            p,q = at(a,3.46,w*.738*face),at(b,2.47,w*.738*face)
            pivot = V((p.x,deck(p.x,small)-4.,p.z))
            path = bez(p,pivot-Y*3.,V((q.x,pivot.y-1.,q.z)),q,n=8)
            g.tube(path,1.15,IVORY,MARBLE,6,"open spandrel")
            if not small:
                g.tube([c+Z*face for c in path],.283,GOLD,BRASS,4,"spandrel wire")
                scroll(g,p.x+side*1.67,pivot.y-3.88,face*(w+.53),1.77,side,face)
    # Golden hanging keystone, visible along the entire path.
    h = deck(mid,small)-8.11
    g.octagonal(mid,0.,[(h-3.68,.893,1.04,BRONZE),(h-1.32,1.967,w-.74,BLUSH),
                        (h+3.33,2.51,w+.89,IVORY),(h+5.16,2.88,w+.78,WHITE)],
                MARBLE,"keystone")
    for face in SIDES:
        g.disk((mid,h+1.95,face*(w+.94)),face*Z,1.86,2.21,.83,GOLD,BRASS,"arch seal",n=8)
        g.disk((mid,h+1.95,face*(w+1.54)),face*Z,1.32,1.56,.71,LAKE,ENAMEL,"seal inlay",n=8)
        if not small:
            for side in SIDES:
                g.leaf((mid,h+.13,face*(w+1.41)),
                       (mid+side*4.68,h+4.22,face*(w+1.55)),.77,.42*face,SUN)


def railing(g,start,end,n,small):
    w = 5.57 if small else 6.79
    for face in SIDES:
        z = w*face
        for i in range(n+1):
            s = start+(end-start)*i/n
            h = deck(s,small)
            g.turned(s,z,[(h-.31,.97,SHALE),(h+.36,.957,WHITE),(h+1.08,.57,BLUSH),
                          (h+3.66,.481,IVORY),(h+4.32,.821,WHITE),(h+4.77,.78,BLUSH)],
                     5 if small else 7,MARBLE,"turned baluster")
            if i%3==0:
                g.turned(s,z,[(h+4.67,.614,BRONZE),(h+5.17,.98,AMBER),(h+6.13,.35,SUN),
                              (h+6.57,.061,GOLD)],6,BRASS,"cap")
            if i==n:
                continue
            u = start+(end-start)*(i+1)/n
            k = deck(u,small)
            for y,width,c,mat in ((.83,.79,IVORY,MARBLE),(4.12,.68,BLUSH,MARBLE),
                                  (4.55,.24,GOLD,BRASS)):
                g.bar((s,h+y,z),(u,k+y,z),width,width,c,mat,"running rail")
            p = ((s+u)*.5,(h+k)*.5+2.43,z)
            for x,b in ((s,h),(u,k)):
                g.bar((x,b+.93,z),p,.423,.412,WHITE,MARBLE,"splay")
            if not small:
                g.disk(p,Z*face,.506,.574,.41,TEAL,ENAMEL,"glaze",n=6)


def banner(g,x,z,d,small,scale=1.):
    y = deck(x,small)
    a = (.82 if small else 1.12)*scale
    h = y+19.7*a
    g.turned(x,z,[(y-.27,.912,WOOD),(y+.33,1.099,GOLD),(y+1.51,.48,COPPER),
                  (h-.41,.273,GOLD),(h+.71,.54,AMBER),(h+2.93,.056,SUN)],
             6,BRASS,"pennant staff")
    for j in SIDES:
        rings = []
        for k in range(12):
            f = k/11.
            w = a*(1.47-1.22*f**3)
            s = x+d*(.21+f*(13.51+1.04*j)*a)
            q = y+a*(15.2+j*(1.31+f*f)+1.217*sin(5.1*f+.31*j))
            r = z+.706*a*sin(tau*f*1.13+.211)
            rings.append([(s,q+w*i,r+t*.078+w*i*.175*cos(5.51*f))
                          for i,t in ((-1,-1),(1,-1),(1,1),(-1,1))])
        g.piece(rings,lambda k,i,p:blend(RED,FLAME,.54+.43*sin(.58*k+j)),SILK,"forked silk")
        g.tube([r[2] for r in rings],.123,GOLD,SILK,4,"fringe")
    g.disk((x+d*2.61*a,h-3.49*a,z+.701*a),Z,1.19*a,1.19*a,.23,SUN,BRASS,"sun disc",n=9)


def cypress(g,s,side,h,phase):
    # Each planted belvedere sits on a tapered stone corbel outside the rail.
    z = side*8.43
    y = deck(s,False)
    g.octagonal(s,z,[(y-7.71,.97,2.11,SAND),(y-3.31,2.22,2.44,IVORY),
                     (y-2.62,3.01,3.15,GOLD),(y+.33,3.55,3.23,WHITE),
                     (y+1.39,3.66,3.61,TEAL)],LIME,"belvedere")
    g.turned(s,z,[(y+1.27,2.26,GREEN),(y+2.12,2.86,LAKE),
                  (y+2.41,2.95,SUN),(y+3.51,2.44,JADE),(y+3.73,2.13,WOOD)],
             9,ENAMEL,"planter")
    y+=3.74
    g.tube([(s,y-.63,z),(s-.17,y+2.6,z),(s+.377,y+h*.647,z)],
           [.613,.464,.196],BARK,LIME,6,"trunk")
    g.tiers([(s,y+h*t,z+.413*t,3.1*r,2.53*r)
             for t,r in ((.09,.52),(.25,.87),(.48,1.),(.73,.69),(.91,.28),(1.,.031))],
            8,[PINE,LEAF,LEAF,GREEN,SPRING,GREEN],LIME,"cypress",phase,.181)
    for j in range(9):
        a = phase+2.38*j
        u,v = cos(a),sin(a)
        t = .13+.049*j
        p = s+2.04*u
        q = z+1.71*v
        g.tiers([(p-.436*u,y+t*h,q-.41*v,.413,.442),
                 (p+.17*u,y+(t+.123)*h,q+.13*v,1.347,1.27),
                 (p-.087*u,y+(t+.211)*h,q-.11*v,.923,1.044),
                 (p-.705*u,y+(t+.319)*h,q-.813*v,.173,.126)],6,
                [PINE,LEAF,GREEN,SPRING if j%3 else LEAF],LIME,"cypress sprays",a,.15)


def dome(g):
    # Eight round arches surround an open viewing deck at the inflection.
    g.place = lambda p:V((67.-p[2],p[1],-321.-p[0]))
    g.turned(0,0,[(195.2,5.8,INK),(203.6,7.6,GREY),(207.3,11.4,IVORY),
                  (209.37,12.3,TEAL),(211.3,12.8,LAKE),(212.46,13.6,JADE),
                  (215.39,13.7,IVORY),(217.14,14.31,GOLD),(218.21,13.69,WHITE)],
             16,MARBLE,"belvedere terrace")
    for i in range(8):
        a = tau*i/8.+pi/8.
        b = a+pi/4.
        p,q = V((10.*cos(a),0,10.*sin(a))),V((10.*cos(b),0,10.*sin(b)))
        outward = (p+q).normalized()
        x,z = p.x,p.z
        g.turned(x,z,[(218.09,1.67,GREY),(219.79,1.58,IVORY),(220.13,1.28,GOLD),
                      (221.4,.915,BLUSH),(231.87,.656,WHITE),(232.93,1.013,BLUSH),
                      (234.16,1.25,GOLD),(235.37,1.714,TEAL),(235.91,1.323,JADE)],
                 8,MARBLE,"fluted column")
        for side in SIDES:
            g.tube([p+Y*h+outward*(w*side) for h,w in
                    ((220.3,1.48),(224.4,.842),(231.79,.636),(234.,1.32))],
                   .134,AMBER,BRASS,4,"shaft wire")
        rows = []
        line = []
        for j in range(13):
            t = pi*j/12.
            c = p.lerp(q,(1.-cos(t))*.5)
            h = 230.46+4.87*sin(t)
            rows.append([c+Y*(h+v)+outward*u for u,v in
                         ((-.59,0),(.59,0),(.91,.52),(.78,1.58),(-.78,1.58),(-.91,.52))])
            line.append(c+Y*(h+.147)+outward*.698)
        g.piece(rows,lambda j,k,p:(BLUSH,IVORY,WHITE,SAND,GREY,SHALE)[k],MARBLE,"arcade")
        g.tube(line,.209,GOLD,BRASS,5,"arch moulding")
        # Access to the staircase is open at the two ends of the cupola.
        if i not in (3,7):
            for h,w,c in ((218.97,.61,WHITE),(222.,.42,GOLD)):
                g.bar(p+Y*h,q+Y*h,w,w,c,MARBLE,"balcony")
            for j in (1,2,3):
                v = p.lerp(q,j*.25)
                g.turned(v.x,v.z,[(218.71,.47,SHALE),(219.32,.49,WHITE),
                                   (221.03,.284,IVORY),(222.06,.53,WHITE)],
                         5,MARBLE,"balcony post")
        outer = p*1.368
        g.turned(outer.x,outer.z,[(230.13,.27,AMBER),(231.36,.414,COPPER),
                                 (231.81,1.043,JADE),(233.08,1.389,FOAM),
                                 (234.53,.527,LAKE),(237.37,.169,GOLD)],8,LIGHT,"sky lantern")
    # Rippled copper scales and two rings of gilded skylights.
    g.turned(0,0,[(235.,10.41,BLUSH),(235.8,12.18,GOLD),(236.82,13.23,IVORY),
                  (237.29,14.31,LAKE),(238.01,14.74,GOLD)],16,BRASS,"cornice")
    levels = ((238.06,14.46,TEAL),(239.86,13.4,LAKE),(240.18,13.91,JADE),
              (242.33,12.63,SKY),(242.62,13.08,TEAL),(245.39,10.63,LAKE),
              (245.83,10.97,JADE),(248.76,7.86,LAKE),(249.17,8.19,TEAL),
              (252.13,4.41,JADE),(253.83,1.79,LAKE))
    g.turned(0,0,levels,32,ENAMEL,"fluted dome")
    for j in range(16):
        a = j*tau/16.+pi/32.
        path = [(r*cos(a),y,r*sin(a)) for y,r,c in levels]
        g.tube(path,.246,GOLD,BRASS,5,"dome rib")
        x,z = 13.42*cos(a),13.42*sin(a)
        g.leaf((x,237.7,z),(x*.817,244.23,z*.817),1.293,.536,
               FOAM if j%2 else GOLD,BRASS,"antefix")
    g.turned(0,0,[(252.45,4.17,BRONZE),(254.39,3.35,GOLD),(255.09,1.5,COPPER),
                  (257.43,2.1,SUN),(258.17,1.21,GOLD),(263.93,.071,SUN)],
             12,BRASS,"spire")
    g.place = rising
    for j in range(11):
        s = 95.72+j*1.673
        h = 206.85+1.126*j
        g.box(s,h-2.57,0.,1.732,5.14,12.24,IVORY if j%2 else BLUSH,MARBLE,"approach stair")
        g.box(s-.82,h-.131,0.,.082,.257,12.28,GOLD,BRASS,"stair bead")


def chain(g,small):
    path(g,small)
    if small:
        for s,y in ((-56.,-39.5),(0.,-54.91),(56.,-39.5)):
            pier(g,s,y,True)
        bow(g,-56.,0.,27.,True)
        bow(g,0.,56.,27.,True)
        railing(g,-58.8,58.8,16,True)
        for d in SIDES:
            for face in SIDES:
                banner(g,d*46.7,face*4.93,-d,True)
    else:
        for j,((s,p,q),base) in enumerate(zip(LANDINGS,(121.,104.16,115.7,149.3,184.88))):
            pier(g,s,base,False)
            if j:
                bow(g,LANDINGS[j-1][0],s,(32.,38.5,46.4,31.6)[j-1],False)
        railing(g,1.74,103.1,18,False)
        railing(g,126.4,213.5,16,False)
        for point,face,height,phase in ((8.,1,19.,.32),(15.,-1,14.72,.84),
                                        (53.,-1,18.17,1.64),(66.13,1,16.49,.317),
                                        (94.18,-1,12.64,2.1),(133.17,1,14.9,1.23),
                                        (168.,-1,17.42,3.1),(184.,1,12.64,.69),
                                        (197.5,-1,19.78,.13)):
            cypress(g,point,face,height,phase)
        for s,d,k in ((19.,1,.87),(41.,-1,.79),(57.,1,.938),(83.,1,.78),
                      (137.,-1,.81),(157.,1,1.),(176.,-1,.86),(194.,1,.81)):
            banner(g,s,6.52*d,1,False,k)
        dome(g)


def review(path,counts,parts,small):
    import numpy as np
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size==path.stat().st_size
        doc = json.loads(src.read(n))
        n,kind = struct.unpack("<I4s",src.read(8))
        assert kind==b"BIN\0" and n+src.tell()==size
        base = src.tell()
        def array(index):
            slot = doc["accessors"][index]
            view = doc["bufferViews"][slot["bufferView"]]
            width = {"SCALAR":1,"VEC3":3}[slot["type"]]
            dtype = {5125:"<u4",5126:"<f4"}[slot["componentType"]]
            count = width*slot["count"]
            assert "byteStride" not in view and count*4==view["byteLength"]
            src.seek(base+view["byteOffset"])
            return np.fromfile(src,dtype=dtype,count=count).reshape((-1,width))
        draws = []
        lo,hi = np.full(3,np.inf),np.full(3,-np.inf)
        area = np.inf
        for primitive in doc["meshes"][0]["primitives"]:
            xyz = array(primitive["attributes"]["POSITION"])
            ix = array(primitive["indices"]).reshape(-1,3)
            assert np.isfinite(xyz).all() and ix.max()<len(xyz)
            lo,hi = np.minimum(lo,xyz.min(0)),np.maximum(hi,xyz.max(0))
            draws.append(len(ix))
            for j in range(0,len(ix),8192):
                p = xyz[ix[j:j+8192]]
                u,v = p[:,1]-p[:,0],p[:,2]-p[:,0]
                area = min(area,float(np.linalg.norm(np.cross(u,v),axis=1).min())*.5)
    print("CHECK",path.name,sum(draws),lo,hi,area,flush=True)
    assert area>0 and 0<sum(draws)==counts
    if small:
        assert sum(draws)<=13000 and lo[1]>=-55.
        assert lo[2]>=-7.6 and hi[2]<=7.6 and abs(lo[0]+60.)<.001 and abs(hi[0]-60.)<.001
    else:
        assert sum(draws)<=69000 and lo[0]>49. and lo[1]>=103.
        for s,p,v in LANDINGS:
            assert (rising((s,deck(s,False),0.))-V(p)).length<.001
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),
                triangles_by_draw=draws,min=lo.tolist(),max=hi.tolist(),parts=parts,
                min_triangle_area=area,centerline_m=[(-60.,0.,0.),(0.,10.,0.),(60.,0.,0.)]
                if small else [p for s,p,v in LANDINGS])


def export(name,small,materials):
    g = Dawn(name)
    if not small:
        g.place = rising
    chain(g,small)
    count = sum(len(f)-2 for f in g.faces)
    used = sorted({i for i,smooth in g.materials})
    g.materials = [(used.index(i),smooth) for i,smooth in g.materials]
    obj = g.finish([materials[i] for i in used],release_geometry=True)
    g.pigment.clear()
    path = ART/(name+".glb")
    painted_glb(obj,path)
    stats = review(path,count,dict(g.parts),small)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    return stats


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    materials = [
        material("Island limestone",.79),
        material("Hammered gold",.31,.42,(.058,.019,.003)),
        material("Turquoise enamel",.27,.17,(.003,.021,.026)),
        material("Pearl marble",.54,.032,(.023,.013,.008)),
        material("Celestial pearls",.31,.024,(.36,.812,.727)),
        material("Vermilion",.61,0.,(.186,.036,.002))]
    stats = {name:export(name,small,materials) for name,small in (("bridge",False),("link",True))}
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"whale_bridges.blend"))=={"FINISHED"}
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS causeway",stats["bridge"]["triangles"],"link",stats["link"]["triangles"],flush=True)


if __name__=="__main__":
    build()
