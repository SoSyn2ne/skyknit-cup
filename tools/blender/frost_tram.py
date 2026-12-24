"""King's aerial tramway. Blender 4.5, -b --factory-startup --threads 2.

Godot metres, y up. The terminal pays out its rope from the origin along
+z. The carriage's centre roller touches the rope at its origin. All
ornaments are solid, vertex-painted geometry. No textures or linked scenes.
"""
import json
import sys
from math import cos, pi, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as art
from frost_village import (AMBER, ASH, BLUE, BONE, BREEZE, CUT, FROST, GOLD, GREY, HONEY,
                           INK, IVORY, LOG, OAK, RED, SAND, SHADE, SNOW, SUN, TILE, TILE_EDGE,
                           TIMBER, face, join, lancet)

QA = art.ROOT / "artifacts/grand-prix/world-tour/qa/frost_tram"
PORT, CRIMSON, SCARLET = "671533", "A90C33", "D81B36"
BRONZE, GILT, DARK = "9F572E", "FFD36F", "241B36"


def roundel(f, radius, back, front, color, n=12):
    f.prism([(radius*sin(i*tau/n), radius*cos(i*tau/n)) for i in range(n)],
            back, front, color, BRONZE)


def ring(f, a, b, width, depth, color, n=24):
    def rim(r, d):
        return [f.v(r*cos(i*tau/n), r*sin(i*tau/n), d) for i in range(n)]
    outer, inner = rim(a, depth), rim(b, depth)
    back, rear = rim(a, depth-width), rim(b, depth-width)
    join(back, outer, BRONZE)
    join(outer, inner, color)
    join(inner, rear, DARK)
    join(rear, back, AMBER)


def snowflake(f, r):
    for i in range(6):
        a = i*tau/6
        x, y = r*sin(a), r*cos(a)
        f.beam((x*.09, y*.09), (x, y), r*.098, 0, .095, GILT, GOLD)
        for side in [-1, 1]:
            f.beam((x*.52, y*.52), (x*.77+y*side*.21, y*.77-x*side*.21),
                   r*.082, .015, .091, GOLD)
    roundel(f, r*.225, -.065, .09, GOLD, 6)
    roundel(f, r*.124, .07, .14, SUN, 6)


def lamp(f, h):
    f.lathe(6, (0, h*.045), [
        (.13*h, .19*h, BRONZE), (.22*h, .16*h, GOLD),
        (.75*h, .215*h, SUN), (.82*h, .26*h, AMBER),
        (.89*h, .265*h, GILT), (h, .08*h, TILE)])


def car_body(f):
    # A continuously flared octagonal coach. Each course forms the next
    # sill, kick plate, curved panel, glass belt or roof overhang.
    profile = [
        (-18.99, 2.35, 4.73, 1.01, DARK), (-18.66, 3.89, 5.81, 1.49, BRONZE),
        (-18.32, 4.37, 6.16, 1.68, GOLD), (-17.81, 4.66, 6.59, 1.78, PORT),
        (-17.63, 4.89, 6.78, 1.88, GILT), (-17.32, 4.84, 6.74, 1.82, PORT),
        (-16.65, 5.04, 6.93, 1.97, CRIMSON), (-13.42, 5.04, 6.93, 1.97, SCARLET),
        (-13.09, 5.16, 7.06, 2.01, PORT), (-12.81, 5.39, 7.31, 2.14, GOLD),
        (-12.54, 5.15, 7.08, 2.09, BRONZE), (-12.27, 5.09, 7.01, 2.11, PORT),
        (-8.17, 5.09, 7.01, 2.11, HONEY), (-7.96, 5.14, 7.06, 2.09, GOLD),
        (-7.27, 5.29, 7.16, 2.16, PORT), (-6.94, 5.68, 7.63, 2.25, BRONZE),
        (-6.69, 5.75, 7.77, 2.29, GILT), (-6.28, 5.52, 7.51, 2.15, TILE),
        (-6.14, 5.78, 7.76, 2.23, FROST), (-5.88, 5.39, 7.47, 2.29, BREEZE),
        (-5.46, 4.14, 6.31, 2.08, SNOW), (-5.22, 2.71, 4.92, 1.41, BREEZE),
    ]
    prev = None
    for y, a, b, c, color in profile:
        outline = [(-a+c, b), (a-c, b), (a, b-c), (a, -b+c),
                   (a-c, -b), (-a+c, -b), (-a, -b+c), (-a, b-c)]
        now = [f.v(x, y, z) for x, z in outline]
        if prev:
            join(prev, now, color)
        else:
            face(now[::-1], color)
        prev = now
    face(prev, SNOW)
    for side in range(4):
        frontal = side%2 == 0
        wall = f.offset(yaw=side*pi/2).offset(z=7.01 if frontal else 5.09)
        width = 2.98 if frontal else 4.9
        count = 3 if frontal else 5
        for i in range(count+1):
            x = -width + 2*width*i/count
            wall.box(x, -10.22, .055, .29, 4.42, .23, OAK)
            wall.box(x, -10.22, .175, .082, 4.32, .074, GILT)
            if i < count:
                u = x+width/count
                wall.beam((u-.91, -8.79), (u, -8.21), .145, .1, .18, TIMBER)
                wall.beam((u+.91, -8.79), (u, -8.21), .145, .1, .18, TIMBER)
                wall.prism([(u-.25, -7.67), (u, -7.94), (u+.25, -7.67), (u, -7.39)],
                           .12, .24, GOLD)
        wall.box(0, -9.24, .074, 2*width, .16, .18, TIMBER)
        wall.box(0, -11.77, .091, 2*width, .18, .22, CUT)
        wall.box(0, -12.14, .172, 2*width+.24, .16, .31, GOLD)
        emblem = wall.offset(y=-15.03, z=-.035)
        roundel(emblem, 1.94, -.19, .071, GOLD, 18)
        roundel(emblem, 1.77, .064, .139, PORT, 18)
        snowflake(emblem.offset(z=.23), 1.51)
        for s in [-1, 1]:
            wall.box(s*(width-.17), -14.97, -.004, .23, 3.46, .31, AMBER)
            wall.beam((s*1.57, -14.19), (s*(width-.14), -13.54), .14, .067, .14, GILT)
            wall.beam((s*1.62, -15.96), (s*(width-.14), -16.47), .14, .067, .14, GILT)
        if not frontal:
            for s in [-1, 1]:
                wall.box(3.14*s, -14.93, .027, 1.97, 2.51, .24, PORT)
                wall.box(3.14*s, -14.93, .141, 1.48, 2.15, .13, CRIMSON)
                wall.prism([(s*3.14, -14.12), (s*3.14+.42, -14.95), (s*3.14, -15.78),
                            (s*3.14-.42, -14.95)], .2, .27, GILT)
        else:
            for s in [-1, 1]:
                lamp(wall.offset(x=2.57*s, y=-14.39, z=.34), 1.44)
    for dx in [-1, 1]:
        for dz in [-1, 1]:
            corner = f.offset(x=dx*4.035, z=dz*5.955, yaw=(pi/4 if dz > 0 else 3*pi/4)*dx)
            corner.box(0, -10.19, .05, .21, 4.36, .2, TIMBER)
            corner.box(0, -9.24, .049, 3.17, .16, .18, TIMBER)
            corner.box(0, -11.77, .058, 3.14, .18, .21, CUT)
            corner.box(0, -15.22, .035, .31, 3.6, .29, BRONZE)
            corner.box(0, -15.22, .18, .12, 3.6, .11, GOLD)
            lamp(corner.offset(y=-17.16, z=.37), 2.06)
            corner.box(0, -7.57, .24, 2.99, .13, .21, AMBER)


def tram(f):
    car_body(f)
    # Three brass rollers. The bottom of the central groove at z=0
    # is tangent to y=0, with the flanges extending over either side.
    for z in [-1.94, 0., 1.94]:
        axle = f.offset(y=.73, z=z, yaw=pi/2)
        roundel(axle, .73, -.33, .33, DARK, 16)
        for s in [-1, 1]:
            side = axle.offset(yaw=0 if s > 0 else pi)
            roundel(side, .84, .29, .44, GOLD, 16)
            roundel(side, .63, .43, .51, TILE, 16)
            roundel(side, .31, .49, .91, AMBER, 10)
            roundel(side, .2, .89, 1.05, GOLD, 8)
    for s in [-1, 1]:
        arm = f.offset(yaw=s*pi/2)
        arm.box(0, .73, .74, 5.19, .46, .21, BRONZE)
        arm.box(0, -.82, .73, .53, 3.38, .48, TILE)
        arm.box(0, -.82, 1.01, .17, 3.18, .08, GILT)
        for dx in [-1, 1]:
            arm.beam((1.94*dx, .71), (0, -1.46), .28, .72, .28, AMBER)
            arm.beam((.12*dx, -2.14), (3.42*dx, -5.06), .41, .71, .35, DARK)
            arm.beam((.12*dx, -2.14), (3.42*dx, -5.06), .14, .93, .14, GILT)
            anchor = arm.offset(x=dx*3.42, y=-5.17, z=.73)
            anchor.box(0, 0, 0, .97, .49, .89, OAK)
            # Staggered chain eyes tether the hanger to the roof braces.
            for j in range(8):
                u = j/7.
                lug = arm.offset(x=dx*(1.95+1.45*u), y=-.05-u*4.63, z=.72)
                link = lug.offset(yaw=pi/2 if j%2 else 0.)
                ring(link, .371, .218, .14, .07, GOLD if j%2 else AMBER, 8)
    f.box(0, -2.21, 0, 2.04, .64, .88, BRONZE)
    f.box(0, -5.19, 0, 2.71, .43, 8.31, TILE)
    f.box(0, -5.04, 0, .91, .32, 9.12, BRONZE)


def winch(f, r, spokes):
    # One hollow sheave, inset rails, riveted nave and paired curved spokes.
    ring(f, r, .83*r, .27*r, .14*r, AMBER, 32)
    ring(f, .986*r, .929*r, .056*r, .176*r, GILT, 32)
    ring(f, .87*r, .804*r, .078*r, .167*r, GOLD, 32)
    roundel(f, .264*r, -.22*r, .24*r, BRONZE, 12)
    roundel(f, .197*r, .21*r, .31*r, GOLD, 12)
    roundel(f, .14*r, .29*r, .34*r, BLUE, 8)
    roundel(f, .078*r, .33*r, .41*r, GILT, 8)
    for i in range(spokes):
        x, y = r*sin(i*tau/spokes), r*cos(i*tau/spokes)
        f.beam((.16*x, .16*y), (.89*x, .89*y), r*.111, 0, r*.16, GOLD, BRONZE)
        f.beam((.38*x, .38*y), (.82*x+.17*y, .82*y-.17*x), r*.061,
               r*.022, r*.096, AMBER)
        roundel(f.offset(x=.895*x, y=.895*y), r*.04, .139*r, .189*r, GILT, 6)


def flag(f):
    f.box(0, .17, -.24, 5.92, .24, .65, BRONZE)
    for s in [-1, 1]:
        roundel(f.offset(x=s*2.86, y=.17), .32, -.58, .18, GOLD, 6)
    f.prism([(-2.29, 0), (2.29, 0), (2.11, -12.44), (0, -10.32), (-2.11, -12.44)],
            -.31, -.04, GOLD)
    f.prism([(-2.08, -.09), (2.08, -.09), (1.89, -11.87), (0, -9.96), (-1.89, -11.87)],
            -.09, .09, CRIMSON, PORT)
    for s in [-1, 1]:
        f.prism([(s*2.07, -.09), (s*1.48, -.09), (s*1.69, -9.51)],
                .08, .14, PORT)
    f.box(0, -.52, .142, 4.23, .17, .19, GOLD)
    snowflake(f.offset(y=-5.08, z=.21), 1.62)


def buttress(f):
    f.lathe(4, (-57, 9.11), [
        (-53.62, 9.11, ASH), (-52.26, 8.47, GREY), (-51.67, 8.49, SAND),
        (-51.23, 8.31, BREEZE), (-48.29, 7.26, BONE), (-34.77, 5.31, GREY),
        (-33.61, 5.76, SAND), (-32.73, 6.16, IVORY), (-32.22, 6.26, BREEZE),
        (-31.94, 5.59, BONE), (-27.08, 5.59, IVORY), (-26.62, 6.11, AMBER),
        (-24.2, 7.71, SAND), (-22.54, 8.25, BONE)
    ], phase=pi/4)
    for yaw in [0., pi/2, -pi/2, pi]:
        feet = f.offset(yaw=yaw)
        feet.box(0, -43.11, 4.37, 3.64, 11.05, 1.63, SAND)
        feet.box(0, -43.03, 5.26, 2.63, 10.82, .34, GREY)
        feet.box(0, -43.12, 5.44, 1.96, 9.67, .19, ASH)
        feet.prism([(0, -37.39), (1.75, -40.03), (0, -42.74), (-1.75, -40.03)],
                   5.31, 5.78, BONE)
        feet.prism([(0, -38.18), (1.22, -40.03), (0, -41.97), (-1.22, -40.03)],
                   5.74, 5.98, GOLD)


def terrace(f, width, n):
    for i in range(n+1):
        x = (i/n-.5)*width
        f.box(x, 1.24, 0, .46, 2.86, .46, OAK)
        if i % 3 == 0:
            f.box(x, 2.61, 0, .72, .58, .72, AMBER)
            f.box(x, 3.01, 0, .81, .31, .81, SNOW)
        if i < n:
            f.beam((x, .31), (x+width/n, 2.3), .24, 0., .31, CUT)
            f.beam((x, 2.31), (x+width/n, .31), .24, .06, .31, LOG)
    f.box(0, 2.42, 0, width+.39, .43, .71, TIMBER)
    f.box(0, 2.71, 0, width+.42, .22, .79, BREEZE)


def station(f):
    # The front wall opens around a genuine 16 m throat. The sill is
    # just under the car floor and the drum is level with the cable.
    for x in [-16.4, 16.4]:
        for z in [-9.47, -40.48]:
            buttress(f.offset(x=x, z=z))
    f.box(0, -37.86, -24.88, 30.41, 38.28, 32.23, GREY)
    f.box(0, -48.13, -24.88, 32.12, 3.14, 33.43, SAND)
    f.box(0, -46.39, -24.88, 32.47, .47, 33.69, BREEZE)
    for yaw in [0, pi]:
        wall = f.offset(z=-24.88, yaw=yaw).offset(z=16.14)
        for dx in [-6.31, 0, 6.31]:
            lancet(wall.offset(x=dx, y=-41.67), 1.47, 12.91, False)
        wall.box(0, -26.07, .21, 27., 1.07, 1.91, BONE)
        wall.box(0, -25.43, .39, 27.64, .51, 2.04, BREEZE)
    for s in [-1, 1]:
        wall = f.offset(z=-24.88, yaw=s*pi/2).offset(z=15.27)
        for dx in [-6.31, 0, 6.31]:
            lancet(wall.offset(x=dx, y=-41.67), 1.47, 12.91, False)
        # Twin cantilevered approaches rise from the lower terrace.
        for i in range(19):
            step = f.offset(x=s*20.13, z=-37.81+1.36*i, y=-42.37+1.03*i)
            step.box(0, 0, 0, 9.82, 1.42, 1.52, GREY)
            step.box(0, .76, 0, 9.91, .22, 1.44, BREEZE)
            if i % 3 == 0:
                step.box(s*4.33, 1.94, 0, .43, 3.61, .48, TIMBER)
        stairs = f.offset(x=s*24.46, z=-37.81, yaw=-pi/2)
        stairs.beam((-.77, -43.04), (25.91, -22.81), 2.52, s*2.63, 4.21, SAND)
        stairs.beam((-.77, -39.23), (25.91, -19.04), .43, 0., .61, GOLD)
        f.box(s*20.06, -42.61, -42.31, 10.14, 1.91, 8.11, BONE)
        f.box(s*20.06, -41.49, -42.31, 10.34, .41, 8.44, SNOW)
    # Break up the deck along the stairs.
    f.box(0, -22.39, -25.41, 36.22, 4.18, 49.18, BONE)
    f.box(0, -20.71, -25.41, 36.81, .54, 49.81, AMBER)
    f.box(0, -20.1, -25.41, 36.93, .67, 49.82, SNOW)
    for s in [-1, 1]:
        for z, length in [(-7.41, 13.12), (-44.73, 10.21)]:
            f.box(s*20.33, -22.28, z, 10.62, 3.97, length, BONE)
            f.box(s*20.33, -20.69, z, 10.87, .52, length+.34, AMBER)
            f.box(s*20.33, -20.06, z, 11.08, .74, length+.48, SNOW)
        terrace(f.offset(x=s*16.61, y=-19.79, z=-1.14), 16.14, 6)
        terrace(f.offset(x=s*24.89, y=-19.79, z=-7.43, yaw=s*pi/2), 12.37, 5)
    terrace(f.offset(y=-19.79, z=-49.37, yaw=pi), 49.23, 16)
    f.box(0, -7., -34., 36.08, 25.89, 22.84, LOG)
    # Deep-timber pilot's portal and a separate rear boarding room.
    f.box(0, -7.06, -22.48, 18.89, 25.65, .57, DARK)
    for sign in [-1, 1]:
        f.box(sign*13.83, -7.32, -15.08, 8.43, 25.16, 19.71, OAK)
        f.box(sign*9.08, -7.26, -13.92, 1.52, 25.26, 18.52, TIMBER)
        f.box(sign*8.88, -7.47, -4.28, .51, 24.61, .61, GILT)
        f.box(sign*7.33, -19.24, -11.41, 2.39, 1.34, 21.67, BLUE)
        f.box(sign*7.33, -18.49, -11.41, 2.02, .43, 21.71, GOLD)
        inner = f.offset(x=8.29*sign, z=-13.09, yaw=-sign*pi/2)
        for dx in [-5.41, 0, 5.41]:
            lancet(inner.offset(x=dx, y=-15.42), 1.43, 9.26, False)
        front = f.offset(x=13.93*sign, z=-5.12)
        for x in [-2.09, 2.09]:
            lancet(front.offset(x=x, y=-16.73), 1.21, 9.02, False)
        front.box(0, -6.49, .22, 8.46, .69, .96, CUT)
        winch(front.offset(y=-1.47, z=.89), 4.03, 10)
        flag(f.offset(x=21.09*sign, y=-2.49, z=-4.16))
        f.box(21.09*sign, -7.28, -5.41, .88, 25.61, .89, OAK)
        f.box(21.09*sign, -2.18, -4.76, 6.51, .65, 1.29, TIMBER)
        lamp(f.offset(x=21.09*sign, y=4.57, z=-5.41), 3.86)
        # A broad windlass faces each side of the flight path.
        side = f.offset(x=18.09*sign, z=-25.31, yaw=sign*pi/2)
        side.box(0, -7.31, .02, 39.21, 25.03, .58, OAK)
        for y in [-18.94, -10.41, 4.07]:
            side.box(0, y, .42, 40.54, .94, 1.06, TIMBER)
            side.box(0, y+.5, .53, 40.61, .18, 1.18, GOLD)
        for i in range(8):
            dx = 5.47*(i-3.5)
            side.box(dx, -7.23, .52, .68, 23.86, 1.38, TIMBER)
        for i in range(7):
            dx = 5.47*(i-3)
            lancet(side.offset(x=dx, y=-17.58, z=.3), 1.41, 5.82, False)
            if i in [0, 1, 5, 6]:
                lancet(side.offset(x=dx, y=-8.96, z=.31), 1.58, 11.34, False)
        roundel(side.offset(y=-3.22), 7.66, .75, 1.53, BLUE, 24)
        winch(side.offset(y=-3.22, z=2.76), 6.94, 14)
        for dx in [-16.29, 16.29]:
            for j in [-1, 1]:
                side.beam((dx, 1.21), (dx+2.82*j, 5.28), .65, 1.27, 2.11, CUT)
    rear = f.offset(z=-45.51, yaw=pi)
    for dx in [-14.88, -9.92, -4.96, 0, 4.96, 9.92, 14.88]:
        lancet(rear.offset(x=dx, y=-16.96), 1.41, 11.82, False)
        rear.box(dx, -2.78, .29, 4.87, .81, .92, TIMBER)
    # The horizontal cable terminates exactly at Godot (0,0,0).
    f.prism([(.18*cos(i*pi/4), .18*sin(i*pi/4)) for i in range(8)], -23.31, 0., AMBER)
    for z in [-2.11, -12.35, -20.48]:
        drum = f.offset(z=z, y=-1.51, yaw=pi/2)
        roundel(drum, 1.51, -1.18, 1.18, ASH, 16)
        for sign in [-1, 1]:
            flange = drum.offset(yaw=pi if sign < 0 else 0)
            roundel(flange, 1.78, 1.17, 1.49, GOLD, 16)
            roundel(flange, .94, 1.47, 1.81, TILE)
            roundel(flange, .48, 1.74, 2.14, AMBER)
            flange.box(0, 2.71, 1.81, .77, 6.62, .54, TIMBER)
    # Sweeping indigo gable with frost-edged fascia and powder accents.
    roof = f.offset(z=-25.52)
    slopes = [(-24.21, 3.64), (-18.3, 6.01), (-11.52, 9.96), (-4.08, 17.42),
              (0., 21.75), (4.08, 17.42), (11.52, 9.96), (18.3, 6.01), (24.21, 3.64)]
    roof.prism([(-18.31, 4.36), (18.31, 4.36)] + slopes[-2:0:-1], -20.21, 20.21, OAK)
    for i, (a, b) in enumerate(zip(slopes, slopes[1:])):
        x, y = a
        u, v = b
        roof.prism([a, b, (u, v+1.12), (x, y+1.12)], -23.83, 23.31, TILE, BLUE)
        roof.prism([(x, y+1.11), (u, v+1.11), (u, v+1.73), (x, y+1.73)],
                   -23.94, 23.4, FROST, SNOW)
        for z in [-23.98, 23.51]:
            roof.beam(a, b, .61, z, .43, TIMBER)
            roof.beam((x, y+.37), (u, v+.37), .17, z, .51, GILT)
    for facing in [0., pi]:
        front = roof.offset(yaw=facing).offset(z=20.28)
        front.box(0, 4.36, .61, 43.24, .92, 1.67, TIMBER)
        front.box(0, 4.93, .83, 43.26, .27, 1.96, GOLD)
        for x in [-10.89, -6.91, 6.91, 10.89]:
            lancet(front.offset(x=x, y=5.86), 1.29, 4.61 if abs(x)>8 else 7.92, False)
        front.box(0, 12.62, .17, 1., 17.09, .74, TIMBER)
        roundel(front.offset(y=11.19), 4.44, .32, .86, GILT, 24)
        roundel(front.offset(y=11.19), 4.04, .79, 1.01, BLUE, 24)
        snowflake(front.offset(y=11.19, z=1.23), 3.43)
    for sign in [-1, 1]:
        side = roof.offset(yaw=sign*pi/2).offset(z=23.95)
        for i in range(26):
            side.icicle(-22.53+i*1.76, 5.06, .28, 1.09+abs(sin(i*.78))*1.54, .22)
        # Slaty dormers face both approaches, preserving the silhouette at distance.
        for i in [-1, 0, 1]:
            dormer = side.offset(x=13.06*i, y=9.22, z=-7.37)
            dormer.prism([(-3.53, -2.26), (3.53, -2.26), (3.53, 2.16),
                          (0, 5.88), (-3.53, 2.16)], -7.98, 0, TIMBER, BLUE)
            for j in [-1, 1]:
                dormer.beam((0, 5.76), (j*4.28, 1.13), 1.17, -3.7, 8.97, TILE)
                dormer.beam((0, 6.49), (j*4.28, 1.86), .68, -3.7, 9.14, SNOW)
                dormer.beam((0, 5.64), (j*4.28, 1.01), .26, .88, .23, GOLD)
            lancet(dormer.offset(y=-.71), 1.29, 4.52, False)


if __name__ == "__main__":
    import bpy
    QA.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = [art.paint("Royal walnut and powdered slate"),
            art.paint("Carriage lanterns", (1., .51, .114))]
    built = [art.build(builder, 42000, mats) for builder in [station, tram]]
    report = [r for _, r in built]
    assert sum(r["triangles"] for r in report) < 42000
    assert sum(r["draws"] for r in report) < 10
    terminal, carriage = report
    assert terminal["max"][2] == 0. and terminal["min"][2] >= -52.
    assert terminal["min"][1] == -57 and terminal["max"][1] < 24
    assert carriage["min"][1] == -18.99 and carriage["max"][1] < 2.
    assert abs(carriage["min"][0]+carriage["max"][0]) < .01
    assert abs(carriage["min"][2]+carriage["max"][2]) < .01
    (QA/"glb-audit.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"frost_tram.blend"))
