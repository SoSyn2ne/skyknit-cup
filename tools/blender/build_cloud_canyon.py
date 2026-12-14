"""Build the original cloud canyon kit, its ten-second flight and Blender still.

blender -b --python-exit-code 1 --python tools/blender/build_cloud_canyon.py
"""
import json
import math
import random
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector, noise

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cloud_canyon_rock import build_cliff, build_undercroft
from cloud_canyon_arch import build_arch
from cloud_canyon_falls import build_falls
from cloud_canyon_flight import animate_flight
from cloud_canyon_grove import build_grove
from cloud_canyon_landing import build_landing
from cloud_canyon_mill import dress_mill
from cloud_canyon_post_asset import make_posthouse_asset
from cloud_canyon_valley import build_valley
from cloud_canyon_village import build_village, room_for_plant
from cloud_canyon_village_export import export_village
from cloud_canyon_village_grading import grade_village_sites

ROOT = HERE.parents[1]
SOURCE = ROOT / "assets/source/art-v2"
OUTPUT = ROOT / "artifacts/art-v2"
FRAMES = 240
TAU = math.tau


def mesh_object(name, vertices, faces, material):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(material)
    return obj


def pigment(name, color, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    mat.diffuse_color = (*color, 1)
    shader = mat.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = .82
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = glow
    return mat


def place(template, name, position, scale=(1, 1, 1), turn=0):
    instance = bpy.data.objects.new(name, template.data)
    bpy.context.collection.objects.link(instance)
    instance.location = position
    instance.scale = scale
    instance.rotation_euler.z = math.radians(turn)
    return instance


def append_objects(file, names):
    with bpy.data.libraries.load(str(SOURCE / file), link=False) as (available, selected):
        selected.objects = [name for name in available.objects if names(name)]
    for obj in selected.objects:
        bpy.context.collection.objects.link(obj)
    return {obj.name: obj for obj in selected.objects}


def gradient(a, b, t):
    t = max(0., min(1., t))
    return tuple(x + (y-x)*t for x,y in zip(a,b))


def painted_landscape(name, verts, faces, colors, mat, smooth):
    obj = mesh_object(name, verts, faces, mat)
    paint = obj.data.color_attributes.new(name="HorizonColor", type="BYTE_COLOR", domain="POINT")
    for vertex, color in zip(paint.data, colors):
        vertex.color = (*color, 1)
    obj.data.color_attributes.active_color = paint
    for face in obj.data.polygons:
        face.use_smooth = smooth
    return obj


def sky_paint(name):
    mat = pigment(name, (1,1,1))
    color = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "HorizonColor"
    surface = mat.node_tree.nodes.get("Principled BSDF")
    mat.node_tree.links.new(color.outputs["Color"], surface.inputs["Base Color"])
    return mat


def cloud_material():
    # High cirrus/cumulus banks use low-contrast nacre against the sky. The
    # frayed boundary and shaded lobe interiors are baked into a single atlas.
    w, h = 256, 96
    img = bpy.data.images.new("CanyonCloudBank.png", width=w, height=h, alpha=True)
    pixels = []
    lobes = [(-.66,-.11,.32,.23),(-.46,-.04,.25,.35),(-.28,.10,.24,.45),
             (-.03,.13,.26,.55),(.16,.10,.24,.37),(.39,-.06,.29,.27),(.62,-.13,.27,.18)]
    for iy in range(h):
        y = (iy+.5)*2/h-1
        for ix in range(w):
            x = (ix+.5)*2/w-1
            grain = noise.fractal(Vector((x*5.1,y*2.4,.7)), 1.0, 2.0, 4)
            contours = [1-math.hypot((x-cx)/rx,(y-cy)/ry) for cx,cy,rx,ry in lobes]
            edge = max(contours)
            alpha = max(0.,min(1.,(edge + grain*.23 + .045)*2.45))
            alpha *= max(0.,min(1.,(y+.48)*3.1))
            light = max(0.,min(1., .49+y*.68+grain*.21+math.sqrt(max(edge,0))*.23))
            colr = gradient((.61,.63,.76),(.97,.90,.76),light)
            pixels.extend((*colr,alpha*.75))
    img.pixels.foreach_set(pixels)
    img.pack()
    mat = pigment("High cloud pearls", (.90,.92,.94))
    shader = mat.node_tree.nodes.get("Principled BSDF")
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.image = img
    mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Base Color"])
    mat.node_tree.links.new(tex.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = .33
    mat.node_tree.links.new(tex.outputs["Alpha"], shader.inputs["Alpha"])
    mat.surface_render_method = "BLENDED"
    mat.use_backface_culling = False
    return mat


def cloud_sea():
    # One continuous, opaque shaded surface. Columns cluster near the flight
    # corridor and the far edge disappears behind the mountain foothills.
    cols, rows = 110, 78
    verts, faces, colors = [], [], []
    rng = random.Random(903)
    lobes = []
    for cy in range(-55,390,23):
        for cx in range(-250,251,25):
            lobes.append((cx+rng.uniform(-11,11),cy+rng.uniform(-10,10),
                          rng.uniform(16,30),rng.uniform(13,25),rng.uniform(5,15)))
    for j in range(rows+1):
        t = j/rows
        y = -60 + 514*t**1.38
        nearby = [lobe for lobe in lobes if abs(lobe[1]-y)<50]
        for i in range(cols+1):
            u = 2*i/cols - 1
            x = 52*u + 278*u*abs(u)**1.6
            rolling = noise.noise(Vector((x*.034, y*.03,.13)))
            tuft = noise.noise(Vector((x*.102, y*.094,.71)))
            wind = 3.1*math.sin(y*.041+x*.026) + 2.6*math.sin(x*.055-y*.027+.7)
            # Broad lit layers give the waterfall and the dark walls a soft base.
            cap = 0.
            for cx,cy,rx,ry,h in nearby:
                d = ((x-cx)/rx)**2 + ((y-cy)/ry)**2
                if d < 1:
                    cap = max(cap,h*(1-d)**.72)
            z = -30 + .80*wind + 3.8*rolling + 1.1*tuft + .76*cap
            verts.append((x,y,z))
            lit = .55 + .042*(z+25) + .14*rolling + .06*tuft
            colr = gradient((.215,.255,.414),(.66,.62,.677),lit)
            colors.append(gradient(colr,(.85,.69,.63),max(0.,lit-.68)*.56))
            if i and j:
                k = len(verts)-1
                faces.append((k-cols-2,k-cols-1,k,k-1))
    obj = painted_landscape("Rolling cloud sea",verts,faces,colors,sky_paint("Cloud sea nacre"),True)
    obj.visible_shadow = False


def atmosphere():
    cloud_sea()
    cloud = mesh_object("High cloud wisp", [(-1,0,-.5),(1,0,-.5),(1,0,.5),(-1,0,.5)],
                        [(0,1,2,3)], cloud_material())
    uv = cloud.data.uv_layers.new(name="Cloud UV")
    for entry, corner in zip(uv.data, ((0,0),(1,0),(1,1),(0,1))):
        entry.uv = corner
    layout = [((-122,204,52),(49,1,11)),((93,223,57),(57,1,13)),
              ((155,272,86),(41,1,9)),((-59,207,47),(18,1,5)),
              ((-201,269,78),(57,1,15)),((35,287,70),(37,1,6))]
    for i,(loc,scale) in enumerate(layout):
        obj = cloud if i == 0 else place(cloud,"High cloud bank",loc,scale)
        obj.location, obj.scale = loc, scale
        obj.visible_shadow = False


def terrain_point(terrain, x, y):
    # The terrain mesh uses world coordinates. Sample the exported triangles,
    # including their interpolation between the height-field grid points.
    hit, point, normal, _ = terrain.ray_cast(Vector((x, y, 200)), Vector((0, 0, -1)))
    if not hit:
        raise ValueError(f"No valley surface under ({x}, {y})")
    return point.z, normal.z


def trees(terrain):
    wood = pigment("Cypress trunks", (.12,.085,.058))
    leaf = pigment("Cypress needles", (.048,.103,.083))
    tip = pigment("Cypress sunward needles", (.096,.164,.098))
    vertices, faces, slots = [], [], []
    rng = random.Random(58)
    for cx, cy, count in ((-48,32,18), (48,52,12), (36,85,11), (-40,125,16),
                           (-63,153,24), (60,172,27), (77,146,22)):
        for _ in range(count):
            x, y = rng.gauss(cx,6), rng.gauss(cy,8)
            if (15 < x < 41 and 69 < y < 92) or not room_for_plant(x,y,1.4):
                continue
            z, up = terrain_point(terrain,x,y)
            if up < .68 or z < -6:
                continue
            h, angle = rng.uniform(1.8,4.4), rng.uniform(0,TAU)
            for j,(lo,hi,r,slot) in enumerate(((0,.76,.035,0),(.17,.76,.18,1),(.42,1,.12,2))):
                start = len(vertices)
                for k in range(7):
                    a = TAU*k/7 + angle + j*.85
                    radius = h*r*rng.uniform(.80,1.17)
                    vertices.append((x+radius*math.cos(a),y+radius*math.sin(a),z+h*(lo+rng.uniform(-.07,.04))))
                vertices.append((x+h*.09*hi,y,z+h*hi))
                for k in range(7):
                    faces.append((start+k,start+(k+1)%7,start+7))
                    slots.append(slot)
    obj = mesh_object("Cypresses on the valley slopes", vertices, faces, wood)
    obj.data.materials.append(leaf)
    obj.data.materials.append(tip)
    for poly, slot in zip(obj.data.polygons, slots):
        poly.material_index = slot


def curve(name, points, radius, mat):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions, data.resolution_u = "3D", 8
    data.bevel_depth, data.bevel_resolution = radius, 1
    spline = data.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for bez, point in zip(spline.bezier_points, points):
        bez.co = point
        bez.handle_left_type = bez.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name,data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)
    return obj


def course():
    center = (10,105,21)
    gold = pigment("Sunlit gate enamel", (1,.58,.065), .58)
    bronze = pigment("Gate copper edge", (.34,.13,.035))
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=8,location=center,
                                    rotation=(math.pi/2,0,0),major_radius=5.1,minor_radius=.32)
    gate = bpy.context.object
    gate.name = "FlightGate"
    gate.data.materials.append(gold)
    bpy.ops.mesh.primitive_torus_add(major_segments=96,minor_segments=6,location=(10,105.09,21),
                                    rotation=(math.pi/2,0,0),major_radius=5.55,minor_radius=.12)
    bpy.context.object.name = "FlightGate outer rim"
    bpy.context.object.data.materials.append(bronze)
    bpy.ops.object.select_all(action="DESELECT")
    thread = pigment("Wind silk", (.53,.88,.77), .45)
    for sign in (-1,1):
        points = [(x+sign*w,y,z) for x,y,z,w in
                  ((-5,-8,14,2.8),(-2,16,16.5,3.2),(4,42,17.8,3.0),(8,68,17.3,3.2),(10,103,17.5,3.4))]
        curve("Wind silk " + str(sign),points,.054,thread)


def pennants(ruin):
    canvas = pigment("Verdigris woven pennants", (.025,.22,.19))
    hem = pigment("Sun-thread hems", (.76,.44,.105))
    # Brackets on the piers hold two differently worn pieces of cloth.
    for side, width, length in ((-1,1.08,5.65),(1,.86,3.8)):
        center = side * 8.05
        vertices, faces, slots = [], [], []
        for row in range(17):
            t = row/16
            for column in range(5):
                u = column/4
                vertices.append((center + width*(u-.5) + t*(.6*t+.09*math.sin(7*t+u)),
                                 -2.44 - .45*t - .23*math.sin(7*t+u)*t,
                                 11.50 - t*length + t**6*.75*abs(2*u-1)))
                if row and column:
                    k = row*5+column
                    faces.append((k-6,k-5,k,k-1))
                    slots.append(1 if row in (2,14) else 0)
        cloth = mesh_object("Remnant of a wind banner",vertices,faces,canvas)
        cloth.data.materials.append(hem)
        cloth.parent = ruin
        for face,slot in zip(cloth.data.polygons,slots):
            face.material_index = slot
            face.use_smooth = True


def landscape(arch, posthouse):
    terrain = build_valley()
    bpy.context.view_layer.update()
    grade_village_sites(terrain)
    trees(terrain)
    build_grove(terrain, terrain_point, room_for_plant)
    ruin = place(arch,"Westwind ruined arch",(-22,120,0),(1.49,)*3,-9)
    bpy.context.view_layer.update()
    feet = [ruin.matrix_world @ Vector((side*8.05,0,0)) for side in (-1,1)]
    ruin.location.z = min(terrain_point(terrain,p.x,p.y)[0] for p in feet) - .12
    pennants(ruin)
    build_falls(terrain)
    mill_z, _ = terrain_point(terrain,30,80)
    mill = append_objects("hub-v2.blend", lambda name: name in {"WindmillTower","WindmillRotor"})
    for name,obj in mill.items():
        obj.parent = None
        obj.scale = (.39,)*3
        obj.location = (30,80,mill_z + (14*.39 if name=="WindmillRotor" else 0))
    def ground(x, y):
        return terrain_point(terrain,x,y)[0]
    build_landing(terrain, ground, posthouse)
    dress_mill(mill["WindmillTower"],mill["WindmillRotor"],ground)
    build_village(terrain, ground)
    return mill["WindmillRotor"]


def flight(scene, rotor):
    objects = append_objects("dragon-v2.blend", lambda n: n=="DragonRoot" or n.startswith(("Dragon_","WingRig","JawRig","EyeRig","TailRig","HeadRig","LegRig")))
    dragon = objects["DragonRoot"]
    dragon.scale = (.39,)*3
    camera_data = bpy.data.cameras.new("CanyonCamera")
    cam = bpy.data.objects.new("CanyonCamera", camera_data)
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    camera_data.lens, camera_data.clip_end = 24, 850
    animate_flight(objects, cam, rotor, FRAMES, scene.render.fps)


def lighting(scene):
    sky = bpy.data.worlds.new("Last light over the mill")
    scene.world = sky
    sky.use_nodes = True
    nodes, links = sky.node_tree.nodes, sky.node_tree.links
    tex = nodes.new("ShaderNodeTexCoord")
    sep = nodes.new("ShaderNodeSeparateXYZ")
    links.new(tex.outputs["Generated"],sep.inputs[0])
    scale = nodes.new("ShaderNodeMapRange")
    scale.inputs["From Min"].default_value, scale.inputs["From Max"].default_value = -.35,.44
    links.new(sep.outputs["Z"],scale.inputs["Value"])
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    for index,(p,c) in enumerate(((0,(.18,.19,.32)),(.43,(.77,.405,.34)),
                                   (.61,(.28,.28,.46)),(1,(.067,.123,.26)))):
        stop = ramp.color_ramp.elements[0] if index==0 else ramp.color_ramp.elements.new(p)
        stop.color = (*c,1)
    links.new(scale.outputs[0],ramp.inputs[0])
    links.new(ramp.outputs[0],nodes["Background"].inputs["Color"])
    nodes["Background"].inputs["Strength"].default_value = .66
    bpy.ops.object.light_add(type="SUN", location=(-65,-38,90))
    sun = bpy.context.object
    sun.name = "Apricot evening sun"
    sun.rotation_euler = Vector((.75,.48,-.92)).to_track_quat("-Z","Y").to_euler()
    sun.data.energy, sun.data.angle, sun.data.color = 2.0,.14,(1,.72,.55)
    scene.render.engine = "CYCLES"
    scene.cycles.samples, scene.cycles.use_denoising = 8, True
    scene.render.resolution_x, scene.render.resolution_y = 1440,810
    scene.render.resolution_percentage = 100
    scene.view_settings.look = "AgX - Medium High Contrast"
    layer = scene.view_layers[0]
    layer.use_pass_mist = layer.use_pass_z = True
    sky.mist_settings.start, sky.mist_settings.depth, sky.mist_settings.falloff = 65,400,"LINEAR"
    scene.use_nodes = True
    comp = scene.node_tree
    src = comp.nodes.get("Render Layers")
    solid = comp.nodes.new("CompositorNodeMath")
    solid.operation = "LESS_THAN"
    solid.inputs[1].default_value = 800
    comp.links.new(src.outputs["Depth"],solid.inputs[0])
    factor = comp.nodes.new("CompositorNodeMath")
    factor.operation = "MULTIPLY"
    comp.links.new(src.outputs["Mist"],factor.inputs[0])
    comp.links.new(solid.outputs[0],factor.inputs[1])
    mix = comp.nodes.new("CompositorNodeMixRGB")
    mix.inputs[2].default_value = (.36,.28,.44,1)
    comp.links.new(factor.outputs[0],mix.inputs[0])
    comp.links.new(src.outputs["Image"],mix.inputs[1])
    comp.links.new(mix.outputs[0],comp.nodes["Composite"].inputs[0])


def glb_summary(path):
    raw = path.read_bytes()
    magic, version, size, length, kind = struct.unpack_from("<4sIII4s",raw)
    assert (magic,version,size,kind) == (b"glTF",2,len(raw),b"JSON")
    doc = json.loads(raw[20:20+length])
    triangles = sum(doc["accessors"][p["indices"]]["count"]//3
                    for mesh in doc["meshes"] for p in mesh["primitives"])
    return doc, {"file":path.name,"bytes":len(raw),"meshes":len(doc["meshes"]),
                 "unique_mesh_triangles":triangles}


def kit_camera(kit, masters):
    # Keep each native asset upright and put its silhouette on the same eye line.
    for obj,z in zip(masters,(12,16,-12)):
        obj.location.z = z
    kit.world = bpy.data.worlds.new("Kit studio")
    kit.world.use_nodes = True
    kit.world.node_tree.nodes["Background"].inputs["Color"].default_value = (.32,.43,.49,1)
    kit.world.node_tree.nodes["Background"].inputs["Strength"].default_value = .78
    light = bpy.data.lights.new("Kit softbox","SUN")
    light.energy, light.angle, light.color = 2.9,.23,(1,.87,.70)
    sun = bpy.data.objects.new("Kit softbox",light)
    kit.collection.objects.link(sun)
    sun.rotation_euler = Vector((.45,.55,-.85)).to_track_quat("-Z","Y").to_euler()
    lens = bpy.data.cameras.new("Module lineup")
    lens.type, lens.ortho_scale, lens.clip_end = "ORTHO",99,400
    cam = bpy.data.objects.new("Module lineup",lens)
    kit.collection.objects.link(cam)
    cam.location = (14,-110,31)
    cam.rotation_euler = (-cam.location).to_track_quat("-Z","Y").to_euler()
    kit.camera = cam
    kit.render.engine = "CYCLES"
    kit.cycles.samples, kit.cycles.use_denoising = 6,True
    kit.render.resolution_x,kit.render.resolution_y,kit.render.resolution_percentage = 1440,680,100
    kit.render.filepath = "//../../../artifacts/art-v2/canyon-kit.png"


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.name = "Cloud Canyon Flight"
    scene.frame_start, scene.frame_end, scene.render.fps = 0,FRAMES,24
    kit_dir = OUTPUT / "canyon-kit"
    kit_dir.mkdir(exist_ok=True, parents=True)
    masters = [build_cliff(),build_undercroft(),build_arch()]
    kit = bpy.data.scenes.new("Canyon Asset Library")
    modules = []
    for index,(obj,slug) in enumerate(zip(masters, ("cliff-wall","hanging-island","ruined-arch"))):
        obj.asset_mark()
        obj.asset_data.description = "Cloud canyon / project-authored / " + slug
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.ops.export_scene.gltf(filepath=str(kit_dir/(slug+".glb")),use_selection=True,
                                  use_active_scene=True,export_animations=False)
        module, summary = glb_summary(kit_dir/(slug+".glb"))
        assert len(module["scenes"]) == len(module["nodes"]) == len(module["meshes"]) == 1
        assert "COLOR_0" in module["meshes"][0]["primitives"][0]["attributes"]
        modules.append(summary)
        for coll in list(obj.users_collection):
            coll.objects.unlink(obj)
        kit.collection.objects.link(obj)
        obj.location.x = (index-1)*32
    posthouse = make_posthouse_asset()
    bpy.ops.object.select_all(action="DESELECT")
    posthouse.select_set(True)
    asset_file = kit_dir / "dragon-airmail-posthouse.glb"
    bpy.ops.export_scene.gltf(filepath=str(asset_file), use_selection=True, use_active_scene=True,
                              export_extras=True, export_animation_mode="SCENE", export_frame_range=True)
    asset_doc, asset_report = glb_summary(asset_file)
    groups = {"Posthouse " + part for part in ("body", "roof", "awning", "deck")}
    assert groups <= {node["name"] for node in asset_doc["nodes"]} and "cameras" not in asset_doc
    modules.append(asset_report)
    rotor = landscape(masters[2], posthouse)
    atmosphere()
    course()
    flight(scene,rotor)
    lighting(scene)
    scene["license"] = "project-authored"
    scene["duration_seconds"] = 10
    scene.frame_set(0)
    glb = OUTPUT / "cloud-canyon.glb"
    bpy.ops.export_scene.gltf(filepath=str(glb),use_active_scene=True,export_cameras=True,
        export_lights=False,export_extras=True,export_animation_mode="SCENE",export_frame_range=True,
        export_frame_step=1,export_force_sampling=True)
    doc, scene_report = glb_summary(glb)
    assert len(doc["scenes"])==1 and len(doc["cameras"])==1 and doc["animations"]
    exported = {node["name"] for node in doc["nodes"]}
    dwelling_meshes = [node["mesh"] for node in doc["nodes"] if node["name"].startswith("Village house ")]
    assert len(dwelling_meshes) == 9 and len(set(dwelling_meshes)) == 3
    assert {"Village square", "Village lanes and market paving", "Village terrace stair and kitchen gardens"} <= exported
    assert {"CanyonCamera","DragonRoot","FlightGate","Eastbank falls","Mill landing",
            "Dragon airmail posthouse"} | groups <= exported
    assert "Westwind falls" not in exported
    valley = next(node for node in doc["nodes"] if node["name"] == "Continuous canyon valley")
    surface, = doc["meshes"][valley["mesh"]]["primitives"]
    assert "COLOR_0" in surface["attributes"]
    seconds = max(doc["accessors"][s["input"]]["max"][0] for a in doc["animations"] for s in a["samplers"])
    assert abs(seconds-10) < 1e-4
    village_file = kit_dir/"windmill-village.glb"
    export_village(scene,village_file)
    village_doc, village_report = glb_summary(village_file)
    village_nodes = {node["name"] for node in village_doc["nodes"]}
    assert {"Village house 09","Village square","Village cut bank","WindmillRotor"} <= village_nodes
    assert not {"DragonRoot","FlightGate","CanyonCamera"} & village_nodes
    modules.append(village_report)
    report = {"license":"project-authored","blender":bpy.app.version_string,"duration_seconds":seconds,
              "modules":modules,"scene":scene_report}
    (OUTPUT/"canyon-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    kit_camera(kit, masters)
    scene.frame_set(90)
    scene.render.filepath = "//../../../artifacts/art-v2/cloud-canyon.png"
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
            area.spaces.active.shading.type = "MATERIAL"
            area.spaces.active.shading.use_scene_world = True
            area.spaces.active.shading.use_scene_lights = True
            area.spaces.active.overlay.show_overlays = False
    bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/"cloud-canyon.blend"),compress=True)
    if "--skip-stills" not in sys.argv:
        bpy.ops.render.render(write_still=True)
        bpy.ops.render.render(scene=kit.name,write_still=True)
    print(f"Canyon complete: {glb.stat().st_size} bytes, {len(doc['meshes'])} shared meshes.")


if __name__ == "__main__":
    main()
