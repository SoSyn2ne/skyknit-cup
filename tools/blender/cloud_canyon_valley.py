"""The canyon floor, layered banks and alpine divide share one sculpted surface."""

import math
import random
from bisect import bisect_right

from cloud_canyon_rock import (
    DEEP_SLATE, LIMESTONE, MOSS, SANDSTONE, SLATE, TURF, RockMesh, mix, tone,
)


# Survey stations along the flight. Each profile is (northing, river edge,
# meadow elevation); the sharp bends at the landmarks turn a cliff toward camera.
WEST = [
    (-105,-36,13),(-60,-26,20),(-34,-25,21),(-15,-36,16),(-4,-28,21),
    (3,-18,25),(12,-16,25),(20,-23,23),(29,-43,18),(42,-62,14),
    (55,-58,12),(67,-31,9),(78,-27,9),(87,-41,8),(99,-40,4.6),
    (101,-31,4.3),(104,-21,4.1),(106,-14,4),(108,-8,4),(111,-3.5,4),
    (116,-2.8,4),(124,-3.4,4),(130,-8,4),(137,-22,5),(145,-37,8),
    (160,-43,6),(177,-24,10),(193,-35,12),(214,-50,8),(232,-34,5),
    (254,-30,4),(282,-41,1),(320,-44,0),(405,-54,0),
]
EAST = [
    (-105,39,9),(-49,48,14),(-35,56,15),(-8,48,16),(2,29,21),(13,27,22),
    (22,32,21),(34,50,17),(47,57,12),(58,48,11),(63,43,11.8),
    (66,34,12),(69,24,12),(72,19,12),(77,17,12),(84,17.5,12),
    (90,22,12),(98,35,12),(110,48,13),(127,55,17),(134,44,19),
    (145,38,19),(157,49,13),(173,64,11),(189,46,10),(204,40,8),
    (226,56,6),(246,38,5),(270,44,4),(307,48,1),(405,67,2),
]

RIDGE_PEAKS = (
    (-97,228,67,59,93),(-153,212,62,60,53),(-68,204,39,37,38),
    (-55,258,47,41,48),(-81,280,46,48,66),(-34,301,33,43,33),
    (109,239,66,57,85),(151,212,53,48,49),(71,217,44,46,40),
    (52,275,45,54,45),(85,295,50,39,64),(32,312,31,42,28),
    (-148,316,84,67,87),(159,330,87,73,92),
)

DISTANT_SHALE = (.18,.185,.335)


def station(stations, y):
    index = min(len(stations)-2, max(0, bisect_right(stations,(y,math.inf))-1))
    a, b = stations[index:index+2]
    t = (y-a[0])/(b[0]-a[0])
    return a[1]+(b[1]-a[1])*t, a[2]+(b[2]-a[2])*t


def skyline(x, y):
    # Overlapping angular ridges with an open saddle in the flight direction.
    tallest = 0.
    for cx,cy,width,length,height in RIDGE_PEAKS:
        u, v = (x-cx)/width, (y-cy)/length
        ridge = 1 - max(abs(u+.37*v), .73*abs(v-.54*u)) - .30*abs(v+.22*u)
        tallest = max(tallest,height*ridge)
    return max(0., tallest)


def divide_weight(y):
    t = max(0.,min(1.,(y-159)/52))
    return t*t*(3-2*t)


def fracture_profile(stations, seed):
    """Space exposed rock columns by distance along the winding rim."""
    arc = [0.]
    for a, b in zip(stations, stations[1:]):
        arc.append(arc[-1] + math.hypot(b[0]-a[0], b[1]-a[1]))
    rng = random.Random(seed)
    marks = [(stations[0][0], 0., 5., .3)]
    distance = 0.
    while distance < arc[-1]:
        distance += rng.uniform(3.0, 8.5)
        width, reach = rng.uniform(6.5, 16.), rng.uniform(3.2, 6.8)
        head, limestone = rng.uniform(3.2, 10.), rng.uniform(.16, .6)
        for fraction, amount in ((0.,0.),(.15,.70),(.38,1.),(.73,.92),(1.,0.)):
            s = distance + width*fraction
            i = min(len(arc)-2, bisect_right(arc,s)-1)
            t = min(1., (s-arc[i])/(arc[i+1]-arc[i]))
            y = stations[i][0] + t*(stations[i+1][0]-stations[i][0])
            if y >= 207:
                return marks + [(207.,0.,head,limestone)]
            marks.append((y, reach*amount, head+2*fraction, limestone))
        distance += width
    return marks


def expose_fracture(points, shades, stations, marks, side, y, top, strength):
    i = min(len(marks)-2, max(0,bisect_right(marks,(y,math.inf))-1))
    a, b = marks[i:i+2]
    t = min(1.,max(0.,(y-a[0])/(b[0]-a[0])))
    reach = (a[1] + t*(b[1]-a[1]))*strength
    if reach <= 0:
        return
    head = a[2] + t*(b[2]-a[2])
    exposed = mix(SLATE, LIMESTONE, a[3] + t*(b[3]-a[3]))
    dx = (station(stations,y+2)[0]-station(stations,y-2)[0])/4
    nx = -side / math.hypot(1,dx)
    # The chipped shoulder emerges below the sod. Its base widens and
    # then merges into the original toe beneath the cloud layer.
    for j in range(1, 9):
        x, north, z = points[j]
        depth = top-z
        shoulder = min(1., max(0., (depth-head)/3.4))
        toe = min(1., max(0., (z+49)/14))
        relief = reach * shoulder * toe
        points[j] = (x+nx*relief, north-dx*nx*relief, z)
        coverage = min(1., reach/2.5)*shoulder*toe
        face_color = tone(exposed, .91 if depth < 18 else .79)
        shades[j-1] = mix(shades[j-1], face_color, coverage*.94)


def bank(stations, marks, side, y, axis):
    edge, top = station(stations,y)
    p = .29*y + side*1.9
    joint = .50 + .31*math.sin(p) + .19*math.sin(.62*p+1.2)
    dip = math.sin(.085*y+.7*side) + .40*math.sin(p)
    room = min(1., abs(edge-axis)/18)
    toe = room*(6.4+2.5*joint)
    rib = room*(.85+3.2*joint)
    points, shades = [], []
    divide = divide_weight(y)

    def sample(offset,z,color):
        x = edge+side*offset
        if divide:
            # Let the tightly packed cliff ledges fan out into a regular
            # mountain face. Keeping the overhangs here would fold the ridge.
            column = len(points)+1
            ridge_x = axis + side*column*(4.4+.15*column)
            x += divide*(ridge_x-x)
            relief = skyline(x,y)
            # Raising the valley and meadow together rolls secondary ridges
            # through the arch opening; the central notch stays just below it.
            z += divide*.92*(relief-5-z)
            if color is not None:
                rock = mix(DISTANT_SHALE,(.41,.365,.495),min(1.,relief/75))
                color = mix(color,rock,divide)
        points.append((x,y,z))
        if color is not None:
            shades.append(color)

    # From the valley bed to the meadow. Broad splayed toes continue below
    # the mist. The paired steps slip sideways at each bay and split the wall
    # into projecting buttresses and recessed, cooler fracture faces.
    lower = mix(DEEP_SLATE,SLATE,.32+.15*joint)
    face = tone(SLATE,.83+.32*joint)
    bedding = mix(LIMESTONE,SANDSTONE,.20+.06*joint)
    sample(-toe-1, -49+1.5*dip, None)
    sample(-toe,top-33+1.8*dip,lower)
    sample(-rib-1.25,top-23+2.1*dip,face)
    sample(-rib-1.35,top-19.6+1.7*dip,tone(SLATE,.84))
    sample(-rib+.25,top-18.8+1.7*dip,mix(LIMESTONE,SLATE,.68))
    sample(-rib+.6,top-12.1+1.2*dip,face)
    sample(1.0-1.7*joint,top-9.6+1.05*dip,mix(SLATE,LIMESTONE,.18))
    sample(1.4-1.4*joint,top-4.1+.47*dip,tone(SLATE,.88+.25*joint))
    sample(.90,top-3.30+.30*dip,DEEP_SLATE)
    sample(-.23,top-2.92+.21*dip,tone(bedding,.88))
    sample(-.48,top-1.27+.12*dip,bedding)
    sample(-.33,top-.64+.06*dip,mix(MOSS,LIMESTONE,.38))
    sample(.33,top-.06,mix(TURF,MOSS,.36))
    sample(2.,top+.01,TURF)

    # Shelf areas carry the entire footprint of both monuments. The inland
    # scarp is set far enough back to leave a clear turf silhouette at each lip.
    span = 41 + 7*math.sin(y*.055+side) + 6*math.sin(y*.093+.7)
    if side < 0:
        span += 14*math.exp(-((y-120)/21)**2)
    back_height = 3 + 21*math.exp(-((y-(123 if side>0 else 151))/32)**2)
    back_height += 12*math.exp(-((y-25)/28)**2)
    if side < 0:
        back_height *= 1-.43*math.exp(-((y-108)/22)**2)
    for offset in (9.,18.,27.,span):
        undulation = (.54*math.sin(y*.081+offset*.18)+.30*math.cos(y*.12-offset*.13))
        under_arch = side < 0 and 108 <= y <= 130
        under_mill = side > 0 and 72 <= y <= 90
        grade = .015*math.sin(y*.13) if under_arch or under_mill else undulation*min(1.,offset/12)
        sample(offset,top+grade,tone(TURF,.97+.035*math.sin(.074*y+offset*.10)))
    sample(span+2.4+1.5*joint, top+back_height*.22, mix(MOSS,SLATE,.69))
    sample(span+3.4+1.4*joint, top+back_height*.75, mix(SLATE,LIMESTONE,.23))
    sample(span+3.2,top+back_height*.88, bedding)
    sample(span+4.2,top+back_height, MOSS)
    for offset in (span+8, span+19, span+33,span+50,span+72,span+96,span+124,span+155,span+194,330.):
        x = edge+side*offset
        inland = min(1.,max(0.,(offset-span-4)/48))
        highland = 6 + 8*math.sin(y*.042+x*.026) + 5*math.sin(y*.079-x*.038)
        z = top + back_height + inland*(highland - back_height*.69)
        color = mix(tone(TURF,.88),SLATE,.24*inland)
        sample(offset,z,color)
    expose_fracture(points,shades,stations,marks,side,y,top,1-divide)
    return points, shades


def build_valley():
    # Use both banks' corners as stations, then subdivide broad faces only up
    # to the spacing needed to show a bend or fault. Each edge is shared.
    breaks = sorted({s[0] for s in WEST+EAST})
    west_faults = fracture_profile(WEST,61)
    east_faults = fracture_profile(EAST,136)
    # Each bevel gets a row through the whole surface, so the broken faces
    # stay joined to the neighbouring wall and the valley floor.
    for y, *_ in sorted(west_faults + east_faults):
        if all(abs(y-existing) > .28 for existing in breaks):
            breaks.append(y)
    breaks.sort()
    rows = []
    for a,b in zip(breaks,breaks[1:]):
        count = max(1, math.ceil((b-a)/(5.8 if a<168 else 10)))
        rows.extend(a+(b-a)*i/count for i in range(count))
    rows.append(breaks[-1])
    mesh = RockMesh()
    previous = None
    for y in rows:
        axis = 5.4+2.1*math.sin(y*.036)
        west, west_shades = bank(WEST,west_faults,-1,y,axis)
        east, east_shades = bank(EAST,east_faults,1,y,axis)
        floor = -52 + 1.6*math.sin(y*.052)
        floor += divide_weight(y)*.92*(skyline(axis,y)-5-floor)
        row = mesh.ring(west[::-1]+[(axis,y,floor)]+east)
        bed = mix(DEEP_SLATE,DISTANT_SHALE,divide_weight(y))
        shades = west_shades[::-1]+[bed,bed]+east_shades
        if previous is not None:
            for i,color in enumerate(shades):
                mesh.face((previous[i],previous[i+1],row[i+1],row[i]),color)
        previous = row
    return mesh.finish("Continuous canyon valley")
