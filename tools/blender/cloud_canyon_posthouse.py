"""Modular Dragon Airmail posthouse. Metres, floor-centred datum, front toward -Y."""

import math

from cloud_canyon_carpentry import (
    CANVAS, COPPER, CREAM, ENDGRAIN, PATINA, PLASTER, STONE, WOOD,
    block, facade, quad, signal_glass, solid, timber,
)
from cloud_canyon_rock import RockMesh, tone


FRONT = -1.52
RIDGE_X = -.68
FIRECLAY = (.485, .113, .063)
TURQUOISE = (.042, .352, .329)
PAPER = (.81, .68, .43)


def rect(width, depth, z):
    return [(u*width/2,v*depth/2,z) for u,v in ((-1,-1),(1,-1),(1,1),(-1,1))]


def rose_window(body, glass):
    """A faceted bronze bezel and a folded-letter motif cut across warm glass."""
    x,z = -.68,3.78
    outer,inner = [],[]
    for i in range(16):
        ang = math.tau*(i+.5)/16
        corner = 1.0 if i%2 else .97
        outer.append((x+.725*corner*math.cos(ang),FRONT-.135,z+.725*corner*math.sin(ang)))
        inner.append((x+.566*math.cos(ang),FRONT-.156,z+.566*math.sin(ang)))
    back = [(u,FRONT-.10,h) for u,v,h in inner]
    glass.face(glass.ring(back),(1,1,1))
    for i,p in enumerate(outer):
        j = (i+1)%len(outer)
        quad(body,[p,outer[j],inner[j],inner[i]],tone(COPPER,.83+.17*(i%4)/3))
        quad(body,[inner[i],inner[j],back[j],back[i]],ENDGRAIN)
    v = FRONT-.17
    for side in (-1,1):
        timber(body,(x+side*.52,v,z+.16),(x,v,z-.11),.062,.062,ENDGRAIN)
        timber(body,(x+side*.45,v,z-.30),(x+side*.16,v,z+.01),.056,.062,ENDGRAIN)
        timber(body,(x+side*.10,v,z+.03),(x+side*.36,v,z+.44),.056,.062,ENDGRAIN)
    seal = [(x,z-.19),(x+.09,z-.10),(x,z+.01),(x-.09,z-.10)]
    facade(body,seal,v-.055,v-.015,COPPER)


def shell(glass):
    mesh = RockMesh()
    # The service opening is genuinely recessed. The coloured cubbies sit inside
    # the opening, and the lintel casts a continuous shadow across the counter.
    solid(mesh,rect(4.90,3.22,0),rect(4.78,3.13,.31),tone(STONE,.83))
    block(mesh,0,0,.29,4.84,3.19,.14,STONE)
    block(mesh,0,1.43,.41,4.70,.18,2.38,PLASTER)
    for side,height in ((-1,2.96),(1,2.70)):
        block(mesh,side*2.27,0,.41,.16,2.86,height-.41,PLASTER)
        # Large wall fields, interrupted by a single half-timber cross.
        block(mesh,side*2.36,0,.61,.13,2.99,.11,WOOD)
        block(mesh,side*2.36,0,1.36,.13,2.98,.13,WOOD)
        for v in (-.99,.99):
            timber(mesh,(side*2.355,v,.76),(side*2.355,.20*v,1.34),.11,.10,WOOD)
    for x in (-2.25,.86,2.25):
        for v in (FRONT+.06,1.44):
            block(mesh,x,v,.34,.20,.22,2.46,tone(WOOD,.88))
            block(mesh,x,v,.34,.28,.30,.39,tone(STONE,1.08))
    block(mesh,-2.06,FRONT+.07,.41,.57,.15,2.38,PLASTER)
    block(mesh,-.55,FRONT+.07,.41,2.62,.15,.72,PLASTER)
    block(mesh,1.58,FRONT+.07,.41,1.53,.15,2.38,PLASTER)
    block(mesh,-.54,FRONT+.07,2.38,2.70,.15,.41,PLASTER)
    block(mesh,-.54,FRONT+.28,1.10,2.63,.17,1.35,ENDGRAIN)
    block(mesh,-.52,FRONT-.02,2.36,2.89,.25,.17,WOOD)
    for x in (-1.87,.82):
        block(mesh,x,FRONT+.09,1.08,.15,.45,1.36,WOOD)
    # Loft gables and front corner braces receive the offset roof ridge.
    gable = [(-2.35,2.74),(2.35,2.74),(2.35,2.83),(RIDGE_X,4.81),(-2.35,3.05)]
    for near,far in ((FRONT-.01,FRONT+.14),(1.37,1.52)):
        facade(mesh,gable,near,far,PLASTER)
    block(mesh,0,FRONT-.065,2.67,4.77,.20,.18,WOOD)
    timber(mesh,(.44,FRONT-.075,2.86),(1.21,FRONT-.075,3.39),.12,.105,WOOD)
    timber(mesh,(-1.55,FRONT-.075,2.87),(-2.05,FRONT-.075,3.27),.12,.105,WOOD)
    rose_window(mesh,glass)
    # Panelled side door with an inset envelope seal. The porch remains clear.
    block(mesh,1.66,FRONT-.03,.24,1.14,.15,2.04,ENDGRAIN)
    for j in range(5):
        block(mesh,1.24+j*.208,FRONT-.12,.29,.199,.09,1.85,tone(PATINA,.73+.055*(j%2)))
    for h in (.55,1.56):
        block(mesh,1.66,FRONT-.181,h,.94,.05,.074,tone(COPPER,.83))
    block(mesh,1.98,FRONT-.20,1.05,.074,.11,.18,COPPER)
    facade(mesh,[(1.66,1.68),(1.86,1.87),(1.66,2.05),(1.46,1.87)],FRONT-.195,FRONT-.162,CREAM)
    for end in (-1,1):
        wall = end*2.35
        block(mesh,wall,0,1.58,.17,1.76,.83,ENDGRAIN)
        block(glass,wall+end*.10,0,1.70,.035,1.55,.54,(1,1,1))
        for v in (-.47,0,.47):
            block(mesh,wall+end*.15,v,1.62,.07,.092,.75,WOOD)
        block(mesh,wall+end*.13,0,1.53,.27,1.94,.115,STONE)
        for v in (-1.10,1.10):
            block(mesh,wall+end*.07,v,1.58,.13,.35,.82,tone(PATINA,.79))
    return mesh.finish("Airmail timber hall")


def tile_roof():
    mesh = RockMesh()
    depth = 1.86
    for edge_x, edge_z, rows in ((-2.73,2.95,5),(2.73,2.70,7)):
        left = edge_x < RIDGE_X
        def point(t,v,lift=0):
            return (RIDGE_X+(edge_x-RIDGE_X)*t,v,4.95+(edge_z-4.95)*t+lift)
        panel = [point(0,-depth,-.05),point(1,-depth,-.05),
                 point(1,depth,-.05),point(0,depth,-.05)]
        quad(mesh,panel[::-1] if left else panel,tone(FIRECLAY,.60))
        for row in range(rows):
            n,f = row/rows,(row+1)/rows
            stagger = .5 if row%2 else 0
            seams = [-depth]+[-depth+2*depth*(j+stagger)/7 for j in range(8)
                             if 0<j+stagger<7]+[depth]
            for col,(v,w) in enumerate(zip(seams,seams[1:])):
                mid = (v+w)*.5
                verts = [point(n,v,.014),point(f-.027,v,.066),point(f,mid,.077),
                         point(f-.027,w,.066),point(n,w,.014)]
                pigment = tone(FIRECLAY,.85+.13*math.sin(col*.83-row*.49)+.07*(row%3))
                mesh.face(mesh.ring(verts[::-1] if left else verts),pigment)
                for a,b in ((verts[1],verts[2]),(verts[2],verts[3])):
                    lip = [a,(a[0],a[1],a[2]-.064),(b[0],b[1],b[2]-.064),b]
                    quad(mesh,lip[::-1] if left else lip,tone(pigment,.68))
        for side in (-1,1):
            v = side*depth
            timber(mesh,point(0,v,-.05),point(1,v,-.05),.20,.20,ENDGRAIN)
            timber(mesh,point(0,v+side*.095,.0),point(1,v+side*.095,.0),.075,.08,tone(COPPER,.93))
        block(mesh,edge_x,0,edge_z-.14,.17,depth*2+.13,.17,WOOD)
        for v in (-1.12,-.37,.37,1.12):
            timber(mesh,point(.78,v,-.18),point(1.03,v,-.18),.10,.13,ENDGRAIN)
    # Each ridge piece has a curved top, bead at the overlap, and a solid end.
    for i in range(7):
        v = -1.98+i*.565
        arc = [(RIDGE_X+.19*math.cos(j*math.pi/8),4.93+.19*math.sin(j*math.pi/8)) for j in range(9)]
        facade(mesh,arc,v,v+.60,tone(FIRECLAY,1.09+.065*(i%2)))
    return mesh.finish("Airmail offset clay roof")


def awning():
    mesh = RockMesh()
    lo,hi = -2.33,1.13
    def fabric(u,t):
        sway = .073*math.sin((u-lo)/(hi-lo)*math.pi*5)**2
        return (u,FRONT-.06-1.28*t,2.86-.52*t-.13*math.sin(t*math.pi)-sway*t)
    for row in range(10):
        a,b = lo+(hi-lo)*row/10,lo+(hi-lo)*(row+1)/10
        color = tone(TURQUOISE,.90+.11*(row%3))
        for i in range(5):
            n,f=i/5,(i+1)/5
            quad(mesh,[fabric(a,f),fabric(b,f),fabric(b,n),fabric(a,n)],color)
        for i in range(4):
            u,v = a+(b-a)*i/4,a+(b-a)*(i+1)/4
            p,q = fabric(u,1),fabric(v,1)
            def scallop(x,h):
                return h-.09-.09*(math.sin(math.pi*(x-lo)/((hi-lo)/5))**2)
            s,r = scallop(u,p[2]), scallop(v,q[2])
            quad(mesh,[(u,p[1],s),(v,q[1],r),q,p],color)
            quad(mesh,[(u,p[1]-.009,s),(v,q[1]-.009,r),(v,q[1]-.009,r+.040),(u,p[1]-.009,s+.040)],CREAM)
    for x in (-2.15,.96):
        block(mesh,x,-2.70,.01,.16,.18,2.19,tone(WOOD,.82))
        block(mesh,x,-2.70,.02,.28,.27,.34,STONE)
        block(mesh,x,-2.70,1.76,.22,.21,.11,COPPER)
        timber(mesh,(x,-2.70,1.86),(x,-2.18,2.36),.105,.10,WOOD)
    timber(mesh,(-2.28,-2.72,2.17),(1.09,-2.72,2.17),.15,.16,ENDGRAIN)
    return mesh.finish("Airmail striped canvas awning")


def sorting_counter():
    mesh = RockMesh()
    for x in (-1.71,.44):
        block(mesh,x,-1.82,.16,.16,.41,.99,WOOD)
        timber(mesh,(x,-1.77,.80),(x,-2.12,1.20),.12,.13,WOOD)
    block(mesh,-.63,-1.85,.92,2.63,.46,.26,tone(WOOD,.79))
    for i in range(3):
        block(mesh,-.63,-1.66-.225*i,1.18,2.99,.222,.10,tone(WOOD,1.16+.08*(i%2)))
    block(mesh,-.63,-2.25,1.17,3.04,.10,.10,COPPER)
    for x in (-1.39,-.65,.09):
        block(mesh,x,FRONT+.08,1.57,.61,.16,.54,tone(CANVAS,.63))
        block(mesh,x,FRONT-.005,1.78,.45,.049,.10,ENDGRAIN)
        block(mesh,x,FRONT-.04,1.99,.29,.044,.045,COPPER)
    # Sorted letters have folded flap lines and dark sealing wax. These are
    # physical marks, so they also read without a label texture in the GLB.
    for i,(x,y,angle) in enumerate(((-1.39,-2.02,-.13),(-.91,-1.91,.18))):
        c,s = math.cos(angle),math.sin(angle)
        def page(u,v,h):
            return (x+c*u-s*v,y+s*u+c*v,h)
        height = 1.312+.005*i
        quad(mesh,[page(-.21,-.14,height),page(.21,-.14,height),page(.21,.14,height),page(-.21,.14,height)],PAPER)
        for side in (-1,1):
            timber(mesh,page(side*.20,.13,height+.009),page(0,-.035,height+.009),.017,.013,WOOD)
        block(mesh,x,y,height+.013,.065,.061,.018,FIRECLAY)
    return mesh.finish("Airmail letter sorting counter")


def make_posthouse_shell():
    """Return independently replaceable parts at one datum, facing -Y; no deck."""
    light = RockMesh()
    parts = [shell(light),tile_roof(),awning(),sorting_counter()]
    parts.append(signal_glass(light,"Airmail honey glass"))
    for obj, group in zip(parts, ("body", "roof", "awning", "body", "body")):
        obj["posthouse_part"] = group
    return parts
