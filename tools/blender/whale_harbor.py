"""The Orichalcum Port and a twin-hulled solar packet at the last cloudbank.

Godot metres, Y up, the waterfront faces +Z and -X. Packet bow faces +Z.
Use world_tour_blender.ps1 -Model whale_harbor to rebuild both meshes.
"""
import json
from math import cos, sin, pi, tau, atan2
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend
from meadow_bakery import Mason
from whale_garden import (band, STONE, METAL, CRYSTAL, SILK, CREAM, WHITE, BUFF, SAND, AMBER,
                          SUN, BRONZE, FIRE, TURQUOISE, TURQUOISE_LIT, NIGHT, TEAL, INDIGO,
                          CEDAR, BARK, RUST, SIDES)
from tour_paint import painted_glb

ART=ROOT/'godot/art/whale'
QA=ROOT/'artifacts/grand-prix/world-tour/qa/whale_harbor'
LIGHT=4
SEA, BRASS, HONEY, SKY, PALE='074159','df8833','c27938','4888ab','92ece5'


def radial(angle):
    return V((cos(angle),sin(angle),0))


class Port(Mason):
    def hoop(self,center,r,w,d,tint,n=32,mat=METAL):
        # The lock is on the lower edge. Two bevels catch a thin strip of sky.
        p=V(center)
        profile=((r-w,-d*.84),(r,-d*.84),(r,d*.46),(r-.24*w,d),(r-w,d))
        self.piece([[p+radial(i*tau/n-pi/2)*u+Z*z for u,z in profile]
                    for i in range(n+1)],tint,mat,'bevelled annulus')

    def rod(self,a,b,r,tint,mat=STONE,detail='stay',n=5):
        self.tube([a,b],r,tint,mat,n,detail)

    def plate(self,center,normal,r,h,tint,mat=METAL,n=8):
        self.disk(center,normal,r,r,h,tint,mat,'escutcheon',n)


def vault(g,w,h,top):
    # Paired stone arches, a central pendant and an amber intrados.
    for s in SIDES:
        rings=[]
        for j in range(9):
            t=j/8
            x=s*w*.5*(1.-t**1.87)
            y=h+(top-h-1.06)*(.72*t+.28*t**4)
            rings.append([(x,y,-1.12),(x,y,1.12),(x,top,1.12),(x,top,-1.12)])
        g.piece(rings,lambda j,k,p: WHITE if k>1 else CREAM,STONE,'arcade')
        g.tube([V(r[1])+Z*.07 for r in rings],.28,AMBER,METAL,5,'inner gold leaf')
    g.disk((0,top-.69,1.24),Z,.84,1.54,.37,TURQUOISE,CRYSTAL,'key',7)


def rotunda(g):
    # A waterline plinth and a continuous half-open promenade under the nave.
    outline=[(-11.,34.,39.),(1.18,37.51,44.),(3.81,42.63,49.8),(9.17,44.3,51.38),
             (10.47,44.3,51.38),(13.24,42.56,50.43),(15.44,43.38,50.63),(16.81,42.94,50.04)]
    g.tiers([(0,h,0,w,d) for h,w,d in outline],36,
            [INDIGO,TEAL,TURQUOISE,INDIGO,AMBER,CREAM,SAND,WHITE],detail='wharf stylobate')
    for i in range(3):
        g.tiers([(0,16.59+i*.61,0,41.-i*.86,49.32-i*.76),
                 (0,17.21+i*.61,0,40.94-i*.86,49.17-i*.76)],32,[SAND,CREAM],detail='temple step')
    g.tiers([(0,17.,0,28.4,35.17),(0,55.,0,28.4,35.17)],16,NIGHT,detail='nave',phase=pi/16)
    arc=16
    for i in range(arc):
        a=tau*i/arc
        x,z=36.58*sin(a),42.48*cos(a)
        g.tiers([(x,h,z,r,r) for h,r in
                 ((17.54,3.13),(19.21,3.13),(20.86,2.44),(22.23,1.82),(31.61,1.44),
                  (37.23,1.69),(38.94,1.99),(39.85,2.63),(41.69,2.87))],9,
                [BRONZE,SAND,CREAM,WHITE,CREAM,WHITE,SAND,BRONZE,AMBER],detail='ivory pier')
        for h,r in ((21.53,2.41),(38.21,2.29)):
            g.roll(x,h,z,r,.92,AMBER,'gilt pier cuff',METAL,9)
        b=a+tau/arc
        x1,z1=36.58*sin(b),42.48*cos(b)
        span=V((x1-x,0,z1-z))
        yaw=atan2(z-z1,x1-x)
        with g.at((x+x1)*.5,0,(z+z1)*.5,yaw):
            vault(g,span.length,39.64,51.36)
            g.block(0,19.93,0,span.length,.51,.81,BRASS,'baluster rail',METAL)
            for j in (-2,-1,0,1,2):
                g.block(j*span.length/6,19.,0,.52,2.53,.62,CREAM,'stone baluster')
        # Recessed lights belong to the sanctuary, behind the outer stone piers.
        with g.at(sin(a)*28.06,0,cos(a)*34.79,atan2(sin(a)/28.,cos(a)/35.)):
            g.block(0,34.67,0,8.12,24.81,1.38,TEAL,'stained window reveal')
            g.block(0,34.11,.68,6.59,22.52,.42,TURQUOISE if i%3 else AMBER,
                    'stained glass',CRYSTAL if i%3 else LIGHT)
            g.block(0,33.52,.96,.53,23.33,.24,AMBER,'mullion',METAL)
            for s in SIDES:
                g.brace(s*3.33,32.14,0,40.22,1.,.56,.47,BRONZE)
    # Spherical upper story and its two different shells, both visible from
    # the port approach. The brass ribs align with the columns below.
    profiles=[(49.79,39.03,45.19),(51.27,40.31,46.57),(52.77,41.68,47.92),
              (54.03,41.72,47.93),(54.54,40.07,46.37),(58.18,36.92,42.31),
              (61.77,33.07,38.52),(64.06,28.9,34.17),(66.11,23.04,26.62)]
    g.tiers([(0,y,0,w,d) for y,w,d in profiles],32,
            [WHITE,SAND,BRASS,SUN,INDIGO,TEAL,TURQUOISE,SEA,AMBER],detail='lower tiled dome')
    for i in range(arc):
        a=i*tau/arc
        g.tube([(w*sin(a),h,d*cos(a)) for h,w,d in profiles[3:]],
               [.88,.74,.63,.56,.52,.45],AMBER,METAL,6,'flying rib')
        g.plate((41.64*sin(a),52.56,47.78*cos(a)),(sin(a),0,cos(a)),1.13,.68,
                TURQUOISE_LIT,CRYSTAL,7)
    g.tiers([(0,h,0,w,d) for h,w,d in
             ((64.73,25.21,28.64),(67.55,24.72,28.07),(68.62,21.94,24.43),
              (82.18,21.94,24.43),(83.74,24.11,26.92),(85.08,24.12,26.96))],24,
            [BRONZE,WHITE,NIGHT,SEA,CREAM,AMBER],detail='clerestory')
    for i in range(12):
        a=tau*i/12
        with g.at(21.64*sin(a),0,24.06*cos(a),a):
            g.block(0,75.13,.31,7.41,11.66,1.21,CREAM,'upper window pier')
            g.block(0,75.17,.91,5.79,11.1,.61,AMBER,'amber glass',LIGHT)
            g.block(0,75.52,1.46,.54,11.31,.88,BRONZE,'rhythm')
            for s in SIDES:
                g.brace(0,79.57,s*2.79,76.25,1.37,.56,.66,TEAL)
    dome=[(85.,23.5,26.91),(87.1,23.1,26.35),(92.8,21.11,24.68),(98.74,17.08,20.37),
          (103.62,11.93,14.36),(107.41,6.76,8.49),(109.51,2.81,3.79)]
    g.tiers([(0,h,0,w,d) for h,w,d in dome],32,
            [INDIGO,SEA,TEAL,TURQUOISE,'4eb4ae',TEAL,BRASS],detail='lantern dome',smooth=True)
    for i in range(16):
        a=i*tau/16
        g.tube([(w*sin(a),h,d*cos(a)) for h,w,d in dome],
               [.69,.66,.61,.56,.49,.43,.29],SUN if i%2 else AMBER,METAL,5,'lantern spine')
    g.tiers([(0,h,0,r,r) for h,r in ((107.4,5.41),(109.4,6.14),(110.2,5.32),(111.2,2.18),
             (113.5,2.74),(115.26,2.43),(121.84,.91),(126.42,1.02),(128.88,.11))],
            11,[BRASS,SUN,BRONZE,AMBER,TURQUOISE,TURQUOISE_LIT,AMBER,BRASS,SUN],METAL,'beacon')
    g.hoop((0,118.3,0),6.21,.98,.86,SUN,18)
    g.plate((0,118.41,0),Z,3.56,2.87,TURQUOISE_LIT,CRYSTAL,10)


def stilt(g,y):
    data=[(-47.,6.05),(-39.,5.76),(-36.92,4.19),(-27.31,2.84),(-21.,2.26),(-3.,2.09),
          (y-9.,3.11),(y-4.,4.67),(y-3.,6.43),(y,6.57)]
    g.tiers([(0,h,0,r,r) for h,r in data],9,
            [SEA,TEAL,BRONZE,BRASS,SUN,BRASS,BRONZE,AMBER,TURQUOISE,BRONZE],METAL,'pier leg')
    for h,r in ((-32.,4.37),(-16.,2.81),(y-5.72,4.18)):
        g.roll(0,h,0,r,1.11,AMBER,'stilt collar',METAL,9)
    for side in SIDES:
        for n in (X,Z):
            g.tube([Y*(-8.57),Y*(y-9.05)+n*4.69*side,Y*(y-1.64)+n*10.51*side],
                   [1.08,1.47,1.91],AMBER,METAL,5,'bifurcated elbow')


def bollard(g,x,z,level):
    g.roll(x,level-.33,z,1.53,1.64,TEAL,'capstan',METAL,7)
    g.roll(x,level+1.31,z,.94,3.76,BRONZE,'mooring pin',METAL,7)
    g.roll(x,level+4.37,z,1.47,.93,AMBER,'cleat',METAL,7)
    g.plate((x,level+5.43,z),Y,.96,1.04,TURQUOISE_LIT,CRYSTAL,6)


def cargo(g,x,y,z,k):
    with g.at(x,y,z,.09*x,k):
        g.block(0,1.77,0,4.41,3.52,3.68,HONEY,'freight')
        for s in SIDES:
            g.block(s*1.57,1.81,0,.51,3.82,4.02,BARK,'lashing')
            g.block(0,1.75+s*1.47,0,4.63,.42,4.23,CEDAR,'crate lid')
            g.brace(-2.,.16,2.,3.45,1.94*s,.28,.27,BUFF)
        g.plate((0,1.78,2.23),Z,.77,.42,AMBER,STONE,5)


def quay(g,s):
    # The piled forker has a broad berth for suspended gondolas. The cargo
    # wharf ends in a stepped prow instead of a square platform.
    level=16.62
    front=89.93 if s==1 else 83.61
    profile=[(-14.,-72.),(-6.91,-81.),(8.,-78.71),(13.82,-67.11),
             (14.1,front-9.36),(10.81,front-3.13),(1.92,front),(-10.8,front-2.1),
             (-15.,front-6.78),(-15.,24.),(-23.64,4.2),(-24.31,-46.46)]
    g.piece([[(s*x*k,h,z*k) for x,z in profile] for h,k in
             ((7.84,.88),(11.83,.97),(12.06,1.),(13.11,1.),(14.94,.97),(16.62,.99))],
            lambda j,i,p: (NIGHT,INDIGO,BRASS,SUN,HONEY,BUFF)[j],STONE,'cargo wharf')
    for z in (-62.,-29.,4.,37.,69.3):
        with g.at(0,0,z):
            stilt(g,12.)
    for i in range(6):
        z=-63.46+i*25.71
        bollard(g,s*11.26,z,level)
        if i<5:
            g.tube([(s*11.26,level+3.72,z),(s*11.42,level+1.86,z+12.86),
                    (s*11.26,level+3.72,z+25.71)],.23,BRONZE,STONE,5,'dock rope')
    for i in range(17):
        g.block(0,16.73,-63.91+i*8.21,23.1,.28,.33,CREAM,'edge of plank')
    for x,z,k in ((-6.33,-62.,1.17),(-4.94,-56.81,1.41),(1.91,-57.7,.91),
                  (2.24,71.,1.03),(7.81,72.22,1.14),(-3.6,74.,1.3),(-4.3,78.72,.85)):
        cargo(g,s*x,16.82,z,k)
    cargo(g,-5.01*s,22.04,-56.47,.77)
    # Short sloping gangways join the inner ring and each quay.
    for z in (-31.48,-6.33):
        g.block(-s*18.,17.11,z,23.92,1.58,11.19,CREAM,'inner gangway')
        for edge in SIDES:
            g.block(-s*18.,20.06,z+edge*4.94,24.46,.52,.57,AMBER,'guard',METAL)
            for x in (8.,14.,20.,26.):
                g.roll(-s*x,17.81,z+edge*4.94,.38,2.32,CEDAR,'rail',STONE,5)


def insignia(g,x,y,z,k):
    with g.at(x,y,z,0,k):
        g.relief([(0,-1.54),(.61,-.34),(1.56,0),(.59,.31),(0,1.62),(-.52,.26),
                  (-1.61,0),(-.54,-.36)],-.09,.12,SUN,'north star',METAL)
        g.plate((0,0,.13),Z,.47,.22,TURQUOISE_LIT,CRYSTAL,6)


def pendulum(g):
    """An open orichalcum meridian. Sightlines cross through the pendulum case."""
    for h,r,tint in ((-30.58,8.07,BRONZE),(-29.41,9.39,TEAL),(-28.14,7.43,AMBER)):
        g.roll(0,h,0,r,1.54,tint,'meridian foot',METAL,12)
    # The open retaining cradle curls up from the dock over both sides.
    for s in SIDES:
        rings=[]
        for j in range(17):
            t=j/16
            a=-pi/2+t*2.39
            thick=5.66*(1.-t)**1.3+.38
            rings.append([(cos(a)*s*r,sin(a)*r,z) for r,z in
                          ((25.21,-3.8),(26.+thick,-3.8),(26.53+thick,-1.7),
                           (26.+thick,.07),(25.21,.07))])
        g.piece(rings,lambda j,i,p: CREAM if i==1 else blend(SAND,WHITE,j/16),STONE,'crescent')
        g.tube([V(ring[3]) for ring in rings],.57,AMBER,METAL,6,'crescent rim')
        g.tube([(s*4.51,-28.45,-3.),(s*11.93,-21.64,-4.71),
                (s*17.45,-12.21,-4.67),(s*18.01,1.39,-3.91)],
               [2.16,1.67,.89,.24],SEA,METAL,7,'keeper')
        g.tube([(s*19.,14.8,-2.41),(s*14.47,24.38,-2.64),(s*5.04,31.73,-2.41),
                (0,37.36,-2.44)],[2.12,1.69,.93,.08],AMBER,METAL,7,'meridian crest')
    for r,w,thick,color in ((26.71,2.67,1.33,BRONZE),(24.87,2.47,1.54,TEAL),
                            (22.59,.76,1.32,SUN),(26.89,.61,1.39,SUN)):
        g.hoop((0,0,0),r,w,thick,color,42)
    for i in range(36):
        a=i*tau/36
        normal=radial(a)
        tangent=Z.cross(normal)
        g.tube([normal*22.32+Z*1.63,normal*(25.33 if i%3==0 else 23.71)+Z*1.67],
               [.18,.27],SUN,METAL,4,'degree tick')
        if i%3==0:
            g.plate(normal*24.46+Z*1.57,Z,.93,.66,TURQUOISE_LIT,CRYSTAL,6)
        if i%6==0:
            # Raised gilded braces that cross the radial band.
            g.tube([normal*21.96-tangent*1.72+Z*1.73,normal*20.36+Z*2.,
                    normal*21.96+tangent*1.72+Z*1.73],.28,AMBER,METAL,5,'escapement')
    g.rod((0,18.73,-2.19),(0,18.73,5.1),2.41,INDIGO,METAL,'spindle',8)
    for side in SIDES:
        g.rod((side*8.,23.73,0),(0,18.7,2.11),1.53,AMBER,METAL,'axle brace',8)
        g.rod((side*.94,18.47,2.61),(6.+side*.91,-6.13,2.61),.66,SUN,METAL,'rod',7)
    g.plate((0,18.73,4.41),Z,4.27,1.46,SUN,METAL,12)
    g.plate((0,18.73,5.66),Z,3.42,1.13,TEAL,METAL,12)
    insignia(g,0,18.73,6.78,1.93)
    with g.at(6.,-7.67,2.83):
        # Suspended faceted lens with an airy outer star.
        g.hoop((0,0,0),9.96,.66,.43,CREAM,18)
        g.hoop((0,0,.54),8.56,1.34,.91,SUN,20)
        g.plate((0,0,.57),Z,6.34,2.14,INDIGO,METAL,11)
        g.tiers([(0,h,1.4,r,r*.74) for h,r in
                 ((-6.49,.29),(-4.27,4.68),(-1.11,5.91),(2.25,4.79),(6.3,.41))],
                9,[SEA,TURQUOISE,TURQUOISE_LIT,PALE,WHITE],CRYSTAL,'sea jewel')
        for i in range(8):
            d=radial(i*tau/8)
            g.tube([d*5.38+Z*1.87,d*8.61+Z,d*10.76],
                   [.53,1.04,.27],AMBER,METAL,5,'star tooth')
            g.plate(d*8.67+Z*1.14,Z,.68,.32,WHITE,STONE,6)
        insignia(g,0,0,5.85,2.23)
    # A facet at the crest and an orange forked flag to show the wind.
    g.plate((0,28.09,-2.47),Z,4.36,1.28,TEAL,METAL,10)
    insignia(g,0,28.09,-1.27,2.31)


def turbine(g):
    # Turbine bearings sit behind the blades, never on the face of the nacre.
    for side in SIDES:
        g.tube([(side*6.,-30.69,-3.11),(side*5.,-22.16,-4.),(side*3.54,-7.64,-7.14),
                (side*1.8,0.,-6.79)],[3.04,2.89,1.71,1.41],AMBER,METAL,7,'shaft carriage')
        g.roll(side*6.,-31.33,-3.11,4.04,2.02,TEAL,'saddle shoe',METAL,8)
    g.rod((0,0,-10.71),(0,0,8.41),4.16,BRONZE,METAL,'axle',12)
    for r,w,thick,z,color in ((27.23,2.71,1.23,-1.4,TEAL),(27.39,.89,.71,-.21,SUN),
                              (24.81,.86,.97,-.41,BRONZE)):
        g.hoop((0.,0.,z),r,w,thick,color,40)
    for i in range(10):
        a=tau*i/10
        def shell(t,v):
            # An asymmetrical convex feather, with a rounded leading lip
            # and a twisted root set into the nacelle.
            r=5.13+19.7*t+1.23*v*sin(pi*t)
            wide=.21+.33*sin(pi*t)**.77+.18*t
            theta=a+.71*t*t+(v-.5)*wide
            z=1.26+4.52*(1.-t)**2+1.65*sin(pi*v)+2.48*(v-.5)*sin(pi*t)
            return radial(theta)*r+Z*z
        def nacre(j,k,p):
            if k>5:return TEAL
            return (AMBER,BUFF,CREAM,WHITE,WHITE,SAND)[k]
        band(g,shell,10,5,nacre,STONE,'twisted nacre vane',Z*.54)
        g.tube([shell(k/10,.23)+Z*.15 for k in range(11)],
               [.09+.36*sin(k*pi/10) for k in range(11)],TURQUOISE,METAL,5,'teal enamel')
        g.tube([shell(k/10,.86)+Z*.19 for k in range(11)],
               [.06+.18*sin(k*pi/10) for k in range(11)],AMBER,METAL,4,'gilt vein')
        g.rod(shell(.97,.33),radial(a+.68)*26.34-Z,1.04,HONEY,METAL,'blade trunnion',6)
        g.plate(radial(a+.67)*25.98+Z*.51,Z,.97,.57,TURQUOISE_LIT,CRYSTAL,7)
    for z,r,h,tint,mat in ((4.63,8.51,2.86,SEA,METAL),(6.94,7.37,2.28,SUN,METAL),
                           (8.47,6.,2.71,TEAL,METAL),(10.77,3.63,1.62,TURQUOISE_LIT,CRYSTAL)):
        g.plate((0,0,z),Z,r,h,tint,mat,14)
    # A conch whorl is cast into the nose, in front of the glowing glass.
    path=[radial(i*.274)*(.11*i+.31)+Z*(12.51-i*.032) for i in range(52)]
    g.tube(path,[.26+.008*i for i in range(52)],WHITE,STONE,5,'porcelain spiral')
    for i in range(10):
        g.plate(radial(i*tau/10)*6.69+Z*8.62,Z,.53,.47,AMBER,METAL,6)


def cabin_pavilion(g,side):
    # Open launch bays use the same pointed vault as the basilica. The rail on
    # the inner wall is deliberately interrupted to give access to the gangway.
    shade=TEAL if side<0 else FIRE
    for s in SIDES:
        for x in (-11.22,-3.74,3.74,11.22):
            g.tiers([(x,h,6.31*s,r,r) for h,r in
                     ((16.5,1.12),(17.81,1.21),(18.43,.71),(23.96,.66),(25.11,.91),(25.6,1.01))],
                    6,[BRONZE,AMBER,CREAM,WHITE,SAND,AMBER],detail='landing post')
            g.roll(x,24.54,6.31*s,1.13,.51,AMBER,'crown',METAL,6)
        with g.at(0,0,6.31*s,0 if s>0 else pi):
            for x in (-7.48,0,7.48):
                with g.at(x,0,0,0.,.49):
                    vault(g,15.24,50.81,60.14)
    for edge in SIDES:
        g.block(edge*11.16,20.51,0,.52,.39,12.62,BRASS,'railing',METAL)
        for k in (-2,-1,0,1,2):
            g.roll(edge*11.16,16.91,k*2.11,.29,3.6,CREAM,'rail post',STONE,5)
    # Gold piping traces the curve from each corner up to a pitched ridge.
    for s in SIDES:
        def shadecloth(t,v):
            x=(2*t-1)*13.44
            return V((x,29.61+1.42*(x/13.44)**4+6.86*(1.-v)**1.86,
                      s*v*8.76))
        band(g,shadecloth,11,6,shade,SILK,'flying marquee',Y*.43)
        g.tube([shadecloth(i/16,1.) for i in range(17)],.47,SUN,METAL,5,'roof edge')
        for i in range(7):
            g.tube([shadecloth(i/6,j/6) for j in range(7)],.21,CREAM,STONE,4,'cloth rib')
    g.tube([(j*2.24,36.49+1.42*(j/6)**4,0) for j in range(-6,7)],
           .63,AMBER,METAL,6,'ridgeline')
    g.block(0,29.48,0.,23.84,.61,14.19,CREAM,'launch cornice')
    for x in (-10.53,-5.27,0.,5.27,10.53):
        g.rod((x,30.,8.36),(x,26.54,8.36),.11,AMBER,STONE,'cord',4)
        g.tiers([(x,h,8.36,r,r) for h,r in ((24.21,.42),(25.47,1.04),(26.87,.57))],
                6,[BRASS,WHITE,AMBER],LIGHT,'guiding flame')
    for x in (-7.,7.):
        cargo(g,x,16.81,0,1.04)


def shellwork(g):
    # Ivory and gold arcs against the deep blue hull along the visible dock.
    for j in range(7):
        center=V((-75.24,13.11,-53.46+19.25*j))
        with g.at(center.x,center.y,center.z,-pi/2):
            for s in SIDES:
                g.tube([(s*.1,-1.18,0),(s*2.16,-2.91,-.11),(s*4.63,-3.71,-.17),
                        (s*7.31,-3.46,-.18),(s*9.51,-1.11,-.17)],
                       [.38,.28,.26,.19,.46],SUN,METAL,5,'golden chain')
                for i in range(3):
                    g.tube([(s*(.33+1.36*i),-.79,.07),(s*(2.13+i*1.73),-.43,.08),
                            (s*(4.53+i*1.76),.68,.11)],[.17,.54,.064],
                           WHITE,STONE,5,'feather relief')
            g.plate((0,-1.31,.26),Z,1.76,.37,BRONZE,METAL,9)
            g.plate((0,-1.31,.57),Z,1.32,.44,TURQUOISE_LIT,CRYSTAL,7)
            g.tiers([(0,h,0,r,r) for h,r in
                     ((-2.46,.31),(-3.21,.83),(-5.86,1.16),(-8.67,1.41))],
                    7,[SUN,BRONZE,FIRE,RUST],SILK,'tassel')
    # A garland and a broad compass crest mark the arrival hall.
    with g.at(-26.,0,12.14,-.82):
        g.plate((0,51.,1.2),Z,6.21,1.21,SEA,METAL,14)
        g.hoop((0,51.,2.21),6.49,.69,.71,SUN,20)
        insignia(g,0.,51.,3.11,3.04)
        for s in SIDES:
            for j in range(5):
                h=48.61+j*1.27
                g.tube([(s*5.61,h,1.21),(s*(8.7+.44*j),h+.34,1.21),
                        (s*(12.24+.86*j),h+1.36,-.73),(s*(13.76+j),h+3.26,-2.31)],
                       [.42,1.17,.82,.13],WHITE if j%2 else BUFF,STONE,6,'compass wing')
    # A pair of open lamps below the band make the descending berths legible.
    for s in SIDES:
        for z in (-45.5,-12.5,20.5,53.5):
            x=68.5*s
            g.roll(x,1.04,z,.29,9.36,BRONZE,'chain',METAL,5)
            g.tiers([(x,h,z,r,r) for h,r in ((-4.8,.47),(-2.7,2.04),(.05,1.71),(1.47,.51))],
                    7,[AMBER,SUN,WHITE,BUFF],LIGHT,'quay light')
            for h,r in ((-4.4,1.26),(.8,1.74)):
                g.roll(x,h,z,r,.81,BRASS,'socket',METAL,7)


def pennant(g,origin,k,direction):
    # Oblique openings reveal the wind through the split end of each silk pennant.
    begin=V(origin)
    axis=V(direction).normalized()
    forward=Y.cross(axis)
    for flap in SIDES:
        def cloth(t,v):
            h=(v-.5)*(1.27-.61*t)
            offset=Y*(h+.49*flap*(1.19+t*t)+.91*sin(7*t+flap*.31)-.73*t)
            return begin+k*(axis*(10.51*t)+offset+forward*(1.14*sin(t*12.67)+.42*v))
        band(g,cloth,10,2,FIRE if flap==1 else AMBER,SILK,'split streamer',forward*.077)


def span(g):
    # The arched gangway springs from the two pier wells and rises to the basilica.
    def point(t):
        return V((122.4*t-61.2,17.67+14.02*sin(pi*t)**1.34,34.12+4.76*sin(pi*t)))
    track=[point(i/34) for i in range(35)]
    g.piece([[p+V((0,y,z)) for y,z in ((-.68,-6.51),(-3.08,-5.29),(-3.08,5.29),
              (-.68,6.51),(.14,6.11),(.14,-6.11))] for p in track],
            lambda j,i,p:(CREAM,SEA,TEAL,BRONZE,BUFF,WHITE)[i],STONE,'flying bridge')
    for s in SIDES:
        for h,d,r,tint in ((-.69,6.51,.37,SUN),(4.13,5.71,.34,CREAM),(1.96,5.79,.23,AMBER)):
            g.tube([p+V((0,h,d*s)) for p in track],r,tint,METAL,5,'gangway rail')
        for i,p in enumerate(track):
            g.roll(p.x,p.y,p.z+5.73*s,.39 if i%4 else .65,
                   4.46,CREAM,'balustrade',STONE,5)
            if i%4==1:
                g.plate(p+V((0,4.69,5.71*s)),Y,.74,.72,AMBER,LIGHT,6)
        # Faired lower edge turns the deck into a wing-shaped arch.
        g.tube([p+V((0,-2.67-18.*(i/17.-1.)**4,4.84*s)) for i,p in enumerate(track)],
               [1.97-.94*sin(pi*i/34) for i in range(35)],AMBER,METAL,7,'arch rib')
        for n in (-1,1):
            for i in range(4):
                p=track[i*3 if n<0 else 34-i*3]
                g.rod(p+Z*s*4.83-Y*1.74,p+Z*s*4.83-Y*(2.71+18.*(i*3/17.-1.)**4),
                      .76,CREAM,STONE,'strut')
    for j in (2,6,12,17,22,28,32):
        p=track[j]+Z*6.53
        g.relief([(p.x-2.24,p.y-1.),(p.x+2.24,p.y-1.),(p.x+2.1,p.y-9.14),
                  (p.x,p.y-7.81),(p.x-2.1,p.y-9.47)],p.z,p.z+.23,
                 FIRE if j%2 else TEAL,'festival silk',SILK)
        insignia(g,p.x,p.y-4.01,p.z+.31,1.04)
    # A curved set of brass steps descends toward the outer arcade.
    for i in range(11):
        g.block(0,17.22+i*1.31,22.71+i*1.14,14.36,1.74,1.36,CREAM,'port stair')


def derrick(g):
    g.tiers([(0,h,0,r,r) for h,r in ((16.43,5.41),(19.,6.17),(21.37,4.04),
             (24.56,2.41),(49.47,2.11),(52.73,3.11),(57.66,2.11),(66.39,.77))],9,
            [TEAL,SEA,AMBER,BRONZE,AMBER,TEAL,BRASS,SUN],METAL,'loading arm')
    g.plate((0,66.38,0),Y,1.21,1.69,TURQUOISE_LIT,CRYSTAL,8)
    for s in SIDES:
        g.rod((1.68*s,51.,-13.),(1.68*s,55.,26.54),1.61,BRONZE,METAL,'yardarm',6)
        g.rod((1.87*s,29.,1.57),(1.87*s,54.2,17.51),1.21,BRASS,METAL,'support',6)
        g.tube([(1.96*s,52.,-12.),(1.93*s,63.67,0),(1.96*s,55.21,24.86)],
               .28,SUN,METAL,5,'rigging')
        g.rod((1.81*s,53.87,23.63),(2.61*s,36.02,23.63),.21,AMBER,STONE,'latched cord')
        g.plate((3.03*s,54.84,23.63),s*X,2.47,1.17,TEAL,METAL,9)
    cargo(g,0,31.31,23.63,1.54)
    pennant(g,(0,64.11,0),1.73,(.31,0,-1.))


def harbor():
    g=Port('Shellhaven • orichalcum locks and wind docks')
    with g.at(4.,0.,-23.):
        rotunda(g)
    for s in SIDES:
        with g.at(61.2*s,0,0):
            quay(g,s)
    with g.at(-43.84,47.11,56.84,-.838):
        g.tiers([(0,-36.5,0,7.42,7.42),(0,-31.38,0,11.83,11.83),
                 (0,-30.37,0,11.91,11.91)],12,[TEAL,SUN,CREAM],detail="clock plinth")
        pendulum(g)
    with g.at(-60.73,47.44,-18.34,-1.26):
        turbine(g)
    with g.at(60.84,41.18,56.77,-.32,.79):
        turbine(g)
    with g.at(61.2,0,-59.44):
        derrick(g)
    span(g)
    shellwork(g)
    with g.at(-60.8,3.18,16.61,-pi/2,.81):
        cabin_pavilion(g,-1)
    with g.at(61.21,0,-7.34,pi/2):
        cabin_pavilion(g,1)
    for x,z,h in ((-72.,-69.44,51.63),(-73.76,64.07,48.21),(73.91,72.86,59.57),
                  (73.3,-16.51,45.11)):
        g.roll(x,16.33,z,.77,h-16.33,BRASS,'mast',METAL,7)
        g.plate((x,h,z),Y,1.16,1.09,SUN,LIGHT,8)
        pennant(g,(x,h-2.41,z),1.45,(.54,0,-1))
    return g


# A shaped wave-piercing hull. The pairs are (length station, keel, rail, beam).
KEEL=[(-38.21,1.41,8.11,1.08),(-35.,-1.86,7.37,2.67),(-31.6,-3.68,6.31,3.27),
      (-24.,-4.47,5.36,3.79),(-13.,-5.54,4.91,4.03),(-1.41,-6.11,4.66,4.42),
      (11.,-6.03,4.64,4.37),(21.,-5.72,4.98,3.86),(29.,-4.39,6.13,3.41),
      (34.,-1.85,8.41,2.59),(39.,.93,10.32,1.84),(42.23,4.6,12.87,.76),
      (43.81,9.21,14.25,.19)]


def hull(g,s):
    section=[(-.08,0.),(-.67,.33),(-1.,.68),(-.92,.91),(-.77,1.),
             (.77,1.),(.92,.91),(1.,.68),(.67,.33),(.08,0.)]
    g.piece([[(w*x,lo+(hi-lo)*y,z) for x,y in section] for z,lo,hi,w in KEEL],
            lambda i,j,p: (SEA,TEAL,TURQUOISE,CREAM,AMBER,BUFF,CREAM,TEAL,INDIGO,SEA)[j],
            STONE,'knife keel')
    for side in SIDES:
        for pct,beam,r,c in ((.7,1.01,.25,SUN),(.89,.94,.37,CREAM),(1.,.77,.26,AMBER)):
            g.tube([(w*beam*side,lo+(hi-lo)*pct,z) for z,lo,hi,w in KEEL],
                   r,c,METAL,6,'rubbing strake')
    g.tube([(0,lo,z) for z,lo,hi,w in KEEL],.32,BRONZE,METAL,6,'bronze shoe')
    for z,lo,hi,w in KEEL[1:-2]:
        for side in SIDES:
            g.plate((side*w,lo+(hi-lo)*.68,z),X*side,.53,.41,AMBER,METAL,7)
    for x in (-1.91,1.91):
        g.rod((x,5.27,-22.),(x,7.09,-14.),.19,AMBER,METAL,'return rail')
        g.rod((x,7.09,-14.),(x,6.77,20.23),.19,SUN,METAL,'deck rail')
        for j in range(7):
            z=-14.+5.66*j
            g.roll(x,4.71,z,.16,2.41,CREAM,'stanchion',STONE,5)
    # Back-swept fins form the stern. A second pair turn up at the prow.
    for j in range(4):
        g.tube([(s*1.11,5.84,-29.),(s*2.16,6.06+j*.91,-34.52),
                (s*(3.76+.72*j),7.11+j*1.91,-38.78),
                (s*(4.18+.81*j),8.41+j*2.21,-42.22)],
               [.74,1.36,1.01,.08],WHITE if j%2 else BUFF,STONE,6,'stern plume')
        g.tube([(s*1.36,8.31,39.71),(s*2.29,8.79+j*.77,37.76),
                (s*3.11,8.48+1.14*j,33.44),(s*3.37,9.71+1.44*j,31.47)],
               [.59,.91,.71,.08],WHITE if j%2 else SUN,STONE,6,'keelwing')
    g.plate((0.,13.53,43.48),Z,.84,.98,SUN,LIGHT,9)
    g.plate((s*2.48,6.49,34.06),X*s,1.37,.96,BRASS,METAL,9)
    g.plate((s*3.12,6.49,34.06),X*s,.97,.74,TURQUOISE_LIT,CRYSTAL,8)


def gondola(g):
    # An oval, glazed navigation room hangs from three outriggers.
    g.tiers([(0,h,0,w,d) for h,w,d in
             ((-8.28,2.46,4.58),(-7.22,4.58,8.53),(-6.66,5.74,10.81),(-5.91,6.36,11.12),
              (-5.1,6.26,11.1),(-2.68,6.55,11.66),(1.18,6.51,11.48),(2.71,6.37,11.23),
              (3.48,7.18,12.31),(4.88,8.36,13.74),(5.44,7.98,13.14))],16,
            [BRONZE,AMBER,SEA,TEAL,BRASS,INDIGO,NIGHT,TEAL,SUN,CREAM,SAND],detail='pilot cabin')
    for i in range(14):
        a=i*tau/14
        with g.at(6.12*sin(a),-1.21,10.96*cos(a),atan2(sin(a)/6.12,cos(a)/10.96)):
            g.block(0,0,.19,2.77,5.94,.94,BRONZE,'porthole frame')
            g.block(0,.03,.71,2.08,4.92,.37,SUN if i%3 else PALE,
                    'pilot light',LIGHT if i%3 else CRYSTAL)
            g.block(0,.77,.94,2.17,.34,.37,SEA,'crossbar')
            g.block(0,.11,.97,.22,4.91,.41,AMBER,'glazing bar',METAL)
            g.plate((0,2.39,.99),Z,.39,.26,SUN,METAL,6)
    for height,w,d,tint in ((-5.61,6.55,11.29,SUN),(-6.83,5.68,10.61,BRONZE),(3.48,7.09,12.21,AMBER)):
        g.tube([(w*sin(i*tau/26),height,d*cos(i*tau/26)) for i in range(27)],
               .27,tint,METAL,5,'nacelle belt')
    for s in SIDES:
        for z in (-9.,0.,9.):
            g.tube([(0,-7.84,z*.56),(s*4.21,-6.6,z*.81),(s*6.43,-3.16,z*.99),
                    (s*7.64,4.61,z),(s*10.1,6.12,z)],
                   [.26,.46,.47,.37,.26],AMBER,METAL,6,'cabin braces')
    g.plate((0,-8.191,0),-Y,1.11,.74,TURQUOISE_LIT,CRYSTAL,8)
    g.hoop((0,0,11.94),2.86,.66,.51,BRASS,12)
    insignia(g,0,0,12.43,1.31)


def nacelle(g):
    # Six-bladed propeller in a gilded wind ring, at the rear of each outrigger.
    g.tube([(0,0,z) for z in (-7.31,-6.43,-3.67,3.46,6.32,8.41)],
           [1.41,2.61,3.13,3.38,2.16,.38],TEAL,METAL,12,'nacelle')
    for z,r in ((-5.11,3.11),(1.18,3.51),(4.61,3.11)):
        g.hoop((0,0,z),r,.61,.37,AMBER,16)
    g.hoop((0,0,-8.54),3.96,.41,.33,CREAM,20)
    g.rod((0,0,-10.41),(0,0,-6.61),1.08,AMBER,METAL,'rotor',8)
    for i in range(6):
        a=i*tau/6
        def blade(t,v):
            return radial(a+t*.61+v*(.17+.41*t))*(.89+t*2.67)+Z*(v*.47-8.86)
        band(g,blade,4,2,AMBER if i%2 else WHITE,STONE,'propeller',Z*.21)
    g.plate((0,0,-10.41),-Z,1.06,.69,TURQUOISE_LIT,CRYSTAL,8)
    g.plate((0,0,7.97),Z,.73,.86,SUN,LIGHT,8)


def packet_cloth(t,v,s):
    # The sheets fill toward the bow. Each feather lobe narrows into the
    # crowded masthead while retaining a strong orange broadside silhouette.
    inner=V((s*.82,12.54+39.52*t,5.26-18.32*t))
    outer=V((s*(18.22-8.61*t+4.23*sin(pi*t)),10.62+36.84*t,24.64-43.29*t))
    p=inner.lerp(outer,v)
    p.z+=6.52*sin(v*pi)*(.46+.54*sin(pi*t))
    p.x+=s*1.24*sin(v*pi)*sin(pi*t)
    p.y+=2.21*sin(pi*v)*(1.-t*.86)+.23*sin(v*9.3+t*13.8)
    return p


def spinnaker(g,s):
    for i in range(6):
        def panel(t,v):
            return packet_cloth((t+i)/6.,v,s)
        gcol=(AMBER,'fa872c',FIRE,'f24d28','ff7e31',AMBER)[i]
        band(g,panel,4,11,gcol,SILK,'spinnaker gore',Z*.101)
        g.tube([panel(.02,j/12.)+Z*.11 for j in range(13)],.104,BUFF,SILK,4,'gold seam')
    for j in range(2):
        g.tube([packet_cloth(i/19.,j,s) for i in range(20)],.29,
               CEDAR if j==0 else SUN,METAL,6,'bowsprit')
    for j in (0.,1.):
        g.tube([packet_cloth(j,i/14,s) for i in range(15)],.29,WHITE,METAL,5,'yard')
    for i in range(6):
        # Cream and turquoise overlapping feather pennons, seen from fore and aft.
        def feather(t,v):
            u=.18+i*.117+(v-.5)*(.081*(1.-t*t)+.012)
            return packet_cloth(u+.128*t,.16+.67*t-.21*t*i/6,s)+Z*.24
        band(g,feather,7,2,CREAM if i%3 else TEAL,SILK,'wing emblem',Z*.47)
    g.tube([packet_cloth(.13+j*.042,.145+.051*sin(j*.27),s)+Z*.19 for j in range(17)],
           .21,WHITE,SILK,5,'wing shaft')
    g.rod(packet_cloth(0.,1.,s),(s*10.44,7.1,31.11),.13,BRASS,METAL,'jib stay')
    g.rod(packet_cloth(1.,1.,s),(s*10.44,6.,-32.11),.17,BRASS,METAL,'aft stay')


def skycat():
    g=Port('Solar packet • twin winged hulls')
    for s in SIDES:
        with g.at(10.43*s,0.,0.):
            hull(g,s)
        with g.at(16.78*s,5.31,-20.86):
            nacelle(g)
        for z in (-25.71,-16.47):
            g.rod((s*8.16,3.21,z),(s*16.71,6.21,z),.81,AMBER,METAL,'outrigger')
            g.rod((s*10.21,-2.43,z),(s*16.56,5.09,z),.64,CREAM,STONE,'stabilizer')
        spinnaker(g,s)
    gondola(g)
    helm(g)
    for z in (-18.41,-9.,0.,9.,18.41):
        g.tube([(-12.,5.51,z),(-5.11,6.01,z),(0,6.19,z),(5.11,6.01,z),(12.,5.51,z)],
               [.61,.83,.94,.83,.61],TEAL,STONE,7,'hull bridge')
    for i in range(18):
        g.block(0,6.96,(i-8.5)*2.01,17.64,.58,1.97,SAND if i%3 else HONEY,'decking')
    g.rod((0,2.73,9.61),(0,54.41,-14.13),.79,CEDAR,STONE,'mast',11)
    for h in (9.13,13.06,42.3,52.17):
        g.roll(0,h,9.61-(h-2.21)*.46,1.08,.89,BRASS,'band',METAL,7)
    g.plate((0,54.61,-14.13),Y,1.19,1.25,SUN,LIGHT,8)
    pennant(g,(0,52.96,-13.51),1.31,(.19,0,-1.))
    for s in SIDES:
        g.tube([(s*10.47,6.47,-31.84),(s*4.31,22.61,-21.64),(0,52.86,-13.91)],
               .146,AMBER,METAL,5,'backstay')
        g.rod((0,52.21,-13.48),(s*10.43,12.64,42.44),.17,SUN,METAL,'forestay')
        g.rod((s*8.24,6.87,-16.48),(s*8.24,11.81,-16.48),.33,BRASS,METAL,'flag staff')
        g.plate((s*8.24,11.96,-16.48),Y,.94,.81,FIRE if s<0 else PALE,
                LIGHT if s<0 else CRYSTAL,7)
    return g


def helm(g):
    # An open pilot station aft of the main luff. A sloping amber windscreen
    # meets a brass wheel and a low, pleated turquoise half-canopy.
    g.block(0,7.61,-10.31,12.,.9,11.24,TEAL,'pilot deck')
    for side in SIDES:
        for z in (-15.,-7.):
            g.roll(side*5.,7.91,z,.29,6.77,CREAM,'deck pillar',STONE,6)
            g.roll(side*5.,13.93,z,.61,.67,BRASS,'deck cap',METAL,6)
        for y in (8.29,10.61):
            g.rod((side*5.,y,-15.12),(side*5.,y,-6.81),.23,AMBER,METAL,'rail')
        for z in range(-14,-7):
            g.roll(side*5.,8.31,z,.14,2.19,CREAM,'deck rail',STONE,4)
        g.rod((0,15.63,-11.03),(side*5.,14.17,-7.1),.23,AMBER,METAL,'frame')
    g.tiers([(0,y,-10.88,w,d) for y,w,d in
             ((14.09,7.65,7.33),(14.56,7.86,7.63),(15.73,6.16,5.91),(16.91,1.69,2.04))],
            12,[BRASS,AMBER,TEAL,TURQUOISE],detail='canopy',phase=pi/12)
    for i in range(10):
        a=tau*i/10
        g.tube([(0,16.83,-10.88),(6.31*sin(a),15.73,-10.88+6.04*cos(a)),
                (7.83*sin(a),14.66,-10.88+7.46*cos(a))],.21,SUN,METAL,5,'pleat')
    g.block(0,8.71,-6.13,9.84,1.41,1.14,BRONZE,'wind break')
    g.piece([[(-4.94,h,z),(4.94,h,z),(4.94,h,z-.16),(-4.94,h,z-.16)]
             for h,z in ((9.44,-5.58),(11.27,-6.14))],PALE,CRYSTAL,'spray shield')
    for x in (-4.89,0.,4.89):
        g.rod((x,9.34,-5.44),(x,11.43,-6.16),.22,CREAM,METAL,'shield stay')
    g.hoop((0,10.17,-10.71),2.01,.38,.23,AMBER,16)
    for i in range(8):
        spoke=radial(tau*i/8)
        center=V((0,10.17,-10.71))
        g.rod(center,center+spoke*2.34,.12,BRONZE,METAL,'spoke',4)
        g.plate(center+spoke*2.41,Z,.24,.19,SUN,METAL,5)
    g.roll(0,8.09,-10.88,.41,2.13,BRASS,'steering post',METAL,6)
    g.plate((0,10.17,-10.44),Z,.43,.48,TURQUOISE_LIT,CRYSTAL,6)
    for side in SIDES:
        cargo(g,side*4.22,7.37,13.17,.69)
        cargo(g,side*5.51,7.37,9.54,.79)
        cargo(g,side*4.71,7.37,.15,.83)
        # Painted swallowtails trail the rails aft.
        pennant(g,(side*8.24,11.31,-16.48),.69,(side*.44,0.,-1.))
        for j in range(5):
            y=.61+j*.49
            origin=V((14.92*side,y,4.87+j*1.77))
            g.tube([origin,origin+V((.12*side,.14,-2.46)),origin+V((0.,.47,-6.51)),
                    origin+V((-.21*side,1.06,-9.1))],[.23,.49,.37,.073],CREAM if j%2 else SUN,
                   STONE,6,'hull feather')


def export(key,make):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    g=make()
    obj=g.finish([material('Warm marble and lacquered cedar',.74),
                  material('Hammered orichalcum',.37,.34),
                  material('Aurora lens',.25,.08,(.012,.24,.32)),
                  material('Saffron silk',.66),
                  material('Amber pilot light',.32,.04,(.47,.19,.026))],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    path=ART/(key+'.glb')
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(key+'.blend')))=={'FINISHED'}
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts),
           'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    print(key,stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    return stats


def main():
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    report=[export('harbor',harbor),export('skycat',skycat)]
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS Shellhaven and solar packet',sum(r['triangles'] for r in report),flush=True)


if __name__=='__main__':
    main()
