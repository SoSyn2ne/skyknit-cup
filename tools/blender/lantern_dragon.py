"""The dancing lantern dragon at the last bend of Moonlit City.

Positive Z is forward. The articulated silhouette, lighting beads and raised
foil scales are modelled around a twice-coiling cane frame in local metres.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, ROOT, V, X, Y, Z, bez, inspect, material, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/lantern"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/lantern_dragon"
SILK, FOIL, FIRE, LOTUS, TIDE = range(5)
INK, WINE, CRIMSON, CORAL, PINK = "100f2d", "631642", "da2043", "ff5941", "ffa5a6"
COPPER, GOLD, SUN, IVORY = "96382b", "fca427", "ffd651", "fff1ba"
PINE, JADE, TEAL, MINT, ICE = "082d50", "086579", "01b6b7", "3df2cf", "c7fafa"
SIDES = (-1,1)


def spine(t):
    return V((13.8*cos(tau*2*t),9.1*cos(3*pi*(t-1)),150*t-79))


def frame(t):
    axis = V((-13.8*tau*2*sin(tau*2*t),-9.1*3*pi*sin(3*pi*(t-1)),150.)).normalized()
    right = Y.cross(axis).normalized()
    up = axis.cross(right)
    tilt = .23*sin(4*pi*t)
    return right*cos(tilt)+up*sin(tilt),up*cos(tilt)-right*sin(tilt),axis


def scale(t):
    return .81+5.73*max(.0,t)**.59+.61*sin(pi*t)


def shell(t,a,h=0.):
    right,up,_ = frame(t)
    r = scale(t)+h
    return spine(t)+r*(right*sin(a)+up*cos(a))


def plume(g,control,normal,width,color,mat=SILK,n=6,part="mane"):
    """A ridged flame tapers through its curved path into a flick of foil."""
    path = bez(*control,n=n)
    normal = V(normal).normalized()
    rings = []
    for i,p in enumerate(path):
        t = i/n
        f = (path[min(i+1,n)]-path[max(0,i-1)]).normalized()
        side = normal.cross(f).normalized()
        face = f.cross(side)
        w = width*(.045+sin(pi*(.17+.83*t))**.92*(1.28-.68*t))
        rings.append([p+side*w*x+face*w*y for x,y in
                      ((-1,0),(-.38,.28),(.03,.46),(.71,.23),(1.,0.),(0.,-.22))])
    g.piece(rings,lambda j,i,p:tone(color,(.63,.89,1.32,1.13,.82,.57)[i]),mat,part)


def loop(g,points,width,color,mat=FOIL,part="gold thread"):
    # Sweep a rectangular bead over a closed line with a known outside.
    rings = []
    for p,u,v in points:
        rings.append([p+width*(u*x+v*y) for x,y in ((-1,0),(0,.8),(1,0),(0,-.8))])
    start = len(g.vertices)
    g.piece(rings,color,mat,part)
    del g.faces[-2:],g.materials[-2:]
    last = start+(len(rings)-1)*4
    for i in range(4):
        j = (i+1)%4
        g.faces.append((last+i,last+j,start+j,start+i))
        g.materials.append((mat,False))


def lamella(g,t,a,row,column):
    # Individual panels overlap on their trailing tips. The first band is
    # recessed, the second a chased rim and the inner one illuminated silk.
    footprint = [(0,-.78),(.78,-.45),(1.,-.02),(.8,.33),(0.,.62),
                 (-.8,.33),(-1.,-.02),(-.78,-.45)]
    underside = cos(a)<-.635
    if underside:
        color,mat = (IVORY if row%2 else SUN),FIRE
    elif abs(sin(a))>.92:
        color,mat = (CORAL if row%3 else PINK),LOTUS
    elif cos(a)>.92:
        color,mat = CORAL,LOTUS
    else:
        color,mat = (MINT,TEAL,JADE,TEAL,ICE)[(row+3*column)%5],TIDE
    f = .56+scale(t)*.083
    def vertex(k,h,x,y):
        return shell(t+.036*y*k,a+.324*x*k,f*(h-.09*y))
    rings = [[vertex(k,h,x,y) for x,y in footprint]
             for k,h in ((1.,-.35),(1.,.24),(.81,.35),(.21,.66))]
    start = len(g.materials)
    g.piece(rings,lambda j,i,p:(PINE,COPPER if row%3 else GOLD,
                                GOLD if underside else SUN,color)[j],
            FOIL,"illuminated scale")
    for k in range(16,24):
        g.materials[start+k] = (mat,False)
    g.materials[-1] = (mat,False)


def skin(g):
    g.piece([[shell(i/80,tau*j/18) for j in range(18)] for i in range(81)],
            lambda j,i,p:WINE if 5<i<13 else PINE,SILK,"cane lantern core",True)
    for row in range(25):
        t = .081+.036*row
        for i in range(10):
            lamella(g,t,tau*(i+.5*(row%2))/10,row,i)
    for t in (.061,.195,.409,.626,.841,.963):
        right,up,forward = frame(t)
        loop(g,[(shell(t,a,.59),forward,right*sin(a)+up*cos(a))
                for a in (j*tau/22 for j in range(22))],.21,GOLD)
    for s in SIDES:
        for a,color,mat,w in ((1.31,GOLD,FOIL,.21),(1.82,SUN,FIRE,.137)):
            path = [shell(.04+i*.0096,s*(a+.079*cos(i*.64)),.56) for i in range(100)]
            g.tube(path,w,color,mat,n=5,detail="lateral piping")
        for i in range(11):
            t = .126+.076*i
            axis = frame(t)[0]*s
            g.disk(shell(t,s*pi/2,.59),axis,.53,.51,.44,SUN,FIRE,n=7)
    # The fire ridge grows into a crest near the head. Stagger the lean
    # of the blades, following the local up vector at each bend.
    for j in range(25):
        t = .041+j*.0366
        r,u,f = frame(t)
        p = shell(t,0.,-.22)
        height = 2.12+scale(t)*.71+1.53*sin(j*2.21)
        flame = [p,p+u*height*.78+f*1.1,p+u*height*.64-f*4.81,
                 p+u*height-f*5.17+r*(1.11*sin(j*2.21))]
        plume(g,flame,r,.85+.78*t,CORAL,LOTUS,5,"dorsal fire")
        if j%2:
            g.tube(bez(*flame,n=6),[.55,.53,.5,.41,.37,.18,.08],SUN,FIRE,n=5,detail="fire spine")


def tail(g):
    tip = spine(0.)
    g.tiers([(tip.x,tip.y+h,tip.z,r,r) for h,r in
             ((-1.98,.41),(-1.2,1.48),(0.,1.82),(1.21,1.36),(1.94,.33))],
            10,[COPPER,GOLD,SUN,GOLD,COPPER],FOIL,"tail knot")
    designs = [
        ((5,7,-4),(-6,13,-16),(-15,17,-23),1.63,IVORY,FIRE),
        ((-6,5,-5),(-11,-2,-14),(-21,9,-20),2.21,CORAL,LOTUS),
        ((5,-2,-8),(-1,4,-15),(13,5,-22),1.47,ICE,TIDE),
        ((-8,-3,-5),(-11,2,-19),(-27,-2,-24),2.21,MINT,TIDE),
        ((3,-7,-7),(-10,-6,-15),(-1,-14,-21),1.68,IVORY,FIRE),
        ((-1,-3,-7),(12,-6,-10),(15,-4,-18),1.1,GOLD,FOIL),
        ((-6,6,-5),(-17,-3,-7),(-26,4,-16),.69,SUN,FIRE)]
    for j,(b,c,d,w,color,mat) in enumerate(designs):
        path = bez(tip,tip+V(b),tip+V(c),tip+V(d),n=17)
        rings,rim = [],[]
        for i,p in enumerate(path):
            t = i/17
            p = p+Y*(t*1.91*sin(11*t+j*1.94))
            axis = (path[min(17,i+1)]-path[max(i-1,0)]).normalized()
            rot = t*4.73+j*.78
            u = axis.cross(X*cos(rot)+Y*sin(rot)).normalized()
            v = axis.cross(u)
            width = w*(.19+sin(pi*t)**.74+.16*cos(4*pi*t))
            rings.append([p+u*width*x+v*y*.11 for x,y in
                          ((-1.,-.74),(.0,.33),(1.,-.74),(1.,.48),(0.,1.61),(-1.,.48))])
            rim.append(p+u*width)
        g.piece(rings,color,mat,"streamer",True)
        g.tube(rim,.101,GOLD,n=4,detail="streamer trim")


def paws(g):
    for pair,t in enumerate((.363,.805)):
        for s in SIDES:
            p = shell(t+s*.012,s*2.1,-.68)
            # The front pair reaches up in a running pose. Back paws kick back.
            f = Z*(1 if pair else -1)
            side = X*s
            elbow = p+side*6.1-Y*(3.36+s*.77)-f*2.14
            wrist = p+side*8.12-Y*(5.44 if pair else 8.19)+f*(4.29+s*1.87)
            g.tube([p,p+side*2.-Y,elbow,(wrist+elbow)*.5,wrist],
                   [2.44,2.19,1.63,1.28,.95],TEAL,TIDE,n=10,detail="arm")
            g.disk(elbow,side,1.91,1.67,1.76,JADE,SILK,n=10)
            g.disk(elbow+side*1.36,side,1.06,.92,.67,GOLD,FOIL,n=9)
            for i in range(3):
                q = elbow+side*(i*.48)
                plume(g,[q,q+side*1.42-Z*2,q+Y*(2.+i)-Z*3,
                         q+Y*(1.35*i+.56)-Z*(6.11-i*.75)],
                      side,.72,SUN if i==0 else CORAL,LOTUS,4,"elbow flame")
            fore = (wrist-elbow).normalized()
            for k in (.65,1.53):
                g.tube([wrist-fore*k,wrist-fore*(k+.46)],1.42,GOLD,
                       FOIL,n=10,detail="cuff")
            g.disk(wrist,f,2.02,1.39,2.41,CORAL,LOTUS,n=11)
            for j in (-1,0,1):
                knuckle = wrist+f*1.04+X*j*1.09
                toe = knuckle+f*(2.49-.51*abs(j))+X*j*.81+Y*(.36 if pair else -.36)
                g.tube([knuckle,(knuckle+toe)*.5,toe],[.76,.73,.57],TEAL,TIDE,n=7,detail="finger")
                g.tube([toe-f*.34,toe+f*.72+Y*.18,toe+f*1.62-Y*.33,toe+f*1.85-Y*1.63],
                       [.64,.53,.31,.044],SUN,FOIL,n=7,detail="claw")


def muzzle(g):
    # Elliptical sections along the flight axis. The lower arc of the nose
    # turns up at the end, opening a space between the lips for the pearl.
    sections = [
        (-3.12,.12,6.22,6.31,PINE),(-.83,.68,7.18,6.81,TEAL),
        (2.4,1.3,8.82,7.49,JADE),(5.5,1.67,8.86,7.76,TEAL),
        (8.,1.51,7.57,6.37,MINT),(10.61,1.34,5.27,4.17,TEAL),
        (13.1,.44,4.19,3.27,MINT),(16.56,.14,5.1,3.34,JADE),
        (19.03,.57,5.63,3.32,TEAL),(21.62,.82,4.86,2.81,MINT),
        (22.94,.72,3.17,2.,JADE),(23.12,.74,1.01,.88,TEAL)]
    g.piece([[(w*sin(a),y+h*cos(a),z) for a in (tau*j/28 for j in range(28))]
             for z,y,w,h,_ in sections],
            lambda j,i,p:tone(sections[j][-1],.72+.34*max(0.,cos(tau*i/28))),
            SILK,"dragon mask",True)
    g.tiers([(0,-8.36,12.45,1.4,3.02),(0,-7.63,12.93,3.33,6.36),
             (0,-6.68,13.32,4.64,7.8),(0,-6.19,13.4,4.96,8.1),
             (0,-5.94,13.36,4.33,7.65),(0,-5.86,13.26,3.96,7.34)],
            26,[TEAL,JADE,GOLD,SUN,CRIMSON,WINE],FOIL,"chin",smooth=True)
    g.tiers([(0,-6.,12.8,3.58,7.14),(0,-5.63,12.8,3.36,7.07),
             (0,-5.19,13.62,2.57,6.1),(0,-4.64,12.61,.39,2.66)],
            22,[WINE,CRIMSON,CORAL,WINE],LOTUS,"smiling mouth",smooth=True)
    g.tiers([(0,-6.8,20.61,.61,.58),(0,-6.22,20.61,1.53,1.53),
             (0,-4.71,20.61,1.97,1.97),(0,-3.42,20.61,1.52,1.52),
             (0,-2.81,20.61,.54,.54)],18,[GOLD,SUN,IVORY,IVORY,SUN],FIRE,"moon pearl",smooth=True)
    for s in SIDES:
        cheek = V((6.16*s,-.86,7.08))
        g.disk(cheek,(s*.89,-.24,.43),4.11,3.86,3.36,JADE,SILK,n=18)
        g.disk(cheek+X*s*2.04+Z*.98,(s*.79,-.19,.54),2.69,2.13,1.31,GOLD,FOIL,n=16)
        g.disk(cheek+X*s*2.84+Z*1.69,(s*.79,-.19,.54),2.17,1.72,1.08,CORAL,LOTUS,n=16)
        g.disk(cheek+X*s*3.36+Z*2.24,(s*.79,-.19,.54),1.23,.94,.58,SUN,FIRE,n=12)
        g.tube(bez((s*7.84,-1.39,6.27),(s*6.67,-3.24,11.48),
                   (s*3.77,-3.58,14.83),(s*2.17,-1.4,22.51),n=13),
               [.93-.032*i for i in range(14)],GOLD,n=9,detail="arched lip")
        g.tube(bez((s*6.37,-.76,9.49),(s*6.36,-4.32,9.7),
                   (s*3.57,-7.14,15.46),(s*1.86,-6.23,21.11),n=13),
               [.74-.021*i for i in range(14)],SUN,n=8,detail="chin whisker")
        for j in range(5):
            z = 18.91-j*1.94
            h = 2.98 if j==0 else 1.29-.09*j
            x = (3.46+.38*j)*s
            y = -2.37-.31*j
            g.tube([(x,y+.42,z),(x,y-h*.3,z),(x-s*.21,y-h*.72,z-.12),
                    (x-s*.44,y-h,z-.55)], [.59,.52,.28,.054],IVORY,SILK,n=9,detail="ivory tooth")
        nose = V((2.96*s,2.47,21.06))
        axis = V((.37*s,.62,.69)).normalized()
        g.disk(nose,axis,1.93,1.49,1.02,GOLD,FOIL,n=16)
        g.disk(nose+axis*.74,axis,1.53,1.14,.52,WINE,SILK,n=16)
        g.disk(nose+axis*1.17,axis,.94,.62,.21,INK,SILK,n=14)
        for j in range(3):
            g.disk((s*(2.27+j*.76),2.79-j*.33,17.68),(.38*s,.94,.12),
                   .33,.27,.38,SUN,FIRE,n=8)
    for j in range(5):
        x = (j-2)*.91
        plume(g,[(x,-7.78,16.39),(x,-9.92,17.27),(x*2.2,-11.93,14.42),
                 (x*2.96,-15.17+abs(x)*1.97,8.48-abs(x)*1.68)],Z,
              1.61,SUN if j%2 else CORAL,LOTUS if j%2==0 else FOIL,8,"flame beard")


def eyes(g):
    for s in SIDES:
        eye = V((5.31*s,3.64,8.51))
        n = V((s*.53,.12,.84)).normalized()
        side = Y.cross(n).normalized()
        up = n.cross(side)
        for d,w,h,r,c,mat in ((-.62,3.46,3.61,1.72,INK,SILK),(.78,3.18,3.27,.82,GOLD,FOIL),
                              (1.32,2.91,2.95,1.13,IVORY,FIRE),(2.02,2.33,2.59,1.21,JADE,SILK),
                              (2.93,1.98,2.24,.72,MINT,TIDE),(3.41,1.61,1.93,.77,INK,SILK)):
            g.disk(eye+n*d,n,w,h,r,c,mat,n=22)
        g.disk(eye+n*4.04-side*.61+up*.79,n,.58,.59,.28,IVORY,FIRE,n=13)
        g.disk(eye+n*3.96+side*.69-up*.61,n,.26,.26,.16,ICE,TIDE,n=9)
        for i in range(3):
            path = [(s*1.62,5.8+i*.15,11.17),(s*4.71,8.21+i*.32,12.48-i*.47),
                    (s*(8.79+i*.73),7.23+i*1.32,9.53-i*.72),
                    (s*(11.31-.54*i),10.63+i*1.36,5.67-2.37*i)]
            plume(g,path,n,1.04+.19*i,(SUN,CORAL,GOLD)[i],(FIRE,LOTUS,FOIL)[i],8,"eyebrow")
        g.tube(bez((s*3.17,1.85,11.53),(s*5.27,-.78,11.45),
                   (s*8.66,.16,10.34),(s*9.24,2.52,7.33),n=11),
               [.31+.074*sin(pi*i/11) for i in range(12)],SUN,n=6,detail="golden eyelid")
    # The third eye sits in a gold, five-flame brooch.
    normal = V((0,.61,.79)).normalized()
    for j in range(-2,3):
        plume(g,[(0,5.22,10.99),(j,7.79,10.01),(j*2.17,10.67,8.76),
                 (j*2.92,13.48-abs(j)*1.96,6.17+abs(j))],
              normal,1.39,CRIMSON if j%2 else SUN,LOTUS if j%2 else FOIL,6,"diadem")
    for d,r,c,mat in ((0.,1.94,GOLD,FOIL),(.69,1.37,WINE,SILK),(1.12,1.09,CORAL,LOTUS)):
        g.disk(V((0.,6.78,10.6))+normal*d,normal,r*.89,r*1.33,1.02,c,mat,n=12)
    g.disk((-.22,8.16,12.16),normal,.32,.37,.34,IVORY,FIRE,n=7)


def antlers(g):
    for s in SIDES:
        fork = [(s*4.17,6.18,3.72),(s*5.01,9.72,2.18),(s*6.55,13.49,.67),
                (s*7.14,14.66,-2.34),(s*7.03,16.16,-5.46),
                (s*8.71,19.52,-9.77),(s*10.93,21.91,-11.15)]
        g.tube(fork,[2.21,1.78,1.31,1.11,.89,.61,.086],GOLD,n=12,detail="antler")
        for i,(p,r) in enumerate(zip(fork[1:-2],(1.91,1.44,1.32,1.08))):
            d = (V(fork[i+2])-V(fork[i])).normalized()
            g.tube([V(p)-d*.41,V(p)+d*.31],r,SUN if i%2 else COPPER,n=12,detail="horn band")
        g.tube(bez(fork[2],(s*6.82,16.91,1.72),(s*5.37,18.95,3.33),
                   (s*5.71,21.46,1.07),n=8),
               [1.12,.99,.82,.76,.66,.53,.43,.31,.061],SUN,n=9,detail="antler fork")
        g.tube([fork[4],(s*9.55,17.26,-6.18),(s*12.61,18.62,-7.14),
                (s*13.89,21.03,-9.72)],[1.07,.96,.59,.08],GOLD,n=10,detail="antler tine")
        g.tube([fork[1],(s*8.61,10.95,1.97),(s*10.34,13.45,.95)],
               [.96,.71,.077],SUN,n=9,detail="antler tine")
        plume(g,[(s*6.86,5.73,2.96),(s*10.82,7.49,.48),(s*14.61,8.84,-.96),
                 (s*14.79,13.71,-3.)],Z,2.1,GOLD,FOIL,8,"ear")
        plume(g,[(s*6.99,5.82,3.32),(s*10.69,7.59,.94),(s*14.05,8.91,-.54),
                 (s*14.51,12.91,-2.42)],Z,1.42,CORAL,LOTUS,8,"ear silk")
        for i in range(8):
            a,b = 7.18-1.71*i,1.94-.11*i
            x = 11.88+3.77*sin(.47*i)
            for j in range(2):
                z = 3.61-1.57*i+2.39*j
                flame = [(s*5.67,a,z+1.44),(s*(x-.8),a+1.39-j,z+2.31),
                         (s*(x-2.73*j),a+2.21-j,z-4.51),
                         (s*(x-1.77*j),a+4.42-j*1.88,z-8.73+2.5*j)]
                plume(g,flame,(.59*s,.08,.82),b-.48*j,
                      (GOLD if j else CORAL) if i%2 else (MINT if j else CRIMSON),
                      (FOIL if i%2 else TIDE) if j else LOTUS,6,"mane")


def whiskers(g):
    for s in SIDES:
        path = bez((s*4.27,.15,20.59),(s*13.82,1.49,24.11),
                   (s*9.59,-10.32,19.21),(s*14.01,-10.76,11.14),n=13)
        path.extend(bez(path[-1],(s*18.41,-11.2,3.07),
                        (s*19.62,1.21,-1.21),(s*16.64,2.82,-8.68),n=12)[1:])
        g.tube(path,[.51-.014*i for i in range(len(path))],SUN,FIRE,n=7,detail="ribbon whisker")
        for j in (1,6,12,18,24):
            g.disk(path[j],Y,.62,.61,.68,GOLD,FOIL,n=8)
        tip = path[-1]
        g.tube([tip,tip-Y*.93,tip-Y*2.19,tip-Y*2.72],
               [.28,.91,.72,.29],CORAL,LOTUS,n=9,detail="dangling lantern")
        plume(g,[tip-Y*2.67,tip-Y*4.22,tip-Y*4.38-Z*3.,tip-Y*6.12-Z*5.32],
              X,.76,SUN,FOIL,5,"tassel")
        g.tube(bez((s*4.68,-3.94,11.46),(s*9.61,-11.61,17.46),
                   (s*12.03,-17.4,9.82),(s*7.27,-18.8,-3.),n=14),
               [.45-.026*i for i in range(15)],GOLD,n=6,detail="beard curl")


def main():
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Carving("Moonlit City • Silk river dragon")
    for sculpt in (skin,paws,tail):
        sculpt(g)
    g.place = lambda p: spine(1.)+V(p)
    for sculpt in (muzzle,eyes,antlers,whiskers):
        sculpt(g)
    mats = [material("Painted silk",.52,.07,(.015,.009,.023)),
            material("Hammered gold",.31,.45,(.16,.057,.009)),
            material("Moonlight paper",.37,.02,(1.,.48,.112)),
            material("Lotus paper",.39,.02,(.53,.027,.038)),
            material("Jade paper",.39,.02,(.006,.27,.24))]
    triangles = sum(len(f)-2 for f in g.faces)
    obj = g.finish(mats,release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/"dragon.glb"
    painted_glb(obj,path)
    audit = inspect(path,g.parts)
    assert triangles==audit["triangles"]<=60000
    for (a,b),limit in zip(audit["bounds"],(34.,33.,105.)):
        assert -limit<=a<b<=limit,(a,b,limit)
    audit["axis"] = "+Z"
    audit["head_anchor"] = list(spine(1.))
    (QA/"glb-audit.json").write_text(json.dumps(audit,indent=2),encoding="utf8")
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/"dragon.blend"))=={"FINISHED"}
    print("PASS lantern parade dragon",triangles,"triangles")


if __name__=="__main__":
    main()
