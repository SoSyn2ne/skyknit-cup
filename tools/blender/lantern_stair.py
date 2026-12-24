"""The Mercy Steps: a terrace relief at the fork of the silk canal."""
import json
from math import pi, sin, cos
from pathlib import Path
import sys
import bpy

sys.path.insert(0,str(Path(__file__).resolve().parent))
from lantern_hall import Hall, METAL, STONE, COLOR, TILE, PAPER, TIMBER, FLAME
from lantern_palace import stair
from fjord_ravens import ROOT, Z, material
from tour_paint import painted_glb

QA = ROOT/"artifacts/grand-prix/world-tour/qa/lantern_stair"
ART = ROOT/"godot/art/lantern/stair.glb"


def shrine(g,x,j):
    # Dressed stone arches frame three painted scenes of waterbirds.
    g.box(x,22.3,1.,25.1,33.3,2.7,"213960",TILE,"back")
    for k in range(13):
        a,b=k*pi/13.,(k+1)*pi/13.
        edge=[(x+r*cos(t),24.4+r*sin(t)) for r,t in ((10.,a),(12.33,a),(12.33,b),(10.,b))]
        g.panel(edge,2.82,1.8,("bdafb2","8f8395","b8a6ab")[k%3],STONE,"voussoirs")
    for s in (-10.95,10.95):
        g.box(x+s,14.7,2.82,2.45,19.42,1.81,"90849d",STONE,"pier")
        for y in (7.5,23.4):
            g.box(x+s,y,2.9,3.82,1.6,2.2,"d5c5b1",STONE,"corbel")
    g.disk((x,24.,2.41),Z,9.19,9.19,.57,"ecaf64",METAL,"disc",32)
    g.disk((x,24.,2.8),Z,8.66,8.66,.52,"104578",TILE,"disc",32)
    g.disk((x+3.5,27.9,3.2),Z,2.93,2.93,.44,"ffde90",FLAME,"glow",24)
    for h in range(4):
        dye=("2992ae","1ecacc","ddd8c8","2b8bb6")[h]
        points=[(x-8.9+k*.89,15.6+h*1.4+sin(k*.59+h*.51)*.67,3.05+h*.18) for k in range(21)]
        g.tube(points,.42,dye,COLOR,6,"waves")
    # Three wing poses in blue enamel and gilt.
    dy=(1.,-1.,.4)[j]
    g.petal((x-4.3,22.4,3.6),(x+4.6,24.,3.8),1.73,.69,"f8eddc",COLOR,"chest")
    for w in (-1,1):
        for k in range(7):
            g.petal((x-.28,23.7,3.72),(x-1.6-k*.83,22.1+dy+w*(6.3-.49*k),3.89),
                    .83,.39,"eee5d8" if k<4 else "df9052",COLOR,"wings")
    g.disk((x+3.7,24.4,3.85),Z,1.35,1.34,.59,"ffffc8",COLOR,"head",12)
    g.disk((x+4.14,24.78,4.23),Z,.223,.22,.15,"17192e",STONE,"eye",7)
    g.panel([(x+4.67,24.7),(x+8.14,24.97),(x+4.55,23.56)],4.,.47,"f4bd63",METAL,"bill")
    g.bud(x,11.4,3.19,3.29,8,"ff4869",PAPER,"flame lily")


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    QA.mkdir(parents=True,exist_ok=True)
    g=Hall("The three messengers")
    for i in range(10):
        g.box(0,1.41+4.42*i,-10.3,112.,4.38,21.4,"787889" if i%3 else "6c6b7b",STONE,"foot")
    for j,x in enumerate((-39.,-12.,15.)):
        shrine(g,x,j)
    for y,r,dye in ((4.22,2.2,"c7b8a6"),(39.04,2.3,"c75037"),(41.,1.53,"ffdf6c"),(43.2,3.1,"146361"),(45.4,1.23,"dacaac")):
        g.box(0,y,-7.11,113.,r,24.14,dye,METAL if y==41. else COLOR,"cordon")
    for i in range(15):
        x=-53.+6.33*i
        g.box(x,47.66,3.1,1.67,5.43,1.65,"dbc1b5",STONE,"newel")
        g.turn(x,3.1,[(50.,1.28,"de9352"),(51.69,.92,"ffe8ad"),(52.72,.14,"f79039")],8,FLAME,"bead")
    for y in (47.2,49.97):
        g.box(-8.,y,3.1,91.,.9,.85,"a52c21",TIMBER,"rail")
    stair(g,42.,26.,-2.,4.,46.11,9.72,32,True)
    for i in (-1,1):
        x=42.+10.*i
        g.turn(x,14.,[(21.,1.5,"f58439"),(29.,1.7,"8f2528"),(31.,2.4,"ac2933"),
                         (36.,2.6,"c3443a"),(36.5,1.5,"fbd280")],12,PAPER,"lamp")
    mats=[material("Marble",.8),material("Bronze",.32,.46,(.1,.03,.003)),
          material("Cypress",.62),material("Glazed tile",.33,.14),
          material("Enamel",.54,.03,(.05,.022,.01)),material("Gold leaf",.33,0.,(.99,.38,.06)),
          material("Ember",.46,0.,(.62,.054,.009))]
    obj=g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    painted_glb(obj,ART)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"lantern_stair.blend"))=={"FINISHED"}
    points=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats={"file":ART.name,"bytes":ART.stat().st_size,"triangles":len(obj.data.loop_triangles),
           "min":list(map(min,zip(*points))),"max":list(map(max,zip(*points)))}
    assert 1000<stats["triangles"]<23000 and stats["max"][2]<30.
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS silk canal landing",stats)


if __name__=="__main__":
    main()
