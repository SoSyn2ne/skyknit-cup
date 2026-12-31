"""The Pearl Court, sculpted in Godot metres. +Z is the flight approach.

The lower loggia straddles open water. Nothing, including the aft galleries
and carved soffits, may enter the central 78 by 63 metre flight envelope.
Build with python -B tools/world_tour_blender.py coral_palace.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Y, Z, blend, material, tone
from meadow_bakery import Mason
from tour_paint import painted_glb

STONE, GILT, OPAL, LAMP = range(4)
IVORY, FOAM, PEACH, OCHRE = 'fff0d6', 'fff9f2', 'ffcab0', 'd09a94'
ROSE, LILAC, VIOLET, AZURE = 'eb99a5', 'bfadd6', '645b94', '326086'
INK, REEF, JADE, TIDE = '12264a', '166887', '1acac8', '89fff0'
GOLD, SUN, BRASS, CREAM = 'ffb32e', 'ffdf79', 'b65822', 'fff5bd'
SIDES = (-1, 1)


def lathe(g, x, z, profile, n, name, mat=STONE, smooth=False):
    g.tiers([(x, h, z, r, r) for h, r, _ in profile], n, [c for _, _, c in profile],
            mat, name, smooth=smooth)


def cornice(g, x, z, w, d, profile, name, mat=STONE):
    """A continuous mitred moulding with clipped corners at the exposed ends."""
    rings = []
    for h, bevel, _ in profile:
        a, b = w/2+bevel, d/2+bevel
        k = min(a*.22, b*.21, 5)
        outline = ((a-k,b), (a,b-k), (a,k-b), (a-k,-b),
                   (k-a,-b), (-a,k-b), (-a,b-k), (k-a,b))
        rings.append([(x+u,h,z+v) for u,v in outline])
    g.piece(rings, lambda j,i,p: profile[j][2], mat, name)


def quays(g, x, z, w, d, h):
    cornice(g,x,z,w,d,[(-8,1.8,INK),(-1,1.2,REEF),(1,.4,AZURE),(2.3,.1,LILAC),
                         (3,.12,FOAM),(4,-.4,OCHRE),(6,-1,IVORY),(h-2,-1,PEACH),
                         (h-1,.2,FOAM),(h,1,IVORY)],'tide-stained breakwater')
    cornice(g,x,z,w,d,[(h-.2,1.1,BRASS),(h+.6,1.1,SUN),(h+1,.3,CREAM)],
            'quay waterline',GILT)


def arcade(g, count, pitch, height, *, open_bays=False, accent=IVORY):
    """Through arches sit in front of a set-back deep blue wall or open sky."""
    length = count*pitch
    r, spring = pitch*.407, height*.54
    if not open_bays:
        g.block(0,height*.49,-4.2,length, height*.99,3.8, INK,'loggia shade')
    g.block(0,.48,-.84,length+2,.96,4.2,FOAM,'loggia sill')
    for i in range(count):
        x = (i+.5)*pitch - length/2
        tip = [(x+r*cos(t),spring+height*(.318*sin(t)+.061*sin(t)**8))
               for t in (pi*j/10 for j in range(11))]
        g.relief([(x-pitch*.5,height),(x+pitch*.5,height),
                  (x+pitch*.5,spring)]+tip+[(x-pitch*.5,spring)],
                 -2.5,.25,accent,'pierced spandrel')
        if not open_bays:
            g.piece([[(x+u,h,z) for u,h in [(-r,.8),(r,.8),(r,spring),
                                           (0,.93*height),(-r,spring)]]
                     for z in (-2.34,-2.12)],
                    lambda j,k,p: (AZURE,REEF,INK,INK,INK)[k],STONE,'deep window')
        g.relief([(x-.7,.96*height),(x,.895*height),(x+.7,.96*height),
                  (x,height+.26)],.21,.62,GOLD,'arcade key',GILT)
    for j in range(count+1):
        x = j*pitch-length/2
        r = pitch*.112
        g.tiers([(x,h,-1,width,1.35*width) for h,width in
                 ((.75,r*1.28),(1.65,r),(spring-1,r*.88),(spring+.18,r*1.38))],
                6,[OCHRE,FOAM,accent,FOAM],STONE,'colonnade shaft',pi/6)
        g.block(x,spring-.11,-.65,2.56*r,.86,3.4,GOLD,'abacus',GILT)
    g.block(0,height+.15,-.78,length+1.8,.87,4.18,IVORY,'gallery coping')
    g.block(0,height+.77,-.82,length+1.32,.55,3.9,GOLD,'gallery fillet',GILT)


def arch_band(g, z, width, height, thick, depth, color, mat, name, n=32):
    """Architrave and return chamfers wrap all the way under the vault."""
    rings = []
    for i in range(n+1):
        a = pi*i/n
        rings.append([((width+t*thick)*cos(a),57+(height+t*thick)*sin(a),z+k*depth)
                      for t,k in ((0,-.43),(0,.27),(.25,.5),(.82,.5),(1,.33),(1,-.43))])
    g.piece(rings,lambda j,i,p: tone(color,(.65,.91,1.22,1.1,.76,.63)[i]),mat,name)


def crystal(g, x, y, z, r, h):
    """A cabochon cut with a raised ridge and a fine gold bezel."""
    for edge,off,paint,mat in ((1,0,GOLD,GILT),(.79,.46,TIDE,LAMP)):
        rings = []
        for dz,scale in ((-.35,1),(.2,.97),(.76,.34)):
            rings.append([(x+r*u*scale*edge,y+h*v*scale*edge,z+off+dz)
                          for u,v in ((0,1),(.86,.25),(1,-.19),(0,-1),
                                      (-1,-.19),(-.86,.25))])
        g.piece(rings,lambda j,i,p: blend(REEF if mat==LAMP else BRASS,paint,
                                        (.22,.58,1)[j]),mat,'tidal jewel')


def soffit(g):
    """Gilded waved ribs springing from the walls, picked out against blue."""
    for z, length in [(-38.5,10.3),(-13.5,12.41),(13.5,12.41),(38.5,10.3)]:
        for sign in SIDES:
            for side in SIDES:
                points = []
                for i in range(13):
                    a = i*pi/24
                    # Trace just below the inner ellipse of the barrel.
                    points.append((side*42.24*cos(a),57+27.5*sin(a),
                                   z+sign*length*(.52+.48*cos(4*a))))
                g.tube(points,.38,GOLD,GILT,4,'wave coffer')
        g.disk((0,84.4,z),-Y,6,6,.73,GOLD,GILT,'ceiling rosette',12)
        g.disk((0,83.83,z),-Y,5.39,5.39,.71,REEF,OPAL,'cloisonne ground',12)
        for ray in range(8):
            with g.at(0,83.18,z,ray*pi/4):
                g.tube([(0,.16,.4),(0,.01,2.54),(0,.14,5 if ray%2 else 7.16)],
                       [.3,1.04,.09],SUN,GILT,4,'mariner star')
        g.disk((0,82.93,z),-Y,1.61,1.61,1.34,TIDE,LAMP,'north pearl',8)


def passage(g):
    # The section of the barrel itself is continuous. Individual ribs have
    # their own returns. Downstream light is visible between the buttresses.
    rings = []
    for i in range(41):
        a = pi*i/40
        x, roof = 42.8*cos(a), 57+28*sin(a)
        rings.append([(x,roof,z) for z in (59,53,30,0,-30,-53,-59)]
                     +[(x,94,-59),(x,94,59)])
    g.piece(rings,lambda j,i,p: (IVORY,LILAC,AZURE,'285173',AZURE,LILAC,
                                 IVORY,FOAM,FOAM)[i],STONE,'vault and reveal')
    soffit(g)
    for z in (-50,-27,0,27,50):
        arch_band(g,z,41.9,27,1.46,2.9,IVORY,STONE,'porcelain rib',24)
        arch_band(g,z,41.61,26.71,.83,1.13,SUN,GILT,'rib crest',24)
    for side in SIDES:
        with g.at(0,0,0,0 if side==1 else pi):
            # The entrance reads as a luminous shell edge even in the shade.
            arch_band(g,59.05,42.61,27.81,7.2,3.9,FOAM,STONE,'entrance voussoirs')
            arch_band(g,61.1,41.7,26.93,2,3.4,GOLD,GILT,'portico gold')
            arch_band(g,61.74,43.58,28.8,2.85,1.5,REEF,OPAL,'enamel frieze')
            arch_band(g,61.58,46.33,31.55,1.02,2.54,SUN,GILT,'frieze border')
            arch_band(g,61.17,41.4,26.6,.84,1.2,TIDE,LAMP,'pilot light')
            for i in range(1,18):
                a = pi*i/18
                g.disk((45*cos(a),57+30.19*sin(a),62.54),Z,.66,.66,.48,
                       CREAM,GILT,'pearls in the frieze',7)
            g.relief([(-9,92),(-6,88),(0,85),(6,88),(9,92)],
                     60.15,65.82,GOLD,'keystone',GILT)
            crystal(g,0,89.84,65.91,2.62,3.2)
            for s in SIDES:
                x = s*47
                g.block(48.7*s,75.32,55.21,12.12,37.58,7.39,IVORY,'portal return')
                g.block(47.8*s,27.6,55.13,11,59.5,6.88,IVORY,'portal jamb')
                g.block(48.96*s,53.84,57.69,13.64,2.4,5.49,PEACH,'spring stone')
                g.block(56*s,13.9,59.1,12.75,2.4,11.7,IVORY,'pier garden plinth')
                g.block(56*s,12.72,59.1,11.26,.67,10.02,GOLD,'garden trim',GILT)
                g.block(55.6*s,9.9,57.98,8.91,5.28,8.47,PEACH,'support bracket')
                with g.at(41.7*s,74.7,60.29,scale=.126):
                    scallop(g,False)
                g.tube([(51*s,56,59.26),(51*s,68,59.26),(49*s,79,59.26),
                        (40*s,88,59.26),(28*s,91,59.26)],
                       [.56,.82,.86,.91,.33],GOLD,GILT,5,'portal scroll')
                lathe(g,x,59.5,[(0,6.9,AZURE),(4,6.1,IVORY),(6,6.36,PEACH),
                                (8,5,FOAM),(45,4.1,LILAC),(53,4.7,IVORY),
                                (55,6.12,PEACH),(57,6.44,FOAM),(59,6,FOAM)],12,
                      'portico baluster')
                for h in (6.3,53.2):
                    lathe(g,x,59.5,[(h-.6,5.6,BRASS),(h,6.19,SUN),(h+.73,5.5,GOLD)],
                          12,'capital',GILT)
                for u in (-1,1):
                    g.tube([(x+u*2,10,64.05),(x+u*1.12,39,63.59),(x,51,64.29)],
                           [.32,.47,.16],GOLD,GILT,5,'lotus flutes')
                crystal(g,x,44,64.62,2.8,6.4)
            # Loggia inside the passage is viewed across the water at speed.
            with g.at(46.9,0,0,-pi/2):
                g.block(0,43,-4.1,107,102,8,AZURE,'indigo lining')
                g.block(0,56.9,1.23,112,9.6,6.7,AZURE,'vault springing')
                g.block(0,58.5,4.53,111,.68,.78,GOLD,'inset wave rail',GILT)
                with g.at(0,6,4.3):
                    arcade(g,6,17.1,45,accent='aab8db')
                for z in (-50,-27,0,27,50):
                    x = -z
                    g.block(x,54,4.21,4.9,9.7,2.62,IVORY,'vault corbel')
                    g.block(x,51.7,5.62,6,.96,1.9,GOLD,'vault impost',GILT)
                    crystal(g,x,55,5.54,1.7,2.4)
                g.block(0,3,1,114,4.6,4.2,REEF,'water stair')
                g.block(0,5.23,1,114,.41,4.38,TIDE,'water light',LAMP)
                g.block(0,6,1,114,.89,4.32,IVORY,'gallery threshold')


def scallop(g, main=True):
    """A deeply cupped, fluted double skin, with alternating milky and pink ribs.

    The cross section runs from the heel to the rolled rim, then back down
    the outside. Corrugation and the scalloped edge share the same phase.
    """
    flutes, steps = (13,8) if main else (7,4)
    body, lip = [], []
    profile = [(u,0) for u in (.055,.25,.43,.62,.81,.94,.985)]
    profile += [(1,-.9),(.987,-2.4),(.73,-3.3),(.38,-3.9),(.055,-4)]
    nacre = [ROSE,PEACH,'ffc7a9','ffddbc','ffdac6','ffe7dd',FOAM,FOAM,
             PEACH,ROSE,LILAC,VIOLET]
    fold = ['e7867f','ef9797','fa9b8b','e88f97','d490ac','d99fa8',
            'f5d3db','fff9f1','e8bec0','ce8c99','b27490',VIOLET]
    for i in range(flutes*steps+1):
        a = (2*i/(flutes*steps)-1)*1.36
        crest = sin(pi*(i%steps)/steps)**1.34
        outer = .955+.045*crest-.136*(abs(a)/1.36)**3
        ring = []
        for u,dz in profile:
            r = outer*u
            z = -25*r+9*r**3+(2.1+3.84*r)*crest*r**.62+dz
            ring.append((95*sin(a)*r,(69 if main else 77)*cos(a)*r,z))
        body.append(ring)
        lip.append(V(ring[7])+V((.38*sin(a),.4*cos(a),.15)))

    def pigment(i,j,p):
        crown = sin(pi*(i%steps)/steps)**.83
        base = blend(fold[j],nacre[j],crown)
        if i//steps%2:
            base = blend(base, 'ffad97' if j<6 else LILAC,.13)
        return base
    g.piece(body,pigment,OPAL,'fluted nacre',smooth=True)
    g.tube(lip,1.13 if main else 1.65,FOAM if main else SUN,STONE if main else GILT,
           6 if main else 4,'rolled lip')
    if main:
        for j in range(flutes+1):
            grooves = [V(p)+Z*.19 for p in body[j*steps][1:7]]
            g.tube(grooves,[.48,.36,.26,.21,.14,.07],CREAM,GILT,4,'nacre vein')


def pearl_door(g):
    # The great pointed crown hides the heel of the fan. Concentric ogives
    # alternate recessed rose stone and gilding, framing a glass rose window.
    origin = [(1,0),(1,.47),(.96,.57),(.82,.67),(.59,.75),(.23,.885),(0,1)]
    path = origin+[(-x,h) for x,h in reversed(origin[:-1])]
    for w,h,z,m,c in [(26,40,66.8,GILT,GOLD),(24.2,37.7,67.3,STONE,INK),
                      (19.8,32,68.6,STONE,IVORY),(17,29,69.6,STONE,OCHRE),
                      (14.9,27,70.3,STONE,PEACH),(12.4,25.1,71,GILT,SUN),
                      (10,22.5,71.76,OPAL,AZURE)]:
        g.relief([(x*w,y*h) for x,y in path],z-3,z,c,'recessed royal door',m)
    g.tube([(26*x,40*y,66.84) for x,y in path],1.12,SUN,GILT,7,'door arch gilding')
    g.tube([(19.8*x,32*y,68.9) for x,y in path],1.2,FOAM,STONE,6,'door arch pearl')
    for s in SIDES:
        for j in range(3):
            x = s*(20.3+j*1.69)
            g.tube([(x,1.1,67.9),(x,18-j*1.68,67.9),
                    (x-s*.52,22-j*1.64,67.9)],[.79,.61,.83],
                   IVORY,STONE,5,'crown fret')
        for j in range(3):
            pts = [(0,1.8,72.06),(s*6.1,3.3+j*2.8,72.14),
                   (s*(8.8-j*.9),7.4+j*3.7,72.1),(s*2.2,7.5+j*1.96,72.2)]
            g.tube(pts,[.54,.38,.53,.26],SUN,GILT,5,'golden rays')
    crystal(g,0,10,72.6,4.6,8.96)
    crystal(g,0,31.4,69,2.26,3.62)
    g.tube([(0,37.5,66.7),(0,40,66.7),(0,44,66.7)],[1.44,.86,.04],GOLD,GILT,
           8,'court finial')
    for i in range(4):
        g.block(0,.3+i*.73,67.42-i*.29,42-i*2.9,.74,14.66-i*.92,
                IVORY if i%2==0 else PEACH,'marble throne step')


def spire(g, x, y, z, s):
    with g.at(x,y,z,scale=s):
        lathe(g,0,0,[(0,4.5,BRASS),(1.1,5,CREAM),(2.1,3.6,GOLD),
                     (5,2.16,BRASS),(7.7,.95,SUN),(8.5,1.8,BRASS),(9.9,2.06,SUN),
                     (11.7,.74,GOLD),(12.8,1.2,BRASS),(13.3,1.2,CREAM),
                     (14.3,.81,GOLD),(21.1,.08,SUN)],10,'tide needle',GILT)


def dome(g, hero=True):
    # Profile sampled against the painted cupola. Each petal is slightly
    # swollen between the ribs. The ribs curl around the lantern's shoulder.
    profile = [(0,29),(2,32),(7,35.5),(14,36.2),(20,35.25),(25,33.1),
               (30,28.6),(34,23.2),(38,15.2),(40.7,9.1),(42,4)]
    if hero:
        colors = [INK,REEF,'16777d','199894','21b3b4','44cabc','61c8ae',
                  '48bbb5','3caeae',JADE,TIDE]
    else:
        colors = [VIOLET,ROSE,'ffc7c1','ffe2dc','fff1e9',FOAM,IVORY,FOAM,
                  'ffe6c7',PEACH,SUN]
    petals, steps = (12,4) if hero else (8,2)
    rings = []
    for h,r in profile:
        ring = []
        for i in range(petals*steps):
            a = i*tau/(petals*steps)
            d = r*(1+.035*sin(i*pi/steps)**2)
            ring.append(V((sin(a)*d,h-.147*max(h-10,0) if hero else h,cos(a)*d)))
        rings.append(ring)
    g.piece(rings,lambda j,i,p: tone(colors[j],.76+.32*abs(sin(i*pi/steps))),
            OPAL,'bulb of the sea',True)
    for i in range(petals):
        line = [ring[i*steps] for ring in rings]
        g.tube(line[::1 if hero else 2],1.16 if hero else 1.61,GOLD,GILT,
               6 if hero else 4,'gilded meridian')
        if hero:
            with g.at(0,0,0,i*tau/petals):
                petal = [(9.36,2,31.1),(8.2,7.4,35.5),(6.3,10.9,36.8),
                         (3.7,13.47,37.03),(0,17.2,36.74)]
                arch = petal+[(-x,h,z) for x,h,z in reversed(petal[:-1])]
                g.tube(arch,1.03,SUN,GILT,5,'water lily circlet')
                crystal(g,0,7.1,36.27,1.68,3.8)
    lathe(g,0,0,[(-2.9,33,BRASS),(.1,35,SUN),(1.8,34.8,GOLD),(2.7,33.1,CREAM)],
          32 if hero else 16,'drum crown',GILT)
    spire(g,0,36.4 if hero else 41,0,.934 if hero else 1.74)


def whelk(g, height, handed, phase):
    """Merge progressively smaller turns into a long, slightly leaning shell.

    A rolled lip and an undercut shadow follow the whorl rather than a stack
    of discs. Towers face different directions along the sea wall.
    """
    turns, samples = 4.62, 107
    profile = [(-.48,.64,VIOLET),(-.41,.83,'c97070'),(-.35,1.01,PEACH),
               (-.26,1.08,IVORY),(-.18,1.082,FOAM),(.05,1.01,'ffddd3'),
               (.31,.83,ROSE),(.48,.61,'b86e82'),(.46,.32,VIOLET),
               (-.49,.32,VIOLET)]
    rings, lip = [], []
    for i in range(samples+1):
        t = i/samples
        a = phase+handed*tau*t*turns
        v = 1-(1-t)**1.46
        x = handed*3.4*v**2
        r = 16.5*(1.03-v)**.75
        h = height*(1.45-.88*t)/turns
        ring = []
        for dh,dr,c in profile:
            delta = dr*r*(1+.048*cos(7*a+dh*3))
            ring.append((x+delta*sin(a),v*height+dh*h-.147*height*(1-t)**2,delta*cos(a)))
        rings.append(ring)
        lip.append(V(ring[3]))
    g.piece(rings,lambda i,j,p: tone(profile[j][2],.93+.17*cos(i*1.49+.37*j)),
            OPAL,'spiral conch shell',True)
    g.tube(lip,[.565*(1-.88*i/samples) for i in range(samples+1)],
           GOLD,GILT,4,'gilded whorl lip')
    lathe(g,0,0,[(-height*.19,13.1,ROSE),(0,11.8,PEACH),
                 (.37*height,7.9,ROSE),(.95*height,1,ROSE)],14,'conch spindle')
    for i in range(8):
        with g.at(0,-7,0,i*pi/4):
            g.tube([(-2.2,.1,15.6),(-1.3,3,14.1),(0,7.23,13.04),
                    (1.23,12.71,11.43),(1.75,17.14,9.68)],
                   [1.4,2.1,1.7,.72,.05],SUN,GILT,4,'whelk calyx')
    spire(g,handed*3.4,height-.92,0,.39)


def drum(g, radius, base, top, n, *, open_sky=False):
    """An octagonal or polygonal lantern with actual fretwork on every side."""
    if not open_sky:
        lathe(g,0,0,[(base,radius*.78,REEF),(top,radius*.78,INK)],n,
              'lantern shadow')
    lathe(g,0,0,[(base-1,radius*.99,OCHRE),(base,radius*1.05,FOAM),
                 (base+.73,radius,IVORY)],n,'lantern base')
    a = pi/n
    for i in range(n):
        with g.at(0,0,0,i*tau/n):
            w=radius*sin(a)
            r=radius*cos(a)
            h=top-base
            # The spandrel wraps the corner, meeting one shared shaft.
            outline = [(-w,h),(w,h),(w,h*.5),(.78*w,.5*h),(.72*w,.65*h),
                       (.41*w,.77*h),(0,.868*h),(-.41*w,.77*h),
                       (-.72*w,.65*h),(-.78*w,.5*h),(-w,h*.5)]
            g.relief([(x,base+y) for x,y in outline],r-1.38,r,IVORY,'lantern tracery')
            lathe(g,w,r-.64,[(base,w*.3,PEACH),(base+h*.41,w*.207,IVORY),
                               (base+h*.56,w*.33,FOAM)],6,'lantern column')
    lathe(g,0,0,[(top-.44,radius*.99,IVORY),(top+.36,radius*1.08,SUN),
                 (top+1,radius*.99,GOLD)],n,'lantern cornice',GILT)


def pavilion(g, x, y, z, scale):
    with g.at(x,y,z,scale=scale):
        drum(g,12,0,14,8,open_sky=True)
        with g.at(0,14.73,0,scale=.344):
            dome(g,False)


def tide_coral(g, side, tint):
    """Sculpted coral bouquet in a gold planter, echoed in the pearl rail."""
    lathe(g,0,0,[(0,2.37,BRASS),(1.1,3.33,GOLD),(2.5,4.5,SUN),
                 (3,4.77,GOLD),(3.55,4.85,CREAM)],9,'lobed planter',GILT)
    branches = [
        [(0,2,0),(-.9,5,0),(1.1,8,1),(1,12,1),(-.5,16,1)],
        [(0,7,.7),(-4,8,.5),(-5.8,10.7,0),(-5,13,0)],
        [(-5.75,10.6,0),(-8,10.5,1),(-9,11.76,1)],
        [(1,11,1),(4,12.7,1),(4.7,15.2,1)],
        [(-.3,5,.5),(4,7,.3),(7,7.15,.5),(8,11,0)],
        [(6,7,.5),(6,10,0),(7,12,-.5)],
        [(0,3.34,1),(-5.16,4.18,0),(-7.33,7,-1),(-7.08,8.92,-1)],
        [(1.5,5.5,1),(3.53,8,2),(3.1,9,3)]]
    for j,pts in enumerate(branches):
        n = len(pts)-1
        g.tube([(side*x,y,z) for x,y,z in pts],
               [(.27+(1-i/n)**.8)*(1.44 if j==0 else 1) for i in range(n+1)],
               lambda i,k,p: blend(tint,PEACH,.73*(i/n)**2),STONE,5,'reef sprig')


def pearl_rail(g, count, pitch):
    width = count*pitch
    g.block(0,1.73,0,width,.66,1.17,IVORY,'balustrade')
    g.block(0,2.18,0,width,.32,1.18,GOLD,'rail top',GILT)
    for j in range(count+1):
        x = j*pitch-width/2
        g.block(x,.81,0,1.33,1.71,1.34,PEACH,'rail post')
        if j%3==0:
            g.disk((x,2.61,0),Y,.87,.87,1.1,FOAM,OPAL,'pearls on the rail',6)


def waterfront(g, side):
    # Built along the positive X side. The aisles are paired but the shells
    # and lanterns step toward different ends, avoiding a flat mirrored bezel.
    with g.at(0,0,0,0 if side==1 else pi):
        quays(g,70,0,47,117,13)
        quays(g,121,0,62,92,11)
        cornice(g,72,0,50,100,[(13,0,INK),(62,0,AZURE),(93,0,INK)],'pylon core')
        cornice(g,123,0,57,70,[(12,0,REEF),(60,0,INK)],'arsenal core')
        for x,w,d,h in [(72,50,111,51),(72,50,111,88),(124,59,83,58),
                         (124,50,67,86)]:
            cornice(g,x,0,w,d,[(h,-.8,VIOLET),(h+2,.37,FOAM),
                                 (h+3,1.82,PEACH),(h+4,1.91,IVORY)],'tiered quay')
            cornice(g,x,0,w,d,[(h+2,.47,BRASS),(h+2.61,1.56,SUN)],'quay trim',GILT)
        for s in SIDES:
            yaw=0 if s==1 else pi
            with g.at(73.4,14,s*54.61,yaw):
                arcade(g,3,14.1,36.8)
            with g.at(74,55,s*54.19,yaw):
                arcade(g,3,14,32.1)
            with g.at(125,12,s*41,yaw):
                arcade(g,4,13.75,45.4)
            with g.at(124,62,s*33,yaw):
                arcade(g,4,12.5,23.71)
            with g.at(127,62,s*41.6,yaw):
                pearl_rail(g,12,4.2)
            with g.at(74,92,s*56,yaw):
                pearl_rail(g,9,5)
            with g.at(79.1,55,s*56.51,yaw,scale=.98 if s==1 else .8):
                tide_coral(g,s,'fa595a' if side*s==1 else 'ec6095')
            with g.at(108,62,s*39.79,yaw,scale=.72):
                tide_coral(g,-s,'f5495a')
            with g.at(119,61.6,s*42.12,yaw,scale=.192):
                scallop(g,False)
            with g.at(80,91.3,s*55.34,yaw,scale=.228):
                scallop(g,False)
        # The bridge is clear through both faces and is borne at the outer
        # end by a freestanding lantern on a salt-washed marble plinth.
        quays(g,196,0,32,50,10)
        for z in (-19.5,19.5):
            with g.at(173.5,10,z,0 if z>0 else pi):
                arcade(g,2,22.8,39,open_bays=True)
            for x in (150.7,173.5):
                lathe(g,x,z,[(-8,5,INK),(.73,4.38,REEF),(2,4.52,IVORY),
                             (4,3.72,PEACH),(9,3.62,FOAM),(10.67,4.3,IVORY)],
                      8,'viaduct piling')
        cornice(g,179,0,67,44,[(48,0,OCHRE),(49,1,IVORY),(51,.75,FOAM)],
                'sea viaduct')
        for z in (-20.6,20.6):
            with g.at(180,51,z):
                pearl_rail(g,12,5.12)
        cornice(g,201,0,21,37,[(9,0,AZURE),(25,-.64,IVORY),
                                 (46,.76,PEACH),(49,0,IVORY)],'outer gatehouse')
        for s in SIDES:
            with g.at(202,12,s*19.8,0 if s==1 else pi):
                lancet = [(-4,0),(4,0),(4,21),(3.36,24.5),(0,28),(-3.36,24.5),(-4,21)]
                g.relief(lancet,-2.3,.04,GOLD,'tower window rim',GILT)
                g.relief([(x*.78,y*.94) for x,y in lancet],-.13,.23,AZURE,'tower lancet')
                g.block(0,13.42,.51,.63,26.78,.66,IVORY,'tower mullion')
        with g.at(211.71,11,0,pi/2):
            arcade(g,2,16,37)
        with g.at(152.13,12,0,pi/2):
            arcade(g,4,15,45)
        with g.at(149.6,62,0,pi/2):
            arcade(g,4,15,23.71)
        pavilion(g,193,51.12,-3.9*side,1.1)
        pavilion(g,140,90,15.4*side,1.08)

        # The profiles of the tall whelks rise from paired fluted towers.
        for i,(x,z,base,top,h,phase) in enumerate(
                [(51,-7*side,96,144.5,45.7,1.41),(105,1*side,90,116,54.3,3.8)]):
            with g.at(x,base,z):
                lathe(g,0,0,[(-2,22,VIOLET),(.8,22,FOAM),(3,20.9,PEACH),
                             (top-base-17,17.7,IVORY),(top-base-15,19.68,PEACH),
                             (top-base-13.5,20.21,FOAM)],16,'trumpet tower')
                drum(g,18,top-base-13.52,top-base,10)
                with g.at(0,top-base+7,0):
                    whelk(g,h,1 if i==0 else -1,phase+.95*side)
        # Pointed parapets on the approach face frame the water arch.
        with g.at(57.92,14,59.42,scale=.85):
            tide_coral(g,side,'ff6052')
        with g.at(57.17,14,-59.42,pi,scale=.83):
            tide_coral(g,-side,'ff8472')


def pearl_court(g):
    passage(g)
    for side in SIDES:
        waterfront(g,side)
    cornice(g,0,0,166,118,[(92,-1,OCHRE),(93.21,1,FOAM),(95,1.82,IVORY),
                            (95.64,1.62,SUN)],'palace terrace')
    cornice(g,0,0,164,116,[(94,1.84,BRASS),(94.87,2.43,SUN)],'terrace rim',GILT)
    cornice(g,0,0,134,82,[(95,0,PEACH),(105,.6,IVORY),(108,1.2,FOAM)],
            'court platform')
    lathe(g,0,0,[(105,53,AZURE),(113,50.5,PEACH),(126,47.4,IVORY),
                 (133,44.11,IVORY),(136,44.82,GOLD),(139,43,FOAM)],24,'royal court')
    drum(g,38,139,165,16)
    with g.at(0,165.4,0):
        dome(g)
    for side in SIDES:
        with g.at(0,0,0,0 if side==1 else pi):
            with g.at(0,89.9,63.8):
                scallop(g)
            with g.at(0,92.1,0):
                pearl_door(g)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = Mason('Pearl Court | Hall of Tides')
    pearl_court(g)
    obj = g.finish([material('Salt marble',.68),
                    material('Gilt bronze',.34,.32),
                    material('Mother of pearl',.33,.11),
                    material('Tidal glass',.27,.08,(.046,.31,.34))],
                   release_geometry=True)
    bpy.context.view_layer.update()
    mesh = obj.data
    mesh.calc_loop_triangles()
    assert len(mesh.loop_triangles) <= 100000
    for triangle in mesh.loop_triangles:
        assert triangle.area > 1e-8
        # Blender Z is vertical. Reject any triangle whose low part reaches
        # into the flight corridor, including edges crossing the height cut.
        points = [mesh.vertices[i].co for i in triangle.vertices]
        edges = zip(points,points[1:]+points[:1])
        xs = [v.x for v in points if v.z < 63]
        if xs:
            for a,b in edges:
                if (a.z < 63) != (b.z < 63):
                    xs.append(a.x + (b.x-a.x)*(63-a.z)/(b.z-a.z))
            assert min(xs) >= 39 or max(xs) <= -39
    path = ROOT/'godot/art/coral/palace.glb'
    path.parent.mkdir(parents=True, exist_ok=True)
    painted_glb(obj,path)
    xyz = [(x,z,-y) for x,y,z in obj.bound_box]
    print('bounds',list(map(min,zip(*xyz))),list(map(max,zip(*xyz))))
    print(len(obj.data.loop_triangles),'triangles',len(obj.data.materials),'materials',
          path.stat().st_size,'bytes')


if __name__ == '__main__':
    main()
