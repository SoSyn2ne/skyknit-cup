"""The violet tide garden. Rebuild with tools/world_tour_blender.py coral_fans."""
from math import cos, sin, pi, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
from fjord_ravens import ROOT, X, Y, Z, Carving, blend, tone, material
from tour_paint import painted_glb


# Dark basal stripe, mantle, radial ribs, scallop lip and shaded gills.
PLUM = ('43175c', '8b31ba', 'ff87d8', 'ffd2f1', '682793')
ROSE = ('6c235a', 'd4379a', 'ff94ca', 'ffe0c3', '972169')
HONEY = ('8e2837', 'ec7523', 'ffbd5e', 'fff693', 'd55732')
ART = ROOT / 'godot/art/coral'
QA = ROOT / 'artifacts/expedition/art/fans'


def plume(g, base, size, colours, yaw, pitch, lean, spiral, lobes, steps):
    """Sweep one closed, ribbed frond from hinge to folded edge and back.

    The inner veins curl more tightly than the rim. The lift of the lip
    follows the same lobes on the underside so the folds read from below.
    """
    lateral = X*cos(yaw)-Z*sin(yaw)
    up = Y*cos(pitch)+(X*sin(yaw)+Z*cos(yaw))*sin(pitch)
    normal = lateral.cross(up)
    stalk, face, rib, lip, gills = colours
    # Radius and offset along the frond normal.
    section = [(.033,.022), (.41,-.024), (.8,-.024), (.933,.042),
               (1,.066), (.988,.022), (.64,-.105), (.062,-.052)]
    rings = []
    for i in range(lobes*steps+1):
        t = i/(lobes*steps)
        theta = lean+2.59*(t-.5)
        wave = abs(sin(pi*i/steps))**.62
        scallop = .91+.092*wave+.04*sin(5.2*theta)
        curl = .124*sin(3.9*theta+.34)+.064*(wave-.4)
        ring = []
        for r,h in section:
            a = theta+spiral*(1-r)**1.5
            shape = (lateral*sin(a)+up*cos(a))*r*scallop
            shape += normal*(h+curl*r**1.26+.12*(t-.5)*r)
            ring.append(V(base)+shape*size)
        rings.append(ring)

    def paint(j,i,p):
        # Clusters of brilliant pink ribs curl around each inter-lobe seam.
        fold = abs(sin(pi*j/steps))
        ray = (1.-fold)**1.92
        bright = blend(face,rib,.11+.88*ray)
        middle = blend(stalk,bright,.58+.4*ray)
        underside = blend(gills,rib,.15+.46*ray)
        pigment = [stalk,middle,bright,blend(rib,lip,.36),lip,lip,underside,stalk][i]
        return tone(pigment,1.37 if i in (4,5) else .90+.19*fold+.14*cos(3.3*j))
    g.piece(rings,paint,detail='Pleated sea fan')

    # A fluted, spreading holdfast feeds directly into the curled hinge.
    x,y,z = base
    g.tiers([(x*.74,-.46,z*.75,size*.22,size*.15),
             (x*.83,y*.43,z*.87,size*.13,size*.13),
             (x,y-.21,z,size*.077,size*.065),
             (x+sin(lean+spiral)*size*.054,y+size*.082,z-size*.026,size*.048,size*.031)],
            7,[stalk,gills,gills,stalk],detail='Holdfast',phase=yaw,rough=.16)


def red_coral(g, points, width):
    pts = [V(p) for p in points]
    direction = (pts[-1]-pts[-2]).normalized()
    pts.extend([pts[-1]+direction*width*.37, pts[-1]+direction*width*.57])
    g.tube(pts,[width,width*.77,width*.59,width*.51,width*.22],
           lambda j,i,p: ['84213f','db2442','fc4b57','ff777a','ffb6a0'][j],
           0,6,'Rosebuds')


def polyps(g, centre, size, count):
    for i in range(count):
        a = i*2.4+.09
        r = .18+.7*i/(count-1)
        height = (1-r*r)**.5
        ray = V((cos(a),0,.68*sin(a)))
        length = size*(.85+.16*cos(i*.76))
        root = V(centre)+ray*.31
        bulb = root+length*(r*ray+height*Y)
        keel = root+length*(r*.48*ray+.7*height*Y)
        outward = (bulb-keel).normalized()
        w = size*(.065+.012*cos(a-.6))
        path = [root,root+length*(.29*Y+.15*r*ray),keel,bulb,
                bulb+outward*w*.7,bulb+outward*w*1.49,bulb+outward*w*1.76]
        g.tube(path,[w*1.16,w*1.4,w*1.05,w*.75,w*1.13,w*.89,w*.37],
               lambda j,i,p: ['063857','006f72','00baad','35dac4','68ffd9','ccffe4','fffee3'][j],
               1,5,'Glow polyp')


def tide_garden():
    g = Carving('Violet tide garden')
    g.tiers([(0,-.78,0,7.7,3.35),(-.25,.08,.08,7.33,3.24),(-.61,.58,.31,5.64,2.32)],
            10,['3d3054','792c60','ad4671'],rough=.28,detail='Root bed')
    plume(g, (1.86,5.62,-2.31), 8.14, PLUM, -.12,-.11,.17,.67,10,6)
    plume(g, (-4.18,2.67,-.27), 6.69, HONEY, .3,-.15,-.39,-.72,7,6)
    plume(g, (5.26,2.43,.68), 5.16, HONEY, -.22,.06,.42,.62,7,5)
    plume(g, (-.73,1.94,1.46), 5.77, ROSE, -.1,.08,-.04,-.76,6,5)
    plume(g, (-6.23,1.14,2.06), 3.91, PLUM, .21,.02,-.41,.74,5,5)
    red_coral(g,[(-1.32,-.2,2.11),(-.63,1.62,3.25),(-1.02,3.68,3.71)],.65)
    red_coral(g,[(-.64,1.66,3.24),(.76,2.28,3.15),(1.36,3.55,3.08)],.51)
    red_coral(g,[(.7,2.31,3.19),(1.84,2.31,3.41),(2.55,2.94,3.13)],.41)
    red_coral(g,[(-.86,2.76,3.52),(-1.81,3.32,3.17),(-2.27,4.08,3.26)],.39)
    red_coral(g,[(-.8,2.63,3.52),(-.03,3.41,3.89),(-.12,4.35,4.1)],.38)
    red_coral(g,[(6.05,.13,1.67),(7.32,1.27,2.07),(8.11,2.56,2.13)],.5)
    red_coral(g,[(7.32,1.27,2.07),(8.72,1.52,2.24),(9.27,2.26,2.5)],.38)
    polyps(g,(4.68,-.11,2.86),4.15,9)
    polyps(g,(-4.59,-.09,3.11),3.04,8)
    return g


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g = tide_garden()
    obj = g.finish([material('Ribbed violet fans',.57),
                    material('Luminous sea glass',.41,glow=(.005,.102,.092))],
                   release_geometry=True)
    bpy.context.view_layer.update()
    obj.data.calc_loop_triangles()
    triangles = len(obj.data.loop_triangles)
    assert triangles <= 5000, triangles
    path = ART/'fans.glb'
    painted_glb(obj,path)
    bounds = [(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats = dict(file=path.name,triangles=triangles,draws=len(obj.data.materials),
                 bytes=path.stat().st_size,parts=dict(g.parts),
                 min=list(map(min,zip(*bounds))),max=list(map(max,zip(*bounds))))
    (QA/'statistics.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print(stats,flush=True)
