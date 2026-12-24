"""The three living vaults of the elfin spring. Hidden Blender export only.

Model in game metres, +Y up, looking along -Z. Each growth line is a
hand-drawn section through the root, ending in its radius. The tributaries
share wood geometry helpers with the Nordic stone-cutters.
"""
import json
from math import pi, tau, sin, cos
from pathlib import Path
from random import Random
from struct import unpack_from
import sys

import bpy
import numpy as np
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, X, Y, Z, material, tone, blend

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / 'godot/art/forest'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/forest_roots'
RAND = Random(486305)
u = RAND.uniform
WOOD, GREEN, LIGHT = 0, 1, 2
BARK, CUT, LICHEN = '412334', 'b46740', '8f762d'
IVY, SAGE, APPLE, LIME = '154736', '347539', '8eb533', 'd4ec54'
GOLD, PETAL = 'ffab30', 'ff72a8'
SEED = 'ffee8e'
SITES = (215,334,453)


def smooth_path(keys, steps):
    """Cardinal spline through the asymmetric cambium lines."""
    nodes = [V(p) for p in keys]
    path = []
    for j in range(len(nodes)-1):
        a, b = nodes[j], nodes[j+1]
        va = (b-nodes[max(0,j-1)])*.5
        vb = (nodes[min(j+2,len(nodes)-1)]-a)*.5
        for k in range(steps):
            t = k/steps
            f = t*t*(3.-2.*t)
            path.append(a*(1.-f)+b*f+va*t*(1.-t)**2-vb*t*t*(1.-t))
    path.append(nodes[-1])
    return [(V(p[:3]), p.w) for p in path]


def frames(path):
    normal = Z if abs((path[1][0]-path[0][0]).normalized().z)<.9 else X
    for k, (point, radius) in enumerate(path):
        tangent = (path[min(k+1,len(path)-1)][0]-path[max(k-1,0)][0]).normalized()
        normal = (normal-tangent*normal.dot(tangent)).normalized()
        yield point, radius, normal, tangent.cross(normal)


def wood(g, keys, size, steps, turns, part='bark', lianas=()):
    # The incised valleys turn with the tangent instead of simply stretching
    # a vertical bark texture across the bend.
    spine = list(frames(smooth_path(keys,steps)))
    rings, pigment = [], []
    phase = u(0.,tau)
    for j,(p,r,n,b) in enumerate(spine):
        row, dyes = [], []
        t = j/(len(spine)-1)
        swivel = turns*t+.14*sin(6*t+phase)+.05*cos(14*t)
        for k in range(size):
            f = k*tau/size
            a = f+swivel
            rib = .66*sin(f*(size//4)+.44*sin(11*t+phase))+.34*cos(3*f+phase-2*t)
            reach = 1.+.128*rib+.076*sin(2*f+.74*phase)+.033*cos(f*9.-5.*t)
            direction = n*cos(a)+b*sin(a)
            pos = p+r*reach*direction
            row.append(pos)
            vein = max(.04,min(1.,.44+.45*rib+.115*sin(5*f+7*t+phase)))
            dye = blend(BARK,CUT,vein)
            moss = min(.95,max(0.,(direction.y-.48)*1.88+.21*cos(f*4.+t*7)))
            dye = blend(dye,blend(IVY,APPLE,min(1.,vein+.13)),moss)
            dyes.append(tone(dye,.71+direction.y*.31+.22*min(1.,max(0.,(pos.y-5.)*.045))))
        rings.append(row)
        pigment.append(dyes)
    g.piece(rings,lambda j,i,p: pigment[j][i],WOOD,part,True)
    for side, pitch, width, colour in lianas:
        line, thickness = [], []
        for j,(p,r,n,b) in enumerate(spine):
            t = j/(len(spine)-1)
            a = side+pitch*t+.17*sin(t*8.+phase)
            line.append(p+r*.953*(n*cos(a)+b*sin(a)))
            thickness.append(width*r*(.06+max(0.,sin(t*pi))**.56))
        g.tube(line,thickness,colour,WOOD,7,'braided cambium')
    return spine


def lobe(g, p, rx, ry, rz, low, high, detail='leaf canopy', sides=8):
    m = u(-.18,.18)
    bands = [(-.92,.29),(-.34,.98),(.2,1.),(.72,.68),(.96,.2)]
    rows = [(p.x+m*rx*t,p.y+t*ry,p.z+.13*rz*t,rx*s,rz*s) for t,s in bands]
    g.tiers(rows,sides,[low,blend(low,high,.22),blend(low,high,.56),high,tone(high,1.09)],
            GREEN,detail,phase=u(0.,pi),rough=.17)


def leaf(g, origin, vector, side, radius, curl, base, tip, detail='sprays'):
    # Creased blades with a shadowed reverse and an arched central rib.
    mid = origin+vector*.41+curl
    axis = side.normalized()*radius
    normal = vector.normalized().cross(side).normalized()
    # Triangular cross-sections keep the raised midvein intact at distance.
    rings = [[p+axis*w,p+normal*(w*radius*.39),p-axis*w]
             for p,w in zip((origin,mid,origin+vector),(.074,1.,.046))]
    def color(k,i,point):
        return tone(blend(base,tip,(.0,.48,1.)[k]),(1.,1.22,.85)[i])
    g.piece(rings,color,GREEN,detail)


def fern(g, pos, size):
    """Repeated pinnae follow a bent rachis, with a distinct terminal blade."""
    phase = u(0.,pi)
    for j in range(5):
        a = phase+tau*j/5.
        direction = X*cos(a)+Z*sin(a)
        side = Y.cross(direction)
        reach = u(.68,1.08)*size
        lift = u(.18,.7)
        stem = [pos+reach*(direction*t+Y*(1.67*t*(1.-t)+lift*t)) for t in (0.,.2,.4,.6,.8,1.)]
        g.tube(stem,[reach*w for w in (.022,.025,.021,.017,.01,.005)],SAGE,GREEN,4,'fern stem')
        for k in (1,2,3,4):
            edge = reach*(.215-.032*k)
            lo, hi = blend(IVY,SAGE,k*.22), blend(APPLE,LIME,k*.19)
            for m in (-1,1):
                leaf(g,stem[k],direction*edge*1.08+side*(m*edge*1.6)+Y*(.042*reach),
                     direction-side*m*.6,.47*edge,Y*(edge*.3),lo,hi,'fern leaflet')
        leaf(g,stem[4],stem[5]-stem[4]+direction*.14*reach,side,.052*reach,Y*(reach*.07),
             SAGE,LIME,'fern leaflet')


def tuft(g, loc, length, shade=APPLE):
    phase = u(0.,pi)
    for i in range(6):
        a = phase+tau*i/6.
        d = X*cos(a)+Z*sin(a)
        scale = length*u(.6,1.14)
        leaf(g,loc,(d*u(.45,.93)+Y*u(.28,1.15))*scale,Y.cross(d),scale*.18,
             Y*(scale*.36),IVY,shade)


def bloom(g, p, direction, radius, hue):
    v = direction.normalized()
    side = v.cross(X if abs(v.x)<.82 else Z).normalized()
    phase = u(-.4,.4)
    for k in range(5):
        a = k*tau/5.+phase
        vec = side*cos(a)+v.cross(side)*sin(a)
        leaf(g,p,(vec+v*.28)*radius,v.cross(vec),.46*radius,-v*.15*radius,
             hue,blend(hue,'fffad9',.81),'wood lily')
    g.tube([p-v*radius*.07,p+v*radius*.32],[radius*.29,radius*.21],SEED,LIGHT,6,'pollen')


def streamer(g,p,length,side):
    # Cascading vines alternate heart-shaped leaves, pale trumpets and berry drops.
    a = u(0.,pi)
    points = []
    for j in range(10):
        t = j/9.
        point = p-Y*length*t+X*(sin(t*4.+a)*.071*length)+Z*(1.3*sin(t*pi*.75)+.4*t)
        points.append(point)
        if j==0: continue
        twig = X*(-1 if j%2 else 1)
        width = (.52+.48*(1.-t))*min(2.6,length*.24)
        leaf(g,point,(twig-Y*u(.19,1.1)+Z*u(.24,.73))*width,
             Y+twig*.29,width*.49,Z*width*.28,SAGE,APPLE if j%3 else LIME,'ivy')
        if j==7 and side:
            bloom(g,point+Z*.31,Z-Y*.35,width*.98,PETAL)
    g.tube(points,[.13-.078*j/9. for j in range(10)],'617628',GREEN,5,'tendril')
    if side:
        q = points[-1]
        g.tiers([(q.x,q.y+.21,q.z,.16,.16),(q.x,q.y-.69,q.z,.39,.39),
                 (q.x,q.y-1.18,q.z,.065,.065)],6,[SEED,GOLD,PETAL],LIGHT,'berry')


def bracket(g,p,normal,span):
    # Offset bands leave a visible amber rolled lip and pale radial gills.
    rings = []
    for h,wide,s in [(-.54,.11,.03),(-.22,.45,.28),(.01,1.,.41),
                     (.12,1.04,.41),(.24,.93,.34),(.35,.32,.21)]:
        row = []
        for i in range(14):
            a = i*tau/14.
            scallop = 1.+.07*cos(5*a+span)
            radial = normal*(s+wide*.76*cos(a)*scallop)+Y.cross(normal)*wide*sin(a)*scallop
            row.append(p+span*(radial+Y*(h+.058*cos(a*3+.7))))
        rings.append(row)
    def stripe(j,i,loc):
        return ('9d5040','ea8e39','ffef91','ffb741','f5681b','ab3720')[j]
    g.piece(rings,stripe,GREEN,'chanterelle')


def sky_branches(g, line, side, high):
    tip = line[-1][0]
    for i,(slot,vec,spread) in enumerate([(9,(22,33,19),18.),(14,(27,30,-24),17.),
                                         (20,(-9,25,18),16.),(23,(30,21,4),20.)]):
        start = line[slot][0]
        end = start+V((-vec[0]*side,vec[1],vec[2]))
        mid = start.lerp(end,.52)+V((-side*7.,-5.,-3.))
        wood(g,[(*start,6.75),(*mid,4.8),(*end,2.4)],12,5,.48,'high branch')
        fork = mid.lerp(end,.26)+V((-side*14.,14.,5.))
        wood(g,[(*mid,3.5),(*fork,1.9)],9,5,-.41,'twig')
        for p in (end,fork):
            for j in range(5):
                a = j*tau/5.+i
                pos = p+V((cos(a)*10.,u(-4.,5.),sin(a)*9.))
                r = u(.48,.84)*spread
                lobe(g,pos,r,r*u(.48,.79),r*.85,IVY,blend(SAGE,high,u(.21,.96)))
    for j in range(10):
        a = j*tau/10.
        r = u(8.,15.)
        p = tip+V((cos(a)*14.,u(-4.,9.),sin(a)*15.))
        lobe(g,p,r,r*.84,r,IVY,blend(APPLE,high,u(.16,.83)),sides=9)


def trunk(g, side, keys, crown):
    line = wood(g,keys,32,4,1.09,'heartwood',
                [(0.,1.62,.2,CUT),(1.27,2.,.25,'6f3c2f'),(2.7,1.36,.15,LICHEN),
                 (4.04,1.93,.22,'85452e'),(5.07,1.5,.14,'4c3223')])
    sky_branches(g,line,side,crown)
    foot = line[1][0]
    for q in [(-23,31), (12,34),(-14,-35),(22,-29),(-33,-22)]:
        dx = q[0]*side
        dz = q[1]
        # the spreading toes of the tree anchor into the bank
        wood(g,[(foot.x,48.,foot.z,8.7),(foot.x+dx*.47,23.,foot.z+dz*.43,9.4),
                (foot.x+dx*.74,9.,foot.z+dz*.83,6.3),(foot.x+dx,-7.,foot.z+dz,3.3)],
             12,4,-.5,'buttress')


# Cambium lines. The first arch has a knotted eastern root, the second
# bifurcates from the opposite bank, and the last grows around a skylight.
def first(g):
    trunk(g,-1,[(-77,-9,0,26),(-79,26,-2,18),(-69,55,-3,16),(-73,83,-7,14),
                (-79,121,-4,13),(-71,147,1,9),(-67,185,-2,4)],LIME)
    line = wood(g,[(-75,32,-7,19),(-62,48,-5,18),(-45,56,3,15),(-29,61,4,10),
                   (-7,65,1,9),(13,65,-4,10),(37,59,-6,11),(51,45,-4,12),
                   (54,27,1,12),(49,11,4,11),(57,-8,8,8)],
                32,4,1.7,'swan arch',[(.1,.51,.21,'793c2e'),(.73,-1.3,.23,CUT),
                                        (2.54,1.5,.16,BARK),(5.78,-1.6,.19,'392132')])
    wood(g,[(-69,79,-1,10),(-56,66,4,11),(-37,63,11,8),(-12,64,10,5.3),
            (4,71,2,4.),(25,65,-9,3.3)],16,5,.7,'fold')
    wood(g,[(33,61,-5,5.5),(54,49,-11,8),(64,35,-17,8.7),(76,22,-10,8.1),
            (73,7,5,6.),(61,-4,23,3.)],16,4,-.8,'east spur')
    wood(g,[(55,28,3,6.),(56,17,13,6.4),(49,11,19,4.),(40,-4,32,2.2)],12,4,.71,'claw')
    return line


def second(g):
    trunk(g,1,[(79,-11,-4,21),(83,34,-5,17),(76,69,-1,15),(72,88,0,12.),
               (73,111,3,10.),(82,138,6,9.),(73,158,0,4)],'97df50')
    line = wood(g,[(78,37,-2,16),(58,48,-8,13.),(39,62,-7,9.7),
                   (23,70,-4,9.6),(-1,65,2,10.),(-27,60,11,9.),(-47,52,12,11.),
                   (-52,35,7,12.),(-71,20,0,15.),(-69,-7,-2,18)],
                32,4,-1.4,'fork arch',[(.3,-1.1,.27,'81422d'),(1.76,-.42,.19,'bf7442'),
                                       (2.3,1.1,.2,'683630'),(4.,-1.,.19,BARK)])
    wood(g,[(77,69,2,10),(56,72,8,11.),(38,67,16,8.),(19,65,12,6.),
            (-3,58,-4,5.3),(-32,62,-16,8.),(-53,55,-10,10.),(-61,33,-5,11)],
         20,5,1.43,'woven crossing',[(1.,-1.2,.22,CUT),(.13,.9,.16,BARK)])
    wood(g,[(-56,46,-5,9),(-58,27,-1,10.),(-49,11,-9,8),(-48,-4,-23,5)],12,5,.35,'west fork')
    wood(g,[(-53,32,6,6.),(-55,21,18,7.),(-68,16,26,4.),(-88,-4,18,3)],13,5,-.42,'serpent')
    return line


def third(g):
    trunk(g,-1,[(-80,-6,0,22),(-79,25,-3,21),(-77,59,-2,17),(-67,89,-1,17),
                (-71,121,1,11),(-68,147,-7,10.),(-70,175,-2,5)],'ecce43')
    line = wood(g, [(-71,24,-7,14),(-55,41,0,14),(-40,58,6,10.),
                    (-20,64,2,9.8),(4,61,-4,8.),(27,60,-3,8.8),
                    (45,57,3,10.),(58,41,4,14),(55,17,0,14.),(69,-7,-1,16.)],
                32,4,1.24,'lantern arch',[(.1,.3,.2,'8c4d2a'),(.81,-1.1,.27,CUT),
                                           (3.,.81,.21,'754634'),(5.,-1.81,.18,BARK)])
    wood(g,[(-69,82,0,11.),(-53,63,1,11.),(-29,64,-6,9.),(-9,79,-9,7.),(12,89,-12,7.),
            (31,86,-8,5.),(53,67,-3,7.),(57,46,8,11.),(66,27,16,7.),(84,-7,27,5.)],
         18,5,1.75,'skylight',[(.26,.5,.22,'92352d'),(1.,-1.24,.21,CUT)])
    wood(g,[(54,49,7,7.),(62,29,0,8.1),(75,24,-10,9.),(81,12,-17,9.),
            (92,-6,-23,6.)],14,5,-1.09,'low elbow')
    wood(g,[(54,18,0,9.),(52,9,10,9.),(41,5,14,4.),(39,-4,26,2.8)],14,4,-.8,'claw')
    return line


def gardens(g, index, line):
    # The broad moss caps retain their own rounded silhouette at the waterline.
    for i,(p,r,n,b) in enumerate(line[1:-1],1):
        if p.y<10: continue
        # Highest point perpendicular to the current branch.
        up = (n*n.y+b*b.y).normalized()
        if up.y<.31: continue
        top = p+up*r*.95
        shade = blend(APPLE,LIME,u(.06,.73))
        lobe(g,top,r*.78,r*.29,r*.71,SAGE,shade,'moss cushions')
        where = p+r*(.73*up+.64*n)
        lobe(g,where,r*.47,r*.29,r*.42,IVY,APPLE,'moss fringe',7)
        if i%4==1:
            fern(g,top+Y*(r*.19),u(5.4,9.))
        else:
            tuft(g,top+Y*(r*.19),u(2.8,5.8),shade)
        if i%3!=1:
            p0 = p+n*(r*.88)+up*(r*.56)
            length = min(p0.y-48.8, u(9.,21.)) if abs(p0.x)<40. else u(9.,24.)
            if length>6.:
                streamer(g,p0,length,i%3==0)
        if (i+index)%4==0:
            for j in range(3):
                loc = where+Z*r*.28+Y*.64+X*((j-1)*1.36)
                bloom(g,loc,V(((j-1)*.22,.77,1.)),1.32 if j==1 else .93,
                      'edd29d' if index==0 else PETAL)

    # Fan fungi on the wet face of the buttresses, directed toward the race line.
    profiles = [
        [(-55,12,-3),(-61,29,4),(52,15,5),(52,31,1)],
        [(-49,12,-1),(-53,34,9),(61,15,2),(69,39,-2)],
        [(-56,14,0),(-59,41,2),(54,13,7),(56,37,5)],
    ]
    for x,y,z in profiles[index]:
        sign = 1. if x>0 else -1.
        towards = V((-sign*.92,0,.41)).normalized()
        for n in range(4):
            radius = (3.8,5.1,2.75,3.4)[n]
            p = V((x,y+n*2.87,z))+towards*(7.+u(-1.,.4))+Z*(4.*sin(n*2.15))
            bracket(g,p,towards,radius)
        p = V((x,y,z))+towards*8.+Z*3.
        tuft(g,p,4.27)
        for n in range(2):
            bloom(g,p+V((-sign*(2.+n),2.6+n,1.)),towards+Y*.81,1.43,PETAL)
    for side in (-1,1):
        for x,z,r in [(45.,28.,5.4),(53.,-22.,7.3),(66.,21.,6.3),(50.,12.,6.1)]:
            p = V((side*(x+u(-2.,2.)),5.,z+u(-3.,3.)))
            lobe(g,p,r,r*.65,r*.88,IVY,SAGE,'rock moss')
            tuft(g,p+Y*(r*.34),u(5.1,8.3))
            fern(g,p+Y*(r*.45),r*1.11)


def audit(path, details):
    blob = path.read_bytes()
    magic, version, size, n, kind = unpack_from('<4sIII4s',blob)
    assert magic==b'glTF' and version==2 and size==len(blob) and kind==b'JSON'
    doc = json.loads(blob[20:20+n])
    assert 'images' not in doc and len(doc['nodes'])==1
    assert all(k not in doc['nodes'][0] for k in ('scale','rotation','matrix','translation'))

    def stream(slot):
        a = doc['accessors'][slot]
        view = doc['bufferViews'][a['bufferView']]
        code = {5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
        unit = np.dtype(code).itemsize
        dim = dict(SCALAR=1,VEC3=3,VEC4=4)[a['type']]
        start = 28+n+view.get('byteOffset',0)+a.get('byteOffset',0)
        stride = view.get('byteStride',dim*unit)
        return np.ndarray((a['count'],dim),dtype=code,buffer=blob,
                          offset=start,strides=(stride,unit))

    tri = []
    for group in doc['meshes'][0]['primitives']:
        attr = group['attributes']
        xyz = stream(attr['POSITION'])
        rgb = stream(attr['COLOR_0'])
        normal = stream(attr['NORMAL'])
        assert len(xyz)==len(rgb)==len(normal)
        assert np.isfinite(xyz).all() and np.isfinite(rgb).all()
        assert np.abs(np.linalg.norm(normal,axis=1)-1.).max()<.001
        triangles = xyz[stream(group['indices']).reshape(-1,3)]
        tri.append(triangles)
    all_faces = np.concatenate(tri)
    area = np.linalg.norm(np.cross(all_faces[:,1]-all_faces[:,0],all_faces[:,2]-all_faces[:,0]),axis=1)*.5
    lo, hi = all_faces.min(axis=1), all_faces.max(axis=1)
    # Conservative lower bound over each complete triangle's bounding box.
    # A crossing face cannot be missed, unlike a vertex-only test.
    checks = []
    for s in SITES:
        local = (lo[:,2]<=-s+56.) & (hi[:,2]>=-s-56.)
        def height(radius):
            return round(float(lo[local & (lo[:,0]<=radius) & (hi[:,0]>=-radius),1].min()),3)
        def sides(y):
            below = local & (lo[:,1]<=y)
            return [round(float(-hi[below & (hi[:,0]<0),0].max()),2),
                    round(float(lo[below & (lo[:,0]>0),0].min()),2)]
        near = local & (lo[:,0]<=35.) & (hi[:,0]>=-35.) & (lo[:,1]<90.)
        checks.append(dict(station=s,center=height(0),inner27=height(27),outer35=height(35),
                           clear_at_25=sides(25),clear_at_42=sides(42),
                           overhead_z=[round(float(lo[near,2].min()),1),round(float(hi[near,2].max()),1)]))
    results = dict(triangles=len(all_faces),draws=len(tri),by_draw=list(map(len,tri)),
                   dimensions=[lo.min(axis=0).tolist(),hi.max(axis=0).tolist()],
                   smallest_area=float(area.min()),arches=checks,parts=details,bytes=len(blob))
    (QA/'glb-audit.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
    print('PROOF',results['triangles'],results['dimensions'],results['smallest_area'])
    print('CLEAR',checks)
    assert 0.<area.min() and len(all_faces)<165000 and len(tri)<=5
    assert all(a['inner27']>42. and 48.<=a['center']<=60. and a['outer35']>46. for a in checks)
    assert lo[:,2].min()>-507. and hi[:,2].max()<-166.
    assert lo[:,0].min()>-115. and hi[:,0].max()<115.
    print('PASS three living vaults',len(all_faces),len(tri),'draws')


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    QA.mkdir(exist_ok=True,parents=True)
    DEST.mkdir(exist_ok=True,parents=True)
    g = Carving('The three living vaults')
    for index,make in enumerate((first,second,third)):
        def bank(point):
            # Set the wet cambium back from the carved stream. The taper
            # vanishes at both the keystone and the main standing tree.
            x,y,z = point
            dx = max(0.,min(1.,(abs(x)-12.)/16.,(80.-abs(x))/43.))
            return V((x+(7.5 if x>0 else -7.5)*dx,y,z-SITES[index]))
        g.place = bank
        spine = make(g)
        gardens(g,index,spine)
    obj = g.finish([material('Old heartwood',.9),material('Wet moss and wildflowers',.76),
                    material('Garden pollen',.56,glow=(.69,.36,.074))])
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'forest_roots.blend'))
    path = DEST/'roots.glb'
    result = bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',export_yup=True,
                                        export_cameras=False,export_lights=False)
    assert 'FINISHED' in result
    audit(path,dict(g.parts))


if __name__=='__main__':
    main()
