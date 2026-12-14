"""Dyed sails, brass wind-knot boss and masonry doorway made for the canyon mill."""

import math

from cloud_canyon_carpentry import COPPER, CREAM, ENDGRAIN, IRON, PATINA, STONE, WOOD, block, facade, quad, timber
from cloud_canyon_rock import RockMesh, tone


def dress_rotor(rotor):
    # The original hub-model sail is authored with seven rows of eight cloth
    # quads, turned 18 degrees from vertical. Dye the cloth itself so that the
    # existing bowed profile and thin spars show through on both sides.
    paint = rotor.data.color_attributes.active_color
    cloth_faces = 0
    for blade in range(4):
        angle = math.radians(18)+blade*math.pi/2
        c,s = math.cos(angle),math.sin(angle)
        for face in rotor.data.polygons:
            center = face.center
            u,v = center.x*c+center.z*s,-center.x*s+center.z*c
            if not (3 < v < 12.25 and 0 < u < 3.65 and len(face.vertices) == 4):
                continue
            if not all(-5.55 < rotor.data.vertices[k].co.y < -5.35 for k in face.vertices):
                continue
            # Rigging shares this range in places but has dark timber vertex paint.
            if paint.data[face.loop_indices[0]].color[0] < .59:
                continue
            cloth_faces += 1
            if v >= 9.60:
                col = tone(PATINA,.85+.16*(v-9.60)/2.64+.07*math.sin(3.2*u))
                for i in face.loop_indices:
                    paint.data[i].color = (*col,1)
    assert cloth_faces == 224, f"Unexpected original sail topology: {cloth_faces} cloth faces"

    mesh = RockMesh()
    for blade in range(4):
        ang = math.radians(18)+blade*math.pi/2
        c,s = math.cos(ang),math.sin(ang)
        def sail_point(u, v):
            width = .46+(v-3)*.42/1.32
            h = 5.36+.18*math.sin(math.pi*u)+.035
            across = .12+width*u
            return (across*c-v*s,-h,across*s+v*c)
        # Two short sun-thread hems bound the dyed outer panels. Keep the
        # thread widths above a pixel at the landmark inspection distance.
        for near,far in ((9.65,9.82),(11.89,12.17)):
            for j in range(4):
                lo,hi = j/4,(j+1)/4
                quad(mesh,[sail_point(lo,near),sail_point(hi,near),
                           sail_point(hi,far),sail_point(lo,far)],tone(CREAM,1.06))

    # The rotating boss is a convex brass rim around an enameled instrument face.
    last = None
    for depth,radius,color in ((5.55,.86,ENDGRAIN),(5.75,1.23,IRON),(5.99,1.34,COPPER),
                               (6.14,1.27,COPPER),(6.28,1.06,CREAM),(6.27,.98,IRON)):
        ring = mesh.ring([(radius*math.cos(i*math.tau/28),-depth,radius*math.sin(i*math.tau/28))
                          for i in range(28)])
        if last:
            mesh.bridge(ring,last,[tone(color,1.+.08*math.cos(i*.22)) for i in range(28)])
        last = ring
    mesh.face(last,tone(PATINA,.62))
    # Three curved shuttles turn around one axle pin. The facing stays matte
    # so the emblem reads as inlaid brass under both morning and evening light.
    for arm in range(3):
        phase = arm*math.tau/3
        points = []
        for t in range(8):
            f = t/7
            a = phase+1.40*f
            r = .22+.62*f
            points.append((r*math.cos(a),-6.32,r*math.sin(a)))
        for a,b in zip(points,points[1:]):
            timber(mesh,a,b,.12,.085,CREAM)
        x,y,z = points[-1]
        block(mesh,x,y-.03,z-.07,.15,.10,.15,COPPER)
    center = [(0,.25),(-.23,0),(0,-.25),(.23,0)]
    facade(mesh,center,-6.46,-6.31,CREAM)
    boss = mesh.finish("Eastbank wind-knot rotor")
    boss.parent = rotor
    return boss


def dress_mill(tower, rotor, ground):
    dress_rotor(rotor)
    # The existing doorway and axle both point south. Extend the jamb beyond
    # the projecting masonry foot so its opening can also be read from the west.
    portal = RockMesh()
    spring,half = 3.04,1.23
    arc = [(half*math.cos(math.pi*i/14),spring+half*math.sin(math.pi*i/14)) for i in range(15)]
    facade(portal,[(-half,1.0),(half,1.0)]+arc,-4.98,-4.56,ENDGRAIN)
    for i in range(7):
        x = (i-3)*.32
        top = spring+math.sqrt(max(0,half*half-x*x))-.13
        block(portal,x,-5.0,1.02,.306,.12,top-1.02,tone(PATINA,.67+.07*(i%3)))
    for i in range(9):
        n,f = math.pi*i/9,math.pi*(i+1)/9
        outer = half+.36+(.13 if i==4 else 0)
        stone = [(r*math.cos(t),spring+r*math.sin(t)) for r,t in
                 ((half,n),(outer,n),(outer,f),(half,f))]
        facade(portal,stone,-5.19,-4.64,tone(STONE,1.00+.16*(i%2)))
    for side in (-1,1):
        for level in range(3):
            block(portal,side*(half+.18),-4.91,.94+level*.69,.41,.64,.67,tone(STONE,1.04+.14*(level%2)))
        for level in (1.38,2.67):
            block(portal,side*.61,-5.11,level,.93,.14,.13,tone(COPPER,.83))
    facade(portal,[(0,3.01),(.27,3.29),(0,3.64),(-.27,3.29)],-5.16,-5.10,CREAM)
    portal.finish("Eastbank mill doorway").parent = tower

    stones = RockMesh()
    # The old approach turns northeast off the cartway. The threshold is
    # higher than the meadow, with two broad steps below the mill's door.
    x,y,z = tower.location
    for distance, width, depth, rise in ((1.98,1.87,.53,.38),(2.46,2.18,.51,.23)):
        center = y-distance
        bottom = min(ground(x+u,center+v) for u in (-width/2,width/2) for v in (-depth/2,depth/2))-.04
        block(stones,x,center,bottom,width,depth,z+rise-bottom,tone(STONE,.84 if rise>.3 else .97))
    groups = ((29.89,76.90,1.55,.58,.04),(29.60,76.16,1.34,.58,-.18),
              (29.09,75.53,.84,.54,-.30),(29.94,75.40,.64,.47,-.18),
              (28.97,74.90,1.06,.55,-.42),(28.48,74.29,1.22,.45,-.34),
              (28.16,73.75,.72,.40,-.40))
    for j,(cx,cy,w,h,yaw) in enumerate(groups):
        outline = [(-.50,-.19),(-.32,-.49),(.24,-.52),(.49,-.26),(.46,.31),(.18,.51),(-.41,.43)]
        c,s = math.cos(yaw),math.sin(yaw)
        top,edge = [],[]
        for u,v in outline:
            dx,dy = u*w,v*h
            px,py = cx+c*dx-s*dy,cy+s*dx+c*dy
            edge.append((px,py,ground(px,py)+.019))
            sx,sy = cx+.94*(px-cx),cy+.94*(py-cy)
            top.append((sx,sy,ground(sx,sy)+.11))
        high,low = stones.ring(top),stones.ring(edge)
        center = stones.ring([(cx,cy,ground(cx,cy)+.12)])[0]
        color = tone((.265,.294,.265),1.07+.12*math.sin(j*2.2))
        for i in range(7):
            stones.face((center,high[i],high[(i+1)%7]),color)
        stones.bridge(high,low,[tone(color,.67)]*7)
    stones.finish("Mill threshold flagstones")
