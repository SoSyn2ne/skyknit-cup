"""The seam of midnight: the orrery and celestial crown above the Brass Gates."""
from pathlib import Path
from math import sin, cos, pi, tau
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (bpy, V, Y, Z, Carving, material, inspect, GOLD,
                          METAL, LIGHT, SLATE, BRONZE, SUN, tone, bez)

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'godot/art/dunes'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/dunes_zenith'
NIGHT = '091a50'
SILK = '09b0c0'
PEARL = 'fbf8d2'
TANGERINE = 'ff9246'


def model():
    g=Carving('zenith')
    def support(t,sign):
        return V((sign*(35*(1.-t)+1.5*t),67.+17.*t+.73*sin(t*pi*3),sign*45*(1.-t)))
    for sign in [-1.,1.]:
        # The two gold harp bridges touch the high points of the actual tilted rings.
        path=[support(i/24.,sign) for i in range(25)]
        g.tube(path,[4.-2.*sin(i*pi/24) for i in range(25)],GOLD,METAL,12,'meridian bridges')
        for side in [-1.,1.]:
            curve=[p+Y*(12.*sin(i*pi/24)**1.23)+Z*(side*3.) for i,p in enumerate(path)]
            g.tube(curve,1.18,BRONZE,METAL,8,'crescent')
            g.tube([p+Y*.53 for p in curve],.89,SUN,METAL,7,'chased brass')
            for i in range(4,22,3):
                g.tube([path[i],curve[i]],.49,SUN,METAL,6,'harp strings')
                g.disk(curve[i],Z,1.,1.,1.,SILK,SLATE,'lapis')
        for i in range(6):
            a=tau*i/6.
            p=path[0]+V((3.3*cos(a),.6,3.3*sin(a)))
            g.tube([p,p*1.015+Y*5,p+Y*7], [1.6,.57,.1], SUN,METAL,8,'finials')
    data=[(80,11,BRONZE),(82,14,SUN),(85,13,NIGHT),(87,12,SUN),
          (88,9,GOLD),(89,7,SILK),(92,5,TANGERINE),(93,7,SUN),(95,5,SILK),
          (96,3,GOLD),(98,1.4,GOLD),(131,.93,GOLD),(140,.65,BRONZE),(148,.09,SUN)]
    g.tiers([(0,y,0,w,w) for y,w,c in data],28,[c for y,w,c in data],METAL,'crown')
    for i in range(24):
        a=tau*i/24.
        v=V((cos(a),0,sin(a)))
        g.disk(v*13+Y*84,v,1.3,1.55,.94,PEARL,LIGHT,'circlet',8)
    eye=V((0,114,0))
    for theta,angle,r,rib in [(0.,0.,18.,.78),(.14,1.16,20.,.55),(-.095,.54,19.,.64)]:
        def point(phi):
            v=V((cos(phi),sin(phi),0.))*r
            v.rotate(rotation(angle,theta))
            return eye+v
        g.tube([point(tau*i/87) for i in range(88)],rib, GOLD,METAL,8,'celestial sphere')
        for i in range(8):
            g.disk(point(tau*i/8),Z,1.07,.98,.82,SUN,LIGHT,'sphere lights',8)
    g.disk(eye,Z,6.,6.,4.,SUN,METAL,'daystar',28)
    g.disk(eye+Z*4,Z,3.2,3.2,2.8,PEARL,LIGHT,'daystar jewel',20)
    for i in range(12):
        a=tau*i/12
        ray=V((cos(a),sin(a),0.))
        g.tube([eye+ray*3,eye+ray*7,eye+ray*(17. if i%3==0 else 12.)],
               [1.7,2.7,.13],SUN,METAL,6,'cardinal rays')
    # Two angled orbital brackets. Keep the lower return behind the solid
    # side piers and well below the clear throat of both apertures.
    for band in (0,1):
        def orbit(t):
            x=(148.-7.*band)*cos(t)
            a=67.+(12. if not band else -16.)*cos(t)
            return V((x,a+24.*sin(t),-41.+112.*sin(t)))
        g.tube([orbit(i*tau/168) for i in range(169)],.55 if band else .92,SUN,METAL,7,'world orbit')
        for i in range(76):
            a=(i+.28*band)*tau/76.
            p=orbit(a)
            if i%3==0:g.disk(p,Z,.95,.95,.83,TANGERINE,LIGHT,'wandering lights',7)
        for j,t in enumerate([.32,1.02,2.04,2.63,3.37,4.33,5.36,5.87] if band==0 else [.74,1.92,2.38,3.06,4.81,5.43]):
            p=orbit(t)
            r=[3.1,1.85,4.64,2.6,5.2,2.46,3.6,1.85][j]
            blue=j in (1,2,4,7)
            shell=[NIGHT,SILK,'1a5eb8','0e5bc4','00acae','fcebcf'] if blue else [BRONZE,GOLD,'f99968','ae4854','e0a062',SUN]
            levels=[]
            for i in range(15):
                a=(i/14.-.5)*3.07
                levels.append((p.x,p.y+sin(a)*r,p.z,r*cos(a),r*cos(a)))
            g.tiers(levels,20,[shell[(i+2*j)%6] for i in range(15)],SLATE,'planets',smooth=True)
            if j in (2,4,6):
                for rr in [1.42,1.59,1.83]:
                    g.tube([p+V((cos(a),.29*cos(a)+.17*sin(a),sin(a)))*rr*r
                            for a in (tau*i/42 for i in range(43))],.115*r,SUN,METAL,6,'satellite rings')
    return g


def rotation(y,x):
    from mathutils import Matrix
    return Matrix.Rotation(y,3,'Y') @ Matrix.Rotation(x,3,'X')


if __name__=='__main__':
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    mats=[material('Sea of the night',.32,.09),material('First light',.27,.58),
          material('Stars overhead',.24,.23,(1.,.462,.092))]
    g=model()
    obj=g.finish(mats)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Crown.blend'))
    target=ART/'zenith.glb'
    assert 'FINISHED' in bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
                                             export_yup=True,export_cameras=False,export_lights=False)
    audit=inspect(target,g.parts)
    assert audit['triangles']<94000 and audit['bounds'][1][0]>20.
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS zenith',audit['triangles'],'faces')
