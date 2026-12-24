"""Twin breath of the river, the silk exchange gate. Original relief and fish.

The red and pearl carp share the long ribs of an illuminated paper lamp
but bend over different spines.  All local points are Godot metres. Water
is Y=0, and the figures face the arriving rider along +Z.
Run tools/world_tour_blender.ps1 -Model lantern_market.
"""
import json
from math import sin, cos, pi, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, material, tone
from meadow_mill import Joinery
from lantern_passage import hip_roof, rosette, leaf, rail
from tour_paint import painted_glb

ART = ROOT / 'godot/art/lantern'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/lantern_market'
STONE, BRASS, PAINT, SILK, GLAZE, WARM, PEARL, VERMILION, SEA = range(9)
SIDES = (-1,1)

INK, SAPPHIRE, MINT, JADE = '13112c', '18375f', '5adad3', '0a887c'
PINE, PITCH, RAIN, CELADON = '155859', '152842', '157fa4', '1c9499'
SCARLET, RED, RUBY, WINE = 'e73838', 'b92234', 'a21d40', '5e1533'
BLUSH, CORAL, TANGERINE, APRICOT = 'ffb492', 'f45740', 'f87526', 'ffa63a'
RICE, CREAM, SUN, MANGO = 'fff5dd', 'ffe2a2', 'ffd95c', 'f7ad33'
COPPER, BRONZE, BRICK, AZURE = 'd26a2d', '9f4e35', '7c2740', '215bad'
PALE, QUARTZ, SLATE = 'cfb6bc', '9c8db4', '594172'


class Carp:
    """From snout to tail, in a tangent frame with a raised dorsal edge."""

    def __init__(self, side):
        self.side = side
        self.red = side<0
        # Koi are shown in profile, with the near flanks sewn from raised
        # scallops of oiled cloth. The right figure dives back before rising.
        self.knots = ([ (53.,77.,4.65,3.36), (57.,76.,8.2,6.53),
                        (64.,73.8,10.55,8.08), (71.,70.,11.59,9.),
                        (77.,64.8,12.36,9.59), (81.,58.2,12.54,9.48),
                        (82.,51.6,11.46,8.14), (80.,45.,9.54,6.76),
                        (76.,39.,6.45,4.86), (71.,34.5,4.89,3.86),
                        (66.,31.,3.19,2.27) ] if self.red else
                      [ (55.,75.,4.16,3.47), (59.6,72.,8.06,6.28),
                        (64.,67.,10.28,7.47), (68.,61.6,12.06,8.74),
                        (70.,55.3,12.81,9.47), (70.2,49.,12.12,9.32),
                        (71.,43.6,10.25,7.81), (74.,38.6,8.,6.21),
                        (78.,35.,6.43,4.61), (82.5,32.6,4.62,3.64),
                        (86.,31.,3.01,2.65) ])
        self.frame = {}
        self.tint = (CORAL if self.red else CREAM)
        self.glow = VERMILION if self.red else PEARL
        self.fin = (MINT if self.red else SCARLET)
        self.fin_light = SEA if self.red else VERMILION

    def sample(self, u):
        if u in self.frame:
            return self.frame[u]
        # Hermite tangents preserve volume at either end of the silk body.
        rows = self.knots
        i = max(0,min(9,int(u)))
        a,b,c,d = [V(rows[max(0,min(10,j))]) for j in (i-1,i,i+1,i+2)]
        t = u-i
        m,n = (c-a)*.5,(d-b)*.5
        p = (2*t**3-3*t*t+1)*b + (t**3-2*t*t+t)*m + (-2*t**3+3*t*t)*c+(t**3-t*t)*n
        delta = (6*t*t-6*t)*b + (3*t*t-4*t+1)*m + (6*t-6*t*t)*c + (3*t*t-2*t)*n
        along = V((self.side*delta[0],delta[1],0.)).normalized()
        out = V((-self.side*along.y,self.side*along.x,0.))
        value = (V((p[0]*self.side,p[1],7.82)), along, out,p[2],p[3])
        self.frame[u] = value
        return value

    def point(self, u, a, lift=0.):
        p, _, n, w, d = self.sample(u)
        return p + n*((w+lift)*cos(a)) + Z*((d+lift)*sin(a))

    def body(self,g):
        def ribs(i):
            return [self.point(i/4.,j*tau/24) for j in range(24)]

        def tint(i,j,p):
            if i<3:return self.tint
            return (CREAM if i<12 and (j-6)%24<4 else
                    APRICOT if self.red else RICE)
        g.piece([ribs(i) for i in range(41)],tint,self.glow,'bamboo belly',True)
        # The sewing ribs also outline each of the two bell-shaped gills.
        for t in (.53,2.72,9.11,9.74):
            g.tube([self.point(t,j*tau/24,.19) for j in range(25)],
                   .22,COPPER if t>1. else SUN,BRASS,5,'binding')
        for f in SIDES:
            g.tube([self.point(2.32+.28*sin(j*pi/12),f*(.15+2.81*j/12),.39)
                    for j in range(13)],.24,RUBY,PAINT,5,'gill')
            g.tube([self.point(2.15+.28*sin(j*pi/12),f*(.22+2.59*j/12),.49)
                    for j in range(13)],.17,SUN,BRASS,5,'gill rim')

    def scales(self,g):
        # The long teardrop seams are part of the surface, so a change in
        # camera angle makes the highlights roll along the fish's flank.
        for i in range(9):
            u = 2.83+i*.717
            for j in range(12):
                a = tau*(j+.5*(i%2))/12.
                cloth = []
                for k in range(4):
                    v = k*2./3.-1.
                    w = a+v*.254
                    drop = .56+.37*(1.-v*v)
                    cloth.append([self.point(u+h,w,.12+r) for h,r in
                                  ((0.,-.07),(.25,.23),(drop,.42),(drop,-.09))])
                fleck = sin(3.*a+.74*i)+.6*sin(a*4.-.6*i)
                if self.red:
                    color,mat = ((RICE,PEARL) if fleck>.79 else
                                 (SCARLET,VERMILION) if fleck<-.34 else (TANGERINE,WARM))
                else:
                    color,mat = ((CORAL,VERMILION) if fleck<-.72 else
                                 (CREAM,PEARL) if fleck<.74 else (RICE,PEARL))
                g.piece(cloth,lambda k,m,p: tone(color,(.57,1.,1.05,.32)[m]*(1. if k in (1,2) else .78)),
                        mat,'lapped silk scale')
                g.tube([rib[2] for rib in cloth],.115 if i<7 else .089,
                       SUN if i%2 else COPPER,BRASS,4,'couching')

    def eyes_and_mouth(self,g):
        p,along,n,w,d = self.sample(.0)
        # The rim is not a flat disk. Two folds turn back into the mouth.
        for off,k,r,c in ((.23,1.,.55,RUBY),(-.42,.89,.54,BLUSH),(-.78,.75,.23,MANGO)):
            g.tube([p+off*along+n*(w*k*cos(i*tau/20))+Z*(d*k*sin(i*tau/20))
                    for i in range(21)],r,c,BRASS if c==MANGO else SILK,6,'lip')
        g.disk(p-along*.76,-along,2.55,3.64,.29,INK,PAINT,'mouth',12)
        for f in SIDES:
            a = f*1.27
            center = self.point(1.44,a,.23)
            view = (Z*f-.39*along+.24*n).normalized()
            for off,r,h,c,mat in ((0.,3.16,.99,RUBY,PAINT),(.57,2.87,.98,SUN,BRASS),
                                  (1.34,2.47,.61,RICE,PEARL),(1.83,1.97,.95,INK,GLAZE)):
                g.disk(center+view*off,view,r,r*.96,h,c,mat,'carp eye',14)
            g.disk(center+view*2.67+Y*.64-.71*along,view,.49,.49,.34,RICE,PEARL,'glint',8)
            g.tube([center+view*1.16+along*(3.32*cos(j*pi/9))+n*(3.53*sin(j*pi/9))
                    for j in range(10)], [.21,.39,.49,.53,.51,.42,.39,.27,.22,.12],
                   JADE if self.red else RED,PAINT,6,'raised eyelid')
            g.disk(self.point(.52,f*.89,.57),view,.67,.63,.61,WINE,PAINT,'nostril',8)
            a = self.point(.13,2.28*f,.29)
            tail = V((self.side*(59.2 if self.red else 67.2),58.4,7.82+f*9.7))
            g.tube(bez(a,(41.42*self.side,67.17,7.82+f*4.18),
                       (45.8*self.side,52.8,7.82+f*12.1),tail,16),
                   [.49-.022*j for j in range(17)],SUN,BRASS,6,'flowing barbel')
            g.disk(tail,Y,.53,.48,.36,SUN,WARM,'whisker bead',6)

    def fin_panel(self,g,edges,rays,curve):
        # A corrugated translucent-looking silk membrane pulled taut by
        # curved paired bamboo rays. Cross sections join to solid edges.
        outer,inner = edges
        rows = []
        for i in range(2*rays+1):
            t = i/(2*rays)
            line = [a.lerp(b,t) for a,b in zip(outer,inner)]
            curve_weight = sin(pi*t)
            f = (1. if i%2 else 0.)*.59*curve_weight
            row = [p+curve*(sin(pi*k/(len(line)-1))*curve_weight)+Z*f*k/(len(line)-1)
                   for k,p in enumerate(line)]
            rows.append(row)
            if i%2==0:
                g.tube(row,.17 if i else .23,SUN if i%4 else TANGERINE,
                       BRASS,5,'fin ray')
        g.piece([row+[v-Z*.21 for v in reversed(row)] for row in rows],
                lambda j,k,p: tone(self.fin,(1.08 if j%2 else .64)*(1. if k else .51)),
                self.fin_light,'silk fin',True)
        g.tube([row[-1] for row in rows],.18,SUN,BRASS,5,'fin hem')

    def fins(self,g):
        # The dorsal crest is radially attached along the outer bend.
        membrane = []
        for j in range(15):
            t = j/14
            c,along,n,_,_ = self.sample(3.2+t*4.93)
            base = self.point(3.2+t*4.93,0.,-.28)
            end = base+along*(3.37+4.14*t)+n*(1.14+8.67*sin(pi*t)**.59)
            strip = [base,base.lerp(end,.46)+Z*(.93 if j%2 else .35),end]
            membrane.append(strip+[v-Z*.36 for v in reversed(strip)])
            if not j%2:g.tube(strip,.23,SUN,BRASS,5,'dorsal bone')
        g.piece(membrane,MINT,SEA,'turquoise dorsal crest')
        g.tube([row[2] for row in membrane],.31,MANGO,BRASS,5,'dorsal hem')
        s = self.side
        # Pectoral fins fold just under the cheeks and bow outward from
        # the belly. One curves to the water, the other opens like a fan.
        for f in SIDES:
            def q(x,y,z):
                return V((x*s,y,7.82+z*f))
            a = self.point(3.11,2.06*f,.05)
            b = self.point(4.06,2.61*f,-.45)
            if self.red:
                far = bez(a,q(64.,54.,13.1),q(49.2,55.,13.23),q(47.,44.,10.4),6)
                near = bez(b,q(67.,53.,8.8),q(65.,48.,7.1),q(61.8,42.7,6.8),6)
            else:
                far = bez(a,q(48.,57.,11.),q(48.,52.,14.),q(43.6,41.,10.9),6)
                near = bez(b,q(59.,44.,9.68),q(54.,41.,8.71),q(53.4,36.,5.67),6)
            self.fin_panel(g,(far,near),4,V((0.,.61,f*1.21)))
        root = self.point(9.81,0.)
        heart = self.point(9.96,pi*.5)
        bottom = self.point(9.78,pi)
        def p(x,y,z):
            return V((x*s,y,z))
        if self.red:
            inner = bez(heart,p(58.,27.,11.),p(55.,29.,10.),p(52.,28.,8.9),7)
            upper = bez(bottom,p(54.,33.,8.1),p(49.,23.,9.8),p(43.,36.,11.),7)
            lower = bez(root,p(63.,20.,6.8),p(54.,17.,9.4),p(51.,13.,13.9),7)
        else:
            inner = bez(heart,p(93.,27.,12.),p(94.,26.,11.2),p(95.8,24.2,9.),7)
            upper = bez(root,p(94.,34.,7.),p(102.,36.,5.4),p(105.,41.,10.6),7)
            lower = bez(bottom,p(88.,20.,7.24),p(97.,23.,11.),p(101.,11.5,11.7),7)
        self.fin_panel(g,(upper,inner),5,V((1.18*s,0.,2.31)))
        self.fin_panel(g,(inner,lower),5,V((.44*s,0.,-1.74)))

    def sew(self,g):
        self.body(g)
        self.scales(g)
        self.eyes_and_mouth(g)
        self.fins(g)


def balcony(g,side):
    c = 71.72*side
    g.box(c,-1.8,0.,57.1,13.6,30.31,SLATE,STONE,'granite pier')
    g.box(c,4.7,0.,59.2,2.12,31.16,PALE,STONE,'stone lip')
    g.box(c,7.13,0.,57.94,3.4,29.02,QUARTZ,STONE,'plinth')
    for face in SIDES:
        for j in range(8):
            x = side*(47.+j*7.02)
            g.box(x,1.33,face*15.29,6.44,4.21,.91,QUARTZ,STONE,'dressed block')
            g.box(x,7.57,face*14.9,5.97,1.82,1.24,PALE,STONE,'lintel')
            g.beam((x,6.,face*12.),(x,11.,face*19.54),1.42,2.04,RED)
            g.box(x,10.71,face*17.,2.31,1.,5.61,MANGO,BRASS,'bracket cap')
        rail(g,c,19.38*face,8,57.,12.83)
    g.box(c,11.1,0.,62.5,1.22,40.1,WINE)
    g.box(c,12.17,0.,62.92,.98,40.41,JADE)
    g.box(c,12.76,0.,63.,.33,40.41,SUN,BRASS)
    # A stepped timber frame, set behind the curved belly of the lamp.
    for x in (46.78*side,95.*side):
        profile = [(12.,5.77,SLATE),(13.66,5.89,PALE),(15.3,4.16,MINT),
                   (16.,4.64,MANGO),(17.,4.16,RUBY),(22.,3.4,RED),(44.,3.73,SCARLET),
                   (72.,3.26,RED),(75.,3.75,WINE),(76.,4.44,JADE),(78.,4.3,PINE),
                   (79.,4.9,SUN),(81.,4.71,RED),(84.,5.2,WINE)]
        g.tiers([(x,y,-5.91,r,r) for y,r,c in profile],14,[k[2] for k in profile],
                PAINT,'lacquered pillar',smooth=True)
        for h in (24.,66.,72.):
            g.tube([(x,h,-5.91),(x,h+.77,-5.91)],3.91, MANGO,BRASS,14,'binding')
        for j in range(3):
            y = 78.7+2.*j
            g.box(x,y,-4.91,10.5+j*3.6,2.15,5.66,JADE)
            g.box(x,y+1.,-4.91,6.13,1.58,15.7+j*4.24,RED)
            for sign in SIDES:
                g.box(x+sign*(4.2+j*1.8),y+1.1,-4.91,1.88,1.,6.44,MANGO,BRASS)
        g.beam((x,71.,-4.49),(x,85.,13.5),2.31,2.7,PINE)
        g.beam((x,73.,-5.72),(x,85.,-17.),2.2,2.66,RED)
        g.box(x,85.,0.,7.66,3.61,35.61,WINE)
        g.box(x,86.9,0.,8.12,.71,36.1,MANGO,BRASS)
    for y in (23.,71.):
        g.box(c,y,-8.31,46.4,2.7,4.2,PINE)
        g.box(c,y-.99,-8.68,47.5,.47,4.1,MINT,BRASS)
    g.beam((48.*side,24.,-7.81),(93.*side,70.,-7.81),1.01,1.88,WINE)
    g.beam((93.*side,24.,-7.81),(48.*side,70.,-7.81),1.01,1.88,WINE)
    # The two wire pairs disappear into the sealed, oiled-paper form.
    for j in (0.,1.):
        x = side*(61.+j*18.)
        g.tube([(x,84.,7.77),(x,59.-5.*j,7.77)],.27,MANGO,BRASS,6,'hoist line')


def ribbon(g,origin,width,depth,fall,face):
    # Sheared arch of folded brocade, with two hems of raised gold thread.
    def point(t,k):
        x = origin + width*(t-.5)
        y = 84.35-fall*4.*t*(1.-t)+k*(1.16+1.19*sin(pi*t))
        z = face*(depth+1.12*sin(pi*t)+.51*sin(3.*pi*t+k))
        return V((x,y,z))
    rows = []
    for j in range(17):
        t = j/16
        cloth = [point(t,k) for k in (-1.,0.,1.)]
        rows.append(cloth+[p-Z*.31*face for p in reversed(cloth)])
    g.piece(rows,lambda j,k,p: tone(SCARLET if origin else BLUSH,
                                    (.77+.21*sin(j*1.82))*(1. if k!=1 else 1.2)),
            SILK,'silk swag')
    for sign in SIDES:
        g.tube([point(j/16,sign) for j in range(17)],.219,SUN,BRASS,5,'hem stitch')


def beam_and_silks(g):
    g.box(0.,87.,0.,191.,4.76,24.8,PINE)
    for face in SIDES:
        g.box(0.,85.71,13.4*face,192.,6.76,3.82,SAPPHIRE)
        for y,c in ((82.47,JADE),(83.,MANGO),(88.1,CORAL),(88.85,MINT)):
            g.box(0.,y,15.21*face,193.,.57,.82,c,BRASS if c==MANGO else PAINT)
        for i in range(-9,10):
            x = i*10.2
            if i%4==0:
                rosette(g,V((x,85.88,15.42*face)),Z*face,2.95,(APRICOT,MINT),6)
            else:
                g.grain((x-4.45,84.),(x+4.45,87.59),1.47,15.78*face,
                        RED if i%2 else JADE,PAINT)
            g.box(x,89.,17.22*face,2.47,1.35,3.97,RED)
            g.box(x,89.,19.42*face,2.48,.74,.62,MANGO,BRASS)
        ribbon(g,0.,89.,16.29,6.71,face)
        for side in SIDES:
            ribbon(g,side*70.,49.,16.5,9.21,face)
            p = V((44.63*side,83.62,17.8*face))
            g.disk(p,Z*face,4.4,4.4,1.33,WINE,PAINT,'brocade backing',12)
            for d in SIDES:
                loop = [p+face*Z*1.61+X*d*(3.57*sin(j*pi/10.))+Y*(3.7*cos(j*pi/10.))
                        for j in range(11)]
                g.tube(loop,.59,MANGO,BRASS,6,'silk knot')
            g.disk(p+face*1.81*Z,Z*face,1.61,1.6,1.8,RICE,PEARL,'silk knot',10)
            for d in SIDES:
                g.tube(bez(p-Y*2.11,p+X*2.41*d-Y*4.,p-Y*8.1,p+X*d*3.2-Y*12.,7),
                       [.87,.73,.59,.62,.69,.83,.94,.91],
                       SCARLET if d<0 else APRICOT,SILK,5,'loose end')
    hip_roof(g,0.,103.,20.83,90.3,10.71,64.9,7.14,True)
    # Copper upper ridge and the round pearl clasp at its centre.
    p = V((0.,106.3,0.))
    g.tube([p-Z*1.24,p+Z*1.24],9.01,PINE,PAINT,24,'crest')
    for face in SIDES:
        g.disk(p+Z*1.34*face,Z*face,7.4,7.4,1.72,MANGO,BRASS,'moon bezel',18)
        g.disk(p+Z*2.87*face,Z*face,5.94,5.94,2.66,MINT,SEA,'jewel',16)
    for s in SIDES:
        for j in range(4):
            leaf(g,p+X*s*6.,p+X*s*(29.-j*4)+Y*(1.4+j*3.92),Y,
                 1.51,Z*(1.81-j*.71),MANGO if j%2 else MINT,
                 BRASS if j%2 else SEA,'wave crest')


def audit_opening(g):
    width = 110.
    height = 122.
    for face in g.faces:
        x, _, y = zip(*(g.vertices[i] for i in face))
        if max(x)>-37. and min(x)<37.:
            height = min(height,min(y))
        if min(y)<74. and max(y)>0.:
            width = min(width,max(min(x),-max(x)))
    assert width>=37. and height>=74.,(width,height)
    return width,height


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Joinery('Silk exchange • Lantern carp')
    for s in SIDES:
        balcony(g,s)
        Carp(s).sew(g)
    beam_and_silks(g)
    width,height = audit_opening(g)
    count = sum(len(face)-2 for face in g.faces)
    print('Koi',count,width,height,flush=True)
    assert count<63000, count
    mats = [material('Lavender granite',.85),
            material('Brass bindings',.35,.43,(.065,.023,.004)),
            material('Cinnabar lacquer',.56,0.,(.024,.008,.006)),
            material('Silk',.74,0.,(.071,.012,.008)),
            material('Enamel',.27,.09,(.002,.008,.016)),
            material('Orange fibre',.57,0.,(.76,.162,.016)),
            material('Ivory rice paper',.51,0.,(.64,.39,.21)),
            material('Vermilion',.68,0.,(.47,.049,.013)),
            material('River light',.45,.04,(.014,.258,.29))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    obj['clear_span_m'] = width*2.
    obj['clear_height_m'] = height
    path = ART/'koi.glb'
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,version,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,version,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        doc = json.loads(f.read(length))
    draws = doc['meshes'][0]['primitives']
    acc = doc['accessors']
    assert len(draws)==len(mats)
    assert sum(acc[d['indices']]['count'] for d in draws)==count*3
    points = [acc[d['attributes']['POSITION']] for d in draws]
    low = [min(p['min'][i] for p in points) for i in range(3)]
    high = [max(p['max'][i] for p in points) for i in range(3)]
    assert max(-low[0],high[0])<110. and max(-low[2],high[2])<=24.,(low,high)
    assert low[1]>=-9. and high[1]<=122.,(low,high)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_market.blend'))=={'FINISHED'}
    report = dict(file=path.name,bytes=size,min=low,max=high,min_half_width=width,
                  min_height=height,draws=len(draws),triangles=count,parts=dict(g.parts))
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('PASS koi',count,low,high,'opening',width*2,height,flush=True)


if __name__ == '__main__':
    main()
