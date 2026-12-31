"""Sunline viaduct, the orbital railway at Sundial Station.

Run python -B tools/world_tour_blender.py clockwork_rail from the project.
Godot world metres. The untransformed mesh's railheads are at Y=122.50,
2.45 m either side of the heading. Positive cross-track is out of the loop.
"""
from math import atan2, cos, pi, sin
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, material, tone
from meadow_bakery import Mason, SIDES
from clockwork_express import (PAINT, METAL, LIGHT, INK, IRON, STEEL, SILVER,
                               OXIDE, COPPER, BRASS, GILT, SUN, TAR, WINE,
                               NIGHT, TEAL, CREAM, BRICK, ROSE, STONE, star)
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/clockwork/rail.glb'
QA = ROOT / 'artifacts/expedition/art/rail'
STRAIGHT, R = 262.,90.
BEND = pi*R
HALF = STRAIGHT+BEND
LENGTH = HALF*2
LANDINGS = (0.,STRAIGHT,HALF,HALF+STRAIGHT,LENGTH)
PAVING = 'd68b67'
ASHLAR = ['c47e56','d48e62','eaa576','efa675','dd9462','ce8154']
LIMESTONE = 'ffce8f'


def frame(s):
    """Centre and plan tangent for the two mirrored halves."""
    s %= LENGTH
    mirror = s >= HALF
    if mirror:
        s -= HALF
    if s <= STRAIGHT:
        x,z,dx,dz = -98-s,-637.,-1.,0.
    else:
        t = (s-STRAIGHT)/R
        x,z,dx,dz = -360-R*sin(t),-547-R*cos(t),-cos(t),sin(t)
    if mirror:
        return -458-x,-1094-z,-dx,-dz
    return x,z,dx,dz


def at(s, cross, y):
    x,z,dx,dz = frame(s)
    return V((x-cross*dz,y,z+cross*dx))


def local(g,s):
    x,z,dx,dz = frame(s)
    return g.at(x,0,z,atan2(-dz,dx))


def sweep(g, stations, profile, name, mat=PAINT):
    g.piece([[at(s,d,y) for d,y,_ in profile] for s in stations],
            lambda j,i,p: profile[i][2], mat, name)


def axis(n):
    # Only the bends require dense sampling. A matching end section closes
    # each extrusion without relying on export-time welding across seams.
    samples = [0.]
    for i,(a,b) in enumerate(zip(LANDINGS,LANDINGS[1:])):
        count = n if i%2 else 1
        samples.extend(a+(b-a)*(k+1)/count for k in range(count))
    return samples


def permanent_way(g):
    # The copper soffit and cantilevered cornice climb toward the outside
    # edge. The ballast and rail heads stay level for the train's wheelsets.
    path = axis(35)
    sweep(g,path,[(-6.23,114.4,BRICK),(6.23,114.4,BRICK),(7.82,116.81,ROSE),
                  (8.45,117.31,STONE),(8.71,120.96,OXIDE),(8.71,122.26,PAVING),
                  (5.02,121.71,PAVING),(4.71,121.49,IRON),(-4.71,121.49,IRON),
                  (-5.01,121.68,PAVING),(-8.43,121.83,PAVING),(-8.43,119.48,OXIDE),
                  (-7.97,116.51,ROSE)],'cambered stone deck')
    for side in SIDES:
        lip = 8.84 if side>0 else 8.54
        sweep(g,path,[(d*side,y,c) for d,y,c in
                [(7.81,117.71,COPPER),(lip,117.96,BRASS),(lip,118.76,GILT),
                 (7.81,119.02,BRASS)]],'gilded string course',METAL)
        sweep(g,path,[(d*side,y,c) for d,y,c in
                [(7.99,120.73,BRICK),(lip,120.95,STONE),(lip,121.55,LIMESTONE),
                 (7.99,121.74,STONE)]],'drip moulding')
        d = 2.45*side
        sweep(g,axis(65),[(d+w,y,c) for w,y,c in
                [(-.29,121.86,IRON),(.29,121.86,IRON),(.15,122.18,STEEL),
                 (.25,122.5,SILVER),(-.25,122.5,SILVER),(-.15,122.18,STEEL)]],
              'running rail',METAL)
    for j in range(350):
        with local(g,(j+.5)*LENGTH/350):
            g.block(0,121.7,0,.97,.47,7.93,TAR if j%3 else '693337','oak sleeper')
    # The station's deck runs from s=60.65 to 193.35. Its edge is 8.105 m
    # inward. Bridge the seam with a pair of continuous stone steps.
    g.block(-225,122.,-630.03,132.26,1.16,2.33,STONE,'platform step')
    g.block(-225,122.52,-629.3,132.06,1.29,1.68,LIMESTONE,'platform nosing')
    g.block(-225,123.16,-629.81,131.91,.11,.36,GILT,'boarding stripe',METAL)


def arch(g,a,b,index):
    """A swept intrados, a cast shadow lip, and individually wedged stones."""
    centre = (a+b)*.5
    span = (b-a)*.5-4.68
    spring = 78.21 if index%5 in (1,2,3) else 74.46
    rise = 110.37-spring
    divisions = 12
    def curve(t,level,side):
        return at(centre-(span+level)*cos(t),side,spring+(rise+level)*sin(t))
    trunk,lip = [],[]
    for i in range(divisions+1):
        t = i*pi/divisions
        s = centre-span*cos(t)
        trunk.append([curve(t,0,-6.16),curve(t,0,6.16),at(s,6.16,115.01),at(s,-6.16,115.01)])
        lip.append([curve(t,d,z) for d,z in [(-.34,-6.51),(-.34,6.51),(.83,6.51),(.83,-6.51)]])
    g.piece(trunk,lambda j,i,p: [OXIDE,OXIDE,ROSE,BRICK][i],PAINT,'arch web')
    g.piece(lip,lambda j,i,p: [OXIDE,OXIDE,BRASS,BRASS][i],METAL,'cast intrados')
    for side in SIDES:
        for i in range(divisions):
            paint = ASHLAR[(i*3+index+i//2)%len(ASHLAR)]
            g.piece([[curve(t,d,z*side) for d,z in [(.59,5.88),(.59,6.87),(3.72,6.64),(3.72,5.88)]]
                     for t in ((i+.029)*pi/divisions,(i+.971)*pi/divisions)],
                    lambda j,k,p: tone(paint,[.64,1.14,1.0,.72][k]),PAINT,'voussoir')
        with local(g,centre):
            with g.at(0,0,6.41*side,pi if side<0 else 0):
                g.relief([(-3.31,115.93),(-2.16,109.03),(0,106.82),(2.16,109.03),
                          (3.31,115.93)],-.72,1.06,LIMESTONE,'keystone')
                g.relief([(-1.98,114.51),(0,108.88),(1.98,114.51)],.93,1.34,TEAL,'enamel inlay')
                g.relief([(-.93,114.34),(0,111.46),(.93,114.34)],1.31,1.55,SUN,'keystone light',LIGHT)


def pier(g,index):
    # Octagonal buttresses carry the arches into the amber cloud layer.
    # The concave shoulders meet the two neighbouring spring lines.
    tiers = [(8.,8.41,10.41,INK),(16.74,8.42,10.4,BRICK),(19.31,7.68,9.28,STONE),
             (20.3,7.65,9.21,LIMESTONE),(23.12,6.49,8.8,OXIDE),
             (61.95,5.01,7.86,ROSE),(68.51,5.08,7.91,STONE),
             (72.94,6.41,8.91,LIMESTONE),(75.16,6.51,8.99,PAVING),
             (76.2,5.02,7.23,BRICK),(85.44,5.01,7.26,BRICK),
             (101.38,8.71,7.32,ROSE),(115.2,13.41,7.36,STONE)]
    def cut(w,z,y):
        return [(x,y,d) for x,d in [(-w+1.6,-z),(w-1.6,-z),(w,-z+1.6),(w,z-1.6),
                                     (w-1.6,z),(-w+1.6,z),(-w,z-1.6),(-w,-z+1.6)]]
    g.piece([cut(w,z,y) for y,w,z,_ in tiers],
            lambda j,i,p: tone(tiers[j][3],1. if i%4 in (0,1) else .76),PAINT,'cutwater')
    for side in SIDES:
        with g.at(0,0,0,pi if side<0 else 0):
            # Pier reliefs: a drop of amber set between a pair of copper leaves.
            g.relief([(-3.27,113.28),(-2.24,90.51),(0,78.73),(2.24,90.51),
                      (3.27,113.28)],6.21,7.88,OXIDE,'bronze reveal',METAL)
            g.relief([(-2.87,113.06),(0,83.72),(2.87,113.06)],7.62,8.16,
                     TEAL if index%5 else WINE,'clock pennon')
            g.relief([(-1.38,108.97),(0,91.27),(1.38,108.97),(0,112.12)],
                     8.06,8.48,'ffb739','amber drop',LIGHT)
            g.relief([(-2.97,68.11),(0,27.15),(2.97,68.11)],7.15,8.52,BRICK,'lower inlay')
            g.relief([(-1.23,68.39),(0,42.27),(1.23,68.39)],8.31,8.69,STONE,'buttress spine')
            if side>0:
                for s in SIDES:
                    g.relief([(0,90.63),(s*3.39,104.36),(s*4.84,108.91),
                              (s*7.62,111.83),(s*9.27,111.65),(s*7.09,109.8),
                              (s*6.27,107.48),(s*5.94,104.61),(s*4.71,101.33)],7.08,7.71,
                             GILT,'brass wing',METAL)
                    g.relief([(s*5.86,104.27),(s*7.68,107.16),(s*9.43,108.73),
                              (s*10.17,108.66),(s*8.64,106.49),(s*7.19,104.65)],
                             6.89,7.52,BRASS,'wing tip',METAL)
                g.block(0,73.47,8.39,7.09,.91,1.72,BRASS,'pier collar',METAL)
                if index%5==0 or index in (2,3,12,13):
                    # The station and curve transitions wear the Sunline crest.
                    g.tube([(0,107.09,7.11),(0,107.09,8.67)],4.33,BRASS,METAL,16,'crest rim')
                    g.tube([(0,107.09,8.58),(0,107.09,8.94)],3.68,TEAL,PAINT,16,'station badge')
                    star(g,0,107.09,9.,3.45,SUN,8)
                    g.tube([(0,107.09,9.),(0,107.09,9.41)],.92,'ffb454',LIGHT,8,'sunburst')
                if index%2==0:
                    for s in SIDES:
                        g.relief([(0,59.21),(1.27*s,64.29),(3.72*s,67.05),
                                  (2.19*s,63.28)],8.41,8.81,GILT,'foot flourish',METAL)
    g.block(0,113.76,0,21.02,2.24,15.29,STONE,'abacus')


def lamp(g):
    g.tiers([(0,h,0,r,r) for h,r in [(121.53,1.12),(122.94,.99),(123.53,.58),
             (125.81,.38),(126.24,1.07)]],6,[TEAL,BRASS,GILT,NIGHT,COPPER],METAL,'lamp pedestal')
    g.tiers([(0,h,0,r,r) for h,r in [(126.12,.83),(128.28,1.18),(129.18,.76)]],
            6,[BRASS,'ffac47',CREAM],LIGHT,'lamp')
    g.tiers([(0,h,0,r,r) for h,r in [(128.64,1.42),(129.01,1.46),(130.21,.19)]],
            6,[GILT,TEAL,NIGHT],METAL,'lamp hood')


def parapet(g,a,b,bend):
    count = 7 if bend else 1
    stations = [a+(b-a)*j/count for j in range(count+1)]
    sweep(g,stations,[(7.36,122.,TEAL),(8.48,122.,TEAL),(8.48,123.16,BRASS),
                      (7.36,123.16,GILT)],'outer parapet',METAL)
    for j in range(1,4):
        with local(g,a+(b-a)*j/4):
            g.block(0,122.78,7.93,1.82,1.86,1.51,TEAL,'coping block')
            g.block(0,123.79,7.93,2.01,.41,1.73,BRASS,'coping cap',METAL)
    with local(g,a):
        with g.at(0,0,7.95):
            if 60.<a<194.:
                # Keep the view across the train clear at the station.
                g.roll(0,121.89,0,1.03,1.71,TEAL,'boarding bollard',METAL)
                g.roll(0,123.61,0,.83,.47,GILT,'low guide light',LIGHT)
            else:
                lamp(g)


def railway():
    g = Mason('Sunline viaduct')
    permanent_way(g)
    for portion,(from_s,to_s) in enumerate(zip(LANDINGS,LANDINGS[1:])):
        step = (to_s-from_s)/5
        for j in range(5):
            i = portion*5+j
            a,b = from_s+step*j,from_s+step*(j+1)
            arch(g,a,b,i)
            with local(g,a):
                pier(g,i)
            parapet(g,a,b,portion%2==1)
    return g


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    OUT.parent.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    mats = [material('Rose limestone',.67),material('Sunline brass',.37,.32),
            material('Amber signal',.33,0,(.41,.11,.022))]
    g = railway()
    obj = g.finish(mats,release_geometry=True)
    bpy.context.view_layer.update()
    painted_glb(obj,OUT)
    vertices = [(x,z,-y) for x,y,z in obj.bound_box]
    stats = {'bytes':OUT.stat().st_size,'triangles':len(obj.data.loop_triangles),
             'min':list(map(min,zip(*vertices))),'max':list(map(max,zip(*vertices))),
             'draws':len(mats),'length':LENGTH,'parts':dict(g.parts)}
    print(json.dumps(stats),flush=True)
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'rail.blend')) == {'FINISHED'}
    assert stats['triangles']<40000


if __name__ == '__main__':
    main()
