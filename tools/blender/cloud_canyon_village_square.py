"""The covered town cistern, an earthenware seller and a bench, in Blender metres."""

import math

from cloud_canyon_carpentry import COPPER, CREAM, ENDGRAIN, IRON, STONE, WOOD, block, facade, quad, timber
from cloud_canyon_post_freight import rod
from cloud_canyon_rock import RockMesh, tone


SHALE = (.103, .168, .192)
BRASS = (.62, .374, .126)
OCHRE = (.54, .316, .117)
LINEN = (.66, .545, .361)
FIRED_CLAY = (.462, .183, .095)


def turned(mesh, x, y, z, profile, shade, count=12):
    """Turn an outer and, for an open vessel, inner wall profile about a vertical axis."""
    previous = None
    for radius, h in profile:
        ring = mesh.ring([(x+radius*math.cos(i*math.tau/count),
                           y+radius*math.sin(i*math.tau/count), z+h) for i in range(count)])
        if previous is None:
            mesh.face(tuple(reversed(ring)), tone(shade, .72))
        else:
            mesh.bridge(ring, previous, [shade]*count)
        previous = ring
    mesh.face(previous, tone(shade, .74))


def cistern(mesh):
    # Stones are separated on all three exposed faces, including the lip
    # looking down into the water. Offset successive joints by half a stone.
    for row, (lo, hi, outside, inside, count) in enumerate((
            (-.74, .09, 1.47, .89, 12), (.07, .38, 1.33, .90, 11),
            (.38, .68, 1.32, .90, 11), (.68, .99, 1.33, .90, 11),
            (.98, 1.18, 1.42, .83, 12))):
        for i in range(count):
            start = (i + .5*(row%2))*math.tau/count
            ring = []
            shade = tone(STONE, .86+.11*math.sin(i*2.23+row*.81)+.055*row)
            for zz, inset in ((lo,.026),(lo+.039,0),(hi-.03,0),(hi,.033)):
                a, b = start+.009, start+math.tau/count-.009
                angles = [a, (a+b)/2, b]
                corners = [(outside-inset,theta) for theta in angles]
                corners.extend((inside+inset,theta) for theta in reversed(angles))
                current = mesh.ring([(r*math.cos(t),r*math.sin(t),zz) for r,t in corners])
                if ring:
                    mesh.bridge(current, ring, [shade]*6)
                else:
                    mesh.face(tuple(reversed(current)), tone(shade,.75))
                ring = current
            mesh.face(ring, tone(shade,1.06))
    turned(mesh,0,0,0,[(.92,.20),(.92,.46)],(.065,.195,.180),24)
    # The uprights sit outside the stone rim, leaving room to draw a bucket.
    for x in (-1.54,1.54):
        for y in (-.85,.85):
            block(mesh,x,y,-.72,.45,.45,.95,STONE)
            block(mesh,x,y,.18,.29,.29,3.18,WOOD)
            block(mesh,x,y,.29,.34,.34,.12,IRON)
            timber(mesh,(x,y,2.58),(x*.63,y,3.26),.16,.19,WOOD)
            timber(mesh,(x,y,2.77),(x,y*.41,3.31),.14,.17,WOOD)
        timber(mesh,(x,-1.26,3.23),(x,1.26,3.23),.20,.24,ENDGRAIN)
    for y in (-.85,.85):
        timber(mesh,(-1.72,y,3.25),(1.72,y,3.25),.23,.23,WOOD)
    rod(mesh,(-1.55,0,2.34),(1.72,0,2.34),.14,ENDGRAIN,12)
    for x in (-.22,-.15,-.08,-.01,.06,.13,.20):
        rod(mesh,(x,0,2.34),(x+.063,0,2.34),.178,OCHRE,12)
    rod(mesh,(1.71,0,2.34),(1.71,-.17,2.03),.056,IRON)
    rod(mesh,(1.71,-.17,2.03),(1.98,-.17,2.03),.057,WOOD)
    rope = (.36,.259,.145)
    rod(mesh,(.12,-.15,2.35),(.12,-.15,1.60),.022,rope)
    for y in (-.35,.05):
        rod(mesh,(.12,-.15,1.60),(.12,y,1.42),.019,IRON)
    turned(mesh,.12,-.15,1.07,[(.16,0),(.24,.31),(.25,.37),(.218,.37),(.148,.05)],WOOD)
    turned(mesh,.12,-.15,1.27,[(.219,0),(.227,.045),(.213,.045),(.209,0)],IRON)


def canopy(mesh):
    # Eight timber hips carry fish-scale slate. The change in roof pitch
    # widens its lower skirt, leaving the well open to the street.
    corners = 8
    phase = math.pi/8

    def point(angle, radius, z):
        return (radius*math.cos(angle),radius*math.sin(angle),z)

    courses = [(2.24,3.32),(1.81,3.48),(1.41,3.77),(.99,4.10),
               (.64,4.45),(.34,4.79),(.13,5.11)]
    for i in range(corners):
        a = phase+math.tau*i/corners
        b = a+math.tau/corners
        timber(mesh,point(a,2.24,3.26),point(b,2.24,3.26),.15,.17,ENDGRAIN)
        for row, ((r0,h0),(r1,h1)) in enumerate(zip(courses,courses[1:])):
            eave_a, eave_b = point(a,r0,h0), point(b,r0,h0)
            crown_a, crown_b = point(a,r1,h1), point(b,r1,h1)
            def edge(u, p, q):
                return tuple(v+(w-v)*u for v,w in zip(p,q))
            marks = [0,.24,.64,1] if row%2 else [0,.43,.81,1]
            for tile, (left,right) in enumerate(zip(marks,marks[1:])):
                p,q = edge(left,eave_a,eave_b),edge(right,eave_a,eave_b)
                s,t = edge(right,crown_a,crown_b),edge(left,crown_a,crown_b)
                color = tone(SHALE,.86+.15*math.sin(2.7*tile+.83*row+1.8*i))
                quad(mesh,[p,q,s,t],color)
                quad(mesh,[q,p,(p[0],p[1],p[2]-.047),(q[0],q[1],q[2]-.047)],tone(color,.64))
            timber(mesh,point(a,r0,h0-.015),point(a,r1,h1-.015),.069,.075,COPPER)
    turned(mesh,0,0,5.06,[(.21,0),(.21,.10),(.114,.15),(.091,.32)],COPPER)
    rod(mesh,(0,0,5.30),(0,0,6.40),.045,BRASS,9)
    turned(mesh,0,0,5.34,[(.09,0),(.15,.10),(.13,.20),(.06,.27)],BRASS)
    rod(mesh,(-1.02,0,5.9),(.91,0,5.9),.045,BRASS)
    # A dragon vane has a forked tail, swept wing and long muzzle. The gap
    # below the wing leaves an identifiable silhouette against the sky.
    vane = [(-1.06,6.17),(-.60,6.04),(-.26,6.09),(-.61,6.43),
            (-.82,6.51),(-.47,6.48),(-.20,6.39),(.10,6.15),
            (.33,6.18),(.47,6.34),(.43,6.47),(.59,6.38),
            (.65,6.29),(.90,6.23),(.90,6.16),(.67,6.13),
            (.52,5.99),(.23,5.91),(-.26,5.93),(-.65,5.98),(-1.08,5.86),(-.89,6.03)]
    facade(mesh,vane[::-1],-.037,.037,BRASS)
    timber(mesh,(-.42,-.049,6.33),(.03,-.049,6.08),.045,.045,tone(COPPER,.82))


def stall_and_bench(mesh):
    x0, x1 = 2.64, 5.22
    for x in (x0,x1):
        for y,height in ((-.47,2.16),(1.39,2.63)):
            block(mesh,x,y,-.72,.13,.14,height+.72,WOOD)
        timber(mesh,(x,-.75,2.11),(x,1.62,2.69),.105,.13,WOOD)
        timber(mesh,(x,-.47,1.71),(x+.28*(1 if x==x0 else -1),-.47,2.12),.085,.10,WOOD)
    def fabric(x,t):
        return (x,-.84+t*2.52,2.12+.60*t-.20*math.sin(math.pi*t))
    for i in range(7):
        left,right = 2.37+.45*i,2.37+.45*(i+1)
        cloth = LINEN if i in (1,5) else tone(OCHRE,.96+.055*(i%2))
        for j in range(4):
            front,back = j/4,(j+1)/4
            quad(mesh,[fabric(left,front),fabric(right,front),fabric(right,back),fabric(left,back)],cloth)
        pts = [(left,2.12),(left,1.965),(left+.08,1.885),
               (right-.08,1.885),(right,1.965),(right,2.12)]
        facade(mesh,pts,-.855,-.823,cloth)
    for y in (-.41,.28):
        timber(mesh,(x0-.10,y,.64),(x1+.10,y,.64),.14,.15,ENDGRAIN)
    for i in range(5):
        block(mesh,3.93,-.52+.204*i,.72,2.93,.203,.12,tone(WOOD,1.09+.07*(i%2)))
    for j, (x,y,scale,color) in enumerate((
            (2.84,-.29,.76,FIRED_CLAY),(3.26,-.12,.99,FIRED_CLAY),
            (3.76,-.38,.65,SHALE),(4.09,.14,.94,SHALE),(4.54,-.23,.82,FIRED_CLAY),
            (5.06,.08,1.02,OCHRE),(3.55,1.03,1.83,FIRED_CLAY),(4.64,.99,1.49,SHALE))):
        profile = [(.117,0),(.191,.066),(.236,.24),(.208,.35),(.118,.45),
                   (.121,.48),(.146,.49),(.146,.535),(.092,.535),(.090,.44)]
        turned(mesh,x,y,.84 if j<6 else .015,[(r*scale,h*scale) for r,h in profile],color)
    # Two cast-stone trestles and individual slats keep the bench legible from above.
    for x in (-4.51,-2.75):
        block(mesh,x,-.33,-.72,.34,.69,1.14,STONE)
        timber(mesh,(x,-.08,.33),(x,.12,.96),.09,.10,WOOD)
    for y in (-.62,-.40,-.18):
        block(mesh,-3.63,y,.42,2.42,.198,.11,tone(WOOD,1.12+.08*math.cos(6*y)))
    for z in (.70,.89):
        block(mesh,-3.63,.08,z,2.44,.09,.145,WOOD)


def make_square_furniture():
    mesh = RockMesh()
    cistern(mesh)
    canopy(mesh)
    stall_and_bench(mesh)
    return mesh.finish("Village square · dragon vane cistern and potter's stall")
