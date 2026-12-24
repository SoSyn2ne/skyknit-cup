"""Elfin forest, from the village's climbable elders to the far tree line.

Run with tools/world_tour_blender.ps1 -Model forest_woods. The shapes are
drawn in local game metres, Y up. Only painted vertices are exported.
"""
import json
from math import cos, sin, tau, radians
from pathlib import Path
from random import Random
from struct import unpack_from
import sys

import bpy
from mathutils import Vector
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_scarps import ROOT, Sculpture, paint, tint

ART = ROOT / "godot/art/forest"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/forest_woods"
rng = Random(15730)
jitter = rng.uniform
UP = Vector((0, 1, 0))


def dyes(*hexes):
    def channel(c):
        x = int(c, 16) / 255.
        return x / 12.92 if x <= .04045 else ((x + .055) / 1.055)**2.4
    return [tuple(channel(h[k:k+2]) for k in (0, 2, 4)) for h in hexes]


HEART = dyes('261C2C', '5D3230', '8F5133', 'C98644')
ASH = dyes('382736', '7E6051', 'A68E6E', 'DEC397')
EBONY = dyes('291823', '4F3130', '795039', '9F742E')
JADE = dyes('072C3A', '0B594F', '319043', '80BF34', 'DAE95D')
LIME = dyes('0E4544', '226640', '609C24', 'B2D52A', 'F6F875')
SPRING = dyes('0A4650', '147962', '2EB450', '97D643', 'D9EF71')
SAGE = dyes('12353F', '17595A', '308B6C', '85BAD0', 'BDDE97')
GOLD = dyes('5A2327', 'AC4120', 'E5771B', 'FFC434', 'FFE76B')
COPPER = dyes('432026', '93262D', 'CC4E1E', 'F39824', 'FFD22C')


def radial(angle, radius, height=0.):
    return Vector((cos(angle)*radius, height, -sin(angle)*radius))


def timber(s, trail, steps, wood=HEART, twist=.27, furrows=.13):
    # The longitudinal ridges are part of the silhouette and continue
    # from one cross-section to the next through changes in direction.
    points = [Vector(p[:3]) for p in trail]
    v = Vector((1., 0., 0.))
    angle = jitter(0., tau)
    rings = []
    for i, center in enumerate(points):
        n = (points[min(i+1, len(points)-1)] - points[max(i-1, 0)]).normalized()
        v = v - n * n.dot(v)
        if v.length < .04:
            v = n.cross(UP)
        v.normalize()
        w = n.cross(v)
        row = []
        for k in range(steps):
            a = tau*k/steps
            crack = .55*sin(a*(steps//2-1)+.3*i) + .45*sin(a*3.+angle)
            curve = a + angle + twist*i + .09*sin(a*2.+i)
            p = center + (v*cos(curve)+w*sin(curve))*trail[i][3]*(1.+furrows*crack)
            tone = tint(wood[1], wood[2], .5+.48*crack)
            if crack < -.55:
                tone = tint(wood[1], wood[0], -crack)
            if crack > .47:
                tone = tint(wood[2], wood[3], crack)
            row.append(s.point(*p, paint(tone, jitter(.81, 1.25))))
        if rings:
            s.band(rings[-1], row)
        rings.append(row)
    s.cap(rings[0][::-1], s.point(*points[0], wood[0]))
    s.cap(rings[-1], s.point(*points[-1], wood[2]))


def frond(s, center, radius, height, palette, count=9, layers=3, lean=.13):
    # Offset shoulders and scalloped skirts model shelves of leaves.
    # Their sunlit facets taper toward the tips of the underlying branches.
    at = Vector(center)
    theta = jitter(0., tau)
    light = jitter(.77, 1.18)
    shade = [(.67, -.32, 1), (1., -.045, 2), (.67, .345, 3)]
    if layers == 4:
        shade = [(.57, -.30, 1), (1., -.14, 2), (.92, .19, 3), (.51, .39, 4)]
    noise = [jitter(.76, 1.13) for _ in range(count)]
    rings = []
    for i, (scale, altitude, tone) in enumerate(shade):
        row = []
        for k in range(count):
            a = theta + k*tau/count
            b = a + sin(3.*a+.4*i)*.076 + i*.04
            distortion = sin(3.*a-theta)*.112 + sin(5.*a)*.052
            span = radius*scale*noise[k]*(1.+distortion)
            y = (altitude + distortion*.47 + jitter(-.052, .052))*height
            p = at + radial(b, span, y) + radial(theta, radius*altitude*lean)
            col = tint(palette[tone-1], palette[tone], jitter(.55, 1.))
            row.append(s.point(*p, paint(col, light*jitter(.73, 1.24))))
        if rings:
            s.band(rings[-1], row)
        rings.append(row)
    s.cap(rings[0][::-1], s.point(*(at-UP*height*.47), palette[0]))
    s.cap(rings[-1], s.point(*(at+UP*height*.5), paint(palette[4], light)))


def elder(s):
    # The first 100 m of trunk are left free for the lantern balconies.
    trunk = [(0,-6,0,24), (0,2,0,21), (0,11,1,17), (-2,27,2,14.9),
             (-3,47,1,14), (0,67,-1,13), (3,83,-1,12), (2,96,0,13),
             (0,109,2,11), (0,121,1,8), (-4,135,2,6), (-3,149,3,4),
             (2,158,2,3), (1,173,0,1.7)]
    timber(s, trunk, 24, twist=.18, furrows=.22)
    for k in range(9):
        a = k*tau/9
        high = jitter(18., 37.)
        foot = jitter(27.5, 31.7)
        bend = jitter(-.25, .28)
        timber(s, [(*radial(a+.53, 10, high), 3.5),
                   (*radial(a+.18, 14, high*.56), 5.4),
                   (*radial(a, 19, 6), 5.1),
                   (*radial(a+bend, foot-5., 2.2), 3.1),
                   (*radial(a+bend*.64, foot, -1), 2.2),
                   (*radial(a+bend*.22, foot, -4), .8)], 7, twist=.18)
    # The curled pale ridges split high on the trunk into the outer boughs.
    for k in range(6):
        a = k*tau/6
        flute = []
        for i, (x,y,z,r) in enumerate(trunk[2:10]):
            p = Vector((x,y,z)) + radial(a+i*.163+.11*sin(k+i), r*.95)
            flute.append((*p, (2.65-.14*i)*jitter(.8, 1.22)))
        timber(s, flute, 5, twist=.12, furrows=.14)
    # Radial bearing, origin, shoulder and fork height, final reach, crown height.
    for i, (deg,start,elbow,y,reach,top) in enumerate([
            (15,91,109,118,46,132), (71,101,117,130,42,141),
            (152,95,108,111,48,130), (212,105,121,132,45,151),
            (293,91,103,114,39,127), (336,117,131,138,40,151),
            (115,122,140,145,35,163), (263,118,134,144,36,162)]):
        a = radians(deg)
        start_at = Vector((1.,start,0.))
        bend = -1. if i % 2 else 1.
        joint = radial(a+.18*bend, reach*.56, y)
        center = radial(a,reach,top)
        timber(s, [(*start_at, 7.6), (*radial(a-.1*bend, 14.,elbow-4.), 6.),
                   (*radial(a+.1*bend,20.,elbow), 5.1), (*joint,4.25),
                   (*radial(a-.06*bend,reach-4.,top-9.), 3.3), (*center,1.28)], 8)
        leaf = [JADE, SPRING, JADE, LIME][i%4]
        frond(s, center, 20., 24., leaf, 12, 4)
        for side in (-1, 1):
            p = radial(a+side*.49, reach-6., top-9+side*4.)
            q = radial(a+side*.22, reach*.75, y+3.)
            timber(s, [(*joint, 2.8), (*q, 2.42), (*p-UP*4.,1.49), (*p,.9)], 5)
            frond(s, p, jitter(14.,19.), 18., JADE if side<0 else leaf, 9)
            frond(s, p+radial(a-.26*side, 9., 3.), 11.4, 12., leaf, 7)
    frond(s, (1,171,0), 30., 38., LIME, 15, 4)
    for i in range(6):
        a = tau*i/6
        tip = radial(a, jitter(16.,26.), jitter(162.,175.))
        timber(s, [(0,144,0,3.4), (*radial(a,12.,154.),2.3), (*tip,1.1)],6)
        frond(s, tip, jitter(15.,22.), 24., [LIME,SPRING][i%2], 11,4)


def beech(s):
    timber(s, [(0,-2,0,8), (0,3,0,6), (-2,13,0,4.7), (-3,26,1,4.),
               (1,34,0,4.6), (4,43,0,3.9), (2,50,0,3.), (0,66,2,1.)], 10, ASH)
    for i in range(5):
        a = tau*i/5
        timber(s, [(-1,12,0,2.), (*radial(a+.4,5.,3.),2.7),
                   (*radial(a,11.,-1.),1.)], 5, ASH)
    for i,(deg,base,y,r) in enumerate([(17,17,46,20), (98,25,56,22),
                                      (185,21,49,19), (254,34,54,17), (320,39,62,18)]):
        a = radians(deg)
        p = radial(a,r,y)
        knee = radial(a+.19, r*.71,y-11.)
        timber(s, [(0,base,0,3.3),(*radial(a-.09,7.,base+9.),2.5),(*knee,2.),
                   (*radial(a,r,y-7.),1.48),(*p,.73)], 6, ASH)
        q = radial(a+.54, r*.94,y-5.)
        timber(s, [(*knee,1.6),(*radial(a+.35,r*.91,y-10.),1.25),(*q,.61)], 4, ASH)
        frond(s, p, 14., 19., SPRING, 10,4)
        frond(s, q, 10.5, 12., JADE, 7)
    for a in [1.2,3.32,5.51]:
        frond(s, radial(a,9.,63.), 13., 19., SPRING, 10,4)
    frond(s, (0,68,2), 15., 20., LIME, 11,4)


def ginkgo(s):
    # A high spire with layered golden fans. Old shoots bend down and back
    # up again, while the leaders keep their almost vertical profile.
    timber(s, [(0,-3,0,6.9), (0,2,0,4.8), (0,9,1,4.5), (1,20,2,3.9),
               (1,34,1,3.3), (-1,49,-1,2.6), (-1,58,-1,2.), (1,72,0,.7)], 10, EBONY)
    for i in range(4):
        a = tau*i/4+.48
        timber(s, [(0,14,0,1.7),(*radial(a+.33,5.,3.),2.1),
                   (*radial(a,10.,-2.),1.)], 4, EBONY)
    for i in range(10):
        a, y, reach = i*2.389, 27.+i*4.1, 23.-i*1.39
        p = radial(a,reach,y+6.)
        b = radial(a+.19,reach*.8,y-2.)
        timber(s, [(0,y-13.,0,2.55-i*.127), (*radial(a+.43,reach*.42,y-3.),1.64),
                   (*b,1.13), (*p,.42)], 5, EBONY)
        frond(s, p, 12.-i*.31, 14., GOLD if i%3 else COPPER, 10)
        frond(s, b+UP*1.5, 8.4, 10., COPPER if i<5 else GOLD, 7)
    frond(s, (1,69,0), 9., 18., GOLD, 9,4)


def fan(s, p, angle, size, palette):
    # A long asymmetrical spray. The folded sunlit edge has three distinct
    # lobes, with a shaded shelf underneath, even in silhouette at 600 m.
    rim = [(1.04,.03), (.76,.42), (.42,.85), (-.66,.51),
           (-.85,-.14), (-.40,-.49), (.19,-.84), (.33,-.56), (.99,-.53)]
    along, across = radial(angle,size), radial(angle+tau*.25,size)
    rings = []
    for side in (-1.,1.):
        row = []
        for j,(x,z) in enumerate(rim):
            rise = .11*x + .054*sin(2.41*j+angle) + .18*side
            point = p + (along*x+across*z)*(.84-.16*side) + UP*size*rise
            shade = (.53+.36*cos(j*2.8+angle))
            col = tint(palette[2],palette[4],shade) if side>0 else tint(palette[0],palette[1],shade)
            row.append(s.point(*point,col))
        rings.append(row)
    s.band(*rings)
    s.cap(rings[0][::-1], s.point(*(p-UP*size*.39),palette[0]))
    s.cap(rings[1], s.point(*(p+UP*size*.34),palette[3]))


def grove(s):
    # Broad overlapping tiers follow opposite bends. A small number of
    # irregular, folded fans connect the crowns across neighboring forks.
    for i, (x,z,y,turn) in enumerate([(-22,-13,152,2.2), (20,-10,131,.37), (0,22,178,-1.28)]):
        root = Vector((x,0.,z))
        tip = root + radial(turn+.35, jitter(6.,14.),y-17.+jitter(-3.,2.))
        branch = root + radial(turn+2.98,11.,y*.41)
        timber(s, [(*(root-UP*6),18.), (*(root+radial(turn,4.,21.)),13.), (*branch,10.),
                   (*tip,4.3)], 5, twist=.24)
        high = [SPRING, JADE, LIME][i]
        low = [JADE, SPRING, JADE][i]
        for a in (turn-.75, turn+1.48):
            p = root + radial(a,28.,y*jitter(.61,.79))
            bend = root + radial(a+.33,22.,p.y-24.)
            timber(s, [(*branch,8.7), (*bend,6.), (*p,3.6)], 3, twist=.13)
            frond(s, p, 27., 29., low, 6)
            fan(s, p+radial(a,11.,3.5), a+.43, 26., high)
            fan(s, p+radial(a+.94,6.,-13.), a+1.26, 28., low)
        frond(s, tip, 39., 41., high, 6)
        fan(s, tip+radial(turn-.62,18.,-5.), turn-.83, 35., high)
        fan(s, tip+radial(turn+2.87,20.,-9.), turn+2.38, 35., low)


def canopy(s):
    frond(s, (0,0,0), 28., 23., SPRING, 10,4)
    for i in range(5):
        center = radial(i*tau/5, 22., jitter(-3.,3.))
        frond(s, center, jitter(15.,21.), 16., [LIME,JADE,SPRING,LIME,JADE][i],7)


def fit(mesh, radius, height, center=False):
    coords = np.asarray(mesh.vertices)
    if center:
        coords -= (coords.max(axis=0)+coords.min(axis=0))*.5
    coords[:,2] *= (height*.5 if center else height)/coords[:,2].max()
    coords[:,:2] *= radius / np.linalg.norm(coords[:,:2],axis=1).max()
    mesh.vertices = coords.tolist()


def audit(path, expected, budget, radius, height):
    blob = path.read_bytes()
    magic, version, size, n = unpack_from("<4s3I", blob)
    assert (magic, version, size) == (b"glTF", 2, len(blob))
    gl = json.loads(blob[20:20+n])
    assert len(gl['meshes']) == len(gl['materials']) == len(gl['nodes']) == 1
    assert not gl.get('images')
    assert not set(gl['nodes'][0]).intersection(('matrix','rotation','scale','translation'))
    primitive, = gl['meshes'][0]['primitives']

    def decode(slot):
        acc = gl['accessors'][slot]
        view = gl['bufferViews'][acc['bufferView']]
        offset = n+28+view.get('byteOffset',0)+acc.get('byteOffset',0)
        dtype = {5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[acc['componentType']]
        return np.frombuffer(blob, dtype, offset=offset,
                             count=acc['count']*{'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]).reshape(acc['count'],-1)

    v = decode(primitive['attributes']['POSITION'])
    color = decode(primitive['attributes']['COLOR_0'])
    tri = decode(primitive['indices']).reshape(-1,3)
    assert len(tri)==expected and len(tri)<=budget, (path.stem,len(tri),budget)
    assert np.isfinite(v).all() and np.ptp(color,axis=0).max() > 0.
    a,b,c = (v[tri[:,i]] for i in range(3))
    area = np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    assert area.min() > 1.e-6
    r = np.hypot(v[:,0],v[:,2])
    assert abs(r.max()-radius)<.01 and abs(v[:,1].max()-height)<.01
    return dict(triangles=len(tri), draws=1, bytes=len(blob), radius=float(r.max()),
                bounds=[v.min(axis=0).tolist(),v.max(axis=0).tolist()],
                root_radius=float(r[v[:,1]<7.].max()), min_area=float(area.min()))


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    stats = {}
    for sculpt, limit, r, h in [(elder,6499,64.,190.),(beech,1900,34.,78.),
                                 (ginkgo,1900,32.,78.),(grove,1250,78.,178.),(canopy,320,40.,23.)]:
        name = sculpt.__name__
        mesh = Sculpture(name)
        sculpt(mesh)
        assert len(mesh.faces) <= limit, (name,len(mesh.faces))
        fit(mesh,r,h,sculpt is canopy)
        obj = mesh.finish()
        mat = obj.data.materials[0]
        mat.name = 'Springwood • '+name.title()
        obj.data.color_attributes[0].name = 'Sap'
        for node in mat.node_tree.nodes:
            if node.type == 'VERTEX_COLOR':
                node.layer_name = 'Sap'
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        output = ART / (name+'.glb')
        result = bpy.ops.export_scene.gltf(filepath=str(output), export_format='GLB', use_selection=True,
                                          export_yup=True, export_lights=False, export_cameras=False)
        assert 'FINISHED' in result
        stats[name] = audit(output, len(mesh.faces), limit, r, h*.5 if sculpt is canopy else h)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Springwood.blend'))
    (QA/'mesh.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print('PASS', {name:row['triangles'] for name,row in stats.items()})


if __name__ == '__main__':
    main()
