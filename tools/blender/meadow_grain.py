"""The low flight through the cereal fields, in metres with +Y up.

Each stalk, leaf, awn and petal is a closed solid. One material per tuft.
The root depth allows the wind shader to anchor the blade in uneven soil.
"""
from math import cos, sin, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, V, Y, bpy, inspect, material, linear, tone
from tour_paint import painted_glb

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_grain'
OUT = ROOT / 'godot/art/meadow'
STALK, GRASS, LIME, LEAF = '8fac2b', '8cc632', 'c0e142', '42822d'
HONEY, GOLD, CREAM, STRAW = 'ffa414', 'ffdc41', 'fffaba', 'efb73c'
HEIGHTS = {'corn':3.7, 'yellow':4.2, 'bloom':2.6, 'straw':3.5}
BUDGET = {'corn':620, 'yellow':800, 'bloom':420, 'straw':95}


def flat(a):
    return V((cos(a),0.,sin(a)))


class Sheaf(Carving):
    """Closed four-, six- and eight-triangle forms with a painted keel."""
    def points(self, name, data, faces):
        self.parts[name] += 1
        offset = len(self.vertices)
        for p, colour in data:
            self.vertices.append((p.x,-p.z,p.y))
            self.pigment.append((*linear(colour),1.))
        for f in faces:
            self.faces.append(tuple(offset+i for i in f))
            self.materials.append((0,False))

    def blade(self, root, tip, wide, keel, base, high, part):
        self.points(part, [(root-wide,base), (root+wide,base),
                           (root+keel,tone(base,1.35)), (tip,high)],
                    [(0,1,2),(0,3,1),(1,3,2),(2,3,0)])

    def petal(self, root, tip, mid, wide, keel, base, high, part, diamond=False):
        # Two folded sides share a raised rib. The rear point makes a fuller blade.
        data = [(root,base), (tip,high), (mid+wide,high), (mid+keel,tone(high,1.17)),
                (mid-wide,tone(high,.89))]
        if diamond:
            data.append((mid-keel*.86,tone(base,.87)))
        faces = []
        for a in range(2,len(data)):
            b = a+1 if a+1<len(data) else 2
            faces += [(0,a,b),(1,b,a)]
        self.points(part,data,faces)


def corn(g):
    # Eight individual bent ears, seen at eye height on the first descent.
    for i,(x,z,h,a) in enumerate([
            (-1.69,-.95,3.47,-.48),(-.37,-1.76,3.11,.34),(.76,-1.42,3.59,2.65),
            (1.63,-.18,2.98,2.48),(-.71,-.06,3.37,4.06),(-1.53,1.23,2.88,2.68),
            (.14,1.48,3.24,-.62),(1.54,1.26,3.48,.23)]):
        d = flat(a)
        root = V((x,-.19,z))
        waist = V((x,h*.414,z))+d*.066
        neck = V((x,h-1.2,z))+d*.223
        end = V((x,h-.23,z))+d*.57
        g.tube([root,waist,neck,end],[.061,.055,.042,.031],
               STRAW,0,3,'culm')
        for side in (-1,1):
            mid = waist+Y*(side*.285)
            s = flat(a+side*1.147)
            g.blade(mid,mid+s*.64+Y*(.71+side*.18),Y.cross(s)*.125,
                    Y*.154, 'b58614', GOLD, 'blade')
        axis = end-neck
        for j in range(7):
            # The rachis remains visible through alternating grain pairs.
            n = flat(a+j*2.978+i*.17)
            p = neck+axis*(j*.112)
            extent = 1.-j*.025
            col = [GOLD,'ffd229','ffed78'][((i+j)*5)%3]
            g.petal(p,p+axis*.29+n*(extent*.213),p+axis*.167+n*(extent*.124),
                    Y.cross(n)*(.137*extent),n*(.121*extent),
                    'cf7614',col,'kernel')
        g.blade(end-axis*.16, end+d*.13+Y*.23, Y.cross(d)*.049,
                d*.036, HONEY,CREAM,'awn')
        if i%2==0:
            g.blade(end-axis*.22,end-d*.114+Y*.167,Y.cross(d)*.037,
                    d*.046,GOLD,CREAM,'awn')


def straw(g):
    # Same crop in the middle distance. Pinch each head to a bright, heavy tip.
    for i,(x,z) in enumerate([(-3.,-.75),(-2.14,-2.85),(.08,-3.19),(.6,-.24),
                              (2.19,-2.1),(3.37,.44),(-1.12,.04),(-2.67,1.99),
                              (.95,2.99),(2.52,1.82)]):
        root = V((x,-.21,z))
        h = 3.04+.398*sin(i*37.1)
        side = flat(2.398*i)
        top = root+Y*(h+.21)+side*.42
        belly = root+Y*(h*.754+.21)+side*.137
        g.petal(root,top,belly,Y.cross(side)*.267,side*.211,
                'bf741a',GOLD if i%2 else 'ffe686','spike',True)
        if i in (0,7):
            g.blade(root,root+Y*2.32-side*.773,Y.cross(side)*.28,
                    side*.128,'b1871d',STRAW,'blade')


def foliage(g, root, top, rotation):
    middle = root.lerp(top,.56)-flat(rotation)*.17
    g.tube([root,middle,top],[.09,.073,.067],STALK,0,3,'stem')
    for side in (-1,1):
        base = middle+Y*(side*.357)
        d = flat(rotation+side*1.455)
        g.petal(base,base+d*.93-Y*.192,base+d*.46+Y*.187,
                Y.cross(d)*.34,Y*.104,LEAF,GRASS,'heart leaf',True)


def yellow(g):
    # Turn heads independently, including the lowest one looking out to the left.
    for k,(x,y,z,heading,lift) in enumerate([
            (-1.54,2.42,.47,-.59,.377),(.0,3.12,-.799,.128,.14),
            (1.474,2.83,.712,.822,.47)]):
        n = V((sin(heading),lift,cos(heading))).normalized()
        right = Y.cross(n).normalized()
        up = n.cross(right)
        center = V((x,y,z))
        foliage(g,V((x,-.21,z))-.42*flat(k*2.1),center-n*.092,k*1.71)
        def ray(a):
            return right*cos(a)+up*sin(a)
        rings = [[center+n*depth+ray(i*tau/9)*r for i in range(9)]
                 for depth,r in ((-.17,.146),(.029,.426),(.18,.314))]
        g.piece(rings,lambda j,i,p: (LEAF,'c75c0d','602715')[j],0,'seed disc')
        g.petal(center+n*.092,center+n*.278,center+n*.185,right*.232,up*.21,
                'ae5f16','933610','achenes',True)
        for petals,size in ((13,.935),(9,.711)):
            for i in range(petals):
                a = i*tau/petals+.27*(k+petals)
                d = ray(a)
                cross = ray(a+tau/4)
                r = size*(.978+.042*sin(i*5.41+k))
                flare = .108 if petals==9 else -.092
                g.petal(center+d*.229,center+d*r+n*(flare+.072*sin(3*a)),
                        center+d*(r*.721)+n*(flare+.058),cross*(r*.198),
                        n*.089, HONEY, 'fff921' if i%2 else 'ffc005',
                        'ray floret',petals==13)
        for j in range(4):
            d = ray(j*tau/4+.819)
            g.blade(center-n*.152,center+d*.55-n*.245,d.cross(n)*.158,
                    n*.086,LEAF,LIME,'sepal')


def bloom(g):
    # Cup poppies and blue bachelor buttons have different petal silhouettes.
    for i,(x,y,z) in enumerate([(-2.262,1.832,.312),(-1.041,2.018,-1.531),(.18,1.644,1.862),
                               (1.34,2.077,.266),(2.34,1.891,-1.554)]):
        n = V((.48*sin(i*2.718),.503+.29*cos(i*4.1),.69)).normalized()
        right = Y.cross(n).normalized()
        up = n.cross(right)
        center = V((x,y,z))
        g.tube([V((x,-.18,z))-.285*flat(i*2.1),center], [.059,.036],LEAF,0,3,'stalk')
        poppy = i%2==0
        petals = 4 if poppy else 8
        for j in range(petals):
            a = .56+j*tau/petals+i*.32
            d = right*cos(a)+up*sin(a)
            side = n.cross(d)
            if poppy:
                g.petal(center-n*.032,center+d*.587+n*.268,center+d*.35+n*.229,
                        side*.486,n*.117,'ad111c','ff3220' if j%2 else 'fb1312',
                        'poppy crinkle',True)
            else:
                g.petal(center,center+d*.489+n*.15,center+d*.313+n*.051,
                        side*.143,n*.081,'2016ae','2782ff','cornflower')
                if j%2==0:
                    g.blade(center+d*.282,center+d*.402+side*.093+n*.222,
                            side*.095,n*.062,'2f2dc3','76beff','fringe')
        g.petal(center-n*.043,center+n*.276,center+n*.175,right*.17,up*.17,
                '21183c','16082c' if poppy else '4946d8','seedpod',poppy)
    for i in range(26):
        d = flat(i*2.399)
        root = d*(.55+2.228*((i*7)%25)/25)-Y*.192
        side = flat(i*1.62)
        g.blade(root,root+Y*(1.497+.527*sin(i*6.7))+side*.56,Y.cross(side)*.19,
                side*.135, LEAF,GRASS if i%3 else LIME,'field grass')


def main():
    QA.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    audit = {}
    for build in (corn,straw,yellow,bloom):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        name = build.__name__
        g = Sheaf(name)
        build(g)
        tris = sum(len(f)-2 for f in g.faces)
        assert tris<=BUDGET[name], (name,tris)
        obj = g.finish([material('Harvest pigments',.776)])
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = OUT/(name+'.glb')
        painted_glb(obj,target)
        report = inspect(target,g.parts)
        assert report['triangles']==tris and report['primitives']==1
        lo,hi = report['bounds'][1]
        assert -.35<lo<0 and hi<=HEIGHTS[name], (name,lo,hi)
        assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+'.blend')))=={'FINISHED'}
        audit[name] = report
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS harvest plants', {k:v['triangles'] for k,v in audit.items()},flush=True)


if __name__=='__main__':
    main()
