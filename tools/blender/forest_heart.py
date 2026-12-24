"""The Heartwood Drop, an open-sided living passage with two real portals.

The hull, lining and flared mouths share a continuous surface. The long
sapwood fibres start on the near lip and twist into the amber chamber.
Local game metres, Y up. Place at (-420,0,-485) facing world +Z.
Export via tools/world_tour_blender.ps1 -Model forest_heart.
"""
from pathlib import Path
import json
from math import pi, tau, cos, sin, copysign, sqrt
from random import Random
import re
import struct
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, material, bez, tone, blend

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/forest_heart'
GLB = ROOT / 'godot/art/forest/heartwood.glb'
rng = Random(1001483)
X, Y, Z = (V(t) for t in ((1,0,0),(0,1,0),(0,0,1)))
WOOD, BRASS, HONEY, JADE, PETAL, SAP = range(6)
BARK, FIG, KNURL, WARM, LILAC = '3f2025','622f26','a56030','ffbd52','e76bc3'
MOSS, DARK, TURF, CITRUS = '739025','204946','2f803d','c2df43'
GOLD, COPPER, IVORY, AQUA = 'ffc751','9f552a','fff0b5','97ffd8'

def height(z):
    return 151.-.81*z+.0003*z*z


def wall(z, a, scale=1.):
    # Lobate cross-section changes gently with depth, with a smooth floor
    # transition into the riverbed at the foot of the dive.
    tooth = .031*cos(10*a+.035*z)+.018*cos(5*a-.033*z)+.016*cos(3*a+.058*z)
    r = (1.+tooth)*scale
    w = 78.+4.8*cos(.050*z)-1.4*cos(.099*z+.7)
    h = 96.+4.2*sin(.044*z-1.)
    if sin(a)<0.:
        h = min(h,height(z)+5.)
    return V((w*cos(a)*r, height(z)+h*sin(a)*r, z))


def outer(z, a):
    x = copysign(abs(cos(a))**.37,cos(a))
    v = copysign(abs(sin(a))**.86,sin(a))
    y = 178.+190.*v
    w = 137.*sqrt(1.-(z/165.)**2)
    w *= 1.035-.074*cos(.015*y-2.04)+.024*sin(.053*y+.068*z)
    skin = z*.26+.029*y+2.*sin(.056*z+.009*y)+.45*copysign(1.,x)
    w += 2.2*cos(skin)+2.*cos(2.7*skin)
    return V((x*w, y, z))


def lip(a, far):
    return 121.*far + 3.1*cos(2*a-.5)+2.7*sin(5.*a+.07)


def bark(g):
    # Each cross section is a closed loop. Traverse the tunnel, flare out
    # across the cut edges, then come back along the vertical bark.
    rings = []
    n = 112
    def layer(points, mat):
        indices = []
        for p,rgb in points:
            indices.append(len(g.vertices))
            g.vertices.append((p.x,-p.z,p.y))
            g.pigment.append((*tone(rgb,1.),1.))
        rings.append((indices,mat))

    def bore(t):
        for i in range(n):
            a = i*tau/n
            z = lip(a,-1)*(1.-t)+lip(a,1)*t
            fleck = (.52+.19*sin(.116*z+2*a)+.21*sin(19*a+.053*z)+.07*sin(31*a-.03*z))
            yield wall(z,a),blend('24142a','8e4931',fleck)

    def shoulder(far,t):
        for i in range(n):
            a = i*tau/n
            inner = wall(lip(a,far),a)
            end = outer(116.*far,a)
            p = inner.lerp(end,t)
            p.z += far*(15.+7.*cos(9*a+.17))*sin(pi*t)
            rgb = blend('492022','b16431',.51+.29*cos(28.*a+.65*t)+.19*cos(14.*t))
            yield p,rgb

    def bole(z):
        for i in range(n):
            a = i*tau/n
            p = outer(z,a)
            shade = .47+.23*cos(.38*z+.032*p.y)+.21*sin(.084*z+.014*p.y)+.08*sin(53*a)
            yield p,blend('2c1721','945034',shade)

    for i in range(29):
        layer(bore(i/28),SAP)
    for j in range(1,7):
        layer(shoulder(1,j/7),WOOD)
    for i in range(31):
        layer(bole(116.-i*(232./30.)),WOOD)
    for j in range(6,0,-1):
        layer(shoulder(-1,j/7),WOOD)
    for j,(first,mat) in enumerate(rings):
        second = rings[(j+1)%len(rings)][0]
        for i in range(n):
            k = (i+1)%n
            g.faces.append((first[i],first[k],second[k],second[i]))
            g.materials.append((mat,True))
    g.parts['hollow bark and lining'] += 1


def limbs(g):
    # Roots flare over the banks. A broad gap toward +Z carries the spring.
    for i in range(17):
        angle = i*tau/17. + .09
        if sin(angle)>.3 and abs(cos(angle))<.63:
            continue
        u = X*cos(angle)+Z*sin(angle)
        v = X*sin(angle)-Z*cos(angle)
        start = u*96.+Y*rng.uniform(116,185)
        if sin(angle)<-.8:
            start.y = 115.
        reach = rng.uniform(168.,207.)
        turn = v*rng.uniform(-26.,26.)
        curve = bez(start,u*152.+Y*43.+turn,u*156.+Y*32.-turn,u*reach-Y*7.,12)
        for j,delta in enumerate([0.,15.,-14.]):
            r = rng.uniform(16.,23.) if not j else rng.uniform(7.5,10.)
            path = [p+v*(delta+4.*sin(k*.53)) for k,p in enumerate(curve)]
            g.tube(path,[r*(1.-.94*(k/12.)**3) for k in range(13)],
                   [FIG,KNURL,BARK][j],WOOD,n=9,detail='buttress root')
        for h in (6.,10.):
            arc = [p+Y*h+v*(18.+3.*sin(k*.52)) for k,p in enumerate(curve[4:])]
            g.tube(arc,[4.,5.3,5.7,4.1,3.6,3.8,3.,2.5,.4],MOSS,WOOD,n=6,detail='moss root')

    # Each fluted column divides into two crowns high above the upper lip.
    for side in (-1,1):
        for i,z in enumerate((-104.,-74.,-38.,-9.,27.,51.,79.,108.)):
            point = V((side*(86.+40.*cos(.011*z)),0,z))
            bend = X*side*rng.uniform(18.,36.)
            b = point+Y*210.+Z*rng.uniform(-22.,22.)
            a = point+Y*8.+X*side*12.
            c = point+Y*(329.+rng.uniform(-6.,7.))+Z*rng.uniform(-32.,32.)
            tip = point+bend*1.65+Y*rng.uniform(352.,398.)+Z*rng.uniform(-43.,43.)
            limb = bez(a,b-bend,b+bend*.46,c,15)
            shaft = bez(c,c+bend*.32+Y*21.,tip-bend*.44+Y*4.,tip,9)
            full = limb+shaft[1:]
            r = rng.uniform(19.,25.)
            g.tube(full,[r*(1.21-.985*(j/24.)**2) for j in range(25)],FIG,WOOD,
                   n=12,detail='vaulting limb')
            for k in (-1,0,1):
                strand = []
                for j,p in enumerate(full):
                    theta = k*1.00+.26*cos(.59*j+.11*z)
                    strand.append(p+(X*(side*cos(theta))+Z*sin(theta))*r*(1.09-.98*(j/24.)**2))
                g.tube(strand,[5.8-5.*j/24. for j in range(25)],[KNURL,'87452b','b97236'][k],
                       WOOD,n=6,detail='column flute')
            offshoot = bez(shaft[2],shaft[3]-X*29.*side,tip-X*66.*side,tip-X*86.*side+Y*12.,9)
            g.tube(offshoot,[10.,11.,10.,7.,6.,5.3,5.,4.,3.,1.2],FIG,WOOD,n=8,detail='fork')
            for branch in (offshoot[-1],tip):
                for j in range(4):
                    x,y,w = branch+V((rng.uniform(-19,19),rng.uniform(-2.,11.),rng.uniform(-27.,27.)))
                    y = max(y,375.) if abs(x)<110. else y
                    size = rng.uniform(20.,36.)
                    g.tiers([(x,y-12.,w,size*.6,size*.53),(x,y-5.,w,size,size*.86),
                             (x-4.,y+5.,w,size*.93,size*.92),(x-7.,y+13.,w,size*.52,size*.58)],
                            10,[DARK,TURF,MOSS,CITRUS],WOOD,detail='crown cluster',
                            phase=rng.random(),rough=.24)

def lining(g):
    # Sap veins follow the twisting chamber wall. Their angular speed slows
    # near the arch and climbs into the lower bed of blue lichens.
    for i in range(14):
        angle = i*tau/14.
        path = []
        for j in range(29):
            z = -119.+8.5*j
            a = angle+1.62*(j/28.)+.078*sin(.54*j+angle)
            path.append(wall(z,a,.96))
        g.tube(path,[6.05+1.1*sin(.62*j+angle) for j in range(29)],
               [FIG,'743727','543047'][i%3],SAP,n=10,detail='twisted heart fibre')
        for sign in (-1,1):
            strand = []
            for j,p in enumerate(path):
                v = p-Y*height(p.z)-Z*p.z
                strand.append(p-v*.065+Z.cross(v).normalized()*sign*3.7)
            g.tube(strand,1.18,'ba752c' if sign>0 else '5f9269',BRASS,n=5,detail='gilded fibre')
        if i%2==1:
            wick = [p.lerp(Y*height(p.z)+Z*p.z,.088) for p in path]
            g.tube(wick[:14],.78,WARM,HONEY,n=5,detail='amber vein')
            g.tube(wick[13:],.70,AQUA,JADE,n=5,detail='jade vein')
    # Additional baroque outlines follow the arcs of the two outer lips.
    for far in (-1,1):
        for j,(scale,r,col,mat) in enumerate(((1.04,7.,BARK,WOOD),(.985,3.,KNURL,WOOD),
                                              (.94,1.35,GOLD,BRASS),(.907,.68,IVORY,HONEY if far<0 else JADE))):
            coords = []
            for i in range(91):
                a = tau*i/90.
                p = wall(lip(a,far),a,scale+.018*sin(a*8.))
                p.z += far*(3.2+j*.2)
                coords.append(p)
            g.tube(coords,r,col,mat,n=8,detail='portal lip')
        for i in range(12):
            a = tau*i/12.
            band = []
            for j in range(21):
                b = a+sin(pi*j/10.)*.185
                extra = .178*(1.-cos(pi*j/10.))
                p = wall(lip(b,far),b,.929+extra)
                p.z += far*(5.5+2.5*sin(pi*j/20.))
                band.append(p)
            g.tube(band,[.65+1.21*sin(pi*j/20.) for j in range(21)],GOLD,BRASS,n=6,detail='inlaid iris')
            p = wall(lip(a,far),a,.92)
            p.z += far*6.3
            g.disk(p,Z*far,3.9,4.65,2.11,AQUA if far>0 else IVORY,JADE if far>0 else HONEY,
                   detail='threshold stone',n=8)

    # A pair of crossed, scalloped corollas cupping the central heart.
    for i in range(2):
        pts = []
        for j in range(93):
            a = j*tau/92
            d = 8.+13.*cos(6.*a)*(-1 if i else 1)
            pts.append(wall(d,a,.812+.032*sin(6.*a+i*pi)))
        g.tube(pts,3.55 if i else 4.25,KNURL,SAP,n=9,detail='corolla')
        g.tube([p.lerp(Y*height(p.z)+Z*p.z,.057) for p in pts],1.01,
               WARM if i else AQUA,HONEY if i else JADE,n=5,detail='lit corolla')
    for side in (-1,1):
        for j in range(5):
            a = .76*j-.11
            at = wall(-110.+j*52.,a if side==1 else pi-a,.91)
            # Sidewall tendrils loop between the stamen and wound bark.
            knots = []
            for k in range(34):
                t = k/33.
                u = (a if side==1 else pi-a)+.21*cos(8.*t)*(1.-.85*t)
                knots.append(wall(at.z+15.*sin(8.*t)*(1.-.77*t),u,.825))
            g.tube(knots,[1.38-1.04*k/33. for k in range(34)],GOLD,BRASS,n=6,detail='uncoiling frond')
            g.disk(knots[-1],(Y*height(at.z)+Z*at.z-knots[-1]).normalized(),2.1,2.9,2.,
                   WARM if at.z<0 else AQUA,HONEY if at.z<0 else JADE,detail='sap droplet',n=9)


def shelf(g,c,side,r,blue):
    # A carved trumpet cap with ridged apricot or celadon underside.
    u = X*-side
    stem = bez(c+Y*(-r*.98)-u*(r*.42), c-Y*r*.48-u*r*.16,c-Y*r*.35,c,5)
    g.tube(stem,[.34*r,.27*r,.21*r,.18*r,.22*r,.42*r],IVORY,SAP,n=8,detail='mushroom stem')
    def ring(h,w):
        result = []
        for i in range(21):
            angle = i*tau/21.
            edge = 1.+.066*cos(5.*angle)+.028*cos(8.*angle)
            result.append(c+Y*(r*(h+.049*cos(angle*4.+.48)+.04*sin(angle)))+
                          (X*cos(angle)+Z*sin(angle)*.86)*(w*r*edge))
        return result
    g.piece([ring(-.19,.21),ring(-.08,.66),ring(.22,.97),ring(.27,1.)],
            lambda j, i, p: tone(IVORY if not blue else AQUA,.42+.51*(i%2)),
            HONEY if not blue else JADE,'glowing gill',True)
    g.piece([ring(.255,.991),ring(.375,.908),ring(.39,.695),ring(.26,.37),ring(.17,.14)],
            lambda j,i,p: ([IVORY,'5fefbe','20ada4','155672','2f243f'] if blue else
                           [IVORY,'ffba23','e56523','b2362f','5b2146'])[j],
            SAP,'chanterelle cap',True)
    for i in range(6):
        a = i*pi/3.
        g.disk(c+(X*cos(a)+Z*sin(a)*.86)*r*.74+Y*(.396*r),Y,
               .083*r,.064*r,.04*r,IVORY,HONEY if not blue else JADE,'spore cluster',n=5)


def bloom(g,c,n,r,blue=False):
    # Curled petals wrap a hand-faceted seed. Their ends curve back toward
    # the stem, giving it a bell silhouette from the side of the passage.
    u = Y.cross(n).normalized()
    v = n.cross(u).normalized()
    for i in range(7):
        a = tau*i/7.
        d = u*cos(a)+v*sin(a)
        w = n.cross(d).normalized()
        sections = []
        for j,(h,l,b) in enumerate(((-.18,.08,.088),(.14,.32,.235),(.24,.63,.262),(.24,.8,.163),(.52,1.,.019))):
            p = c+r*(n*h+d*l+w*(.06*j))
            sections.append([p+w*(r*b*cos(k*pi/2.))+n*(r*.061*sin(k*pi/2.)) for k in range(4)])
        g.piece(sections,lambda j,k,p: ['943169',LILAC,'ffa4de','ffecbf','fffbd8'][j],
                PETAL,'flower petal',True)
    g.disk(c+n*(r*.22),n,.31*r,.31*r,.31*r,AQUA if blue else IVORY,JADE if blue else HONEY,
           detail='heart of flower',n=9)


def gardens(g):
    for side in (-1,1):
        for i,(z,y,size) in enumerate([(-104.,-32.,12.),(-57.,-41.,13.),(-23.,21.,8.),
                                        (32.,-19.,14.),(73.,-26.,10.),(104.,9.,9.)]):
            z += rng.uniform(-6.,6.)
            y += rng.uniform(-7.,7.)
            center = wall(z,0. if side>0 else pi,.835)+Y*y
            # Embed the stalk at the wall before it sprouts tilted shelves.
            g.tube([center+X*side*17.-Y*28.,center+X*side*4.-Y*15.,center+Y*5.,center+Y*18.],
                   [8.,9.,6.,3.],DARK,SAP,n=8,detail='nurse root')
            for j in range(3):
                p = center + V((side*1.5*j,-9.*j,(-1 if i%2 else 1)*8.7*j))
                shelf(g,p,side,size*(1.-.268*j),z>0)
            bloom(g,center+Y*(size+4.),V((-side,.2,-.47)).normalized(),size*.74,z>0)
        for i in range(7):
            z = -94.+i*29.+rng.uniform(-7.,7.)
            a = (1.01 if side>0 else pi-1.01)+rng.uniform(-.25,.25)
            p = wall(z,a,.948)
            h = rng.uniform(9.,19.)
            cord = bez(p,p+X*side*4.-Y*h*.4,p-Y*h*.51+Z*4.,p-Y*h,8)
            g.tube(cord,[1.57,.97,.83,.68,.71,.86,1.1,1.2,1.7],GOLD,BRASS,n=6,detail='tapering stamen')
            bloom(g,cord[-1],V((-side,-1.,-.95)).normalized(),rng.uniform(5.2,9.7),z>0)
            for j in range(3):
                f = cord[-1]+X*(side*(j-1)*2.)-Y*(1.1+1.82*j)
                g.tiers([(f.x,f.y,f.z,.3,.3),(f.x,f.y-2.,f.z,1.11,1.11),(f.x,f.y-4.3,f.z,.16,.16)],
                        6,IVORY if z<0 else AQUA,HONEY if z<0 else JADE,'luminous seed')
    # The heart hangs above the center of the descending flight line.
    for i in range(10):
        a = i*tau/10.
        u = X*cos(a)+Z*sin(a)
        q = Y*238.+Z*3.
        g.tube(bez(q+Y*15.+u*5.,q+u*16.,q-Y*17.+u*13.,q-Y*22.,12),
               [1.2+1.36*sin(j*pi/12.) for j in range(13)],GOLD,BRASS,n=6,detail='lotus cage')
    g.tiers([(0,216.,3.,.4,.4),(0,227.,3.,7.,7.),(0,235.,3.,9.,9.),
             (0,246.,3.,5.3,5.3),(0,249.,3.,1.,1.)],12,['ff3666',WARM,IVORY,GOLD,WARM],
            HONEY,'amber heart')

def audit(path,g):
    # Work from the actual GLB buffers after game-axis conversion and indexing.
    raw = path.read_bytes()
    magic,version,total,n,kind = struct.unpack_from('<4sIII4s',raw)
    assert magic==b'glTF' and version==2 and total==len(raw) and kind==b'JSON'
    meta = json.loads(raw[20:20+n])
    assert len(meta['meshes'])==len(meta['nodes'])==1
    assert not set(meta['nodes'][0]) & {'rotation','scale','translation','matrix'}
    def read(slot):
        a = meta['accessors'][slot]
        b = meta['bufferViews'][a['bufferView']]
        kind = {5126:'f',5125:'I',5123:'H',5121:'B'}[a['componentType']]
        s = struct.Struct('<'+str({'SCALAR':1,'VEC3':3,'VEC4':4}[a['type']])+kind)
        start = 28+n+b.get('byteOffset',0)+a.get('byteOffset',0)
        return [s.unpack_from(raw,start+i*b.get('byteStride',s.size)) for i in range(a['count'])]
    vertices,triangles,draws = [],[],[]
    smallest_area = 1.e9
    for prim in meta['meshes'][0]['primitives']:
        assert prim.get('mode',4)==4
        attrs = prim['attributes']
        v = list(map(V,read(attrs['POSITION'])))
        assert len(v)==len(read(attrs['COLOR_0']))
        assert all(abs(V(n).length-1.) < .001 for n in read(attrs['NORMAL']))
        ids = [r[0] for r in read(prim['indices'])]
        assert not len(ids)%3 and min(ids)>=0 and max(ids)<len(v)
        offset = len(vertices)
        vertices.extend(v)
        draws.append(len(ids)//3)
        for i in range(0,len(ids),3):
            indices = ids[i:i+3]
            triangles.append(tuple(offset+j for j in indices))
            a,b,c = (v[j] for j in indices)
            smallest_area=min(smallest_area,.5*(b-a).cross(c-a).length)
    bvh = BVHTree.FromPolygons(vertices,triangles,all_triangles=True)
    # Match route.gd's cubic tangent lengths. Consecutive samples are under
    # 0.6m apart. Distance to the nearest face has Lipschitz constant 1.
    path_text = (ROOT/'godot/regions/forest/path.gd').read_text(encoding='utf-8')
    anchors = [V(tuple(map(float,txt.split(','))))-V((-420.,0.,-485.))
               for txt in re.findall(r'Vector3\(([^)]*)\)',path_text)]
    best = 1.e10
    maxstep = 0.
    per_segment = []
    def tangent(i):
        return ((anchors[i]-anchors[i-1]).normalized()+
                (anchors[(i+1)%len(anchors)]-anchors[i]).normalized()).normalized()

    for i in range(14,23):
        p,q = anchors[i:i+2]
        d = (p-q).length*.34
        b,c = p+d*tangent(i),q-d*tangent(i+1)
        # Bound the derivative of the cubic by its largest control edge.
        step = 3.*max((u-v).length for u,v in ((p,b),(b,c),(c,q)))/480.
        maxstep = max(maxstep,step)
        local_min = 1.e9
        for x in bez(p,b,c,q,480):
            near,normal,face,distance = bvh.find_nearest(x)
            if distance < best:
                best,at,point = distance,x,near
            local_min = min(local_min,distance)
        per_segment.append([i,round(local_min,4)])
    report = dict(triangles=len(triangles),primitives=len(draws),triangles_per_draw=draws,
                  min_area=round(smallest_area,9),bytes=total,parts=dict(g.parts),
                  bounds=[[round(min(axis),3),round(max(axis),3)] for axis in zip(*vertices)],
                  route_segments=per_segment,nearest_sample_local=list(at),nearest_point_local=list(point),
                  nearest_sample_distance=round(best,5),max_arc_gap=round(maxstep,6),
                  continuous_clearance_lower_bound=round(best-.5*maxstep,4))
    print('Audit',report['bounds'],draws,len(triangles),'minimum area',smallest_area,
          'clearance',best,'at',at,'nearest',point,flush=True)
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    assert smallest_area>1.e-8
    assert len(draws)<=6 and len(triangles)<180000
    assert best-.5*maxstep>=39.
    return report


def main():
    QA.mkdir(parents=True,exist_ok=True)
    GLB.parent.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    mats = [material('Betula • outer wood and crown',.87),
            material('Betula • warm gilded veins',.38,.22,(.128,.043,.006)),
            material('Betula • amber lantern',.24,.08,(1.,.366,.031)),
            material('Betula • luminous sap',.27,.03,(.025,.95,.66)),
            material('Betula • foxglove',.73,0.,(.32,.037,.158)),
            material('Betula • sapwood',.89,0.,(.054,.012,.014))]
    g = Carving('heartwood')
    bark(g)
    limbs(g)
    lining(g)
    gardens(g)
    g.finish(mats)
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'heartwood.blend'))
    candidate = QA/'heartwood.glb'
    result = bpy.ops.export_scene.gltf(filepath=str(candidate),export_format='GLB',
                                       export_yup=True,export_cameras=False,export_lights=False)
    assert 'FINISHED' in result
    report = audit(candidate,g)
    GLB.write_bytes(candidate.read_bytes())
    assert GLB.read_bytes()==candidate.read_bytes()
    print('PASS Heartwood',report['triangles'],'triangles,',report['primitives'],'draws,',
          report['continuous_clearance_lower_bound'],'m clearance')


if __name__=='__main__':
    main()
