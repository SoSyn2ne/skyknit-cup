"""Snowbound village and ice shelf for Frost Citadel.

Build with Blender 4.5 in background, with -- --preview for a CPU proof.
Coordinates below are metres in Godot, +Y up, +Z toward the arriving pilot.
The archive retains the six meshes as separate objects and the exported
instances each have their origin on the placement plane.
"""
from __future__ import annotations

import bpy
import json
import struct
import sys
from math import cos, sin, hypot, pi, tau
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "godot/art/frost"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_village"
PINE, NEEDLE, SPRUCE = "193346", "21455A", "376378"
ICE, SHADE, FROST, SNOW, BREEZE = "70CEE5", "6D88BB", "BDDDF9", "F6FCFF", "DDEAFF"
INK, SOOT, TIMBER, OAK, LOG, CUT, GRAIN = "25213B", "392336", "58283A", "7A3A35", "AB5940", "CC8053", "DF9E64"
ASH, GREY, SAND, BONE, IVORY = "4A516F", "75738E", "A08B8A", "D8C5AD", "F4E2C1"
BLUE, TILE, TILE_EDGE = "1E2B58", "314985", "4B68A1"
RED, PINK, AMBER, GOLD = "AD1C3C", "E04B45", "C47438", "FFBF4E"
HONEY, SUN, GLASS, CORAL = "FF9D24", "FFDF74", "65E5F9", "FF577A"
rng = Random(7629)
points, faces, colors = [], [], []


def face(ids, color):
    faces.append(ids)
    colors.append(color)


def join(a, b, color):
    for i in range(len(a)):
        tint = color[i % len(color)] if isinstance(color, (list, tuple)) else color
        face([a[i - 1], a[i], b[i], b[i - 1]], tint)


class Frame:
    """Rotate the modelling plane around Y for different façades and wings."""

    def __init__(self, x=0, y=0, z=0, yaw=0):
        self.x, self.y, self.z, self.yaw = x, y, z, yaw
        self.c, self.s = cos(yaw), sin(yaw)

    def offset(self, x=0, y=0, z=0, yaw=0):
        return Frame(*self.pos(x, y, z), self.yaw + yaw)

    def pos(self, x, y, z):
        return self.x + x*self.c + z*self.s, self.y + y, self.z + z*self.c - x*self.s

    def v(self, x, y, z):
        gx, gy, gz = self.pos(x, y, z)
        points.append((gx, -gz, gy))
        return len(points) - 1

    def prism(self, shape, back, front, color, edge=None):
        area = sum(shape[i-1][0]*y - x*shape[i-1][1] for i, (x, y) in enumerate(shape))
        if area < 0:
            shape = shape[::-1]
        low = [self.v(x, y, back) for x, y in shape]
        high = [self.v(x, y, front) for x, y in shape]
        face(low[::-1], color)
        join(low, high, edge or color)
        face(high, color)

    def box(self, x, y, z, w, h, d, color, edge=None):
        a, b, c = w/2, h/2, d/2
        self.prism([(x-a, y-b), (x+a, y-b), (x+a, y+b), (x-a, y+b)],
                   z-c, z+c, color, edge)

    def glazing(self, x, y, z, w, h, color):
        # Front-only inlays are bounded by deeper timber reveals.
        face([self.v(x+dx*w/2, y+dy*h/2, z)
              for dx, dy in [(-1,-1), (1,-1), (1,1), (-1,1)]], color)

    def beam(self, a, b, width, z, depth, color, edge=None):
        dx, dy = b[0]-a[0], b[1]-a[1]
        scale = width / (2*hypot(dx, dy))
        u, v = -dy*scale, dx*scale
        self.prism([(x+u, y+v) for x, y in [a, b]] + [(x-u, y-v) for x, y in [b, a]],
                   z-depth/2, z+depth/2, color, edge)

    def lathe(self, n, base, rings, x=0, z=0, phase=0):
        def rim(y, r):
            return [self.v(x+r*sin(i*tau/n+phase), y, z+r*cos(i*tau/n+phase))
                    for i in range(n)]
        shape = rim(*base)
        face(shape[::-1], INK)
        for y, r, color in rings:
            new = rim(y, r)
            join(shape, new, color)
            shape = new
        face(shape, color[0] if isinstance(color, (tuple, list)) else color)

    def icicle(self, x, y, z, h, r):
        phase = rng.random()*tau
        top = [self.v(x+sin(i*tau/4+phase)*r, y, z+cos(i*tau/4+phase)*r) for i in range(4)]
        tip = self.v(x+h*rng.uniform(-.09, .09), y-h, z+.04*h)
        face(top, FROST)
        for i, color in enumerate([FROST, ICE, SHADE, BREEZE]):
            face([top[i-1], tip, top[i]], color)


def chimney(f, height, width):
    f.box(0, height/2, 0, width, height, width*.8, GREY)
    for scale, dy, h, c in [(1.14, -1.4, .25, SAND), (1.24, -.65, .53, ASH),
                            (1.31, -.28, .23, BONE), (1.34, 0, .42, SNOW)]:
        f.box(0, height+dy, 0, width*scale, h, width*.8*scale, c)
    for x in [-.19, .19]:
        f.lathe(7, (height, .15*width), [(height+.58, width*.16, OAK),
                                             (height+.82, width*.21, TIMBER)], x=x*width)


def gable(f, half, depth, eave, crown, base, color, detailed=True):
    """Scooped roof with a carved verge, a heavy snow mantle and thin icicles."""
    over = half + 1.65
    ridge = [(0, crown), (half*.48, crown*.61+eave*.39-.72), (half, eave),
             (over, eave - .32)]
    shell = [(s*x, y) for s in [-1, 1] for x, y in (ridge[:0:-1] if s == -1 else ridge)]
    f.prism([(-half, base), (half, base)] + shell[-2:0:-1], -depth, depth, color)
    length = depth + (1.42 if detailed else .9)
    for s in [-1, 1]:
        for i, ((x, y), (u, v)) in enumerate(zip(ridge, ridge[1:])):
            a, b = (s*x, y), (s*u, v)
            body = [a, b, (s*u, v+.68), (s*x, y+.68)]
            f.prism(body, -length, length, TILE, BLUE)
            thick = [.86, 1.02, 1.32, 1.17]
            if not detailed:
                thick = [.52, .62, .88, .69]
            f.prism([(s*x, y+.66), (s*u, v+.66), (s*u, v+.66+thick[i+1]),
                     (s*x, y+.66+thick[i])], -length-.13, length+.13, BREEZE, SNOW)
            for direction in [-1, 1]:
                front = f.offset(yaw=0 if direction == 1 else pi)
                front.beam(a, b, .55, length+.08, .26, OAK)
                front.beam((s*x, y+.24), (s*u, v+.24), .095, length+.246, .13, GRAIN)
                if detailed:
                    for j in range(2 if i == 2 else 3):
                        t = rng.uniform(.09, .95)
                        front.icicle(s*(x+t*(u-x)), y+t*(v-y)+.63, length+.17,
                                     rng.uniform(.58, 1.67), rng.uniform(.066, .19))
        if detailed:
            for j in range(22):
                f.icicle(s*(over-.04), eave+.35, rng.uniform(-length, length),
                         rng.uniform(.46, 2.22), rng.uniform(.085, .24))
        f.box(s*(over-.34), eave+.04, 0, .38, .45, 2*length+.22, TIMBER)
        # Snow thickens into cornices that break up the straight eaves.
        if detailed:
            for i in range(6):
                z = (i-2.5)*length*.31
                bank = f.offset(x=s*(over-.61), y=eave+1.58, z=z, yaw=pi/2)
                span = length*.184
                bulge = .14+.28*abs(sin(i*13.4+depth*s))
                bank.prism([(-span, -.39), (span, -.39), (span, -.08),
                            (.57*span, bulge*.94), (-.23*span, bulge), (-span, -.11)],
                           -.7, .7, SNOW, BREEZE)
    for side in [0, pi]:
        front = f.offset(z=0, yaw=side)
        front.box(0, crown-.34, length+.05, .51, 1.46, .58, TIMBER)
        front.prism([(0, crown-1.38), (.53, crown-.44), (0, crown+.35),
                     (-.53, crown-.44)], length+.31, length+.47, AMBER)
        front.prism([(0, crown-1.), (.29, crown-.42), (0, crown+.04),
                     (-.29, crown-.42)], length+.46, length+.53, GOLD)


def dormer(f, half=1.82):
    """A little light well cut across the roof slope."""
    shape = [(-half, -1.72), (half, -1.72), (half, 1.15), (0, 3.21), (-half, 1.15)]
    f.prism(shape, -4.18, 0, TIMBER, OAK)
    f.prism([(-1.08, -.62), (1.08, -.62), (1.08, 1.06), (0, 2.13), (-1.08, 1.06)],
            -.14, .16, GRAIN)
    f.prism([(-.88, -.42), (.88, -.42), (.88, .96), (0, 1.84), (-.88, .96)],
            .12, .21, HONEY)
    f.glazing(0, .61, .23, .16, 2.34, OAK)
    f.glazing(0, .75, .25, 1.87, .1, OAK)
    for s in [-1, 1]:
        edge = (half+.43)*s
        f.beam((0, 3.22), (edge, .67), .44, -1.91, 5.01, TILE)
        f.beam((0, 3.76), (edge, 1.21), .66, -1.91, 5.17, BREEZE, SNOW)
        f.beam((0, 3.07), (edge, .52), .19, .65, .19, GOLD)


def window(f, w=1.74, h=2.1, shutters=False, tint=HONEY):
    f.box(0, 0, .04, w+.46, h+.51, .27, SOOT)
    f.glazing(0, 0, .184, w+.11, h+.12, GRAIN)
    f.glazing(0, 0, .193, w-.14, h-.18, tint)
    f.glazing(0, .04, .203, .115, h+.05, OAK)
    f.glazing(0, h*.12, .207, w+.08, .12, TIMBER)
    f.box(0, -h/2-.17, .29, w+.69, .22, .51, OAK)
    f.box(0, -h/2-.045, .45, w+.58, .13, .29, SNOW)
    if shutters:
        for side in [-1, 1]:
            x = side*(w*.5+.52)
            f.box(x, 0, .17, .54, h+.15, .23, RED)
            f.beam((x-.23, -h/2+.17), (x+.23, h/2-.17), .12, .32, .08, PINK)
            for y in [-h*.37, h*.37]:
                f.glazing(x, y, .374, .57, .11, GOLD)


def railing(f, half, floor, depth, n):
    f.box(0, floor, depth*.5, 2*half+.58, .42, depth+.18, OAK, TIMBER)
    f.box(0, floor+.23, depth+.015, 2*half+.37, .15, .37, CUT)
    for s in [-1, 1]:
        f.box(s*half, floor+.77, depth*.5, .29, 1.34, depth, OAK)
        f.box(s*half, floor+1.53, depth*.5, .48, .29, depth+.14, BREEZE)
    for i in range(n+1):
        x = half*(i*2/n-1)
        f.box(x, floor+.86, depth, .26, 1.24, .36, LOG)
        if i < n:
            dx = half*2/n
            f.beam((x, floor+.25), (x+dx, floor+1.37), .155, depth-.04, .19, CUT)
            f.beam((x, floor+1.37), (x+dx, floor+.25), .155, depth-.04, .19, GRAIN)
        if i % 2 == 0:
            f.prism([(x, floor+.4), (x+.34, floor+.85), (x, floor+1.35),
                     (x-.34, floor+.85)], depth+.2, depth+.24, RED)
    f.box(0, floor+1.39, depth, 2*half+.44, .27, .55, TIMBER)
    f.box(0, floor+1.58, depth, 2*half+.57, .2, .63, SNOW)


def doorway(f, width=2., h=3.12):
    w = width*.5
    f.box(0, h/2, .09, width+.78, h+.33, .31, SOOT)
    f.box(0, h/2, .29, width+.26, h+.11, .21, CUT)
    f.box(0, h/2, .38, width, h, .15, OAK)
    f.box(0, h*.69, .46, width*.64, h*.3, .17, HONEY)
    f.box(0, h*.69, .57, .115, h*.32, .11, SOOT)
    f.box(0, h*.69, .57, width*.69, .105, .13, SOOT)
    for y in [.28, h-.28]:
        f.box(0, y, .48, width, .19, .13, TIMBER)
    f.box(w*.69, h*.4, .54, .21, .21, .26, GOLD)
    for i in range(3):
        f.box(0, -.49+i*.19, 1.25-i*.44, width+1.28-i*.14, .42, .63, GREY)
        f.box(0, -.27+i*.19, 1.34-i*.44, width+1.23-i*.14, .09, .46, BREEZE)


def chalet(f):
    # Deep eaves and exposed beam ends. The rear overhang faces the lake.
    f.box(0, .46, 0, 16.14, 6.92, 13.26, SAND)
    f.box(0, .33, 0, 16.5, .65, 13.62, ASH)
    f.box(0, 3.92, 0, 16.48, .51, 13.55, TIMBER)
    gable(f, 8., 6.5, 9.7, 17.75, 4., OAK)
    chimney(f.offset(x=4.67, z=-3.4), 16.8, 1.43)
    for i in range(11):
        c = [LOG, OAK, LOG, CUT, OAK][i % 5]
        f.box(0, 4.34+i*.5, 0, 16.68+(i%2)*.36, .475, 13.28, c)
        if i % 2 == 1:
            for x in [-7.69, 7.69]:
                f.box(x, 4.34+i*.5, 0, .46, .47, 14.43, GRAIN, LOG)
    for yaw in [0, pi]:
        front = f.offset(yaw=yaw).offset(z=6.65)
        doorway(front.offset(y=.41))
        for s in [-1, 1]:
            window(front.offset(x=s*4.72, y=2.13), 1.89, 1.98, True)
            window(front.offset(x=s*4.41, y=6.48), 2., 2.56, True, SUN)
            front.box(s*6.83, 6.9, .22, .45, 5.78, .43, TIMBER)
            front.beam((s*6.89, 7.8), (s*8.69, 9.69), .45, .27, .62, TIMBER)
            front.beam((s*6.08, 9.69), (s*1.8, 13.76), .43, .22, .48, CUT)
            front.box(s*3.6, 11., .21, .37, 2.63, .57, TIMBER)
            front.offset(x=s*5.83, yaw=-pi/2).beam((.03, 2.41), (1.92, 4.01), .44, 0, .44, OAK)
        front.box(0, 9.62, .25, 16.83, .61, .74, TIMBER)
        front.box(0, 10.04, .31, 15.94, .17, .51, GRAIN)
        front.box(0, 15.43, .17, .35, 3.97, .43, TIMBER)
        window(front.offset(y=6.46), 2.13, 2.62, tint=HONEY)
        window(front.offset(y=12.02, z=.11), 2.57, 2.22, True, SUN)
        railing(front, 6.68, 4.08, 2.13, 11)
    for yaw in [pi/2, -pi/2]:
        side = f.offset(yaw=yaw).offset(z=8.14)
        dormer(side.offset(x=(-2.28 if yaw > 0 else -.71), y=13.48, z=-1.3))
        for x in [-3.67, 0, 3.67]:
            window(side.offset(x=x, y=2.02), 1.53, 1.92)
            window(side.offset(x=x, y=6.48, z=.39), 1.76, 2.51, True)
        for x in [-5.92, -1.84, 1.84, 5.92]:
            side.box(x, 8.93, .6, .44, 1.33, 1.24, TIMBER)


def lodge(f):
    # Oak truss roadside inn, stone arcade, twin high cross gables and a hanging sun sign.
    f.box(0, .86, 0, 37.08, 7.72, 17., GREY)
    f.box(0, .26, 0, 37.29, 1.12, 17.43, ASH)
    f.box(0, 4.73, 0, 37.62, .53, 17.61, TIMBER)
    gable(f.offset(yaw=pi/2), 8.45, 18.37, 13.74, 22.97, 4.82, BONE)
    for yaw in [0, pi]:
        front = f.offset(yaw=yaw).offset(z=8.54)
        for x in [-15.9, -10.6, -5.3, 0, 5.3, 10.6, 15.9]:
            if x != 0 and (yaw == pi or abs(x) < 5.8):
                window(front.offset(x=x, y=2.68), 2.24, 2.58, tint=HONEY)
            if yaw == pi or abs(x) < 5.8:
                window(front.offset(x=x, y=7.49), 2.47, 2.92, True, SUN)
                window(front.offset(x=x, y=11.61), 2.2, 2.28)
        for i in range(8):
            x = 5.24*i-18.34
            front.box(x, 9.18, .13, .41, 8.86, .53, OAK)
            front.box(x, 2.62, .07, .73, 4., .36, SAND)
            if i < 7:
                for dx in [0., 5.24]:
                    front.beam((x+dx, 10.16), (x+2.62, 13.67), .34, .09, .37, LOG)
        for y in [5.12, 9.56, 13.48]:
            front.box(0, y, .22, 37.71, .46, .59, TIMBER)
            front.box(0, y+.24, .42, 37.44, .09, .22, CUT)
        doorway(front.offset(y=.5), 2.84, 3.58)
        if yaw == pi:
            railing(front, 15.33, 4.86, 1.76, 18)
            for x in [-9.71, 9.71]:
                dormer(front.offset(x=x, y=17.92, z=-1.31))
        else:
            dormer(front.offset(y=17.92, z=-1.31))
    for s in [-1, 1]:
        wing = f.offset(x=s*11.86, z=7.07)
        wing.box(0, .8, 0, 10.85, 7.6, 9.51, SAND)
        gable(wing, 5.34, 4.67, 15.07, 24.51 if s > 0 else 21.95, 4.21, LOG)
        facade = wing.offset(z=4.77)
        for x in [-2.22, 2.22]:
            window(facade.offset(x=x, y=2.7), 2.1, 2.39)
            window(facade.offset(x=x, y=7.62), 2.47, 3.09, True, SUN)
            window(facade.offset(x=x, y=12.24), 2.18, 2.36, True)
        for y in [4.72, 9.91, 14.81]:
            facade.box(0, y, .13, 11.07, .61, .66, TIMBER)
            facade.box(0, y+.32, .32, 10.69, .09, .28, GRAIN)
        for x in [-5, 0, 5]:
            facade.box(x, 9.71, .09, .49, 9.68, .59, OAK)
        railing(facade, 5.04, 4.9, 1.97, 8)
        for side in [-1, 1]:
            facade.beam((side*4.75, 14.92), (side*.95, 19.32), .36, .12, .42, OAK)
        window(facade.offset(y=17.28), 1.95, 2.59, False, SUN)
        end = f.offset(yaw=pi/2*s).offset(z=18.55)
        for x in [-4.97, 0, 4.97]:
            for y in [2.69, 7.06, 11.67]:
                window(end.offset(x=x, y=y), 2.04, 2.55, True)
        for y in [9.42, 13.64]:
            end.box(0, y, .18, 17.32, .57, .73, TIMBER)
        for x in [-8.11, -2.45, 2.45, 8.11]:
            end.box(x, 9.16, .17, .47, 9.13, .57, TIMBER)
        window(end.offset(y=16.81), 3.24, 3.28, True, SUN)
        chimney(f.offset(x=s*14.95, z=-2.98), 25.28 if s < 0 else 27.91, 2.11)
    porch = f.offset(z=10.91)
    for x in [-5.06, -2.61, 2.61, 5.06]:
        post = porch.offset(x=x, z=1.49)
        post.lathe(8, (-1., .44), [(1.18, .53, GREY), (1.45, .49, SAND),
                                    (1.6, .42, AMBER), (4.09, .31, OAK), (4.46, .56, CUT),
                                    (4.97, .64, TIMBER)])
        post.box(0, 5.01, 0, 1.24, .43, 1.02, LOG)
    porch.box(0, 5.46, .17, 12.32, .57, 5.67, TIMBER)
    porch.box(0, 5.97, .17, 12.61, .49, 5.72, SNOW)
    for x in [-3.82, 3.82]:
        porch.box(x, 4.66, 1.97, .11, 1.04, .11, INK)
        porch.lathe(6, (3., .16), [(3.35, .36, AMBER), (4.34, .38, SUN), (4.56, .58, AMBER),
                                     (4.84, .12, TIMBER)], x=x, z=1.97)
    # The gilded sun emblem has a burgundy field, pierced metal spokes and two points.
    sign = porch.offset(y=5.75, z=3.12)
    sign.prism([(-1.24, .94), (1.24, .94), (1.11, -.83), (0, -1.49), (-1.11, -.83)],
               -.21, .01, AMBER)
    sign.prism([(-1.12, .84), (1.12, .84), (.98, -.76), (0, -1.31), (-.98, -.76)],
               0., .12, RED)
    for i in range(12):
        x, y = sin(i*pi/6), cos(i*pi/6)
        sign.beam((x*.24, y*.24-.12), (x*.79, y*.79-.12), .12, .18, .13, GOLD)
    sign.prism([(.47*sin(a*pi/6), .47*cos(a*pi/6)-.12) for a in range(12)], .19, .31, SUN)


def lancet(front, w, h, stained=True):
    def arch(a, b, y):
        return [(-a, y), (a, y), (a, y+b-a*1.32), (a*.61, y+b-a*.58),
                (0, y+b), (-a*.61, y+b-a*.58), (-a, y+b-a*1.32)]
    front.prism(arch(w+.49, h+.92, -.34), -.24, .11, BONE, SAND)
    front.prism(arch(w+.24, h+.42, -.14), .06, .19, GOLD, AMBER)
    front.prism(arch(w+.11, h+.25, -.1), .18, .23, BLUE)
    front.prism(arch(w, h, 0), .22, .29, GLASS if stained else HONEY)
    front.box(0, -.24, .28, w*2+1.22, .39, .59, IVORY, SAND)
    front.box(0, -.05, .4, w*2+1.12, .16, .44, SNOW)
    if stained:
        for q in [-1, 1]:
            front.offset(x=q*w*.51).prism(arch(w*.365, h-w*1.64, .22),
                                            .29, .34, SUN if q == 1 else HONEY)
        front.box(0, h*.425, .391, .14, h*.87, .12, BLUE)
        for v in [.26, .55]:
            y = v*h
            front.box(0, y, .39, w*2, .124, .11, TILE)
            front.prism([(-w*.63, y), (0, y+1.02), (w*.63, y), (0, y-1.02)],
                        .42, .46, CORAL, AMBER)
        top = h-w*1.22
        front.prism([(0, top+.72), (w*.58, top), (0, top-.72), (-w*.58, top)],
                    .36, .44, SUN, GOLD)
    else:
        front.box(0, h*.46, .34, .16, h*.92, .11, OAK)
        front.box(0, h*.57, .36, w*2, .16, .13, OAK)


def rose(f, r, count):
    for scale, z, tint in [(1, .13, IVORY), (.925, .23, AMBER), (.87, .3, GOLD), (.815, .41, BLUE)]:
        f.prism([(sin(tau*j/(2*count))*r*scale, cos(tau*j/(2*count))*r*scale)
                 for j in range(2*count)], z-.25, z, tint)
    for i in range(count):
        a = i*tau/count
        diamond = [(k*r*sin(a+da), k*r*cos(a+da))
                   for k, da in [(.16, 0), (.48, -2.7/count), (.76, 0), (.48, 2.7/count)]]
        f.prism(diamond, .35, .45, [RED, SUN, ICE, SUN][i%4])
        f.beam((r*.12*sin(a), r*.12*cos(a)), (r*.8*sin(a), r*.8*cos(a)), .096, .49, .11, GOLD)
    f.prism([(r*.2*sin(i*pi/4), r*.2*cos(i*pi/4)) for i in range(8)], .47, .58, SUN)


def chapel(f):
    gable(f, 9.08, 16., 15.97, 26.42, -3., IVORY)
    f.box(0, -.47, 0, 18.75, 5.09, 32.39, GREY)
    f.box(0, 2.08, 0, 19.09, .63, 32.64, BONE)
    f.box(0, 2.42, 0, 18.95, .18, 32.56, SNOW)
    for s in [-1, 1]:
        front = f.offset(yaw=s*pi/2).offset(z=9.12)
        for x in [-12., -6., 0., 6., 12.]:
            lancet(front.offset(x=x, y=4.29), 1.56, 9.27)
        for x in [-15., -9., -3., 3., 9., 15.]:
            pier = front.offset(x=x)
            pier.box(0, 3.83, .86, 1.59, 9.23, 2.09, BONE)
            pier.box(0, 9.24, .38, 1.37, 9.65, 1.49, IVORY)
            pier.box(0, 8.27, .89, 1.85, .59, 2.53, SAND)
            pier.box(0, 8.71, .89, 1.94, .33, 2.57, SNOW)
            pier.box(0, 13.96, .63, 1.71, .46, 1.97, GOLD)
            pier.lathe(4, (14.14, 1.39), [(14.84, 1.45, FROST), (17.41, .66, TILE),
                                          (18.04, .87, SNOW), (20.54, .29, TILE),
                                          (20.96, .39, GOLD), (21.64, .06, GOLD)],
                       z=1.41, phase=pi/4)
        front.box(0, 15.46, .22, 31.98, .67, .84, BONE)
        front.box(0, 15.87, .43, 32.32, .21, .83, GOLD)
        for x in [-9., 0., 9.]:
            dormer(front.offset(x=x, y=20.83, z=-2.29))
    rear = f.offset(yaw=pi).offset(z=16.)
    for x in [-5.35, 0, 5.35]:
        lancet(rear.offset(x=x, y=4.14), 1.85, 10.02)
    rose(rear.offset(y=18.43), 2.75, 12)
    # The tower straddles the front bay. Alpine gold star instead of a cross finial.
    tower = f.offset(z=12.41)
    tower.box(0, 11.82, 0, 10.92, 29.64, 11.13, BONE)
    tower.box(0, 1.12, 0, 11.42, 3.58, 11.68, GREY)
    for s in [-1, 1]:
        for t in [-1, 1]:
            pier = tower.offset(x=s*5.13, z=t*5.18)
            pier.box(0, 12.94, 0, 1.44, 26.75, 1.46, IVORY)
            pier.box(0, 9.49, 0, 1.82, .65, 1.81, AMBER)
            pier.box(0, 19.16, 0, 1.97, .68, 1.92, GOLD)
            pier.box(0, 19.63, 0, 2.02, .39, 1.98, SNOW)
    front = tower.offset(z=5.62)
    front.box(0, 1.26, .07, 7.13, 4.91, 1.22, ASH)
    doorway(front.offset(y=.26, z=.65), 4.18, 5.21)
    for s in [-1, 1]:
        front.beam((s*4.12, 5.14), (0., 8.41), .77, .91, 2.64, TILE)
        front.beam((s*4.23, 5.58), (0., 8.91), .53, .96, 2.79, SNOW)
        front.box(s*3.62, 2.86, 1.24, .61, 5.94, .83, BONE)
        front.box(s*3.62, 4.38, 1.78, .34, 1.31, .37, SUN)
        lancet(f.offset(x=s*7.34, y=4.04, z=16.06), .81, 9.06, False)
    rose(front.offset(y=13.57), 4.05, 16)
    for s in [-1, 1]:
        lancet(front.offset(x=s*1.76, y=20.91), 1.12, 4.21, False)
    tower.lathe(8, (25.66, 7.63), [(26.22, 8.12, AMBER), (26.86, 8.25, IVORY),
                                    (27.08, 8.46, SNOW), (29.64, 6.1, TILE), (30., 6.21, GOLD),
                                    (30.55, 6.58, BONE), (30.79, 6.66, SNOW), (31.18, 5.62, IVORY),
                                    (39.13, 5.62, BONE), (39.62, 5.96, AMBER),
                                    (40.16, 6.42, IVORY), (40.46, 6.68, SNOW)], phase=pi/8)
    for i in range(8):
        wall = tower.offset(yaw=i*pi/4).offset(z=5.19)
        lancet(wall.offset(y=31.81), 1.32, 6.21, False)
        wall.box(-1.91, 35.18, -.02, .41, 7.92, .59, IVORY)
    tower.lathe(8, (40.39, 6.36), [
        (41.78, 7.29, (TILE, TILE_EDGE)), (42.27, 7.37, GOLD),
        (42.69, 7.02, SNOW), (44.29, 5.58, (TILE, BREEZE, TILE, BLUE)),
        (46.23, 4.46, (TILE, SNOW, TILE, BLUE)), (48.12, 4.06, TILE),
        (48.43, 4.32, GOLD), (48.85, 4.35, SNOW), (54.91, 2.37, (TILE, BREEZE, TILE, BLUE)),
        (60.89, .54, (BLUE, TILE, TILE_EDGE, TILE)), (61.45, .58, AMBER),
        (61.92, .87, GOLD), (62.52, .55, GOLD), (64.74, .07, GOLD)], phase=pi/8)
    for yaw in [0, pi/2]:
        finial = tower.offset(y=64.27, yaw=yaw)
        for i in range(4):
            finial.beam((1.52*sin(i*pi/4), 1.52*cos(i*pi/4)),
                        (-1.52*sin(i*pi/4), -1.52*cos(i*pi/4)), .16, 0, .18, GOLD)
        finial.prism([(0, .94), (.74, 0), (0, -.94), (-.74, 0)], -.23, .23, SUN)


def fir(f):
    # Each drooping bough has its own asymmetric saddle of powder.
    f.lathe(7, (-.87, .51), [(1.54, .38, TIMBER), (5.56, .23, OAK), (13.3, .05, LOG)])
    for level, (count, height, length) in enumerate([(8, 4.38, 3.81), (7, 5.97, 3.54),
                                                     (7, 7.52, 3.04), (6, 9.09, 2.51),
                                                     (5, 10.33, 2.02), (4, 11.57, 1.51)]):
        for i in range(count):
            arm = f.offset(y=height+rng.uniform(-.27, .27),
                           yaw=tau*i/count+level*1.86+rng.uniform(-.12, .12))
            radius = length*rng.uniform(.81, 1.14)
            sway = rng.uniform(-.22, .22)*radius
            sag = rng.uniform(.55, .84)*radius
            width = radius*3.6/count
            for snow in [False, True]:
                def section(z, w, y):
                    k = .91 if snow else 1.
                    rise = (.15 if snow else 0)*length
                    cx = sway*z*z
                    return [arm.v(cx+u*w*k, y+(rise+v*length)*k, z*radius*k)
                            for u, v in [(-1, .016), (0, -.107), (1, .019), (0, .131)]]
                base = section(0, .37*width, .13*length)
                mid = section(.64, width, -.47*sag)
                tip = arm.v(sway, -sag+(.14*length if snow else 0), radius*(.93 if snow else 1))
                face(base[::-1], FROST if snow else PINE)
                join(base, mid, [BREEZE, FROST, SHADE, SNOW] if snow
                     else [SPRUCE, PINE, NEEDLE, SPRUCE])
                for j, tint in enumerate([SNOW, ICE, FROST, BREEZE] if snow else
                                         [NEEDLE, PINE, NEEDLE, SPRUCE]):
                    face([mid[j-1], mid[j], tip], tint)
    f.lathe(7, (10.19, 1.22), [(11.92, .78, (PINE, NEEDLE)),
                              (11.37, 1.09, SPRUCE), (12.03, .98, BREEZE),
                              (12.83, .53, SNOW), (14.09, .055, BREEZE)])
    for i in range(5):
        tuft = f.offset(y=12.42+.16*cos(i*31), yaw=i*tau/5)
        tuft.prism([(-.41, .39), (.07, .66), (.83, .08), (1.12, -.64), (-.41, -.26)],
                   -.23, .26, SPRUCE)
        tuft.prism([(-.41, .57), (.08, .89), (.84, .17), (1.12, -.48), (-.41, -.11)],
                   -.34, .33, BREEZE, SNOW)


def stone(f):
    n = 9
    angles = [i*tau/n+rng.uniform(-.16, .16) for i in range(n)]
    shape = [rng.uniform(.78, 1.1) for i in range(n)]
    prev = []
    for (y, r, dx, dz, height, tint) in [
            (-2.87, 4.71, 0., 0., .36, ASH), (.47, 4.88, .08, .35, .45, (ASH, GREY, ASH)),
            (3.61, 4.23, .43, 0., .67, (GREY, ASH, GREY, SHADE)),
            (3.32, 4.51, .42, .15, .59, SHADE), (4.19, 4.46, .41, .22, .53, FROST),
            (5.32, 3.48, .54, .27, .35, BREEZE), (6.08, 1.71, .89, -.47, .25, SNOW)]:
        rim = [f.v(dx+r*sin(a)*shape[i], y+height*sin(a*4.81+.01*y),
                   dz+.78*r*cos(a)*shape[i]) for i, a in enumerate(angles)]
        if prev:
            join(prev, rim, tint)
        else:
            face(rim[::-1], ASH)
        prev = rim
    face(prev, SNOW)
    for a in angles[1:5]:
        d = rng.uniform(3.57, 4.31)
        f.icicle(.4+d*sin(a), 3.98, .2+d*.78*cos(a), rng.uniform(1.08, 2.64), .25)


def floe(f):
    # Jointed blue bedrock, exposed pale ice lens and windswept overhanging cornice.
    n = 54
    angles = [tau*i/n+rng.uniform(-.025, .025) for i in range(n)]
    outline = [2.6*sin(a*3)+1.49*cos(a*5)+1.02*sin(a*13)+rng.uniform(-1.44, 1.59)
               for a in angles]
    profile = [(-32, 43., 0., "303753"), (-22., 46.75, 2.21, ["495981", "374B73", ASH]),
               (-13.2, 45.7, 2.64, ["465D81", "3C597C", "608AB4", ASH]),
               (-11.9, 46.9, 2.46, "477DAD"), (-6.82, 47.42, 1.69, ["629BC9", "75BCD7", "5184B8"]),
               (-6.2, 48.17, 1.76, "A2DBF2"), (-3.43, 48.88, 1.24, ["98C8DF", "92C4EA"]),
               (-1.46, 48.37, .79, FROST), (-.19, 45.47, .54, BREEZE), (.0, 36.2, 0., SNOW)]
    prev = []
    for k, (y, radius, amp, color) in enumerate(profile):
        rim = []
        for i, a in enumerate(angles):
            d = radius + (outline[i] if k < len(profile)-1 else 0.)
            dy = (sin(7*a+1.21)+cos(19*a)*.55)*amp
            rim.append(f.v(d*sin(a), y+dy, d*cos(a)))
        if prev:
            join(prev, rim, color)
        else:
            face(rim[::-1], ASH)
        prev = rim
    face(prev, SNOW)
    for i, a in enumerate(angles):
        if i % 7 in [1, 2]:
            continue
        slab = f.offset(yaw=a).offset(z=outline[i]+45.02)
        width = rng.uniform(1.69, 4.61)
        top = rng.uniform(-8.98, -3.21)
        slab.lathe(6, (-31.9, width), [(-18.72, width*1.23, [ASH, "486B8C", GREY]),
                                         (top-2.7, width, ["5A7E9F", "72A0BE", "405C83"]),
                                         (top-1.7, width*1.16, FROST), (top-.29, width*.87, BREEZE),
                                         (top, width*.57, SNOW)], phase=rng.random())
        for j in range(2+(i%5)):
            slab.icicle(rng.uniform(-2.13, 2.13), -2.88, rng.uniform(2.73, 3.86),
                         rng.uniform(1.9, 8.74), rng.uniform(.21, .71))


def paint(label, emission=None):
    mat = bpy.data.materials.new(label)
    mat.use_nodes = True
    mat.use_backface_culling = True
    tree = mat.node_tree
    bsdf = tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = .82 if not emission else .38
    attr = tree.nodes.new("ShaderNodeVertexColor")
    attr.layer_name = "Paint"
    tree.links.new(attr.outputs["Color"], bsdf.inputs["Base Color"])
    if emission:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1)
        bsdf.inputs["Emission Strength"].default_value = 1.74
    return mat


def inspect_glb(path, triangle_limit, draws):
    with path.open("rb") as src:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", src.read(20))
        assert magic == b"glTF" and version == 2 and size == path.stat().st_size and kind == b"JSON"
        meta = json.loads(src.read(length))
    assert len(meta["meshes"]) == 1 and len(meta["nodes"]) == 1
    assert set(meta["nodes"][0]) == {"mesh", "name"}
    parts = meta["meshes"][0]["primitives"]
    assert len(parts) == draws
    access = meta["accessors"]
    assert all("COLOR_0" in part["attributes"] and "NORMAL" in part["attributes"] for part in parts)
    positions = [access[part["attributes"]["POSITION"]] for part in parts]
    lo = [round(min(m["min"][j] for m in positions), 3) for j in range(3)]
    hi = [round(max(m["max"][j] for m in positions), 3) for j in range(3)]
    triangles = sum(access[part["indices"]]["count"] for part in parts)//3
    assert triangles < triangle_limit, (path.name, triangles)
    if draws > 1:
        assert sum(bool(m.get("emissiveFactor")) for m in meta["materials"]) == draws-1
    assert lo[1] < 0.1
    result = dict(name=path.stem, triangles=triangles, draws=draws, bytes=size, min=lo, max=hi,
                  radius=round(max(hypot(x, y) for x, y, z in points), 3))
    print("VILLAGE", result, flush=True)
    return result


def build(builder, triangle_limit, mats):
    points.clear()
    faces.clear()
    colors.clear()
    name = builder.__name__
    builder(Frame())
    mesh = bpy.data.meshes.new("Frost " + name)
    mesh.from_pydata(points, [], faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    assert min(tri.area for tri in mesh.loop_triangles) > 1.e-7
    obj = bpy.data.objects.new("Frost " + name.title(), mesh)
    bpy.context.collection.objects.link(obj)
    for mat in mats:
        mesh.materials.append(mat)
    palette = mesh.color_attributes.new(name="Paint", type="BYTE_COLOR", domain="CORNER")
    for poly, color in zip(mesh.polygons, colors):
        if color in [HONEY, SUN]:
            poly.material_index = 1
        elif color in [GLASS, CORAL]:
            poly.material_index = 2
        factor = .984+.016*sin(poly.index*39.352)
        rgb = [factor*v/255. for v in bytes.fromhex(color)]
        for index in poly.loop_indices:
            palette.data[index].color_srgb = (*rgb, 1.)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART / (name+".glb")
    assert bpy.ops.export_scene.gltf(filepath=str(path), export_format="GLB", export_yup=True,
                                     use_selection=True, export_cameras=False, export_lights=False) == {"FINISHED"}
    return obj, inspect_glb(path, triangle_limit, len(mats))


def proof(group):
    from mathutils import Vector
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 4
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 496
    scene.render.resolution_y = 496
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Frost studio")
    scene.world.color = (.42, .55, .72)
    lamp = bpy.data.lights.new("Early sun", "SUN")
    lamp.energy = 3.7
    lamp.angle = .18
    light = bpy.data.objects.new("Morning", lamp)
    scene.collection.objects.link(light)
    light.rotation_euler = (0.8, -.48, -.78)
    cam = bpy.data.cameras.new("Village proof")
    cam.type = "ORTHO"
    scene.camera = bpy.data.objects.new("Village detail", cam)
    scene.collection.objects.link(scene.camera)
    for obj, report in group:
        for other, _ in group:
            other.hide_render = other != obj
        cx = (report["min"][0]+report["max"][0])*.5
        cz = (report["min"][1]+report["max"][1])*.5
        center = Vector((cx, 0., cz))
        scene.camera.location = center + Vector((73., -152., 61.))
        scene.camera.rotation_euler = (center-scene.camera.location).to_track_quat("-Z", "Y").to_euler()
        cam.ortho_scale = {"chalet": 30., "lodge": 60., "chapel": 84., "fir": 17.,
                           "stone": 15., "floe": 119.}[report["name"]]
        scene.render.filepath = str(QA / (report["name"]+".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ART.mkdir(exist_ok=True, parents=True)
    QA.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    matte = paint("Snow and cedar")
    amber = paint("Hearth", (1., .412, .058))
    glass = paint("Gothic rose", (.26, .39, .61))
    built = [build(chalet, 15000, [matte, amber]), build(lodge, 15000, [matte, amber]),
             build(chapel, 32000, [matte, amber, glass]), build(fir, 1350, [matte]),
             build(stone, 800, [matte]), build(floe, 8000, [matte])]
    (QA/"glb-audit.json").write_text(json.dumps([r for _, r in built], indent=2), encoding="utf-8")
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"frost_village.blend"))
    if "--preview" in sys.argv:
        proof(built)
