"""Swallow Valley's harvest express. Model space is Godot metres, +X travel.

The track datum is the railhead, +Y up. Both couplings are modelled to their
contact faces. To assemble, place each next vehicle one body length farther
back. The wheelset is shared by the locomotive, tender and observation cars.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, ROOT, V, X, Y, Z, bez, material, inspect, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/meadow"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/meadow_express"
PAINT, BRASS, GLASS, LAMP = range(4)
SIDES = (-1, 1)
INK, IRON, GUN, STEEL = "161929", "242638", "334759", "7d99ab"
OAK, BROWN, WINE, RUBY, RED = "98502f", "592836", "6d122b", "ad1730", "ee3837"
COPPER, GOLD, PALE, IVORY = "be5f27", "f4a431", "ffe076", "ffe4ad"
LAKE, SKY = "174967", "56baca"
LENGTHS = {"engine": 75., "coach": 51.}
WHEELS = {"engine": [-6.,-13.2,-20.4,-27.6,-34.8,-42.,-52.2,-59.7,-67.6],
          "coach": [-5.75,-13.1,-37.9,-45.25]}
RADIUS = 3.25
CHIMNEY = (-10.,21.9,0.)


class Foundry(Carving):
    def plate(self, outline, z1, z2, rgb, mat=PAINT, part="painted panel"):
        self.piece([[(x,y,z) for x,y in outline] for z in (z1,z2)],rgb,mat,part)

    def box(self, x,y,z, length,height,width, rgb, mat=PAINT, part="frame"):
        self.plate([(x+length*u,y+height*v) for u,v in
                    ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))],
                   z-width*.5,z+width*.5,rgb,mat,part)

    def barrel(self, y,z, profile, mat=BRASS, n=24, part="boiler"):
        rings = [[(x,y+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]
                 for x,r,_ in profile]
        self.piece(rings,lambda j,i,p: profile[j][2],mat,part,True)

    def turret(self, x,z, profile, n=16, part="turned fitting"):
        self.tiers([(x,y,z,r,r) for y,r,_ in profile],n,
                   [c for _,_,c in profile],BRASS,part,smooth=True)

    def rim(self, side):
        # A closed lathed rim, its edge and the polished tyre share vertices.
        profile = [(2.64,2.73,WINE),(3.25,2.73,IRON),(3.25,3.72,STEEL),
                   (3.16,3.91,IVORY),(3.,3.91,PALE),(2.93,3.81,RED),
                   (2.64,3.8,RUBY)]
        start, count, n = len(self.vertices), len(profile), 28
        rings = [[(r*cos(tau*i/n),r*sin(tau*i/n),z*side) for r,z,c in profile]
                 for i in range(n)]
        self.piece(rings,lambda j,i,p: profile[i][2],BRASS,"turned tyre")
        del self.faces[-2:],self.materials[-2:]
        end = start+(n-1)*count
        for i in range(count):
            j = (i+1)%count
            self.faces.append((end+i,end+j,start+j,start+i))
            self.materials.append((BRASS,False))


def axle(g):
    g.tube([(0,0,-4.3),(0,0,4.3)],.46,IRON,PAINT,n=12,detail="steel axle")
    for s in SIDES:
        g.rim(s)
        for i in range(12):
            a = i*tau/12
            g.piece([[(r*cos(a)-u*w*sin(a),r*sin(a)+u*w*cos(a),s*z)
                      for u,z in ((-1.,3.08),(1.,3.08),(.74,3.64),(-.74,3.64))]
                     for r,w in ((.48,.23),(1.48,.114),(2.39,.132),(2.73,.23))],
                    lambda j,k,p: (WINE,RUBY,RED,RUBY)[k],PAINT,"cast spoke")
        # An offset crank and the opposing crescent balance weight make
        # rotation visible even from well outside the viaduct.
        center = .34*pi if s==1 else -.16*pi
        crank = (1.75*cos(center),1.75*sin(center))
        g.piece([[(r*cos(a),r*sin(a),s*z) for r,z in
                  ((1.66,3.56),(2.92,3.56),(2.92,3.89),(1.66,3.89))]
                 for a in (center+pi+.84*(j/5-1.) for j in range(11))],
                GUN,BRASS,"counterweight")
        g.tube([(0,0,s*3.71),(*crank,s*3.71)],.43,RUBY,PAINT,n=8,detail="crank arm")
        g.disk((*crank,s*4.),s*Z,.39,.39,.39,GOLD,BRASS,n=8)
        g.disk((0,0,s*3.6),s*Z,.85,.85,.88,GOLD,BRASS)
        g.disk((0,0,s*4.28),s*Z,.43,.43,.18,STEEL,BRASS,n=6)


def coupling(g, x, direction):
    g.box(x+direction*1.35,5.74,0,2.7,.72,1.36,IRON)
    for s in SIDES:
        g.barrel(5.82,s*3.47,[(x,1.,IRON),(x+direction*.24,1.,GUN),
                               (x+direction*.4,.51,STEEL),(x+direction*2.55,.51,IRON)],
                 n=10,part="spring buffer")


def bed(g, front, back, width, wheels):
    center,length = (front+back)*.5,front-back
    g.box(center,6.95,0,length,.76,width,IRON)
    g.box(center,7.56,0,length,.57,width+.21,OAK)
    for s in SIDES:
        g.box(center,6.,s*1.83,length,1.74,.64,GUN)
        g.box(center,7.24,s*width*.5,length,.29,.26,GOLD,BRASS)
        g.box(center,6.78,s*width*.5,length,.48,.24,WINE)
        for x in wheels:
            g.box(x,5.4,s*2.02,1.67,2.9,.96,IRON)
            g.disk((x,3.25,s*2.24),s*Z,.91,.91,.27,GUN,BRASS,n=8)
            # The springs sit inboard of the wheels, on the longitudinal beams.
            for j in range(2):
                g.tube([(x+u,5.45+.25*j+.132*u*u,s*2.49)
                        for u in (-2.3,-1.1,0.,1.1,2.3)],
                       .14,STEEL,BRASS,n=4,detail="leaf spring")


def roof(g, front,back, height,width,red=False):
    # Roll the canopy through a continuous section, with projecting eaves.
    def section(x,extra):
        return [(x,height-.39+extra,-width),(x,height-.39+extra,width)]+[
            (x,height+extra+1.68*sin(a),width*cos(a)) for a in (pi*j/14 for j in range(15))]
    color = RUBY if red else GUN
    g.piece([section(x,0) for x in (back,front)],
            lambda j,i,p: tone(color,.77+.5*max(0.,p.y-height)/1.68),PAINT,"vaulted roof")
    for x in (front-.2,back+.2):
        g.tube(section(x,.05)[2:],.14,GOLD,BRASS,n=6,detail="rolled cornice")
    for s in SIDES:
        g.box((front+back)*.5,height-.25,width*s,front-back,.21,.21,GOLD,BRASS)


def badge(g, x,y,z, unit=1.):
    # Twin forked tails and folded primaries form the Swallow Valley crest.
    s = 1 if z>0 else -1
    g.disk((x,y,z),Z*s,.92*unit,.92*unit,.12,GOLD,BRASS,n=16)
    g.disk((x,y,z+.1*s),Z*s,.73*unit,.73*unit,.11,WINE,PAINT,n=16)
    for side in SIDES:
        for i in range(3):
            shape = [(x+side*u*unit,y+(v-.27*i)*unit) for u,v in
                     ((.55,.38),(2.54-.31*i,.82),(2.24-.31*i,.53),(.83,.22))]
            g.plate(shape,z,z+s*.16,IVORY if i==0 else GOLD,BRASS,"winged badge")
    shape = [(-.66,.24),(-.15,.02),(.21,.51),(.18,.09),(.72,.04),(.14,-.19),
             (-.12,-.08),(-.59,-.31),(-.27,-.09)]
    g.plate([(x+dx*unit,y+dy*unit) for dx,dy in shape],z+.18*s,z+.26*s,PALE,BRASS,"swallow")


def window(g, x, y, z, w, h, curtains=True):
    s = 1 if z>0 else -1
    for dz,trim,color,mat in ((.105,0.,GOLD,BRASS),(.16,.14,INK,PAINT),(.2,.245,LAKE,GLASS)):
        r = w*.5-trim
        edge = [(x-r,y+trim),(x+r,y+trim)]
        edge.extend((x+r*cos(a),y+h-w*.34+.68*r*sin(a)) for a in (pi*i/8 for i in range(9)))
        g.plate(edge,z+s*(dz-.09),z+s*dz,color,mat,"arched reveal")
    g.plate([(x-r,y+h*.48),(x+r,y+h*.68),(x+r,y+h*.77),(x-r,y+h*.59)],
            z+s*.18,z+s*.23,SKY,GLASS,"window reflection")
    if curtains:
        for side in SIDES:
            g.plate([(x+side*u*r,y+v*h) for u,v in
                     ((1.,.78),(.63,.9),(.66,.78),(.89,.37),(.74,.07),(1.,.07))],
                    z+s*.23,z+s*.26,WINE,PAINT,"velvet drape")
    g.box(x,y+.65*h,z+.27*s,r*2+.08,.12,.13,IVORY)
    g.box(x,y+.043,z+.13*s,w+.2,.18,.39,COPPER,BRASS)


def coach(g):
    bed(g,-1.8,-49.2,12.81,WHEELS["coach"])
    coupling(g,0,-1)
    coupling(g,-51,1)
    c = -25.5
    g.box(c,9.51,0,39.,3.61,11.82,RUBY)
    g.box(c,14.07,0,39.,5.83,11.8,IVORY)
    roof(g,-1.69,-49.31,16.97,6.85)
    # Raised observation lantern. Flashed ribs and vents read in the high pass.
    g.box(c,18.59,0,35.4,1.61,6.44,WINE)
    roof(g,-7.1,-43.9,19.43,3.59,True)
    for j in range(6):
        x = c+5.9*(j-2.5)
        g.turret(x,0,[(20.91,.48,IRON),(21.05,.58,GUN),(21.35,.58,IRON),
                      (21.44,.84,COPPER),(21.69,.53,GOLD)],n=10,part="air scoop")
    for s in SIDES:
        g.box(c,11.31,s*5.98,39.2,.19,.22,PALE,BRASS)
        g.box(c,8.09,s*5.98,39.2,.23,.22,PALE,BRASS)
        g.box(c,15.94,s*5.94,39.22,.13,.17,RUBY)
        g.box(c,16.34,s*5.97,39.2,.62,.2,WINE)
        for i in range(9):
            x = c+4.22*(i-4)
            window(g,x,11.69,5.91*s,3.46,4.12)
            g.box(x,18.82,3.23*s,3.57,.83,.15,LAKE,GLASS)
            g.box(x,18.98,3.32*s,3.57,.1,.06,SKY,GLASS)
            if i==4:
                badge(g,x,9.6,s*6.01,1.02)
                continue
            g.box(x,9.69,5.93*s,3.78,2.3,.2,WINE)
            g.box(x,9.69,6.025*s,3.53,2.09,.11,GOLD,BRASS)
            g.box(x,9.69,6.094*s,3.39,1.96,.14,RUBY)
            g.plate([(x-.71,9.69),(x,9.95),(x+.71,9.69),(x,9.43)],
                    6.12*s,6.21*s,GOLD,BRASS,"coach lining")
        for end,sign in ((-6.,1),(-45.,-1)):
            x = end+3.56*sign
            for k in range(6):
                g.box(x,9.19,s*(1.89+k*.86),.14,2.76,.14,GOLD,BRASS)
            g.box(x,9.43,s*6.23,.39,3.19,.41,WINE)
            g.box(x,13.66,s*6.23,.2,6.37,.2,GOLD,BRASS)
            g.box(x,10.65,s*4.06,.32,.31,4.53,OAK)
            g.tube([(x,16.52,s*6.24),(x+sign*.08,15.72,s*6.24),
                    (end+1.85*sign,13.66,s*6.24)],.14,GOLD,n=5,detail="porch brace")
            g.disk((x,15.34,s*6.38),s*Z,.34,.46,.26,PALE,LAMP,n=8)
            for j in range(3):
                g.box(end+sign*1.66,7.32-.62*j,s*(6.27+j*.34),3.,.22,.78,OAK)
            g.box(end+.07*sign,12.11,s*1.69,.32,8.29,3.07,OAK)
            g.box(end+.29*sign,13.66,s*1.67,.22,3.66,2.59,LAKE,GLASS)
            g.disk((end+.37*sign,11.16,s*.54),sign*X,.15,.15,.17,GOLD,BRASS,n=6)
        g.tube([(-12.,5.77,4.88*s),(-18.,3.77,4.88*s),(-33.,3.77,4.88*s),
                (-39.,5.77,4.88*s)],.16,GUN,n=6,detail="queen post truss")
    g.barrel(4.62,0,[(-35,1.14,IRON),(-34,1.73,GUN),(-17,1.73,GUN),(-16,1.14,IRON)],
             n=14,part="air reservoir")


def smokebox(g):
    # The wrap is enamel. The firebox, splice bands, polished pipes and the
    # inner rolled rim of the chimney catch the sun on the overflight.
    y = 12.71
    g.barrel(y,0,[(-35.7,5.41,WINE),(-32.8,5.48,RUBY),(-30.9,5.05,RED),
                  (-14.,5.05,RUBY),(-13.92,5.1,WINE)],PAINT,32)
    g.barrel(y,0,[(-14.3,5.11,IRON),(-13.9,5.23,GUN),(-6.69,5.23,GUN),
                  (-6.22,5.14,IRON),(-5.97,4.8,INK)],n=32,part="smokebox jacket")
    for x,r,w in ((-33.4,5.48,.22),(-30.77,5.05,.46),(-25.69,5.05,.2),
                  (-20.69,5.05,.25),(-15.7,5.05,.2),(-14.,5.25,.43),(-6.74,5.23,.49)):
        g.barrel(y,0,[(x-w,r-.16,COPPER),(x-w*.78,r+.1,GOLD),
                      (x+w*.65,r+.1,PALE),(x+w,r-.08,COPPER)],n=32,part="boiler band")
    g.barrel(y,0,[(-6.05,4.58,COPPER),(-5.77,4.59,GOLD),(-5.61,4.22,PALE),
                  (-5.54,4.,IRON),(-5.27,3.79,GUN),(-4.99,2.61,IRON),
                  (-4.82,1.15,INK)],n=32,part="domed inspection hatch")
    for i in range(14):
        a = tau*i/14
        g.disk((-5.78,y+4.46*cos(a),4.46*sin(a)),X,.18,.18,.24,PALE,BRASS,n=6)
    for angle in (pi*.25,pi*.75):
        axis = V((0,cos(angle),sin(angle)))
        center = V((-4.85,y,0))
        g.tube([center-axis*2.5,center+axis*2.5],.17,COPPER,n=8,detail="hatch dogs")
    g.disk((-4.76,y,0),X,1.12,1.12,.63,GOLD,BRASS,n=12)
    g.disk((-4.35,y,0),X,.73,.73,.37,RED,PAINT,n=8)
    g.turret(-10.,0,[(17.3,2.07,IRON),(17.8,1.87,GUN),(18.08,1.57,GOLD),
                      (18.21,1.47,COPPER),(18.4,1.21,IRON),(19.82,1.24,GUN),
                      (21.13,1.99,IRON),(21.31,2.24,GOLD),(21.64,2.21,PALE),
                      (21.9,2.12,GOLD),(21.9,1.77,COPPER),(21.5,1.67,INK),
                      (20.9,1.51,INK)],24,"flared chimney")
    for x,r in ((-17.88,1.69),(-27.99,1.91)):
        g.turret(x,0.,[(17.03,r*1.21,WINE),(17.86,r*1.17,GOLD),(18.04,r,RED),
                       (19.96,r,RUBY),(20.18,r*1.05,GOLD),(20.32,r*.94,PALE),
                       (20.77,r*.75,COPPER),(21.,.38,GOLD)],20,"steam dome")
    g.turret(-22.87,0.,[(17.51,1.21,COPPER),(17.97,1.13,GOLD),(18.24,.41,GUN),
                         (19.36,.44,STEEL),(19.56,.33,IRON)],12,"bell mount")
    g.turret(-22.87,0.,[(19.17,1.35,PALE),(19.38,1.41,GOLD),(19.62,1.08,COPPER),
                         (20.81,.72,GOLD),(21.06,.23,PALE)],16,"signal bell")
    for s in SIDES:
        g.tube([(-35.32,14.1,s*5.61),(-14.34,14.1,s*5.61),(-7.32,14.1,s*5.61),
                (-6.9,13.78,s*5.35),(-6.9,12.36,s*5.23)],
               .15,PALE,n=8,detail="handrail")
        for x in (-33.,-29.,-24.,-19.,-14.,-9.):
            g.tube([(x,14.1,4.55*s),(x,14.1,s*5.67)],.16,GOLD,n=6,detail="rail stanchion")
        g.barrel(6.47,s*5.5,[(-12.1,.98,INK),(-11.7,1.36,COPPER),(-11.51,1.46,GOLD),
                              (-6.36,1.46,RUBY),(-6.03,1.47,GOLD),(-5.62,1.12,GUN)],
                 n=16,part="steam cylinder")
        g.tube([(-33.79,8.25,s*5.79),(-29.6,9.28,s*5.67),(-14.17,9.28,s*5.67),
                (-12.3,8.82,s*5.53),(-11.32,7.51,s*5.4)],.38,COPPER,n=8,detail="injector pipe")
        g.tube([(-33.74,10.79,s*5.36),(-14.17,10.79,s*5.36),(-9.45,10.79,s*5.39),
                (-8.49,10.11,s*5.45),(-8.41,7.55,s*5.52)],.19,GOLD,n=8,detail="steam pipe")
        g.barrel(5.69,s*5.49,[(-20.66,.34,GUN),(-13.18,.34,STEEL),(-11.79,.27,IVORY)],
                 n=8,part="valve guide")
        g.box(-15.48,5.71,5.46*s,2.18,.81,.84,GUN)


def pilot(g):
    # A splayed catcher with daylight between the slats, dipped at its prow.
    g.box(-3.07,6.62,0,1.79,1.52,13.55,RUBY)
    g.box(-2.13,7.2,0,.23,.29,13.6,PALE,BRASS)
    g.box(-1.14,6.24,0,2.28,.75,1.35,IRON)
    for s in SIDES:
        g.tube([(-.42,1.35,0),(-1.48,1.61,s*6.81)],.36,WINE,PAINT,n=5,detail="prow")
        for j in range(6):
            u = (j+.45)/6
            g.tube([(-.42-1.06*u,1.35+u*.26,s*u*6.81),(-2.86,5.91,s*u*6.23)],
                   [.24,.17],RED,PAINT,n=5,detail="pilot blade")
        g.barrel(6.55,s*4.79,[(-2.24,.48,IRON),(-1.31,.54,GUN),
                               (-1.08,.96,GOLD),(-.76,.97,IRON)],n=12,part="front buffer")
        g.disk((-2.1,6.54,s*2.56),X,.24,.24,.22,PALE,BRASS,n=6)
        g.tube([(-3.48,7.63,5.79*s),(-5.49,10.23,4.25*s),(-6.51,10.61,4.21*s)],
               .21,GOLD,n=6,detail="guard brace")
        g.tube([(-6.17,14.81,2.64*s),(-5.4,17.99,1.58*s),(-5.41,18.86,.79*s)],
               .24,IRON,n=6,detail="lamp bracket")
    g.barrel(18.96,0,[(-7.06,1.19,INK),(-6.89,1.38,COPPER),(-5.,1.42,GOLD),
                      (-4.83,1.44,PALE),(-4.72,1.13,IRON)],part="headlight bezel")
    g.disk((-4.71,18.96,0),X,1.07,1.07,.42,PALE,LAMP,n=16)


def cab(g):
    g.box(-40.6,9.67,0,11.32,3.94,12.74,WINE)
    g.box(-40.6,14.72,0,11.32,6.77,12.74,RUBY)
    roof(g,-33.39,-47.31,18.87,7.18)
    g.box(-40.6,18.16,0,11.66,.93,13.23,WINE)
    for s in SIDES:
        for x in (-37.86,-43.22):
            window(g,x,11.34,s*6.38,4.55,6.1,False)
            g.box(x,14.,s*6.69,.19,5.13,.2,GOLD,BRASS)
        g.box(-40.6,9.46,s*6.38,10.31,2.87,.17,RED)
        for h in (7.99,10.96,17.96):
            g.box(-40.6,h,s*6.49,11.5,.21,.21,GOLD,BRASS)
        for x in (-46.03,-35.2,-40.54):
            g.box(x,14.69,6.51*s,.23,6.06,.24,PALE,BRASS)
        badge(g,-40.6,9.49,s*6.57,1.25)
        g.disk((-34.91,16.38,s*4.44),X,1.49,1.49,.23,GOLD,BRASS,n=20)
        g.disk((-34.72,16.38,s*4.44),X,1.24,1.25,.25,LAKE,GLASS,n=16)
        for j in range(3):
            g.box(-44.62,6.72-j*.84,s*(6.31+.3*j),2.83,.23,.96,IRON)
            g.box(-44.62,6.74-j*.84,s*(6.79+.3*j),2.86,.19,.14,GOLD,BRASS)
        g.tube([(-45.93,11.36,s*6.49),(-45.93,11.12,s*6.91),
                (-45.93,5.35,s*6.91)],.12,PALE,n=6,detail="cab grip")
    for i in range(5):
        x = -35.34-1.91*i
        g.box(x,20.52,0,.95,.39,5.26,GUN)


def tender(g):
    bed(g,-49.25,-73.19,12.19,WHEELS["engine"][6:])
    coupling(g,-75.,1)
    g.box(-61.25,10.71,0,22.92,6.09,11.69,RUBY)
    g.box(-61.25,13.77,0,23.21,.29,11.98,GOLD,BRASS)
    g.box(-61.25,14.31,0,22.9,.98,11.69,WINE)
    for s in SIDES:
        g.plate([(-72.7,14.45),(-49.78,14.45),(-49.27,16.64),
                 (-63.64,16.64),(-70.6,15.32),(-72.7,15.28)],s*5.44,s*5.84,RUBY)
        g.tube([(-72.7,15.28,s*5.68),(-70.6,15.32,s*5.68),(-63.64,16.64,s*5.68),
                (-49.27,16.64,s*5.68)],.19,PALE,n=6,detail="bunker rail")
        g.box(-61.25,10.77,s*5.87,21.95,5.07,.21,GOLD,BRASS)
        g.box(-61.25,10.77,s*5.99,21.62,4.73,.17,WINE)
        g.box(-61.25,10.77,s*6.07,21.22,4.39,.17,RUBY)
        badge(g,-61.25,10.77,s*6.21,1.88)
        for j in range(6):
            x = -51.42-j*3.93
            for h in (8.97,12.56):
                g.disk((x,h,s*6.16),s*Z,.155,.155,.12,PALE,BRASS,n=6)
        g.box(-72.75,12.49,s*4.89,.57,1.52,1.1,IRON)
        g.disk((-73.07,12.48,s*4.89),-X,.44,.55,.31,PALE,LAMP,n=8)
    g.turret(-69.55,0.,[(14.12,2.37,IRON),(15.52,2.48,GUN),(15.81,2.27,GOLD),
                        (16.03,2.13,IRON)],20,"water refill cap")
    g.box(-69.55,16.1,0,.38,.4,3.98,COPPER,BRASS)
    for j in range(7):
        x = -51.03-j*2.2
        for k in range(5):
            z = (k-2)*2.02+.27*cos(2.11*j*k)
            h = 16.73+sin(j*2.04+k*1.79)+.88*sin(j*.66)-.17*z*z
            h = max(15.1,h)
            g.tiers([(x,14.38,z,1.44,1.23),(x+.33,h-.45,z+.21,1.4,1.04),
                     (x-.27,h,z,.75,.62)],6,[INK,IRON,GUN],PAINT,"coal",phase=j+k*.5,rough=.14)


def engine(g):
    bed(g,-2.49,-46.41,12.77,WHEELS["engine"][:6])
    g.box(-47.75,6.51,0,4.41,.89,5.67,IRON)
    for s in SIDES:
        g.tube([(-45.71,8.46,s*3.36),(-47.82,5.7,s*3.58),(-50.02,7.3,s*3.64)],
               .31,IRON,PAINT,n=8,detail="vacuum hose")
    smokebox(g)
    pilot(g)
    cab(g)
    tender(g)


def export(name, sculpt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Foundry("Swallow Valley "+name)
    sculpt(g)
    mats = [material("Coach enamel",.44,.09),material("Chased brass",.31,.51)]
    if name!="axle":
        mats.extend((material("Blue glazing",.23,.21,(.018,.042,.062)),
                     material("Amber flame",.22,.02,(1.,.54,.1))))
    triangles = sum(len(face)-2 for face in g.faces)
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/(name+".glb")
    painted_glb(obj,path)
    audit = inspect(path,g.parts)
    assert audit["triangles"]==triangles
    bx,by,bz = audit["bounds"]
    if name=="axle":
        assert bx==by==[-RADIUS,RADIUS] and abs(bz[0]+bz[1])<.001
        audit["radius_m"] = RADIUS
        audit["rail_centres_z_m"] = [-3.3,3.3]
    else:
        assert bx==[-LENGTHS[name],0.] and by[0]>0 and by[1]<=22.
        assert max(-bz[0],bz[1])<=7.5
        audit["pivots_m"] = [[x,RADIUS,0] for x in WHEELS[name]]
        if name=="engine":
            audit["stack_top_m"] = CHIMNEY
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+".blend")))=={"FINISHED"}
    return audit


def main():
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    report = {part.__name__:export(part.__name__,part) for part in (engine,coach,axle)}
    total = sum(data["triangles"] for data in report.values())
    assert total<=75000,total
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print("PASS Swallow Valley Express",total,"unique triangles")


if __name__=="__main__":
    main()
