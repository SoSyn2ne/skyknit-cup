"""The Sunbell village. Godot metres, Y up and +Z toward the visitor.

Run with tools/world_tour_blender.ps1 -Model forest_homes. The glTF origins
are at the lit rooms, the two bridge abutments' midpoint and the airship
centre respectively. The .blend keeps the models apart for editing.
"""
from math import sin, cos, pi, tau
from random import Random
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector as V

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as mesh
from frost_village import Frame, face, join, HONEY, SUN
from fjord_wharf import audit

QA = mesh.ROOT / "artifacts/grand-prix/world-tour/qa/forest_homes"
ART = mesh.ROOT / "godot/art/forest"
R = Random(1544)
BRONZE, OAK, CEDAR = "643117", "442535", "97532D"
COPPER, GOLD, LIGHT, CREAM, PEARL = "C87829", "F1AC41", "FFDC82", "FFE2AD", "FFFAEB"
TAN, HAZEL, PINE, MOSS, LIME = "D3A262", "936439", "125742", "499329", "B4D839"
LAGOON, JADE, SEA, GLINT = "063A3B", "007060", "0A9281", "51CF9C"
LILAC, VIOLET, ROSE, BLUSH, WINE = "D776FF", "8543C4", "F24689", "FFA5C4", "9C245A"


def wire(f, path, width, color, sides=4):
    """Parallel-transported ribs, vine tendrils, bent brass and window leading."""
    pts = [V(x) for x in path]
    axis = V((0, 0, 1))
    for i, point in enumerate(pts):
        step = (pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
        if abs(axis.dot(step))>.995:
            axis = step.orthogonal()
        side = step.cross(axis).normalized()
        axis = side.cross(step).normalized()
        r = width[i] if isinstance(width, list) else width
        rim = [f.v(*(point+r*(axis*cos(a*tau/sides)+side*sin(a*tau/sides))))
               for a in range(sides)]
        if i:
            join(old, rim, color)
        old = rim


def petal(f, a, mid, b, spread, bulge, edge, light):
    """Fold a pair of contrasting leaves toward their central vein."""
    p, q = f.v(*a), f.v(*b)
    h = f.v(*(V(mid)+V(bulge)))
    u = f.v(*(V(mid)+V(spread)))
    v = f.v(*(V(mid)-V(spread)))
    face([p, v, h], edge)
    face([h, v, q], edge)
    face([p, h, u], light)
    face([u, h, q], light)


def lantern(f, h=1.):
    f.lathe(8, (-1.16*h,.09*h), [(-.82*h,.39*h,COPPER),(-.68*h,.40*h,GOLD),
                (.08*h,.69*h,HONEY),(.64*h,.41*h,SUN),(.76*h,.46*h,BRONZE),
                (1.09*h,.13*h,GOLD)])
    for j in range(4):
        wire(f.offset(yaw=j*pi/2), [(0,-.85*h,.29*h),(0,.08*h,.75*h),
             (0,.71*h,.45*h)],.055*h,GOLD)


def wisteria(f, h):
    # Several bicolour racemes grow from each irregular spray.
    for stem in range(3):
        x = (stem-1)*1.38
        height = h*R.uniform(.61,1.17)
        dx, dz = R.uniform(-.92,.92), R.uniform(.55,1.2)
        wire(f, [(0,0,0),(x,-1.,.4),(x+dx,-height,dz)],.101,PINE,3)
        count = round(height*.96)+1
        for k in range(count):
            t = k/count
            center = f.offset(x=x+dx*t,y=-1.-t*(height-1),z=.4+dz*t,yaw=t*7.)
            r = .61*(1.-t*.78)
            for n in range(3):
                sprig = center.offset(yaw=tau*n/3)
                petal(sprig,(0,.17,.07),(0,-.21,r*.91),(0,-.93,r*1.08),
                      (r*.78,0,0),(0,0,.25),VIOLET if t<.57 else LILAC,
                      LILAC if t<.72 else "FFBDF7")


def garland(f, radius, y, count, width):
    for i in range(count):
        g = f.offset(yaw=i*tau/count)
        root = g.offset(y=y+R.uniform(-.35,.4),z=radius)
        for j in range(4):
            a = root.offset(yaw=R.uniform(-1.7,1.7))
            run = width*R.uniform(.63,1.57)
            lift = width*R.uniform(-1.66,1.28)
            petal(a, (0,0,0),(0,lift*.39+.44,.48*run),(0,lift,run),
                  (.34*run,0,0),(0,.24,0),R.choice([MOSS,PINE]),R.choice([MOSS,LIME]))
        if i%4==0:
            stalk = root.offset(y=.63,z=.74)
            for j in range(6):
                petal(stalk.offset(yaw=j*tau/6),(0,0,0),(0,.52,.63),(0,.65,1.18),
                      (.34,0,0),(0,.28,0),CREAM,PEARL)
            stalk.lathe(4,(.44,.19),[(1.0,.26,LIGHT),(1.4,.02,GOLD)])


def rose(f):
    # A faceted brass lancet, a rosette and a flaring centre boss.
    for w,y0,top,z,c in [(4.76,-5.17,6.16,.16,CREAM),(4.41,-5.06,5.81,.35,BRONZE),
                         (4.13,-4.72,5.41,.43,COPPER),(3.89,-4.38,5.18,.51,HONEY)]:
        outline = [(-w,y0),(w,y0),(w,.24),(.92*w,.42*top),(.68*w,.71*top),
                   (0,top),(-.68*w,.71*top),(-.92*w,.42*top),(-w,.24)]
        f.prism(outline,z-.24,z,c,HAZEL if c==CREAM else BRONZE)
    for r,z,thick,color in [(3.91,.74,.25,BRONZE),(3.58,.69,.095,LIGHT)]:
        wire(f, [(r*sin(a*pi/12),-.28+r*cos(a*pi/12),z) for a in range(25)],thick,color)
    for j in range(8):
        a = j*pi/4
        wire(f, [(x*cos(a)+y*sin(a),y*cos(a)-x*sin(a)-.28,.71)
                 for x,y in [(0,.39),(-.84,2.),(-.64,2.86),(0,3.66),
                             (.64,2.86),(.84,2.),(0,.39)]],.102,BRONZE,3)
    for radius,z,color in [(.76,.91,BRONZE),(.53,1.04,GOLD),(.35,1.17,SUN)]:
        f.prism([(sin(i*pi/4)*radius,cos(i*pi/4)*radius-.28)
                 for i in range(8)],z-.23,z,color)


def hood(f):
    # A scalloped metal leaf for each of the eight bays. Raised midribs
    # continue to the finial while the edges dip into eave spurs.
    stations = [(17.1,6.9,4.68),(16.54,7.56,3.91),(14.17,8.6,2.6),
                (11.2,10.16,1.55),(8.28,12.53,1.12),(5.41,15.73,.78),
                (3.47,19.83,.41),(2.65,23.73,.14),(.76,26.,.08)]
    profiles = []
    for r,y,sag in stations:
        row = []
        for i in range(-5,6):
            angle = pi*i/40
            flare = (1.-cos(angle*8))*.5
            out = r*(1.+.056*flare)
            row.append((out*sin(angle),y-sag*flare,out*cos(angle)))
        profiles.append(row)
    for j in range(len(profiles)):
        rim = [f.v(*p) for p in profiles[j]]
        if j:
            for i in range(10):
                color = [LAGOON,JADE,SEA,SEA,JADE,JADE,SEA,JADE,JADE,LAGOON][i]
                face([old[i],old[i+1],rim[i+1],rim[i]],GOLD if j==1 else color)
        old = rim
    wire(f,profiles[0],.36,[COPPER,LIGHT,GOLD,COPPER],5)
    wire(f,[p[0] for p in profiles],.29,[GOLD,CREAM,LIGHT,BRONZE],5)
    wire(f,[p[5] for p in profiles],.13,GOLD)
    # Thin chased seams divide the copper sheets, with forked veins in the jade.
    for j in [2,4,6]:
        wire(f,[(x,y+.025,z+.03) for x,y,z in profiles[j]],.082,COPPER,3)
    for j in [2,3,4,5]:
        for s in [-1.,1.]:
            start=V(profiles[j][5])
            stem=V(profiles[j+1][5+int(s)*4])
            mid=(start+stem)*.5+V((s*.24,-.08,.23))
            wire(f,[start,mid,stem],.074,GLINT,3)
    # The folded underside has a pale edge visible from the water.
    inside = [f.v(x*.69,y*.1+3.14,z*.69) for x,y,z in profiles[0]]
    outside = [f.v(*p) for p in profiles[0]]
    for i in range(10):
        face([outside[i],inside[i],inside[i+1],outside[i+1]],TAN if i%3 else CREAM)


def bud(f):
    f.lathe(8,(-6.8,12.73),[(-5.4,13.82,GOLD),(-4.83,12.73,CREAM),
                            (6.2,12.73,OAK),(7.17,12.32,BRONZE)],phase=pi/8)
    f.lathe(32,(-21.28,.61),[(-19.63,2.27,GOLD),(-18.41,2.53,COPPER),
           (-17.56,3.02,GOLD),(-16.4,3.83,CREAM),(-13.28,6.4,TAN),
           (-10.97,9.23,CREAM),(-9.11,13.7,TAN),(-8.26,16.72,GOLD),
           (-7.81,17.23,CREAM),(-6.77,17.25,PEARL),(-6.63,17.41,GOLD),
           (-6.21,17.44,LIGHT),(-5.98,16.53,HAZEL)])
    for i in range(8):
        bay=f.offset(yaw=i*pi/4)
        rose(bay.offset(z=11.76))
        hood(bay)
        pillar = bay.offset(yaw=-pi/8)
        pillar.lathe(8,(-6.37,1.23),[(-4.77,1.1,TAN),(-4.41,1.29,GOLD),
                     (-3.66,.81,PEARL),(1.14,.84,CREAM),(3.77,1.67,PEARL),
                     (5.14,1.23,GOLD)],z=13.49)
        wire(pillar,[(0,-6.,14.3),(0,-1.23,14.27),(0,1.21,14.64),(0,2.32,17.84)],
             [.49,.22,.35,.29],[COPPER,LIGHT,GOLD,GOLD])
        for sign in [-1,1]:
            wire(bay,[(0,6.9,16.8),(sign*2.58,4.8,15.37),(sign*4.56,2.39,14.39),
                      (sign*5.53,-1.17,13.31),(sign*5.73,-5.46,13.2)],
                 [.29,.37,.49,.31,.61],CREAM)
        wire(pillar,[(0,-18.76,2.53),(0,-15.84,5.31),(0,-12.97,8.91),
             (0,-10.98,12.77),(0,-8.41,16.74)],
             [.37,.52,.64,.75,.92],[TAN,CREAM,GOLD,PEARL],5)
        for sign in [-1,1]:
            wire(bay,[(0,-18.2,3.08),(sign*2.3,-13.76,7.01),
                 (sign*3.17,-11.37,10.95),(sign*2.75,-9.63,13.59),
                 (0,-8.6,15.5)],.24,GOLD)
            wire(bay,[(sign*.21,-11.0,12.63),(sign*1.12,-10.39,13.99),
                 (sign*2.88,-10.12,14.16),(sign*4.16,-9.68,14.42),
                 (sign*3.62,-9.19,14.78),(sign*2.85,-9.41,14.64)],
                 [.24,.23,.20,.18,.13,.08],LIGHT)
        petal(bay,(0,-17.77,3.3),(0,-12.66,9.22),(0,-8.57,15.62),
              (2.81,0,0),(0,-1.06,1.65),TAN,CREAM)
        spray = pillar.offset(z=16.69,y=-4.97)
        wisteria(spray,R.uniform(4.,8.9))
        lily=pillar.offset(z=17.61,y=2.3)
        for j in range(5):
            petal(lily.offset(yaw=j*tau/5),(0,0,0),(0,1.03,.54),(0,2.36,.95),
                  (.48,0,0),(0,0,.38),TAN,PEARL)
        lily.lathe(6,(.4,.23),[(1.24,.56,GOLD),(1.92,.19,SUN)])
        for s in [-1,1]:
            wire(bay,[(s*4.04,-5.94,15.9),(s*4.04,-3.45,16.17),
                      (s*1.54,-3.11,16.6),(0,-4.67,16.83)],.14,GOLD)
    garland(f,16.55,-4.67,76,1.32)
    f.lathe(12,(23.22,2.8),[(24.05,2.9,COPPER),(24.8,2.2,LIGHT),
                 (25.78,1.23,JADE),(27.,1.43,GOLD),(29.01,.08,PEARL)])
    f.lathe(10,(-23.,.48),[(-22.19,1.38,COPPER),(-21.73,1.49,GOLD),(-20.73,.63,BRONZE)])
    lantern(f.offset(y=-25.27),2.59)


def lanternhome(f):
    # The smaller chalice is a lantern with a surrounding jade leaf cage.
    f.lathe(24,(-22.,.91),[(-19.58,2.18,GOLD),(-17.28,5.,HAZEL),(-13.,10.42,BRONZE),
         (-11.26,14.6,COPPER),(-10.34,16.31,LIGHT),(-9.73,15.82,CREAM),
         (-8.37,12.26,COPPER),(-6.74,11.,PINE),(-2.,13.42,HONEY),
         (3.41,13.42,SUN),(8.42,10.71,HONEY),(10.17,9.6,COPPER),
         (10.62,13.8,BRONZE),(12.71,15.48,GOLD),(13.37,14.58,LAGOON),
         (15.8,9.,JADE),(17.2,5.69,SEA),(20.4,2.81,COPPER),
         (23.74,1.94,LAGOON),(25.46,2.01,GOLD),(27.38,.21,PEARL)])
    lantern(f.offset(y=-24.61),2.94)
    for i in range(12):
        g=f.offset(yaw=i*pi/6)
        wire(g,[(0,-9.,13.),(0,-6.,12.52),(0,-1.5,14.05),(0,3.,14.08),
                (0,8.16,11.26),(0,12.69,15.45)], [.76,.44,.46,.46,.41,.81],
                [COPPER,TAN,LIGHT,CREAM],5)
        wire(g,[(0,12.63,15.51),(0,14.26,13.84),(0,16.14,9.26),
              (0,17.81,6.22),(0,20.66,2.96)],.26,GOLD)
        wire(g,[(0,-18.81,3.34),(0,-14.66,9.24),(0,-12.,13.78),(0,-10.45,16.29)],
              [.43,.59,.73,.31],[COPPER,LIGHT,GOLD])
        for s in [-1,1]:
            wire(g,[(0,-5.58,12.89),(s*2.61,-2.11,13.8),(s*3.57,1.6,13.3),
                    (s*2.46,5.16,12.42),(0,8.04,11.26)],.17,BRONZE)
        if i%2:
            wire(g,[(0,-13.61,9.77),(0,-9.86,17.),(0,-5.44,17.81),
                    (0,-1.06,15.8),(0,1.55,14.25)],.42,GOLD)
            lantern(g.offset(y=-10.71,z=17.13),1.39)
            # Curled leaf brackets embrace the pendant rim.
            for s in [-1,1]:
                wire(g,[(0,-9.81,17.),(s*1.35,-8.25,17.02),
                    (s*2.01,-7.47,16.58),(s*3.15,-7.17,15.69),
                    (s*3.53,-7.93,14.73),(s*2.64,-8.46,15.01)],.18,CREAM)
        else:
            petal(g,(0,-17.,6.22),(0,-10.73,15.21),(0,-1.13,17.63),
                  (4.3,0,0),(0,0,2.42),JADE,SEA)
            wire(g,[(0,-16.83,6.28),(0,-10.73,17.64),(0,-1.13,17.63)],
                 [.26,.32,.13],LIGHT)
    garland(f,14.91,-9.68,34,.91)


def leafwalk(f):
    def deck(x):
        return (x/50.)**2*5.-5.
    # Narrow bronze-capped slats follow the sag of the cables.
    for i in range(50):
        l,r = i*2.-50.,i*2.-48.06
        f.beam((l,deck(l)-.24),(r,deck(r)-.24),.44,0,7.08,
               CEDAR if i%3 else BRONZE,CREAM if i%3 else TAN)
    for s in [-1,1]:
        g = f.offset(z=s*3.19)
        for dy,thick,c in [(-.66,.41,CREAM),(-.22,.28,GOLD),(2.89,.21,LIGHT)]:
            wire(g,[(i,deck(i)+dy,0) for i in range(-50,51,5)],thick,c,5)
        for i in range(-50,51,5):
            x = float(i)
            anchor = x*.983 if abs(x)==50 else x
            pole = g.offset(x=anchor, y=deck(anchor))
            pole.lathe(5,(-.73,.23),[(.08,.38,BRONZE),(.72,.19,GOLD),
                      (2.62,.12,CREAM),(3.16,.29,GOLD),(3.58,.04,LIGHT)])
            if i%25==0:
                lantern(pole.offset(y=4.02),.93)
            if i==50:
                continue
            for sign in [-1,1]:
                xs=x+2.5
                wire(g,[(xs+sign*dx,deck(xs+sign*dx)+dy,0)
                    for dx,dy in [(0,.11),(.09,1.2),(.54,2.),(1.36,2.62),(2.47,2.91)]],
                    .111,GOLD,3)
            if i%10==0:
                for sign in [-1,1]:
                    xs=x+5
                    vane=g.offset(x=xs,y=deck(xs))
                    wire(vane,[(0,-3.42,0),(sign*2.71,-1.81,0),(sign*5,-.46,0)],
                         [.28,.38,.21],CREAM)
                    petal(vane,(0,-3.41,0),(sign*1.12,-1.64,0),(sign*2.83,-.33,0),
                          (.48,.36,0),(0,0,.32),TAN,LIGHT)
                lantern(g.offset(x=x+5,y=deck(x+5)-3.49),.71)


def orchid(f):
    # Woven passenger basket, braided rigging and a fluted translucent bud.
    f.lathe(16,(-20.25,.82),[(-19.62,3.34,GOLD),(-18.24,6.07,LAGOON),
           (-17.48,7.32,COPPER),(-16.74,7.32,JADE),(-16.41,7.8,GOLD),
           (-15.07,8.64,CEDAR),(-14.79,8.86,CREAM),(-14.56,8.73,LIGHT)])
    f.lathe(16,(-14.41,5.27),[(-12.33,5.2,HONEY),(-11.82,5.92,GOLD),
            (-10.57,3.4,SEA),(-10.08,.65,LIGHT)])
    f.lathe(16,(-7.41,1.61),[(-6.73,4.2,COPPER),(-2.4,8.71,ROSE),
           (4.65,10.68,BLUSH),(10.,10.19,PEARL),(16.,7.32,CREAM),
           (19.16,4.37,ROSE),(20.29,1.9,WINE),(21.14,.14,GOLD)])
    for k in range(8):
        g = f.offset(yaw=k*pi/4)
        wire(g,[(0,-17.9,6.76),(0,-15.,8.92),(0,-4.13,7.36),
              (0,3.61,11.45),(0,9.99,10.52),(0,15.78,7.83),
              (0,19.18,4.6),(0,20.93,.41)],.18,GOLD,4)
        # Thin convex petal sectors meet around a core of champagne silk.
        stations = [(-6.89,3.63,.11),(-3.39,8.96,.83),(.19,11.62,.96),
                    (6.12,12.39,1.),(11.06,11.51,.97),(15.56,9.47,.81),
                    (18.29,6.46,.58),(19.11,3.02,.12)]
        for i,(y,r,w) in enumerate(stations):
            row=[]
            for n in range(-4,5):
                fold = n/4.
                angle = fold*w*pi/8+pi/8
                outer = r-1.07*fold*fold
                row.append(g.v(sin(angle)*outer,y+.61*fold*fold,cos(angle)*outer))
            if i:
                colors = [WINE,ROSE,BLUSH,PEARL,CREAM,PEARL,BLUSH]
                for n in range(8):
                    edge = (n==0 or n==7)
                    face([old[n],old[n+1],row[n+1],row[n]],
                         ROSE if edge and i<4 else (BLUSH if edge else colors[i-1]))
            old=row
        h = g.offset(yaw=pi/8)
        wire(h,[(0,y,r+.09) for y,r,w in stations],.118,LIGHT)
        petal(h,(0,-6.29,4.),(0,-6.01,9.8),(0,-.63,13.42),
              (2.68,0,0),(0,-1.1,.5),SEA,JADE)
        wire(h,[(0,-6.29,4.),(0,-7.11,10.3),(0,-.63,13.42)],.16,LIGHT)
        g.lathe(6,(-18.,.12),[(-16.79,.43,GOLD),(-15.24,.19,COPPER),
              (-14.96,.37,LIGHT)],z=7.78)
        wire(g,[(0,-12.,5.52),(0,-14.64,8.73),(0,-17.82,7.74),
              (0,-18.37,5.91)],.13,COPPER)
        if k%2==0:
            lantern(g.offset(y=-17.12,z=7.85),1.25)
        else:
            wire(g,[(0,-5.24,8.93),(.51,-9.68,9.89),(1.16,-11.76,10.69)],
                 .12,GOLD)
            petal(g,(1.16,-11.76,10.69),(1.11,-13.42,10.99),(.72,-16.84,10.92),
                 (.51,0,0),(0,0,.33),WINE,ROSE)


def build(fn, materials, limit, margin):
    mesh.points.clear()
    mesh.faces.clear()
    mesh.colors.clear()
    fn(Frame())
    geo = bpy.data.meshes.new("Sunbell · "+fn.__name__)
    geo.from_pydata(mesh.points,[],mesh.faces)
    geo.update()
    assert not geo.validate(verbose=True)
    geo.calc_loop_triangles()
    assert min(t.area for t in geo.loop_triangles)>1.e-8
    obj=bpy.data.objects.new(geo.name,geo)
    bpy.context.collection.objects.link(obj)
    for m in materials:
        geo.materials.append(m)
    paint=geo.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,mesh.colors):
        poly.material_index=int(c in [HONEY,SUN])
        rgba=(*[v/255. for v in bytes.fromhex(c)],1.)
        for i in poly.loop_indices:
            paint.data[i].color_srgb=rgba
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=ART/(fn.__name__+".glb")
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",
             export_yup=True,use_selection=True,export_cameras=False,export_lights=False)=={"FINISHED"}
    result=audit(path)
    if fn is leafwalk:
        assert abs(result["min"][0]+50.)<.5 and abs(result["max"][0]-50.)<.5
        assert max(abs(result["min"][2]),result["max"][2])<4.1
        assert result["min"][1]<-7. and result["max"][1]<5.5
    elif fn is orchid:
        assert result["radius"]<14. and result["min"][1]<-19. and 20.<result["max"][1]<23.
    else:
        assert 17.<result["radius"]<20. and -30.<result["min"][1]<-23. and 26.<result["max"][1]<30.
    assert result["triangles"]<=limit,result
    obj.location.x=margin
    return result


if __name__=="__main__":
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=[mesh.paint("Sunbell · jade, bone, rose silk and brass"),
          mesh.paint("Sunbell · amber panes and oil lamps",(1.,.438,.072))]
    # Light can pass across both sides of the thin shell and flower petals.
    mats[0].use_backface_culling=False
    mats[0].node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.53
    rows=[build(fn,mats,limit,x) for fn,limit,x in
          [(bud,30000,-122.),(lanternhome,13000,-77.),(leafwalk,13000,0.),(orchid,13000,78.)]]
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"forest_homes.blend"))
    (QA/'glb-audit.json').write_text(json.dumps(rows,indent=2),encoding="utf-8")
    print("PASS",[(row["name"],row["triangles"],row["radius"]) for row in rows])
