"""The east bank river and its broken curtain of white water."""

import math

import bpy
from mathutils import Vector


def smooth(a, b, x):
    t = max(0., min(1., (x-a)/(b-a)))
    return t*t*(3-2*t)


def mix_water(a, b, amount):
    return tuple(lo + (hi-lo)*amount for lo, hi in zip(a, b))


def foam_color(lane, reach):
    # Fold the teal body in large colour planes. White gathers at the brink
    # and tears off in tapered patches instead of striping each entire stream.
    bent = lane + .075*math.sin(3.1*reach+.45) + .035*math.sin(7*reach+2*lane)
    fold = .5 + .5*math.cos(7.1*bent + 1.4*reach)
    shade = .54*smooth(.20,.48,fold) + .26*smooth(.66,.83,fold)
    shade += .15*smooth(-1.,.1,lane) + .05*smooth(.50,.84,reach)
    water = mix_water((.010,.100,.143), (.035,.355,.305), shade)
    river = mix_water((.016,.138,.175), (.072,.342,.311), .25+.65*fold)
    water = mix_water(river,water,smooth(-.16,.07,reach))

    # A broken collar of pale water rolls over the lip. Each lobe falls to
    # a different depth, leaving windows of shaded water between the tongues.
    tongue = .022
    for center, width, length in ((-.78,.24,.18),(-.25,.14,.065),(.00,.28,.22),(.61,.17,.10),(.91,.13,.16)):
        tongue += length*math.exp(-((bent-center)/width)**2)
    edge = tongue + .011*math.sin(23*lane) + .007*math.sin(41*lane+1)
    collar = smooth(-.085,-.028,reach)*(1-smooth(edge-.025, edge+.008, reach))
    underlip = smooth(-.14,-.06,reach)*(1-smooth(edge+.026,edge+.10,reach))
    water = mix_water(water,(.253,.596,.510),.72*underlip)
    water = mix_water(water,(.72,.81,.665),collar*(.79+.13*fold))

    # Broken jade filaments lean along a handful of folds. Leave broad
    # areas of the curtain bare between the small groups of parallel marks.
    for center, start, length, width in ((-.85,.20,.12,.033),(-.79,.245,.060,.025),
            (-.56,.42,.12,.032),(-.51,.45,.067,.029),(-.28,.12,.055,.024),
            (.18,.34,.10,.031),(.24,.375,.055,.023),(.70,.48,.086,.035),
            (.75,.53,.072,.025),(.90,.17,.13,.030)):
        v = (reach-start)/length
        if 0 < v < 1:
            axis = center + .045*v - .028*math.sin(v*math.pi)
            taper = width * (1-.48*v)*smooth(0.,.16,v)*(1-smooth(.68,1.,v))
            mark = 1-smooth(.3*taper,taper+.015,abs(bent-axis))
            water = mix_water(water,(.17,.43,.40),mark*.42)
    rim = smooth(.89,.99,abs(lane))*(.45+.42*math.sin(reach*14+lane*2))
    water = mix_water(water,(.37,.63,.56),rim)
    # The sheet enters the cloud stratum well above its mesh foot. Let the
    # forks dissolve into the actual cloud and rock visible from each camera.
    mist_depth = reach + .024*math.sin(9*lane+.4) + .015*math.sin(18*lane)
    mist = smooth(.52,.83,mist_depth)
    water = mix_water(water,(.26,.31,.39), .57*mist)
    return (*water,1.-smooth(.55,.86,mist_depth))


def build_falls(terrain):
    inverse = terrain.matrix_world.inverted()
    down = inverse.to_3x3() @ Vector((0, 0, -1))

    def ground(xy):
        x, y = xy
        hit, local, _, _ = terrain.ray_cast(inverse @ Vector((x, y, 180)), down)
        if not hit:
            raise ValueError(f"Eastbank river missed the valley at {x:.2f}, {y:.2f}")
        return (terrain.matrix_world @ local).z

    # The shoulder beyond the windmill turns its rock face toward the flight.
    crest = Vector((41.6,139.))
    flow = Vector((-.88,-.48)).normalized()
    across = Vector((-flow.y,flow.x))
    source = -40.

    def channel(s, lane):
        # The river emerges from the foot of the inland escarpment, then
        # spreads over a shallow fan on its way to the edge of the meadow.
        bend = smooth(0,13,-s)*(-.59*s + 1.65*math.sin(.225*s))
        half_width = 1.8 + 5.65*smooth(source,0,s)
        half_width *= 1 + .045*math.sin(.31*s)
        return crest + flow*s + across*(bend + half_width*lane)

    lanes = [i/24 for i in range(-24,25)]
    head_rows, drop_rows = 67, 80
    # (lane, start of separation, half-width in metres). The two sides share
    # a vertex at the fork and then gradually diverge all the way to the bed.
    forks = ((15,.23,.62),(39,.38,.43))
    strands = [(i,False) for i in range(len(lanes))] + [(i,True) for i,_,_ in forks]
    streams = []
    for index, right_edge in strands:
        lane = lanes[index]
        # Find the local crest for each thread. A steep step with more than
        # four metres of fall beyond it is the bank, rather than a turf seam.
        for step in range(141):
            s = -11+.20*step
            z = ground(channel(s,lane))
            if z-ground(channel(s+.30,lane)) > .13 and z-ground(channel(s+4,lane)) > 4:
                break
        else:
            raise ValueError(f"No east-bank brink on river lane {lane:.2f}")
        lip = channel(s,lane)
        path = []
        for row in range(head_rows):
            u = row/(head_rows-1)
            xy = channel(source+(s-source)*u,lane)
            path.append((*xy,ground(xy)+.085))

        travel = 0.
        # Projecting rock ribs break the curtain into faster and slower
        # lobes. The water accelerates out of the lip before dropping free.
        lobe = .72*math.exp(-((lane+.52)/.23)**2) + math.exp(-((lane-.29)/.30)**2)
        for row in range(1,drop_rows+1):
            t = row/drop_rows
            depth = (z+42)*t**1.48
            water_z = z+.085-depth
            launch = (4.1+1.4*lobe)*(1-math.exp(-depth/4))
            ripple = .16*math.sin(19*lane+4*t) + .09*math.sin(38*lane-9*t)
            travel = max(travel, (.92+.13*lobe)*math.sqrt(depth)+launch+ripple*smooth(0,4,depth))
            spread = lane*(.4 + 2.35*t)*smooth(0,.6,t)
            fold = .13*t*math.sin(13*lane+9*t) + .16*lobe*math.sin(4.1*t)
            for joint,start,gap in forks:
                opened = smooth(start,.93,t)
                influence = math.exp(-((index-joint)/4.5)**2)
                right = index > joint or (index == joint and right_edge)
                sideways = gap if right else -gap
                fold += opened*influence*(sideways+.27*math.sin(6.5*t+joint))
            while travel < 45:
                xy = lip + across*(spread+fold) + flow*travel
                if ground(xy) < water_z-.075:
                    break
                travel += .17
            else:
                raise ValueError(f"No free waterfall face on lane {lane:.2f} at z={water_z:.2f}")
            path.append((*xy,water_z))
        streams.append(path)

    vertices, colors, faces, flow_uv = [], [], [], []
    for row in range(head_rows+drop_rows):
        reach = (row-head_rows+1)/drop_rows
        for i, lane in enumerate(lanes):
            vertices.append(streams[i][row])
            colors.extend(foam_color(lane,reach))
            flow_uv.append(((lane+1)*.5, 1-(.45+.55*reach)))
    fork_edges = {}
    for part,(i,start,_) in enumerate(forks):
        for row in range(head_rows,head_rows+drop_rows):
            reach = (row-head_rows+1)/drop_rows
            if reach > start:
                fork_edges[row,i] = len(vertices)
                vertices.append(streams[len(lanes)+part][row])
                colors.extend(foam_color(lanes[i],reach))
                flow_uv.append(flow_uv[row*len(lanes)+i])
    for row in range(1,head_rows+drop_rows):
        for i in range(1,len(lanes)):
            k = row*len(lanes)+i
            a = fork_edges.get((row-1,i-1),k-len(lanes)-1)
            b = fork_edges.get((row,i-1),k-1)
            faces.append((a,b,k,k-len(lanes)))

    mesh = bpy.data.meshes.new("Eastbank river and waterfall")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    # glTF flips the vertical UV. In the browser, V=.45 is the brink and V=1 the foot.
    uv = mesh.uv_layers.new(name="River flow")
    uv.data.foreach_set("uv", [value for loop in mesh.loops for value in flow_uv[loop.vertex_index]])
    paint = mesh.color_attributes.new(name="Water",type="BYTE_COLOR",domain="POINT")
    paint.data.foreach_set("color",colors)
    mesh.color_attributes.active_color = paint
    for face in mesh.polygons:
        face.use_smooth = True
    mat = bpy.data.materials.new("Eastbank aerated water")
    mat.diffuse_color = (.038,.26,.27,1.)
    mat.use_nodes = True
    mat.surface_render_method = "BLENDED"
    shader = mat.node_tree.nodes.get("Principled BSDF")
    dye = mat.node_tree.nodes.new("ShaderNodeVertexColor")
    dye.layer_name = paint.name
    mat.node_tree.links.new(dye.outputs["Color"],shader.inputs["Base Color"])
    mat.node_tree.links.new(dye.outputs["Alpha"],shader.inputs["Alpha"])
    shader.inputs["Roughness"].default_value = .82
    shader.inputs["Specular IOR Level"].default_value = .24
    shader.inputs["Emission Color"].default_value = (.024,.16,.19,1.)
    shader.inputs["Emission Strength"].default_value = .12
    mesh.materials.append(mat)
    falls = bpy.data.objects.new("Eastbank falls",mesh)
    bpy.context.collection.objects.link(falls)
    return falls
