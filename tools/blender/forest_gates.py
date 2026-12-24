"""The Bridge of Fans. Build via tools/world_tour_blender.ps1 -Model forest_gates.

The doorway is centred at the origin, in Godot metres. A rider approaching
from +Z travels at Y=22. The stream and attached lantern houses are separate.
"""
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
import json
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geom
from frost_village import Frame, face, join

ART = geom.ROOT / "godot/art/forest"
QA = geom.ROOT / "artifacts/grand-prix/world-tour/qa/forest_gates"
R = Random(791652)
UP, EAST, SOUTH = V((0, 1, 0)), V((1, 0, 0)), V((0, 0, 1))
INK, BARK, GREY, OAK, FIBRE = "42213A", "582733", "654338", "81402C", "AD6442"
WOOD = [GREY, BARK, OAK, FIBRE, OAK, GREY, INK, BARK, OAK, FIBRE, OAK]
FIR, FERN, MOSS, LIME, YELLOW = "134436", "276339", "63952D", "95BF31", "D1D847"
IVORY, MILK, HORN, ROSE = "FFF0C8", "FFFBEF", "DEA771", "BE7853"
INKGOLD, BRASS, GOLD, SUN, LIGHT = "843916", "CE7B24", "FBBD43", "FFE994", "FFE9A5"
LILAC = ["774284", "AE5AB2", "CC7BCD", "F6C2FA", "FFDEFF"]
F = Frame()
SMOOTH = []


def vert(p):
    return F.v(*p)


def spline(control, steps):
    a, b, c, d = map(V, control)
    return [a*((1-t)**3)+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3
            for t in (i/steps for i in range(steps+1))]


def vine(line, radii, pigment, n=6, flutes=0., smooth=True):
    """Transport the section along a bending stem without a pole seam."""
    line = list(map(V, line))
    if isinstance(radii, (int, float)):
        radii = [radii]*len(line)
    first = len(geom.faces)
    u = SOUTH if abs((line[1]-line[0]).normalized().z)<.89 else UP
    for i, (p, r) in enumerate(zip(line, radii)):
        axis = (line[min(len(line)-1, i+1)]-line[max(0, i-1)]).normalized()
        v = axis.cross(u).normalized()
        u = v.cross(axis).normalized()
        new = []
        for j in range(n):
            a = j*tau/n
            f = r*(1.+flutes*cos(3*a+.56*i)+.44*flutes*sin(5*a-.81*i))
            new.append(vert(p+f*(u*cos(a)+v*sin(a))))
        if i:
            join(ring, new, pigment)
        else:
            face(new[::-1], pigment[0] if isinstance(pigment, list) else pigment)
        ring = new
    face(ring, pigment[-1] if isinstance(pigment, list) else pigment)
    if smooth:
        SMOOTH.append((first+1, len(geom.faces)-1))


def bough(a, b, c, d, size, end, paint=WOOD, steps=11, n=10):
    line = spline([a,b,c,d], steps)
    vine(line, [size+(end-size)*i/steps for i in range(steps+1)], paint, n, .115)
    return line


def blade(p, tip, width, tint, vein, up=UP):
    direction = (tip-p).normalized()
    side = direction.cross(up).normalized()
    normal = side.cross(direction).normalized()
    mid = p.lerp(tip,.43)+normal*width*.21
    a,b,c,d,e = map(vert,(p, mid-side*width, tip, mid+side*width, mid+normal*width*.41))
    face([a,e,b], tint)
    face([b,e,c], vein)
    face([c,e,d], tint)
    face([d,e,a], vein)
    face([a,b,c,d], tint)


def leaves(p, width, count, pale=False):
    a = R.random()*tau
    bright = [MOSS,LIME,YELLOW] if pale else [FERN,MOSS,LIME]
    for i in range(count):
        a += 2.4
        d = V((sin(a), R.uniform(-.65, .64), cos(a)))*width*R.uniform(.58,1.16)
        blade(p,p+d,width*R.uniform(.15,.32),R.choice(bright[:2]),R.choice(bright[1:]))


def crown(p, size, level):
    """Mounded, scalloped deciduous crowns with many unequal lobes."""
    tints = [FIR, FERN, MOSS, LIME, YELLOW, "E9DF69"]
    base = max(0, min(level,2))
    start = vert(p-UP*size*.45)
    length = R.uniform(1.06,1.47)
    phase = R.random()*tau
    for k, (y,rad) in enumerate([(-.23,.78),(.02,1.),(.28,.79),(.43,.45)]):
        new=[]
        for j in range(11):
            a=j*tau/11+phase+.13*k
            q=rad*(1.+.12*sin(a*4.)+.05*cos(a*6.)+R.uniform(-.085,.085))
            s=p+size*V((length*q*sin(a),y+R.uniform(-.067,.067),q*cos(a)))
            new.append(vert(s))
        if k:
            join(ring,new,[tints[base+k-R.randrange(2)] for j in range(11)])
        else:
            for j in range(11):
                face([new[j],new[j-1],start],tints[base])
        ring=new
    tip = vert(p+UP*size*.50)
    for j in range(11):
        face([ring[j-1],ring[j],tip],tints[base+3])


def wisteria(p, size, petals=9):
    end = p+V((.15,-size,.41))
    vine([p,end], [.115,.034], FERN, 4)
    for i in range(petals):
        a = .3+2.4*i
        f = (i+.36)/petals
        q = p.lerp(end,f)
        tint = min(3,int(f*3)+R.randrange(2))
        radius = size*(.17-.125*f)
        q += V((sin(a),0,cos(a)))*radius*.37
        ring = [vert(q+V((sin(a+j*pi*.5),-.27,cos(a+j*pi*.5)))*radius) for j in range(4)]
        top = vert(q+UP*radius*.67)
        tip = vert(q-UP*radius*1.46)
        for j in range(4):
            face([ring[j-1],ring[j],top], LILAC[tint+1])
            face([ring[j],ring[j-1],tip], LILAC[tint])


def drape(p, r, n):
    for i in range(n):
        a = i*tau/n
        point = p+V((r*sin(a),R.uniform(-1.,1.),r*.48*cos(a)))
        leaves(point,r*.87,6)
        wisteria(point,r*R.uniform(1.36,3.25))


def tree(side):
    base = V((-111 if side<0 else 110,0,0))
    phase = .9 if side<0 else 2.6
    def pivot(h):
        return base+V((7.*sin(h*.034+phase)-5.*sin(phase), h,
                        6.*cos(phase+.07+h*.021)+.032*h))

    def surface(h, r, a):
        theta = a+h*.004+sin(h*.05+a*3.)*.039
        d = .084*sin(a*6.-h*.016)+.098*sin(a*14.+phase+h*.024)+.037*cos(a*27.-h*.031)
        return pivot(h)+V((sin(theta),0,cos(theta)))*(1.+d)*r

    levels = [(-9,44),(1,43),(8,40),(17,37),(29,34),(39,32),(52,31),(64,30),
              (74,30),(87,29),(103,28),(115,26),(127,24),(142,21),(156,17),
              (169,13),(185,8),(195,3)]
    for k,(h,r) in enumerate(levels):
        new = [vert(surface(h,r,j*tau/64)) for j in range(64)]
        if k:
            shades = []
            for j in range(64):
                stain = cos((j-.5)*tau/64*14+phase+h*.024)
                shade = min(4,max(0,int(stain*1.75+2.7+R.uniform(-.64,.64))))
                shades.append([INK,BARK,GREY,OAK,FIBRE][shade])
            join(ring, new, shades)
        else:
            face(new[::-1], INK)
        ring = new
    face(ring,GREY)
    for j in range(18):
        a = j*tau/18+phase
        start = R.randrange(4)
        stop = R.randrange(10,18)
        spine = [surface(h,r,a) for h,r in levels[start:stop]]
        size = R.uniform(.69,2.7)
        vine(spine, [size*(1.-i/len(spine))+.12 for i in range(len(spine))],
             [GREY,OAK,FIBRE,OAK,INK,BARK],6,.14)
        if j%4==0:
            for p in spine[1::2]:
                leaves(p, R.uniform(2.2,5.5),7)

    # The creeping buttresses stay clear of the central navigation corridor.
    for j in range(12):
        a = tau*j/12+.06*side
        radial = V((sin(a),0,cos(a)))
        offset = V((cos(a),0,-sin(a)))
        reach = R.uniform(51.,78.) if radial.x*side>-.54 else 55.
        start = pivot(R.uniform(31.,68.))+radial*19.
        toe = base+radial*reach+offset*R.uniform(-6.,6.)-UP*8.
        toe.x = side*max(53.,abs(toe.x))
        root = bough(start,pivot(13.)+radial*29.+offset*7.,
                     base+radial*42.+UP*8.-offset*6.,toe,12.,3.4,n=12)
        moss = [p+UP*(6.8-i*.22)+radial*(5.4-i*.30) for i,p in enumerate(root[3:-1])]
        vine(moss,[1.5,2.,2.3,2.1,2.2,1.7,1.1,.2], [FIR,FERN,MOSS,MOSS,FERN],6,.18)
        for p in moss[::3]:
            leaves(p,5.,9,True)

    # A thick lateral branch ties the separate lantern house to the host trunk.
    perch = bough(pivot(29),V((111*side,51,20)),V((98*side,45,35)),
                  V((76*side,49,35)),7.9,3.2)
    drape(perch[7]+UP*4.,4.85,7)
    for j in range(9):
        a = j*tau/9+phase
        radial = V((sin(a),0,cos(a)))
        bent = V((cos(a),0,-sin(a)))
        h = 87.+10.0*j+side*3.2
        tip = pivot(h+41.)+radial*R.uniform(58.,94.)+bent*8.
        b = bough(pivot(h),pivot(h+42.)+radial*25.,tip-UP*34.-bent*19.,tip,
                  11.6-j*.68,2.2,n=11)
        for d in [-1.,1.]:
            parent=b[7 if d>0 else 5]
            q = parent+UP*R.uniform(19.,30.)+bent*d*R.uniform(15.,24.)+radial*17.
            bough(parent,parent+radial*13.,q-bent*d*13.,q,4.16,.65,steps=7,n=7)
            crown(q, R.uniform(16.,23.),int(j>3))
        crown(tip,31.,1)
        for k in range(4):
            crown(tip+radial*R.uniform(-20.,21.)+bent*(13*k-20.)+UP*R.uniform(0.,11.),
                  R.uniform(9.,17.),R.choice([1,2]))
        for q in b[5:10:2]:
            leaves(q,10.,10)
    crown(pivot(189),47.,1)


def road(x):
    return 75.55-18.7*(x/91.)**2+.83*cos(.142*x)


def spine(x):
    return 70.9-35.*(abs(x)/85.)**2.95


def lamp(x,y,z,scale):
    # Seed pod pierced by four intertwining ribs and a curled bronze calyx.
    f = F.offset(x,y,z)
    def lathe(levels):
        (low,r),*tail = levels
        f.lathe(10,(low*scale,r*scale),[(h*scale,b*scale,c) for h,b,c in tail])
    lathe([(-1.45,.86),(-.44,.34,INKGOLD),(.04,1.10,BRASS),(.36,.89,GOLD),
           (1.63,.30,INKGOLD),(2.18,.88,BRASS),(2.57,.82,GOLD)])
    lathe([(2.17,.25),(2.75,.95,LIGHT),(3.48,1.24,LIGHT),(4.44,.91,LIGHT),
           (5.95,.07,LIGHT)])
    for a in [0,pi*.5,pi,pi*1.5]:
        vine([V((x,y,z))+V((r*sin(a+.13*h),h,r*cos(a+.13*h)))*scale for r,h in
              [(.43,1.7),(1.21,2.52),(1.51,3.47),(1.19,4.47),(.30,5.79),(.05,6.45)]],
             [scale*b for b in [.24,.19,.14,.13,.16,.07]],BRASS,5)


def fan(x,y,z,r,normal,centre=False):
    """Scalloped leaves with convex faces, raised golden veins and a long petiole."""
    foot = V((x,y,z))
    def ray(a,f,depth=0.):
        return foot+r*V((1.22*f*sin(a),f*cos(a),normal*(depth+.15*sin(f*pi))))
    n = 9 if centre else 5
    count = n*4
    top = []
    for j in range(count+1):
        a = (j/count-.5)*2.22
        edge = 1.-.077*cos(pi*.5*j)-.11*(j/count*2.-1.)**4
        top.append((a,edge))
    base = vert(foot)
    mid = [vert(ray(a,.48)) for a,t in top]
    rim = [vert(ray(a,f)) for a,f in top]
    for j in range(count):
        inner = [base,mid[j+1],mid[j]]
        outer = [mid[j],mid[j+1],rim[j+1],rim[j]]
        face(inner if normal>0 else inner[::-1], IVORY if j%4<2 else HORN)
        face(outer if normal>0 else outer[::-1], MILK if j%4<2 else IVORY)
    vine([ray(a,f) for a,f in top],r*.018,BRASS,5)
    for a,t in top[::4]:
        vine([ray(a,f,.013) for f in [.04,.29,.48,.71,t]],
             [r*b for b in [.044,.026,.018,.014,.009]],GOLD,5)


def arcade(sign):
    z = 7.4*sign
    sections = [i*90./48. for i in range(-48,49)]
    for line,dy,r,color,dz in [(road,.0,.62,IVORY,0.),(road,-.73,.19,GOLD,.35),
                                (road,-1.7,.48,HORN,.17),(road,-2.,.28,IVORY,.35),
                                (road,5.96,.40,BRASS,0.),(road,6.25,.22,GOLD,0.),
                                (spine,0.,1.18,IVORY,.1),(spine,-.85,.36,GOLD,.65)]:
        vine([(x,line(x)+dy,z+dz*sign) for x in sections],r,color)
    for j in range(-6,6):
        x = (j+.5)*13.
        # Open brass filigree leaves negative space between successive fans.
        for side in [-1.,1.]:
            curve = [V((x+side*u,road(x+side*u)+y,z)) for u,y in
                     [(0,.1),(.78,2.3),(1.4,3.94),(2.98,5.2),(4.7,5.31),
                      (5.7,4.28),(5.74,2.68),(4.65,2.15),(3.89,2.76),(4.18,3.36)]]
            vine(curve,.21,BRASS,5)
            blade(curve[7],curve[4],.43,FERN,MOSS,SOUTH)
        if j%2:
            fan(x,road(x)+.1,z+.37*sign,5.,sign)
        if abs(x)>21:
            for direction in [-1.,1.]:
                stem=x+4.7*direction
                vine(spline([(x,spine(x),z),(x,spine(x)+1.4,z),
                             (stem,road(stem)-3.21,z),(stem,road(stem)-1.52,z)],7),
                     [.46,.37,.32,.32,.31,.39,.54,.72],HORN,5)
    for x in [-78,-52,-26,0,26,52,78]:
        vine([(x,road(x)+y,z) for y in [-1.,.45,1.,4.89,5.93]],
             [1.35,.97,.49,.35,.7],[GOLD,IVORY,HORN,IVORY],8)
        if x and (not x%52 or abs(x)==26):
            lamp(x,road(x)+6.,z,.86 if abs(x)==26 else 1.13)
    fan(0.,67.1,z+1.1*sign,14.2,sign,True)
    for side in [-1.,1.]:
        x=side*78.
        drape(V((x,road(x)+.85,z+sign*3.2)),4.23,7)
        # Buttresses curl from the bole into the lower arch.
        a = V((side*99,14.,z))
        c = V((side*58,spine(58.),z))
        vine(spline([a,(side*69,20,z),(side*81,46,z),c],16),
             [2.3-.09*j for j in range(17)],[HORN,IVORY,ROSE,GOLD,IVORY],7)
        x=side*53.
        t=V((x,road(x),z))
        for j in range(4):
            wisteria(t+V((j*1.6,-.45,sign*1.4)),R.uniform(4.8,9.))
            leaves(t+V((j*1.6,.23,sign*1.4)),2.25,6,True)


def bridge():
    for i in range(-45,45):
        a,b = i*2.,(i+1)*2.
        y,w = road(a),road(b)
        F.prism([(a,y),(b,w),(b,w-1.76),(a,y-1.76)],-7.4,7.4,
                HORN,IVORY if not i%2 else HORN)
    # The flying camera can see beneath the deck. Link each pair of ribs
    # with a gilded almond-shaped coffer rather than leaving a bare slab.
    for i in range(-6,6):
        x = (i+.5)*13.
        for side in [-1.,1.]:
            path=[]
            for k in range(11):
                u=x+(k-5)*1.30
                path.append((u,road(u)-2.16,side*4.82*sin(pi*k/10)))
            vine(path,.36,[BRASS,GOLD,SUN,GOLD],5)
        F.offset(x=x,y=road(x),z=0).lathe(8,(-3.22,.28),[(-2.82,1.4,LIGHT),
              (-2.42,1.79,GOLD),(-2.12,1.85,INKGOLD),(-1.62,2.23,HORN)])
    for i in range(-6,7):
        x=i*13.
        F.box(x,spine(x),0,1.69,1.66,15.,ROSE,HORN)
        for side in [-1.,1.]:
            vine(spline([(x,spine(x),side*7.),(x,spine(x)+1.8,side*4.),
                         (x,road(x)-1.5,side*5.),(x,road(x)-1.3,0.)],7),.52,GOLD)
    for side in [-1.,1.]:
        arcade(side)
        F.offset(z=side*8.2).lathe(10,(63.3,.072),[(65.,.69,LIGHT),(66.4,.75,GOLD),
                                                   (67.2,.42,BRASS),(69.8,2.,HORN)])


def verify(path):
    report=geom.inspect_glb(path,145000,2)
    blob=path.read_bytes()
    n=struct.unpack_from("<I",blob,12)[0]
    meta=json.loads(blob[20:20+n])
    def stream(a):
        attribute=meta["accessors"][a]
        view=meta["bufferViews"][attribute["bufferView"]]
        fmt=struct.Struct("<"+{"SCALAR":"","VEC3":"3"}[attribute["type"]]+
                          {5126:"f",5123:"H",5125:"I",5121:"B"}[attribute["componentType"]])
        for i in range(attribute["count"]):
            j=28+n+view.get("byteOffset",0)+attribute.get("byteOffset",0)
            yield fmt.unpack_from(blob,j+i*view.get("byteStride",fmt.size))
    lowest=999.
    reach=999.
    for part in meta["meshes"][0]["primitives"]:
        positions=list(stream(part["attributes"]["POSITION"]))
        index=stream(part["indices"])
        for ia,ib,ic in zip(index,index,index):
            tri=[positions[q[0]] for q in (ia,ib,ic)]
            low=min(p[1] for p in tri)
            left=min(p[0] for p in tri)
            right=max(p[0] for p in tri)
            if left<=42. and right>=-42.:
                lowest=min(lowest,low)
            if low<53.:
                reach=min(reach,max(left,-right))
    assert lowest>=62.,lowest
    assert reach>=45.,reach
    report.update(lowest_above_centre_84m=round(lowest,3),free_half_span_below_53m=round(reach,3))
    return report


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    tree(-1)
    tree(1)
    bridge()
    mesh=bpy.data.meshes.new("Heartwood and enamel")
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    print("Triangles",len(mesh.loop_triangles),flush=True)
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    obj=bpy.data.objects.new("Foyer - Bridge of Fans",mesh)
    bpy.context.collection.objects.link(obj)
    mesh.materials.append(geom.paint("Walnut bark, bone and gold"))
    mesh.materials.append(geom.paint("Liquid amber", (1.,.53,.115)))
    for start,end in SMOOTH:
        for i in range(start,end):
            mesh.polygons[i].use_smooth=True
    palette=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(mesh.polygons,geom.colors):
        if c==LIGHT:
            poly.material_index=1
        rgba=(*[v/255. for v in bytes.fromhex(c)],1.)
        for index in poly.loop_indices:
            palette.data[index].color_srgb=rgba
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=ART/"foyer.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                     use_selection=True,export_cameras=False,
                                     export_lights=False)=={"FINISHED"}
    report=verify(path)
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"forest_gates.blend"))
    print("PASS",report,flush=True)


if __name__=="__main__":
    build()
