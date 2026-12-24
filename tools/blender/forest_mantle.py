"""Moss and epiphytes for the three elven arches. Run after forest_roots.

The substrate is the exported Old heartwood, in game coordinates. Front
patches on the vault and patches on the inner jambs are cast onto that
surface independently. Their centres are embedded slightly in the wood.
"""
from math import cos, pi, sin, tau
from pathlib import Path
from random import Random
from struct import unpack_from
import json
import sys

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, X, Y, Z, ROOT, blend, material, tone

ART = ROOT / "godot/art/forest"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/forest_mantle"
RNG = Random(39333)
u = RNG.uniform
MOSS, LEAF = 0, 1
DARK, JADE, LIME, GOLD = "15332e", "237149", "a9d945", "ffe385"

# (horizontal station, elevation, half span, slope, longest tassel).
# First, the folded west lip. Second, a broken ridge on a double arch.
# Third, two staggered curtains below the skylight with a much lighter crest.
LIPS = {
    215: [(-66, 36, 6, .95, 15), (-57, 54, 8, .37, 20),
          (-47, 63, 10, .19, 21), (-33, 64, 8, .27, 14),
          (-17, 62, 6, -.2, 10), (1, 67, 9, -.21, 15),
          (14, 64, 6, -.10, 10), (35, 61, 11, -.26, 12),
          (48, 56, 7, -.81, 17), (57, 39, 5, -.41, 16)],
    334: [(-56, 30, 5, .5, 17), (-53, 48, 8, .8, 18),
          (-39, 56, 11, .2, 12), (-22, 61, 8, .35, 10),
          (-13, 68, 5, -.25, 7), (6, 64, 7, .4, 14),
          (19, 68, 8, .26, 14), (34, 65, 10, -.15, 14),
          (55, 69, 8, .22, 23), (67, 43, 7, -.58, 17)],
    453: [(-67, 35, 7, -.56, 15), (-54, 50, 7, .65, 19),
          (-43, 59, 10, .44, 14), (-28, 64, 9, -.23, 12),
          (-9, 65, 8, -.26, 15), (16, 61, 7, .2, 11),
          (29, 64, 9, -.16, 13), (48, 57, 8, -.41, 13),
          (59, 48, 7, -.44, 24), (64, 31, 6, -.75, 16),
          (7, 86, 10, .11, 8)],
}
# (bank sign, depth relative to arch, elevation, radius, drop). Stagger
# the two sides so each is approached at a different point on the slalom.
JAMBS = {
    215: [(-1, 6, 43, 6, 16), (-1, -10, 28, 8, 14),
          (1, 8, 31, 5, 16), (1, -5, 41, 8, 17), (1, -8, 17, 6, 8)],
    334: [(-1, 11, 36, 8, 14), (-1, 1, 22, 7, 11),
          (-1, -9, 44, 6, 19), (1, 7, 26, 7, 15), (1, -6, 39, 8, 15)],
    453: [(-1, 5, 40, 6, 13), (-1, -9, 27, 8, 15),
          (1, 11, 23, 6, 11), (1, 2, 36, 7, 18), (1, -9, 23, 6, 8)],
}


def geometry(path):
    """Both the original and our export are single-mesh, untransformed GLBs."""
    data = path.read_bytes()
    magic, version, total, n = unpack_from("<4s3I", data)
    assert (magic, version, total) == (b"glTF", 2, len(data))
    doc = json.loads(data[20:20+n])
    node, = doc["nodes"]
    assert not set(node).intersection(("rotation", "translation", "scale", "matrix"))

    def array(index):
        acc = doc["accessors"][index]
        block = doc["bufferViews"][acc["bufferView"]]
        assert "byteStride" not in block
        fmt = {5126: "<f4", 5125: "<u4", 5123: "<u2", 5121: "u1"}[acc["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[acc["type"]]
        offset = 28 + n + block.get("byteOffset", 0) + acc.get("byteOffset", 0)
        return np.frombuffer(data, fmt, count=width*acc["count"], offset=offset).reshape(-1, width)

    for p in doc["meshes"][0]["primitives"]:
        name = doc["materials"][p["material"]]["name"]
        yield name, array(p["attributes"]["POSITION"]), array(p["indices"]).reshape(-1, 3), array(p["attributes"]["COLOR_0"])


def substrate():
    for name, pos, tri, _ in geometry(ART / "roots.glb"):
        if name == "Old heartwood":
            return BVHTree.FromPolygons(pos.tolist(), tri.tolist(), all_triangles=True)
    raise ValueError("Export forest_roots before planting moss")


def cushion(g, p, normal, axis, radius, high, small=False):
    """Pleated, undercut bell of moss. Its bright crown falls over a dark rim."""
    scale = radius * u(.46, .67)
    reach = radius * u(.45, .68)
    wave = u(0., tau)
    rings = []
    sides = 5 if small else 9
    tiers = [(-.89,.27), (-.51,.80), (.07,1.), (.51,.93), (.85,.63), (1.,.26)]
    for j in ([0,2,3,5] if small else range(6)):
        level, width = tiers[j]
        loop = []
        for k in range(sides):
            a = wave + tau*k/sides
            r = width * (1. + .16*sin(3*a + wave + j*.1) + .078*cos(5*a - j*.39))
            fray = (.08 + .16*(1.-j*.2)) * sin(5*a + wave)
            loop.append(p + axis*radius*(r*cos(a) + level*.17)
                        + normal*reach*(r*sin(a)+.14) + Y*(level + fray)*scale)
        rings.append(loop)

    def moss(j, i, pos):
        green = blend(DARK, high, ((.01,.27,.56,1.) if small else (.01,.057,.27,.56,.89,1.))[j])
        return tone(green, .84+.21*cos(3.*i+wave)+.11*sin(pos.y*3.))

    g.piece(rings, moss, MOSS, "cushions", True)
    return scale, reach


def blade(g, root, vector, outward, width, base, tip, label):
    # A shallow, folded triangular cross section makes a light-catching rib.
    across = outward.cross(vector).normalized()
    back = vector.cross(across).normalized()
    middle = root + vector*.43 + outward*width*.48
    # Pointed ends keep the silhouette and cost only six triangles.
    first = len(g.vertices)
    belly = blend(base,tip,.55)
    for p,colour in ((root,base), (root+vector,tip),
                     (middle+across*width,tone(belly,.76)),
                     (middle+back*(width*.39),tone(belly,1.31)),
                     (middle-across*width,tone(belly,.92))):
        g.vertices.append((p.x,-p.z,p.y))
        g.pigment.append((*tone(colour,1.),1.))
    for i,j in [(2,3),(3,4),(4,2)]:
        g.faces.extend([(first,first+i,first+j),(first+1,first+j,first+i)])
        g.materials.extend([(LEAF,False)]*2)
    g.parts[label] += 1


def rosette(g, p, face, r, petal):
    a = face.cross(Y).normalized()
    b = face.cross(a)
    for k in range(5):
        phi = k*tau/5.
        blade(g, p, (a*cos(phi)+b*sin(phi)+face*.26)*r, face, .34*r,
              "ffb34e", petal, "starflower petals")
    g.tube([p, p+face*(r*.43)], [r*.31, r*.18], GOLD, LEAF, 5, "starflower hearts")


def tendril(g, start, axis, normal, drop, side, shade, flower):
    """Trailing spleenwort. The lower leaf pairs narrow into a curling tip."""
    phase = u(0., tau)
    breadth = min(1.84, .16*drop)*u(.83, 1.18)
    count = max(4, round(drop*.68))
    line = []
    for k in range(count+1):
        t = k/count
        offset = .84*side*sin(t*pi*.92) + .51*(sin(5*t+phase)-sin(phase))
        curl = .57*max(0., (t-.76)/.24)**2
        pt = (start - Y*(drop*t) + axis*(breadth*offset)
              + normal*(breadth*(.69*sin(3.2*t) + t*.46 + curl)))
        line.append(pt)
        if k==0:
            continue
        d = 1. if k%2==0 else -1.
        length = breadth*(1.13-.73*t*t)*u(.87,1.23)
        vector = (axis*d - Y*u(.39,1.23) + normal*u(.08,.64))*length
        front = (normal + Y*u(-.39,.54) + axis*(d*.24)).normalized()
        blade(g, pt, vector, front, length*.42, JADE, blend(shade, LIME, t*.75), "fringe blades")
        if flower and k==count-1:
            rosette(g, pt+normal*.12, front, length*.83, flower)
    g.tube(line, [breadth*(.099-.061*k/count) for k in range(count+1)],
           "637932", MOSS, 4, "hanging shoots")


def crozier(g, start, axis, normal, size):
    """Young coiled fern emerging from the moss, with a spiral shadow gap."""
    path = [start, start+size*(axis*.12+Y*.48+normal*.21)]
    for j in range(14):
        a = j*.54
        r = .26-.015*j
        path.append(start+size*(axis*(.45-cos(a)*r)+Y*(.88+sin(a)*r)+normal*(.32+j*.008)))
    g.tube(path, [size*(.041-.022*i/(len(path)-1)) for i in range(len(path))],
           lambda j,i,p:blend("487730", "ffd64c", j/(len(path)-1)), LEAF, 4, "croziers")


def ladder(g, p, normal, axis, length, colour):
    """Broad epiphytic fern rising from the lip, then bending out over it."""
    drift = u(-.14,.14)
    lift = u(.62,1.24)
    path = []
    for i in range(10):
        t = i/9.
        point = p + length*(axis*(t*(.85*t+.15)) + Y*(lift*t - .95*t*t)
                            + normal*(.47*t + drift*sin(4.*t)))
        path.append(point)
        if i==0 or i==9:
            continue
        span = length*.193*sin(pi*t)**.61*(1.26-.62*t)
        for sign in (-1,1):
            direction = (normal*.82 + Y*.57)*sign + axis*(.43+.73*t) + Y*(.43-.54*t)
            blade(g, point, direction*span, normal*.75 + Y*.7, span*.28,
                  JADE, blend(colour,LIME,t), "ladder pinnae")
    g.tube(path, [length*(.018-.013*i/9.) for i in range(10)], "8ea92f", LEAF, 4, "ladder stems")


def drift(g, bvh, origin, normal, span, slope, drop, petal):
    axis = Y.cross(normal)
    centre = bvh.ray_cast(origin, -normal, 105.)[0]
    assert centre is not None, origin
    groups = 5 if span>7. else 4
    points = []
    for j in range(groups):
        off = (j/(groups-1)*2.-1.)*span*.77
        probe = origin + axis*off + Y*(off*slope + u(-.6,.68))
        hit = bvh.ray_cast(probe, -normal, 105.)[0]
        if not hit or abs((hit-centre).dot(normal)) > 6.:
            continue
        points.append(hit)
    if not points:
        points.append(centre)

    tint = blend("83bf2c", "dce765", u(.06,.89))
    if normal.z==0:
        tint = blend("459940", "acda43", u(.12,.94))
    for j,p in enumerate(points):
        r = span*u(.34,.58)
        front = normal*(u(.04,.12)*r)
        high = blend(tint, "85d154", u(.05,.38))
        scale, depth = cushion(g, p-front, normal, axis, r, high)
        # Small lobes swell out along the moss mat's uneven lower border.
        for k in range(2):
            button = p+normal*depth*.68+axis*(r*u(-.61,.61))-Y*scale*u(.16,.54)
            cushion(g, button, normal, axis, r*u(.27,.43), blend(high, JADE, u(.31,.69)), small=True)

        # Little torn ends, different lengths and shades, on the lip.
        for i in range(5):
            root = p+normal*depth*.76+axis*(r*u(-.54,.54))-Y*scale*.24
            blade(g, root, (axis*u(-.51,.51)+normal*u(.29,.57)-Y*u(.55,1.26))*r*.59,
                  normal, r*.113, "123b2c", high, "moss shags")
        tip = p + Y*(scale*.78)
        for i in range(4):
            d = (i-1.5)*.46
            blade(g, tip, (Y*u(.49,.99)+axis*d+normal*u(.11,.56))*r*.67,
                  normal, r*u(.07,.17), "4f922f", "e8f775", "star moss")
        if (j==1 and span>=7.) or (j==0 and normal.z==0):
            ladder(g, tip, normal, axis*RNG.choice((-1,1)), r*u(1.89,2.56), high)
        if j==1 and RNG.random()<.59:
            crozier(g, tip, axis*RNG.choice((-1,1)), normal, r*u(.83,1.51))
        if j==2 and RNG.random()<.79:
            for offset, size in [(-.45,.26), (.07,.37), (.47,.19)]:
                loc = p+normal*depth*.86+axis*(r*offset)+Y*scale*u(.31,.59)
                rosette(g, loc, (normal+Y*.28).normalized(), r*size, petal)

        if j and RNG.random()<.19:
            continue
        anchor = p+normal*depth*.75 + Y*scale*.1
        length = drop*(1. if j==1 else u(.29,.81))
        if abs(anchor.x)<43.:
            length = min(length,anchor.y-50.)
        if length>2.65:
            tendril(g, anchor, axis, normal, length, RNG.choice((-1.,1.)), tint,
                    petal if RNG.random()<.22 else None)
    return len(points)


def shelves():
    # The old moss fringe was built in forest_roots.gardens from closed
    # seven-sided, five-ring lobes. Weld the GLB's split face normals and
    # walk connected islands to find the actual shelf surfaces.
    _, vertices, indices, _ = next(p for p in geometry(ART / "roots.glb")
                                    if p[0] == "Wet moss and wildflowers")
    points, back = np.unique(vertices, axis=0, return_inverse=True)
    faces = back.reshape(-1)[indices]
    group = np.arange(len(points))
    while True:
        before = group.copy()
        first = group[faces].min(axis=1)
        for corner in faces.T:
            np.minimum.at(group, corner, first)
        group = group[group]
        if np.array_equal(before, group):
            break
    roots, sizes = np.unique(group, return_counts=True)
    for root in roots[sizes==7*5]:
        ids = np.flatnonzero(group==root)
        piece = points[ids]
        p = V((piece.min(axis=0)+piece.max(axis=0))*.5)
        if abs(p.x)<39. or not 10.<p.y<80.:
            continue
        tri = np.searchsorted(ids, faces[group[faces[:,0]]==root])
        skin = BVHTree.FromPolygons(piece.tolist(), tri.tolist(), all_triangles=True)
        yield p, float(np.ptp(piece[:,1])*.5), skin


def hanging_fern(g, p, face, axis, size, colour):
    # The rachis arches out into the light and rolls down under its own
    # weight. Alternate the pinnae slightly to break the comb silhouette.
    length = u(.46,.79)
    sway = u(.07,.21)
    spine = []
    n = 9 if size>4.9 else 7
    for i in range(n+1):
        t = i/n
        y = .58*t-1.39*t*t
        x = length*t + sway*sin(t*pi)
        spine.append(p+size*(axis*x+Y*y+face*(.39*t+.17*sin(pi*t))))
    for i in range(1,n):
        tangent = (spine[i+1]-spine[i-1]).normalized()
        side = face.cross(tangent).normalized()
        t = i/n
        for sign in (-1.,1.):
            r = size*.22*(1.-.63*t)*sin(t*pi)**.43
            mid = spine[i]+tangent*(sign*size*.012)
            d = tangent*(.38+.63*t)+side*sign+face*u(.12,.44)
            blade(g,mid,r*d,face,.30*r,"327341",blend(colour,"d9ea52",t),"hanging pinnae")
    blade(g,spine[-2],(spine[-1]-spine[-2])*1.47,face,size*.024,"669531",LIME,"hanging pinnae")
    g.tube(spine,[size*(.021-.015*i/n) for i in range(n+1)],"89a838",LEAF,4,"shelf fronds")


def shelf_gardens(g, bark):
    sites = {site:0 for site in LIPS}
    for p, radius, skin in shelves():
        site = min(LIPS, key=lambda k: abs(p.z+k))
        sites[site] += 1
        sign = 1 if p.x>0 else -1
        face = (Z*.76-X*(sign*.67)).normalized()
        axis = Y.cross(face)
        feature = site==215 and sign>0
        high = blend("68ae3d","c1d949",u(.07,.87))

        # A rootlet bridges the shelf's underside to solid bark even where
        # the original lobe projects a long way beyond the trunk.
        foot = skin.ray_cast(p,-Y+face*.32)[0]
        woody = bark.find_nearest(foot)[0]
        if (woody-foot).length>.35:
            mid = (woody+foot)*.5-Y*(radius*.13)
            g.tube([woody.lerp(foot,-.12),mid,foot.lerp(p,.41)],
                   [radius*.32,radius*.38,radius*.6],"3b6d33",MOSS,6,"rootlet")
            cushion(g,mid,face,axis,radius*.63,blend(high,JADE,.39),small=True)

        for k in (-1,0,1):
            outward = (face+axis*(k*u(.65,1.23))+Y*u(-.55,.13)).normalized()
            point = skin.ray_cast(p,outward)[0]
            width = radius*u(.42,.80)
            scale, depth = cushion(g, point,face,axis,width,high,small=True)
            tip = point + face*(depth*.76)
            for j in range(3):
                twig = (axis*((j-1)*.41)+face*.39-Y*u(.61,1.23))*width*.58
                blade(g,tip+axis*(width*(j-1)*.36),twig,face,width*.16,
                      JADE,high,"shelf fringe")
            if k==0 or (feature and k==sign):
                direction = sign if k==0 else -sign
                hanging_fern(g,point+Y*(scale*.44),face,axis*direction,
                             min(7.8,radius*u(1.35,2.54)),high)
        if feature or RNG.random()<.61:
            # Cluster small ivory stars along a raised fold of the cap.
            n = 3 if feature else 2
            drift = u(-.53,.41)
            for j in range(n):
                a = drift+j*.28
                out = (face+Y*u(.17,.65)+axis*a).normalized()
                source = skin.ray_cast(p,out)[0]
                size = radius*u(.13,.25)
                bloom = source+out*(size*.79)
                g.tube([source-out*.25,bloom],[size*.14,size*.066],JADE,LEAF,3,"flower stems")
                rosette(g,bloom,out,size,"fffbd7")
    assert all(n>8 for n in sites.values()), sites
    return sites


def audit(path, parts, anchored, shelves_by_site):
    totals = {}
    checks = []
    for name, pos, tri, rgb in geometry(path):
        assert np.isfinite(pos).all() and np.isfinite(rgb).all()
        assert np.ptp(rgb, axis=0).max()>.2
        faces = pos[tri]
        a,b,c = faces.transpose((1,0,2))
        area = .5*np.linalg.norm(np.cross(b-a,c-a),axis=1)
        assert area.min()>1.e-7
        lo, hi = faces.min(axis=1), faces.max(axis=1)
        lane = (lo[:,0]<=36.) & (hi[:,0]>=-36.)
        bad = (lo[:,1]<=47.) & lane
        if bad.any():
            raise AssertionError(f"{bad.sum()} faces too low, first {faces[bad][0]}")
        totals[name] = dict(triangles=len(tri), min_area=float(area.min()),
                            colour_range=np.ptp(rgb, axis=0).tolist())
        for site in LIPS:
            group = np.abs(pos[:,2]+site)<48.
            assert group.sum()>1000
            assert np.count_nonzero(group & (pos[:,1]<36.) & (pos[:,0]<0))>75
            assert np.count_nonzero(group & (pos[:,1]<36.) & (pos[:,0]>0))>75
            middle = lane & (np.abs(lo[:,2]+site)<48.)
            checks.append(dict(site=site, material=name, vertices=int(group.sum()),
                               lane_clearance=float(lo[middle,1].min()),
                               bounds=[pos[group].min(axis=0).tolist(), pos[group].max(axis=0).tolist()]))
    total = sum(m["triangles"] for m in totals.values())
    print("MANTLE", total, "triangles", len(totals), "materials", anchored, "anchors")
    print("PARTS", dict(parts))
    print("CENTRAL CLEARANCE", [round(c["lane_clearance"],2) for c in checks])
    assert total<125000 and len(totals)==2
    result = {"triangles":total, "bytes":path.stat().st_size, "materials":totals,
              "arches":checks, "parts":dict(parts), "surface_anchors":anchored,
              "shelf_count":shelves_by_site}
    (QA/"glb-audit.json").write_text(json.dumps(result,indent=2),encoding="utf-8")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    QA.mkdir(exist_ok=True,parents=True)
    bark = substrate()
    g = Carving("Living mantle of the three vaults")
    anchored = 0
    for site, petal in zip(LIPS, ("fff3cd", "f9abcf", "ece8ff")):
        for x,y,span,slope,drop in LIPS[site]:
            anchored += drift(g,bark,V((x,y,46-site)),Z,span,slope,drop,petal)
        for sign,z,y,span,drop in JAMBS[site]:
            anchored += drift(g,bark,V((0,y,z-site)),X*(-sign),span,u(-.6,.6),drop,petal)
    shelves_by_site = shelf_gardens(g, bark)
    obj = g.finish([material("Velvet moss", .92), material("Fern and starflower", .64)])
    bpy.context.view_layer.objects.active = obj
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"forest_mantle.blend"))
    path = QA/"mantle.glb"
    status = bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                       export_cameras=False, export_lights=False)
    assert "FINISHED" in status
    audit(path,g.parts,anchored,shelves_by_site)
    (ART/"mantle.glb").write_bytes(path.read_bytes())
    print("PASS fitted moss and trailing fronds on all three vaults")


if __name__=="__main__":
    main()
