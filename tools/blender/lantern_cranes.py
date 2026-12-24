"""The celestial pair over the Garden of Long Life.

Two sculpted silk lanterns, their moorings and the stone footbridge below.
Game metres, +Y up, approach from +Z. Use
tools/world_tour_blender.ps1 -Model lantern_cranes.
"""

import json
from math import cos, pi, sin, tau, sqrt
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, Carving, bez, blend, material, tone
from tour_paint import painted_glb

QA = ROOT/"artifacts/grand-prix/world-tour/qa/lantern_cranes"
ART = ROOT/"godot/art/lantern"
SIDES = (-1,1)
ROCK, METAL, SILK, BLACK, FLAME, RED = range(6)
GRANITE, SHALE, STONE, CHALK = "3c475e","6f8195","b8b8ba","fff1db"
PINE, EVERGREEN, JADE, AQUA = "133348","09636c","1d908f","a8e5cb"
NIGHT, INK, LAPIS, NAVY = "100d27","17152c","265578","192740"
WINE, LACQUER, CREST, ROSE = "501832","8a2331","ff2426","ff7360"
BAMBOO, COPPER, AMBER, SUN = "77371d","bc5b29","fc9f26","ffdc63"
PINK, APRICOT, LIGHT, WHITE = "ee9877","ffc076","ffe7ab","fff3da"


class Festival(Carving):
    def beam(self,a,b,w,d,c,mat=ROCK,name="joinery"):
        a,b = V(a),V(b)
        direction = (b-a).normalized()
        u = direction.cross(Z if abs(direction.z)<.96 else X).normalized()*(w*.5)
        v = direction.cross(u).normalized()*(d*.5)
        self.piece([[p+q for q in (-u-v,u-v,u+v,-u+v)] for p in (a,b)],
                   lambda j,i,p:tone(c,(.72,.93,1.23,.84)[i]),mat,name)

    def feather(self,a,b,w,bend,palette,mat,shaft=True):
        # Hollow vanes overlap like folded fans. A separate bamboo spline
        # follows the changing camber of each panel up to its fine tip.
        a,b = V(a),V(b)
        left = (b-a).cross(Z).normalized()
        stations = ((0,.118),(.17,.795),(.414,1.),(.71,.76),(.93,.244),(1.,.031))
        rings,path = [],[]
        for t,k in stations:
            p = a.lerp(b,t)+left*(sin(pi*t)*bend)+Z*(sin(pi*t)*.28*w)
            path.append(p+Z*(.268*w*k))
            rings.append([p+(left*u+Z*v)*(w*k) for u,v in
                          ((-1,0),(-.4,.096),(0,.26),(.87,.12),(1.,-.01),(0,-.23))])
        self.piece(rings,lambda j,i,p:tone(palette[j],(.75,.89,1.19,.99,.77,.66)[i]),
                   mat,"primary" if mat==BLACK else "silk vane")
        if shaft:
            self.tube(path,[.11,.158,.149,.123,.081,.022],
                      COPPER if mat==SILK else LAPIS,METAL,4,"quill")

    def ball(self,p,r,c,mat,name,n=12):
        x,y,z = p
        a,b,d = r
        self.tiers([(x,y+b*sin(t),z,a*cos(t),d*cos(t))
                    for t in (-1.49,-.86,-.42,.13,.58,1.02,1.48)],n,c,mat,name,smooth=True)


IVORY = (PINK,APRICOT,LIGHT,WHITE,WHITE,CHALK)
PEARL = (BAMBOO,PINK,APRICOT,LIGHT,WHITE,LIGHT)
JET = (GRANITE,LAPIS,NAVY,INK,NIGHT,NIGHT)
BLUE = (INK,NAVY,LAPIS,NAVY,INK,NIGHT)


def wing(g,outer,high):
    # Sweep outwards from the shoulder through an elbow, carpus and long
    # flexed hand. The two wrists are at different points of the upstroke.
    if outer:
        lead = bez((79,106,5),(95,117,7),(95,141,4),(106,155,3),12)
        trail = bez((84,94,-16),(105,95,-12),(109,125,-15),(115,146,-10),12)
        tips = [(100.8,181.9,4),(107.9,180.5,1.7),(114.4,177,-1),(119.9,171,-2.9),
                (122.6,163,-5.1),(123.1,154.2,-7.6),(122.9,146,-9.8),(122.1,138,-12.9),
                (120.5,131,-14.8),(117.6,124.7,-16.3)]
    else:
        lead = bez((72,106,3.1),(65,116,4),(65,137,3),(54,146,1),12)
        trail = bez((77,93,-15),(60,92,-12),(54,118,-13),(48,137,-8),12)
        tips = [(59.4,165.3,1.4),(52.9,165.1,.32),(46.8,163,-.8),(42.6,159,-2.8),
                (40.3,153,-5.1),(39.7,147,-6.3),(40.6,141,-8.7),(42,135,-10.2),
                (43.6,129,-11.8),(45.7,124,-13.2)]
    side = 1. if outer else -1.
    if not high:
        # Far crane rolls its wrist, drawing the long feathers apart.
        for j in range(13):
            lead[j].z += 3.74*(j/12.)**1.5
            trail[j].y -= 4.84*(j/12.)
    rings = []
    def panel(i,t):
        return lead[i].lerp(trail[i],t)+Z*(4.9*sin(pi*t)*(.7+.3*sin(i*pi/12.)))
    for j in range(13):
        rings.append([panel(j,i/6.)+Z*(layer*.48) for layer in SIDES
                      for i in (range(7) if layer<0 else range(6,-1,-1))])
    g.piece(rings,lambda j,i,p:blend(WHITE,APRICOT,abs(i-6.5)/7.),
            SILK,"stretched silk")
    for r in (0,.31,.66,.98):
        g.tube([panel(i,r)+Z*.51 for i in range(13)],.252,BAMBOO,METAL,5,"wing spar")
    for j in range(1,13,2):
        g.tube([panel(j,t/6.)+Z*.52 for t in range(7)],.156,COPPER,METAL,4,"reed")
    for j,tip in enumerate(tips):
        p = panel(11-j//3,.03+j*.095)+Z*.34
        tip = V(tip)
        if not high:
            tip.y -= 2.91+j*.356 if outer else 2.48
            tip.z += 6.12*cos(j*.382)
        g.feather(p,tip,3.95 if outer else 3.24,side*(-1.8+.36*j),JET if j%3 else BLUE,BLACK)
    for j in range(1,13):
        p = panel(j,.123)+Z*.92
        q = trail[j]+V((side*(3.9+2.11*sin(j*.29)),-5.1,-2.22))
        if j<8:
            g.feather(p-Z*.94,q,3.41,side*1.41,BLUE,BLACK,False)
        g.feather(p+Z*.43,q.lerp(p,.127)+Z*3.11,3.82,
                  side*1.18,IVORY if j%3 else PEARL,SILK)
        g.feather(lead[j]+Z*.86,panel(j,.65)+Z*1.49-Y*1.9,
                  2.85,side*.95,PEARL if j%2 else IVORY,SILK,False)
    g.tube([p+Z*.62 for p in lead],[1.11-i*.066 for i in range(13)],
           LIGHT,SILK,6,"leading edge")


def trunk(g):
    # Nine stations along the keel. Black folded tail feathers emerge
    # behind the translucent flanks, between the long outstretched legs.
    data = ((87.,89.,-18.,1.31,1.48),(85.,92.,-15.,5.9,6.6),(83.,95.,-11.,9.71,8.9),
            (81.,96.,-7.,11.2,10.8),(78.,97.,-2.,12.64,12.67),(76.,98.,3.,11.79,12.04),
            (74.,99.8,6.5,8.91,9.66),(73.,102.,9.,5.22,5.21),(72.,102.,10.,1.97,2.38))
    def belly(j,a,scale=1.):
        x,y,z,w,h = data[j]
        return V((x+scale*w*cos(a),y+scale*h*sin(a),z))
    g.piece([[belly(j,i*tau/20.) for i in range(20)] for j in range(len(data))],
            lambda j,i,p: blend(PEARL[min(j,5)],WHITE,.38+.37*sin(i*tau/20.)),
            SILK,"silk breast",True)
    for j in (2,4,6):
        g.tube([belly(j,i*tau/20.,1.006) for i in range(21)],.171,
               BAMBOO,METAL,4,"breast rib")
    for i in range(10):
        a = pi*i/5.
        g.tube([belly(j,a,1.009) for j in range(len(data))],
               .157,COPPER,METAL,4,"silk seam")
    for i in range(9):
        x = 76.+i*2.83
        g.feather((82.+i*.36,96.,-11.77),(x,70.36+abs(i-4)*1.99,-23.49),
                  2.61,.54*(i-5),JET,BLACK)
    for i in range(8):
        g.feather((78.5+i*.74,98.,-4.16),(72.36+i*3.19,78.46+abs(i-4)*2.33,-17.7),
                  2.41,1.7,PEARL,SILK,False)
    for d in SIDES:
        x = 86.+d*4.48
        g.tube([(x-4.2,88,-8.1),(x,81.22,-12.94),(x+5.25,77.72,-17.81),
                (x+12.42,66.02,-22.34)],[1.59,1.36,.85,.53],INK,BLACK,7,"shin")
        g.ball((x+5.25,77.72,-17.81),(1.28,1.16,1.18),LAPIS,BLACK,"hock",8)
        for i in (-1,0,1):
            g.tube([(x+12.42,66.02,-22.34),(x+13.11+i*.52,64.95,-23.16),
                    (x+16.5+i*1.53,61.13+i*1.56,-24.86)],
                   [.46,.34,.106],INK,BLACK,5,"toe")


def portrait(g,high):
    # Curled throat, broad white nape and a line of black velvet descending
    # from the bill. The two silhouettes counterbalance each other above the arch.
    if high:
        path = bez((73.,101.,5.15),(64.6,110.4,10.7),(74.52,124.3,10.6),(56.1,126.6,14.47),18)
    else:
        path = bez((73.,101.,5.15),(61.4,108.7,9.87),(74.62,118.65,11.07),(56.1,126.6,14.47),18)
    rings = []
    for i,p in enumerate(path):
        axis = (path[min(i+1,18)]-path[max(0,i-1)]).normalized()
        u = axis.cross(Z).normalized()
        w = u.cross(axis)
        r = 3.43+2.73*max(0.,1.-i/6.)+.48*cos(i*.36)
        rings.append([p+(u*cos(k*pi/8.)+w*sin(k*pi/8.))*r for k in range(16)])
    g.piece(rings,lambda j,k,p: WHITE if k<4 or k>=12 else NAVY if k in (4,11) else INK,
            BLACK,"arched neck",True)
    for j in (1,3,11,13):
        g.tube([row[j] for row in rings],.181,
               CHALK if j in (1,13) else COPPER,SILK if j in (1,13) else METAL,4,"neck piping")
    for row in rings[2:-1:4]:
        g.tube(row+[row[0]],.116,AMBER,METAL,4,"neck constraint")
    # Tapered felt mask, cheek and coloured silk crown.
    g.ball((55.83,126.46,14.9),(6.23,5.1,4.95),
           [INK,INK,NAVY,NAVY,GRANITE,CHALK,WHITE],BLACK,"head",16)
    g.ball((56.2,129.47,14.56),(5.78,2.71,4.39),
           [APRICOT,LIGHT,WHITE,WHITE,WHITE,WHITE,CHALK],SILK,"white cap",13)
    g.ball((54.85,131.24,15.13),(4.52,2.017,3.33),
           [WINE,LACQUER,CREST,CREST,ROSE,CREST,LACQUER],RED,"crown",13)
    for i in (-1,0,1):
        g.feather((54.13,131.56,16.34+i*1.49),(60.74+i,133.63+i,15.97+i*1.79),
                  1.05,.45,(WINE,CREST,ROSE,CREST,CREST,LACQUER),RED,False)
    for d in SIDES:
        normal = V((-.38,.084,.941*d))
        p = V((53.17,127.25,14.9+d*4.01))
        for r,dz,h,tint,mat in ((1.61,0.,.67,INK,BLACK),(1.282,.348,.73,AMBER,METAL),
                                (.947,.781,.62,NIGHT,BLACK),(.281,1.32,.205,WHITE,FLAME)):
            k = p+normal*dz
            if mat==FLAME:
                k+=V((-.21,.41,0))
            g.disk(k,normal,r,r*.971,h,tint,mat,"amber eye",n=10)
        g.tube(bez((51.98,128.46,14.9+d*3.37),(54.65,129.08,14.9+d*4.54),
                   (57.02,128.87,14.9+d*4.34),(61.67,127.46,14.9+d*3.19),8),
               [.17,.33,.41,.44,.56,.62,.71,.818,.64],WHITE,SILK,5,"eye stripe")
    # Upper and lower mandibles have separate flattened keels.
    tip = 121.1 if high else 118.35
    for d in SIDES:
        rows = []
        for t,w,h in ((0,2.63,1.62),(.27,1.99,1.06),(.78,.674,.466),(1.,.147,.142)):
            c = V((52.36-12.49*t,125.54*(1.-t)+tip*t,16.49+7.73*t))
            rows.append([c+V((.52*u*w,d*(.038+v*h),.853*u*w))
                         for u,v in ((-1,0),(-.19,1.),(.614,.38),(.987,0.))])
        g.piece(rows,lambda j,i,p:((SUN,AMBER,COPPER,INK) if d>0 else
                                  (BAMBOO,COPPER,INK,NIGHT))[j],METAL,"bill")
    g.disk((50.32,126.11,18.93),Z,.57,.189,.18,INK,BLACK,"nostril",n=7)


def lantern(g, cx, cy, cz):
    # The cage hangs from a bridle over the belly. Silk is recessed behind
    # the ribs and the bottom cap carries a braided red-and-gold fringe.
    top = V((cx,cy+10.74,cz))
    for i in SIDES:
        g.tube([(cx+5.8*i,91.,cz-1.42),(cx+3.59*i,85.53,cz-.56),top],
               [.422,.327,.244],COPPER,METAL,5,"harness")
    section = [(-9.,2.4),(-7.82,6.15),(-5.91,8.53),(-3.06,10.27),(.0,10.91),
               (3.19,10.28),(6.09,8.43),(7.73,6.39),(9.01,2.38)]
    g.tiers([(cx,cy+t,cz,r,r) for t,r in section],20,
            [WINE,COPPER,AMBER,SUN,LIGHT,SUN,AMBER,COPPER,WINE],FLAME,"lantern",smooth=True)
    for k in range(10):
        a = k*tau/10
        g.tube([(cx+r*cos(a),cy+t,cz+r*sin(a)) for t,r in section],
               .172,BAMBOO,METAL,4,"bamboo")
    for d in SIDES:
        g.tiers([(cx,cy+d*t,cz,r,r) for t,r in
                 ((7.74,5.98),(8.26,6.24),(9.04,4.81),(9.4,1.43),(10.77,.786))],
                12,[WINE,AMBER,COPPER,SUN,BAMBOO],METAL,"cage cap")
    g.tiers([(cx,cy+t,cz,r,r) for t,r in
             ((-15.01,2.02),(-13.27,1.516),(-12.08,2.39),(-11.18,1.18),(-10.19,1.11))],
            8,[AMBER,LACQUER,CREST,ROSE,WINE],RED,"knot")
    for i in range(10):
        a = i*pi/5.
        g.tube([(cx+1.04*cos(a),cy-14.16,cz+1.04*sin(a)),
                (cx+1.78*cos(a)+.22,cy-17.99,cz+1.78*sin(a)),
                (cx+2.37*cos(a)+1.45,cy-23.89+1.22*sin(3*a),cz+2.37*sin(a))],
               [.61,.689,.33],CREST if i%2 else AMBER,RED if i%2 else METAL,4,"tassel")


def crane(g,side):
    high = side<0
    def place(p):
        x,y,z = p
        if not high:
            y = .941*y-5.8
        return V((side*x,y,z))
    g.place = place
    for outer in (True,False):
        wing(g,outer,high)
    trunk(g)
    portrait(g,high)
    lantern(g,73.9,68.3 if high else 67.66,1.73)
    g.place = V
    for d in SIDES:
        g.tube([(side*80.,18.5,d*6.),(side*83.,43.,d*7.3),
                place((86.61,87.,d*6.5))],.27,AMBER,METAL,5,"mooring")


def deck(x):
    return 22.06-15.36*(x/108.)**2


def vault(x):
    return 13.47-32.88*(x/54.)**2


def bow(g):
    # Stairs touch the arch through the dressed spandrels. Individual stones
    # form the two stepped faces around the parabolic opening.
    samples = [-54.+3.*i for i in range(37)]
    g.piece([[(x,h,z) for h,z in
              ((vault(x),-11.74),(vault(x),11.74),(deck(x)-.51,11.74),
               (deck(x)-.51,-11.74))] for x in samples],
            lambda j,i,p: GRANITE if i<2 else SHALE,ROCK,"arched soffit")
    for d in SIDES:
        g.piece([[(d*x,h,z) for h,z in
                  ((-19.67,-12.2),(-19.67,12.2),(deck(x)-.49,12.2),(deck(x)-.49,-12.2))]
                 for x in (54,63,72,81,90,99,108)],
                lambda j,i,p:GRANITE if i<2 else STONE,ROCK,"abutment")
        for face in SIDES:
            x,z = 80.*d,face*6.
            g.tiers([(x,y,z,r,r) for y,r in
                     ((12.56,3.61),(14.39,3.61),(15.46,2.31),(17.95,1.46),
                      (18.82,1.85),(19.61,1.56),(20.37,.21))],8,
                    [GRANITE,STONE,PINE,JADE,AMBER,SUN,COPPER],ROCK,"tether post",pi/8.)
            for j in range(3):
                x = (59.+j*19.)*d
                g.beam((x,-19.48,face*12.43),(x,deck(x)-.67,face*12.43),
                       6.13,3.63,GRANITE,ROCK,"quoin")
                for y in (-9.3,.38,deck(x)-2.61):
                    g.beam((x,y-.67,face*12.43),(x,y+.67,face*12.43),
                           7.23,4.15,STONE,ROCK,"key course")
    for face in SIDES:
        for i in range(18):
            a = -54.+6.*i
            g.piece([[(x,vault(x)+h,face*z) for h,z in
                      ((.07,11.24),(.07,13.21),(.69,13.84),(4.37,13.84),(4.89,12.68),(4.89,11.24))]
                     for x in (a+.037,a+3.,a+5.963)],
                    (CHALK,STONE,"938782")[i%3],ROCK,"voussoir")
        g.tube([(x,vault(x)+5.29,face*12.24) for x in samples],
               .63,JADE,ROCK,5,"jade moulding")
        for j in range(7):
            a = pi*(.09+.82*j/6.)
            g.feather((0,15.51,face*13.22),(7.66*cos(a),16.+5.26*sin(a),face*14.34),
                      .98,.16,IVORY,ROCK,False)
        g.disk((0,16.,14.12*face),Z*face,2.51,2.51,.893,AMBER,METAL,"arch boss",n=14)
    for i in range(54):
        x = -106.+4.*i
        g.beam((x-2.,deck(x)-.72,0),(x+2.,deck(x)-.72,0),
               1.46,27.3,CHALK if i%3 else STONE,ROCK,"limestone tread")
        for edge in SIDES:
            g.beam((x-1.88,deck(x)+.07,9.04*edge),(x+1.88,deck(x)+.07,9.04*edge),
                   .17,.64,JADE,ROCK,"tread inlay")
    for edge in SIDES:
        z = 12.72*edge
        for i in range(25):
            x = -108.+9.*i
            h = deck(x)
            g.tiers([(x,h+y,z,r,r) for y,r in
                     ((-1.,1.49),(.71,1.51),(1.36,.84),(5.18,.82),(5.83,1.47),(6.24,1.18))],
                    6,[GRANITE,STONE,JADE,PINE,AMBER,SUN],ROCK,"baluster",pi/6.)
            if not i%3:
                g.tiers([(x,h+y,z,r,r) for y,r in
                         ((6.17,1.16),(6.57,1.63),(7.88,1.91),(9.24,1.38),(9.73,.95))],
                        8,[LACQUER,CREST,AMBER,LIGHT,SUN],FLAME,"balustrade lamp")
                g.tiers([(x,h+y,z,r,r) for y,r in
                         ((9.32,1.51),(9.89,2.16),(10.37,1.04),(11.47,.21))],
                        6,[WINE,LACQUER,PINE,AMBER],METAL,"lamp hood")
            if i==24:
                continue
            for y,w,c in ((.42,.63,PINE),(2.02,.64,LACQUER),(5.34,.83,COPPER)):
                g.beam((x,h+y,z),(x+9.,deck(x+9.)+y,z),w,1.11,c,METAL,"rail")
            for side in SIDES:
                g.beam((x,h+3.63+side*1.58,z),(x+9.,deck(x+9.)+3.63-side*1.58,z),
                       .434,.61,AMBER,METAL,"reticulated gilt")


def review(path,parts):
    import numpy as np
    with path.open("rb") as src:
        magic,version,size,n,kind = struct.unpack("<4sIII4s",src.read(20))
        assert (magic,version,kind)==(b"glTF",2,b"JSON") and size==path.stat().st_size
        doc = json.loads(src.read(n))
        n,kind = struct.unpack("<I4s",src.read(8))
        assert kind==b"BIN\0" and n+src.tell()==size
        start = src.tell()
        def array(index):
            slot = doc["accessors"][index]
            view = doc["bufferViews"][slot["bufferView"]]
            width = {"SCALAR":1,"VEC3":3}[slot["type"]]
            dtype = {5125:"<u4",5126:"<f4"}[slot["componentType"]]
            count = width*slot["count"]
            assert "byteStride" not in view and count*4==view["byteLength"]
            src.seek(start+view["byteOffset"])
            return np.fromfile(src,dtype=dtype,count=count).reshape((-1,width))
        draws = []
        lo,hi = np.full(3,np.inf),np.full(3,-np.inf)
        crown,wing = -np.inf,np.inf
        peaks = [-np.inf,-np.inf]
        area = np.inf
        for primitive in doc["meshes"][0]["primitives"]:
            xyz = array(primitive["attributes"]["POSITION"])
            ix = array(primitive["indices"]).reshape(-1,3)
            assert np.isfinite(xyz).all() and ix.max()<len(xyz)
            lo,hi = np.minimum(lo,xyz.min(0)),np.maximum(hi,xyz.max(0))
            draws.append(len(ix))
            for side in SIDES:
                pts = xyz[xyz[:,0]*side>0.]
                if len(pts):
                    j = 0 if side<0 else 1
                    peaks[j] = max(peaks[j],float(pts[:,1].max()))
            for k in range(0,len(ix),8192):
                p = xyz[ix[k:k+8192]]
                u,v = p[:,1]-p[:,0],p[:,2]-p[:,0]
                area = min(area,float(np.linalg.norm(np.cross(u,v),axis=1).min())*.5)
                # Bound all faces, including any passing over the centre
                # with none of their vertices actually within the opening.
                half = np.maximum(p[:,:,0].min(1),-p[:,:,0].max(1))
                high = p[:,:,1].max(1)
                if (half<37.).any():
                    crown = max(crown,float(high[half<37.].max()))
                if (high>=38.).any():
                    wing = min(wing,float(half[high>=38.].min()))
    print("CHECK",sum(draws),lo,hi,crown,wing,area,peaks,flush=True)
    assert (lo>=(-126.,-20.,-26.)).all() and (hi<=(126.,184.,26.)).all()
    assert crown<=34. and wing>=37. and peaks[0]>peaks[1]+9.
    assert len(draws)==6 and 0<sum(draws)<=55000 and area>0.
    return dict(file=path.name,bytes=size,draws=len(draws),triangles=sum(draws),parts=parts,
                triangles_by_draw=draws,min=lo.tolist(),max=hi.tolist(),tips=peaks,
                min_triangle_area=area,central_bridge_top_m=crown,clear_half_width_m=wing)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    g = Festival("The celestial pair")
    bow(g)
    for side in SIDES:
        crane(g,side)
    materials = [
        material("Cut granite and jade",.79),
        material("Painted cane and brass",.46,.21,(.035,.008,.001)),
        material("Ivory silk",.73,.014,(.29,.159,.072)),
        material("Velvet",.52,.048,(.002,.003,.011)),
        material("Fire lanterns",.41,.02,(1.,.341,.031)),
        material("Vermilion",.56,0.,(.42,.012,.016))]
    obj = g.finish(materials,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/"cranes.glb"
    painted_glb(obj,path)
    stats = review(path,dict(g.parts))
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"lantern_cranes.blend"))=={"FINISHED"}
    (QA/"glb-audit.json").write_text(json.dumps(stats,indent=2),encoding="utf-8")
    print("PASS The celestial pair",stats["triangles"],stats["tips"],flush=True)


if __name__=="__main__":
    build()
