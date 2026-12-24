"""White Rose Palace. Blender 4.5 -b --factory-startup --threads 2 -P this_file.py [-- --preview].

Hand-authored basin, two-storey arcaded ring, crossing and astronomical rose.
All construction coordinates are in Godot metres (+Z faces the bridge).
"""
import json
from math import cos, hypot, pi, sin, tau
from pathlib import Path
from random import Random
import struct
import sys

import bpy
from mathutils import Vector

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cinder_fortress import Frame, POINTS, FACES, TINTS, facet

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / "artifacts/grand-prix/world-tour/qa/frost_palace"
GLB = ROOT / "godot/art/frost/palace.glb"
RNG = Random(51264)
SNOW, RIME, PEARL, IVORY, SHADE = "FBFDFF", "CDE5FF", "F6F3F5", "EDDCBE", "A6B6D9"
FROST, STONE, STONE2, SLATE = "9DE8FF", "728AB4", "516C99", "384B78"
ROOF, RIDGE, SHINGLE, INK = "283F86", "5774B3", "132C63", "192543"
COPPER, GOLD, GILT, OCHER = "C08431", "FFD166", "FFF19A", "A96529"
RUBY, SCARLET, VELVET = "9C0E3C", "D81A46", "670D39"
PANE, STAR, GLASS, JADE = "FFDF89", "FFE878", "2D8CEB", "90E5F6"
CLIFF = ("525A82", "687DA3", "49658C", "809BC8", "53638B")
ICE = ("96DEF6", "54B4D8", "5797D7", "88BCEA", "6CCDE0")
TILE = (ROOF, SHINGLE, RIDGE, ROOF, SHINGLE, ROOF, RIDGE, ROOF)


def block(f, x, y, z, w, h, d, color):
    left, right = x-w/2, x+w/2
    f.panel([(left,y),(right,y),(right,y+h),(left,y+h)], z-d/2,z+d/2,color)


def ribs(f, a, b, depth, width, color, n=5):
    """Faceted staffs between two points, for roof seams and flying ribs."""
    p, q = Vector(a), Vector(b)
    axis = (q-p).normalized()
    x = axis.orthogonal().normalized()
    y = axis.cross(x)
    def ring(center):
        return [f.vertex(*(center + width*x*cos(t*tau/n) + depth*y*sin(t*tau/n))) for t in range(n)]
    low, high = ring(p), ring(q)
    f.connect(low, high, color)
    facet(low[::-1], color)
    facet(high, color)


def lancet(f, x, bottom, z, width, height, warm=True, tracery=False):
    # Three pointed recesses expose the masonry jamb, gilded fillet and stained glass.
    for scale, push, tint in [(1.20,.1,SHADE),(1.07,.24,COPPER),(1.,.34,INK),(.81,.42,PANE if warm else GLASS)]:
        a = width*.5*scale
        y = bottom+height-width*.94
        b = bottom+(1.-scale)*width*.4
        f.panel([(x-a,b),(x+a,b),(x+a,y),(x+a*.72,y+a*.82),
                 (x,y+a*1.88),(x-a*.72,y+a*.82),(x-a,y)],z-.2,z+push,tint)
    if tracery:
        y = bottom+height*.7
        f.stripe((x,bottom),(x,bottom+height-width*.24),width*.074,z+.6,SLATE)
        f.stripe((x-width*.5,y),(x+width*.5,y),width*.072,z+.63,OCHER)
        f.diamond(x,y,width*.23,width*.38,z+.6,z+.77,GOLD)
        f.diamond(x,y,width*.15,width*.23,z+.73,z+.87,JADE)


def pennant(f, w, h):
    # A pointed brocade banner with a folded velvet lining, embroidered spine and selvedge.
    ribs(f, (-w*.65,0,.3),(w*.65,0,.3),w*.052,w*.052,GOLD,6)
    def knot(u,v,lining=0.):
        return f.vertex(w*(u-.5),-v*h+w*.68*abs(u-.5)*v**3,
                        .5+w*(.056*sin(5*pi*u)-.18*v+.11*v*v)-lining)
    for i in range(12):
        a,b = i/12,(i+1)/12
        for k,l in [(0,.88),(.88,.91),(.91,1)]:
            color = GOLD if i in [1,10] or k == .88 else (RUBY,SCARLET,RUBY,VELVET)[i%4]
            face = [knot(a,l),knot(b,l),knot(b,k),knot(a,k)]
            facet(face,color)
            facet([knot(a,k,.035),knot(b,k,.035),knot(b,l,.035),knot(a,l,.035)],VELVET)
    f.diamond(0,-h*.36,.23*w,.37*w,.49,.67,GOLD)
    f.diamond(0,-h*.36,.15*w,.24*w,.67,.83,VELVET)
    f.diamond(0,-h*.36,.08*w,.17*w,.82,.93,GILT)


def ice_basin(f):
    """Eroded waterline and irregular slabs climbing into the foot of the arcade."""
    count = 52
    radii = [RNG.uniform(.95,1.1) for _ in range(count)]
    last = []
    for y,r,drift,tints in [(-7,80,0,CLIFF),(3,76,3,ICE),(15,68,7,CLIFF),(30,63,8,CLIFF),
                             (42,62,1,ICE),(45,64,0,(SNOW,RIME))]:
        ring = []
        for i in range(count):
            a = tau*i/count + sin(i*26.5+y*.03)*.024
            rad = r*radii[i]+RNG.uniform(-2,2)
            ring.append(f.vertex(rad*sin(a),y+RNG.uniform(-.6,1)*drift,rad*cos(a)))
        if last:
            for j in range(count):
                facet([last[j-1],last[j],ring[j]],RNG.choice(tints))
                facet([last[j-1],ring[j],ring[j-1]],RNG.choice(tints))
        last = ring
    facet(last,SNOW)
    for i in range(72):
        a = i*tau/72+RNG.uniform(-.026,.026)
        height = 8+19*abs(sin(2.65*a+.7))**2+RNG.uniform(1,9)
        center = f.child(yaw=a).child(z=RNG.uniform(67,87))
        r = RNG.uniform(5,11)
        base = RNG.uniform(.55,.94)
        center.tower(6,(-4,r*1.43),[(height*.17,r,CLIFF),(height*.72,r*.94,ICE if i%4==1 else CLIFF),
                                     (height,r*base,ICE),(height+.4,r*base*1.13,RIME),
                                     (height+2.5,r*.35,SNOW)],yaw=a*.42)
        if i%3 == 1:
            for k in range(4):
                shard = center.child(x=RNG.uniform(-.45,.45)*r,z=.75*r)
                shard.tower(5,(height*RNG.uniform(.43,.79),.035),[(height+1,RNG.uniform(.6,1.3),ICE)])


def through_arch(f, a, sill, spring, apex, depth):
    """Full thickness extrados, radial keystones and an actual void between piers."""
    crown = apex+1.4
    for sign in [-1,1]:
        def pt(u):
            return sign*a*(1-u**1.8),spring+(apex-spring)*u
        for i in range(5):
            p,q = pt(i/5),pt((i+1)/5)
            f.panel([p,q,(q[0],crown),(p[0],crown)],-depth,depth,PEARL if i%2 else IVORY)
            f.stripe(p,q,.78,depth+.23,GOLD,.76)
        col = f.child(x=sign*a)
        col.tower(6,(sill-2,2.28),[(spring-1,1.7,(PEARL,IVORY)),(spring-.65,2.17,SHADE),
                                  (spring,2.33,GOLD),(spring+.7,2.33,PEARL)])


def arcade(f):
    # A continuous subterranean viaduct and an inhabited lantern gallery above it.
    n, radius = 24,89
    span = radius*sin(pi/n)/cos(pi/n)
    for i in range(n):
        sector = f.child(yaw=i*tau/n)
        bay = sector.child(z=radius)
        through_arch(bay,span+.02,1,16,26,4.1)
        block(bay,0,27,0,2*span+1.5,1.9,10.7,SNOW)
        block(bay,0,27,-7,2*span,1.65,21,STONE)
        for j in [-1,1]:
            through_arch(bay.child(x=j*span*.5),span*.5,29,34.6,41,3.5)
        block(bay,0,42,-8,span*2+.35,1.5,23,SHADE)
        block(bay,0,43.1,-10,span*2+1,1.8,29.6,SNOW)
        block(bay,0,46.5,4,span*2+1,.8,1,GOLD)
        for k in range(-3,4):
            block(bay,k*span/3.45,44,4,.75,2.7,.94,IVORY)
        pilaster = sector.child(yaw=.5*tau/n).child(z=radius/cos(pi/n))
        pilaster.tower(8,(-4,9.8),[(4,8.5,STONE),(6,7.7,SHADE),(6.7,7.89,SNOW),
                            (8,7.22,IVORY),(24.8,5.1,(PEARL,SHADE,IVORY)),(26.1,6.7,SHADE),
                            (27.4,6.64,GOLD),(28.8,6.79,SNOW),(30,5.1,PEARL),
                            (42,4.8,IVORY),(43,5.36,COPPER),(45,5.4,SNOW)])
        if i%3 == 0:
            pennant(pilaster.child(y=42,z=6.46),6.4,20)
        else:
            lancet(pilaster,0,31,4.63,3.05,9.34,True)
        if i%3 == 1:
            pilaster.tower(8,(43,4.94),[(52,4.14,IVORY),(53,4.47,GOLD),(54,4.6,SNOW),
                                          (56,3.3,TILE),(65,.55,TILE),(68,.07,GOLD)])
            lancet(pilaster,0,45,4.08,2.22,6,True)
        else:
            pilaster.tower(6,(44,2.9),[(48,2.,IVORY),(49,2.5,GOLD),(51,1.61,PANE),(53,.18,GOLD)])
        for j in range(5):
            icicle = bay.child(x=RNG.uniform(-span,span),z=4.83)
            icicle.tower(5,(27-RNG.uniform(1.6,7.3),.03),[(28.36,RNG.uniform(.23,.7),ICE)])



def ice_spurs(f):
    """Windswept snow and split shelves projecting beyond the submerged arcade."""
    polar = Random(932)
    # A higher crystalline western shoulder faces the glacier.
    slopes = [3,1,8,19,13,8,5,4,2,3,26,13,7,1,4,12,7,2,1,8,19,29,24,11]
    for i,peak in enumerate(slopes):
        sector = f.child(yaw=(i+.56)*tau/24)
        for k in range(4):
            x = (k-1.5)*5.92+polar.uniform(-1.3,1.3)
            height = peak*polar.uniform(.67,1.14)+(2 if k==2 else 0.)
            rock = sector.child(x=x,z=polar.uniform(95.4,97.05))
            skew = polar.uniform(-.14,.14)*height
            wid = polar.uniform(4.4,6.94)
            phase = polar.uniform(-1,1)
            points = [(sin(phase+j*tau/7)*wid*polar.uniform(.78,1.13),
                       cos(phase+j*tau/7)*polar.uniform(4.6,6.15)) for j in range(7)]
            prev = None
            for y,width,recess,hues in [
                (-3,1.,.0,CLIFF),(.08*height,.99,-.16,CLIFF),
                (.62*height,.83,-.65,ICE if k==2 else CLIFF),
                (.91*height,.65,-1.26,ICE),(.94*height,.79,-1.26,(RIME,SNOW)),
                (height+.86,.49,-1.42,(SNOW,SNOW,RIME))]:
                loop = [rock.vertex(a*width+skew*max(0,y/height),y-b*.127+height*.021*a,
                                    b*width+recess) for a,b in points]
                if prev:
                    rock.connect(prev,loop,hues)
                prev = loop
            facet(loop,SNOW)
            if height>15:
                for j in range(3):
                    icicle = rock.child(x=polar.uniform(-1.35,1.35)+skew,z=2.48)
                    icicle.tower(5,(height*polar.uniform(.38,.57),.035),
                                  [(height*.77,.73,ICE),(height*.87,1.2,RIME)])


def finial(f, r):
    f.tower(6,(-.1,r*.61),[(.5*r,.6*r,COPPER),(r,r,GOLD),(1.47*r,.65*r,STAR),
                            (1.86*r,.38*r,GOLD),(4.18*r,.04,GILT)])


def turret(f, r, h, roof, detailed=False):
    """Octagonal chancel with a bell-cast roof and golden ridges."""
    ledge = min(h*.27,r*1.84)
    shoulder = h-ledge
    f.tower(8,(-2,r*1.15),[(.9,r*1.16,STONE),(2.5,r,SNOW),(shoulder-2,r,(SHADE,PEARL,IVORY)),
                  (shoulder-1,r*1.14,STONE),(shoulder,r*1.2,GOLD),(shoulder+.84,r*1.19,SNOW),
                  (shoulder+1,r,STONE),(h-1.5,r,(IVORY,PEARL)),(h-.64,r*1.11,SHADE),
                  (h,r*1.16,GOLD),(h+.47,r*1.14,SNOW)])
    ring = [(h+.3,r*1.21),(h+roof*.10,r*.96),(h+roof*.32,r*.62),
            (h+roof*.75,r*.21),(h+roof*.94,r*.082)]
    f.tower(8,ring[0],[(y,w,TILE) for y,w in ring[1:]])
    finial(f.child(y=ring[-1][0]),r*.133)
    for j in range(8):
        face = f.child(yaw=j*tau/8)
        ridge = face.child(yaw=pi/8)
        for k in range(2 if not detailed else 4):
            a,b = ring[k],ring[k+1]
            tol = .014*r
            ribs(ridge,(0,a[0],a[1]),(0,b[0],b[1]),tol,tol,GOLD if j%2==0 else RIME,4)
        # Patchy snow laps up the eastern faces of the lead roofs.
        if j in [1,3,4,7]:
            low = ring[0][1]*cos(pi/8)
            reach = {1:.54,3:.87,4:.31,7:.57}[j]
            front = [face.vertex(r*x,h+.65,low+.11) for x in (-.44,.45)]
            middle = [face.vertex(r*x,h+roof*.10,r*.96*cos(pi/8)+.14) for x in (-.29,.28)]
            tip = face.vertex(.15*r,h+roof*(.10+.22*reach),r*(.96-.34*reach)*cos(pi/8)+.15)
            facet([*front,middle[1],middle[0]],SNOW)
            facet([*middle,tip],RIME)
        if j%2 == 0 or detailed:
            lancet(face,0,shoulder+ledge*.16,r*.927,r*.39,ledge*.73,j%3!=2,detailed)
        if detailed:
            # Hooded dormer just above the cornice.
            face.panel([(-r*.23,h+.14),(r*.23,h+.14),(r*.23,h+.15*roof),
                        (0,h+.256*roof),(-r*.23,h+.15*roof)],.3*r,.98*r,PEARL,GOLD,.19)
            lancet(face,0,h+.96,r*.98,r*.235,roof*.157,j%2==0)
            ribs(ridge,(0,2.4,r),(0,shoulder,r),r*.055,r*.055,SHADE,5)
            lancet(face,0,5,r*.926,r*.41,shoulder*.72,j%2==1)
        elif j%2 == 0:
            lancet(face,0,2.8,r*.926,r*.33,shoulder*.67,j!=0)


def rosette(f, primary=True):
    """Twelve radial tracery windows behind the embossed frost star."""
    def polar(i, radius, count=12):
        return sin(tau*i/count)*radius,cos(tau*i/count)*radius
    def roundel(radius, z, color, edge):
        f.panel([polar(i,radius,48) for i in range(48)],z-.66,z,color,edge,.034)
    roundel(24,.61,SHADE,IVORY)
    roundel(22.6,1.14,GOLD,GILT)
    roundel(21.25,1.51,INK,OCHER)
    roundel(19.6,1.94,RIDGE,GOLD)
    roundel(18.5,2.15,SHINGLE,GLASS)
    for i in range(12):
        tint = GLASS if i%2 else ROOF
        f.panel([polar(i,2),polar(i-.32,12),polar(i-.16,15.4),polar(i,17.67),
                 polar(i+.16,15.4),polar(i+.32,12)],2.1,2.38,tint,GOLD,.14)
        f.panel([polar(i,19.3),polar(i+.087,20.4),polar(i,21.25),polar(i-.087,20.4)],
                1.9,2.4,STAR)
        a,b = polar(i+.5,8.4),polar(i+.5,18.1)
        f.stripe(a,b,.28,2.55,COPPER,.48)
        if i%2 and primary:
            f.panel([polar(i,5),polar(i-.16,10),polar(i,15),polar(i+.16,10)],2.4,2.84,STAR)
            continue
        f.stripe(polar(i,1.3),polar(i,17.7),1.23,2.88,STAR,.47)
        for side in [-1,1]:
            f.stripe(polar(i,8.3),polar(i+side*.63,13.45),1.02,2.92,GOLD,.48)
            f.stripe(polar(i,12.43),polar(i+side*.37,16.28),.84,2.94,GILT,.47)
        f.panel([polar(i,14.3),polar(i-.166,16.86),polar(i,19.21),polar(i+.166,16.86)],2.84,3.21,GOLD)
    roundel(5.8,3.1,GOLD,GILT)
    roundel(4.62,3.5,ROOF,COPPER)
    f.diamond(0,0,2.21,4.66,3.41,3.93,STAR)
    if primary:
        for a,r in [(2.15,15),(10.22,10.8)]:
            f.stripe((0,0),polar(a,r),.63,4.04,GILT,.96)
        f.diamond(0,0,.94,1.36,4,4.55,GOLD)


def nave(f):
    f.tower(12,(32,75),[(42,75,STONE),(43,76,IVORY),(45,76,SNOW)])
    f.tower(16,(43,54),[(48,54,PEARL),(49,55,GOLD),(51,55,SNOW)])
    # Offset half-gables avoid a z-fighting rear skin in the nave.
    for side in [0,pi]:
        front = f.child(yaw=side)
        front.panel([(-32,48),(32,48),(32,119),(0,155),(-32,119)],-.4,42,PEARL)
        for y in [51,55,130]:
            if y<100:
                block(front,0,y,42,64,1.38,3.4,GOLD if y==55 else SHADE)
        for sign in [-1,1]:
            ribs(front,(0,155,43),(sign*32,119,43),2,1.5,IVORY,6)
            ribs(front,(0,151,44),(sign*30,117,44),.66,.94,GOLD,6)
            ribs(front,(0,145,44),(sign*27,116,44),.62,.64,SLATE,6)
            ribs(front,(sign*26,48,43),(sign*26,124,43),2,2,IVORY,8)
            ribs(front,(sign*25,48,45),(sign*25,123,45),.48,.6,GOLD,5)
            block(front,sign*30,44,43,5,73,6,SHADE)
            lancet(front,sign*16,57,42,7.57,22,False,True)
            lancet(front,sign*22,57,42,4,24,True)
            turret(front.child(x=sign*29,y=115,z=42),5.4,19.5,30)
            turret(front.child(x=sign*16,y=131,z=42),3,11.5,22)
        lancet(front,0,54,42,18.7,27.7,True,True)
        rosette(front.child(y=104,z=42.8),side==0)
        front.diamond(0,137,4.21,8,42,43,ROOF,GOLD)
        front.diamond(0,137,1.32,3.81,43,43.4,STAR)
        # Stepped processional stair and gabled side lanterns.
        for k in range(10):
            block(front,0,44.3,72-2.36*k,22.65-.35*k,1.1+k*.89,2.65,PEARL if k%2 else RIME)
        for sign in [-1,1]:
            turret(front.child(x=sign*13.8,y=44,z=60),4.6,20.,24.)
        for j in range(4):
            x = (-25.5+17*j)
            flank = front.child(yaw=pi/2)
            block(flank,x,47,32,17,74,2.1,PEARL)
            lancet(flank,x,63,33.1,10,49,j%2==0,True)
            # Buttresses in the side walls, sweeping down onto the lateral aisles.
            buttress = flank.child(x=x,yaw=-pi/2)
            buttress.panel([(31,92),(39,86),(47,75),(55,66),(66,60),(66,76),
                            (55,83),(47,91),(40,105),(31,115)],-1.7,1.7,IVORY)
            for p,q in zip([(31,115),(40,105),(47,91),(55,83)],[(40,105),(47,91),(55,83),(66,76)]):
                ribs(buttress,(*p,0),(*q,0),1.65,1.65,SNOW,5)
            out = flank.child(x=x,z=62,y=43.4)
            turret(out,5.3,34.5,24.)
        # Pitched slate slopes with standing seams and snowy eaves.
        slope = front.child(yaw=pi/2)
        for j in range(8):
            bottom = 119+4.55*j
            z = 34-4.25*j
            for y,w in [(bottom,z),(bottom+4.55,z-4.25)]:
                if y == bottom:
                    base = [slope.vertex(x,y,w) for x in (-43,43)]
                else:
                    facet(base+[slope.vertex(x,y,w) for x in (43,-43)],TILE[j])
            ribs(slope,(-43,bottom,z),(43,bottom,z),.43,.48,SNOW if j%3==0 else RIDGE)
        for sign in [-1,1]:
            turret(front.child(x=sign*38,y=44,z=35),8.6,63,44,True)
            turret(front.child(x=sign*48,y=44,z=16),10.7,76,55,True)
            pennant(front.child(x=sign*38,y=82,z=44.4),6.5,23)
            turret(front.child(x=sign*39,y=44,z=59),7.3,38,33)
            turret(front.child(x=sign*56,y=44,z=47),6.6,36,33)
            turret(front.child(x=sign*24,y=108,z=13),7.74,35,47)
    # The crossing rises above the gabled ridge on all four approaches.
    turret(f.child(y=133),19,38.5,57.5,True)
    for j in range(8):
        ridge = f.child(yaw=j*tau/8+pi/8).child(y=134,z=18.3)
        turret(ridge,3.5,31,26.)
    finial(f.child(y=225.1),2.75)


def validate():
    raw = GLB.read_bytes()
    magic, version, total, length = struct.unpack_from("<4s3I",raw)
    assert magic == b"glTF" and version==2 and total==len(raw)
    doc = json.loads(raw[20:20+length])
    blob = memoryview(raw)[20+length+8:]
    surfaces = [prim for mesh in doc["meshes"] for prim in mesh["primitives"]]
    triangles = 0
    radius = 0.
    top = -1.
    for primitive in surfaces:
        triangles += doc["accessors"][primitive["indices"]]["count"]//3
        assert "COLOR_0" in primitive["attributes"]
        a = doc["accessors"][primitive["attributes"]["POSITION"]]
        view = doc["bufferViews"][a["bufferView"]]
        start = a.get("byteOffset",0)+view.get("byteOffset",0)
        for i in range(a["count"]):
            x,y,z = struct.unpack_from("<3f",blob,start+i*view.get("byteStride",12))
            radius = max(radius,hypot(x,z))
            top = max(top,y)
    stats = dict(triangles=triangles,surfaces=len(surfaces),radius=round(radius,3),peak=round(top,3),
                 bytes=total,facade="+Z",rose_center=[0,104,42.8],origin="lake level")
    print("WHITE ROSE",stats,flush=True)
    assert triangles < 180000 and len(surfaces)<14
    assert radius <= 105 and 225<=top<=244
    (QA/"geometry.json").write_text(json.dumps(stats,indent=2)+"\n")


def build():
    root = Frame()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for stage in [ice_basin,arcade,nave,ice_spurs]:
        stage(root)
        print("Palace",stage.__name__,sum(len(face)-2 for face in FACES),"triangles",flush=True)
    geo = bpy.data.meshes.new("White Rose Court")
    geo.from_pydata(POINTS,[],FACES)
    geo.update()
    assert not geo.validate(verbose=True)
    obj = bpy.data.objects.new("Snowflake clock and the island of bells",geo)
    bpy.context.collection.objects.link(obj)
    for name,rough,metal,light in [
        ("Moonstone",.76,0,None),("Vermeil",.37,.37,None),("Lantern",.4,.08,(1,.5,.093,1)),
        ("Snowlight",.3,.12,(1,.61,.13,1)),("Ultramarine",.28,0,(.037,.16,.48,1)),
        ("Rime",.34,.08,None)]:
        mat = bpy.data.materials.new(name)
        mat.use_nodes = True
        mat.use_backface_culling = True
        tree = mat.node_tree
        shader = tree.nodes["Principled BSDF"]
        shader.inputs["Roughness"].default_value = rough
        shader.inputs["Metallic"].default_value = metal
        if light:
            shader.inputs["Emission Color"].default_value = light
            shader.inputs["Emission Strength"].default_value = 1.27 if name=="Lantern" else .82
        paint = tree.nodes.new("ShaderNodeVertexColor")
        paint.layer_name = "Pigment"
        tree.links.new(paint.outputs["Color"],shader.inputs["Base Color"])
        geo.materials.append(mat)
    paint = geo.color_attributes.new(name="Pigment",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(geo.polygons,TINTS):
        if c in [GOLD,COPPER,GILT,OCHER]:
            poly.material_index = 1
        elif c in [PANE,STAR,GLASS]:
            poly.material_index = 2+[PANE,STAR,GLASS].index(c)
        elif c in ICE or c in [SNOW,FROST,RIME]:
            poly.material_index = 5
        # The shared panel primitive designates its recessed surfaces by these tints.
        hue = {"292438":STONE,"181721":SLATE,"885338":OCHER}.get(c,c)
        color = bytes.fromhex(hue)
        variation = RNG.uniform(.941,1.)
        for idx in poly.loop_indices:
            y = POINTS[geo.loops[idx].vertex_index][2]
            bounce = max(0.,min(1.,(34-y)/34))
            paint.data[idx].color_srgb = tuple(min(1,v/255*variation+bounce*i)
                                                for v,i in zip(color,(0,.063,.091)))+(1.,)
    geo.calc_loop_triangles()
    bad = [t.index for t in geo.loop_triangles if t.area<1e-7]
    print("Surface check",len(bad),"degenerates",flush=True)
    assert not bad
    QA.mkdir(parents=True,exist_ok=True)
    GLB.parent.mkdir(parents=True,exist_ok=True)
    bpy.context.scene.render.engine = "CYCLES"
    bpy.context.scene.cycles.device = "CPU"
    bpy.context.preferences.filepaths.save_version = 0
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"palace.blend")) == {"FINISHED"}
    assert bpy.ops.export_scene.gltf(filepath=str(GLB),export_format="GLB",export_yup=True,
                                     export_lights=False,export_cameras=False) == {"FINISHED"}
    validate()


def preview():
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 12
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.render.resolution_x = 690
    scene.render.resolution_y = 740
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Pale winter sky")
    scene.world.color = (.41,.55,.82)
    bpy.ops.object.light_add(type="SUN",location=(100,-80,140))
    lamp = bpy.context.object
    lamp.data.energy = 3.2
    lamp.data.angle = .1
    lamp.data.color = (1,.77,.57)
    lamp.rotation_euler = (-lamp.location).to_track_quat("-Z","Y").to_euler()
    bpy.ops.object.camera_add()
    scene.camera = bpy.context.object
    scene.camera.data.lens = 51
    scene.camera.data.clip_end = 2000
    for name,pos in [("bridge",(0,-396,24)),("west",(-341,241,128))]:
        scene.camera.location = pos
        scene.camera.rotation_euler = (Vector((0,0,106))-scene.camera.location).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath = str(QA/(name+".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    build()
    if "--preview" in sys.argv:
        preview()
