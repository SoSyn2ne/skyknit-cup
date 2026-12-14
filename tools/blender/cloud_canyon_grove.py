"""Wind-shaped broadleaf groves around the mill yard and the western terrace."""

import math
import random

from cloud_canyon_rock import RockMesh, mix, tone


def limb(mesh, centers, radii, phase):
    bark = (.164, .100, .058)
    previous = None
    for (x, y, z), radius in zip(centers, radii):
        ring = mesh.ring([(x + radius * math.cos(phase + i * math.tau / 5),
                           y + radius * math.sin(phase + i * math.tau / 5), z)
                          for i in range(5)])
        if previous:
            mesh.bridge(ring, previous, [tone(bark, .80 + .08 * i) for i in range(5)])
        previous = ring
    mesh.face(tuple(previous), bark)


def leaf(mesh, anchor, angle, length, width, rise, curl, green):
    """A folded lanceolate blade with a central vein and an overhanging tip."""
    x, y, z = anchor
    dx, dy = math.cos(angle), math.sin(angle)
    middle = (x + .53 * length * dx, y + .53 * length * dy)
    bottom, right, ridge, left, tip = mesh.ring([
        (x, y, z),
        (middle[0] + dy * width, middle[1] - dx * width, z + rise * .55),
        (*middle, z + rise * .67 + .23 * width),
        (middle[0] - dy * width, middle[1] + dx * width, z + rise * .56),
        (x + length * dx, y + length * dy, z + rise - curl),
    ])
    mesh.face((bottom, right, tip, ridge), tone(green, .84))
    mesh.face((bottom, ridge, tip, left), green)


def bough(mesh, center, spans, green, rng):
    """A continuous shadow mass below, with loose sprays breaking its upper rim."""
    cx, cy, cz = center
    rx, ry, rz = spans
    phase = rng.uniform(0, math.tau)
    core = []
    rim = []
    for i in range(9):
        angle = phase + math.tau * (i + rng.uniform(-.17, .17)) / 9
        dx, dy = math.cos(angle), math.sin(angle)
        spread = rng.uniform(.68, .93)
        rim.append((cx + rx * dx * spread, cy + ry * dy * spread,
                    cz + rz * (.15 * dx + rng.uniform(-.27, .20))))
        core.append((cx + .37 * rx * dx, cy + .44 * ry * dy, cz - rz * rng.uniform(.55, .82)))
    lower, outer = mesh.ring(core), mesh.ring(rim)
    top = mesh.ring([(cx - rx * .17, cy + ry * .10, cz + rz * .64)])[0]
    mesh.face(tuple(reversed(lower)), tone(green, .62))
    for i, start in enumerate(outer):
        end = (i + 1) % len(outer)
        mesh.face((start, lower[i], lower[end], outer[end]), tone(green, rng.uniform(.65, .80)))
        mesh.face((start, outer[end], top), tone(green, rng.uniform(.88, 1.03)))

    # The tips overlap their neighbours in the shade but separate against sky.
    # Petiole angles and size vary within a spray, as on a single branch.
    for i, (x, y, z) in enumerate(rim):
        angle = math.atan2(y - cy, x - cx)
        for j, spread in enumerate((-.50, .22, .88)):
            start = ((x + cx) * .5, (y + cy) * .5, z + rz * (.25 + .18 * j))
            tint = mix(green, (.36, .43, .14), .10 + .13 * max(0., -math.cos(angle)))
            leaf(mesh, start, angle + spread, rx * rng.uniform(.53, .92),
                 ry * rng.uniform(.12, .19), rz * rng.uniform(.22, .82),
                 rz * (.52 if i % 2 == 0 else .87), tone(tint, rng.uniform(.89, 1.10)))
    for j in range(5):
        angle = phase + j * 2.40
        start = (cx + .32 * rx * math.cos(angle), cy + .25 * ry * math.sin(angle), cz + .53 * rz)
        leaf(mesh, start, angle - .45, rx * rng.uniform(.43, .68), ry * .16,
             rz * .51, rz * rng.uniform(.27, .52), mix(green, (.46, .45, .16), rng.uniform(.18, .35)))


def tree(mesh, x, y, z, size, green, rng):
    angle = rng.uniform(-.48, .48)
    dx, dy = math.cos(angle), math.sin(angle)

    def at(u, v, h):
        return (x + size * (dx * u - dy * v), y + size * (dy * u + dx * v), z + size * h)

    limb(mesh, [at(0, 0, -.045), at(-.035, 0, .19), at(.10, -.04, .51), at(.24, 0, .78)],
         [size * r for r in (.072, .050, .038, .013)], angle)
    for u, v, h, rx, ry, rz, shade in ((-.13, -.12, .57, .31, .31, .15, .83),
                                       (.41, .05, .66, .37, .32, .19, .95),
                                       (.12, .21, .72, .30, .27, .15, .96),
                                       (.18, -.08, .91, .43, .33, .19, 1.04)):
        limb(mesh, [at(.03, -.015, .33), at(u * .62, v * .77, h - .14), at(u, v, h)],
             [size * r for r in (.030, .021, .009)], angle + v)
        bough(mesh, at(u, v, h), (size * rx, size * ry, size * rz), tone(green, shade), rng)


def sedge(mesh, position, size, green, rng):
    direction = rng.uniform(-.45, 1.45)
    for i in range(4):
        angle = direction + (i - 1.5) * .84
        leaf(mesh, position, angle, size * rng.uniform(.38, 1.14), size * rng.uniform(.072, .115),
             size * rng.uniform(.46, 1.08), size * rng.uniform(.04, .30), tone(green, .83 + .065 * i))


def fern(mesh, position, size, green, rng):
    """Four arching fronds with real gaps between opposite pairs of pinnae."""
    x, y, z = position
    phase = rng.uniform(0, math.tau)
    for i in range(4):
        angle = phase + i * math.tau / 4 + rng.uniform(-.35, .35)
        dx, dy = math.cos(angle), math.sin(angle)
        length = size * rng.uniform(.74, 1.14)
        leaf(mesh, position, angle, length, .047 * size, size * .72, .35 * size, green)
        for j, t in enumerate((.25, .47, .66)):
            height = size * (.76 * t + .15 * math.sin(t * math.pi))
            for side in (-1, 1):
                leaf(mesh, (x + dx * t * length, y + dy * t * length, z + height),
                     angle + side * .92, size * (.30 - .058 * j), size * (.058 - .01 * j),
                     size * .09, size * .09, tone(green, .85 + .08 * j))


def seedheads(mesh, position, size, tint, rng):
    x, y, z = position
    for _ in range(3):
        dx, dy = rng.uniform(-.27, .28) * size, rng.uniform(-.20, .24) * size
        height = size * rng.uniform(.68, 1.05)
        stalk = mesh.ring([(x - .018 * size, y, z), (x + .018 * size, y, z),
                           (x + dx, y + dy, z + height)])
        mesh.face(stalk, (.28, .29, .115))
        for j in range(3):
            angle = j * 2.40 + rng.uniform(-.30, .30)
            leaf(mesh, (x + dx, y + dy, z + height - .05 * size), angle, .13 * size,
                 .043 * size, .09 * size, .025 * size, tone(tint, rng.uniform(.89, 1.08)))


def heather(mesh, ground, x, y, radius, green, rng):
    """Creeping heath with an uneven shallow crown that follows the valley mesh."""
    z, up = ground(x, y)
    if up < .82:
        return
    outline = []
    for i in range(8):
        a = (i + rng.uniform(-.20, .20)) * math.tau / 8
        r = radius * rng.uniform(.75, 1.18)
        dx, dy = r * math.cos(a), r * .61 * math.sin(a)
        base, up = ground(x + dx, y + dy)
        if up < .76 or abs(base - z) > radius * .36:
            return
        outline.append((x + dx, y + dy, base + .025))
    rim = mesh.ring(outline)
    reach = radius * rng.uniform(.13, .23)
    cap = mesh.ring([(x + .1 * radius, y, z + reach)])[0]
    for i in range(len(rim)):
        mesh.face((rim[i], rim[(i + 1) % len(rim)], cap), tone(green, rng.uniform(.92, 1.04)))


def outside_yard(x, y):
    # Space for the two winding lanes, the landing, the windmill sails and the
    # buildings. Beds meet the shoulders but keep both approaches readable.
    if 14 < x < 24 and 74.3 < y < 80 or (x - 30)**2 + (y - 80)**2 < 3.1**2:
        return False
    for cx, cy, w, h in ((35, 73, 3.9, 3.25), (25.5, 88, 3.2, 2.9)):
        if abs(x - cx) < w and abs(y - cy) < h:
            return False
    lanes = (((21.6,77),(24.5,76),(28.6,73.1),(32.3,69.8),(35.8,68.9),(39.3,71.3),(42,76)),
             ((25.,76.8),(25.4,80.6),(26.5,82.6),(26.5,85.6)))
    for lane, half_width in zip(lanes, (2.45, 1.87)):
        for (ax, ay), (bx, by) in zip(lane, lane[1:]):
            dx, dy = bx - ax, by - ay
            t = min(1., max(0., ((x - ax) * dx + (y - ay) * dy) / (dx*dx + dy*dy)))
            if (x - ax - t*dx)**2 + (y - ay - t*dy)**2 < half_width**2:
                return False
    return True


def meadow(mesh, ground, rng, room_for_plant):
    spruce = (.064, .191, .149)
    thyme = (.195, .31, .104)
    straw = (.406, .38, .115)
    reed = (.315, .33, .111)
    # Each lens has a continuous low base, small gaps and two or three islands
    # of one flowering species. A path-side drift reads as a mass at flight
    # distance; from the dock its individual tuft and stem shapes separate.
    beds = (
        (23.3,72.0,3.2,1.05,-.62,30,straw), (21.4,82.3,3.15,1.55,.74,32,spruce),
        (27.3,68.8,4.2,1.05,-.63,29,thyme), (30.0,66.7,3.1,.88,-.43,25,straw),
        (39.2,67.6,3.15,1.20,.52,26,reed), (43.3,74.5,3.0,1.20,.97,32,spruce),
        (32.0,77.5,2.2,.72,-.31,19,thyme), (32.8,83.1,3.2,1.1,.27,23,straw),
        (28.8,85.4,1.8,.80,.48,12,thyme), (21.8,87.8,2.55,.85,1.18,16,spruce),
        (37.5,85.5,4.4,1.25,.67,24,spruce), (41.8,87.9,4.8,1.7,.39,26,thyme),
        (46.3,92.0,6.8,2.8,.62,26,spruce), (52.3,101.3,7.8,2.6,.60,19,straw),
        (61.4,112.1,7.5,2.1,.32,17,reed), (65.2,117.8,6.0,2.1,.83,15,spruce),
        (-44.0,74.0,6.,1.7,.81,16,thyme), (-53.,95.4,8.,2.3,.41,14,straw),
    )
    for bx, by, length, width, heading, count, green in beds:
        dx, dy = math.cos(heading), math.sin(heading)
        for i in range(count):
            along = rng.uniform(-1, 1)
            side = rng.uniform(-1, 1) * math.sqrt(1 - along * along)
            sx = along * length
            sy = side * width + width * .24 * math.sin(3.4 * along)
            x, y = bx + sx * dx - sy * dy, by + sx * dy + sy * dx
            if x > 0 and (not outside_yard(x, y) or not room_for_plant(x,y,.38)):
                continue
            z, up = ground(x, y)
            if z < 0 or up < .83:
                continue
            size = rng.uniform(.39, .82) * (1.30 if length > 5 else 1.)
            at = (x, y, z - .045)
            tint = tone(green, rng.uniform(.84, 1.12))
            if i % 5 == 0:
                heather(mesh, ground, x, y, size * rng.uniform(1.3, 2.5), mix(tint, thyme, .28), rng)
            if green == spruce and i % 9 == 0:
                fern(mesh, at, size * 1.25, tint, rng)
            else:
                sedge(mesh, at, size, tint, rng)
            if i % 7 == 0 and -.60 < along < .38:
                flower = (.72, .60, .34) if green != thyme else (.57, .22, .078)
                seedheads(mesh, at, size * 1.36, flower, rng)


def build_grove(terrain, terrain_point, room_for_plant):
    mesh = RockMesh()
    rng = random.Random(8743)
    # Each stand has a windward veteran and smaller trees in its shelter.
    # The eastern trees sit on the landward side of the buildings and leave
    # the sightline from the deck across the mill to the falls clear.
    stands = [
        ((.078, .213, .137), [(37.5, 94.4, 4.1), (47.9, 103.5, 6.1), (59.5, 102.8, 4.8),
                              (65.9, 105.8, 6.1), (61.9, 110.6, 3.7)]),
        ((.110, .225, .112), [(29.6, 91., 3.3), (38.5, 77.6, 3.0), (46.5, 84.3, 3.0)]),
        ((.135, .24, .104), [(-47., 96., 5.5), (-53., 97., 7.2), (-56.4, 93.8, 3.7),
                             (-57., 100.2, 5.5)]),
        ((.090, .206, .149), [(-36., 72., 4.8), (-40.5, 73.6, 6.1), (-43.5, 75.5, 3.7)]),
        ((.143, .231, .121), [(66.5,119.4,5.4), (71.2,122.1,7.3), (76.4,121.,4.4)]),
    ]
    def ground(x, y):
        return terrain_point(terrain, x, y)

    for green, trees in stands:
        for x, y, size in trees:
            z, up = ground(x, y)
            if z < 0 or up < .75:
                continue
            tree(mesh, x, y, z, size, tone(green, rng.uniform(.91, 1.08)), rng)
    meadow(mesh, ground, rng, room_for_plant)
    return mesh.finish("Windward broadleaf groves")
