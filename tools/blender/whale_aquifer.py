"""Spillway and gnomon for the island below the great gates. Game metres."""
from math import pi, sin, cos, tau, hypot
import sys
from pathlib import Path
import json

import bpy
from mathutils import Vector as V
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, Y, Z, material, inspect, tone
from tour_paint import painted_glb


QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_aquifer'
OUT = ROOT/'godot/art/whale/aquifer.glb'
SUN, HONEY, BRONZE = 'ffc040', 'ffe389', '874430'
BLUE, FOAM, LAKE = '123755', '75f8f3', '047e96'
CREAM, CORAL, IVORY = 'dbad73', 'e15834', 'ffebd1'


def stone(g,x,y,z,w,h,d,c,m=0):
    rings = []
    for yy,k in [(y-h,.943),(y-.2*h,1.),(y,.97)]:
        rings.append([(x+u*w*k,yy,z+v*d*k) for u,v in
                      [(1.,.86),(.92,1.),(-.92,1.),(-1.,.86),(-1.,-.86),
                       (-.92,-1.),(.92,-1.),(1.,-.86)]])
    g.piece(rings,c,m,'scalloped stonework')


def inlet(g):
    # Deep siphon troughs split from the elliptical reflecting pond
    # and fall over a pair of projecting brass lips on the north wall.
    for sign in [-1,1]:
        x=sign*29.
        for i in range(10):
            z=1.+i*6.95
            stone(g,x,-.04,z,10.4,5.8+i*.19,3.89,CREAM)
            stone(g,x,1.03,z,9.52,1.9,3.59,BLUE if i%3 else LAKE,2)
            for q in [-1.,1.]:
                stone(g,x+q*9.91,2.62,z,1.19,4.6,3.41,IVORY)
                stone(g,x+q*9.91,2.78,z,.32,.39,3.44,SUN,1)
        for j in range(27):
            u=1.5+2.42*j
            path=[(x+t*.72,1.089,u+.475*cos(.73*t-j*3.)+.33*cos(.84*j+.5*t))
                  for t in range(-12,13)]
            g.tube(path,[.061+.06*(.5+.5*cos(k*.78+u)) for k in range(len(path))],
                   FOAM,2,4,'wake')
        stone(g,x,-2.43,64.,11.8,4.16,4.,BRONZE,1)
        stone(g,x,-1.18,64.,11.96,2.5,4.1,HONEY,1)
        stone(g,x,.91,64.,9.83,3.29,4.86,FOAM,2)
        for q in [-1,1]:
            u=x+q*10.47
            g.tiers([(u,-37.42,57.36,.12,.21),(u,-26.,59.,2.39,3.37),
                     (u,-16.,59.,2.31,3.48),(u,-9.,59.,3.48,5.62),
                     (u,-6.21,58.5,3.55,5.84),(u,-3.,58.5,3.71,5.16),
                     (u,1.17,58.5,2.02,3.21)],10,
                    [LAKE,CREAM,IVORY,SUN,HONEY,IVORY,BLUE],0,'droplet piers')
            g.tube([(u,-6.,63.),(u,-11.,65.),(u,-22.,63.),(u,-33.,60.)],
                   [1.,1.02,.659,.163],SUN,1,8,'gilt bead')
        for k in range(9):
            t=k/8.
            u=x+9.*sign*cos(pi*t)
            z=58.-1.25*cos(pi*t)
            fall=-15.-8.*sin(pi*t)
            g.tube([(u,-3.,z),(u,-8.,z+1.5),(u,fall,z+.48)],
                    [.59,.62,.061],IVORY if k%2 else LAKE,0,6,'organ')
        # Open gardens on both sides leave the actual arch aperture clear.
        for q in range(7):
            a=-.66+q*.21
            u,z=sign*(38.+14.*cos(a)),35.*sin(a)
            stone(g,u,1.6,z,4.5,3.,3.7,CORAL)
            g.tiers([(u,1.49,z,2.42,2.43),(u,1.97,z,2.72,2.7),
                     (u,2.24,z,2.19,2.26),(u,3.43,z,1.29,1.27),
                     (u,4.58,z,.11,.15)],9,[BLUE,SUN,'388f42','79ca33','f9d24c'],0,'votive trees')


def dial(g):
    g.tiers([(0,-3.3,-3.,36.,32.),(0,.29,-3.,37.,34.),
             (0,.85,-3.,36.9,33.9),(0,1.23,-3.,36.,32.),
             (0,1.37,-3.,34.2,30.8)],84,[BLUE,CREAM,SUN,IVORY,LAKE],0,'bowl')
    for r,c,mat in [(34.,SUN,1),(33.5,IVORY,0),(31.6,HONEY,1),
                     (23.,BLUE,0),(17.,FOAM,2),(14.,HONEY,1)]:
        rim=[(r*cos(a),1.42,-3.+.91*r*sin(a)) for a in (tau*i/84 for i in range(85))]
        g.tube(rim,[.25]*len(rim),c,mat,6,'armillary')
    for i in range(32):
        a=i*tau/32
        p=V((cos(a),0,sin(a)*.91))
        side=V((-sin(a),0,cos(a)*.91))
        def at(d,w,h):
            return p*d+side*w+V((0,h,-3))
        for s in [1,-1]:
            g.piece([[at(d,w*s,h) for d,w in ((4.,0.),(15.,2.1),(28.8 if i%4==0 else 21.,0.))]
                     for h in (1.27,1.64)],HONEY if s==1 else CREAM,1,'sun points')
        g.disk(at(29.8,0.,1.58),Y,1.04 if i%4 else 1.42,1.21,.37,
               CORAL if i%4 else HONEY,1,'tessera')
        if i%4==0:
            g.disk(at(29.8,0.,1.94),Y,.81,.82,.32,FOAM,2,'tessera centres')
    g.disk((0,1.85,-3.),Y,8.1,8.1,.48,BLUE,0,'iris',32)
    g.disk((0,2.12,-3.),Y,5.3,5.3,.57,HONEY,1,'iris inlay',32)
    g.disk((0,2.44,-3.),Y,3.8,3.8,1.57,FOAM,2,'crystal',20)
    for j in range(7):
        stone(g,0.,1.31-j*.22,-33.-2.15*j,18.+j*.64,1.12,1.3,IVORY if j%2 else CREAM)


def gnomon(g):
    # The hour dial on the outward face sits below the flight plane.
    stone(g,0.,.56,43.7,18.4,8.8,15.71,IVORY)
    for j in range(14):
        x=(j-6.5)*2.48
        stone(g,x,1.04,46.21,1.21,3.3,13.194,CREAM if j%2 else IVORY)
    for r,d,c,m in [(19.3,55.,BRONZE,0),(18.4,58.,IVORY,0),(15.6,59.,SUN,1),
                    (14.8,60.1,BLUE,0),(7.8,61.,LAKE,0),(6.4,62.4,FOAM,2)]:
        g.disk((0.,-16.,d),Z,r,r,2.09,c,m,'face',44)
    for i in range(24):
        a=i*tau/24
        def point(r,h):
            return (r*cos(a),-16.+r*sin(a),h)
        g.tube([point(6.,62.7),point(8.49,63.2),point(14.1,62.4)],
               [.13,.97,.15],HONEY if i%2==0 else BRONZE,1,6,'minute')
        g.disk(point(16.6,59.6),Z,.79,.78,1.0,SUN,1,'pin')
    g.tube([(0,-14.,54.),(0,-29.,56.),(0,-38.,55.),(0,-51.,47.),(0,-58.,42.)],
           [9.,6.4,4.5,2.3,.1],LAKE,0,12,'keel')
    g.tube([(0,-31.,61.),(0,-43.,58.),(0,-55.,49.)],[2.,1.41,.12],SUN,1,9,'figurehead')


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    QA.mkdir(parents=True,exist_ok=True)
    g=Carving('The dawn water clock')
    inlet(g)
    dial(g)
    gnomon(g)
    obj=g.finish([material('Ivory',.63),material('Electrum',.296,.46),
                  material('Running water',.31,.063,(.025,.128,.149))],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    painted_glb(obj,OUT)
    info=inspect(OUT,dict(g.parts))
    assert info['triangles']<61000 and max(v.co.z for v in obj.data.vertices)<5.01
    (QA/'glb-audit.json').write_text(json.dumps(info,indent=2),encoding='utf-8')
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Dawn water clock.blend'))=={'FINISHED'}
    print('PASS water clock',info['triangles'])


if __name__=='__main__':
    build()
