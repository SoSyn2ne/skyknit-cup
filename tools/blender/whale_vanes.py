"""The storm observatory's hanging sextant and two-wing thunder vane.

Local game metres, +Y up. Both instruments face +Z. No landscape geometry.
Run tools/world_tour_blender.ps1 -Model whale_vanes to build and inspect.
"""
import json
from math import cos, hypot, pi, sin, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from fjord_ravens import Carving, ROOT, V, X, Y, Z, bez, inspect, material, tone
from tour_paint import painted_glb

ART = ROOT / "godot/art/whale"
QA = ROOT / "artifacts/grand-prix/world-tour/qa/whale_vanes"
PORPHYRY, BRASS, CERAMIC, SAPPHIRE, AMBER = range(5)
VOID, INK, ABYSS, LAPIS = "081429", "10243a", "123956", "1364a8"
PINE, JADE, TEAL, CELADON, AQUA = "0a4050", "0a666e", "07948e", "51beb2", "6afde7"
EARTH, COPPER, BRONZE, GOLD, SUN = "673125", "a65724", "dc8422", "ffb737", "ffe785"
SHELL, PEARL, ICE, MIST = "e6caa3", "fff3d4", "c1f9ff", "c3d6d8"
WINE, RUBY, TANGERINE, FLAME = "82202a", "d53619", "ff7214", "ffab23"
SIDES = (-1,1)
LIGHT = V((0.,40.,0.))


def radial(a):
    return V((cos(a),0.,sin(a)))


class Instrument(Carving):
    def bar(self,a,b,w,h,color,mat=BRASS,part="stay"):
        a,b = V(a),V(b)
        axis = (b-a).normalized()
        u = axis.cross(Z if abs(axis.z)<.96 else Y).normalized()
        v = axis.cross(u)
        self.piece([[p+w*i*u+h*j*v for i,j in ((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))]
                    for p in (a,b)],lambda j,i,p:tone(color,(.57,.79,1.2,.93)[i]),mat,part)

    def shaft(self,profile,mat=BRASS,n=16,part="turned casting"):
        self.tiers([(0.,y,0.,r,r) for y,r,c in profile],n,
                   [c for y,r,c in profile],mat,part,smooth=True)

    def hoop(self,o,x,y,profile,mat=BRASS,n=56,part="gimbal"):
        # Each radial profile contains its own inset lip and bevel colors.
        first,width = len(self.vertices),len(profile)
        normal = x.cross(y).normalized()
        self.piece([[o+(x*cos(a)+y*sin(a))*r+normal*z for r,z,c in profile]
                    for a in (tau*i/n for i in range(n))],
                   lambda j,i,p:profile[i][2],mat,part)
        del self.faces[-2:],self.materials[-2:]
        last = first+(n-1)*width
        for i in range(width):
            j = (i+1)%width
            self.faces.append((last+i,last+j,first+j,first+i))
            self.materials.append((mat,False))

    def rim(self,o,x,y,r,w,d,mat=BRASS,n=56):
        self.hoop(o,x,y,[(r-w,-d*.66,COPPER),(r-w*.71,-d,SUN),
                         (r+w*.77,-d,GOLD),(r+w,-d*.63,BRONZE),
                         (r+w,d*.63,COPPER),(r+w*.73,d,SUN),
                         (r-w*.71,d,GOLD),(r-w,d*.6,COPPER)],mat,n)

    def bolt(self,o,n,r):
        self.disk(o,n,r,r,r*.56,COPPER,BRASS,"bearing",n=10)
        self.disk(o+n*r*.46,n,r*.73,r*.73,r*.42,SUN,BRASS,"boss",n=8)
        self.disk(o+n*r*.84,n,r*.43,r*.43,r*.27,AQUA,SAPPHIRE,"live jewel",n=6)


def pendulum(g):
    # A bronze plumb line runs clear through the space between the three
    # legs. There is open air behind it, under the cup of the sextant.
    g.shaft([(-84.,.086,SUN),(-72.,1.74,GOLD),(-69.91,1.57,COPPER),
             (-67.75,3.51,GOLD),(-66.41,3.92,SUN),(-65.69,4.03,COPPER),
             (-61.1,3.17,BRONZE),(-60.,4.71,SUN),(-58.88,4.86,BRONZE),
             (-57.51,3.81,COPPER),(-56.66,3.13,BRONZE),(-56.41,2.17,GOLD),
             (-50.71,.96,SUN),(-48.91,1.21,GOLD),(-48.1,.67,EARTH),
             (9.,.67,GOLD),(11.71,1.2,SUN)],n=14,part="bronze plummet")
    g.shaft([(-45.,.55,ABYSS),(-41.72,1.81,LAPIS),(-34.,2.76,AQUA),
             (-31.,2.49,ICE),(-27.,1.26,AQUA),(-25.,.51,LAPIS)],SAPPHIRE,10,"ion cell")
    for y,r in ((-65.,4.22),(-62.,3.84),(-40.,2.53),(-27.71,2.24),(-6.,1.69)):
        g.shaft([(y-.56,r*.74,COPPER),(y-.33,r,GOLD),(y+.28,r,SUN),
                 (y+.62,r*.68,BRONZE)],n=12)
    for index in range(3):
        a = tau*index/3+.22
        rows,lines = [],[[],[],[]]
        for j in range(23):
            t = j/22
            y = -60.53+t*70.72
            angle = a+t*2.51
            u = radial(angle)
            edge = radial(angle+pi/2)
            p = Y*y+u*(3.28+7.91*t+3.1*sin(pi*t))
            w,h = 1.13+2.41*t,1.2+1.92*t+.68*sin(pi*t)
            rows.append([p+edge*w*x+u*h*v for x,v in
                         ((-1.,-.37),(-.58,-1.),(.58,-1.),(1.,-.37),
                          (.91,.56),(.46,1.),(-.46,1.),(-.91,.56))])
            for k,x in enumerate((-1.,0.,1.)):
                lines[k].append(p+edge*w*x+u*h*(.37 if k!=1 else 1.01))
        g.piece(rows,lambda j,i,p:(ABYSS,INK,VOID,PINE,JADE,TEAL,JADE,PINE)[i],
                PORPHYRY,"fluted helical leg")
        for i,path in enumerate(lines):
            g.tube(path,.19 if i!=1 else .27,GOLD if i!=1 else AQUA,
                   BRASS if i!=1 else SAPPHIRE,n=5,detail="helical inlay")
        # Alternating chased copper splints like vertebrae along the dark stone.
        for j in range(3,22,3):
            p = lines[1][j]
            u = radial(a+2.51*j/22)
            for k in (0,2):
                g.bar(lines[k][j-1],p+u*.47,.56,.46,BRONZE)
                g.bar(lines[k][j-1]+Y*.48,p+u*.47+Y*.48,.161,.18,SUN)
            g.disk(p+u*.31,u,.59,.59,.51,GOLD,BRASS,n=6)
        for j in (6,12,18):
            p = lines[1][j]
            g.tube([p,Y*(p.y+5.)],[.66,.34],BRONZE,n=7,detail="inner stay")
    for y,r in ((-53.46,5.93),(-14.,14.1),(6.1,14.43)):
        g.rim(Y*y,X,Z,r,.51,.54,n=36)
    helix = [radial(.128*j)*(6.71+.127*j)+Y*(-50.72+.719*j) for j in range(84)]
    g.tube(helix,.21,SUN,n=5,detail="ascending wire")
    g.tube([p+Y*.89 for p in helix],.39,BRONZE,n=6,detail="ascending brass brace")
    g.shaft([(6.14,9.8,INK),(6.71,14.43,ABYSS),(8.43,15.3,PINE),
             (9.02,15.06,JADE),(10.11,14.71,TEAL),(12.17,11.2,ABYSS),
             (13.2,8.57,PINE),(14.11,8.34,TEAL),(16.1,4.41,ABYSS)],
            PORPHYRY,24,"sextant support")
    for y,r in ((6.68,14.64),(9.31,15.28),(11.33,12.94),(14.33,8.54)):
        g.shaft([(y-.43,r*.94,COPPER),(y-.16,r,GOLD),(y+.27,r,SUN),
                 (y+.56,r*.89,BRONZE)],n=24)
    for j in range(12):
        u = radial(tau*j/12)
        g.disk(u*15.23+Y*8.26,u,.79,.86,.42,FLAME,AMBER,"crown lights",n=7)


def cage(g):
    # The three declination scales pivot on different axes. The diagonal
    # ring clears the teardrop and the narrow equatorial ring intersects
    # the gimbal bearings on the outer pair.
    main = V((.976,.0,.218)).normalized()
    tilt = V((.258,.0,-.966)).normalized()
    frames = [(main,Y,24.31,1.04,1.64,32),
              (tilt,Y,20.17,.73,1.34,24),
              (X,V((0.,.467,.884)).normalized(),15.72,.57,1.,16)]
    for layer,(u,v,r,w,h,divisions) in enumerate(frames):
        g.rim(LIGHT,u,v,r,w,h,n=divisions*2)
        normal = u.cross(v).normalized()
        for j in range(divisions):
            a = tau*j/divisions
            d = u*cos(a)+v*sin(a)
            center = LIGHT+d*r
            if j%4:
                g.bar(center-d*w*.69+normal*h,center+d*(w+.43)+normal*h,.26,.38,COPPER)
                g.bar(center-d*w*.69-normal*h,center+d*(w+.43)-normal*h,.26,.38,SUN)
            else:
                g.tube([center+d*w,center+d*(w+2.41-layer*.41)],
                       [.81,.056],SUN,n=6,detail="bearing index")
                for s in SIDES:
                    g.disk(center+normal*h*s,normal*s,w*.87,w*.87,.53,
                           AQUA if layer else FLAME,SAPPHIRE if layer else AMBER,n=7)
    for s in SIDES:
        g.tube([LIGHT+Y*19.68*s,LIGHT+Y*25.03*s],[.91,1.71],GOLD,n=10,detail="elevation pin")
        axis = tilt.cross(Y)
        g.tube([LIGHT+main*17.9*s,LIGHT+main*25.82*s],[.78,1.42],BRONZE,n=10,detail="lock")
        g.bolt(LIGHT+main*25.69*s,main*s,1.97)
        g.tube([LIGHT+axis*15.42*s,LIGHT+axis*19.31*s],[.73,.88],GOLD,n=8,detail="hinge")


def beacon(g):
    # A decentered teardrop twists gently towards the lightning conductor.
    profile = [
        (25.,.69,.01,ABYSS),(27.,3.48,.03,LAPIS),(29.16,5.34,-.11,LAPIS),
        (32.,6.97,-.24,TEAL),(36.42,7.7,-.57,AQUA),(40.,6.92,-.81,ICE),
        (43.94,5.77,-.59,AQUA),(47.63,3.91,.03,TEAL),(50.4,2.49,.91,LAPIS),
        (53.81,1.46,1.49,AQUA),(56.09,.71,1.23,ICE),(58.,.17,.41,SUN)]
    g.tiers([(x,y,0.,r,r*.88) for y,r,x,c in profile],
            24,[c for y,r,x,c in profile],SAPPHIRE,"sapphire beacon",phase=pi/24)
    for j in range(8):
        path = []
        for y,r,x,c in profile:
            a = tau*j/8+.061*(y-27.)
            path.append((x+r*cos(a),y,r*.88*sin(a)))
        g.tube(path,[.19+.074*cos(j+pi*k/11) for k in range(len(path))],GOLD,n=6,detail="wire cage")
    g.shaft([(17.27,.89,COPPER),(20.1,1.32,GOLD),(21.36,2.24,SUN),
             (24.12,2.53,BRONZE),(26.17,4.36,GOLD),(26.99,4.57,SUN)],n=16)
    g.shaft([(56.1,.29,SUN),(61.9,.78,GOLD),(64.32,2.21,COPPER),(65.7,3.11,GOLD),
             (66.21,2.97,SUN),(66.91,1.54,COPPER),(70.23,1.01,GOLD),(75.,.061,SUN)],
            n=12,part="lightning catcher")
    for j in range(4):
        u = radial(tau*j/4)
        g.tube([Y*64.18+u*1.36,Y*67.42+u*4.27,Y*71.47+u*3.51],
               [.83,.51,.057],GOLD,n=7,detail="lightning fork")


def needles(g):
    # Three long foils follow alternate paths around the instrument's
    # measuring arcs, leaving its central light visible from the gallery.
    for i in range(3):
        ribs,edge,vent = [],[],[]
        for j in range(29):
            t = j/28
            a = tau*i/3-.82+t*1.49
            y = 8.14+54.76*t
            r = 13.35+12.64*sin(pi*t)+3.31*t-7.42*t**4
            u,v = radial(a),radial(a+pi/2)
            p = r*u+Y*y
            w = .12+(1.-t)**.51*(2.12+3.15*sin(t*pi))
            d = .17+(1.-t)**.45*(1.29+.46*sin(t*pi))
            ribs.append([p+v*w*x+u*d*z for x,z in
                         ((-1.,.05),(-.71,.78),(.24,1.),(.81,.64),
                          (1.,.09),(.68,-.37),(-.06,-.58),(-.79,-.26))])
            edge.append(p-v*w)
            vent.append(p+v*w*.24+u*d)
        g.piece(ribs,lambda j,k,p:(GOLD,PINE,JADE,ABYSS,BRONZE,SHELL,PEARL,GOLD)[k],
                CERAMIC,"swept porcelain blade",True)
        g.tube(edge,[.53-.013*j for j in range(29)],GOLD,n=7,detail="leading edge")
        g.tube(vent,[.32-.008*j for j in range(29)],SUN,n=6,detail="blade spine")
        for j in range(4,24,3):
            g.tube([ribs[j-1][1],vent[j],ribs[j-1][3]],.176,BRONZE,n=5,detail="feather rib")
            g.tube([ribs[j][1],vent[j+1],ribs[j][3]],.17,
                   FLAME,AMBER,n=5,detail="charge channel")
        p = vent[7]
        g.bar(p,radial(tau*i/3-.57)*11.81+Y*9.47,1.05,1.52,BRONZE)


def pennant(g):
    # An amber swallowtail peels away to leeward below the bearing cup.
    g.bar((-10.7,8.17,7.41),(-9.46,8.48,20.1),.52,.63,GOLD)
    def wind(t,u):
        cut = max(0.,t-.67)*14.2*(1.-abs(u))
        return V((-9.71-2.62*sin(9.71*t)+1.04*u*sin(12.*t),
                  8.39-35.02*t+cut+1.47*u*sin(8.33*t),
                  16.03+7.11*t+3.97*u*(1.-t*.43)))
    for s in SIDES:
        rings = []
        for j in range(29):
            t = j/28.
            rings.append([wind(t,s*u)+X*k for u,k in
                          ((0.,-.088),(.78,-.088),(1.,-.088),(1.,.088),(.78,.088),(0.,.088))])
        g.piece(rings,lambda j,k,p:(RUBY,TANGERINE,SUN,FLAME,TANGERINE,WINE)[k],
                PORPHYRY,"amber swallowtail",True)
        g.tube([wind(j/28.,s) for j in range(29)],.136,FLAME,AMBER,n=5,detail="illuminated braid")


def needle(g):
    pendulum(g)
    cage(g)
    beacon(g)
    needles(g)
    pennant(g)


def stator(g):
    center = V((0.,0.,0.))
    g.hoop(center,X,Y,[(11.64,-1.88,PINE),(12.01,-2.69,GOLD),(12.92,-2.93,SHELL),
                       (14.78,-2.91,PEARL),(15.42,-2.42,MIST),(15.73,-1.29,ABYSS),
                       (15.73,1.29,ABYSS),(15.42,2.42,MIST),(14.78,2.91,PEARL),
                       (12.92,2.93,SHELL),(12.01,2.69,GOLD),(11.64,1.88,PINE)],
           CERAMIC,64,"porcelain stator")
    g.rim(center,X,Y,11.9,.43,2.94,n=64)
    g.rim(center,X,Y,15.79,.52,2.41,n=64)
    for side in SIDES:
        g.hoop(Z*3.03*side,X,Y,[(13.49,-.17,COPPER),(13.49,.17,GOLD),
                                 (13.96,.17,SUN),(13.96,-.17,BRONZE)],n=56)
    for j in range(32):
        a = tau*j/32
        radial = X*cos(a)+Y*sin(a)
        if j%4:
            g.bar(radial*12.49+Z*2.97,radial*15.1+Z*2.97,.27,.29,COPPER)
            g.bar(radial*12.49-Z*2.97,radial*15.1-Z*2.97,.27,.29,COPPER)
        else:
            g.bar(radial*12.26,radial*16.74,1.99,6.24,PINE,PORPHYRY)
            for s in SIDES:
                g.bolt(radial*13.79+Z*3.13*s,Z*s,1.17)
    # Nine pitched shutters surround the open eye. The slit behind each one
    # is its own luminous solid, framed by the return lip of the next blade.
    for j in range(9):
        angle = tau*j/9
        rings,glows,trim = [],[],[]
        for i in range(11):
            t = i/10.
            radius = 4.+t*7.92
            a = angle+.97*(1.-t)**1.48
            u,v = X*cos(a)+Y*sin(a),Y*cos(a)-X*sin(a)
            center = u*radius
            w = 1.01+2.28*t
            rings.append([center+v*x*w+Z*z for x,z in
                          ((-1.,-1.82),(-.79,-.69),(-.12,.92),(.67,1.74),
                           (1.,1.83),(.95,1.19),(.24,.11),(-.81,-1.95))])
            glows.append(center+v*w*.66+Z*1.83)
            trim.append(center-v*w*.94-Z*1.76)
        g.piece(rings,lambda i,k,p:(BRONZE,PINE,JADE,TEAL,GOLD,BRONZE,INK,ABYSS)[k],
                PORPHYRY,"iris shutter")
        g.tube(glows,.27,AQUA,SAPPHIRE,n=6,detail="sapphire aperture")
        g.tube(trim,.21,SUN,n=5,detail="inner brass lip")
    g.rim(center,X,Y,4.11,.61,1.94,n=36)
    g.hoop(center,X,Y,[(3.44,-1.59,AQUA),(3.44,1.59,ICE),(3.68,1.59,TEAL),(3.68,-1.59,TEAL)],
           SAPPHIRE,36,"pupil")


def vane(g,s):
    # Continuous airfoil-shaped ceramic spine, front chisel and a porcelain
    # tip. The lower blade is cut short and has a more pronounced dog-leg.
    profile = [(1.23,13.18,18.93,1.38,-.32),(5.39,14.49,21.17,1.89,-.57),
               (11.41,11.43,22.46,2.48,-.16),(15.17,8.41,22.88,2.47,.47),
               (21.61,6.31,21.72,2.11,1.19),(26.23,5.91,19.38,1.87,1.36),
               (32.41,6.11,16.01,1.56,.46),(38.87,7.49,13.84,1.09,-.39),
               (43.33,9.57,13.59,.76,-1.13),(47.12,12.38,14.78,.43,-1.76),
               (50.,15.46,15.74,.091,-2.07)]
    def transform(y,x,z):
        return V((s*(x+(1.-s)*.51*sin(.11*y)),s*y*(1. if s>0 else .92),z*s))
    rings,bright,dark,gutter = [],[],[],[]
    for y,left,right,h,depth in profile:
        def p(t,a):
            return transform(y,left+(right-left)*t,depth+h*a)
        rings.append([p(t,a) for t,a in
                      ((0.,0.),(.13,.58),(.36,1.),(.72,.78),(.92,.49),(1.,.07),
                       (.94,-.67),(.68,-1.),(.28,-.86),(.11,-.54))])
        bright.append(p(.04,.31))
        dark.append(p(.99,.13))
        gutter.append(p(.36,1.01))
    g.piece(rings,lambda j,i,p:(GOLD,SHELL,PEARL,MIST,JADE,PINE,TEAL,MIST,PEARL,SHELL)[i],
            CERAMIC,"porcelain fin",True)
    for line,width,c in ((bright,.41,GOLD),(dark,.39,BRONZE),(gutter,.19,SUN)):
        line[-1] -= .19*s*Y
        g.tube(line,[width*(1.-.89*(i/10)**4) for i in range(11)],c,n=7,detail="airfoil seam")
    # The nested tapered vents reveal the amber louvre behind the lip.
    for k in range(5):
        start = 7.61+5.36*k
        blade = []
        glow = []
        for j in range(10):
            t = j/9
            x = 12.6-.81*k+(9.79-.72*k)*t
            y = start+3.97*t+4.72*t*t
            z = 2.76+.61*sin(t*pi)-.36*k
            w = .11+1.37*(1.-t)**.53
            blade.append([transform(y+v*w,x,z+d*w) for v,d in
                          ((-1.4,-1.),(-1.21,0.),(-.36,.83),(.37,.64),(.97,.25),(.87,-1.13))])
            glow.append(transform(y-.46*w,x,z+.79*w))
        g.piece(blade,lambda j,i,p:(ABYSS,TEAL,JADE,PINE,GOLD,BRONZE)[i],
                PORPHYRY,"vent louvre",True)
        g.tube(glow,[.36-.031*j for j in range(10)],FLAME,AMBER,n=6,detail="amber gill")
        g.tube([row[4] for row in blade],.13,SUN,n=5,detail="brass lip")
        g.disk(glow[0],Z*s,.56,.53,.43,GOLD,BRASS,n=7)
    # An independent dark trailing fin makes the negative space behind the
    # swept ceramic vane read from oblique approaches.
    keel = bez(transform(10.,13.4,-2.11),transform(26.,-1.61,-3.46),
               transform(32.,1.31,-3.61),transform(41.,5.91,-2.81),n=18)
    g.tube(keel,[.096+2.62*(1.-j/18)**.74 for j in range(19)],ABYSS,PORPHYRY,
           n=7,detail="shutter keel",wide=1.32)
    g.tube([p+Z*s*(.094+3.22*(1.-j/18)**.74) for j,p in enumerate(keel)],
           [.086+.38*(1.-j/18) for j in range(19)],GOLD,n=6,detail="spine strip")
    for i in range(4):
        a = keel[7+i*2]
        b = transform(20.22+4.16*i,9.64,0.)
        g.bar(a,b,.57,.89,BRONZE)
        g.tube([a+Y*s*.46,b+Y*s*.46],.138,AQUA,SAPPHIRE,n=5,detail="tuning string")
    # A second, lighter counter-fin points away from the main spine.
    barb = bez(transform(9.15,19.78,-.67),transform(17.46,22.93,-2.83),
               transform(27.52,23.91,-1.2),transform(32.83,22.66,1.46),n=14)
    g.tube(barb,[.074+1.11*(1.-j/14) for j in range(15)],GOLD,n=8,detail="lightning fork")


def thunder(g):
    stator(g)
    for s in SIDES:
        vane(g,s)


def export(name,make,max_r,y_min,y_max,budget):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Instrument("Storm observatory • "+name)
    make(g)
    triangles = sum(len(face)-2 for face in g.faces)
    radius = max(hypot(x,z) for x,z,y in g.vertices)
    print("STATS",name,triangles,"radius",radius,flush=True)
    assert triangles<=budget and radius<=max_r,(name,triangles,radius)
    obj = g.finish([material("Wet teal porphyry",.52,.13,(.008,.024,.041)),
                    material("Bronze and gold",.29,.58,(.096,.042,.004)),
                    material("Ivory glaze",.32,.07,(.073,.059,.039)),
                    material("Sapphire discharge",.21,.03,(.022,.57,1.2)),
                    material("Orange beacon",.32,.07,(1.18,.27,.018))],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/(name+".glb")
    painted_glb(obj,path)
    report = inspect(path,g.parts)
    assert report["triangles"]==triangles and report["primitives"]==5
    assert report["bounds"][1]==[y_min,y_max],report["bounds"]
    report["horizontal_radius_m"] = round(radius,5)
    report["beacon_center"] = [0.,40.,0.] if name=="needle" else [0.,0.,0.]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+".blend")))=={"FINISHED"}
    return report


if __name__=="__main__":
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    report = {"needle":export("needle",needle,30.,-84.,75.,34000),
              "thunder":export("thunder",thunder,25.,-46.,50.,25000)}
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf8")
    print("PASS storm instruments",[(k,v["triangles"]) for k,v in report.items()])
