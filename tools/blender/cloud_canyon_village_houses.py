"""Shared house meshes for the windmill village, metres, with entrances facing -Y."""

import math

import bpy

from cloud_canyon_carpentry import (
    CANVAS, COPPER, ENDGRAIN, PLASTER, STONE, TILE, WOOD,
    block, facade, quad, roof, timber,
)
from cloud_canyon_rock import RockMesh, tone


GLASS = (.275, .335, .260)
SLATE = (.135, .205, .205)
LINEN = (.700, .585, .381)
OCHRE = (.485, .278, .131)


def foundation(mesh, x, width, depth):
    block(mesh, x, 0, -1.50, width, depth, 1.80, tone(STONE, .74))
    block(mesh, x, 0, .25, width+.09, depth+.09, .12, STONE)
    # Only a few large limestone blocks break through the limewashed plinth.
    for side in (-1, 1):
        for index, fraction in enumerate((-.40, -.18, .15, .37)):
            z = -.17+.13*(index%2)
            block(mesh, x+width*fraction, side*depth/2, z, .52, .09, .22,
                  tone(STONE, 1.01+.13*math.sin(index*1.8)))


def doorway(mesh, x, front, shade):
    block(mesh, x, front-.025, .29, 1.04, .15, 1.95, ENDGRAIN)
    for j in range(5):
        block(mesh, x+(j-2)*.167, front-.117, .33, .164, .08, 1.68,
              tone(shade, .92+.04*(j%3)))
    block(mesh, x, front-.16, 1.89, .84, .08, .10, WOOD)
    block(mesh, x+.28, front-.19, 1.02, .07, .09, .095, COPPER)
    for j in range(2):
        block(mesh, x, front-.20-.28*j, -.11, 1.18+.12*j, .38, .40-.17*j,
              tone(STONE, 1.13-.12*j))


def window(mesh, x, front, sill, width, height, shutters=False):
    block(mesh, x, front-.035, sill, width+.13, .13, height+.11, ENDGRAIN)
    block(mesh, x, front-.114, sill+.070, width-.09, .045, height-.07, GLASS)
    block(mesh, x, front-.15, sill+.05, .057, .07, height-.03, WOOD)
    block(mesh, x, front-.15, sill+height*.64, width-.03, .07, .060, WOOD)
    block(mesh, x, front-.12, sill-.065, width+.24, .32, .10, tone(STONE, 1.16))
    if shutters:
        for side in (-1, 1):
            cx = x+side*(width/2+.19)
            block(mesh, cx, front-.11, sill+.015, .29, .12, height+.04, CANVAS)
            for z in (.16, height*.82):
                block(mesh, cx, front-.18, sill+z, .30, .055, .06, tone(CANVAS, 1.37))


def vessel(mesh, x, y, z, profile, shade, sides=10):
    """A vessel or basket with a recessed, shaded opening under the rim."""
    previous = None
    for height, radius in profile:
        ring = mesh.ring([(x+radius*math.cos(j*math.tau/sides),
                           y+radius*math.sin(j*math.tau/sides), z+height)
                          for j in range(sides)])
        if previous is not None:
            mesh.bridge(ring, previous, [tone(shade, .94+.06*(j%2)) for j in range(sides)])
        previous = ring
    height, radius = profile[-1]
    inside = mesh.ring([(x+.81*radius*math.cos(j*math.tau/sides),
                         y+.81*radius*math.sin(j*math.tau/sides), z+height-.075)
                        for j in range(sides)])
    mesh.bridge(inside, previous, [tone(shade, 1.14)]*sides)
    mesh.face(inside, tone(shade, .36))


def merge_across(mesh, section, x=0, y=0):
    """Turn a gabled section so its long eaves face the street."""
    indices = mesh.ring([(x-v, y+u, h) for u,v,h in section.vertices])
    for face, color in zip(section.faces, section.colors):
        mesh.face([indices[i] for i in face], color[:3])


def cottage():
    mesh = RockMesh()
    front = -1.62
    foundation(mesh, 0, 4.94, 3.40)
    shell = RockMesh()
    facade(shell, [(-1.62,.35),(1.62,.35),(1.62,2.74),(0,4.43),(-1.62,2.74)],
           -2.36, 2.36, tone(PLASTER, 1.08))
    roof(shell, 2.35, [(0,4.52),(1.99,2.58)], SLATE)
    merge_across(mesh, shell)
    doorway(mesh, -.85, front, tone(CANVAS, .77))
    window(mesh, 1.04, front, 1.11, 1.04, .90, True)
    for x in (-2.29, 2.29):
        block(mesh, x, front, .36, .13, .15, 2.26, WOOD)
    # Small gabled dormer projects from the street-side plane of the slate roof.
    cx = .71
    facade(mesh, [(cx-.62,3.10),(cx+.62,3.10),(cx+.62,3.88),
                  (cx,4.46),(cx-.62,3.88)], -1.49, -.39, (.608,.504,.344))
    window(mesh, cx, -1.49, 3.29, .66, .56)
    for side in (-1,1):
        edge = cx+side*.76
        points = [(cx,-1.68,4.50),(edge,-1.68,3.83),
                  (edge,-.34,3.83),(cx,-.18,4.50)]
        quad(mesh, points if side>0 else points[::-1], tone(SLATE,1.18))
        timber(mesh, points[0], points[1], .12, .14, WOOD)
    # A rain barrel catches water from the exposed end of the front gutter.
    timber(mesh,(-2.50,-1.95,2.55),(2.54,-1.95,2.55),.12,.13,ENDGRAIN)
    timber(mesh,(2.50,-1.95,2.53),(2.50,-1.95,1.09),.085,.085,tone(COPPER,.74))
    vessel(mesh, 2.49,-1.94,.03, [(0,.26),(.14,.33),(.51,.38),(.87,.32),(.89,.34)], WOOD)
    for h in (.24,.67):
        vessel(mesh, 2.49,-1.94,h, [(0,.36),(.065,.365)], ENDGRAIN)
    return mesh


def weaver():
    mesh = RockMesh()
    foundation(mesh, 0, 3.88, 3.52)
    front = -1.66
    block(mesh, 0, 0, .35, 3.69, 3.32, 2.18, (.612,.485,.320))
    doorway(mesh, 0, front, (.212,.215,.124))
    for x in (-1.24,1.24):
        window(mesh, x, front, 1.08, .58, .75)
        timber(mesh,(x,front-.01,1.99),(x,front-.41,2.54),.16,.18,WOOD)
    facade(mesh, [(-2.09,2.52),(2.09,2.52),(2.09,4.53),(0,6.76),(-2.09,4.53)],
           -2.02, 1.67, tone(PLASTER, 1.15))
    roof(mesh, 1.89, [(0,6.82),(1.68,5.01),(2.42,4.43)], (.375,.153,.087))
    for y in (-2.03,1.68):
        for z in (2.49,4.40):
            block(mesh, 0,y,z,4.28,.17,.17,tone(WOOD,.83))
        for x in (-2.01,0,2.01):
            block(mesh, x,y,2.57,.15,.16,1.86,WOOD)
        for side in (-1,1):
            timber(mesh,(side*.19,y,4.59),(side*1.18,y,5.22),.12,.12,WOOD)
    for x in (-1.07,1.07):
        window(mesh, x,-2.04,3.03,.91,1.03)
    window(mesh, 0,-2.03,4.98,.69,.80)
    # Fabrics hang from the side gallery; their hems and dyed stripes follow
    # the same three broad folds, readable when the front wall is in shade.
    for y in (-1.43,1.29):
        timber(mesh,(-2.01,y,3.92),(-2.67,y,3.92),.12,.13)
        timber(mesh,(-2.04,y,3.52),(-2.53,y,3.90),.09,.11)
    timber(mesh,(-2.60,-1.45,3.94),(-2.60,1.31,3.94),.09,.10,ENDGRAIN)
    for i,(base,height,pigment) in enumerate(((-1.37,1.06,LINEN),(-.50,1.40,CANVAS),(.34,1.15,OCHRE))):
        def cloth(u, t):
            return (-2.64-.067*math.sin(math.pi*u*3)-.055*t,
                    base+.74*u,3.90-height*t-.065*t*math.sin(math.pi*u))
        for j in range(6):
            for lo,hi,color in ((0,.77,pigment),(.77,.83,tone(LINEN,1.15)),
                                (.83,.90,pigment),(.90,.94,tone(LINEN,.89)),(.94,1,pigment)):
                a,b = j/6,(j+1)/6
                quad(mesh,[cloth(a,lo),cloth(b,lo),cloth(b,hi),cloth(a,hi)],
                     tone(color, .97+.055*math.sin(j*.95+i)))
    return mesh


def bakery():
    mesh = RockMesh()
    cx, front = -.60,-1.68
    foundation(mesh, cx,4.24,3.51)
    shell = RockMesh()
    facade(shell, [(-1.68,.35),(1.68,.35),(1.68,2.87),(0,4.21),(-1.68,2.87)],
           -2.03,2.03,(.653,.467,.295))
    roof(shell,2.01,[(0,4.30),(2.02,2.72)],(.470,.177,.092))
    merge_across(mesh,shell,cx)
    doorway(mesh,-1.20,front,(.331,.177,.085))
    window(mesh, .36,front,1.26,.94,.82)
    block(mesh,.36,front-.24,1.17,1.46,.56,.10,WOOD)
    for i in range(3):
        block(mesh,.00+i*.31,front-.30,1.28,.24,.21,.11,(.65,.372,.137))
    # The outside oven has a faceted fired-clay dome and an arched mouth.
    ox,oy = 2.04,-.20
    block(mesh,ox,oy,-1.50,1.92,1.96,2.43,tone(STONE,.82))
    block(mesh,ox,oy,.91,2.05,2.08,.14,STONE)
    previous = None
    for radius,z in ((.94,1.04),(.92,1.47),(.78,1.83),(.51,2.11),(.20,2.24)):
        ring = mesh.ring([(ox+radius*math.cos(j*math.tau/12),
                           oy+radius*math.sin(j*math.tau/12),z) for j in range(12)])
        if previous:
            mesh.bridge(ring,previous,[tone((.503,.253,.152),.94+.07*(j%3)) for j in range(12)])
        previous = ring
    mesh.face(previous,tone(TILE,1.12))
    y,spring = oy-.91,1.47
    arc = [(ox+.45*math.cos(math.pi*j/10),spring+.45*math.sin(math.pi*j/10)) for j in range(11)]
    facade(mesh,[(ox-.45,1.03),(ox+.45,1.03)]+arc,y-.055,y+.11,ENDGRAIN)
    for j in range(9):
        a,b = math.pi*j/9+.018,math.pi*(j+1)/9-.018
        ring = [(ox+r*math.cos(t),spring+r*math.sin(t))
                for r,t in ((.44,a),(.62,a),(.62,b),(.44,b))]
        facade(mesh,ring,y-.10,y+.07,tone(STONE,1.07+.1*(j%2)))
    for side in (-1,1):
        block(mesh,ox+side*.53,y-.02,1.04,.16,.21,.44,STONE)
    # A single tall stack on a broad, stepped shoulder identifies the bakery
    # above the other rooflines without adding smoke to the flight path.
    for bottom,width,height in ((.12,1.05,2.19),(2.31,.90,.85),(3.16,.74,1.95),(5.11,.86,.17)):
        block(mesh,1.49,.69,bottom,width,width*.86,height,tone(STONE,.92))
    for bottom in (3.42,4.06,4.70):
        block(mesh,1.49,.69,bottom,.76,.67,.115,tone(STONE,1.19))
    for x in (1.29,1.68):
        vessel(mesh,x,.69,5.27,[(0,.145),(.19,.125),(.34,.16),(.42,.16)],TILE)
    vessel(mesh,-2.60,-1.85,.03,[(0,.18),(.14,.25),(.43,.24),(.58,.14),(.63,.165)],TILE)
    return mesh


def build_house_models():
    """Return shared mesh datablocks. The caller places all visible instances."""
    models = {}
    for key, name, make in (("cottage","Slate dormer cottage",cottage),
                            ("weaver","Clothier's gallery",weaver),
                            ("bakery","Village bakehouse",bakery)):
        obj = make().finish(name)
        models[key] = obj.data
        bpy.data.objects.remove(obj, do_unlink=True)
    return models
