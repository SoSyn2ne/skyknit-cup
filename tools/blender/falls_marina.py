"""Riva delle rondini, a pottery harbour built on two levels of public baths.

Godot +Y up, +Z faces the river, y=0 at water. Original mesh in metres.
Blender export through tools/world_tour_blender.ps1 -Model falls_marina.
"""
from math import sin, cos, pi, tau
from pathlib import Path
import json
import sys

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import falls_hamlet as h
from frost_village import face, Frame

QA = h.g.ROOT / "artifacts/grand-prix/world-tour/qa/falls_marina"
MARBLE, SAGE, MINT = "FFF7CD", "69ACA2", "77D6C6"
MANDARIN, FIRE, MELON = "F75915", "E64023", "FF9652"


def vessel(f, r, pigment, belly, tall=1., handles=True):
    """Two-handled amphorae, differentially glazed at the kiln."""
    h0 = tall * r * 2.46
    f.lathe(10, (0., r*.49), [
        (.07*h0, r*.54, h.COPPER), (.19*h0, r*.67, pigment),
        (.42*h0, r*.89, pigment), (.59*h0, r, belly),
        (.64*h0, r*.98, MARBLE), (.76*h0, r*.76, pigment),
        (.83*h0, r*.40, belly), (.92*h0, r*.39, h.TOAST),
        (.96*h0, r*.52, h.GOLD), (h0, r*.50, pigment),
        (h0, r*.35, h.BRIGHT), (.92*h0, r*.33, h.INK)])
    if handles:
        for side in [-1., 1.]:
            x = r*side
            a, b = (x*.39,.89*h0), (x*.85,.91*h0)
            c, d = (x*1.06,h0*.77), (x*.88,h0*.62)
            for p,q in [(a,b),(b,c),(c,d)]:
                f.beam(p,q,.119*r,0,.15*r,h.COPPER)


def stall(f, w, primary, secondary, phase):
    # Striped fabric over several bamboo battens, raised by two outer poles.
    half=w/2
    for side in [-1.,1.]:
        f.lathe(7,(0.,.25),[(.51,.25,h.COPPER), (6.64,.14,h.OAK),
                      (6.86,.26,h.GOLD), (7.16,.042,h.BRIGHT)],x=side*(half-.43),z=4.4)
        f.box(side*(half-.45),3.81,-.18,.3,7.62,.26,h.WALNUT)
    strips=12
    for i in range(strips):
        shade=primary if i%3 else secondary
        left=i*w/strips-half
        right=left+w/strips
        profile=[(8.27,-.18),(8.08,.76),(7.56,1.73),(6.95,2.61),(6.61,3.59),(6.78,4.69)]
        for (y,z),(yy,zz) in zip(profile,profile[1:]):
            points=[(left,y,z),(left,yy,zz),(right,yy,zz),(right,y,z)]
            face([f.v(*v) for v in points],shade)
            face([f.v(*v) for v in points[::-1]],h.TOAST)
        f.prism([(left,6.79),(right,6.79),(right,6.17),
                 ((left+right)*.5,5.83),(left,6.17)],4.624,4.71,shade)
    for y,z in [(7.98,.71),(6.68,2.61),(6.45,4.52)]:
        f.box(0,y,z,w,.17,.19,h.PLANK)
    f.box(0,.96,3.17,w-1.51,1.92,1.83,h.WALNUT,h.OAK)
    f.box(0,2.,3.17,w-1.36,.23,2.16,h.PLANK)
    for i in range(6):
        x=(i-2.5)*(w-2.52)/6
        base=f.offset(x=x,y=2.11,z=3.25)
        if (i+phase)%3:
            vessel(base,.58+.13*((i+phase)%2),[h.COBALT,h.SEA,h.ROSE][i%3],
                   h.BONE,1.+.18*(i%2),i%2==1)
        else:
            base.lathe(8,(0,.41),[(.52,.82,h.COPPER),(.61,.87,h.GOLD)])
            for j in range(6):
                a=j*2.38
                h.bloom(base,.46*cos(a),.75,.46*sin(a),.31,.45,.31,
                        [h.ROSE,MELON] if j%2 else [h.SEA,"B0B531"])
    for k in range(3):
        q=f.offset(x=(phase-1)*1.2+(k-1)*2.57,y=.025,z=1.)
        vessel(q,.88+.05*k,h.COBALT if k%2 else h.SEA,h.GOLD,tall=1.3)


def quay(f, side):
    # Hard edges occupy the flanks; the inner edge steps down into the water.
    for i in range(5):
        for j in range(4):
            x,z=(i-2)*7.67,(j-1.5)*11.4-1.35
            t=f.offset(x=x,z=z)
            t.lathe(8,(-6.,.87),[(1.9,.82,h.WALNUT),(2.4,1.03,h.COPPER),
                     (3.04,1.05,h.ROSE),(4.15,.87,h.OAK),(4.37,.93,h.PLANK)])
    for i in range(5):
        f.box((i-2)*7.67,2.34,-.88,1.05,1.,39.77,h.WALNUT)
    for i in range(31):
        f.box(0,2.99,(i-15)*1.28-.92,33.73,.54,1.235,
              h.rng.choice([h.OAK, h.PLANK, "B96F3C"]))
    for i in range(4):
        h.brace(f.offset(x=(i-1.5)*7.67,y=-.43,z=15.8),7.67,2.82,.48,.54,h.OAK)
    for i in range(7):
        x=side*(-17.-i*.81)
        t=f.offset(x=x,y=3.2-i*.58,z=10.7)
        t.box(0,-.22,0,.9,.6,13.3,h.STUCCO[i%5],h.MORTAR[i%5])
        t.box(-side*.28,.1,0,.33,.095,13.3,h.SEA)
    for x in [-14.1,-7.2,3.2,13.91]:
        t=f.offset(x=x,y=3.16,z=17.1)
        t.lathe(10,(0,.83),[(.62,.78,h.TOAST),(1.54,.55,h.IRON),
                (1.75,.74,h.COPPER),(1.99,.72,h.GOLD)])
        for y in [.53,.74]:
            t.lathe(9,(y,.72),[(y+.17,.76,h.BONE)])


def bathing_arcade(f):
    # The baths are hollow underneath, with a long tiled gallery and side piers.
    f.box(0,6.36,-17.99,51.,21.92,6.1,h.SAND,h.ROSE)
    f.box(0,7.14,-14.9,45.,13.18,.2,h.SEA)
    for i in range(8):
        q=f.offset(x=(i-3.5)*5.31,z=-14.43)
        for j in range(5):
            q.glazing(0,2.+j*2.3,.1,4.95,2.18,h.PATINA[(i*3+j)%6])
        h.window(q.offset(y=3.11,z=.15),2.8,6.6,7,True)
    for level,z in [(17.24,5.2),(13.23,-8.67)]:
        t=f.offset(z=z,y=-2.86)
        h.arcade(t,43.4,level+2.86,3,3.1,True)
        for k in range(4):
            q=t.offset(x=(k-1.5)*43.4/3.,z=1.81)
            q.lathe(9,(-3.,1.51),[(3.8,1.44,h.COPPER),(4.29,1.68,h.BONE),
                        (4.86,1.35,h.SEA),(6.23,1.11,h.LAPIS),(10.9,.84,h.SAND)])
            q.box(0,4.62,.06,2.76,.46,2.64,MARBLE)
            h.disk(q.offset(y=level+1.15,z=.25),1.25,.31,h.SEA,14)
            h.swallow(q.offset(y=level+1.15,z=.58),1.04)
    for side in [-1.,1.]:
        f.box(side*23.04,7.77,-4.88,3.97,18.8,26.37,h.TOAST)
        for j in range(4):
            f.box(side*22.75,1.31+j*.39,-6.51,9.3-j*1.52,.43,17.04,
                  h.STUCCO[j],h.SAND)
        f.box(side*20.,4.32,-7.,3.15,.45,14.77,h.LAPIS)
        q=f.offset(x=side*19.73,y=4.41,z=-7.3,yaw=-side*pi/2)
        h.parapet(q,12.22,8)
    # Embossed scallops following the waterline.
    f.box(0,17.55,-6.21,48.75,.92,27.65,h.BONE,h.ROSE)
    f.box(0,17.99,-6.26,50.,.34,28.57,h.AQUA)
    f.box(0,18.44,-6.26,50.,.62,29.03,MARBLE)
    h.parapet(f.offset(y=18.62,z=7.99),47.33,27)
    for x in [-19.,-5.,15.88]:
        h.garden(f.offset(x=x,y=18.7,z=8.08),6.3,8,5)
    for i in range(3):
        q=f.offset(x=(i-1)*14.45,y=15.98,z=7.17)
        h.disk(q,1.39,.23,h.COPPER,14)
        h.disk(q.offset(z=.22),1.23,.21,h.LAPIS,14)
        h.swallow(q.offset(z=.46),1.17,MARBLE)

def guildhall(f):
    h.block(f.offset(z=-7.31),46.,19.12,14.,6,c="F4C28C")
    h.arcade(f.offset(z=4.26),41.75,13.7,5,1.89,True)
    for side in [-1.,1.]:
        t=f.offset(x=17.19*side,y=2.77,z=2.45)
        h.banner(t,3.56,6.68,h.SEA)
    f.box(0,13.93,-5.42,47.6,.93,23.84,h.SAND)
    f.box(0,14.53,-5.42,48.37,.46,24.14,MARBLE)
    h.parapet(f.offset(y=14.67,z=6.29),46.58,28)
    h.rotunda(f.offset(y=14.74,z=-5.78),11.31,10.84,12)
    h.dome(f.offset(y=25.56,z=-5.78),12.12,14.87,True)
    for side in [-1.,1.]:
        f0=f.offset(x=side*16.45,y=14.72,z=-6.)
        h.block(f0,11.4,15.44,8.54,2,c=h.STUCCO[2])
        h.tiled_roof(f0.offset(y=8.58,yaw=pi/2.),17.31,13.67,5.06,5)
        h.garden(f0.offset(y=1.04,z=8.71),11.4,10,4)


def kiln(f):
    # A vented, tapered kiln with seven broadsides of geometric tiles.
    f.lathe(14,(-.1,4.96),[(1.,5.27,h.TOAST),(1.59,5.49,h.SAND),
        (5.,5.15,h.MORTAR),(5.63,5.19,h.COPPER),(6.89,5.21,h.TILE),
        (7.26,5.03,h.GOLD),(10.84,3.33,h.MORTAR),(11.91,2.16,h.ROSE),
        (12.44,2.27,h.BONE),(20.14,1.81,h.SAND),(20.87,2.05,h.COBALT),
        (21.18,2.23,h.SEA),(21.88,2.35,h.SAND)])
    for i in range(7):
        q=f.offset(yaw=tau*i/7.+pi/14.).offset(y=1.68,z=5.19)
        h.window(q,1.58,2.92,5,True)
    f.lathe(8,(21.76,1.88),[(23.21,.81,h.LAPIS),(23.44,.63,h.GOLD)])


def port_west(f):
    # Orange portico, upper loggia, tower of the blue sun.
    h.block(f.offset(y=3.25,z=-6.01),31.6,27.01,13.71,4,c="EFB771")
    h.arcade(f.offset(y=3.22,z=9.95),29.7,13.44,4,2.25,True)
    f.box(0,17.01,-3.96,33.56,1.03,31.7,h.MILK,h.SAND)
    h.parapet(f.offset(y=17.39,z=11.53),32.07,23)
    h.garden(f.offset(x=-9.33,y=17.72,z=11.81),12.61,11,7)
    h.garden(f.offset(x=8.61,y=17.84,z=11.81),7.46,8,4)
    h.block(f.offset(x=-8.,y=17.45,z=-5.21),15.73,21.7,10.96,3,c=h.MILK)
    h.tiled_roof(f.offset(x=-7.56,y=28.57,z=-5.21,yaw=pi/2.),25.73,18.33,6.5,6)
    tower=f.offset(x=7.43,y=17.39,z=-8.8)
    h.block(tower,15.58,17.66,21.75,3,2,c="FAAE66")
    tower.box(0,22.17,0,17.53,1.07,19.,h.MILK,h.SAND)
    h.rotunda(tower.offset(y=22.6),7.52,11.88,10)
    h.dome(tower.offset(y=34.49),8.56,15.05)
    h.banner(tower.offset(y=22.3,z=9.85),4.09,7.1,MANDARIN)
    h.banner(tower.offset(x=5.41,y=22.3,z=9.85),3.17,6.21,h.SEA)
    for i in range(2):
        stall(f.offset(x=(i-.5)*14.19,y=3.25,z=11.34),13.85,
              MANDARIN if i else MELON,MARBLE,i)
    for x in [-13.,-5.,3.8,13.76]:
        h.banner(f.offset(x=x,y=16.04,z=11.45),2.18,4.21,h.LAPIS)


def port_east(f):
    # Lookout on a terraced shop with a kiln rising above the balcony.
    h.block(f.offset(x=1.6,y=3.25,z=-6.49),28.66,24.19,12.23,4,c="FECC8D")
    h.arcade(f.offset(y=3.19,z=8.91),29.33,12.3,4,1.71)
    f.box(.07,15.76,-4.29,32.53,.91,29.39,h.BONE)
    f.box(.07,16.33,-4.29,33.32,.36,30.1,MARBLE)
    h.parapet(f.offset(y=16.45,z=10.41),31.48,16)
    h.garden(f.offset(x=-3.8,y=16.61,z=10.59),17.19,14,6)
    h.block(f.offset(x=-5.4,y=16.3,z=-3.63),17.63,22.27,13.03,3,c=h.MILK)
    h.tiled_roof(f.offset(x=-5.4,y=29.32,z=-3.63,yaw=pi/2),25.94,20.23,6.47,6)
    kiln(f.offset(x=10.19,y=16.4,z=-8.43))
    q=f.offset(x=9.8,y=16.45,z=3.4)
    for j in range(6):
        t=q.offset(yaw=j*tau/6).offset(z=4.45)
        h.arcade(t,5.11,9.07,1,.69)
    q.lathe(18,(8.94,5.66),[(9.52,6.21,h.TOAST),(9.96,6.27,MARBLE),(11.18,5.5,h.TILE)])
    h.dome(q.offset(y=11.17),5.59,8.28,True)
    stall(f.offset(x=-3.61,y=3.25,z=10.41),18.39,h.SEA,MARBLE,2)
    for j in range(3):
        vessel(f.offset(x=8.12+j*3.05,y=3.27,z=12.64),1.26,
               [h.LAPIS,h.ROSE,h.SEA][j],MARBLE,1.48-.21*j)
    for i in range(4):
        h.cask(f.offset(x=8.84+i*2.31,y=3.28,z=16.18),.92)
    for j in range(3):
        x=-9.77+j*6.18
        t=f.offset(x=x,y=27.94,z=7.59)
        h.banner(t,2.63,6.21,MANDARIN if j!=1 else h.SEA)


def barge(f, side):
    # Paired low ceramic barges on the flanks of the landing. The centre bay
    # stays clear for a rower approaching the warm-water gallery.
    rings=[]
    ribs=13
    for height,radius,length in [(-1.15,.23,.85),(-.4,.63,.94),
                                  (.37,.885,.985),(.58,.941,.99),
                                  (.89,.99,1.),(1.13,1.,1.),(1.34,1.04,1.)]:
        rim=[]
        for k in range(2*ribs):
            ang=tau*k/(2*ribs)
            x,z=cos(ang),sin(ang)
            rim.append(f.v(x*6.46*length,height+abs(x)**4*.81,z*2.83*radius))
        rings.append(rim)
    face(rings[0],h.INK)
    for i,col in enumerate([h.WALNUT,h.OAK,h.SEA,MARBLE,h.COBALT,h.GOLD]):
        h.join(rings[i][::-1],rings[i+1][::-1],col)
    face(rings[-1][::-1],h.PLANK)
    for i in range(9):
        x=(i-4)*1.22
        f.box(x,1.42+abs(x/6.46)**4*.68,0,.32,.18,
              5.33*(1-(x/6.46)**2)**.5,h.WALNUT)
    for x in [-5.93,5.93]:
        f.lathe(8,(1.48,.35),[(2.56,.32,h.COPPER),(2.89,.38,h.GOLD),
                (3.16,.15,h.BRIGHT)],x=x)
    for i in range(5):
        for j in range(2):
            q=f.offset(x=(i-2)*1.84,y=1.65,z=1.58*j-.75)
            if i<3 or side==1:
                vessel(q,.66+.074*((i+j)%2),h.TILE[i%6] if j else h.ROSE,
                       MINT if j else MARBLE,1.57 if j==0 else 1.08)
            else:
                h.cask(q,.65)
    f.box(-3.46,5.76,0,.16,8.44,.18,h.WALNUT)
    h.banner(f.offset(x=-3.46,y=9.87,z=.2),2.39,4.13,h.SEA if side==1 else MANDARIN)


def fig(f):
    # From the water the tree crown stands proud of the pale plaster.
    f.lathe(11,(0,1.36),[(.23,1.49,h.COPPER),(1.87,1.99,h.ROSE),
               (2.08,2.12,h.GOLD),(2.41,2.22,h.SEA),(2.61,2.12,h.LAPIS)])
    f.lathe(8,(2.35,.53),[(4.1,.42,h.WALNUT),(6.61,.24,h.OAK),(8.64,.14,h.PLANK)])
    for k in range(7):
        q=f.offset(yaw=k*2.4)
        y=6.59+.47*k
        q.beam((0,4.1),(.91,y-.92),.44,0,.48,h.OAK)
        q.beam((.91,y-.92),(2.12,y),.25,0,.24,h.OAK)
        h.bloom(q,1.82,y,.11,2.01,1.73,1.63,h.rng.sample(h.LEAVES,2),8)
        for j in range(4):
            x,z=2.1+1.34*cos(j*1.8),1.22*sin(j*1.8)
            h.bloom(q,x,y+.39,z,1.02,.94,1.05,h.rng.sample(h.LEAVES,2),6)
            h.bloom(q,x,y-.57,z,.24,.31,.25,[h.ROSE,"CB5163"],5)


def frieze(f):
    # Three courses of tesserae, rose centre and alternating bronze scrolls.
    f.box(0,0,0,47.6,1.45,.34,h.COBALT)
    for row in [-1,0,1]:
        for i in range(74):
            x=(i-36.5)*.64
            q=f.offset(x=x,y=.433*row,z=.19)
            col=[h.LAPIS,h.AQUA,h.GOLD,h.COBALT,h.SEA,MINT][(i+row*2)%6]
            q.prism([(-.32,0),(0,-.225),(.32,0),(0,.225)],0,.115,col)
    for side in [-1,1]:
        f.box(0,.724*side,0,47.76,.13,.48,h.BRIGHT)
    for i in range(4):
        q=f.offset(x=(i-1.5)*14.46,y=-.13,z=.35)
        h.disk(q,1.61,.24,h.COPPER,24)
        h.disk(q.offset(z=.22),1.49,.17,h.LAPIS,24)
        for j in range(18):
            a=tau*j/18
            def uv(ang,r):
                return cos(ang)*r,sin(ang)*r
            q.prism([uv(a,1.02),uv(a+.15,1.22),uv(a,1.44),
                     uv(a-.15,1.22)],.389,.49,h.BRIGHT if j%3 else h.AQUA)
        h.swallow(q.offset(z=.522),1.07)


def marina(f):
    h.rng.seed(46731)
    bathing_arcade(f)
    guildhall(f.offset(y=18.74,z=-.51))
    for side in [-1,1]:
        t=f.offset(x=side*41.34)
        quay(t,side)
    port_west(f.offset(x=-41.34))
    port_east(f.offset(x=41.34))
    frieze(f.offset(y=17.65,z=8.28))
    frieze(f.offset(y=32.85,z=6.05))
    for i in range(5):
        q=f.offset(x=(i-2)*8.26,y=33.06,z=6.72)
        h.garden(q,5.13,6,4 if i%2 else 6)
        for k in range(3):
            p=q.offset(x=(k-1)*1.38,z=.81)
            p.lathe(8,(-1.15,.41),[(-.84,.52,h.COPPER),(-.21,.68,h.TOAST),
                      (.05,.78,h.GOLD),(.19,.73,h.SEA)])
    for side in [-1,1]:
        barge(f.offset(x=side*12.97,z=13.),side)
        fig(f.offset(x=side*21.31,y=18.72,z=2.51))
        fig(f.offset(x=side*30.57,y=17.49 if side<0 else 16.43,z=7.75))


if __name__=="__main__":
    QA.mkdir(exist_ok=True,parents=True)
    h.ART.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=[h.g.paint("Baths · painted masonry"), h.g.paint("Baths · ambers",(1.,.53,.095)),
          h.g.paint("Baths · bronze")]
    bronze=mats[-1].node_tree.nodes.get("Principled BSDF")
    bronze.inputs["Metallic"].default_value=.39
    bronze.inputs["Roughness"].default_value=.38
    report,_=h.export(marina,mats)
    assert 80000<=report["triangles"]<=130000 and report["draws"]<=4,report
    assert all(a>=b for a,b in zip(report["min"],[-60.,-6.,-23.])),report
    assert all(a<=b for a,b in zip(report["max"],[60.,67.,21.])),report
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"falls_marina.blend"))
