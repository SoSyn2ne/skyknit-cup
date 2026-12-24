"""Wildflowers, spore lanterns and toadstool inn for the Elf Forest.
Game dimensions are in metres, +Y up, +Z toward camera. The smaller
blooming plants, gills and wings use folded two-sided painted surfaces.
Build with tools/world_tour_blender.ps1 -Model forest_lilies.
"""
from math import sin, cos, tau, pi, hypot, sqrt
from pathlib import Path
from random import Random
import json
import struct
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import frost_village as geom
from frost_village import Frame, face, join, HONEY, SUN

ART = geom.ROOT / "godot/art/forest"
QA = geom.ROOT / "artifacts/grand-prix/world-tour/qa/forest_lilies"
rng = Random(88363)
INK, GILT, BARK = "431D32", "F9AD38", "84402A"
SHADOW, LEAF, MOSS, LIME, PEACH = "094A49", "3B9C3E", "80BC2C", "DCF448", "FFF291"


def ring(f, n, y, r, phase=0.):
    return [f.v(r*sin(i*tau/n+phase), y, r*cos(i*tau/n+phase)) for i in range(n)]


def strip(a, b, c, d):
    """Four vertex gradients along a strip of petals, gills or bark."""
    for i in range(1, len(a)):
        face([a[i-1], a[i], b[i], b[i-1]], (c, c, d, d))


def petal(f, length, high, half, bow, hues):
    # Base, shoulder, heart and recurved tip. Cupped around the centre vein.
    root = f.v(0, 0, 0)
    a, b, c = hues
    last = None
    for t, width in [(.30,.72),(.63,1.),(.84,.61)]:
        middle = high*t+bow*sin(pi*t)
        rib = [f.v(side*width*half, middle+abs(side)*half*.36*width, t*length)
               for side in [-1,0,1]]
        if last is None:
            for i in [0,1]:
                face([root,rib[i],rib[i+1]], (a,b,b))
        else:
            strip(last,rib,b,c if t>.7 else b)
        last = rib
    tip = f.v(0,high,length)
    for i in [0,1]:
        face([last[i],last[i+1],tip], (c,b,c))


def blade(f, length, high, w, hues):
    a, b, c = hues
    base, ridge, tip = f.v(0,0,0), f.v(0,high*.56+w*.54,length*.49), f.v(0,high,length)
    for s in [-1,1]:
        shoulder = f.v(s*w,high*.54,length*.41)
        face([base,shoulder,ridge], (a,b,c))
        face([ridge,shoulder,tip], (c,b,c))


def lily(f):
    # A notched lilypad, sculpted rim and bright raised venation.
    angles = [.205+i*(tau-.36)/26 for i in range(27)]
    def disc(a, t, up=0):
        r = t*(6.83+.17*cos(5*a)+.21*sin(7*a))
        return f.v(r*sin(a), .15+t**4*(.36+.15*sin(9*a)) + up, r*cos(a)*.955-1.1)
    rows = [[disc(a,t) for a in angles] for t in [.075,.78,1.]]
    strip(rows[0],rows[1],SHADOW,"21A657")
    strip(rows[1],rows[2],"21A657","B6CE34")
    for a in angles[::2]:
        face([disc(a-.016,.35,.035), disc(a+.016,.35,.035), disc(a,.93,.12)], "85E679")
    root = f.offset(z=-1.,y=.38)
    for count, reach, high, width, arch, base, mid, end in [
        (12,5.0,1.54,1.18,-.42,"A40A52","FF3972","FFB6C0"),
        (10,3.66,3.16,1.06,-.7,"C10B61","FF669C","FFE6EB"),
        (7,2.41,4.55,.92,-1.14,"EA1469","FF9CAF","FFF3D6"),
        (5,1.03,5.3,.68,-.34,"B60562","FF5F9B","FFEEF1")]:
        for i in range(count):
            g = root.offset(y=.18, yaw=i*tau/count+reach*.45)
            petal(g, reach*rng.uniform(.9,1.04), high*rng.uniform(.93,1.07), width, arch, (base,mid,end))
    root.lathe(9,(.1,.46),[(1.1,.8,"EF7231"),(2.72,.39,PEACH)])
    for i in range(14):
        g = root.offset(yaw=tau*i/14)
        blade(g.offset(y=1.,z=.36),1.2,rng.uniform(2.3,3.5),.17,("F44F09","FFC14C","FFFFB8"))


def chanterelle(f):
    for x, z, h, radius, n, yaw in [(-1.8,-1.2,12.6,5.3,24,.4),(2.8,1.2,8.9,4.2,18,2.6),(-3.3,3.,6.1,2.7,12,-1.2)]:
        g = f.offset(x=x,z=z,yaw=yaw)
        def rim(t, a):
            r = radius*(1+.084*sin(a*4.6+.7)+.12*cos(3*a)+.044*cos(9*a))
            rr = r*t
            y = h*(.59+.41*t**.82)+t*t*radius*(.14*sin(a*3.0)+.062*cos(7*a)+.053*sin(5*a))
            return (sin(a)*rr,y,cos(a)*rr+h*.1)
        angles = [i*tau/n for i in range(n)]
        a = ring(g,n,-.8,radius*.245)
        b = ring(g.offset(z=h*.065),n,h*.42,radius*.22)
        c = [g.v(*rim(.27,t)) for t in angles]
        d = [g.v(*rim(.63,t)) for t in angles]
        e = [g.v(*rim(1.,t)) for t in angles]
        lip = [g.v(u,y+.27,v) for u,y,v in (rim(.975,t) for t in angles)]
        inside = [g.v(u,y+.30,v) for u,y,v in (rim(.62,t) for t in angles)]
        centre = g.v(0,h*.637,h*.1)
        join(a,b,("F0CE83","F8B14E","F3BC58"))
        join(b,c,("EB6C16","FB9B1C"))
        join(c,d,("E45013","FF8023","F47317"))
        join(d,e,("EF6B1E","E44C12","FE8523"))
        join(e,lip,"FFEA7B")
        join(lip,inside,"FD941E")
        for i,t in enumerate(angles):
            face([inside[i-1],inside[i],centre], ("FF9D1B","FF9825","CA3706"))
            # Underside ridges continue down the stem.
            u,y,v = rim(.62,t)
            tip = g.v(u*1.06,y-h*.081,v+.02)
            face([b[i],tip,e[i]],("FFC345","FFF194","FFC72D"))
            face([tip,b[i],e[i-1]],"F79832")


def fern(f):
    for k in range(9):
        g = f.offset(y=-.15, yaw=k*2.4)
        h = 4.86 - .14*k
        l = 2.55 + .59*k
        def at(t):
            return h*(1.91*t-.96*t*t)+.98*sin(t*pi)-.27*k*t*t, l*(.83*t+.17*t*t)
        prev = None
        for i in range(9):
            t = i/8.
            y,z = at(t)
            w = .091-.055*t
            span = [g.v(-w,y,z),g.v(w,y,z)]
            if prev: strip(prev,span,LEAF,LIME)
            prev=span
            if not i or i==8: continue
            for s in [-1,1]:
                length = (.39+.98*sin(pi*t))*(1.-.31*t)
                blade(g.offset(y=y,z=z,yaw=s*(1.33-.72*t)),length,(.95-t)*.49,.23*length,
                      (SHADOW, LEAF if i<5 else MOSS,LIME if i<7 else PEACH))
        y,z = at(.84)
        blade(g.offset(y=y,z=z),1.,.19,.21,(LEAF,LIME,PEACH))


def foxglove(f):
    # Offset spirals of drooping tubular flowers with an open bell and spotted throats.
    for x,z,h,count,yaw,hues in [
        (-1.45,-.4,12.,7,1.8,("602A9C","A738DE","F5B6FE")),
        (.16,-.44,14.8,9,.35,("920239","EF0861","FF9AC4")),
        (1.78,1.,9.78,6,-.6,("F98277","FFDEC8","FFFFED"))]:
        g = f.offset(x=x,z=z,yaw=yaw)
        def bud(t):
            return g.offset(x=.51*sin(3*t), y=h*t,z=1.33*t*t*t)
        line = [ring(bud(t),4,0.,.194-.11*t) for t in [-.052,.38,.67,.88,1.]]
        for a,b in zip(line,line[1:]): join(a,b,LEAF)
        for i in range(count):
            t = .4+.575*i/(count-1)
            r = 1.17-.06*i
            sp = bud(t).offset(yaw=(i%2)*2.97+i*.59)
            def lip(d, y, w, apron=False):
                return [sp.v(r*w*sin(a), r*(y+w*cos(a)),r*(d + (.18*cos(3*a)-.21*cos(a) if apron else 0)))
                        for a in [k*tau/6 for k in range(6)]]
            a=lip(0,0,.18)
            b=lip(.83,-.03,.5)
            c=lip(1.48,-.51,.59,True)
            join(a,b,hues[1])
            join(b,c,(hues[1],hues[2],hues[1]))
            throat=sp.v(0,-.17*r,.61*r)
            for j in range(6):
                face([b[j-1],b[j],throat],(hues[2],hues[2],hues[0]))
            for u in [-.16,.17]:
                face([sp.v((u-.09)*r,-.657*r,r),sp.v((u+.09)*r,-.657*r,r),sp.v(u*r,-.825*r,r*1.18)],hues[0])
        for i in range(8):
            petal(g.offset(y=.11*i,yaw=i*2.43),3.62-.25*i,1.3+.43*i,.62,.74,
                  ("4F1037","A72359","F47672") if i<5 else ("172D39","397D4F","99D346"))



def stone(f):
    # Broken slate and moss cling to the river edge, dark below the waterline.
    for x,z,w,h,yaw in [(-1.16,-1.1,4.3,4.45,.5),(2.3,.2,3.43,2.9,1.6),
                       (-2.38,3.22,2.0,2.38,.87),(4.12,-2.4,1.94,1.48,.32),(.62,4.31,1.9,1.12,-.3)]:
        g=f.offset(x=x,z=z,yaw=yaw)
        n=11
        section=[(rng.uniform(.88,1.07)*sin(i*tau/n),rng.uniform(.72,1.)*cos(i*tau/n))
                 for i in range(n)]
        last=None
        for t,r,c in [(-.41,.78,None),(.17,1.,("172438","162936","18323B")),
                      (.69,.83,("45505E","4C6162","3F525F","433D50")),
                      (.87,.69,("264D28","51702F","829034","617A2F")),
                      (.991,.43,("729723","8CBB25","688D32","D7D843"))]:
            pts=[g.v(w*(u*r-.17*t),h*(t+rng.uniform(-.053,.053)),w*(v*r+.16*t)) for u,v in section]
            if last: join(last,pts,c)
            last=pts
        face(last,"ADF035")
        for i in range(5):
            blade(g.offset(x=.3,y=h*.901,z=.31,yaw=i*2.6),.58,.89-.087*i,.14,(LEAF,LIME,PEACH))


def agaric(f):
    # A warm apricot fly-agaric with a fluted lantern gallery beneath the cap.
    def stalk(y):
        return f.offset(x=1.19*sin(.12*y), y=y,z=-.042*y)
    rings=[(-3.,11.8),(1.,10.8),(3.4,9.18),(11.,8.03),(16.,6.84),
           (20.7,6.3),(22.1,10.4),(25.,8.),(27.,6.22),(33.,6.03),(36.1,7.11)]
    prev=None
    tints=[INK,"99714F","CE8754","ECAE79","FFCC96","FFDEA6","C07A39","FFF1CF","FF9454","FDD4A1","C05D36"]
    for i,(y,r) in enumerate(rings):
        rim=ring(stalk(y),32,0.,r)
        if prev: strip(prev+[prev[0]],rim+[rim[0]],tints[i-1],tints[i])
        prev=rim
    # Wide amber gills with pleats, concentric strata and a serrated blond rim.
    base=stalk(36.)
    n=96
    def cap(a,t,dy=0):
        r=t*(28.35+1.08*sin(4*a)+.47*cos(7*a))
        y=21.8*sqrt(max(1.-t*t,0)) + t*(sin(3*a)*1.19+.82*cos(a)) + .49*cos(7*a)*t*t
        return base.v(r*sin(a),y+dy,r*cos(a))
    a=ring(base,n,-1.3,6.65)
    b=ring(base,n,-2.3,15.)
    rim=[cap(k*tau/n,1.,-.41) for k in range(n)]
    join(a,b,("DE7134","FFEC9E","F4A352"))
    join(b,rim,("FFAD49","C35322","FB8B30"))
    for i in range(n):
        angle=(i-.5)*tau/n
        folds=[base.v(r*sin(angle),y,r*cos(angle)) for r,y in [(8.2,-2.61),(16.2,-4.31),(24.11,-2.78)]]
        for offset, colors in [(0,("AF3B17","CA5520","D07223","EE9A2B")),
                               (-1,("F9AC30","FFDC7F","FFEB99","FFF3BD"))]:
            a0,b0,r0 = a[i+offset],b[i+offset],rim[i+offset]
            face([a0,folds[0],folds[1],b0],colors)
            face([b0,folds[1],folds[2],r0],colors)
    c = [cap(k*tau/n,1.,.4) for k in range(n)]
    join(rim,c,"FFED9F")
    previous="FFD150"
    for t,color in [(.994,"FF861B"),(.968,"FE5C13"),(.918,"EC4115"),(.818,"D92C17"),
                    (.70,"E93626"),(.55,"EF4D20"),(.39,"FB6126"),(.202,"FF9834"),(.034,"FFAF49")]:
        d=[cap(k*tau/n,t) for k in range(n)]
        strip(c+[c[0]],d+[d[0]],previous,color)
        previous=color
        c=d
    face(c,"FFC647")
    # Spots ride the curved surface. Lighter raised centers produce a sculpted edge.
    for count,t,w,phase in [(19,.927,.040,0),(15,.805,.05,.18),(12,.65,.073,.49),
                            (10,.476,.063,-1.5),(6,.28,.086,.68),(3,.125,.043,.35)]:
        for i in range(count):
            a=tau*i/count+phase+rng.uniform(-.05,.05)
            size=w*rng.uniform(.58,1.26)
            rad=t+rng.uniform(-.021,.021)
            centre=cap(a,rad,.52)
            circle=[cap(a+size*cos(k*tau/9)/rad,rad+size*sin(k*tau/9)*sqrt(1-rad*rad),.167)
                    for k in range(9)]
            for k in range(9):
                face([centre,circle[k-1],circle[k]],("FFFADE","FFC265","FFDD8C"))
    # Upper gallery, carved lintels and honey light.
    g=stalk(24.6)
    g.lathe(36,(-.91,9.51),[(-.63,10.66,BARK),(-.48,10.72,GILT),(0.,10.62,BARK)])
    for yy in [1.3,2.8]:
        for i in range(24):
            a=i*tau/24
            q=g.offset(x=10.1*sin(a),y=yy,z=10.1*cos(a),yaw=a)
            q.box(0,0,0,2.7,.245,.22,GILT if yy>2 else BARK)
            if yy>2: q.box(0,-1.39,0,.3,2.94,.33,BARK)
    for level,count,radius,height in [(10.,7,8.76,2.52),(29.,9,6.66,1.72)]:
        for i in range(count):
            if level==10. and not i: continue
            a=i*tau/count
            gf=stalk(level).offset(yaw=a)
            q=gf.offset(z=radius)
            def ellipse(r,z):
                return [q.v(r*sin(k*tau/16),1.15*r*cos(k*tau/16),z) for k in range(16)]
            old=ellipse(height*1.08,-2.1)
            for size,z,tint in [(1.04,0.,INK),(.95,.21,GILT),(.83,.17,BARK),(.76,.11,GILT)]:
                new=ellipse(height*size,z)
                join(old,new,tint)
                old=new
            face(old,HONEY)
            q.box(0,0,.24,.17,1.89*height,.16,BARK)
            q.box(0,.0,.25,1.56*height,.18,.17,BARK)
            q.box(0,-1.13*height,.0,2.35*height,.37,1.12,"AD4D24",INK)
    # Rounded door tucked beneath eaves, stone steps and giant brass latch.
    gate=f.offset(z=10.1)
    outline=[(-3.2,-1.48),(-3.2,6.31),(-2.6,8.13),(-1.5,9.62),(0,10.59),
             (1.5,9.62),(2.6,8.13),(3.2,6.31),(3.2,-1.48)]
    gate.prism(outline,-3.7,.27,INK,BARK)
    gate.prism([(x*.84,y*.95) for x,y in outline],.27,.48,"86331E",GILT)
    for col in range(-3,4):
        h=8.7-abs(col)*.56
        gate.box(.73*col,h/2,.57,.65,h,.14,"A34825" if col%2 else "AF542F")
    for y in [2.4,5.7]: gate.box(0,y,.7,5.1,.27,.37,GILT)
    gate.box(1.58,3.92,.86,.78,.81,.49,GILT)
    for i in range(4):
        gate.box(0,.83-.44*i,1.4+i*1.23,7.+i*.83,.79,1.69,"787263","49433E")
    for i in range(15):
        a=tau*(i+1)/16
        q=f.offset(yaw=a).offset(z=8.72)
        for j in range(4):
            blade(q.offset(yaw=2.41*j),4.63,6.6-j*.86,1.36,(SHADOW,LEAF,LIME))
        q.lathe(7,(.6,.2),[(3.2,.32,BARK),(4.,.95,BARK),(5.07,.79,SUN),(5.87,.07,GILT)])


def fae(f):
    # A luminous seed with a quartet of iridescent, gold-veined airfoils.
    bud=f.offset(y=-.34)
    bud.lathe(9,(-.38,.014),[(-.17,.107,HONEY),(.12,.139,SUN),(.21,.061,GILT),(.31,.016,"9A592F")])
    for s in [-1.,1.]:
        for reach,high,dz,tip in [(1.28,.87,-.089,"B5FAFF"),(.93,.44,.67,"FBBFE8")]:
            rows=[]
            colors=["FFDA94","FFD58B","FFC1AB","FFECE3",tip,"F7FFFF","FFF8C8"]
            for j in range(7):
                t=j/6
                length=.053+reach*t
                y=-.15+high*(1.55*t-.55*t*t)
                z=dz*t
                w=.022+.24*sin(pi*t**1.61)
                rows.append([f.v(s*length,y+w*m*.71,z-w*m*.87) for m in [-1,-.81,0,.81,1]])
                if j:
                    strip(rows[-2][1:-1],rows[-1][1:-1],colors[j-1],colors[j])
                    for k in [0,3]:
                        face([rows[-2][k],rows[-2][k+1],rows[-1][k+1],rows[-1][k]],"FFF5CB")
    for j in range(6):
        b=f.offset(x=sin(j*2.)*.32,y=-.37-j*.074,z=.067*cos(j*2.))
        b.lathe(4,(-.059,.008),[(0.,.038,SUN),(.059,.008,SUN)])



def audit(path):
    """Inspect the GLB, not just the pre-export mesh."""
    raw=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from("<4sIII4s",raw)
    assert (magic,version,size,kind)==(b"glTF",2,len(raw),b"JSON")
    data=json.loads(raw[20:20+n])
    assert len(data["nodes"])==len(data["meshes"])==1 and set(data["nodes"][0])=={"mesh","name"}
    def unpack(i):
        a=data["accessors"][i]
        view=data["bufferViews"][a["bufferView"]]
        size={"SCALAR":1,"VEC3":3,"VEC4":4}[a["type"]]
        fmt=struct.Struct("<"+str(size)+{5121:"B",5123:"H",5125:"I",5126:"f"}[a["componentType"]])
        start=28+n+view.get("byteOffset",0)+a.get("byteOffset",0)
        return [fmt.unpack_from(raw,start+k*view.get("byteStride",fmt.size)) for k in range(a["count"])]
    parts=data["meshes"][0]["primitives"]
    pts=[]
    hues=set()
    total=0
    for part in parts:
        attrs=part["attributes"]
        v=unpack(attrs["POSITION"])
        c=unpack(attrs["COLOR_0"])
        indices=unpack(part["indices"])
        assert len(c)==len(v)==len(unpack(attrs["NORMAL"]))
        assert not len(indices)%3 and max(j for j, in indices)<len(v)
        assert all(sum(rgb[:3])>0 for rgb in c)
        hues.update(rgb[:3] for rgb in c)
        total+=len(indices)//3
        pts.extend(v)
    name=path.stem
    slices=list(zip(*pts))
    pmin=[round(min(a),3) for a in slices]
    pmax=[round(max(a),3) for a in slices]
    radius=round(max(hypot(x,z) for x,y,z in pts),3)
    lod=[350,1200]
    limits={"agaric":[5000,10000],"fae":[150,450]}.get(name,lod)
    assert limits[0]<=total<=limits[1],(name,total)
    assert len(hues)>14 and pmin[1]<.4
    assert len(parts)==(2 if name in ("agaric","fae") else 1)
    if len(parts)==2: assert any(m.get("emissiveFactor") for m in data["materials"])
    if name=='fae': assert 2.<pmax[0]-pmin[0]<3.1
    return dict(name=name,triangles=total,draws=len(parts),min=pmin,max=pmax,radius=radius,
                vertex_colors=len(hues),bytes=size)


def build(fn, mats):
    geom.points.clear()
    geom.faces.clear()
    geom.colors.clear()
    fn(Frame())
    name=fn.__name__
    mesh=bpy.data.meshes.new("Forest "+name)
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate()
    mesh.calc_loop_triangles()
    assert min(tr.area for tr in mesh.loop_triangles)>1.e-8
    obj=bpy.data.objects.new("Spring "+name.title(),mesh)
    bpy.context.collection.objects.link(obj)
    for mat in mats: mesh.materials.append(mat)
    palette=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,tint in zip(mesh.polygons,geom.colors):
        if tint in [HONEY,SUN]: poly.material_index=1
        shade=.978+.022*cos(poly.index*3.0929)
        cols=tint if isinstance(tint,tuple) else [tint]*poly.loop_total
        assert len(cols)==poly.loop_total
        for index,color in zip(poly.loop_indices,cols):
            palette.data[index].color_srgb=(*[v/255.*shade for v in bytes.fromhex(color)],1.)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=ART/(name+".glb")
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                     use_selection=True,export_cameras=False,
                                     export_lights=False)=={"FINISHED"}
    return obj,audit(path)


if __name__=="__main__":
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    petal_mat=geom.paint("Spring growth and fruit")
    petal_mat.use_backface_culling=False
    lantern=geom.paint("Pollen and window glow",(1.,.49,.053))
    lantern.use_backface_culling=False
    report=[]
    for fn,distance in [(lily,-68),(chanterelle,-47),(fern,-27),(foxglove,-9),(stone,10),(fae,24),(agaric,65)]:
        obj,info=build(fn,[petal_mat,lantern] if fn in [agaric,fae] else [petal_mat])
        # Separate in the editable archive only. Each game export keeps its origin.
        obj.location.x=distance
        report.append(info)
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"forest_lilies.blend"))
    for row in report: print("PASS",row,flush=True)
