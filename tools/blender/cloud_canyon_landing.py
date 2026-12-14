"""The cliffside freight landing, mill yard and two limewashed outbuildings."""

import math

import bpy

from cloud_canyon_carpentry import (
    CANVAS, ENDGRAIN, IRON, WOOD, block, build_beacon, build_buildings, deck_freight, timber,
)
from cloud_canyon_rock import RockMesh, tone


def clip_to_footprint(face, outline):
    """Clip a 3D terrain face against the CCW edges of a path segment in XY."""
    for a, b in zip(outline, outline[1:]+outline[:1]):
        if not face:
            break
        dx, dy = b[0]-a[0], b[1]-a[1]
        def side(p):
            return dx*(p.y-a[1])-dy*(p.x-a[0])
        clipped = []
        previous = face[-1]
        before = side(previous)
        for point in face:
            after = side(point)
            if before*after < 0:
                clipped.append(previous.lerp(point, before/(before-after)))
            if after >= 0:
                clipped.append(point)
            previous, before = point, after
        face = clipped
    return face


def path(mesh, points, terrain, shade):
    """Cut the winding path out of the rendered terrain triangles, just above the grass."""
    rows = []
    for (x,y,w),(ex,ey,ew) in zip(points,points[1:]):
        length = math.hypot(ex-x,ey-y)
        steps = max(1,math.ceil(length/1.15))
        for j in range(steps):
            t = j/steps
            rows.append((x+(ex-x)*t,y+(ey-y)*t,w+(ew-w)*t))
    rows.append(points[-1])
    footprints = []
    previous = None
    for i,(x,y,width) in enumerate(rows):
        px,py,_ = rows[max(0,i-1)]
        nx,ny,_ = rows[min(len(rows)-1,i+1)]
        heading = math.atan2(ny-py,nx-px)
        cross = (-math.sin(heading),math.cos(heading))
        row = []
        for sign in (-1,1):
            spread = sign*(width+.09*math.sin(i*.79+sign))
            sx,sy = x+spread*cross[0],y+spread*cross[1]
            row.append((sx,sy))
        if previous:
            footprints.append([previous[0],row[0],row[1],previous[1]])
        previous = row

    def xy_bounds(points):
        return (min(p[0] for p in points), max(p[0] for p in points),
                min(p[1] for p in points), max(p[1] for p in points))

    def overlap(a, b):
        return a[0] <= b[1] and b[0] <= a[1] and a[2] <= b[3] and b[2] <= a[3]

    whole = xy_bounds([p for segment in footprints for p in segment])
    sections = [(xy_bounds(section),section) for section in footprints]
    terrain.data.calc_loop_triangles()
    verts = terrain.data.vertices
    for tri in terrain.data.loop_triangles:
        if tri.normal.z <= 0:
            continue
        triangle = [verts[i].co for i in tri.vertices]
        bounds = xy_bounds(triangle)
        if not overlap(bounds, whole):
            continue
        for box, section in sections:
            if not overlap(bounds, box):
                continue
            face = clip_to_footprint(triangle, section)
            if len(face) >= 3 and sum((p.x-q.x)*(p.y+q.y) for p,q in zip(face,face[1:]+face[:1])) > .000001:
                mesh.face(mesh.ring([(p.x,p.y,p.z+.045) for p in face]), shade)


def place_posthouse(posthouse, ground):
    # The left-hand stair meets the end of the cartway. Use the high end of
    # the bottom tread to set the floor datum on this sloping approach.
    x, y, angle = 47.6, 75.0, math.radians(-12)
    cos, sin = math.cos(angle), math.sin(angle)
    stair_heights = [ground(x-6.60*cos-v*sin, y-6.60*sin+v*cos) for v in (-5.87, -4.21)]
    z = max(stair_heights) + .75
    posthouse.location = (x,y,z)
    posthouse.rotation_euler.z = angle

    # This cut-stone footing belongs to the site. The portable house can
    # still sit flush on a level floor when its collection is reused.
    footing = RockMesh()
    stone = (.292, .264, .237)
    for row in range(4):
        width, depth = 4.88-row*.027, 3.21-row*.025
        base = -1.55+row*.397
        block(footing, 0, 0, base, width-.06, depth-.06, .40, tone(stone,.76))
        for side in (-1,1):
            ends = [-width/2, -1.05, .61, width/2] if row%2 else [-width/2, -.28, 1.47, width/2]
            for i,(a,b) in enumerate(zip(ends, ends[1:])):
                block(footing, (a+b)/2, side*(depth-.10)/2, base+.012, b-a-.035, .10, .37,
                      tone(stone,.95+.13*math.sin(3*i+row)))
            for i in range(2):
                block(footing, side*(width-.10)/2, (i-.5)*(depth-.20)/2, base+.012,
                      .10,(depth-.20)/2-.032, .37, tone(stone,.96+.09*((row+i)%2)))
    support = footing.finish("Posthouse site foundation")
    support.location = posthouse.location
    support.rotation_euler.z = angle


def build_landing(terrain, ground, posthouse):
    anchor = bpy.data.objects.new("Mill landing", None)
    bpy.context.collection.objects.link(anchor)
    deck_z = ground(21.8,77)+.58
    anchor.location = (20,77,deck_z)
    bpy.context.view_layer.update()
    yard = RockMesh()
    path(yard, [(21.6,77,1.7),(24.5,76,1.8),(28.6,73.1,2.05),(32.3,69.8,2.1),
                (35.8,68.9,1.7),(39.3,71.3,1.2),(42,76,.85)], terrain, (.48,.38,.235))
    path(yard, [(25.0,76.8,1.22),(25.4,80.6,1.26),(26.5,82.6,1.30),(26.5,85.6,1.45)], terrain, (.48,.38,.235))

    # Deck boards run across the flight-facing rim. Long beams brace back into
    # the rock several metres below the planks, keeping the overhang believable.
    site = RockMesh()
    for i in range(25):
        x = 14.6+.36*i
        block(site,x,77,deck_z-.23,.353,4.50+.075*math.sin(i*2),.23,tone(WOOD,1.14+.09*math.sin(i*3)))
    for y in (75.1,78.9):
        timber(site,(14.52,y,deck_z-.42),(23.5,y,deck_z-.42),.29,.37)
        timber(site,(14.85,y,deck_z-.52),(18.8,y,deck_z-4.65),.31,.35)
        block(site,17.7,y,deck_z-4.8,.34,.36,4.35,ENDGRAIN)
        for x in (14.75,17.2,19.7):
            block(site,x,y,deck_z-.28,.16,.17,1.36,WOOD)
        timber(site,(14.65,y,deck_z+.91),(19.8,y,deck_z+.91),.13,.14)
    # Load handling derrick with triangular jib, pulley tackle and crated load.
    bx, by = 18.55,77.9
    block(site,bx,by,deck_z,.47,.48,4.56,WOOD)
    block(site,bx,by,deck_z+.22,.57,.58,.22,IRON)
    timber(site,(bx,by,deck_z+4.25),(14.04,by-.37,deck_z+4.92),.29,.31)
    timber(site,(bx,by,deck_z+1.65),(14.56,by-.33,deck_z+4.69),.20,.21)
    timber(site,(14.22,by-.36,deck_z+4.75),(14.22,by-.36,deck_z+1.81),.085,.085,ENDGRAIN)
    block(site,14.22,by-.36,deck_z+1.49,.40,.23,.34,IRON)
    for x,y,size in ((17.13,76.30,.88),(18.09,76.25,.93),(17.99,76.29,.68),(20.54,78.32,.95)):
        z = deck_z + (.93 if size == .68 else .01)
        block(site,x,y,z,size,size,size, (.395,.237,.112))
        for dx in (-.38,.38):
            block(site,x+dx*size,y,z-.012,.085,size+.045,size+.044,WOOD)
        timber(site,(x-size*.44,y-size*.51,z+.06),(x+size*.44,y-size*.51,z+size-.06),.09,.07)
    # One large forked wind pennant marks the landing from the gorge.
    px, py = 21.6,78.7
    block(site,px,py,deck_z,.14,.14,5.25,WOOD)
    pennant = [(px,py,deck_z+5.16),(px+1.24,py+.08,deck_z+5.05),(px+2.76,py+.27,deck_z+4.94),
               (px+2.17,py+.18,deck_z+4.67),(px+2.59,py+.22,deck_z+4.42),
               (px+.98,py+.11,deck_z+4.48),(px,py,deck_z+4.36)]
    site.face(site.ring(pennant), CANVAS)

    deck_freight(site, deck_z)
    beacon = build_beacon(site, deck_z)
    children = build_buildings(ground) + [
        beacon, site.finish("Eastbank freight derrick"), yard.finish("Mill yard cartway"),
    ]
    for obj in children:
        obj.parent = anchor
        obj.matrix_parent_inverse = anchor.matrix_world.inverted()
    place_posthouse(posthouse, ground)
    return anchor
