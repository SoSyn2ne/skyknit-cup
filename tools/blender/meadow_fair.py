"""Sheaf Festival. A curled silk rotor, cast iron wind tower and flying ornaments.

All measurements below are Godot metres. +Y is up, +Z faces the valley.
Spin the rotor at (0, 80, 20) about its local Z axis. Both kites pivot at
the intersection of their spars. The swallow looks along +Z.
"""
from math import cos, hypot, pi, sin, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, V, X, Y, Z, bez, blend, bpy, inspect, material,
                          tone, SLATE as CLOTH, METAL)
from tour_paint import painted_glb

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_fair'
OUT = ROOT / 'godot/art/meadow'
GOLD, STEEL, SHADE, COPPER = 'e9a030', '39787a', '15384b', 'a0542d'
HONEY, SUN, LINEN, RED = 'ffcf55', 'fff29a', 'fff4d8', 'b32040'
# Pairs of pigments on either side of the rolled pocket on each blade.
SILKS = [('119582', '78fce3'), ('99c426', 'fff493'), ('d62251', 'ffb19e'),
         ('a81789', 'ff97f4'), ('f17810', 'ffe07d'), ('ffac0f', 'fff388'),
         ('6921bc', 'db8cff'), ('095fbd', '48e7ff')]


def polar(angle, radius, z=0.):
    return V((cos(angle)*radius, sin(angle)*radius, z))


def seam(g, pts, radius, colour, name, mat=CLOTH):
    g.tube(pts, radius, colour, mat, n=5, detail=name)


def silk(g, field, cuts, steps, ink, thickness, label):
    """Close individual strips, keeping the seam sharp where the fabric folds."""
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        sections = []
        for k in range(steps+1):
            left, right = field(k/steps, a), field(k/steps, b)
            sections.append([left+Z*thickness, right+Z*thickness,
                             right-Z*thickness, left-Z*thickness])

        def dye(j, v, p):
            u = a if v in (0, 3) else b
            return ink(j/steps, u, i, v < 2)

        g.piece(sections, dye, CLOTH, label)


def vane(g, angle, base, lip):
    # The leading selvedge rolls towards the viewer. The other edge tucks
    # underneath its neighbour. Both meet at a narrow swept outer point.
    def sail(t, u):
        spread = (.844-.44*(1.-t)**6)*(1.-.985*t**5)
        turn = angle+.28*t+.75*t*t+.145*sin(1.46*pi*t)
        roll = u-.5+.063*sin(tau*u)
        z = (2.6*cos(pi*u)+4.3*sin(pi*u)-3.7*u)*(.53+.47*sin(.84*pi*t))
        z = z*(1.-.83*t**6) + 1.9*sin(tau*t) - .95*t
        return polar(turn+spread*roll, 5.8+47.65*t, z)

    def tint(t, u, i, front):
        tinting = .15+.74*(1.-u)**1.7+.08*sin(3*pi*u)
        col = blend(base, lip, tinting if front else .33+.49*u)
        return tone(col, (.56+.58*sin(.73*pi*t)) * (.77 if i==5 else 1.))

    silk(g, sail, [0.,.085,.22,.34,.5,.62,.73,.88,1.], 20, tint, .145, 'curled silk')
    for u, colour, width in [(0., SUN, .255), (.34, lip, .16), (1., GOLD, .205)]:
        seam(g, [sail(k/20, u) for k in range(21)], width, colour, 'bound edge')
    # Bias-cut cloth panels, crossing battens and gilt stitches.
    for t in (.205,.525,.745,.877):
        seam(g, [sail(t, j/12)+Z*.16 for j in range(13)], .109,
             blend(base, LINEN, .55), 'bias seam')
    for i in range(15):
        t = .21+i*.042
        seam(g, [sail(u, .085)+Z*.22 for u in (t, t+.022)],
             .094, LINEN, 'hand stitch')
    for t in (.25, .45, .65, .76, .84):
        for u in (0., 1.):
            g.disk(sail(t, u)+Z*.18, Z, .375, .375, .18, HONEY, METAL, 'eyelet', 7)
    # A woven wheat sprig follows the twist instead of floating on a flat decal.
    seam(g, [sail(t/20,.62)+Z*.21 for t in range(6,16)], .115, SUN, 'wheat stem')
    for i in range(6):
        t = .334+.054*i
        for side in (-1,1):
            grain = [sail(t+.074*f, .62+side*.136*f)+Z*.26 for f in (0.,.31,.69,1.)]
            seam(g, grain, [.097,.41,.4,.079], HONEY if side==1 else SUN, 'wheat grain')


def boss(g, origin, radius, front):
    # Turned sun, crenellated rim and raised eight-point compass on both faces.
    def plate(profile, sides, colour, detail):
        rings = [[origin+polar(tau*i/sides, w*radius, front*z*radius)
                  for i in range(sides)] for z, w in profile]
        g.piece(rings, lambda j,i,p: colour[j], METAL, detail)
    plate([(0.,.81),(.1,1.),(.24,.99),(.29,.9),(.345,.87),(.36,.75)], 40,
          [SHADE, COPPER, GOLD, SUN, GOLD, COPPER], 'turned rim')
    plate([(.35,.79),(.395,.76),(.427,.655)], 32,
          [COPPER, HONEY, GOLD], 'sun')
    for i in range(16):
        a = i*tau/16
        g.disk(origin+polar(a,.865*radius,front*.328*radius),front*Z,
               .048*radius,.048*radius,.041*radius, SUN, METAL, 'keystone', 7)
        length = .694 if i%2==0 else .508
        u = polar(a,1.)
        v = polar(a+pi/2,1.)
        rings = []
        for dist, width, lift in ((.14,.043,.485),(.28,.085,.54),(length,.007,.45)):
            p = origin+(dist*u+Z*(front*.42))*radius
            rings.append([p-width*radius*v, p+Z*(front*(lift-.42)*radius),
                          p+width*radius*v, p-Z*(front*.059*radius)])
        g.piece(rings, lambda j,k,p: [HONEY,SUN,GOLD,COPPER][k], METAL, 'chased rays')
    g.disk(origin+Z*(front*.48*radius), Z*front, .268*radius, .268*radius,
           .138*radius, SUN, METAL, 'bezel', 16)
    g.disk(origin+Z*(front*.56*radius), Z*front, .188*radius, .188*radius,
           .185*radius, RED, METAL, 'garnet', 12)


def pinwheel(g):
    for i, (base, lip) in enumerate(SILKS):
        vane(g, -.24+i*pi/4, base, lip)
    g.tube([-Z*4.65,Z*4.65], 7.63, SHADE, METAL, 32, 'drum')
    for front in (-1,1):
        boss(g, Z*(front*4.11), 9.48, front)


def banner(g, a, b):
    """Catenary supporting three swallowtail pennants over a viewing arch."""
    middle = (a+b)*.5 - 4.*Y
    def rope(t):
        return (1.-t)**2*a+2.*t*(1.-t)*middle+t*t*b
    seam(g, [rope(i/18) for i in range(19)], .19, HONEY, 'halyard', METAL)
    for i, c in enumerate((RED, LINEN, '0f8c9d')):
        def pennant(t, u):
            start = rope(.066+i*.3+.265*u)
            h = 7.+abs(u-.5)*5.+(1 if i==1 else 0.)
            wave = (.37*sin(pi*(u*2.+t))+.89*t)*t
            return start-Y*(h*t)+X*(.93*t)+Z*wave

        def stripes(t, u, k, front):
            return HONEY if k in (0, 5) or t<.1 or t>.95 else c

        silk(g, pennant, [0.,.09,.26,.5,.74,.91,1.], 6, stripes, .092, 'swallowtail')
        for u in (0.,1.):
            seam(g,[pennant(j/6,u) for j in range(7)], .11, GOLD,'gold braid')
        p = pennant(.4,.5)
        for side in (-1,1):
            g.disk(p+Z*(side*.42),Z*side,.66,1.09,.52,
                   RED if c==LINEN else SUN,METAL,'tassel medal',8)


def winch(g):
    # Flared trestle. Tapering legs approach a separate axle bearing.
    tiers = [(4.,16.,13.), (24.,13.6,10.8), (43.,10.,8.), (60.,7.25,5.8), (74.,5.95,4.6)]
    signs = ((-1,1),(1,1),(1,-1),(-1,-1))
    levels = [[V((sx*w,y,sz*d)) for sx,sz in signs] for y,w,d in tiers]
    for i,(sx,sz) in enumerate(signs):
        foot = levels[0][i]
        profile = [(0.,3.98),(1.,3.96),(1.58,3.36),(4.,3.33),(4.4,3.74),
                   (5.2,3.78),(5.66,2.94),(6.57,2.66)]
        g.tiers([(foot.x,y,foot.z,w,w) for y,w in profile],8,
                ['955042','c47546','f3c780',LINEN,'a85836','fdcc80',COPPER,GOLD],
                CLOTH,'masonry shoe',pi/8)
        g.tube([p[i] for p in levels],[2.18,1.81,1.49,1.21,1.16],
               STEEL,METAL,8,'iron leg')
        for sx2,sz2 in ((.68,.68),(-.68,-.68)):
            g.tube([p[i]+V((sx2*sx,0,sz2*sz))*r
                    for p,r in zip(levels,[2.12,1.75,1.44,1.18,1.1])],
                   .367,GOLD,METAL,5,'gilded flange')
        for k in range(1,len(levels)):
            p = levels[k][i]
            g.tube([p-Y*1.7,p-Y*1.3,p+Y*1.3,p+Y*1.7],[1.86,2.1,2.1,1.81],
                   COPPER,METAL,8,'knuckle')
            g.disk(p+X*sx*1.83,X*sx,.78,.78,.5,HONEY,METAL,'lock nut',6)
            g.disk(p+Z*sz*1.83,Z*sz,.78,.78,.5,HONEY,METAL,'lock nut',6)
    for i in range(4):
        j = (i+1)%4
        n = (Z,X,-Z,-X)[i]
        for k in range(1,len(levels)):
            a,b = levels[k][i],levels[k][j]
            c,d = levels[k-1][i],levels[k-1][j]
            g.tube([a,b],1.28,STEEL,METAL,8,'transom')
            g.tube([a+Y,b+Y],.46,GOLD,METAL,6,'edging')
            if k==1:
                # Keep the ground storey open beneath a pair of bent trusses.
                for leg in (c,d):
                    m = (a+b)*.5
                    # Tangent springs out of the post before curving into the crown.
                    spring = bez(leg,leg+Y*13.,m+X*(leg.x-m.x)*.6+Z*(leg.z-m.z)*.6,m,n=12)
                    g.tube(spring,1.14,SHADE,METAL,7,'radius brace')
                    seam(g,[p+n for p in spring],.24,HONEY,'arc edge',METAL)
                if i in (0,2):
                    banner(g,a+n*1.58,b+n*1.58)
                continue
            middle = (a+b+c+d)*.25
            g.tube([a,d],.62,'a44e37',METAL,6,'diagonal')
            g.tube([b,c],.62,'c67537',METAL,6,'diagonal')
            g.disk(middle+n*.3,n,1.47,1.47,.89,GOLD,METAL,'brace rosette')
            g.disk(middle+n*1.18,n,.59,.59,.44,COPPER,METAL,'bolt',6)
            for outer, inner in ((a,c), (b,d)):
                root = (inner+outer)*.5
                peak = (a+b)*.5
                scroll = bez(root,root+Y*4.4,peak+(outer-peak)*.69,peak,n=8)
                seam(g,scroll,.317,HONEY,'iron scroll',METAL)
    # An iron-capped timber headstock with a bronze maintenance wheel behind.
    g.tiers([(0,y,0,r,r*.89) for y,r in [(70.,10.),(72.,11.8),(73.,11.75),
              (74.,10.),(85.,9.),(86.,11.),(87.,10.8),(87.5,9.),(92.,3.),(93.,1.25)]],
            8,[COPPER,GOLD,HONEY,RED,'851e37',COPPER,GOLD,'367774',STEEL,HONEY],
            METAL,'headstock',pi/8)
    for j in range(12):
        a = j*tau/12
        edge = polar(a,10.,-12.)+Y*80
        g.tube([Y*80-Z*12,edge],.51,HONEY,METAL,6,'handwheel spoke')
        g.disk(edge,-Z,.84,.84,.67,GOLD,METAL,'rosette',7)
    g.tube([polar(i*tau/36,10.,-12.)+Y*80 for i in range(37)],.82,
           COPPER,METAL,7,'handwheel')
    g.tube([Y*80+Z*d for d in (-16.,-13.,-6.,7.,13.,17.,20.)],
           [2.6,4.95,6.,5.57,4.4,3.7,3.57],SHADE,METAL,16,'axle')
    for z in (-13.,9.,13.):
        g.tube([Y*80+Z*(z-.53),Y*80+Z*(z+.53)],5.65,GOLD,METAL,16,'band')
    boss(g, Y*80-Z*15., 4.5, -1)


def kite(g):
    """A diamond cut from two silk triangles. The spar bends at the shoulders."""
    def fly(t, u):
        y = 9.-24.*t
        span = .06+10.44*(1.-(y/9. if y>0. else -y/15.))
        x = span*(u*2.-1.)
        slack = 1.-abs(u*2.-1.)
        lift = span*(.082*sin(2.*pi*slack)+.21*slack-.21)
        return V((x,y,lift))

    def dye(t, u, i, front):
        if i in (0,9):
            return HONEY
        if i in (4,5):
            return 'fff6bf'
        top = ('c32948','eb4332','f8871b','ffc41e','fff3ab',
               'fce38d','ffac12','128ea8','1757ca','132461')
        tail = ('2a0851','542ace','0bb394','e7c215','fbb33d',
                'ffe86d','15b7cb','2458b9','7723be','381861')
        return tone(top[i] if t<=.375 else tail[i], .76+.23*sin(pi*u)+.21*cos(5*pi*t))

    silk(g,fly,[0.,.028,.16,.32,.457,.5,.543,.68,.84,.972,1.],24,dye,.061,'taffeta')
    for v in (0.,.16,.84,1.):
        seam(g,[fly(i/24,v) for i in range(25)],.091,LINEN,'diamond tape')
    for u in (.32,.68):
        for i in range(12):
            t = .029+i*.078
            seam(g,[fly(t,u)+Z*.096,fly(t+.041,u)+Z*.096],.075,LINEN,'bias stitch')
    # Battens and a small embossed tie where the spars meet.
    for front in (-1,1):
        g.tube([fly(.375,i/18)+Z*(front*.084) for i in range(19)],.123,
               'eb9b43',CLOTH,6,'bow')
        g.tube([fly(0.,.5)+Z*(front*.09),fly(1.,.5)+Z*(front*.09)],.11,
               'eeaf41',CLOTH,6,'spine')
        g.disk(Z*(front*.103), Z*front, 1.74, 1.77, .45, RED, CLOTH, 'tie', 12)
        g.disk(Z*(front*.523), Z*front, 1.42, 1.38, .25, HONEY, METAL, 'tie gem', 10)
        for i in range(4):
            a = i*pi/2
            path = [polar(a,r,z*front) for r,z in [(.54,.81),(1.1,.71),(1.87,.47)]]
            seam(g,path,[.067,.31,.047],SUN,'sun point')
        g.disk(Z*(front*.76),Z*front,.56,.56,.27,'1077ca',METAL,'enamel',10)


def ray(g):
    """A broad festival sun, with fluted rays and scalloped wingtips."""
    def sun(t, a):
        rim = .926+.074*cos(a*12)
        d = .105+.895*t
        return V((10.54*cos(a)*rim*d, (8.25-1.1*sin(a))*sin(a)*rim*d,
                  -2.22*d*d + .69*d*sin(a*12.)+.27*d*cos(4.*a)))

    for k in range(12):
        def sector(t, u):
            return sun(t,tau*(k+u)/12.)
        def paint(t, u, i, front):
            if i==0 or i==5:
                return GOLD
            if t>.88:
                return ('8d186a','242fa4','941233')[k%3]
            if t>.69:
                return ('ffb026','ffe566','ff7b2e')[k%3]
            if i in (1,4):
                return ('fa3341','f2880f','e51283')[k%3]
            return tone('fff9a6',.64+t*.53)

        silk(g,sector,[0.,.08,.32,.5,.68,.92,1.], 9,paint,.062,'sunburst')
        seam(g,[sector(i/9.,0.) for i in range(10)],.102,
             HONEY,'bamboo spar')
        seam(g,[sector(1.,i/6) for i in range(7)],.12,
             LINEN,'fluted hem')
        for j in range(4):
            seam(g,[sector(.78,u)+Z*.087 for u in (j*.25+.04,j*.25+.16)],
                 .074,SUN,'applique')
        g.disk(sector(.66,.5),Z,.246,.246,.147,SUN,METAL,'star stitch',7)
    for side in (-1,1):
        g.disk(Z*(side*.08), Z*side, 3.07, 2.96, .49,
               'a81940',CLOTH,'sun medallion',24)
        g.disk(Z*(side*.41), Z*side, 2.44, 2.37, .73,
               'ffb921',METAL,'sun medallion',24)
        g.disk(Z*(side*.98), Z*side, 1.73, 1.71, .49,
               'fff796',CLOTH,'sun medallion',24)


def swallow(g):
    """Barn swallow with an ochre bib, swept primaries and a long fork."""
    navy, indigo = '132448', '293a68'
    # z, centre height, half width and half depth of the breast.
    profiles = [(-1.21,.13,.085,.057),(-.87,.057,.16,.129),(-.45,.02,.236,.22),
                (.03,0.,.31,.302),(.47,.024,.253,.229),(.6,.135,.222,.191),
                (.84,.143,.215,.196),(.984,.098,.128,.108)]
    rings = [[V((w*cos(a),y+h*sin(a),z))
              for a in (i*tau/14 for i in range(14))] for z,y,w,h in profiles]

    def plumage(j,i,p):
        if i in range(8,14):
            return ('c4472b' if j>=5 else LINEN if j>0 else navy)
        return '1e4277' if i in (2,3,4) else navy

    g.piece(rings,plumage,CLOTH,'countershading',True)
    g.tube([(.0,.103,.91),(.0,.09,1.02),(.0,.055,1.235)],
           [.107,.09,.011],navy,CLOTH,7,'beak',1.52)
    for side in (-1,1):
        eye = V((.2*side,.162,.828))
        g.disk(eye,X*side,.071,.072,.031,'091629',CLOTH,'eye',8)
        g.disk(eye+X*(.035*side)+Y*.018,X*side,.017,.016,.008,
               LINEN,CLOTH,'catchlight',6)
        span = [(0.13,.05,.352,-.49),(.46,.31,.434,-.56),
                (.99,.65,.387,-.609),(1.29,.768,.258,-.642),
                (1.67,.79,-.068,-.71),(2.07,.714,-.482,-.906),
                (2.47,.575,-1.083,-1.119)]
        wing = []
        for x,y,leading,trailing in span:
            cross = []
            for q,zh in [(0.,0.),(.18,.086),(.52,.059),(1.,.012),
                         (1.,-.012),(.52,-.048),(.18,-.066)]:
                cross.append(V((side*x,y+zh*(1.14-.37*x),
                                leading+(trailing-leading)*q)))
            wing.append(cross)

        def feathers(j,i,p):
            if j in (1,2,3,4) and i in (4,5,6):
                return 'd3dec8' if i==5 else '889abd'
            return indigo if i in (1,2,6) else navy

        g.piece(wing,feathers,CLOTH,'banked wing',True)
        for j in range(5):
            lead = wing[j+1][2]
            tip = wing[j+1][3] + V((.17*side, -.034, -.164+.011*j))
            g.tube([lead,lead.lerp(tip,.6),tip], [.061,.068,.009],
                   navy, CLOTH, 5, 'primary',2.2)
        fork = []
        for x,y,z,w in [(.094,.011,-.61,.1),(.17,.117,-1.14,.182),
                        (.32,.195,-1.66,.117),(.564,.305,-2.29,.021)]:
            p = V((side*x,y,z))
            fork.append([p-X*w,p+Y*.04,p+X*w,p-Y*.031])
        g.piece(fork,lambda j,i,p: LINEN if j==2 and i==1 else navy,CLOTH,'streamer')


def main():
    QA.mkdir(parents=True,exist_ok=True)
    OUT.mkdir(parents=True,exist_ok=True)
    audit = {}
    for builder in (pinwheel, winch, kite, ray, swallow):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.preferences.filepaths.save_version = 0
        name = builder.__name__
        g = Carving(name)
        builder(g)
        mats = [material('Painted festival silk' if builder!=swallow else 'Swallow feathers',.71)]
        if builder!=swallow:
            mats.append(material('Spun brass and painted iron',.325,.32))
        if builder==pinwheel:
            # Carving stores (x, -z, y) until the export to Godot.
            radius = max(hypot(x,y) for x,neg_z,y in g.vertices)
            assert radius<=54. and all(abs(pos[1])<=12. for pos in g.vertices)
        count = sum(len(f)-2 for f in g.faces)
        obj = g.finish(mats, release_geometry=True)
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = OUT/(name+'.glb')
        painted_glb(obj,target)
        stats = inspect(target,g.parts)
        assert stats['triangles']==count
        if builder==pinwheel:
            stats['rotor_radius'] = radius
            stats['pivot_on_winch'] = [0,80,20]
        elif builder==winch:
            assert stats['max_radius']<=28 and stats['bounds'][1][0]==0.
        elif builder in (kite,ray):
            assert 20. < stats['bounds'][0][1]-stats['bounds'][0][0] < 22.
        audit[name] = stats
        assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+'.blend')))=={'FINISHED'}
    total = sum(stats['triangles'] for stats in audit.values())
    assert total<90000, total
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS Sheaf Festival',total,'triangles',flush=True)


if __name__=='__main__':
    main()
