"""Painted fair-weather clouds for Swallow Valley, in local Godot metres.

Both banks have a centered anchor at cloud base. The rising cloud rolls out
to the right of its column. The shallow bank has two separate updraughts.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from fjord_ravens import Carving, ROOT, inspect, linear, material
from tour_paint import painted_glb

ART = ROOT / "godot/art/meadow"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/meadow_cumulus"

# Centers and local radii. Each group corresponds to a different brush size.
# The narrow break over the western shelf and the two detached outer wisps
# should show through to blue when approaching the bridge from the valley.
TOWER = (
    [
        (-15,43,-2,192,47,108), (-89,75,-12,103,64,83),
        (73,63,-8,99,63,93), (-22,118,-10,108,89,99),
        (13,183,-13,79,83,83), (6,244,-3,65,68,67),
        (54,236,-17,71,44,63), (86,177,-29,64,53,69),
    ],
    [
        (-156,57,6,56,51,65), (-122,89,19,43,58,54),
        (-63,127,47,60,55,46), (-40,202,3,48,61,56),
        (-25,241,25,39,39,47), (59,264,12,37,35,41),
        (106,230,-7,43,29,39), (57,185,39,46,44,43),
        (47,132,54,44,58,39), (106,119,16,56,46,57),
        (136,78,-23,52,39,63), (161,41,6,56,34,59),
        (-28,73,71,62,51,57), (69,83,72,53,35,37),
        (9,200,55,37,37,32), (-55,134,-78,44,48,42),
    ],
    [
        (-201,45,-34,36,29,44), (-187,66,42,27,29,26),
        (-154,96,6,23,21,34), (-121,116,22,34,26,27),
        (-116,57,71,42,32,34), (-87,156,3,39,35,41),
        (-75,180,19,29,32,31), (-72,221,-1,32,29,31),
        (-16,279,7,29,28,27), (12,281,21,22,32,28),
        (64,253,46,31,21,21), (95,231,24,29,28,26),
        (106,155,33,28,32,32), (132,188,-45,33,28,37),
        (142,127,37,23,24,25), (128,75,64,26,33,35),
        (190,55,6,35,29,39), (213,40,9,24,17,24),
        (16,95,102,35,27,26), (-38,53,98,31,33,24),
        (-48,163,78,27,26,21), (25,146,82,35,28,29),
        (0,246,60,28,30,23), (15,234,-76,26,23,24),
    ],
    [
        (-251,39,-14,21,14,22), (-234,31,23,13,10,19),
        (-217,65,-31,12,17,17), (-169,144,-42,15,12,16),
        (-142,153,-37,22,16,17), (-72,252,7,11,8,14),
        (-42,273,29,18,16,18), (47,287,14,23,17,18),
        (139,234,-1,17,14,16), (157,229,-12,16,12,19),
        (174,88,2,19,16,21), (214,69,7,12,11,14),
        (239,46,43,15,14,16), (254,51,41,12,9,14),
        (67,42,114,23,14,13), (-170,22,12,27,16,24),
    ],
)

SHELF = (
    [
        (-26,36,-8,201,32,103), (-154,54,-1,79,43,70),
        (-91,72,15,73,57,69), (-25,64,-22,67,45,79),
        (96,38,5,123,34,79), (151,62,17,62,51,54),
        (199,45,-6,70,37,49), (270,31,17,47,20,32),
    ],
    [
        (-251,38,9,48,24,46), (-199,54,28,46,34,43),
        (-150,77,17,41,43,45), (-97,102,-14,43,36,39),
        (-124,61,59,37,31,41), (-65,75,64,38,37,38),
        (-31,78,32,33,37,45), (-6,75,5,36,25,37),
        (20,44,39,39,30,49), (88,53,26,51,31,54),
        (134,69,-23,44,37,40), (135,72,49,31,30,31),
        (188,61,32,43,32,52), (243,44,-14,46,25,29),
    ],
    [
        (-286,35,-2,34,24,24), (-257,57,3,27,18,27),
        (-198,77,21,24,19,29), (-166,91,7,27,22,25),
        (-134,103,-1,29,26,26), (-114,90,50,26,27,25),
        (-74,106,37,24,26,29), (-59,93,-6,29,28,22),
        (-26,83,-4,23,26,31), (9,47,69,36,18,24),
        (-162,37,70,33,21,32), (-105,36,89,36,24,24),
        (-47,45,77,28,23,27), (62,46,11,28,23,34),
        (93,65,38,28,26,28), (113,80,-11,28,27,25),
        (151,92,8,28,25,36), (172,80,29,27,25,31),
        (188,59,68,26,22,26), (216,62,24,32,25,25),
        (258,55,-12,33,21,19), (292,38,33,31,18,18),
    ],
    [
        (-343,32,-2,19,13,17), (-329,20,-31,22,11,22),
        (-284,66,7,13,12,16), (-238,78,-15,18,11,19),
        (-176,23,83,21,11,15), (-117,125,7,18,12,15),
        (-11,102,4,13,12,14), (34,78,1,19,12,21),
        (54,72,2,15,9,15), (113,29,91,22,14,15),
        (191,93,22,18,14,15), (230,77,24,18,10,19),
        (280,49,31,17,14,19), (303,25,0,18,12,15),
        (336,38,11,20,11,15), (349,48,15,12,9,9),
    ],
)


def roll(g, shape, seed, tier):
    """Sweep a wind-sheared, rippled meridian and close the poles smoothly."""
    cx,cy,cz,rx,ry,rz = shape
    n,m = [(30,16),(22,13),(16,10),(12,8)][tier]
    phase = seed*2.39996
    drift = .116+.102*sin(phase*.73)
    fullness = .063+.019*cos(phase)

    def sample(x,y,z):
        # Deform in 3D direction space so no seam or pole pinch is visible.
        lobes = (sin(4.9*x-3.6*y+phase)*cos(4.4*z+phase*.8)
                 +.62*cos(6.1*z+3.97*x+phase)*sin(5.2*y-1.18*phase)
                 +.37*sin(9.1*x+7.3*y+1.8*phase)*cos(6.67*z-3.02*y))
        radius = 1.+fullness*(1.+.41*y)*lobes
        height = y*(1.-.29*max(0.,-y)**3) if cy<ry*1.42 else y
        return (cx+rx*(x*radius+drift*y+.051*y*y),cy+ry*height*radius,
                cz+rz*(z*radius+.057*y*sin(phase)))

    start = len(g.vertices)
    rings = []
    for j in range(1,m):
        lat = pi*(j/m-.5)
        rings.append([sample(cos(t)*cos(lat),sin(lat),sin(t)*cos(lat))
                      for t in (tau*i/n+phase for i in range(n))])
    g.piece(rings, "ffffff", 0, ("column","roll","turret","drift")[tier], smooth=True)
    del g.faces[-2:],g.materials[-2:]
    for direction,row in ((-1,start),(1,start+(m-2)*n)):
        tip = len(g.vertices)
        x,y,z = sample(0,direction,0)
        g.vertices.append((x,-z,y))
        for j in range(n):
            a,b = row+j,row+(j+1)%n
            g.faces.append((tip,b,a) if direction<0 else (tip,a,b))
            g.materials.append((0,True))


def light(g, groups, owners, size):
    """Paint the shadow of neighbouring rolls and the warm line of sunlight."""
    masses = np.array([shape for tier in groups for shape in tier])
    pts = np.array(g.vertices)[:,(0,2,1)]
    pts[:,2] *= -1.
    norm = (pts-pts.min(0))/np.ptp(pts,axis=0)
    centers, scale = masses[:,:3],masses[:,3:]
    who = np.asarray(owners)
    p = (pts-centers[who])/scale[who]**2
    p /= np.linalg.norm(p,axis=1)[:,None]
    # Visibility to the sky approximated from the distance to each bank's
    # ellipsoid. The small offset distinguishes overlapping folds from rims.
    probe = pts+p*2.1+(0.,3.6,0.)
    clearance = np.full(len(pts),100.)
    for i,(c,r) in enumerate(zip(centers,scale)):
        gap = (np.linalg.norm((probe-c)/r,axis=1)-1.)*min(r)
        np.minimum(clearance,gap,out=clearance,where=who!=i)
    lightness = .24+.45*norm[:,1]+.26*p[:,1]-.072*p[:,0]+.058*p[:,2]
    lightness += .119*np.clip((clearance-.9)/10.,-1.,1.)
    lightness = np.clip(lightness,0.,1.)
    hues = np.array([linear(c) for c in
                     ("8c9aca","adb9e3","d2daf1","f3edee","fff6e9","fffef8")])
    rgb = np.array([np.interp(lightness,[0.,.21,.44,.62,.82,1.],ch) for ch in hues.T]).T
    g.pigment = [(*row,1.) for row in rgb]
    fit = (norm-(.5,0.,.5))*size
    g.vertices = [(x,-z,y) for x,y,z in fit]


def build(name, groups, size):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Carving("Swallow Valley "+name)
    owners = []
    serial = 0
    for tier,shapes in enumerate(groups):
        for shape in shapes:
            roll(g,shape,serial,tier)
            owners.extend([serial]*(len(g.vertices)-len(owners)))
            serial += 1
    light(g,groups,owners,size)
    obj = g.finish([material("Water droplets",.9)],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/(name+".glb")
    painted_glb(obj,path)
    audit = inspect(path,g.parts)
    w,h,d = size
    assert audit["bounds"]==[[-w/2,w/2],[0.,h],[-d/2,d/2]]
    assert audit["primitives"]==1 and 16000<=audit["triangles"]<=36000
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+".blend")))=={"FINISHED"}
    return audit


if __name__=="__main__":
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    report = {"cloud":build("cloud",TOWER,(540.,315.,270.)),
              "wisp":build("wisp",SHELF,(720.,136.,213.))}
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print("PASS fair-weather banks",[(name,r["triangles"]) for name,r in report.items()])
