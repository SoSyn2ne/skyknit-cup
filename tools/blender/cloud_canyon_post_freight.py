"""Removable freight fittings and dragon landing for the canyon post house."""

import math

from mathutils import Vector

from cloud_canyon_carpentry import COPPER, ENDGRAIN, IRON, WOOD, block, facade, timber
from cloud_canyon_rock import RockMesh, mix, tone


DECK_TOP = .18
PARCHMENT = (.84, .65, .37)
SEAL = (.50, .060, .042)
INK = (.040, .102, .104)
STONE = (.32, .31, .33)


def rod(mesh, a, b, radius, shade, sides=7):
    """Taper-free round fittings and cord, with caps at both ends."""
    start, end = Vector(a), Vector(b)
    axis = (end - start).normalized()
    across = axis.cross(Vector((0, 0, 1)) if abs(axis.z) < .90 else Vector((0, 1, 0))).normalized()
    up = axis.cross(across)
    rings = [mesh.ring([p + radius * (across * math.cos(i * math.tau / sides)
                                      + up * math.sin(i * math.tau / sides)) for i in range(sides)])
             for p in (start, end)]
    mesh.bridge(rings[1], rings[0], [shade] * sides)
    mesh.face(tuple(reversed(rings[0])), shade)
    mesh.face(rings[1], shade)


def masonry(mesh, x, near, far, floor, width, height, shade):
    # Small corner cuts and a recessed lower arris make the individual
    # ashlar courses read from the air even when they are largely in shade.
    w, d = width * .5, (far - near) * .5
    cy = (far + near) * .5
    previous = None
    for z, inset in ((floor, .035), (floor + .065, 0.), (floor + height - .045, 0.),
                     (floor + height, .038)):
        a, b = w - inset, d - inset
        c = min(.12, a * .23, b * .22)
        points = [(-a+c,-b), (a-c,-b), (a,-b+c), (a,b-c),
                  (a-c,b), (-a+c,b), (-a,b-c), (-a,-b+c)]
        ring = mesh.ring([(x + u, cy + v, z) for u, v in points])
        if previous is None:
            mesh.face(tuple(reversed(ring)), tone(shade, .76))
        else:
            mesh.bridge(ring, previous, [shade] * len(ring))
        previous = ring
    mesh.face(previous, tone(shade, 1.07))


def deck():
    mesh = RockMesh()
    # Stone corbels grow out from the rock underneath the house. The timber
    # braces carry the projecting ends, leaving the whole approach rail-free.
    for bay, x in enumerate((-4.25, -.75, 2.75)):
        for row, (near, z, width) in enumerate(((-2.88,-4.12,1.05), (-3.15,-3.56,.96),
                (-3.39,-3.00,.93), (-3.68,-2.44,.93), (-3.97,-1.88,1.04),
                (-4.27,-1.32,1.14), (-4.53,-.76,1.30))):
            shade = tone(STONE, .86 + .11 * math.sin(row * 2.7 + bay))
            # Stagger the bond on each course. The far section keys into the hillside.
            joint = -1.76 - .60 * (row % 2)
            masonry(mesh, x, near, joint - .012, z, width, .552, shade)
            masonry(mesh, x, joint + .012, .18, z, width, .552, tone(shade, 1.07))
        timber(mesh, (x, -3.30, -2.30), (x, -6.97, -.37), .23, .27, ENDGRAIN)
        timber(mesh, (x, -4.03, -1.24), (x, -6.72, -.38), .16, .19, WOOD)
        block(mesh, x, -4.46, -.53, .35, 6.41, .33, ENDGRAIN)
        rod(mesh, (x - .21, -6.72, -.40), (x + .21, -6.72, -.40), .055, IRON)
    for y in (-7.43, -5.33, -3.30, -1.62):
        block(mesh, -.79, y, -.30, 9.08, .27, .30, WOOD)
    # Seam spacing follows the planks and opens out into a clipped nosing.
    for row in range(23):
        y = -7.66 + .135 + .27 * row
        bevel = max(0., (-6.88 - y) * .78)
        start, end = -5.27 + bevel, 3.68 - bevel
        seam = (-1.55, 1.12, -.49)[row % 3]
        for j, (lo, hi) in enumerate(((start, seam - .009), (seam + .009, end))):
            color = tone((.32, .218, .127), .87 + .15 * math.sin(row * 2.22 + j * .68))
            block(mesh, (lo + hi)/2, y, -.02, hi - lo, .263, DECK_TOP+.02, color)
    for x in (-4.90, 3.31):
        # Forged side cleats double as tie-off points for bulky mail and tack.
        for y in (-6.43, -3.64):
            block(mesh, x, y, DECK_TOP, .26, .41, .065, IRON)
            block(mesh, x, y, DECK_TOP+.062, .14, .18, .12, COPPER)
            timber(mesh, (x,y-.28,DECK_TOP+.21),(x,y+.28,DECK_TOP+.21),.16,.095,IRON)
    # Flush metal feathers along the deck margins mark the touchdown direction.
    for sign, x in ((-1, -4.50), (1, 2.91)):
        for j in range(3):
            y = -6.99 + j * .27
            contour = [(x,y), (x+sign*.35,y+.12), (x+sign*.43,y+.23), (x+sign*.08,y+.15)]
            if sign < 0:
                contour.reverse()
            mesh.face(mesh.ring([(u,v,DECK_TOP+.004) for u,v in contour]), COPPER)
    # Four broad treads bring the cart lane up from the side and leave the
    # flight-facing approach clear.
    for i in range(4):
        x = -5.27 - .38 * (i + .5)
        top = -.035 - i * .228
        block(mesh,x,-5.04,top-.13,.392,1.66,.13,tone(WOOD,.98+.07*(i%2)))
    for y in (-5.71,-4.37):
        timber(mesh,(-5.19,y,-.10),(-6.83,y,-1.07),.15,.20,ENDGRAIN)
    masonry(mesh,-6.68,-5.91,-4.17,-1.18,.50,.34,STONE)
    return mesh.finish("Post freight · stone-supported landing deck")


def wax(mesh, x, y, z, radius):
    for side in (-1,1):
        ribbon = [(x+side*.04*radius,z), (x+side*.48*radius,z+.04*radius),
                  (x+side*.91*radius,z-1.59*radius),(x+side*.49*radius,z-1.33*radius),
                  (x+side*.26*radius,z-1.61*radius)]
        facade(mesh, ribbon if side == -1 else ribbon[::-1], y+.008,y+.026,tone(SEAL,.76))
    edge = [(x + radius * (.94 + .07*math.cos(5*a)) * math.cos(a),
             z + radius * (.94 + .07*math.cos(5*a)) * math.sin(a)) for a in
            [i * math.tau / 12 for i in range(12)]]
    facade(mesh, edge, y-.035,y+.022,SEAL)
    # A raised two-cut wing impressed in the wax.
    glyph = [(x-.42*radius,z-.19*radius),(x+.47*radius,z+.33*radius),
             (x+.06*radius,z-.11*radius),(x+.27*radius,z-.09*radius),(x-.31*radius,z-.41*radius)]
    facade(mesh,glyph[::-1],y-.046,y-.033,tone(SEAL,1.4))


def sign_and_bags():
    mesh = RockMesh()
    # The outer sign has its own backstay to the awning post, independent of
    # the door sign. Fold lines, a wax seal and ribbon read without any text.
    px, sy = -2.15, -2.72
    timber(mesh,(px,sy,2.11),(-3.99,sy,2.11),.11,.14,ENDGRAIN)
    timber(mesh,(px,sy,1.44),(-3.68,sy,2.08),.095,.105,WOOD)
    cx, cz = -3.37, 1.47
    for x in (cx-.40,cx+.40):
        rod(mesh,(x,sy,2.09),(x,sy,cz+.39),.022,COPPER)
    outline = [(cx-.66,cz-.32),(cx+.66,cz-.32),(cx+.71,cz-.25),(cx+.71,cz+.28),
               (cx+.65,cz+.35),(cx-.65,cz+.35),(cx-.71,cz+.28),(cx-.71,cz-.25)]
    facade(mesh,outline,sy-.090,sy+.073,INK)
    facade(mesh,[(cx+(x-cx)*.92,cz+(z-cz)*.85) for x,z in outline],sy-.108,sy-.088,PARCHMENT)
    for side in (-1,1):
        timber(mesh,(cx+side*.62,sy-.132,cz+.24),(cx,sy-.132,cz-.068),.038,.031,ENDGRAIN)
        timber(mesh,(cx+side*.62,sy-.131,cz-.25),(cx+side*.28,sy-.131,cz+.044),.024,.021,COPPER)
    wax(mesh,cx,sy-.145,cz-.055,.132)

    for x in (-1.93, -.015):
        rod(mesh,(x,-2.72,2.20),(x,-2.585,2.014),.029,IRON)
    rod(mesh,(-1.96,-2.585,2.014),(.025,-2.585,2.014),.032,COPPER)
    for x, y, h, width, shade in ((-1.68,-2.63,.71,.51,(.43,.202,.090)),
                                    (-.89,-2.55,.59,.46,(.085,.205,.211)),
                                    (-.21,-2.54,.54,.38,(.45,.321,.162))):
        top = 1.77
        rod(mesh,(x-.12,-2.585,2.014),(x,y,top),.020,ENDGRAIN)
        rod(mesh,(x+.12,-2.585,2.014),(x,y,top),.020,ENDGRAIN)
        # Pinched cloth mouth, fuller satchel cheeks, and a flattened base.
        previous = None
        for depth, spread in ((0,.31),(.11,.38),(.20,.79),(.42,1.),(.80,1.),(.96,.77),(1.,.47)):
            ring = mesh.ring([(x+width*.5*spread*math.cos(i*math.tau/10),
                               y+width*.36*spread*math.sin(i*math.tau/10),top-h*depth)
                              for i in range(10)])
            if previous is None:
                mesh.face(ring, tone(shade,.69))
            else:
                mesh.bridge(previous,ring,[tone(shade,.92+.08*(i%3)) for i in range(10)])
            previous = ring
        mesh.face(tuple(reversed(previous)),tone(shade,.75))
        front = y-width*.36
        flap = [(x-width*.44,top-.24*h),(x+width*.44,top-.24*h),
                (x+width*.32,top-.47*h),(x,top-.60*h),(x-width*.32,top-.47*h)]
        facade(mesh,flap[::-1],front-.024,front+.012,tone(shade,1.24))
        wax(mesh,x,front-.050,top-.51*h,width*.14)
    return mesh.finish("Post freight · sealed letters and saddle mail")


def roof_windsock():
    mast = RockMesh()
    # The two saddles reach through the eave bead to the gable and roof beam.
    px, py = .54, -2.06
    for z in (3.61, 4.11):
        block(mast,px,-1.76,z-.12,.24,.49,.24,ENDGRAIN)
        block(mast,px,-1.92,z-.08,.24,.29,.16,COPPER)
        block(mast,px,py,z-.052,.17,.14,.104,IRON)
    rod(mast,(px,py,3.38),(px,py,5.86),.061,ENDGRAIN,9)
    rod(mast,(px,py,5.71),(px,py,5.96),.086,COPPER,9)
    heading = .19
    dx, dy = math.cos(heading), math.sin(heading)
    across = (-dy, dx)
    lip = (px + .56*dx, py + .56*dy, 5.85)
    rings = 14
    fabric = RockMesh()
    previous = None
    scarlet, linen = (.63,.092,.062),(.86,.70,.48)
    # The lip has a lined interior backed by an actual opening. At the fly
    # the axial cut grows longer above and below, forming two swallow tails.
    for u, radius, color in ((0,.354,scarlet),(.065,.360,scarlet),(.36,.329,scarlet),
            (.77,.292,linen),(1.18,.246,scarlet),(1.54,.214,linen),(1.72,.191,scarlet),
            (2.00,.169,scarlet)):
        points = []
        for i in range(rings):
            a = i * math.tau / rings
            sn, cs = math.sin(a), math.cos(a)
            fork = .70*abs(sn)**2 if u == 2.00 else 0.
            along = u + fork
            spread = radius*(1. + .034*math.sin(3*a + u*2.6)) * cs
            lateral = .085 * math.sin(u*2.10) + spread
            z = lip[2] - .088*along + radius*sn - .033*math.sin(u*2.8)
            if fork:
                z += .16*sn*fork/.70
            points.append((lip[0]+dx*along+across[0]*lateral,
                           lip[1]+dy*along+across[1]*lateral,z))
        ring = fabric.ring(points)
        if previous is None:
            mouth = ring
        else:
            fabric.bridge(ring,previous,[tone(color, .95+.05*math.cos(i*2.3+u)) for i in range(rings)])
        previous = ring
    liner = fabric.ring([(lip[0]+dx*.125+across[0]*.296*math.cos(i*math.tau/rings),
                          lip[1]+dy*.125+across[1]*.296*math.cos(i*math.tau/rings),
                          lip[2]+.296*math.sin(i*math.tau/rings)) for i in range(rings)])
    fabric.bridge(mouth,liner,[tone(scarlet,.52)]*rings)
    for i in (0, 5, 9):
        rod(mast,(px,py,5.84),fabric.vertices[mouth[i]],.018,COPPER,5)

    pole = mast.finish("Post freight · gable mast and swivel")
    sock = fabric.finish("Post freight · swallowtail windsock")
    sock.shape_key_add(name="Basis")
    sway = sock.shape_key_add(name="Leeward drift")
    flutter = sock.shape_key_add(name="Split-tail flutter")
    for key in (sway,flutter):
        key.slider_min = -1.
    for v in sock.data.vertices:
        x,y,z = v.co
        along = (x-lip[0])*dx + (y-lip[1])*dy
        t = max(0.,min(1., (along-.15)/2.52))
        amplitude = t*t*(3.-2.*t)
        sway.data[v.index].co = (x + .22*across[0]*amplitude,
                                 y + .22*across[1]*amplitude, z + .039*amplitude)
        height = z - (lip[2]-.088*along)
        flutter.data[v.index].co = (x, y + .070*math.sin(along*2.1)*amplitude,
                                    z + amplitude*(.11*math.sin(along*2.6)+.13*height))
    for frame in range(0,241,4):
        phase = frame * math.tau / 240
        sway.value = .70*math.sin(phase*3) + .25*math.sin(phase*5+.52)
        flutter.value = .72*math.sin(phase*5-.68)+.19*math.sin(phase*7)
        sway.keyframe_insert(data_path="value",frame=frame)
        flutter.keyframe_insert(data_path="value",frame=frame)
    return pole,sock


def make_post_freight():
    """All four component meshes share the house floor datum and face -Y."""
    parts = [deck(), sign_and_bags(), *roof_windsock()]
    for obj, module in zip(parts, ("deck","awning","roof","roof")):
        obj["posthouse_part"] = module
    return parts
