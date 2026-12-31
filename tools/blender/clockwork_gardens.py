"""Garden balustrades, climbing roses, and distant ridge houses above the clock district."""
from math import pi, cos, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import ROOT, Carving, material, tone
from tour_paint import painted_glb

ART=ROOT/'godot/art/clockwork'
IRON, BRASS, LAMP=0,1,2


def beam(g,x,y,z,w,h,d,ink,mat=IRON):
    g.tiers([(x,y,z,w*.707107,d*.707107),(x,y+h,z,w*.707107,d*.707107)],
            4,ink,mat,phase=pi/4)


def shrub(g,x,y,z,r,h,a,palette):
    g.tiers([(x,y,z,.41*r,.32*r),(x-.21*r,y+h*.27,z,1.08*r,.93*r),
             (x+.13*r,y+h*.71,z+.12*r,.84*r,.83*r),(x+.38*r,y+h,z,r*.24,r*.19)],
            6,palette,0,'Crown',phase=a,rough=.31)


def poplar(g,x,y,z,h,a):
    g.tiers([(x,y-.15,z,h*.058,h*.053),(x-.013*h,y+h*.41,z,.023*h,.023*h)],
            6,['754b3d','321c31'],0,'Trunk',phase=a)
    for i in range(5):
        b=i*2.4+a
        r=h*(.118+.069*sin(3.61*b)**2)
        w=.135*h
        if i:
            g.tube([(x,y+.35*h,z),(x+w*cos(b),y+h*(.39+.05*i),z+w*sin(b))],.019*h,
                   '523144',0,5,'Branch')
        else:w=0.
        shrub(g,x+w*cos(b),y+(.35-.103*cos(b))*h,z+w*sin(b),r,(.65 if i==0 else .31)*h,b,
              ['253135','365632','7f9b29','d6c63f'] if i%3 else ['122d38','224331','438044','95ae42'])


def garden():
    g=Carving('Vintners parapet')
    # The recessed planter sits above an old buttressed span. Gilt coping
    # and the parapet are built to the same module as the rose beds.
    beam(g,0,-2.41,-2.38,29.4,2.58,7.35,['63323e','e1ad7c'])
    beam(g,0,-.38,-1.26,30.,.72,6.3,['ab5955','ffdaa4'])
    beam(g,0,.34,-.45,29.95,.23,3.7,'865351')
    for x in (-14.2,-7.1,0.,7.1,14.2):
        g.tiers([(x,-5.24,-.21,.43,.74),(x,-1.2,1.1,1.,.89),(x,.78,1.23,.68,.78),
                 (x,1.14,1.23,.48,.54),(x,2.77,1.23,.43,.52),(x,3.17,1.23,.8,.79)],
                6,['512b3d','c48460','f3cca2','a45547','df935e','ba794a'],0,'Baluster')
        g.tiers([(x,3.11,1.23,.74,.69),(x,3.35,1.23,.71,.67),(x,3.87,1.23,.22,.24)],
                6,['b34726','ffda6e','d46b16'],BRASS,'Urn')
    for i in range(16):
        x=(i-7.5)*1.775
        beam(g,x,.53,1.24,.147,2.08,.14,'292231')
        g.tiers([(x,1.11,1.25,.078,.17),(x,1.74,1.25,.54,.2),(x,2.32,1.25,.066,.17)],
                4,['b26923','ffe594','c16d21'],BRASS,'Iron leaf')
    beam(g,0,2.54,1.24,28.61,.24,.21,'53344a')
    beam(g,0,2.77,1.24,28.61,.12,.26,'ffc963',BRASS)
    for i in range(13):
        x=12*cos(i*tau/13)+sin(i*3.55)
        z=1.95-.54*cos(i)
        r=1.1+.81*sin(i*3.37)**2
        shrub(g,x,-r*.69,z,r,1.72*r,i,['1b2a31','2c533a','79972f','bdc843'])
        if i%3:
            shrub(g,x+.34,-r*(1.4+.79*sin(i)),z,r*.57,r*1.61,2*i,['243542','374f2f','6f923a','658024'])
        for k in range(3):
            a=i*1.476+k*3.11
            px,pz=x+r*cos(a)*.59,z+r*sin(a)*.7
            blossom=['ff452a','ffb61d','f81232','ff686c'][(i+k)%4]
            g.tiers([(px,r*.52,pz,.15,.12),(px,r*.71,pz,.36,.35),(px,r*.88,pz,.16,.15)],
                    5,['8e1c28',blossom,'fff193'],0,'Rose',phase=a)
    for x in (-10.65,10.65):
        g.tiers([(x,.5,-.7,.61,.61),(x,1.34,-.7,.44,.44),(x,1.57,-.7,.19,.19),
                 (x,6.5,-.7,.126,.126),(x,6.84,-.7,.73,.73)],
                6,['653a29','ffcb5e','473037','332234','d78d31'],BRASS,'Lamppost')
        g.tiers([(x,6.8,-.7,.54,.54),(x,8.42,-.7,.86,.86)],6,'ffbc50',LAMP,'Lantern')
        g.tiers([(x,8.4,-.7,1.,1.),(x,8.72,-.7,.62,.62),(x,9.53,-.7,.1,.1)],
                6,['452137','c58742','ffdc61'],BRASS,'Lamp crown')
    return g


def grove():
    g=Carving('Lemon poplar')
    for x,z,h,a in [(0,0,17.,.3),(-5.,1.9,10.,1.3),(5.,-.8,8.,.5)]:
        poplar(g,x,0.,z,h,a)
    return g

def ward():
    g=Carving('Skyline ward')
    # A stepped crescent of roofs wraps the belfry, with deliberately broad
    # eaves and paired lights that remain readable beyond the rail district.
    for j,(x,z,h,w,d) in enumerate([(-22,2,13,10,9),(-11,7,10,11,10),(1,9,15,11,9),
                                    (13,5,12,12,9),(24,0,15,10,10),(-13,-8,17,13,10),(12,-10,19,10,14)]):
        brick=['b46149','dfad81','884244','cc825d'][j%4]
        tile=['274769','432844','207075'][j%3]
        beam(g,x,-.43,z,w,h+.43,d,['573041',brick])
        beam(g,x,h-.81,z,w+.54,.85,d+.61,'f1bd78',BRASS)
        for k in (-1,1):
            for dx in (-.22,.22):
                beam(g,x+dx*w,h-5.63,z+d*.5*k,w*.195,3.37,.28,'ffb243',LAMP)
        g.tiers([(x,h,z,(w+1.35)*.7071,(d+1.3)*.7071),(x,h+5.75,z,w*.496,.52),
                 (x,h+6.27,z,w*.43,.29)],4,[tone(tile,.56),tile,'ffba56'],0,'Slate roof',phase=pi/4)
        beam(g,x-w*.33,h+1.62,z+1.12,1.34,5.5,1.16,'ad594f')
    tiers=[(-1,7),(4,6.8),(18,5.3),(19,6.1),(21,5.6),(28,5.3),(29,6.66),
           (31,5.),(36,4.67),(39,3.),(49,.7),(50,1.),(54,.12)]
    g.tiers([(-1.5,h,-6,r,r) for h,r in tiers],8,
            ['904049','d38865','d17557','f8c48e','96454c','efd7a3','87444c',
             'ffb351','36547c','34658b','244069','ffe563','fc9d36'],0,'Bell tower',phase=pi/8)
    for i in range(8):
        a=tau*i/8
        x,z=-1.5+5.*cos(a),-6+5.*sin(a)
        g.tiers([(x,22.,z,1.21,1.21),(x,26.,z,1.12,1.12),(x,27.7,z,.16,.16)],5,
                'ffbc62',LAMP,'Beacon',phase=a)
    return g


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name,g in [('garden',garden()),('poplar',grove()),('ward',ward())]:
        mats=[material('Iron and foliage',.76),material('Gilt metal',.35,.32),
              material('Honey glass',.58,0.,(.67,.24,.041))]
        obj=g.finish(mats[:1] if name=='poplar' else mats,release_geometry=True)
        bpy.context.view_layer.update()
        obj.data.calc_loop_triangles()
        assert all(t.area>.000001 for t in obj.data.loop_triangles)
        print(name,len(obj.data.loop_triangles))
        painted_glb(obj,ART/(name+'.glb'))


export()
