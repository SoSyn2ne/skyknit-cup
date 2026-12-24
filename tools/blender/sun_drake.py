"""Author the small, scarf-wearing sun drake. Blender 4.5 -b -P this_file.py."""
from math import cos, sin, pi, tau
from pathlib import Path
import bpy
from mathutils import Vector, Euler

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "godot/art/sun_drake.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)

RED, PEACH, HONEY, MILK = "E84429", "FF7751", "FFB642", "FFF0BA"
PLUM, TEAL, TURQUOISE = "461A31", "066776", "28DECD"
EYE, INK, LIGHT = "16334A", "150F28", "FFFEF7"
mat = bpy.data.materials.new("Sunset scales")
mat.use_nodes = True
bs = mat.node_tree.nodes["Principled BSDF"]
bs.inputs["Roughness"].default_value = .56
vc = mat.node_tree.nodes.new("ShaderNodeVertexColor")
vc.layer_name = "Paint"
mat.node_tree.links.new(vc.outputs["Color"],bs.inputs["Base Color"])

# Author in game coordinates. Bake the pivot of each articulated part into its local mesh.
def xyz(v):
    x,y,z = v
    return Vector((x,-z,y))


class Part:
    def __init__(self, name, pivot=(0,0,0), parent=None):
        self.name, self.pivot, self.parent = name, Vector(pivot), parent
        self.vertices, self.faces, self.paint = [], [], []
        parts.append(self)

    def vertex(self, v, color, brightness=1.0):
        self.vertices.append(xyz(Vector(v)-self.pivot))
        self.paint.append(tuple(min(1, c/255*brightness) for c in bytes.fromhex(color))+(1.,))
        return len(self.vertices)-1

    def connect(self, a, b):
        for k in range(len(a)):
            self.faces.append((a[k-1],a[k],b[k],b[k-1]))

    def oval(self, center, scale, color, rot=(0,0,0), n=20):
        m = Euler(rot).to_matrix()
        c = Vector(center)
        last = []
        for j in range(n//2+1):
            lat = (j/(n//2)-.5)*pi
            ring = []
            for i in range(n):
                a = tau*i/n
                v = Vector((cos(a)*cos(lat),sin(lat),-sin(a)*cos(lat)))
                ring.append(self.vertex(c+m@(v*Vector(scale)),color,.955+.045*sin(lat)))
            if last: self.connect(last,ring)
            last = ring

    def sweep(self, points, radii, color, n=12, flatten=1):
        p = list(map(Vector,points))
        last = []
        aux = Vector((1,0,0)) if abs((p[-1]-p[0]).normalized().x)<.8 else Vector((0,1,0))
        for i, (v,r) in enumerate(zip(p,radii)):
            tangent = (p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            t = tangent.cross(aux).normalized()
            aux = t.cross(tangent).normalized()
            ring = [self.vertex(v+(aux*cos(tau*k/n)+t*sin(tau*k/n)*flatten)*r,color)
                    for k in range(n)]
            if last: self.connect(last,ring)
            last = ring

    def build(self):
        mesh = bpy.data.meshes.new(self.name)
        mesh.from_pydata(self.vertices,[],self.faces)
        mesh.update()
        mesh.materials.append(mat)
        paint = mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="POINT")
        for i,col in enumerate(self.paint):
            paint.data[i].color_srgb = col
        for face in mesh.polygons:
            face.use_smooth = True
        self.obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(self.obj)
        if self.parent:
            self.obj.parent = self.parent.obj
        self.obj.location = xyz(self.pivot-(self.parent.pivot if self.parent else Vector()))


parts = []
body = Part("Plum")
body.oval((0,0,.3),(1.14,1.15,1.64),RED,n=32)
body.oval((0,-.27,-.19),(.95,.98,1.36),MILK,n=28)
head = Part("HeadRig",(0,.81,-1.03),body)
head.oval((0,1.25,-1.28),(1.62,1.37,1.4),PEACH,n=40)
head.oval((0,.83,-1.45),(1.66,.92,1.22),"FA613B",n=32)
head.oval((0,.59,-2.14),(1.02,.59,.84),MILK,n=32)
head.oval((0,.82,-2.33),(.88,.47,.74),"FF9864",n=32)
head.sweep([(x,.592+.095*(x/.55)**2,-2.963+.14*(x/.55)**2) for x in [i*.055 for i in range(-10,11)]],
           [.029]*21, PLUM)
for s,side in [(-1,"L"),(1,"R")]:
    # Curled, blunt vanilla horns and soft leaf-shaped ears.
    head.sweep([(s*x,y,z) for x,y,z in [(.82,2.,-.97),(.99,2.42,-.86),(1.14,2.76,-.68),
                 (1.23,2.91,-.5),(1.24,2.96,-.4),(1.2,2.96,-.35)]],
               [.38,.345,.25,.16,.085,0],MILK,20)
    ear = Part("Ear_"+side,(s*1.21,1.54,-.94),head)
    ear.oval((s*1.71,1.88,-.72),(.86,.395,.23),RED,(0,-s*.31,s*.55))
    ear.oval((s*1.77,1.92,-.89),(.59,.205,.134),HONEY,(0,-s*.31,s*.55))
    # Large domed eyes with an indigo rim, a turquoise lower iris and double catchlights.
    eye = Part("Eye_"+side,(s*.88,1.39,-2.38),head)
    basis = Euler((0,s*-.42,0)).to_matrix()
    def eye_layer(x,y,d,w,h,r,color):
        eye.oval(eye.pivot+basis@Vector((x,y,-d)), (w,h,r),color,(0,-s*.42,0),24)
    eye_layer(0,0,0,.435,.524,.22,PLUM)
    eye_layer(0,-.013,.036,.407,.477,.223,LIGHT)
    eye_layer(-s*.052,0,.106,.36,.453,.198,EYE)
    eye_layer(-s*.055,-.07,.146,.322,.35,.174,"128F97")
    eye_layer(-s*.05,.049,.171,.296,.358,.18,INK)
    eye_layer(-s*.078-.072,.183,.332,.10,.107,.031,LIGHT)
    eye_layer(-s*.058+.096,-.093,.323,.05,.052,.026,LIGHT)
    head.oval((s*.333,1.,-2.971),(.081,.062,.035),"8A3825",(.38,-s*.34,.1))
    head.oval((s*1.226,.881,-2.173),(.305,.132,.094),"FC7372",(0,-s*.68,0))
    for i in range(3):
        head.oval((s*(1.13+i*.1),.887+.035*(i%2),-2.337+.082*i),(.032,.032,.032),MILK,n=10)
    head.oval((s*.81,2.006,-2.28),(.241,.08,.08),HONEY,(0,-s*.4,-s*.16))
    for j in range(3):
        head.oval((s*(.76+j*.17),1.72-.17*j,-.143-.06*j),
                  (.11-.019*j,.09-.018*j,.08),HONEY,n=12)
    # Short bent arms and tucked hind paws, with tiny butter-yellow toes.
    arm = Part("Arm_"+side,(s*.78,-.11,-.66),body)
    arm.oval((s*.94,-.48,-.68),(.338,.57,.38),PEACH,(.29,0,s*.36))
    arm.oval((s*1.06,-.853,-.777),(.342,.295,.34),RED)
    leg = Part("Paw_"+side,(s*.68,-.34,.88),body)
    leg.oval((s*.769,-.58,1.07),(.471,.548,.582),RED,(-.4,0,0))
    leg.oval((s*.864,-.782,1.488),(.335,.324,.357),PEACH)
    for i in [-1,0,1]:
        leg.oval((s*.861+.172*i,-.795,1.81-.045*abs(i)),(.078,.111,.111),MILK,n=12)
        arm.oval((s*1.06+.148*i,-1.061,-.963+.04*abs(i)),(.068,.1,.096),MILK,n=12)

# Three citrus-colored crest scales, and turquoise aviator kerchief with a brass sun clasp.
for i in range(3):
    head.oval((0,2.55-i*i*.135,-1.24+.45*i),(.19,.36-i*.048,.295),HONEY,(.53,0,0))
body.oval((0,.355,-.83),(1.27,.454,1.274),TEAL,(.2,0,0))
body.oval((0,.446,-.83),(1.305,.345,1.29),TURQUOISE,(.2,0,0))
body.oval((0,-.023,-1.792),(.294,.294,.098),HONEY)
body.oval((0,-.023,-1.888),(.157,.156,.031),TEAL)
body.oval((-.68,.942,.12),(.29,.25,.28),TURQUOISE)
for i in range(2):
    cloth = Part("Scarf_"+str(i),(-.69,.97,.12),body)
    last = []
    for k in range(21):
        u = k/20
        x = -.68-(.54+i*.62)*u-.22*sin(pi*u)
        y = 1.+.32*sin(u*2*pi)+.38*u
        row = []
        for j in range(3):
            z = .12+u*(3.56-i*.81)-(.29 if k==20 and j==1 else 0)
            row.append(cloth.vertex((x+(j-1)*.227,y+(j-1)*.12,z),HONEY if k in [16,17] else "12D1C6"))
        if last:
            for j in range(2):
                cloth.faces.append((last[j+1],last[j],row[j],row[j+1]))
        last = row
for i in range(3):
    body.oval((0,1.14-.176*i,.43+i*.46),(.14,.28-.03*i,.25),HONEY,(.45,0,0))

# Fan-shaped, billowing membranes. Each digit defines a bowed leading rib.
for s,side in [(-1,"L"),(1,"R")]:
    wing = Part("WingRig_"+side,(s*.82,.28,.08),body)
    def v(x,y,z): return Vector((s*x,y,z))
    elbow = v(3.03,1.48,-.28)
    edges = [v(5.83,1.05,.33),v(4.98,.56,1.66),v(3.76,.28,2.26),
             v(2.43,.17,2.18),v(1.02,.03,1.22)]
    def span(i,t):
        return elbow.lerp(edges[i],t)+Vector((0,.315*sin(pi*t),0))
    for j in range(4):
        last = []
        for k in range(13):
            u = k/12.
            row = []
            for i in range(13):
                t = i/12.
                a = t*(1.-.18*sin(pi*u)*t**2)
                p = span(j,a).lerp(span(j+1,a),u)
                p.y += .155*sin(pi*u)*sin(t*pi)
                row.append(wing.vertex(p,MILK if i==12 else "FFAB50" if i>3 else "FF8A36"))
            if last:
                for i in range(12):
                    wing.faces.append((last[i],last[i+1],row[i+1],row[i]))
            last = row
    for j in range(5):
        wing.sweep([span(j,k/12) for k in range(13)],[.103-.068*k/12 for k in range(13)],RED)
        wing.oval(edges[j],(.063,.065,.075),HONEY,n=10)
    wing.sweep([wing.pivot,v(1.61,.63,.14),v(2.39,1.17,-.09),elbow],
               [.33,.24,.193,.16],RED)
    wing.oval(elbow,(.188,.21,.191),PEACH)
    wing.sweep([elbow,v(3.154,1.72,-.389),v(3.21,1.76,-.5)],[.148,.09,0],MILK)
    wing.faces.append(tuple(wing.vertex(p, "FF9B32") for p in
                      [wing.pivot,v(1.61,.63,.14),v(2.39,1.17,-.09)]+[span(4,k/12) for k in range(13)]))

parent = body
for i in range(5):
    z = 1.24+.657*i
    r = .56-.089*i
    tail = Part("TailRig_"+str(i+1),(0,-.096,z),parent)
    tail.sweep([(0,-.096,z+.72*t/5) for t in range(6)],[r-.095*t/5 for t in range(6)],PEACH,20)
    tail.oval((0,-.096,z),(r,r,r),PEACH,n=18)
    tail.oval((0,r-.144,z+.237),(.113,.145,.189),HONEY,(.65,0,0),14)
    parent = tail
for s in [-1,1]:
    tail.oval((s*.148,-.062,z+.97),(.224,.14,.51),HONEY,(0,-s*.41,0))
tail.oval((0,-.037,z+1.27),(.234,.138,.443),"FF6C31")

for part in parts:
    part.build()
OUT.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUT), export_format="GLB", export_yup=True,
                         export_vertex_color="ACTIVE", export_animations=False,
                         export_cameras=False, export_lights=False)
print("Drake parts",len(parts),"vertices",sum(len(p.vertices) for p in parts))
