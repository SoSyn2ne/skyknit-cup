"""Model the three distinct mountain chains behind Frost Citadel in Blender 4.5.

Run in background mode with -t 2 -P tools/blender/frost_alps.py. Optional
'-- preview' adds CPU-only stills to the QA folder, not the exported scene.
Distances and bearings in the guide curves are in metres and degrees from
north (Godot -Z). Positive azimuth rotates clockwise toward the village.
"""
from bisect import bisect_right
from collections import Counter
from json import dumps, loads
from math import atan2, cos, degrees, radians, sin, tau
from pathlib import Path
import re
from struct import unpack_from

import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.noise import noise

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "godot/art/frost/alps.glb"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_alps"
CENTRE = (70, -380)

# Survey marks are (bearing, elevation, crest radius). Across the lake the
# north is asymmetric: the West Crown is high, the sunrise pass left open.
CROWN = [
    (0,429,1690), (4,514,1660), (7,463,1630), (11,543,1590),
    (15,360,1600), (22,275,1700), (29,330,1640), (35,172,1540),
    (41,135,1500), (51,215,1510), (57,295,1550), (60,255,1600),
    (68,520,1690), (70,474,1700), (75,670,1720), (76,572,1720),
    (79,628,1640), (86,354,1500), (91,281,1450), (99,439,1480),
    (102,417,1510), (106,473,1570), (112,391,1610), (116,469,1570),
    (124,265,1500), (130,395,1550), (139,724,1720), (144,539,1690),
    (148,620,1620), (151,470,1610), (158,318,1530), (160,451,1560),
    (167,380,1650), (175,585,1580), (180,494,1650), (189,704,1720),
    (196,507,1640), (198,571,1600), (206,325,1500), (217,299,1470),
    (223,389,1530), (225,330,1560), (232,446,1660), (236,568,1730),
    (238,542,1730), (240,601,1700), (244,418,1640), (252,278,1540),
    (264,227,1480), (268,371,1580), (272,490,1570), (276,448,1550),
    (280,513,1480), (282,383,1440), (289,324,1440), (294,505,1580),
    (299,525,1590), (303,669,1680), (308,427,1690), (314,589,1710),
    (317,567,1660), (322,766,1600), (325,637,1610), (326,650,1590),
    (331,499,1550), (337,372,1530), (342,535,1640), (348,390,1740),
    (353,315,1800), (357,448,1750), (360,429,1690),
]

# The knife edge has an exposed basalt wall on the north-west and
# a broad avalanche bowl above the climb out of the gallery.
SPINE = [
    (0,188,1250), (8,284,1160), (11,320,1120), (15,198,1100),
    (21,122,1150), (32,166,1180), (39,65,1240), (49,108,1260),
    (54,255,1280), (62,198,1170), (71,292,1090), (74,278,1110),
    (82,432,1250), (89,246,1120), (95,325,1100), (100,273,1050),
    (111,152,1140), (120,184,1150), (125,296,1200), (131,317,1230),
    (135,365,1210), (143,241,1200), (150,376,1300), (156,202,1260),
    (163,171,1170), (167,121,1150), (170,174,1130), (176,250,1150),
    (185,302,1170), (190,268,1150), (195,417,1140), (207,229,1190),
    (218,151,1270), (224,320,1230), (226,298,1240), (230,431,1250),
    (234,348,1210), (242,425,1200), (250,276,1130), (260,159,1080),
    (268,210,1030), (274,131,1040), (281,219,1080), (284,330,1050),
    (288,303,1020), (290,391,1080), (294,206,1140), (301,289,1120),
    (306,249,1140), (311,392,1290), (319,221,1330), (326,309,1300),
    (333,362,1250), (337,318,1220), (345,261,1200), (353,148,1160),
    (358,224,1160), (360,188,1250),
]

# Shoreline buttresses. Third column is a set-back from the lake.
BLUFF = [
    (0,85,194), (5,93,245), (13,162,176), (18,151,184),
    (22,91,160), (32,49,187), (43,36,168), (49,116,203),
    (56,131,270), (67,187,210), (77,106,159), (82,100,144),
    (85,63,198), (91,83,143), (99,164,200), (108,105,204),
    (113,183,210), (119,152,170), (127,189,176), (140,111,183),
    (153,122,193), (160,159,186), (165,147,204), (171,78,230),
    (176,71,160), (186,98,114), (189,58,177), (199,109,223),
    (204,84,179), (210,131,171), (221,142,240), (231,107,235),
    (238,129,201), (242,92,158), (254,165,170), (260,113,195),
    (269,77,161), (274,66,150), (277,99,182), (286,124,191),
    (294,135,201), (304,74,168), (313,113,180), (319,92,230),
    (330,79,191), (336,135,193), (343,163,157), (348,144,194),
    (355,98,230), (360,85,194),
]

# Each strike line controls the extent and rake of an exposed granite sill.
# Positions are (azimuth, half-span in degrees, rise, foot, dip, beds).
# At the west end three of them overlap to form the steps of the hanging
# cirque. There are no sills across the sun gap, the eastern couloir or
# the snow fan below the chapel.
SILLS = [
    (357, 7, 52, .32, -.14, 1), (6, 5, 35, .23, .11, 1),
    (14, 9, 82, .33, .24, 2), (23, 3, 49, .20, .11, 1),
    (54, 6, 72, .29, -.11, 1), (68, 14, 101, .44, -.27, 2),
    (74, 6, 46, .48, .21, 1), (88, 6, 31, .25, -.08, 1),
    (100, 12, 103, .16, .09, 2), (109, 5, 71, .51, -.20, 1),
    (119, 9, 91, .55, .17, 1), (128, 12, 105, .33, -.09, 2),
    (151, 10, 76, .31, .19, 1), (163, 8, 84, .41, .12, 1),
    (177, 6, 62, .19, .04, 1), (194, 8, 50, .29, -.18, 1),
    (216, 13, 109, .31, -.12, 2), (229, 7, 56, .19, .10, 1),
    (246, 7, 96, .42, .04, 1), (251, 9, 112, .31, .18, 2),
    (263, 4, 57, .26, -.11, 1), (285, 12, 127, .46, -.20, 2),
    (290, 6, 51, .14, -.03, 1), (300, 11, 84, .27, -.18, 2),
    (306, 11, 53, .51, .10, 2), (325, 7, 41, .22, .03, 1),
    (337, 11, 92, .36, -.24, 2), (344, 7, 71, .24, -.06, 1),
]


def clamp(a):
    return min(1., max(0., a))


def blend(a, b, t):
    return a + t * (b-a)


def smooth(a, b, x):
    t = clamp((x-a)/(b-a))
    return t*t*(3-2*t)


def profile(marks, az, rounding):
    i = bisect_right(marks, (az, float("inf"))) - 1
    a, b = marks[i:i+2]
    t = (az-a[0]) / (b[0]-a[0])
    t = blend(t, smooth(0,1,t), rounding)
    return blend(a[1], b[1], t), blend(a[2], b[2], t)


def crags(sn, cs, scale, depth):
    # Cylindrical noise keeps ridges continuous across the northern meridian.
    return noise((sn*scale, cs*scale, depth), noise_basis='PERLIN_NEW')


def shore_ledge(theta, t, fold, dent):
    az = degrees(theta)
    rise = 0.
    for centre, width, height, foot, dip, beds in SILLS:
        u = ((az-centre+180) % 360 - 180) / width
        if abs(u) >= 1:
            continue
        edge = foot + dip*u + .057*fold + .023*dent
        p = t - edge
        face = smooth(0,.055,p)
        if beds == 2:
            face = .62*face + .38*smooth(.125,.154,p)
        outcrop = (1.-smooth(.055*beds,.53,p))*face
        rise += height*outcrop * (1.-smooth(.53,1,abs(u))) * (.93 + .11*fold + .054*dent)
    return rise


def contour(belt, marks, theta, t):
    # The bends of individual snow chutes follow their parent ridge rather
    # than meridians. Local strata transition from broad steps at the lake
    # to steep windward flutings along the two summit ridges.
    sn, cs = sin(theta), cos(theta)
    shore = ((sn/678)**4 + (cs/827)**4)**(-.25)
    shore += 19*crags(sn,cs,8,3) + 16*crags(sn,cs,26,3) + 6*crags(sn,cs,76,4)
    phase = theta + (1-t)*(.12*sin(4*theta+.3*belt)+.026*sin(11*theta+4))
    u, v = sin(phase), cos(phase)
    top, _ = profile(marks, degrees(phase) % 360, [.08,.24,.62][belt])
    # Flutes may twist laterally. The radial coordinate must remain monotone
    # so steep tongues keep their winding on the outside of a gully.
    _, r = profile(marks, degrees(theta) % 360, [.08,.24,.62][belt])
    if belt == 2:
        r += shore
    root = [1020, max(shore+20,782), shore][belt]
    r = max(root+80., r)
    if t > 1:
        return r+(t-1)*310, top*(2-t)-9, 0.
    # Interlocking gullies have increasingly fine creases toward the lake.
    # Give the folds different lengths and bank them in the prevailing wind.
    bowl = crags(u,v,13,belt*4+t*2.6)
    fold = crags(u,v,36,3+belt+t*2.4)
    dent = crags(u,v,86,5+belt+t*5.2)
    vein = crags(u,v,160,3+t*11)
    flute = 0.52-abs(fold*1.45+.31*dent)
    flake = 0.45-abs(dent*1.2+.47*vein)
    amplitude = [.92,.59,.20][belt]
    slope = t**[1.16,1.08,.84][belt]
    erosion = 1.-(1.-t)**3
    terrace = sin(slope*21 + 2.7*bowl + .9*fold)
    shoulder = (5.6 if belt==2 else 3.3)*terrace
    relief = (62*bowl + 96*flute + 30*flake + 9*vein) * amplitude
    y = top*slope + erosion*(relief*(.94-.73*t**7) + shoulder) - 9
    # Alias-free low-water line, even where an avalanche shoulder drops away.
    y = max(y, -9+14*t)
    if belt==2:
        y += 5*smooth(.14,.19,t)-5*smooth(.2,.45,t)
        y += shore_ledge(theta, t, fold, dent)
    rad = blend(root,r,t)
    return rad, y, flute+.32*flake


def paint(mesh, folds, region):
    # Colour is stored as glTF COLOR_0, linearized by Blender from sRGB.
    # A concave channel retains compacted ice even on steep rock. Exposed
    # teeth instead show cobalt granite through the snow line.
    attr = mesh.color_attributes.new(name="Glacier", type='BYTE_COLOR', domain='POINT')
    sunrise = Vector((.82,.73,.39)).normalized()
    for vertex in mesh.vertices:
        q = vertex.index
        x, z, y = vertex.co
        normal = vertex.normal
        l = normal.dot(sunrise)
        ridge = folds[q]
        band = region[q]
        wash = smooth(110,655,y)
        sun = smooth(.06,.96,l)*(.22+.78*wash)
        slope = normal.z
        grain = noise((x*.044,z*.033,y*.054),noise_basis='PERLIN_NEW')
        drift = smooth(.52,.67,slope-.27*ridge+.07*grain+.22*wash+.045*(band==2))
        packed = smooth(285,524,y)*smooth(-.26,.13,-ridge+.2*grain)
        drift = max(drift, .86*packed, .95*smooth(472,715,y))
        chipped = .1*sin(y*.24+3*grain)
        ao = .88 + .12*clamp(ridge+.64) + .035*grain
        depth = [.105,.045,.0][band]
        light = clamp((l+.22)*.77+chipped*.4)
        fringe = smooth(360,692,y)*smooth(-.55,.71,l)
        rim = smooth(433,720,y) * smooth(-.4,.34,normal.x)
        rock = (.147+.20*light+.24*sun, .225+.19*light+.075*sun, .355+.20*light+.03*sun)
        ice = (.59+.27*light+.34*sun+.48*rim, .711+.19*light-.063*fringe+.058*rim,
               .94+.06*light-.185*fringe-.119*rim)
        col = tuple(clamp(blend(blend(k,i,drift)*ao,air,depth)) for k,i,air in zip(rock,ice,(.70,.76,.95)))
        attr.data[q].color_srgb = (*col,1.)


def build():
    points, faces, grooves, belts = [], [], [], []
    for band, (marks, columns, rows) in enumerate(((CROWN,1008,40),(SPINE,840,35),(BLUFF,672,31))):
        offset = len(points)
        depths = [j/rows for j in range(rows+1)] + [1.11,1.40,2.0]
        for i in range(columns):
            a = tau*(i+.19*sin(i*11+band))/columns
            for index, depth in enumerate(depths):
                t = depth
                if 0 < t < 1:
                    t += .19*sin((i%columns)*12+index*2.5)/rows
                r,y,fold = contour(band,marks,a,t)
                points.append((CENTRE[0]+r*sin(a), -CENTRE[1]+r*cos(a), y))
                grooves.append(fold)
                belts.append(band)
        for i in range(columns):
            for j in range(len(depths)-1):
                a = offset + i*len(depths)+j
                b = offset + (i+1)%columns*len(depths)+j
                # Split the raising terraces along the lesser height difference.
                if abs(points[a][2]-points[b+1][2]) < abs(points[b][2]-points[a+1][2]):
                    faces.extend(((a,b,b+1),(a,b+1,a+1)))
                else:
                    faces.extend(((a,b,a+1),(b,b+1,a+1)))
    mesh = bpy.data.meshes.new("West Crown · Knife Edge · Shore")
    mesh.from_pydata(points, [], faces)
    mesh.update()
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.set_sharp_from_angle(angle=radians(39.))
    paint(mesh, grooves, belts)
    material = bpy.data.materials.new("Blue granite and rose snow")
    material.use_nodes = True
    material.use_backface_culling = True
    tree = material.node_tree
    paint_node = tree.nodes.new('ShaderNodeVertexColor')
    paint_node.layer_name = 'Glacier'
    bs = tree.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value = .85
    tree.links.new(paint_node.outputs['Color'], bs.inputs['Base Color'])
    mesh.materials.append(material)
    object_ = bpy.data.objects.new('Alps',mesh)
    bpy.context.collection.objects.link(object_)
    bpy.context.view_layer.objects.active = object_
    object_.select_set(True)
    return mesh


def route_tree():
    """Sample the game's actual cyclic cubic handles in horizontal projection."""
    source = (ROOT / "godot/regions/frost/path.gd").read_text(encoding="utf8")
    points = [Vector(tuple(map(float, xyz.split(',')))) for xyz in re.findall(r"Vector3\(([^)]+)\)", source)]
    controls = {int(i):Vector((0,0,-1) if name == "FORWARD" else (-1,0,0))
                for i,name in re.findall(r"(\d+):Vector3\.(\w+)", source)}
    n = len(points)
    tree = KDTree(n*160)
    def axis(i):
        incoming = points[i]-points[i-1]
        outgoing = points[(i+1)%n]-points[i]
        return controls.get(i,(incoming.normalized()+outgoing.normalized()).normalized())
    for i,a in enumerate(points):
        b = points[(i+1)%n]
        handle = (b-a).length*.34
        p,q = a+axis(i)*handle,b-axis((i+1)%n)*handle
        for j in range(160):
            t = j/160
            sample = (1-t)**3*a+3*(1-t)**2*t*p+3*(1-t)*t*t*q+t**3*b
            tree.insert((sample.x,0,sample.z),160*i+j)
    tree.balance()
    return tree


def validate():
    """Check the exported accessor bytes, not only the pre-export mesh."""
    binary = DEST.read_bytes()
    assert binary[:4]==b'glTF'
    size, = unpack_from("<I",binary,12)
    gltf = loads(binary[20:20+size])
    primitive, = gltf["meshes"][0]["primitives"]
    assert len(gltf["meshes"])==len(gltf["materials"])==1
    assert "COLOR_0" in primitive["attributes"]
    def data(slot):
        ac = gltf["accessors"][slot]
        view = gltf["bufferViews"][ac['bufferView']]
        pos = 28+size+ac.get("byteOffset",0)+view.get("byteOffset",0)
        fmt = {5125:"I",5123:"H",5126:"fff"}[ac['componentType']]
        stride = view.get("byteStride", {"I":4,"H":2,"fff":12}[fmt])
        return [unpack_from("<"+fmt,binary,pos+i*stride) for i in range(ac["count"])]
    points = data(primitive["attributes"]["POSITION"])
    idx = [k for k, in data(primitive["indices"])]
    bounds = [(round(min(a),3),round(max(a),3)) for a in zip(*points)]
    track = route_tree()
    clearance = min(track.find((x,0,z))[2] for x,y,z in points)
    inverted = 0
    draw = Counter()
    for i in range(0,len(idx),3):
        a,b,c = (points[k] for k in idx[i:i+3])
        if (b[2]-a[2])*(c[0]-a[0])-(b[0]-a[0])*(c[2]-a[2]) <= 0:
            inverted += 1
        draw[int(degrees(atan2(a[0]-70,-a[2]-380))%360//15)] += 1
    stats = dict(triangles=len(idx)//3,vertices=len(points),bounds_x_y_z=bounds,
                 inverted=inverted,clearance=round(clearance,2),azimuth_sectors=len(draw),
                 bytes=len(binary),materials=1)
    print("ALPS",stats,flush=True)
    (QA / "mesh.json").write_text(dumps(stats,indent=2),encoding="utf-8")
    assert len(idx)//3 <= 210000 and len(draw)==24
    assert inverted==0 and 550<=bounds[1][1]<=790
    assert clearance>247


def preview():
    # Isolated Cycles software view for checking the silhouette without Godot.
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 1
    scene.cycles.device = 'CPU'
    scene.cycles.use_denoising = False
    scene.render.resolution_percentage = 100
    scene.render.resolution_x = 1056
    scene.render.resolution_y = 594
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new("Alpine sky")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes['Background']
    bg.inputs[0].default_value = (.51,.63,.86,1.)
    bg.inputs[1].default_value = .96
    sun = bpy.data.lights.new("Early winter",type="SUN")
    sun.energy = 1.85
    sun.color = (1.,.74,.69)
    obj = bpy.data.objects.new("Carillon Light",sun)
    scene.collection.objects.link(obj)
    obj.rotation_euler = Vector((-.82,-.39,-.73)).to_track_quat('-Z','Y').to_euler()
    data = bpy.data.cameras.new("Survey")
    data.clip_end = 3400
    data.angle = radians(89)
    camera = bpy.data.objects.new("View",data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    for bearing, pos in ((0,(0,0,23)),(96,(300,670,232)),(235,(-230,0,80))):
        a = radians(bearing)
        camera.location = pos
        camera.rotation_euler = Vector((sin(a),cos(a),.18)).to_track_quat('-Z','Y').to_euler()
        scene.render.filepath = str(QA / f"bearing-{bearing:03}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    import sys
    bpy.ops.wm.read_factory_settings(use_empty=True)
    QA.mkdir(parents=True,exist_ok=True)
    DEST.parent.mkdir(parents=True,exist_ok=True)
    build()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"alps.blend"))
    result = bpy.ops.export_scene.gltf(filepath=str(DEST),export_format='GLB',export_yup=True,
                                       export_lights=False, export_cameras=False)
    assert result=={'FINISHED'}
    validate()
    if "preview" in sys.argv:
        preview()
