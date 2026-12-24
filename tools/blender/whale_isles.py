"""Paint and carve the 38 islands of the Sky Whale, in the game's coordinates."""
import json
from math import cos, sin, pi, tau, sqrt, radians
from pathlib import Path
from random import Random
import sys

import bpy
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, ROOT, inspect, material, blend, tone
from tour_paint import painted_glb

QA = ROOT/"artifacts/grand-prix/world-tour/qa/whale_isles"
LAYOUT = (ROOT/'godot/regions/whale/isles.gd').read_text(encoding='utf-8-sig')
BEDS = json.loads(LAYOUT.split("const ISLES := ",1)[1].split("\n\n",1)[0])
# Each feature has a geological face, fresh broken stone and a line of grass.
PALETTE = [
    ('154361','58909b','6be2da','a14431','ea965f','f9e5b4','dbe7e1','bebaa2','447b27','cdf03a'),
    ('284867','637899','3eb8cf','9f563a','d2865d','fdd9a1','faf3dc','f5ce93','66951a','c5ef36'),
    ('344974','5666a4','56c8cb','7c3a3b','ae6a4e','dfb16b','fce5d9','baad98','0f7446','a9d635'),
    ('173948','296366','71d5b8','713e32','d28354','e4c57a','dde0c2','cfbc90','155631','7cbc2c')]
STEPS = [
    [(1,.022,0),(.83,.24,1),(.75,.31,1),(.708,.34,3),(.65,.43,4),(.57,.45,1),
     (.5,.55,2),(.42,.69,2),(.391,.68,5),(.34,.79,4),(.27,.86,3),(.255,.84,6),
     (.19,.92,7),(.118,.95,5),(.078,1.0,6)],
    [(1,.026,0),(.81,.166,1),(.78,.192,2),(.604,.33,2),(.54,.409,3),
     (.505,.42,4),(.466,.61,7),(.438,.63,6),(.36,.65,1),(.34,.70,4),(.282,.82,5),
     (.226,.84,3),(.213,.81,7),(.124,.915,6),(.076,1.,5)],
    [(1,.017,0),(.70,.21,1),(.64,.244,3),(.60,.34,4),(.56,.36,0),(.46,.43,1),
     (.397,.47,2),(.37,.47,5),(.3,.79,7),(.26,.85,5),(.187,.86,3),(.162,.92,4),
     (.158,.89,6),(.107,.94,7),(.072,1.,5)],
    [(1,.033,0),(.64,.19,1),(.58,.26,1),(.521,.49,3),(.49,.53,4),(.42,.61,1),
     (.37,.68,3),(.35,.69,2),(.29,.67,1),(.282,.76,5),(.249,.77,7),(.237,.81,4),
     (.205,.84,2),(.114,.94,6),(.057,.98,4)]]


def shape(g,k):
    rng=Random(9466+k*55)
    x,y,z,w,d,h,lean,slip,angle,kind=BEDS[k]
    ca,sa=cos(radians(angle)),sin(radians(angle))
    g.place=lambda p: V((x+p[0]*ca+p[2]*sa,y+p[1],z-p[0]*sa+p[2]*ca))
    colors=PALETTE[kind]
    sequence=STEPS[kind]+[(.034,.986,7),(.024,1.,8),(.006,1.01,9),
                          (.001,.932,9),(0.,.80,9),(0.,.61,9),(0.,.28,9),(0.,.10,9)]
    # Mica veins are folded around the point, preserving a continuous seam.
    n=49 if k<22 else 27
    phase=rng.uniform(0.,tau)
    rings=[[] for _ in sequence]
    gain=[]
    for i in range(n):
        a=i*tau/n
        v=a+phase
        ripple=.075*cos(v*3+phase)+.044*cos(7*v+phase)+rng.uniform(-.031,.023)
        ridge=.49*sin(2*v)+.37*cos(3*v)+.10*sin(v*6)
        edge=1.+ripple
        gain.append(.985+rng.uniform(-.16,.087)+.064*cos(7*v))
        for j,(u,r,c) in enumerate(sequence):
            # The high plateau is grass and crops. Close to the edge it breaks
            # into loose cream blocks interspersed with blue-green mineral fins.
            f=min(1.,(1.-u)*4.)*min(1.,u*10.)
            r=r*edge*(1.+f*(.058*cos(v*5-5*u)+.018*cos(3*j+i)))
            theta=a+.23*f*sin(v*2.+u*4.7+phase)*u
            glint=u*(1.+.178*f*ridge)
            rings[j].append((w*cos(theta)*r+lean*u*u,-h*glint,d*sin(theta)*r+slip*u*u))
    def paint(j,i,p):
        u,r,c=sequence[j]
        if c==9:
            light=(.53+.18*cos(.093*p.x)+.15*sin(.102*p.z)+.14*cos(.057*p.x-.122*p.z))
            return blend(colors[8],colors[9],max(.04,light))
        return tone(colors[c],gain[i]*(.86+.11*sin(.21*p.z+.11*p.y)+.115*sin(p.x*.22)))
    g.piece(rings,paint,0,'flowstone')
    # Individually placed talus, small pendants and overhanging volcanic lances.
    for i in range(18 if k<22 else 8):
        a=i*2.399+phase
        r=rng.uniform(.75,1.)
        width=rng.uniform(.038,.102)*min(w,d)
        depth=rng.uniform(.18,.44)*h
        x0=w*cos(a)*r
        z0=d*sin(a)*r
        g.tiers([(x0*.55,-depth-.11*h,z0*.55,.07*width,.04*width),
                 (x0*.73,-depth*.84,z0*.73,width*.79,width*.62),
                 (x0*.9,-depth*.47,z0*.9,width,width*.91),
                 (x0,-.076*h,z0,width*1.36,width*.91),
                 (x0,-.027*h,z0,width*.73,width*.68)],5,
                [colors[0],colors[i%3+1],colors[4],colors[6],colors[8]],0,
                'veins',phase=a,rough=.19)
        if i%3==1:
            # Free chips drifting beneath the main rock.
            px=x0*.72+lean*.34
            pz=z0*.67+slip*.34
            py=-(depth+h*.42)
            t=rng.uniform(.36,.77)*width
            g.tiers([(px-t*.4,py-t*1.9,pz,t*.08,t*.12),(px,py,pz,t,t*.64),
                     (px,py+t*1.1,pz,t*.49,t*.52)],5,[colors[0],colors[1],colors[2]],1,'chip',rough=.2)
    # Rough turf lip, flowers and pendulous root masses.
    for i in range(35 if k<22 else 17):
        i0=(i*29)%n
        px,py,pz=rings[16][i0]
        radius=rng.uniform(1.2,3.5)*(1.52 if k<22 else 1.)
        g.tiers([(px,py-3.,pz,radius*1.38,radius*1.34),(px,py+.6,pz,1.77*radius,radius),
                 (px,py+radius,pz,radius*.74,radius*.67)],5,
                ['135336',colors[8],colors[9]],0,'tuft',rough=.19)
        if i%2==0:
            fall=rng.uniform(10.,46.)
            px*=1.014
            pz*=1.014
            g.tube([(px,py,pz),(px+1.,py-6.,pz+1.3),(px-.7,py-fall*.72,pz-.1),
                    (px+1.1,py-fall,pz+.4)],[1.65,.9,.4,.052],'547532',0,4,'hanging roots')
    if kind==2:
        # Dark aerolite crystals exposed where a shelf has broken away.
        for j in range(10):
            a=phase+j*.12
            q=V((w*.54*cos(a)+lean*.31,-.56*h,d*.54*sin(a)+slip*.31))
            edge=(V((cos(a),-2.7,sin(a)))*rng.uniform(8.,21.))
            rad=rng.uniform(2.2,5.7)
            g.tube([q-edge*.43,q,q+edge*.62,q+edge],[rad*.78,rad,rad*.64,.032],
                   '60d2d1',1,6,'quartz')


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    QA.mkdir(parents=True,exist_ok=True)
    g=Carving('Travertine above the clouds')
    assert len(BEDS)==38
    for i in range(len(BEDS)):
        shape(g,i)
    obj=g.finish([material("Limestone, citrus and roots",.82),
                  material("Azurite",.27,.22,(.005,.041,.048))],release_geometry=True)
    g.pigment.clear()
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    out=ROOT/"godot/art/whale/isles.glb"
    out.parent.mkdir(exist_ok=True,parents=True)
    painted_glb(obj,out)
    info=inspect(out,dict(g.parts))
    assert 58000<info['triangles']<225000
    (QA/"glb-audit.json").write_text(json.dumps(info,indent=2),encoding='utf-8')
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'whale_isles.blend'))=={"FINISHED"}
    print('PASS',len(BEDS),'floating islands',info['triangles'],'triangles')


if __name__=="__main__":
    main()
