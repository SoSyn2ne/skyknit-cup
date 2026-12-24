"""Original bank plants for the Elven Forest. Run with world_tour_blender.ps1.

Model in race metres (Y up). Veins, leaflets, fiddleheads and moss tips
are geometry. One vertex-painted draw per instanced colony, no alpha cards.
"""
import json
from math import cos, sin, pi, tau
from pathlib import Path
from random import Random
import struct
import sys

import bpy
import bmesh
from mathutils import Vector as V
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, X, Y, Z, material, blend, tone, linear

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "godot/art/forest"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/forest_understory"


def radial(a):
    return X*cos(a)+Z*sin(a)


class Bed(Carving):
    """Open, two-sided creased leaf surfaces share a mesh with the closed stems."""
    def __init__(self, name, seed):
        super().__init__(name)
        self.u = Random(seed).uniform

    def tip(self, point, rgb):
        i = len(self.vertices)
        self.vertices.append((point.x, -point.z, point.y))
        self.pigment.append((*linear(rgb), 1.))
        return i

    def leaflet(self, p, along, wide, curl, base, rim, detail=True):
        # A folded midrib and an unequal pair of edges around it. The final
        # tip bends independently, so pinnae read even at grazing angles.
        normal = along.cross(wide).normalized()
        if normal.y < 0:
            normal = -normal
        arch = normal*wide.length*.33
        last = self.tip(p, base)
        for t, depth in ((.32, .96), (.72, .58)) if detail else ((.43, 1.),):
            center = p + along*t + curl*(4*t*(1-t))
            dye = blend(base, rim, t*.76)
            left = self.tip(center-wide*depth, tone(dye, .88))
            vein = self.tip(center+arch*depth, tone(blend(dye, rim, .46), 1.33))
            right = self.tip(center+wide*depth*.91+along*.042, tone(dye, 1.04))
            if isinstance(last, int):
                self.faces.extend([(last, left, vein), (last, vein, right)])
            else:
                a, b, c = last
                self.faces.extend([(a, left, vein, b), (b, vein, right, c)])
            last = left, vein, right
        end = self.tip(p+along, rim)
        a, b, c = last
        self.faces.extend([(a, end, b), (b, end, c)])
        self.parts["folded blades"] += 1

    def finish_open(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices, [], self.faces)
        assert not mesh.validate()
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(mesh)
        bm.free()
        for f in mesh.polygons:
            f.use_smooth = True
        colors = mesh.color_attributes.new(name="Chisel", type="FLOAT_COLOR", domain="POINT")
        colors.data.foreach_set("color", np.asarray(self.pigment, dtype="f").ravel())
        mat = material("Spring • "+self.name, .8)
        mat.use_backface_culling = False
        mesh.materials.append(mat)
        mesh.update()
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.collection.objects.link(obj)
        return obj


def fiddlehead(g, pos, angle, height):
    # Young leaves are coiled in a vertical plane, like a bishop's crook.
    d = radial(angle)
    center = pos+height*(Y*.88+d*.16)
    points = [pos, pos+height*(.28*Y-.047*d), pos+height*(.64*Y+.014*d)]
    for i in range(22):
        t = i/21.
        r = (.124-.111*t)*height
        points.append(center+r*(d*cos(pi-2.54*pi*t)+Y*sin(pi-2.54*pi*t)))
    g.tube(points, [height*(.014-.006*i/len(points)) for i in range(len(points))],
           lambda j,i,p: blend("53913b", "ffcf56", min(1., j/13.)), 0, 5, "coils")
    for i in [3, 5, 7, 9]:
        g.leaflet(points[i], (points[i]-center)*.36, (points[i+1]-points[i])*.34,
                  Y*.02, "91b945", "fff898", False)


def fern(g, upright):
    # The short outer fronds of the sword fern sag beneath its upright spears.
    # A river fern grows a lower fan which leans out over the water.
    count = 9 if upright else 8
    for k in range(count):
        angle = 2.39996*k+g.u(-.14, .14)
        d = radial(angle)
        side = Y.cross(d)
        age = k/(count-1.)
        spread = (2.1+6.5*age if upright else 4.9+6.6*age)*g.u(.91,1.12)
        rise = (12.4-4.9*age if upright else 9.5-3.1*age)*g.u(.91,1.09)
        slump = (.11+.78*age)*rise
        bend = g.u(-.23,.23)*spread
        start = d*(age*.53)+Y*(-.94)
        high = blend("d8f479" if upright else "f2f581", "57bb74" if upright else "93d74a", age)
        low = blend("417333" if upright else "336a33", "073c31", age)
        pairs = (13 if upright else 11)-int(age*2)
        def stem(t):
            return (start + d*spread*(t*.48+.52*t*t) + side*bend*(t*t)
                    + Y*(rise*(1.91*t-.91*t*t)-slump*t*t*t))
        ts = [0.] + [.14+.86*i/(pairs+1) for i in range(pairs+2)]
        g.tube([stem(t) for t in ts], [.112*(1.-t)+.025 for t in ts],
               lambda j,i,p: blend(low, "d8ea6f", .28+.70*ts[j]), 0, 4, "rachis")
        for row in range(pairs):
            for sign in (-1., 1.):
                t = .16 + (.735*(row+.26*sign)/(pairs-1))
                axis = (stem(t+.012)-stem(t-.012)).normalized()
                lateral = (side-axis*side.dot(axis)).normalized()
                face = axis.cross(lateral)
                if face.y<0:face = -face
                length = (.35+.65*sin((t-.10)*pi)**.7)*(1.-.33*t**3)
                length *= (1.58 if upright else 2.17)*g.u(.9,1.09)
                rake = .26+.6*t*t
                along = (lateral*sign + axis*rake + face*g.u(-.25,.22))*length
                width = (.156 if upright else .168)*length+.041
                across = (axis-lateral*rake*sign+face*g.u(-.4,.48)).normalized()*width
                color = blend(low, high, .04+.40*t)
                tip = tone(blend(low, high, .54+.46*t), g.u(.83,1.16))
                g.leaflet(stem(t), along, across, face*length*.112+axis*.064, color, tip)
        axis = (stem(1.)-stem(.96)).normalized()
        g.leaflet(stem(.895), axis*1.77, side*.26, Y*.12, blend(low,high,.5), high)
    if upright:
        fiddlehead(g, V((.19,-.43,0.)), .82, 9.6)
        fiddlehead(g, V((-.62,-.3,.1)), 2.67, 7.65)


def sedge(g, origin, length, amount, hue):
    phase = g.u(0,tau)
    for i in range(amount):
        d = radial(phase+i*2.397)
        r = g.u(.46,1.12)*length
        age = i/amount
        p = origin+d*(age*length*.17)
        g.leaflet(p, r*(d*(.31+.76*age)+Y*(.96-.68*age)),
                  Y.cross(d)*r*g.u(.058,.132), Y*r*.26, "0c4231", tone(hue,g.u(.64,1.23)), False)


def star(g, origin, size):
    lean = radial(g.u(0,tau))
    p = origin+(Y+lean*.28)*size
    g.tube([origin, p], [size*.014, size*.011], "8baf3b", 0, 3, "flower stem")
    for k in range(6):
        d = radial(tau*k/6+.41+size)
        g.leaflet(p,(d+Y*(.32+lean.dot(d)*.78))*size*(.275+k%2*.065),
                  Y.cross(d)*size*.126,Y*.045*size,"ffdc88","fffcfe")
    g.tiers([(p.x,p.y,p.z,.068*size,.068*size),(p.x,p.y+.084*size,p.z,.046*size,.046*size)],
            5,"ffba16",0,"nectar")


def moss(g, pos, a, b, h, tone0, shade, sides=10):
    # Lobed cushions with a skirt below the supporting stone or soil.
    tiers = [(-1.17,.55),(-.24,.97),(.24,1.),(.73,.77),(1.,.36)]
    phase = g.u(0,tau)
    rows=[]
    for y,r in tiers:
        ring=[]
        for k in range(sides):
            t = phase+tau*k/sides
            rr=r*(1.+.11*cos(3*t)+.08*sin(5*t+y))
            ring.append(pos+V((a*(rr*cos(t)+.10*y),h*(y+.12*cos(3.*t+phase)),b*rr*sin(t))))
        rows.append(ring)
    def dye(j,i,p):
        value = (.0,.04,.32,.78,.98)[j]
        return tone(blend(tone0,shade,value), .90+.14*cos(2.59*i+phase))
    g.piece(rows,dye,0,"velvet cushion",True)


def slate(g, p, a, b, h, rich):
    # Schist cleaves at a small angle and sheds chips at the waterline.
    phase = g.u(0,tau)
    rows=[]
    for j,(level,w) in enumerate([(-.91,.63),(-.04,1.),(.55,.92),(.79,.75),(.93,.51)]):
        ring=[]
        for i in range(10):
            t=phase+i*tau/10
            radius=w*(1.+.115*cos(3*t)+.064*sin(t*4+level*.5))
            ring.append(p+V((a*(cos(t)*radius-.13*level),
                              h*(level+radius*.145*cos(t)+.051*sin(4.*t)),b*sin(t)*radius)))
        rows.append(ring)
    g.piece(rows,lambda j,i,q:tone(["122c36","22444f","4b6368","889783","837b57"][j],
                                   1.+.14*cos(phase+i*3.3)),0,"slate")
    roof=p+Y*(h*.800)-X*(.093*a)
    moss(g,roof,.777*a,.824*b,.388*h,"12382b","78aa30" if rich else "537f34",12)
    satellites=8 if rich else 4
    for k in range(satellites):
        t=phase+k*tau/satellites
        width=g.u(.15,.35)
        offset=g.u(.46,.83)
        at=roof+V((a*offset*cos(t),h*(.17+.08*cos(t)-.06*offset),b*offset*sin(t)))
        dy=h*g.u(.13,.31)
        moss(g,at,a*width,b*width,dy,"1d4929","afc935" if g.u(0.,1.)>.49 else "62982c",7)
        if rich and k%2==0:
            sedge(g,at+Y*dy*.62,h*g.u(.34,.62),6,"d2e651")
    if rich:
        sedge(g,roof+Y*(.23*h),h*.94,8,"b0df3b")
        for i in range(6):
            start=roof+V((a*g.u(-.23,.38),.27*h,b*g.u(-.25,.21)))
            tip=start+V((g.u(-.3,.3),h*g.u(.3,.64),g.u(-.4,.4)))
            g.tube([start,tip],[.036,.026],"c28c32",0,3,"sporophytes")
            g.tube([tip-Y*.11,tip+Y*.26],[.096,.068],"ffe164",0,4,"spore cases")

    # Lichen fingers descend along the stone's own fractured edge. Fit them
    # between two sections of the actual rock, leaving one cleft in the light.
    for i in ([1,2,4,7,8] if rich else [2,5,6]):
        rim=rows[3][i]
        foot=rows[2][i]
        low=rows[1][i]
        spread=g.u(.13,.233)
        start=rim.lerp(foot,.37)
        moss(g,start,a*spread,b*spread,h*.277,"133629","6d9e29",6)
        if i%2==0:
            drop=foot.lerp(low,g.u(.12,.39))
            moss(g,drop,a*spread*.63,b*spread*.63,h*.238,"113733","599232",6)
            for k in range(4):
                d=radial(phase+i*tau/10+.24*(k-1.5))
                w=(.091+.045*sin(i+k))*h
                length=h*g.u(.18,.48)
                g.leaflet(drop+d*(w*.72),(d*.54-Y)*length,Y.cross(d)*w*.56,
                          d*w*.58,"366822","a6c944",False)
    if rich:
        for i in range(9):
            edge=rows[3][i]
            origin=roof.lerp(edge,.76)+Y*h*.132
            sedge(g,origin,h*g.u(.19,.34),6,"c7db53")


def outcrop(g, rich):
    if rich:
        slate(g,V((0,0,0)),5.3,4.05,4.15,True)
        slate(g,V((-3.83,-.33,1.92)),3.26,2.77,2.58,False)
    else:
        slate(g,V((-.96,-.41,-.29)),4.22,2.95,2.8,False)
        slate(g,V((2.73,-.5,.62)),2.7,2.29,1.66,False)
    for i in range(4):
        d=radial(1.41*i+.75)
        q=V((d.x*4.16, -.59, d.z*3.35))
        g.tiers([(q.x,q.y+y,q.z,1.42*r,r) for y,r in [(-1.4,.8),(.42,1.2),(1.,.72)]],
                6,["132e36","394846","698169"],0,"river chips",phase=i,rough=.21)


def mound(g):
    moss(g,V((0,-.6,0)),5.23,3.45,2.26,"133828","799e28")
    for i in range(7):
        a=i*2.4
        p=V((3.86*cos(a),.04,2.1*sin(a)))
        moss(g,p,g.u(1.01,2.7),g.u(1.,1.7),g.u(.72,1.53),"123429","87b337",7)
        sedge(g,p+Y*.56,g.u(1.6,3.2),7,"a8d644")
    for p in [V((-.6,1.29,0)), V((1.24,1.18,-.76))]:
        sedge(g,p,2.96,9,"9bc136")
        for j in range(3):
            star(g,p+radial(j*2.)*1.11,g.u(2.12,3.46))


def broadleaf(g, start, direction, angle, size, hue):
    # A recessed midvein, two folds and a thin undulating rim. Purple
    # juvenile leaves sit among matt, blue-green older leaves.
    lateral=Y.cross(direction)
    phase=g.u(0,tau)
    base,edge,vein=hue
    root=g.tip(start,base)
    prev=[]
    # The blade leans sideways as it grows and tapers along a rising tip,
    # even on the most upright shoot. At water level this preserves its point.
    def spine(t):
        return start+size*(direction*(t*angle-.095*sin(pi*t))+
                           Y*(t*(1.2-.67*angle)+.172*sin(pi*t))+
                           lateral*(.114*sin(phase)*t*t))
    for i in range(1,7):
        t=i/7.
        mid=spine(t)
        width=size*.172*sin(pi*(t**.79))**1.13
        row=[]
        for j in (-1.,-.45,0.,.45,1.):
            wave=sin(phase+2.67*i+j*.4)
            lip=abs(j)*(.13+.111*wave)+.08*sin(j*pi)**2
            side=j*width*(1.+.09*wave)
            point=mid+lateral*side+Y*width*(lip+.37*j*cos(phase)) - direction*width*abs(j)*.25
            dye=blend(base,edge,(.66+.16*wave)*t+.27*abs(j)**3)
            if j==0.:dye=blend(dye,vein,.23+.36*t)
            row.append(g.tip(point,dye))
        if prev:
            for j in range(4):g.faces.append((prev[j],row[j],row[j+1],prev[j+1]))
        else:
            for j in range(4):g.faces.append((root,row[j],row[j+1]))
        prev=row
    tip=g.tip(spine(1.),edge)
    for j in range(4):g.faces.append((prev[j],tip,prev[j+1]))
    g.parts["ribbed leaves"]+=1


def rosette(g):
    colours=[("072e32","5cad71","cfed83"), ("0b3a32","8bb94b","b9e68b"),
             ("411932","e77777","ffcbab"), ("0a373a","3b9374","98e3b3")]
    for group,hue in enumerate(colours):
        p=radial(group*2.4)*(0. if group==0 else 3.24)-Y*.66
        phase=g.u(0,tau)
        for i in range(6):
            broadleaf(g,p,radial(i*2.4+phase),.46+.129*i,g.u(2.89,4.43),hue)
        sedge(g,p,3.13,6,"b0df57")


def gillcap(g):
    # Three fluted wild chanterelles. The gills descend into the curved
    # stem; upper and lower surfaces meet at a rolled, sunlit edge.
    profile = [(-.13,.26,"9d5424"),(.17,.192,"edaf5b"),(.37,.169,"ffc966"),
               (.52,.233,"ffc14f"),(.664,.405,"ff9d32"),(.787,.711,"ff9236"),
               (.854,.92,"f87a11"),(.886,1.,"ff9d16"),(.92,1.014,"fff376"),
               (.946,.965,"ffdc52"),(.923,.844,"ff921d"),(.864,.64,"fe5e0c"),
               (.799,.44,"e44508"),(.71,.153,"cf410c"),(.69,.049,"ce3c10")]
    for pos,h,r,n,phase in [(V((-1.94,0,-1.35)),11.9,5.6,40,.44),
                            (V((3.,0,1.22)),8.9,4.13,32,2.61),
                            (V((-3.34,0,3.14)),6.86,3.22,26,-1.4)]:
        bend=radial(phase+.63)
        rings=[]
        for j,(level,radius,_) in enumerate(profile):
            ring=[]
            for i in range(n):
                a=phase+i*tau/n
                center=pos+Y*(h*level)+bend*(h*(.062*sin(3.7*level)-.081*level))
                wiggle=.114*cos(3*a+phase)+.062*sin(5*a)+.053*cos(8*a+phase)
                flare=.18*sin(3*a-phase)+.083*cos(7*a)+.06*sin(5*a+phase)+.14*sin(a+phase)
                gill=.054*r*(i%2) if 3<=j<=6 else 0.
                along=radial(a)*(radius*r*(1.+wiggle*radius)+gill*.52)
                ring.append(center+along+Y*(flare*r*radius**1.87-gill))
            rings.append(ring)
        def cap_colour(j,i,q):
            if 3<=j<=6 and i%2:return "fff2a1"
            return tone(profile[j][2],.94+.067*sin(i*3.14+phase))
        g.piece(rings,cap_colour,0,"fluted chanterelles",True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    QA.mkdir(parents=True,exist_ok=True)
    audit={}
    for i,(name,fn,params) in enumerate([
            ("riverfern",fern,(False,)), ("swordfern",fern,(True,)),
            ("mossrock",outcrop,(True,)), ("shingle",outcrop,(False,)),
            ("woodmoss",mound,()), ("rosette",rosette,()), ("gillcap",gillcap,())]):
        g=Bed(name,6083+533*i)
        fn(g,*params)
        obj=g.finish_open()
        bpy.ops.object.select_all(action="DESELECT")
        obj.select_set(True)
        bpy.context.view_layer.objects.active=obj
        target=OUT/(name+".glb")
        result=bpy.ops.export_scene.gltf(filepath=str(target), export_format="GLB",
                 use_selection=True,export_yup=True,export_cameras=False,export_lights=False)
        assert "FINISHED" in result
        data=target.read_bytes()
        (length,)=struct.unpack_from("<I",data,12)
        gl=json.loads(data[20:20+length])
        prim,=gl["meshes"][0]["primitives"]
        assert len(gl["materials"])==1 and not gl.get("images") and "COLOR_0" in prim["attributes"]
        acc=gl["accessors"][prim["attributes"]["POSITION"]]
        tri=gl["accessors"][prim["indices"]]["count"]//3
        assert tri==len(obj.data.loop_triangles) and tri<3800 and acc["min"][1]<0.
        assert all(t.area>1e-7 for t in obj.data.loop_triangles)
        audit[name]=dict(triangles=tri,vertices=acc["count"],material=gl["materials"][0]["name"],
                         bounds=[acc["min"],acc["max"]],parts=dict(g.parts),size=len(data))
        obj.location.x=(i%3-1)*34
        obj.location.y=(i//3)*31
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"Spring understory.blend"))
    (QA/"forms.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="utf8")
    print("PASS", {k:v["triangles"] for k,v in audit.items()})


if __name__=="__main__":
    main()
