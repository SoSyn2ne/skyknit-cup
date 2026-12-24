"""Wing and Harp bluffs. Additional rockwork over the two original islands.

The flight, base mesh and this pass share godot/regions/whale/isles.gd via
whale_isles. All controls below are in local metres except angles, which start
at +Z and swing toward +X. Only the new surfaces are sent to the exporter.
"""
import json
from math import cos, sin, pi, tau, radians, hypot, floor
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, ROOT, V, Y, blend, bpy, inspect, material, tone,
                          SLATE as ROCK, METAL as CRYSTAL, LIGHT as SHOOTS)
from tour_paint import painted_glb
from whale_isles import BEDS, shape

QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_bluffs'
OUT = ROOT/'godot/art/whale'
CHAMPAGNE,SHELL,HONEY,OCHRE = 'fff1bb','ffdeb1','ffb650','d4873e'
RUST,CORAL,UMBRA,IRON = '9e3926','f56c39','5c2632','502840'
JADE,REEF,MINT,BLUE = '169c91','358895','8cffe1','4bb5bd'
PATINA,INDIGO,NAVY = '195069','23315a','122044'
LIME,CYPRESS,MOSS,LEAVES = 'b3e455','155338','3d9c55','64c967'

# The gates hang above a white centre pier. Cuts around the water are narrower
# and set back. Each tuple gives the next joint, terminal rock ring, projection,
# offset of the falling point and the amount of added undercut.
WINGS = [
    (-85.,6.47,.132,-1.07,8.),(-72.,7.15,.173,-.8,13.),(-61.,3.24,.148,2.,27.),
    (-55.,10.3,.116,-.1,6.),(-47.,7.73,.135,-1.6,14.),(-40.,3.78,.213,2.3,29.),
    (-34.,8.13,.14,-1.4,17.),(-28.,6.22,.158,1.2,8.),(-23.,8.7,.118,-.4,7.),
    (-18.,4.83,.146,-1.2,14.),(-13.9,6.41,.127,.89,11.),(-10.6,3.12,.183,1.41,31.),
    (-3.4,7.16,.15,-1.6,19.),(2.7,2.57,.172,.41,18.),(7.4,4.64,.232,-1.1,27.),
    (14.3,8.18,.167,2.31,9.),(18.1,9.63,.11,.01,5.),(23.3,3.89,.18,-.98,16.),
    (32.,7.33,.122,.82,7.),(38.5,6.05,.153,1.4,15.),(43.,8.82,.105,-1.3,9.),
    (50.5,4.16,.16,-.6,17.),(57.,5.39,.13,.7,6.),(68.,9.48,.109,-.19,17.),
    (79.,6.32,.132,2.41,10.),(95.,4.65,.158,-1.6,19.)]
HARP = [
    (-83.,5.46,.165,-3.28,24.),(-69.,7.8,.108,-1.32,14.),(-63.,6.11,.146,.62,11.),
    (-57.3,8.53,.119,-.44,11.),(-52.8,3.94,.204,1.32,23.),(-44.1,6.27,.122,.81,19.),
    (-39.4,8.1,.143,-1.65,7.),(-34.3,4.64,.184,-1.04,12.),(-27.,7.29,.165,2.62,20.),
    (-22.5,8.27,.118,.83,8.),(-14.5,5.25,.162,-1.97,18.),(-9.,2.87,.21,1.85,23.),
    (-1.,5.69,.16,-2.41,11.),(6.5,8.,.135,.65,13.),(13.,6.93,.157,-1.64,8.),
    (24.,4.127,.179,2.08,18.),(31.,10.3,.082,.65,11.),(38.,3.88,.162,-.79,19.),
    (51.,6.072,.147,1.74,11.),(59.,4.241,.173,2.19,13.),(71.,8.142,.142,.63,17.)]
SPILLS = {0:((-41.,6.7),(69.,8.16)),1:((-17.,3.54),(40.,6.6))}


class Skin(Carving):
    """Read the exact broken edge and drifting underside from the base sculpt."""
    def __init__(self,index):
        super().__init__('Original rock profile')
        self.index = index
        shape(self,index)
        self.x,self.y,self.z,self.w,self.d,self.h,self.lean,self.slip,yaw,_ = BEDS[index]
        self.ca,self.sa = cos(radians(yaw)),sin(radians(yaw))

    def piece(self,rings,colour,mat=ROCK,detail='stone',smooth=False):
        if detail=='flowstone':
            self.surface = [list(map(V,ring)) for ring in rings]
        super().piece(rings,colour,mat,detail,smooth)

    def point(self,angle,row,push=0.):
        """Interpolate between the original contour loops before displacing."""
        n = len(self.surface[0])
        t = ((90.-angle)/360.*n)%n
        a,b = int(t),(int(t)+1)%n
        j = floor(row)
        first,second = self.surface[j],self.surface[j+1]
        p = first[a].lerp(first[b],t-a).lerp(second[a].lerp(second[b],t-a),row-j)
        if push>0.:
            for site,span in SPILLS[self.index]:
                # Leave an eroded notch where the stream first goes over the lip.
                blend_out = min(1.,abs(angle-site)/span+max(0.,13.-row)*.34)
                push *= .175+.825*blend_out**2
        p.x += self.w*sin(radians(angle))*push
        p.z += self.d*cos(radians(angle))*push
        return p

    def position(self,point):
        # Preserve both the nominal and downwind clearance envelopes in the
        # same space used by Isles.contact, including the dangling filaments.
        x,y,z = point
        if y>-2.:
            y = -2.+.81*(y+2.)/(1.+y+2.)
        fraction = (y/self.h)**2
        for sx,sz in ((0.,0.), (self.lean*fraction,self.slip*fraction), (0.,0.)):
            r = hypot((x-sx)/self.w,(z-sz)/self.d)
            if r>1.074:
                f = (1.074+.055*(r-1.074)/(.055+r-1.074))/r
                x,z = sx+(x-sx)*f,sz+(z-sz)*f
        return V((self.x+x*self.ca+z*self.sa,self.y+y,self.z-x*self.sa+z*self.ca))

    def check(self,vertices):
        top = rmax = effective = 0.
        low = self.y
        for a,c,b in vertices:
            x = (a-self.x)*self.ca-(-c-self.z)*self.sa
            z = (a-self.x)*self.sa+(-c-self.z)*self.ca
            shift = ((b-self.y)/self.h)**2
            rmax = max(rmax,hypot(x/self.w,z/self.d))
            effective = max(effective,hypot((x-self.lean*shift)/self.w,(z-self.slip*shift)/self.d))
            low = min(low,b)
            top = max(top,b)
        assert top<self.y-1. and max(rmax,effective)<1.13,(self.index,top,rmax,effective)
        return dict(min_y=low,max_y=top,top_clearance=self.y-top,
                    radius=rmax,contact_radius=effective)


def unit(angle):
    a = radians(angle)
    return V((sin(a),0.,cos(a)))


def hue(depth,noise):
    # Copper-bearing layers outcrop through a palaeosol of yellow tufa.
    bands = [(0.,HONEY),(.054,CHAMPAGNE),(.123,SHELL),(.162,OCHRE),
             (.186,RUST),(.22,CORAL),(.251,UMBRA),(.266,SHELL),
             (.303,HONEY),(.328,CORAL),(.368,IRON),(.389,REEF),
             (.438,BLUE),(.463,MINT),(.497,JADE),(.526,CORAL),
             (.561,PATINA),(.683,REEF),(.78,INDIGO),(1.3,NAVY)]
    for (a,l),(b,r) in zip(bands,bands[1:]):
        if depth+noise<b:
            return blend(l,r,max(0.,(depth+noise-a)/(b-a)))
    return NAVY


# Cross section of the exposed face. The split running down the middle is
# cut into the rock, with a lip that catches sunlight on its windward side.
CUT = [(-.748,-1.366),(-1.014,-.235),(-.938,.29),(-.762,.713),(-.417,.828),
       (-.146,.969),(.022,.348),(.186,.796),(.617,.928),(.742,.71),
       (1.025,.205),(.916,-.624),(.333,-1.216)]
SHADE = [.22,.31,.49,.83,.97,1.22,.254,.879,1.049,.87,.482,.39,.189]


def monolith(g,bed,seed,left,right,end,height,bend,tail):
    rng = Random(seed)
    half = (right-left)*.5
    center = left+half
    start = rng.uniform(15.28,15.76)
    # Progress down the face, lateral taper and step profile. Shattered
    # cantilevers stand proud over deep, narrower indigo recesses.
    levels = [(0.,.884,-.36),(.046,1.038,.67),(.074,1.107,1.04),
              (.187,.979,.951),(.247,1.05,.936),(.265,.873,.457),
              (.321,1.002,.805),(.373,.976,.911),(.494,.786,.827),
              (.518,.837,.972),(.575,.687,.558),(.692,.722,.863),
              (.769,.614,.933),(.868,.436,.944),(.972,.168,.745),(1.,.052,.696)]
    rings = []
    for j,(f,taper,reach) in enumerate(levels):
        section = []
        wobble = sin(seed*2.782+f*6.143)*half*.105
        point = start-f*(start-end)
        for i,(a,b) in enumerate(CUT):
            angle = center+bend*f+wobble+half*taper*(a+rng.uniform(-.031,.031))
            hook = (.079*sin(i*2.71+seed)+.039*cos(2.74*seed+i*.744))*sin(pi*f)
            off = height*((b*.773+reach*.423)+hook)
            if j==0:
                off = height*(b*.313-.544)
            if j>12:
                off += f*f*.087
            lift = .049*sin(i*1.83+seed)*sin(f*pi)+.056*cos(i*.491+seed)
            p = bed.point(angle,point+lift,off)
            p.y -= (f**3)*(tail*(1.-abs(a)*.193))
            section.append(p)
        rings.append(section)
    def tint(j,i,p):
        depth = (bed.y-p.y)/bed.h
        dot = .012*sin(p.x*.103+p.z*.071)+.006*cos(p.y*.2+i+seed)
        if j<2:
            color = blend(HONEY,CHAMPAGNE,.7 if j==1 else .218)
        elif j>13:
            color = blend(PATINA,INDIGO,.61)
        else:
            color = hue(depth,dot)
        ao = SHADE[i]*(.87+.12*sin(seed*2.4)+.21*cos(p.x*.127+p.y*.052))
        if j in (5,10):
            ao *= .441
        elif j in (2,6,11):
            ao *= 1.34
        return tone(color,ao)
    g.piece(rings,tint,ROCK,'fractured buttress')
    # Thread a milk-quartz stringer down the long plane, splitting into
    # a second narrow vein just before the iron-rich layer.
    vein = [r[5].lerp(r[4],.366+.146*sin(j*1.751+seed)) for j,r in enumerate(rings)]
    if seed%3!=1:
        g.tube(vein[2:13],[.121,.261,.211,.132,.264,.4,.241,.156,.113,.227,.066],
               MINT if seed%3 else SHELL,CRYSTAL,4,'mineral seam')
        g.tube([vein[5],rings[6][4],rings[7][4].lerp(rings[7][3],.66),rings[8][3]],
               [.136,.191,.211,.045],OCHRE,ROCK,4,'vein fork')
    return rings


def splinter(g,p,u,n,length,width,seed):
    # Vertical columns spall into short and long fangs beneath the shoulder.
    rings = []
    lean = sin(seed*1.41)*width*1.17
    for i,(distance,r,drift) in enumerate([
            (-.14,.21,-1.33),(-.046,.87,-.54),(.016,1.,.117),(.42,.813,.173),
            (.484,.616,.067),(.69,.589,.23),(.91,.264,.39),(1.,.067,.59)]):
        at = p+u*(lean*distance)+n*(width*drift)-Y*(length*distance)
        ring = []
        for j in range(7):
            a = tau*j/7.+seed
            s = width*r*(1.+.17*cos(seed+4.914*j+i*.47))
            ring.append(at+(u*cos(a)+n*sin(a)*.647)*s+Y*(r*width*.324*cos(2*a+i*.344)))
        rings.append(ring)
    hues = [UMBRA,HONEY,CORAL,RUST,INDIGO,BLUE,PATINA,NAVY]
    if seed%3:
        hues = [IRON,OCHRE,SHELL,RUST,REEF,MINT,JADE,INDIGO]
    def face(j,i,p):
        return tone(hues[j],.691+.279*sin(i*tau/7.+seed)+.082*sin(i*13.77+j*2.174))
    g.piece(rings,face,ROCK,'fracture spire')


def shelf(g,p,u,n,w,depth,h,seed,colour):
    # Sliced slabs partially buried in the cliffs. The pale horizontal
    # ledges get a strong recessed red-black line under the overhang.
    rings = []
    slope = .32*sin(seed*2.86)
    for j,(v,width,d,t) in enumerate(((.81,.724,.52,-.41),(.41,1.,1.,0.),
                                       (.13,1.084,1.05,.053),(-.64,.729,.77,-.34))):
        ring = []
        for i in range(7):
            a = tau*i/7+.36*seed
            cut = (1.+.148*cos(i*1.967+seed*1.236+j*.094))*w*width*cos(a)
            y = h*(v+cos(a)*slope+.052*sin(i+j))
            ring.append(p+u*cut+n*(depth*(t+d*sin(a)))+Y*y)
        rings.append(ring)
    g.piece(rings,lambda j,i,q:tone(colour[j],.82+.21*sin(i*tau/7+.36*seed)),
            ROCK,'eroded scale')


def strata(g,rings,angle,seed):
    rng = Random(seed*2211)
    n = unit(angle)
    u = Y.cross(n)
    span = (rings[3][3]-rings[3][9]).length
    splinter(g,rings[6][8],u,n,rng.uniform(27.,56.),min(5.191,.301*span),seed)
    if seed%3!=2:
        splinter(g,rings[4][4],u,n,rng.uniform(10.,32.),min(3.472,.233*span),seed+14)
    for j,idx in enumerate((2,2,4,5,8,11,12)):
        m = 4 if (j+seed)%2==0 else 8
        p = rings[idx][m]
        thickness = rng.uniform(.654,2.046)
        depth = rng.uniform(1.78,4.541)
        w = min(9.1,span*rng.uniform(.238,.589))*(1.-.37*j/8)
        if j<2:
            colours = [CHAMPAGNE,SHELL,HONEY,RUST]
        elif j<5:
            colours = [HONEY,CORAL,RUST,UMBRA] if (seed+j)%3 else [SHELL,HONEY,OCHRE,RUST]
        else:
            colours = [MINT,BLUE,PATINA,INDIGO]
        shelf(g,p,u,n,w,depth,thickness,seed+j,colours)


def crystal(g,p,axis,r,roll):
    # Five unequal prismatic planes and an oblique refractive tip.
    axis_len = axis.length
    tangent = axis.normalized()
    u = tangent.cross(V((0.,0.,1.))).normalized()
    v = u.cross(tangent)
    rings = []
    for j,(t,w) in enumerate(((-.31,.53),(.0,.987),(.571,1.),(.781,.771),(1.,.034))):
        ring = []
        for i in range(5):
            a = i*tau/5+roll
            high = t+.106*cos(a)*w*r/axis_len
            ring.append(p+axis*high+(u*cos(a)+v*sin(a))*r*w)
        rings.append(ring)
    g.piece(rings,lambda j,i,q:tone((PATINA,REEF,JADE,MINT,CHAMPAGNE)[j],
            .777+.221*sin(i*3.37+roll)),CRYSTAL,'crystal fleck')


def lode(g,rings,angle,seed):
    rng = Random(seed+9183)
    n = unit(angle)
    u = Y.cross(n)
    origin = rings[9][4 if seed%2 else 8]
    for i in range(6):
        base = origin+u*(i-2.5)*.838+Y*rng.uniform(-2.19,1.254)
        slope = n*rng.uniform(.06,.761)+u*((i-2.5)*.257)-Y
        size = 12.31 if i==2 else rng.uniform(2.131,8.352)
        crystal(g,base,slope*size,size*rng.uniform(.126,.267),i*.317+seed)
    for j in range(3):
        p = rings[2+j][8]
        crystal(g,p,n*1.817+u*rng.uniform(-1.294,1.294)-Y*3.988,.864,seed+j)


def frond(g,p,drift,n,size,colour):
    # The four-sided folded blade has a high central rib and dipped tips.
    tangent = drift.normalized()
    u = tangent.cross(n).normalized()
    v = u.cross(tangent)
    mid = p+drift*.412+v*size*.264
    points = [p,p+drift-v*(size*.149),mid+u*size,mid+v*size*.304,
              mid-u*size,mid-v*size*.227]
    first = len(g.vertices)
    g.parts['trailing leaves'] += 1
    for at,gain in zip(points,(.417,.747,.925,1.246,1.014,.667)):
        x,y,z = g.place(at)
        g.vertices.append((x,-z,y))
        g.pigment.append((*tone(colour,gain),1.))
    for i in range(2,6):
        j = i+1 if i<5 else 2
        g.faces.extend(((first,first+i,first+j),(first+1,first+j,first+i)))
        g.materials.extend(((SHOOTS,False),(SHOOTS,False)))


def roots(g,bed,angle,length,twist,seed):
    rng = Random(seed+193)
    n = unit(angle)
    u = Y.cross(n)
    anchor = bed.point(angle,15.68,-.086)
    lip = bed.point(angle,14.91,.153)
    for i in range(3):
        reach = length*(1. if i==0 else (.472 if i==1 else .73))
        direction = 1. if i!=1 else -1.
        spread = i*direction*2.912
        path = [anchor+u*spread*.43]
        for k in range(13):
            t = k/12
            drift = spread+twist*(1.-cos(t*3.4))*.503+i*sin(t*8.4+seed)*1.421
            bow = 1.219+sin(t*7.344+seed+i)*1.627*min(1.,t*3.18)
            path.append(lip+u*drift+n*bow-Y*(reach*t))
        g.tube(path,[1.762]+[(1.-k/13.)*(1.567 if not i else .774) for k in range(13)],
               CYPRESS if not i else PATINA,SHOOTS,5,'verdigris root')
        for j in range(1,12):
            s = -1 if (j+i)%2 else 1
            size = (1.-j*.055)*rng.uniform(.964,1.614)
            vein = u*(s*rng.uniform(1.021,2.3))+n*.662-Y*rng.uniform(.737,2.341)
            frond(g,path[j],vein*size,n,size,(LIME,MOSS,LEAVES,JADE)[(j+i+seed)%4])
        if i==0:
            for j in (4,7):
                side = -1 if j%2 else 1
                hook = [path[j]+u*(side*4.661*sin(k*.418))+n*k*.311
                        -Y*(k*1.317-.963*sin(k*.927)) for k in range(8)]
                g.tube(hook,[.529,.477,.421,.368,.311,.235,.18,.062],JADE,
                       SHOOTS,4,'lateral feeder')
        for s in (-1,1):
            frond(g,path[1],(u*3.522*s+n*1.426-Y*2.1),n,1.845,
                  MOSS if s<0 else LIME)


HANGING = {
    0:[(-69.,28.,-3.),(-60.,54.,5.),(-51.,47.,-2.),(-47.,30.,2.),(-35.,18.,1.),
       (-28.,49.,3.),(-23.,36.,-1.),(-17.,24.,-3.),(-5.,43.,2.),(14.,57.,-2.),
       (27.,19.,1.),(44.,35.,3.),(58.,24.,1.)],
    1:[(-63.,29.,3.),(-45.,36.,-4.),(-38.,22.,2.),(-24.,50.,1.),(-20.,19.,3.),
       (-13.,25.,2.),(-7.,42.,-2.),(4.,17.,1.),(13.,45.,-4.),(24.,23.,3.),
       (32.,43.,2.),(46.,32.,-3.),(58.,16.,3.),(72.,24.,-2.)]}


def bluffs(g,index):
    bed = Skin(index)
    g.place = bed.position
    left = -98.4 if index==0 else -99.1
    start = len(g.vertices)
    for k,(right,end,height,bend,tail) in enumerate(HARP if index==0 else WINGS):
        seed = 301*index+k+543
        rings = monolith(g,bed,seed,left,right,end,height,bend,tail)
        center = (left+right)*.5
        strata(g,rings,center,seed)
        if k%3!=1:
            lode(g,rings,center,seed)
        left = right
    for i,(angle,length,drift) in enumerate(HANGING[index]):
        roots(g,bed,angle,length,drift,i+index*19)
    return bed.check(g.vertices[start:])


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g = Carving('bluffs')
    checks = {str(i):bluffs(g,i) for i in (1,0)}
    tris = sum(len(f)-2 for f in g.faces)
    print('Shelf audit',tris,checks,flush=True)
    assert tris<=85000
    mats = [material('Wheat tufa, cuprite and blue limestone',.828,.022),
            material('Malachite and chalcocite needles',.294,.252,(.009,.064,.054)),
            material('Lime shoots and oxidised roots',.771)]
    obj = g.finish(mats,release_geometry=True)
    counts = g.parts
    del g
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = OUT/'bluffs.glb'
    painted_glb(obj,path)
    audit = inspect(path,counts)
    assert audit['primitives']==len(mats) and audit['triangles']==tris
    audit['island_envelopes'] = checks
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Gate Bluffs.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS floating bluffs',tris,'triangles',flush=True)


if __name__=='__main__':
    build()
