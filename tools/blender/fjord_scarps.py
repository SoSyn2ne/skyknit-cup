"""Original northern fjord skyline and supporting rock and spruce meshes.

The north cut is pinned to the player's start, not the centre of the lake.
Distances are metres. Use tools/world_tour_blender.ps1 -Model fjord_scarps.
"""
from bisect import bisect_right
import json
from math import cos, sin, radians, tau
from pathlib import Path
from random import Random
import re
from struct import unpack_from
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.noise import noise

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "godot/art/fjord"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/fjord_scarps"
rng = Random(160877)
J = rng.uniform
# Directions in degrees from true north, radius of cliffs' toes, summit.
# Front plates are carved into disjoint capes and gullies. The outer line
# includes the distant twin peaks of Midwatch and the high western saddle.
COAST = [
    (0,1328,40),(4,1320,63),(7,1278,186),(10,1232,305),(13,1223,309),
    (18,1280,203),(21,1351,74),(29,1191,259),(37,1062,324),
    (40,1100,302),(50,1211,77),(53,1210,-8),(59,1165,-18),
    (63,1032,198),(66,1011,242),(73,1081,231),(83,1148,101),
    (87,1147,54),(92,1133,127),(102,1040,250),(107,1038,311),
    (111,990,390),(116,1057,317),(119,1119,303),(125,1170,93),
    (135,1211,31),(144,1204,-28),(154,1178,48),(169,1075,175),
    (173,1058,177),(183,1121,63),(192,1131,104),(197,1091,154),
    (205,1110,147),(216,1192,79),(222,1222,98),(229,1064,291),
    (236,1054,385),(241,1032,412),(244,1045,353),(251,1091,169),
    (261,1079,118),(267,1140,-30),(276,1132,25),(282,1103,81),
    (288,1066,268),(295,1046,289),(301,1054,215),(306,1062,304),
    (312,1065,279),(318,1094,121),(322,1134,75),(332,1095,198),
    (338,1110,304),(340,1135,289),(343,1120,212),(349,1203,304),
    (352,1248,307),(356,1310,157),(360,1328,40)]
FELLS = [
    (0,1573,92),(4,1610,158),(8,1605,285),(12,1538,437),(18,1470,463),
    (21,1610,336),(24,1732,384),(28,1765,268),(39,1674,497),
    (43,1594,610),(51,1618,436),(55,1676,533),(61,1644,353),
    (65,1665,442),(73,1730,185),(84,1610,96),(93,1778,408),
    (97,1679,525),(105,1632,468),(107,1620,464),(112,1644,738),
    (115,1700,537),(118,1720,662),(125,1796,398),(132,1620,190),
    (139,1588,295),(143,1664,217),(154,1787,59),(165,1542,326),
    (173,1608,291),(182,1701,556),(184,1687,535),(192,1618,357),
    (203,1609,492),(216,1679,303),(219,1656,296),(225,1634,427),
    (236,1662,502),(240,1604,536),(252,1587,213),(265,1632,126),
    (271,1768,49),(282,1703,370),(287,1588,363),(291,1564,620),
    (293,1618,484),(298,1629,702),(303,1677,461),(311,1627,238),
    (318,1714,506),(326,1731,341),(333,1677,553),(337,1603,474),
    (343,1568,521),(350,1551,403),(354,1682,280),(360,1573,92)]


def lerp(a, b, t):
    return a+(b-a)*t


def tint(a, b, t):
    return tuple(lerp(m,n,t) for m,n in zip(a,b))


def paint(rgb, intensity):
    return tuple(min(1., c*intensity) for c in rgb)


def profile(points, degrees):
    i = bisect_right(points, (degrees, float("inf"))) - 1
    a, b = points[i:i+2]
    t = (degrees-a[0])/(b[0]-a[0])
    t = lerp(t,t*t*(3.-2.*t),.35)
    return lerp(a[1],b[1],t),lerp(a[2],b[2],t)


def field(a, frequency, level):
    return noise((sin(a)*frequency,cos(a)*frequency,level),noise_basis='PERLIN_NEW')


class Sculpture:
    def __init__(self, name):
        self.name = name
        self.vertices, self.faces, self.colors = [], [], []

    def point(self, x, y, z, color):
        index = len(self.vertices)
        self.vertices.append((x,-z,y))
        self.colors.append((*color,1.))
        return index

    def band(self, lower, upper):
        for i,j in enumerate(lower):
            n = (i+1)%len(lower)
            self.faces.extend(((j,lower[n],upper[n]),(j,upper[n],upper[i])))

    def cap(self, ring, point):
        for i in range(len(ring)):
            self.faces.append((ring[i-1],ring[i],point))

    def finish(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        assert not mesh.validate()
        mesh.update()
        color = mesh.color_attributes.new(name="Scarp", type="BYTE_COLOR",domain="POINT")
        color.data.foreach_set('color',np.asarray(self.colors,dtype=np.float32).ravel())
        mesh.polygons.foreach_set('use_smooth',np.ones(len(self.faces),dtype=np.bool_))
        mesh.set_sharp_from_angle(angle=radians(34.))
        mat = bpy.data.materials.new("North Atlantic • "+self.name.title())
        mat.use_nodes = True
        mat.use_backface_culling = True
        net = mat.node_tree
        node = net.nodes.new("ShaderNodeVertexColor")
        node.layer_name = "Scarp"
        pbr = net.nodes.get("Principled BSDF")
        net.links.new(node.outputs["Color"],pbr.inputs["Base Color"])
        pbr.inputs["Roughness"].default_value=.85
        mesh.materials.append(mat)
        obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(obj)
        bpy.context.view_layer.objects.active = obj
        return obj


# Narrow, wind-swept spruces along the crown of the seaward cliffs.
def tree(s, x, y, z, height, hero=False):
    lean = J(-.08,.08)*height
    tint_key = J(.66,1.24)
    hue = tint((.012,.073,.078),(.04,.145,.068),rng.random())
    if hero:
        prev = []
        for t,r in [(-.088,.034),(.09,.026),(.63,.013),(.96,.003)]:
            ring=[]
            for k in range(7):
                a = k*tau/7
                ring.append(s.point(x+height*r*cos(a)+t*lean,y+height*t,z-height*r*sin(a),
                                    paint((.124,.064,.025),.70+.21*sin(a))))
            if prev: s.band(prev,ring)
            prev=ring
    for j in range(5 if hero else 2):
        a0 = j*2.72
        root = (.14+j*.143) if hero else (-.035+j*.42)
        radius = ((.245-j*.031) if hero else (.198-j*.056))*J(.92,1.09)
        crown = (.61+j*.0975) if hero else (.63+.37*j)
        count = 16 if hero else 5
        outer,layer,inner = [],[],[]
        for k in range(count):
            a = k*tau/count+a0
            long = k%2
            r = radius*J(.85,1.12)*height
            t = root+J(-.033,.025)
            if hero and not long: r*=.56; t+=.065
            dx,dz = r*cos(a),-r*sin(a)
            base = paint(hue,tint_key*(.63+.16*j)*J(.72,1.03))
            outer.append(s.point(x+lean*t+dx,y+t*height,z+dz,base))
            if hero:
                op = t+.086
                layer.append(s.point(x+lean*op+dx*.60,y+op*height,z+dz*.60,paint(base,1.37)))
                inner.append(s.point(x+lean*root+dx*.16,y+(root+.055)*height,z+dz*.16,paint(base,.46)))
        if hero:
            s.band(inner,outer)
            s.band(outer,layer)
        tip = paint(tint(hue,(.124,.255,.065),.42),tint_key*(.9+.08*j))
        s.cap(layer if hero else outer,s.point(x+lean*crown,y+height*crown,z,tip))

def stone(s, origin, radius, height, key, sides=7, strata=True, cropped=False):
    """A tapering outcrop with each of its steps following the fault plane."""
    x,y,z = origin
    rx,rz = radius
    lean = J(-.16,.16)
    phase = J(-.4,.4)
    tilt = J(-.095,.068)
    gray = tint((.050,.071,.115),(.206,.168,.159),rng.random()*.74)
    moss = tint((.128,.185,.034),(.376,.276,.063),rng.random()*.7)
    ref = [(-.065,.94),(.07,1.),(.46,.85),(.49,.80),(.88,.78),
           (.949,.727),(.976,.69),(1.,.62)] if strata else [
               (-.077,.86),(.17,1.),(.68,.86),(.947,.70),(1.,.56)]
    if cropped:
        ref = [(-.08,.8),(.19,.99),(.79,.84),(.935,.64),(.98,.59),(1.,.49)]
    side = [(phase+tau*(i+J(-.14,.14))/sides,J(.81,1.09),J(-.06,.05)) for i in range(sides)]
    prev=[]
    for j,(t,r) in enumerate(ref):
        ring=[]
        for i,(a,w,drop) in enumerate(side):
            a += .047*sin(4*t+key)
            px,pz = rx*(cos(a)*w*r+lean*t),-rz*sin(a)*w*r
            rise = height*t*(1.+tilt*cos(a)+drop)
            if j==0: rise = min(-8.,rise)
            if j >= len(ref)-2:
                color = paint(moss,1. if j==len(ref)-1 else .48)
            else:
                seam = .54 if j==2 and strata else 1.
                color = paint(gray, (.59+.47*t+.18*sin(i*3.75)+.09*cos(t*10))*seam)
            ring.append(s.point(x+px,y+rise,z+pz,color))
        if prev: s.band(prev,ring)
        prev=ring
    s.cap(prev,s.point(x+rx*lean,y+height*1.013,z,paint(moss,.93)))
    return x+rx*lean,y+height*1.013,z


def coastline(s):
    # The coast does not reuse the distant skyline. The near cross-section
    # has ledges and a jointed overhang. Behind it rises a serrated skyline.
    for ridge in [True,False]:
        count = 684 if ridge else 986
        layers = [
            (0,-.03),(.06,.11),(.19,.23),(.25,.32),(.32,.35),(.43,.60),
            (.49,.75),(.51,.85),(.56,.9),(.59,.979),(.62,1.),(.73,.8),
            (.87,.42),(1.,-.02)] if ridge else [
            (0,-.04),(.09,.024),(.13,.076),(.15,.19),(.169,.20),(.193,.322),
            (.201,.361),(.222,.372),(.265,.421),(.301,.43),(.322,.6),(.349,.718),
            (.377,.748),(.475,.791),(.51,.87),(.524,.955),(.572,.988),(.61,1.),
            (.68,.927),(.79,.64),(1.,-.023)]
        bands = [[] for _ in layers]
        for i in range(count):
            a = tau*i/count
            degrees = i*360/count
            toe,top = profile(FELLS if ridge else COAST,degrees)
            spur = field(a,16.,.73)
            striation = field(a,71.,3.)
            r0 = toe+51*spur+17*striation
            top += (39 if ridge else 16)*field(a,34.,1.2)
            swell = 1.+.12*field(a,8.,4.)
            depth = min(2180-r0, (523 if ridge else 432)*swell)
            for j,(t,k) in enumerate(layers):
                split = field(a+sin(t*2.3)*.017,44 if ridge else 65,t*.82)
                channel = .29-abs(split)
                block = field(a,112.,.5+t*3.)
                xz = r0+t*depth
                x = -40.+xz*sin(a)
                z = -385.-xz*cos(a)
                y = max(-24.,top*k+(20*spur+23*striation+62*channel+10*block)*max(k,0.)**.61)
                if ridge: y += (16*block+47*channel)*max(k,0.)
                # Keep the sunset disc visible above a V at the end of the fjord.
                if z< -800.: y = min(y,.015*-z+1.39*abs(x))
                if j==0 or j==len(layers)-1: y=-13.
                slate = tint((.050,.065,.113),(.19,.144,.162),.51+.38*spur)
                light = .64+.27*k+.23*striation+.10*block+.55*channel
                paint_here = paint(slate,light)
                ledge = j in (4,10) if ridge else j in (4,7,8,9,12,13,16,17,18)
                if ledge:
                    low = (.05,.087,.028)
                    topgrass = (.31,.247,.053)
                    turf = tint(low,topgrass,max(.0,.37+.52*spur+.24*block))
                    paint_here = tint(paint_here,turf,.41 if ridge else .94)
                    if not ridge and j in (8,13,17) and y>41. and J(0.,1.)<(.48+.27*spur):
                        tree(s,x,y-2.6,z,J(11.,32.))
                bands[j].append(s.point(x,y,z,paint_here))
        for lower,upper in zip(bands,bands[1:]): s.band(lower,upper)


# Reefs, headlands and their occasional offshore land splits, authored
# individually so the long run around the back of the fjord has a rhythm.
STRANDS = [
    # bearing, angular spread, edge, high point, blades, leaning up/end
    (12.,9.,1190,243,24,.26),(21.,5.,1118,161,10,-.14),
    (40.,18.,1024,207,32,.60),(51.,8.,1055,58,10,-.36),
    (73.,22.,996,156,33,-.43),(95.,8.,1022,228,17,.39),
    (111.,13.,972,274,26,-.32),(132.,14.,1160,62,16,.26),
    (155.,6.,1100,124,13,-.14),(173.,12.,1039,138,18,.19),
    (194.,13.,1054,97,22,.34),(218.,17.,1119,127,21,.64),
    (239.,14.,1012,325,31,-.16),(249.,6.,1050,166,9,-.20),
    (270.,12.,1186,54,13,.67),(290.,13.,1022,223,23,.39),
    (308.,11.,1006,186,20,-.41),(323.,11.,1134,116,18,.82),
    (336.,15.,1040,233,30,-.15),(350.,7.,1174,161,19,-.22)]


def fingers(s):
    for bearing,spread,rise,h,n,slant in STRANDS:
        crown = rng.random()*tau
        for j in range(n):
            t = j/(n-1.)-.5
            a = radians(bearing+t*spread)
            rad = rise+20*sin(t*8.+crown)+J(-8,8)
            shape = (1.-1.4*t*t)*(1.+t*slant+.17*cos(t*10.+crown))
            y = h*shape*J(.86,1.07)
            width = rad*radians(spread)/n*J(1.,1.52)
            x,z = -40.+sin(a)*rad,-385.-cos(a)*rad
            cap = stone(s,(x,0,z),(width*1.12,width*.94),y,a,7,False)
            if j%3!=0:
                tree(s,cap[0],cap[1]-2.,cap[2],J(13.,31.))
            if j%3==0:
                offset = rad-22.
                stone(s,(-40.+sin(a)*offset,0,-385.-cos(a)*offset),(width,.84*width),
                      J(9.,max(12.,.25*y)),a+.2,6,False)


def crag(s):
    # A narrow extraction pit in a headland, with basalt sills cascading westward.
    for n,(x,z,w,d,h) in enumerate([
        (-11.,-3.,19.,16.,81.),(3.,-4.,18.,19.,92.),(19.,-5.,13.,13.,70.),
        (-22.,-14.,9.,9.,64.),(-26.,-2.,9.,9.,58.),(-23.,10.,10.,9.,54.),
        (-13.,12.,9.,9.,67.),(-6.,9.,7.,9.,75.),(3.,13.,6.5,7.,89.),
        (11.,12.,7.,8.,79.),(19.,6.,9.,8.,48.),(28.,4.,6.,8.,39.),
        (6.,-17.,14.,10.,78.),(18.,-19.,10.,6.,58.),(-10.,-18.,10.,7.,49.)]):
        stone(s,(x,0,z),(w,d),h,n,9)
    for i in range(29):
        a = J(0.,tau)
        q = J(2.4,6.1)
        stone(s,(29.*cos(a),0.,20.*sin(a)),(q,1.22*q),J(6.,31.),i,7,cropped=True)
    rescale(s,70.,94.)


def rescale(s,width,height):
    vx = np.array(s.vertices)
    vx[:,0] = (vx[:,0]-(vx[:,0].max()+vx[:,0].min())*.5)*width/np.ptp(vx[:,0])
    vx[:,2] = np.where(vx[:,2]>0,vx[:,2]*height/vx[:,2].max(),np.maximum(-8.,vx[:,2]))
    s.vertices=vx.tolist()


def stack(s):
    for i,(x,z,w,d,h) in enumerate([
        (-2.,0.,6.,5.,13.),(-5.,-4.,4.,4.,10.),(-7.,2.,3.,4.,7.),
        (5.,4.,4.,4.,8.),(7.,-2.,5.,4.,5.),(1.,6.,3.,2.,4.),
        (8.,5.,2.,2.,2.5),(-10.,-2.,2.,2.,2.),(3.,-5.,3.,2.,4.)]):
        stone(s,(x,0,z),(w,d),h,i,6,cropped=True)
    rescale(s,24.,14.)

def flight():
    path = (ROOT/"godot/regions/fjord/path.gd").read_text(encoding='utf-8')
    vertices = [Vector(tuple(map(float, data.split(',')))) for data in re.findall(r'Vector3\(([^)]+)\)',path)]
    n = len(vertices)
    def tangent(i):
        if i % n in [0,1,2,3,26]:
            return Vector((0,0,-1))
        a,b,c = vertices[(i-1)%n], vertices[i%n],vertices[(i+1)%n]
        return ((b-a).normalized()+(c-b).normalized()).normalized()
    samples = []
    for i,a in enumerate(vertices):
        d = vertices[(i+1)%n]
        b = a+tangent(i)*(d-a).length*.34
        c = d-tangent(i+1)*(d-a).length*.34
        for step in range(200):
            t = step/200.
            p = a*(1.-t)**3+b*(3*t*(1.-t)**2)+c*(3*t*t*(1.-t))+d*t**3
            samples.append((p.x,0,p.z))
    return np.array(samples)


def audit(name):
    raw = (DEST/(name+".glb")).read_bytes()
    magic,ver,size,n,block = unpack_from("<4s4I",raw)
    assert magic==b'glTF' and ver==2 and size==len(raw)
    gltf=json.loads(raw[20:20+n])
    data=memoryview(raw)[28+n:]
    assert not gltf.get("images")
    assert len(gltf["materials"])==len(gltf["meshes"])==1
    assert len(gltf["nodes"])==1
    assert not ({"scale","rotation","matrix","translation"} & set(gltf["nodes"][0]))
    def read(slot):
        a=gltf["accessors"][slot]
        v=gltf["bufferViews"][a["bufferView"]]
        count={"SCALAR":1,"VEC3":3,"VEC4":4}[a["type"]]
        dtype={5126:"<f4",5125:"<u4",5123:"<u2",5121:"u1"}[a["componentType"]]
        pos=a.get("byteOffset",0)+v.get("byteOffset",0)
        return np.frombuffer(data, dtype, a["count"]*count, pos).reshape(-1,count)
    primitive = gltf["meshes"][0]["primitives"][0]
    attr=primitive["attributes"]
    v=read(attr['POSITION'])
    nor=read(attr['NORMAL'])
    color=read(attr['COLOR_0'])
    faces=read(primitive["indices"]).reshape(-1,3)
    assert np.isfinite(v).all() and np.isfinite(nor).all() and np.isfinite(color).all()
    assert faces.max()<len(v) and np.allclose(np.linalg.norm(nor,axis=1),1.,atol=.003)
    a,b,c = (v[faces[:,i]] for i in range(3))
    cross=np.cross(b-a,c-a)
    areas=np.linalg.norm(cross,axis=1)*.5
    assert (areas>1e-7).all(),(name,"degenerates",np.sum(areas<=1e-7))
    info = {"triangles":len(faces),"surfaces":len(gltf["meshes"][0]["primitives"]),
            "bounds_xyz":[v.min(axis=0).tolist(),v.max(axis=0).tolist()],
            "bytes":len(raw),"min_area":float(areas.min()),"vertices":len(v)}
    if name=="horizon":
        # Test each boundary on its actual indexed triangles. Using max edge
        # in the certification gives a conservative lower bound on clearance.
        width = np.linalg.norm(v[:,[0,2]]-np.array([-40.,-385.]),axis=1)
        edge = max(np.linalg.norm((p-q)[:,[0,2]],axis=1).max() for p,q in [(a,b),(a,c),(b,c)])
        course = flight()
        farthest=np.linalg.norm(course[:,[0,2]]-np.array([-40.,-385.]),axis=1).max()
        # All three points of a face lie in an angular bin. Project onto
        # that bin's central direction for the sharpest inward bound.
        mid = (a+b+c)[:,[0,2]]/3.-np.array([-40.,-385.])
        unit = mid/np.linalg.norm(mid,axis=1)[:,None]
        limit = min(np.sum((p[:,[0,2]]-np.array([-40.,-385.]))*unit,axis=1).min() for p in (a,b,c))
        gap = limit-farthest
        assert limit>800. and gap>235.,(limit,gap)
        # Ray-triangle scan across the solar disc, including its two edges.
        rays=[]
        for h in [.080,.110,.14]:
            for u in [-.028,-.014,0.,.014,.028]:
                d = np.array([u,h,-1.])
                p=np.cross(d,c-a)
                det=np.einsum("ij,ij->i",b-a,p)
                inv=1./np.where(abs(det)<1e-11,1.,det)
                start = np.array([0.,16.,0.])-a
                rx=np.einsum("ij,ij->i",start,p)*inv
                t=np.cross(start,b-a)
                ry=np.einsum("ij,j->i",t,d)*inv
                depth=np.einsum("ij,ij->i",t,c-a)*inv
                hit=(abs(det)>1e-11)&(rx>=0)&(ry>=0)&(rx+ry<=1)&(depth>0.)
                rays.append(int(np.sum(hit)))
        assert sum(rays)==0, rays
        info.update(sun_rays=rays,min_radius=float(limit),max_radius=float(width.max()),
                    max_course_radius=float(farthest),clearance_lower_bound=float(gap),samples=len(course))
    if name=="pine":
        assert len(faces)<500
    return info


def main():
    DEST.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    objects=[]
    for name in ("pine","crag","stack","horizon"):
        sc = Sculpture(name)
        if name=="pine": tree(sc,0.,0.,0.,18.,True)
        elif name=="crag": crag(sc)
        elif name=="stack": stack(sc)
        else:
            coastline(sc)
            fingers(sc)
        obj = sc.finish()
        del sc
        objects.append(obj)
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        done=bpy.ops.export_scene.gltf(filepath=str(DEST/(name+'.glb')),export_format="GLB",
            use_selection=True, export_yup=True, export_lights=False,export_cameras=False)
        assert "FINISHED" in done
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"NorthSea.blend"))
    report={o.name:audit(o.name) for o in objects}
    (QA/"mesh.json").write_text(json.dumps(report,indent=2),encoding='utf-8')
    triangles=sum(v["triangles"] for v in report.values())
    draws=sum(v["surfaces"] for v in report.values())
    assert triangles<224000 and draws<10,(triangles,draws)
    print("PASS",triangles,draws,report["horizon"]["clearance_lower_bound"])


if __name__ == '__main__':
    main()
