"""The two village terraces, their shared house meshes and the streets between them."""

import math
import random

import bpy

from cloud_canyon_carpentry import STONE, WOOD, block, timber
from cloud_canyon_grove import tree
from cloud_canyon_landing import path
from cloud_canyon_rock import RockMesh, tone
from cloud_canyon_village_houses import build_house_models
from cloud_canyon_village_square import make_square_furniture


SQUARE = (43., 88.)
# Local fronts face -Y. Scale varies modestly so shared doorways remain human-sized.
HOMES = (
    ("cottage", 33.8, 91.8, 16, .94),
    ("bakery", 36.7, 82.5, -64, .88),
    ("weaver", 50.6, 82.2, -29, .94),
    ("cottage", 54.5, 91.2, -58, 1.05),
    ("bakery", 43.3, 97.3, -18, 1.06),
    ("cottage", 54.6, 101., -13, .90),
    ("weaver", 64., 97.7, -48, .92),
    ("cottage", 66.8, 77., -62, 1.04),
    ("weaver", 71.5, 85.5, -48, .98),
)
DOORS = {"cottage": (-.85, -2.30), "weaver": (0, -2.32), "bakery": (-1.20, -2.32)}
STAIR_START, STAIR_END = (52.6, 78.6), (62.7, 73.8)
LANES = (
    # Between the mail steps and the public well.
    ((41.8,75.8,1.0), (41.0,79.6,1.28), (41.7,83.1,1.38), (42.6,85.6,1.52)),
    # Granary court and the western face of the well.
    ((26.5,85.25,1.0), (30.7,85.1,1.14), (33.5,87.2,1.17), (38.6,87.7,1.40)),
    # The upper end of the village bends with the cliff lip.
    ((41.5,90.3,1.48), (41.9,93.3,1.30), (47.3,94.2,1.26), (52.2,95.4,1.08),
     (57.6,97.0,1.15), (61.4,95.2,.93)),
    ((47.0,89.1,1.40), (50.8,88.0,1.10), (52.9,85.5,1.00), (53.6,82.6,.93), (52.6,78.6,1.02)),
    ((41.0,79.6,1.14), (45.1,78.3,1.10), (48.8,79.0,1.00), (52.6,78.6,1.02)),
    # On the upper terrace the lane runs along the contour rather than down the scarp.
    ((62.7,73.8,1.06), (64.0,74.5,1.0), (64.6,78.1,.92), (66.7,80.5,1.04), (69.0,83.2,1.02)),
)
EARTH = (.48, .38, .235)


def closest_on_segment(x, y, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]
    t = max(0., min(1., ((x-a[0])*dx + (y-a[1])*dy)/(dx*dx+dy*dy)))
    return a[0]+t*dx, a[1]+t*dy


def local_xy(x, y, angle, u, v):
    c, s = math.cos(angle), math.sin(angle)
    return x+c*u-s*v, y+s*u+c*v


def room_for_plant(x, y, margin=0):
    if x < 29-margin or x > 76+margin or y < 69-margin or y > 105+margin:
        return True
    if ((x-43)/(6.6+margin))**2 + ((y-88)/(4.5+margin))**2 < 1:
        return False
    for _, hx, hy, yaw, scale in HOMES:
        u, v = local_xy(0, 0, math.radians(-yaw), x-hx, y-hy)
        if abs(u) < 3.3*scale+margin and abs(v) < 2.95*scale+margin:
            return False
    for lane in (*LANES, ((*STAIR_START,1.4), (*STAIR_END,1.4))):
        for a, b in zip(lane, lane[1:]):
            px, py = closest_on_segment(x,y,a,b)
            if math.hypot(x-px, y-py) < max(a[2],b[2])+margin:
                return False
    return True


def lay_square(street, ground):
    """Set radial courses around the well, each stone bedded on the hillside."""
    sx, sy = SQUARE
    color = (.41, .35, .27)

    def point(radius, angle, lift):
        x = sx + 6.55*radius*math.cos(angle)
        y = sy + 4.31*radius*math.sin(angle)
        return x, y, ground(x,y) + lift

    base = street.ring([point(1.01, i*math.tau/40, .066) for i in range(40)])
    center = street.ring([point(0,0,.066)])[0]
    for i, vertex in enumerate(base):
        street.face((center, vertex, base[(i+1)%len(base)]), tone(color,.73))
    for course, (inner, outer, count) in enumerate(((.13,.31,10),(.31,.51,16),(.51,.70,22),
                                                     (.70,.89,28),(.89,1.,34))):
        for i in range(count):
            a = (i + .45*(course%2)) * math.tau/count
            b = a + math.tau/count
            shade = tone(color, .96 + .065*math.sin(i*3.8 + course*11) + (.15 if course==4 else 0))
            ring = [point(inner+.004,a+.004,.12), point(outer-.004,a+.004,.12),
                    point(outer-.004,b-.004,.12), point(inner+.004,b-.004,.12)]
            street.face(street.ring(ring), shade)


def build_stair(stonework, ground):
    ax, ay = STAIR_START
    bx, by = STAIR_END
    length = math.hypot(bx-ax, by-ay)
    dx, dy = (bx-ax)/length, (by-ay)/length
    def xy(along, across):
        return (ax+along*dx-across*dy, ay+along*dy+across*dx)
    start = ground(ax,ay)+.11
    # The uphill edge of the scarp reaches the steps before the centreline.
    # Finish the climb there and span the last uneven rock with a level landing.
    end = max(ground(*xy(length*i/100,side)) for i in range(84,101)
              for side in (-1.08,0,1.08))+.11
    count = math.ceil((end-start)/.18)
    rise, run = (end-start)/count, length*.84/count
    treads = [(i*run, (i+1)*run, start+(i+1)*rise) for i in range(count)]
    treads += [(count*run, length, end), (length,length+.38,(end+ground(bx,by)+.10)/2)]
    for i,(begin,finish,top) in enumerate(treads):
        ends = [xy(begin,-1.08), xy(finish,-1.08), xy(finish,1.08), xy(begin,1.08)]
        upper = stonework.ring([(x,y,top) for x,y in ends])
        lower = stonework.ring([(x,y,min(top-.18,ground(x,y)-.12)) for x,y in ends])
        shade = tone(STONE,1.12+.075*math.cos(i*2.2))
        stonework.face(upper,shade)
        stonework.bridge(upper,lower,[tone(shade,.79)]*4)
    for side in (-1,1):
        rail = []
        for along in [count*run*i/5 for i in range(6)] + [length]:
            x, y = xy(along,side*1.12)
            z = start + (end-start)*min(1.,along/(count*run))
            block(stonework,x,y,z-.14,.14,.14,1.09,WOOD)
            rail.append((x,y,z+.87))
        for a,b in zip(rail,rail[1:]):
            timber(stonework,a,b,.095,.13,WOOD)


def kitchen_gardens(mesh, ground):
    # Raised beds are outside the market and house approaches, with room to hoe between rows.
    soil,leaf = (.215,.151,.089),(.16,.29,.123)
    for cx,cy,yaw in ((58.6,89.2,-.27),(49.3,99.8,-.10),(73.4,80.,.20)):
        for row in range(3):
            v = (row-1)*.93
            corners = [local_xy(cx,cy,yaw,u,v+dv) for u,dv in ((-2.,-.30),(2.,-.30),(2.,.30),(-2.,.30))]
            top = mesh.ring([(x,y,ground(x,y)+.16) for x,y in corners])
            bottom = mesh.ring([(x,y,ground(x,y)-.03) for x,y in corners])
            mesh.face(top,soil)
            mesh.bridge(top,bottom,[tone(soil,.78)]*4)
            for j in range(8):
                x,y = local_xy(cx,cy,yaw,-1.65+j*.47,v)
                z = ground(x,y)+.16
                for k in range(5):
                    a = j*1.7 + k*math.tau/5
                    c,s = math.cos(a),math.sin(a)
                    tip = (x+.23*c,y+.23*s,z+.21)
                    root = (x,y,z)
                    mid = (x+.10*c,y+.10*s,z+.24)
                    left = (mid[0]-.073*s,mid[1]+.073*c,z+.17)
                    right = (mid[0]+.073*s,mid[1]-.073*c,z+.17)
                    mesh.face(mesh.ring([root,right,tip,mid]),tone(leaf,1.17+.07*row))
                    mesh.face(mesh.ring([root,mid,tip,left]),tone(leaf,.88+.05*j))


def garden_walls(mesh, ground):
    """Low coursed garden walls stop at the entrances along the upper lane."""
    walls = (((64.6,72.5),(67.5,71.4),(71.5,70.8)),
             ((69.1,79.9),(72.2,78.3),(75.9,79.1),(76.4,81.9)),
             ((69.2,87.9),(70.2,90.1),(74.0,91.3)),
             ((56.8,87.0),(59.8,86.8),(61.1,90.5)),
             ((48.2,101.8),(50.9,101.9)))
    for wall in walls:
        for a,b in zip(wall,wall[1:]):
            length = math.dist(a,b)
            dx,dy = (b[0]-a[0])/length,(b[1]-a[1])/length
            stones = math.ceil(length/.86)
            for row in range(3):
                joints = [0.] + [(i+.5*(row%2))*length/stones for i in range(stones)
                                  if i+.5*(row%2)>0] + [length]
                width = .20 if row==2 else .17
                for j,(p,q) in enumerate(zip(joints,joints[1:])):
                    corners = [(a[0]+dx*u-dy*v, a[1]+dy*u+dx*v)
                               for u,v in ((p+.008,-width),(q-.008,-width),(q-.008,width),(p+.008,width))]
                    base = -.06 + row*.26
                    low = mesh.ring([(x,y,ground(x,y)+base) for x,y in corners])
                    high = mesh.ring([(x,y,ground(x,y)+base+(.15 if row==2 else .25)) for x,y in corners])
                    shade = tone((.38,.34,.275),.89+.12*math.sin(7*j+row*3) + (.19 if row==2 else 0))
                    mesh.face(high,shade)
                    mesh.bridge(high,low,[tone(shade,.90)]*4)
    orchard = random.Random(29)
    for x,y,size in ((69.2,72.3,2.5),(72.6,72.4,3.1),(75.1,74.1,2.9),
                     (70.7,90.7,3.1),(74.5,90.8,3.6)):
        tree(mesh,x,y,ground(x,y),size,(.19,.274,.126),orchard)


def build_village(terrain, ground):
    models = build_house_models()
    streets = RockMesh()
    for lane in LANES:
        path(streets,lane,terrain,EARTH)
    for number,(kind,x,y,yaw,scale) in enumerate(HOMES,1):
        angle = math.radians(yaw)
        house = bpy.data.objects.new(f"Village house {number:02d}", models[kind])
        bpy.context.collection.objects.link(house)
        du,dv = DOORS[kind]
        door = local_xy(x,y,angle,du*scale,dv*scale)
        house.location = (x,y,ground(*door)+.075)
        house.rotation_euler.z = angle
        house.scale = (scale,)*3
        house["building"] = kind
        # Leave the threshold in the forward direction before joining the nearest street.
        porch = local_xy(x,y,angle,du*scale,(dv-.80)*scale)
        nearest = min((closest_on_segment(*porch,a,b) for lane in LANES for a,b in zip(lane,lane[1:])),
                      key=lambda p: math.dist(p,porch))
        spur = [(*door,.62),(*porch,.76)]
        if math.dist(porch,nearest) > .05:
            spur.append((*nearest,.78))
        path(streets,spur,terrain,EARTH)
    lay_square(streets,ground)
    streets.finish("Village lanes and market paving")
    furnishings = make_square_furniture()
    furnishings.name = "Village square"
    furnishings.location = (*SQUARE,ground(*SQUARE)+.12)
    fieldwork = RockMesh()
    build_stair(fieldwork,ground)
    kitchen_gardens(fieldwork,ground)
    garden_walls(fieldwork,ground)
    fieldwork.finish("Village terrace stair and kitchen gardens")
