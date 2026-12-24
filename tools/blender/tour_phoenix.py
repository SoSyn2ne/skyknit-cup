"""Ember phoenix, the World Tour's firebird. Generate with Blender 4.5 -b -P.

Authored in metres in the flight scene's axes (+Y up, -Z forward). Each pivot
uses its own baked geometry so the same pose stream can drive the replay.
"""
from math import sin, cos, pi, tau
from pathlib import Path
from functools import lru_cache

import bpy
from mathutils import Vector as V, Euler


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "godot/art/guardians/phoenix.glb"
bpy.ops.wm.read_factory_settings(use_empty=True)

# Three vertex-painted surfaces shared by the entire rig.
def plumage(name, roughness, emissive=0.):
    mat = bpy.data.materials.new("M_Dragon_"+name)
    mat.use_nodes = True
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Roughness"].default_value = roughness
    bs.inputs["Specular IOR Level"].default_value = .18 if emissive else .285
    color = tree.nodes.new("ShaderNodeVertexColor")
    color.layer_name = "Paint"
    tree.links.new(color.outputs["Color"], bs.inputs["Base Color"])
    if emissive:
        tree.links.new(color.outputs["Color"], bs.inputs["Emission Color"])
        bs.inputs["Emission Strength"].default_value = emissive
    return mat


COAT = plumage("Scale", .53)
QUILL = plumage("Membrane", .47)
GLASS = plumage("Glow", .29, .15)
WINE, BERRY, SCARLET = "752045", "C12C45", "EC4637"
FLARE, GOLD, GLOW, CLOUD = "FF7B31", "FFBB37", "FFDF77", "FFF3CF"
PETROL, IRIS, FOAM, INK = "143751", "137E91", "42E2D3", "180F29"
SIDES = [(-1,"L"), (1,"R")]
parts = []


@lru_cache(None)
def rgb(hex_color):
    return tuple(c/255. for c in bytes.fromhex(hex_color))


def fade(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(rgb(a),rgb(b)))


def xyz(p):
    return (p[0],-p[2],p[1])


def curve(points,t):
    a,b,c,d = points
    r = 1.-t
    return a*r**3 + b*(3*t*r*r) + c*(3*t*t*r) + d*t**3


class Part:
    def __init__(self,name,pivot=(0.,0.,0.),parent=None,surface=COAT):
        self.name, self.pivot, self.parent, self.surface = name,V(pivot),parent,surface
        self.nodes, self.faces, self.colors = [], [], []
        parts.append(self)

    def vertex(self,p,col,light=1.):
        self.nodes.append(xyz(V(p)-self.pivot))
        color = rgb(col) if isinstance(col,str) else col
        self.colors.append(tuple(min(1.,x*light) for x in color)+(1.,))
        return len(self.nodes)-1

    def join(self,a,b):
        # A cap has one vertex. This keeps every pole non-degenerate.
        if len(a)==1:
            for i in range(len(b)):
                self.faces.append((a[0],b[i],b[i-1]))
        elif len(b)==1:
            for i in range(len(a)):
                self.faces.append((a[i-1],a[i],b[0]))
        else:
            for i in range(len(a)):
                self.faces.append((a[i-1],a[i],b[i],b[i-1]))

    def oval(self,center,size,col,rot=(0.,0.,0.),n=14):
        c, r, m = V(center), V(size), Euler(rot).to_matrix()
        end = n//2
        last = []
        for j in range(end+1):
            theta = pi*(j/end-.5)
            row = []
            for k in range(n if 0<j<end else 1):
                a = tau*k/n
                v = V((cos(a)*cos(theta),sin(theta),-sin(a)*cos(theta)))
                color = col(v) if callable(col) else col
                row.append(self.vertex(c+m@(v*r),color,.96+.04*v.y))
            if last: self.join(last,row)
            last = row

    def loft(self,points,radii,paint,n=10,width=(1.,0.,0.)):
        # A projected breadth vector prevents twisting along curved wing tips.
        path = [V(p) for p in points]
        last = []
        for i,(p,r) in enumerate(zip(path,radii)):
            tangent = (path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
            across = tangent.cross(V(width)).normalized()
            along = across.cross(tangent).normalized()
            assert along.length > .9
            w,h = r if isinstance(r,tuple) else (r,r)
            ring = []
            for k in range(n if w and h else 1):
                a = tau*k/n
                point = p + along*(w*cos(a)) + across*(h*sin(a))
                color = paint(i,cos(a),sin(a)) if callable(paint) else paint
                ring.append(self.vertex(point,color))
            if last: self.join(last,ring)
            last = ring

    def feather(self,points,scale,palette,axis=(1.,0.,0.),thickness=.34,n=8):
        # Off-centre high point and a recurved tip give the plumes their flame shape.
        stops = (0., .09, .27, .48, .66, .82, .94, 1.)
        section = (0.,.48,.89,1.,.81,.51,.19,0.)
        path = [curve(tuple(map(V,points)),t) for t in stops]
        radii = [(scale*d,scale*thickness*d) for d in section]
        root,mid,tip = palette
        def color(j,u,v):
            t = stops[j]
            value = fade(root,mid,min(1.,t*1.9)) if t<.66 else fade(mid,tip,(t-.66)/.34)
            return tuple(c*(1.045-.145*abs(u)) for c in value)
        self.loft(path,radii,color,n,axis)

    def build(self):
        mesh = None
        if self.nodes:
            mesh = bpy.data.meshes.new(self.name)
            mesh.from_pydata(self.nodes,[],self.faces)
            assert not mesh.validate(verbose=True), self.name
            mesh.update()
            mesh.materials.append(self.surface)
            attr = mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="POINT")
            for d,c in zip(attr.data,self.colors): d.color_srgb = c
            for face in mesh.polygons: face.use_smooth = True
        self.obj = bpy.data.objects.new(self.name,mesh)
        bpy.context.collection.objects.link(self.obj)
        self.obj["source"] = "project-authored"
        if self.parent: self.obj.parent = self.parent.obj
        self.obj.location = xyz(self.pivot-(self.parent.pivot if self.parent else V()))


body = Part("DragonRoot")
# From the tailbone through the shoulders to the throat.
def throat(j,u,v):
    # Blend the belly colour on the keel itself to avoid overlapping patches.
    if v>.58:
        return fade("FFBD57",CLOUD,min(1.,(v-.58)*3.))
    return fade(BERRY,FLARE,max(0.,v*.85+.45))


body.loft([(0,-.04,1.94),(0,-.025,1.56),(0,.01,1.09),(0,.025,.53),
           (0,0.,-.12),(0,.04,-.57),(0,.23,-.95),(0,.53,-1.17),
           (0,.84,-1.26),(0,1.1,-1.32)],
          [0.,(.48,.51),(.83,.84),(1.05,1.03),(1.095,1.16),
           (1.04,1.1),(.92,.91),(.82,.75),(.69,.59),0.],
          throat,28)
# A flame-shaped cream bib and a short row of scalloped mantle feathers.
for i in range(-3,4):
    x = i*.266
    body.feather([(x*.65,.89,-1.26),(x,.48,-1.57),
                  (x*1.21,-.233,-1.918+abs(x)*.25),(x*1.23,-.92+abs(x)*.50,-1.22+abs(x)*.235)],
                 .285,(GOLD,GLOW,CLOUD),thickness=.71,n=12)
for s,side in SIDES:
    for j in range(3):
        body.feather([(s*.25,.75,-.36+j*.32),(s*.82,.86,-.20+j*.36),
                      (s*.79,.63,.72+j*.45),(s*.39,.24,1.2+j*.41)],
                     .318,(BERRY,SCARLET,FLARE),thickness=.5)
body.feather([(0,.93,-.67),(0,1.37,-.24),(0,1.16,.74),(0,.57,1.61)],
             .53,(SCARLET,GOLD,FLARE),thickness=.315,n=12)
Part("AccessorySocket_Back",(0,1.31,.27),body)

# The domed brow and light cheeks share a rounded, slightly flattened lower face.
head = Part("HeadRig",(0,.79,-1.03),body)
head.oval((0,1.18,-1.41),(1.435,1.25,1.27),
          lambda p: fade(FLARE,SCARLET,.4+.42*p.y),n=36)
head.oval((0,.805,-1.56),(1.296,.823,1.126),
          lambda p: fade("FFE698",CLOUD,.48-.4*p.y),n=26)
Part("AccessorySocket_Head",(0,1.887,-2.595),head)
for s,side in SIDES:
    # Tufts around the ears flick back and away from the mask.
    for i,(h,w,l) in enumerate([(1.47,1.99,-.45),(1.11,1.946,-.66),(.844,1.72,-.88)]):
        head.feather([(s*.775,h,-1.939),(s*1.24,h-.25,-1.729),
                      (s*1.725,h-.125,-1.401),(s*w,h+.51-i*.18,l)],
                     .284,(GOLD,FLARE,SCARLET) if i==0 else (CLOUD,GLOW,GOLD),
                     axis=(0,1,0),thickness=.54)
    head.oval((s*.645,1.178,-2.214),(.646,.737,.394),
              lambda p: fade("FFE59F",CLOUD,.51-.44*p.y),(0,-s*.46,0.),n=28)
    head.oval((s*.967,.783,-2.359),(.234,.113,.077),"FF8367",(0,-s*.51,0),16)
    for i in range(2):
        head.oval((s*(.932+i*.092),.787+i*.011,-2.452+i*.044),(.033,.033,.034),CLOUD,n=10)
    # Thick, swept eyebrows, readable at menu scale.
    head.feather([(s*.49,1.884,-2.329),(s*.62,2.03,-2.292),
                  (s*.978,2.066,-2.071),(s*1.039,1.821,-1.876)],
                 .101,(GOLD,GLOW,GOLD),axis=(0,1,0),thickness=.97,n=12)
    # A nested pivot preserves the web EyeRig contract alongside PC blink nodes.
    base = Part("EyeRig_"+side,(s*.71,1.266,-2.555),head)
    eye = Part("Eye_"+side,base.pivot,base,GLASS)
    local = Euler((0,-s*.375,0)).to_matrix()
    def ocular(x,y,d):
        return eye.pivot+local@V((x,y,-d))
    last = []
    for w,h,d,px,py,c0,c1 in [
        (0.,0.,-.063,0.,0.,INK,INK),(.42,.483,-.031,0.,0.,INK,INK),
        (.438,.506,.061,0.,0.,WINE,INK),(.412,.477,.096,0.,0.,INK,INK),
        (.397,.462,.115,0.,-.008,"F2C977","FFFFFF"),(.366,.442,.131,-.016,-.009,CLOUD,"FFFFFF"),
        (.345,.42,.151,-.038,-.009,PETROL,INK),(.326,.399,.176,-.047,-.014,IRIS,INK),
        (.312,.382,.196,-.052,-.008,FOAM,INK),(.282,.339,.216,-.055,.024,IRIS,INK),
        (.267,.332,.225,-.057,.026,INK,INK),(.197,.245,.255,-.059,.036,INK,INK),
        (0.,0.,.28,-.046,.025,INK,INK)]:
        ring = []
        for j in range(32 if w else 1):
            a = tau*j/32.
            ring.append(eye.vertex(ocular(s*px+w*cos(a),py-h*sin(a),d),fade(c0,c1,.5-.5*sin(a))))
        if last: eye.join(last,ring)
        last = ring
    eye.oval(ocular(-s*.05+.083,.179,.262),(.112,.122,.044),"FFFDF7",(0,-s*.375,0),n=14)
    eye.oval(ocular(-s*.053-.101,-.098,.263),(.049,.053,.027),"FFFDF7",(0,-s*.375,0),n=10)

# Three tapered filaments of the nape crest stay legible in the chase view.
head.feather([(0,1.844,-.39),(0,1.659,-.08),(0,1.368,-.059),(0,1.122,-.22)],
             .166,(GOLD,GLOW,CLOUD),thickness=.675,n=12)
for s,side in SIDES:
    head.feather([(s*.589,1.907,-.53),(s*.477,1.777,-.264),
                  (s*.329,1.555,-.139),(s*.205,1.347,-.185)],
                 .098,(FLARE,GLOW,GOLD),thickness=.69,n=10)
    head.oval((s*.595,1.569,-.315),(.054,.054,.049),GLOW,n=10)

# Curved upper mandible and the smaller independent jaw make a soft, smiling bill.
head.loft([(0,.93,-2.33),(0,.948,-2.559),(0,.944,-2.756),(0,.891,-2.95),
           (0,.806,-3.075),(0,.734,-3.113),(0,.688,-3.126)],
          [0.,(.454,.225),(.396,.212),(.251,.134),(.137,.078),(.057,.039),0.],
          lambda j,u,v: fade("E46214","FFCC49",max(0.,.55-v*.5)),18)
for s,side in SIDES:
    head.oval((s*.199,1.096,-2.832),(.054,.021,.057),"A63D22",(.41,0,-s*.26),n=10)
jaw = Part("JawRig",(0,.768,-2.461),head)
jaw.oval((0,.75,-2.728),(.346,.048,.279),"662034",(-.15,0,0),n=18)
jaw.loft([(0,.76,-2.433),(0,.708,-2.564),(0,.692,-2.746),
          (0,.674,-2.897),(0,.677,-2.986),(0,.69,-3.048)],
         [0.,(.372,.122),(.333,.094),(.23,.073),(.132,.052),0.],
         lambda j,u,v: fade("EF7231",GOLD,abs(v)),16)

# The crown curves back in five tongues, with a pale flame nested in the middle.
for s,side in SIDES:
    head.feather([(s*.389,1.904,-1.387),(s*.996,2.11,-1.599),
                  (s*1.511,2.327,-.967),(s*1.27,2.95,.127)],
                 .312,(WINE,SCARLET,FLARE),thickness=.63,n=12)
    head.feather([(s*.177,2.031,-1.243),(s*.623,2.33,-1.93),
                  (s*1.178,2.791,-.768),(s*.654,3.287,-.191)],
                 .349,(BERRY,FLARE,GOLD),thickness=.7,n=12)
head.feather([(0,1.99,-1.412),(-.17,2.58,-2.409),(.32,3.36,-.74),(-.19,3.77,-.96)],
             .475,(SCARLET,GOLD,GLOW),thickness=.72,n=14)
head.feather([(0,2.064,-1.97),(-.13,2.49,-2.401),(.16,2.93,-1.576),(-.07,3.415,-1.157)],
             .288,(FLARE,GLOW,CLOUD),thickness=.47,n=12)
head.feather([(0,1.604,-2.627),(0,2.297,-2.386),(0,2.43,-2.092),(0,2.47,-1.447)],
             .253,(CLOUD,GOLD,FLARE),thickness=.54)

for s,side in SIDES:
    # Tarsus and curled toes are pulled just beneath the body in cruise.
    leg = Part("Arm_"+side,(s*.546,-.397,.469),body)
    def foot(x,y,z): return (s*x,y,z)
    leg.oval(foot(.638,-.659,.77),(.36,.399,.54),SCARLET,(.45,0.,0.),n=16)
    leg.loft([foot(.603,-.616,.725),foot(.657,-.783,.972),
              foot(.678,-.952,1.142),foot(.672,-1.038,1.198),foot(.675,-1.064,1.275)],
             [0.,.176,.112,.163,0.],GOLD,10)
    for k in (-1,0,1):
        x = .674+k*.124
        z = 1.665-.047*abs(k)
        leg.loft([foot(.667,-1.046,1.079),foot(.674+k*.077,-1.077,1.202),
                  foot(x,-1.105,z-.21),foot(x,-1.081,z-.118),foot(x,-1.016,z-.064)],
                 [0.,.084,.081,.061,0.],GOLD,8)
        leg.loft([foot(x,-1.086,z-.163),foot(x,-1.058,z-.093),foot(x,-1.013,z-.041),
                  foot(x,-.921,z-.052)],[0.,.059,.045,0.],CLOUD,8)
    leg.loft([foot(.662,-1.022,1.254),foot(.664,-1.143,1.155),
              foot(.669,-1.145,1.02),foot(.667,-1.101,.955)],
             [0.,.074,.065,0.],GOLD,8)
    leg.loft([foot(.669,-1.154,1.063),foot(.671,-1.139,1.01),foot(.676,-1.069,.941),
              foot(.679,-1.016,.95)],[0.,.062,.042,0.],CLOUD,8)

    # The leading edge folds at the elbow. The primaries are progressively
    # longer outward. Their centre lines and vane widths are drawn individually.
    wing = Part("WingRig_"+side,(s*.85,.285,.095),body,QUILL)
    def wing_pos(p): return (s*p[0],p[1],p[2])
    wing.loft([wing_pos(p) for p in [
        (.49,.275,.248),(.87,.41,.198),(1.277,.647,.068),(1.835,1.,-.134),
        (2.48,1.266,-.309),(3.104,1.45,-.365),(3.796,1.572,-.236),
        (4.298,1.578,-.042),(4.938,1.57,.24)]],
        [0.,(.447,.286),(.563,.295),(.67,.257),(.742,.207),
         (.678,.173),(.437,.142),(.273,.085),0.],
        lambda j,u,v: fade(BERRY,FLARE,abs(u)*.7),14,(0,0,1))
    primaries = [
        ((3.04,1.39,-.364),(3.98,1.633,-.54),(5.259,1.529,-.357),(5.892,1.785,-.063),.412),
        ((2.83,1.35,-.308),(4.17,1.624,-.025),(5.246,1.30,.155),(5.806,1.563,.609),.47),
        ((2.45,1.258,-.212),(3.67,1.245,.551),(4.909,1.133,.779),(5.552,1.178,1.277),.526),
        ((2.23,1.116,-.135),(3.37,1.233,.786),(4.542,.79,1.443),(4.936,.88,2.011),.508),
        ((1.863,.937,-.091),(2.772,.886,1.16),(3.792,.573,1.892),(4.167,.658,2.588),.531),
        ((1.413,.711,-.044),(2.057,.767,1.311),(2.975,.366,2.065),(3.23,.532,2.754),.539),
        ((1.097,.53,.062),(1.535,.575,1.293),(2.099,.207,2.115),(2.36,.361,2.659),.502),
        ((.792,.39,.211),(1.206,.294,1.152),(1.428,.141,1.743),(1.56,.272,2.228),.472)]
    for i,(base,p1,p2,tip,w) in enumerate(primaries):
        points = [wing_pos(p) for p in (base,p1,p2,tip)]
        # Cross-wise axis rotates from fore-aft breadth to lateral breadth.
        axis = (-s*i/7,0,1.-i/7)
        wing.feather(points,w,(WINE, BERRY if i%2 else "D72E49", "FF8737"),
                     axis=axis,thickness=.315,n=12)
    Part("WingTip_"+side,wing_pos(primaries[0][3]),wing)
    # The smaller gold-tipped coverts sweep out over the primary shafts.
    coverts = [
        ((2.603,1.376,-.437),(3.46,1.726,-.34),(4.167,1.698,-.18),(5.212,1.771,.041),.393),
        ((2.404,1.28,-.271),(3.19,1.624,-.252),(4.261,1.571,.28),(4.85,1.526,.847),.499),
        ((1.981,1.064,-.194),(2.937,1.517,.119),(3.708,1.159,.858),(4.231,1.17,1.431),.537),
        ((1.576,.883,-.175),(2.506,1.222,.244),(3.268,.957,1.449),(3.529,.853,1.901),.516),
        ((1.26,.668,-.132),(1.815,1.098,.588),(2.448,.743,1.452),(2.722,.766,2.062),.504),
        ((.708,.44,-.117),(1.287,.747,.852),(1.926,.649,1.421),(1.995,.564,1.963),.455),
        ((.574,.414,-.147),(.969,.533,.42),(1.185,.5,1.166),(1.36,.423,1.557),.412)]
    for i,(base,p1,p2,tip,w) in enumerate(coverts):
        wing.feather([wing_pos(p) for p in (base,p1,p2,tip)],w,
                     (BERRY,"FF7130" if i%2 else "FF892A",GLOW),
                     axis=(-s*i/6,0,1.-i/6),thickness=.322,n=12)
    for j in range(7):
        t = j/6.
        x = .852+2.455*t
        y = .435+1.249*t+.195*sin(t*pi)
        z = .036-.391*t
        wing.feather([wing_pos(p) for p in [(x-.36,y-.145,z),
            (x+.161,y+.326,z-.131),(x+.303+.252*t,y+.217,z+1.21-.731*t),
            (x+.531+.624*t,y-.016,z+1.122-.679*t)]],
            .359,(SCARLET,GOLD,CLOUD),axis=(s*(1.-t*.936),0,-t),thickness=.49,n=10)
    # Shoulder flame, with a small group of ivory sparks inside the bend.
    wing.feather([wing_pos(p) for p in [(.756,.386,.074),(1.087,.935,-.153),
                  (1.606,1.131,-.236),(2.265,1.427,-.532)]],
                  .397,(BERRY,SCARLET,FLARE),axis=(0.,0.,1.),thickness=.56,n=10)
    for j in range(3):
        wing.oval(wing_pos((1.162+j*.167,.833+j*.114,-.262-j*.068)),
                  (.078,.071,.066),GLOW,n=8)

# Two outer streamers, offset by a half beat, frame a five-joint central fan.
# Their tips curl to expose the small turquoise eyespots to the chase camera.
tail = body
for i in range(5):
    z = 1.145+.728*i
    y = (0.,-.099,-.28,-.296,-.095)[i]
    tail = Part("TailRig_"+str(i+1),(0,y,z),tail,QUILL)
    if i==2:
        Part("AccessorySocket_Tail",(0,y+.171,z),tail)
    if i<4:
        y2 = (-.099,-.28,-.296,-.095)[i]
        radius = (.451,.347,.292,.315)[i]
        tail.feather([(0,y,z-.347),(0,y+.082,z+.141),(0,y2,z+.675),(0,y2,z+1.177)],
                     radius,(WINE,SCARLET,FLARE),thickness=.475,n=12)
        tail.feather([(0,y+.072,z-.178),(0,y+.28,z+.165),(0,y2+.076,z+.785),
                      (0,y2+.052,z+.973)],radius*.59,(BERRY,GOLD,GLOW),thickness=.307,n=10)
    else:
        tail.feather([(0,y-.048,z-.433),(0,.335,z+.569),(0,.769,z+1.477),(0,.237,z+2.261)],
                     .508,(WINE,SCARLET,GOLD),thickness=.352,n=14)
        tail.feather([(0,y+.084,z-.219),(0,.398,z+.557),(0,.969,z+1.441),(0,.346,z+1.987)],
                     .353,(SCARLET,GOLD,GLOW),thickness=.373,n=14)
        tail.oval((0,.639,z+1.037),(.202,.092,.404),PETROL,(-.201,0.,0.),n=16)
        tail.oval((0,.703,z+1.054),(.13,.041,.239),FOAM,(-.201,0.,0.),n=14)
        tail.oval((0,.744,z+1.15),(.061,.029,.093),CLOUD,n=10)
    if i==0:
        for s,side in SIDES:
            # Slight asymmetry gives the outer two plume tips different lengths.
            dz = .196*s
            def plume(x,y,z): return (s*x,y,z+dz*(z-1.)/4.)
            path = [plume(*p) for p in [(.049,-.031,1.043),(.614,.489,2.09),
                    (1.671,-.937,3.148),(1.57,-.598,4.962)]]
            tail.feather(path,.425,(BERRY,SCARLET,GOLD),thickness=.326,n=12)
            tail.feather([plume(*p) for p in [(.202,.079,1.339),(.841,.719,2.554),
                  (1.423,-.677,3.018),(1.602,-.53,4.61)]],
                  .252,(FLARE,GOLD,GLOW),thickness=.388,n=10)
            # The last flares diverge, counterbalancing the centre feather.
            tail.feather([plume(*p) for p in [(1.179,-.408,3.071),(1.63,-.497,3.514),
                  (1.778,-.318,4.549),(1.897,-.825,5.401)]],
                  .327,(BERRY,FLARE,GLOW),thickness=.311,n=10)
            tail.oval(plume(1.51,-.332,3.898),(.156,.076,.309),PETROL,(.185,.231*s,0.),n=14)
            tail.oval(plume(1.51,-.274,3.895),(.104,.031,.192),FOAM,(.185,.231*s,0.),n=12)

for part in parts:
    part.build()
OUTPUT.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.export_scene.gltf(filepath=str(OUTPUT),export_format="GLB",export_yup=True,
                          export_vertex_color="ACTIVE",export_animations=False,
                          export_extras=True,export_cameras=False,export_lights=False)
print("Phoenix",len(parts),"nodes",sum(len(p.nodes) for p in parts),"vertices",
      sum(len(p.obj.data.loop_triangles) for p in parts if p.nodes),"triangles")
