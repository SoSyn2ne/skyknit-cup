"""Original Star Sand caravan, in Godot metres. Ground at Y=0, +Z forward.

Run tools/world_tour_blender.ps1 -Model dunes_caravan. All embroidery, flame
colours, ceramic glazes and leaflets are modelled here without image textures.
"""
from math import cos, pi, radians, sin, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, ROOT, V, X, Y, Z, SLATE as CLOTH, METAL, LIGHT,
                          bez, blend, bpy, inspect, material, tone)

ART = ROOT / 'godot/art/dunes'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/dunes_caravan'
INK, LAPIS, DEEP, SEA, JADE, MINT = '201332', '193167', '084E68', '018998', '0AB6BB', '78E5D0'
PLUM, WINE, RED, COPPER, GOLD, SUN = '491F30', '912E3C', 'DD3A2B', 'BC5326', 'FBA82D', 'FFDD77'
LEATHER, WOOD, HIDE, SAND, LINEN = '542B2A', '8E4530', 'C77538', 'EEAD65', 'FFE1AA'
SIDES = (-1, 1)


def radial(a):
    return X*sin(a) + Z*cos(a)


def turn(g, rows, n, part, mat=CLOTH, x=0., z=0., phase=0.):
    """Stack a profile of (height, radius, pigment), including hollow lips."""
    g.tiers([(x, h, z, r, r) for h, r, _ in rows], n, [ink for _, _, ink in rows],
            mat, part, phase)


def strip(g, pairs, thickness, paint, part, mat=CLOTH):
    # A closed cloth hem. The offset can follow the normal of a curved surface.
    rows = []
    for j, (a, b) in enumerate(pairs):
        a, b = V(a), V(b)
        d = thickness(j) if callable(thickness) else thickness
        rows.append([a, b, b+d, a+d])
    g.piece(rows, paint, mat, part)


def compass(g, center, front, r, depth, colour=SUN, stretch=1., slope=0.):
    """Long cardinal and short diagonal points of the merchants' brass star."""
    right = Y.cross(front)
    ring = []
    for j in range(16):
        a = j*tau/16
        length = r*(1., .29, .65, .29)[j % 4]
        ring.append(center + length*(right*sin(a) + (Y+front*slope)*(stretch*cos(a))))
    g.piece([ring, [p+front*depth for p in ring]], colour, METAL, 'navigator star')


def grass(g):
    # Folded leaves fan out from a low rosette, bent by the prevailing wind.
    for i in range(10):
        d = radial(i*2.4)
        side = Y.cross(d)
        h = .41 + .059*i
        w = .89 - .063*i
        rings = []
        for t, width in [(0., .049), (.52, .103), (1., .008)]:
            p = d*(.089+w*t**1.75) + Y*(h*t*(1.67-.67*t)) + X*(.15*t)
            rings.append([p-side*width, p+side*width, p-d*width*.56])
        g.piece(rings, lambda j, k, p: ('755537', 'B49942', 'FFE690')[j], CLOTH, 'dry sedge')
    for s, top in [(-1, .89), (1, 1.2)]:
        x, z = .24*s+.06, .13*s
        turn(g, [(0, .034, '786132'), (top-.12, .022, 'C7AD47')], 3, 'stem', x=x, z=z)
        turn(g, [(top-.19, .038, RED), (top-.067, .133, 'FF8717'), (top, .066, SUN)],
             5, 'desert marigold', x=x, z=z, phase=s)


def palm(g):
    # Cut leaf bases leave ridged scars along the bow of a date palm.
    trunk = []
    inks = []
    for i in range(11):
        for dy, lip, ink in [(0., .008, LEATHER), (.83, .143, 'B56532')]:
            h = 1.206*i+dy
            r = .435 + .39*(1.-h/13.)**3 + lip + .19*(h/13.)**7
            trunk.append((.88*sin(h*.164), h, -.16*h/13., r, r*.93))
            inks.append(ink)
    g.tiers(trunk, 7, inks, CLOTH, 'old frond scars', rough=.081)
    crown = V((.75, 12.83, -.16))
    for i in range(11):
        a = 2.4*i
        d, side = radial(a), radial(a+pi/2)
        rise = (2.72, 3.85, 5.5)[i % 3]+.22*sin(i)
        drop = (4.89, 3.88, 1.89)[i % 3]
        length = (5.58, 5.2, 3.76)[i % 3]+.31*cos(i*2.51)

        def stem(t):
            return crown + d*(length*t) + Y*(rise*t*(2-t)-drop*t*t) + side*(.34*t*t)

        g.tube([stem(j/5.) for j in range(6)], [.24,.19,.16,.125,.09,.035],
               'AC9B39', CLOTH, 3, 'frond midrib')
        for s in SIDES:
            for j in range(5):
                t = .11+j*.161
                width = (.63+.52*sin(t*pi))*(1.-.34*t)
                p = stem(t+.14)+side*(width*s)-Y*(.61+.56*t)
                root = [stem(t), stem(t+.205), stem(t+.115)+Y*.126]
                tip = [p, p+d*.102, p+Y*.05]
                base = ('405422', '4B792C', '7E9A30')[i % 3]
                g.piece([root, tip], lambda k, m, v: blend(base, 'D7BC48', .43*k+.16*(m==2)),
                        CLOTH, 'folded pinnae')
    for i in range(3):
        d = radial(i*tau/3)
        p = crown+d*.97
        g.tiers([(p.x, 10.96, p.z, .12, .13), (p.x, 11.71, p.z, .46, .42),
                 (p.x, 12.34, p.z, .34, .32), (crown.x, 12.9, crown.z, .14, .14)],
                5, [WOOD, 'D95A10', 'FC9421', '7C8226'], detail='fruit stalk')
        for j in range(4):
            q = p+radial(j*pi/2)*.35
            h = 11.5+.21*sin(j*3.97)
            turn(g, [(h-.45, .06, WOOD), (h, .221, COPPER), (h+.55, .121, GOLD)],
                 3, 'hanging dates', x=q.x, z=q.z)


def lantern(g):
    # Square sandstone plinth with four recessed-looking enamel cartouches.
    turn(g, [(0.,2.6,WOOD),(.26,2.6,HIDE),(.55,2.31,LINEN),(.64,2.08,WOOD),
             (.88,2.13,SAND),(3.94,1.87,'F0AC78'),(4.13,2.16,LINEN),(4.4,2.18,WOOD)],
         4, 'sandstone milestone', phase=pi/4)
    turn(g, [(4.23,2.02,COPPER),(4.42,2.36,SUN),(4.68,2.36,GOLD),(4.85,2.,COPPER),
             (5.02,2.02,SUN)], 4, 'lamp sill', METAL, phase=pi/4)
    turn(g, [(4.88,1.66,'FF740F'),(7.44,1.66,'FFF6BD'),(10.3,1.66,'FFAB26')],
         4, 'honey glass', LIGHT, phase=pi/4)
    for i in range(4):
        d, u = radial(i*pi/2), radial((i+1)*pi/2)

        def face(x, y, z):
            return d*z+u*x+Y*y

        panel = [face(x, h, 1.535) for x, h in
                 [(-.67,1.05),(-.67,2.99),(-.44,3.39),(0.,3.84),(.44,3.39),(.67,2.99),(.67,1.05)]]
        g.piece([panel, [v-d*.25 for v in panel]], LAPIS, CLOTH, 'enamel niche')
        compass(g, face(0,2.64,1.54), d, .56, .087, GOLD, 1.57)
        g.tube([face(-.47,1.57,1.58),face(0.,1.31,1.58),face(.47,1.57,1.58)],
               .086, SUN, METAL, 4, 'route chevron')
        g.tube([face(1.2,h,1.2) for h in (4.87,5.24,9.87,10.26)], [.24,.163,.163,.24],
               COPPER, METAL, 5, 'corner stile')
        # Interlaced diagonal rails cast a legible silhouette against the glass.
        for s in SIDES:
            for j in range(3):
                h = 4.96+j*1.76
                g.tube([face(0,h,1.23),face(s*.94,h+.88,1.25),face(0,h+1.76,1.23)],
                       .103, LEATHER, METAL, 4, 'pierced brass grille')
            g.tube([face(s*1.2,5.94,1.22),face(s*.48,6.74,1.23),
                    face(s*1.2,7.6,1.22),face(s*.48,8.5,1.23),face(s*1.2,9.38,1.22)],
                   .074, COPPER, METAL, 4, 'outer diamonds')
    turn(g, [(10.15,2.,COPPER),(10.34,2.36,GOLD),(10.52,2.39,SUN),(10.66,2.31,WOOD),
             (11.33,1.13,COPPER),(11.92,.38,GOLD)], 4, 'pyramidal shade', METAL, phase=pi/4)
    turn(g, [(11.7,.29,WOOD),(12.09,.38,GOLD),(12.34,.26,SUN),(13.,.042,GOLD)],
         7, 'spindle', METAL)


def balloon(g):
    # Twelve inflated gores. The lantern inside warms the throat more than the crown.
    profile = [(7.19,3.31,'FF9B19'),(8.27,3.9,'FFB51B'),(10.,5.04,'FFCA32'),
               (12.2,6.78,'FFD443'),(15.,8.78,'FFAD22'),(18.,10.52,'FF982A'),
               (21.,11.69,'FB8335'),(24.,12.13,'EE643A'),(26.5,12.12,'F55B3A'),
               (29.,11.69,'EB5754'),(31.5,10.75,'DA4753'),(33.5,9.52,'CE4052'),
               (35.,8.11,'CB4B5E'),(36.4,6.39,'BC3F52'),(37.42,4.34,'A52D40'),
               (38.08,1.94,'7D2939')]
    sector = tau/12

    def surface(a, h, extra=0.):
        for (h0, r0, _), (h1, r1, _) in zip(profile, profile[1:]):
            if h0 <= h <= h1:
                r = r0+(h-h0)*(r1-r0)/(h1-h0)
                return Y*h+radial(a)*(r*(1.+.032*sin(6*a)**2)+extra)
        raise ValueError(h)

    def silk(j, i, p):
        tint = profile[j][2]
        light = .39 + .68*abs(sin(pi*i/8))
        return tone(blend(tint, 'FFC545', .29*((i//8) % 2)), light)

    g.piece([[surface(j*tau/96, h) for j in range(96)] for h, _, _ in profile],
            silk, LIGHT, 'luminous silk', smooth=True)
    for i in range(12):
        a = sector*i
        g.tube([surface(a,h,.056) for h, _, _ in profile], .146, PLUM, CLOTH, 5, 'sewn seam')
        mid = a+sector/2.
        for s in SIDES:
            # The diagonal lines wrap the curved envelope. Each stitch follows a gore.
            line = [(0.,13.13),(.12,15.21),(.18,17.86),(.1,20.52),(0.,22.52),
                    (.12,24.42),(.18,26.65),(.09,29.),(0.,31.04),(.18,32.46),(.25,33.5)]
            g.tube([surface(mid+s*t,h,.104) for t,h in line], .118, COPPER, METAL, 5,
                   'winding arabesque')
            # A deep blue ogee rises out of the brass collar.
            border = [(7.45,.247),(8.27,.246),(10.,.19),(11.3,.115),(12.25,.027)]
            edges = [(surface(mid+s*.001,h,.093),surface(mid+s*u,h,.093)) for h,u in border]
            strip(g, edges, radial(mid)*-.12, LAPIS if i%2 else DEEP, 'silk saddle')
            g.tube([surface(mid+s*u,h,.153) for h,u in border], .113, SUN, METAL, 5, 'gold hem')
        for h, r, slope in [(17.82,.82,.48),(26.6,1.09,-.115)]:
            compass(g, surface(mid,h,.15), radial(mid), r, .094, SUN, 1.46, slope)
        g.disk(surface(mid,22.47,.12), radial(mid), .32, .49, .19, GOLD, METAL, 'silk clasp', 6)
    turn(g, [(37.87,2.73,WOOD),(38.11,2.44,GOLD),(38.21,1.88,DEEP),
             (38.42,.92,DEEP),(38.56,.51,SUN),(39.,.09,GOLD)], 24, 'valve cap', METAL)
    turn(g, [(6.79,3.3,WOOD),(7.03,3.72,GOLD),(7.21,3.74,SUN),(7.37,3.68,COPPER),
             (7.79,3.87,DEEP),(8.01,4.,GOLD),(8.18,4.13,SUN)], 36, 'throat binding', METAL)
    turn(g, [(4.62,.52,'FF4A02'),(5.14,.98,'FFF984'),(6.77,1.26,'FFE17D')],
         14, 'burner flame', LIGHT)
    turn(g, [(4.12,.45,PLUM),(4.46,1.11,COPPER),(4.77,1.15,SUN),(4.84,.98,GOLD)],
         12, 'copper burner', METAL)
    # An open, willow-woven gondola. A rolled rim turns back into a dark interior.
    turn(g, [(0.,1.75,LEATHER),(.26,1.99,WOOD),(.52,2.03,HIDE),(1.73,2.23,SAND),
             (2.17,2.24,HIDE),(2.31,2.38,WOOD),(2.44,2.32,SAND),(2.41,2.09,LEATHER),
             (.32,1.74,PLUM)], 24, 'willow gondola')
    for h, r, c in [(.25,2.04,GOLD),(.65,2.11,COPPER),(1.19,2.21,GOLD),
                    (1.69,2.28,LEATHER),(2.17,2.34,GOLD)]:
        turn(g, [(h-.056,r,WOOD),(h+.054,r+.035,c)], 24, 'willow binding', METAL)
    for j in range(24):
        a = tau*j/24
        g.tube([radial(a)*r+Y*h for h,r in [(.21,1.95),(1.1,2.18),(2.26,2.25)]],
               .071, SAND, CLOTH, 4, 'willow splint')
    for j in range(8):
        a = tau*j/8+pi/8
        d = radial(a)
        g.tube([d*2.21+Y*2.29,d*2.52+Y*4.57,d*3.41+Y*7.12], .094, LEATHER, CLOTH, 6, 'rigging')
        g.tube([d*2.31+Y*2.29,radial(a+pi/4)*3.38+Y*7.15], .049, GOLD, METAL, 5, 'cross stay')
        if j%2 == 0:
            g.tube([d*.78+Y*4.4,d*2.54+Y*4.56], .127, COPPER, METAL, 5, 'burner yoke')
        p = d*2.39
        turn(g, [(.92,.15,HIDE),(1.06,.31,SAND),(1.58,.33,LINEN),
                 (1.91,.093,HIDE),(2.11,.188,LINEN)], 7, 'ballast pouch', x=p.x, z=p.z)
        g.tube([p+Y*1.83,d*2.19+Y*2.45], .094, WOOD, CLOTH, 4, 'pouch tie')
        # Festival swags sag between the rigging knots.
        line = []
        for k in range(6):
            t = k/5.
            p = radial(a+t*pi/4)*2.422 + Y*(2.37-.61*sin(t*pi))
            line.append((p, p-Y*(.27+.22*sin(t*pi))))
        strip(g, line, d*-.067, SEA if j%2 else LAPIS, 'draped sash')
        g.tube([p for _, p in line], .051, GOLD, METAL, 4, 'fringe')


def camel(g):
    # Transverse sections follow the rump, single hump, brisket and arched neck.
    # The tilted sections keep the inner throat tucked in as the spine rises.
    def anatomy(rows, part, coat, pale, count=20):
        rings = []
        for z, y, width, height, angle in rows:
            a = radians(angle)
            up = Y*cos(a)-Z*sin(a)
            ring = []
            for i in range(count):
                t = i*tau/count
                flank = width*cos(t)
                if part == 'dromedary' and -1.36 < z < .61:
                    flank *= 1.-.34*max(0.,sin(t))**2
                ring.append(V((flank,y,z))+up*(height*sin(t)))
            rings.append(ring)

        def paint(j, i, p):
            v = sin(i*tau/count)
            return blend(coat, pale, max(0.,-v*.85)+.09*cos(j*.35)**2)

        g.piece(rings, paint, CLOTH, part, smooth=True)

    anatomy([(-1.77,2.65,.13,.17,0),(-1.61,2.68,.48,.54,0),(-1.39,2.67,.63,.73,0),
             (-1.16,2.68,.709,.81,0),(-.94,2.738,.743,.93,0),(-.67,2.89,.759,1.15,0),
             (-.442,2.968,.78,1.26,0),(-.23,2.98,.799,1.27,0),(-.038,2.91,.795,1.19,0),
             (.23,2.81,.773,1.066,0),(.51,2.67,.731,.89,0),(.79,2.623,.66,.832,0),
             (1.06,2.621,.596,.75,2),(1.29,2.671,.47,.57,13),(1.496,2.817,.403,.434,35),
             (1.653,3.063,.348,.379,54),(1.757,3.338,.321,.346,71),
             (1.79,3.572,.31,.338,81),(1.82,3.806,.28,.316,82),
             (1.864,4.038,.26,.288,74),(1.92,4.23,.26,.282,67),(2.03,4.44,.245,.249,52)],
            'dromedary', 'C6793F', 'FFCF8C')
    anatomy([(1.72,4.48,.084,.099,0),(1.8,4.474,.239,.248,0),(1.973,4.451,.305,.345,0),
             (2.111,4.423,.308,.356,0),(2.264,4.39,.269,.295,0),(2.376,4.375,.235,.25,0),
             (2.512,4.358,.217,.206,0),(2.683,4.32,.232,.197,0),(2.793,4.294,.253,.198,0),
             (2.92,4.291,.225,.178,0),(2.985,4.287,.129,.109,0)],
            'arched muzzle', 'D68C50', 'FFDC99', 16)
    anatomy([(2.19,4.196,.166,.113,0),(2.412,4.135,.209,.121,0),(2.633,4.111,.203,.097,0),
             (2.813,4.068,.211,.113,0),(2.931,4.079,.125,.072,0)],
            'lower lip', HIDE, LINEN, 12)
    for s in SIDES:
        # A long metacarpal, flexed carpus and dropped fetlock distinguish
        # the foreleg from the rear leg's forward stifle and backward hock.
        for fore in (False, True):
            z = 1.018 if fore else -1.264
            stride = s*(.295 if fore else .24)
            foot = z+stride
            leg = [(0.119,foot,.114,.119),(.248,foot-.041,.132,.139),
                   (.343,foot-.069,.152,.145),(.48,foot-.04,.099,.106)]
            if fore:
                knee = z+.075+stride*.67
                leg += [(.88,knee-.077,.086,.103),(1.136,knee-.023,.116,.129),
                        (1.245,knee,.146,.164),(1.373,knee,.13,.144),
                        (1.65,z+.021,.164,.208),(1.85,z-.062,.201,.26),
                        (2.07,z-.061,.243,.304),(2.42,z-.042,.291,.367),
                        (2.77,z-.059,.242,.341),(3.053,z-.12,.11,.213)]
            else:
                hock = z-.254+stride*.68
                leg += [(.814,hock+.064,.098,.117),(1.044,hock,.135,.166),
                        (1.136,hock,.154,.162),(1.252,hock+.068,.143,.175),
                        (1.515,z+.055,.174,.236),(1.796,z+.23,.225,.308),
                        (1.94,z+.243,.267,.361),(2.252,z+.12,.308,.473),
                        (2.586,z+.018,.342,.496),(2.86,z+.091,.314,.395),
                        (3.208,z+.148,.156,.174)]
            g.tiers([(s*(.394-.069*max(0.,h-2.)),h,p,w,d) for h,p,w,d in leg], 12,
                    [blend('7D3A28','DE9054',min(1.,h/.81)) for h, *_ in leg],
                    detail='foreleg' if fore else 'haunch and hock', smooth=True)
            for toe in SIDES:
                x = s*.394+toe*.075
                g.tiers([(x,0,foot+.066,.103,.211),(x,.052,foot+.085,.108,.232),
                         (x,.129,foot+.079,.102,.224),(x,.206,foot-.024,.082,.128)],
                        9, [PLUM,LEATHER,WOOD,HIDE], detail='split padded toe', smooth=True)
        g.tiers([(s*.165,4.58,1.925,.101,.128),(s*.219,4.763,1.884,.111,.124),
                 (s*.293,4.919,1.795,.079,.085),(s*.314,5.,1.773,.022,.034)],
                9, [HIDE,SAND,HIDE,WOOD], detail='alert ear', smooth=True)
        g.tube([(s*.22,4.737,1.996),(s*.277,4.85,1.937),(s*.307,4.947,1.826)],
               [.028,.044,.01], WINE, CLOTH, 6, 'ear lining')
        d = V((s,.09,.198)).normalized()
        eye = V((s*.282,4.525,2.205))
        g.disk(eye, d, .123, .079, .048, LEATHER, CLOTH, 'eye socket', 10)
        g.disk(eye+d*.032, d, .086, .064, .034, INK, CLOTH, 'eye', 10)
        g.disk(eye+d*.065+Y*.023+Z*.026, d, .017, .018, .012, LINEN, CLOTH, 'catchlight', 7)
        g.tube([(s*.291,4.593,2.053),(s*.311,4.638,2.151),(s*.275,4.625,2.272),
                (s*.238,4.58,2.321)], [.012,.037,.026,.011], WOOD, CLOTH, 6, 'brow')
        g.disk((s*.192,4.333,2.922), (s,.12,.77), .067, .034, .025, PLUM, CLOTH, 'nostril', 8)
        g.tube([(s*.178,4.178,2.49),(s*.207,4.139,2.7),(s*.208,4.126,2.815),
                (s*.163,4.135,2.919),(s*.047,4.157,2.974)], [.011,.015,.016,.014,.008],
               LEATHER, CLOTH, 6, 'mouth')
        # Cheek pieces meet the brass rosette beside the bit.
        g.tube([(s*.178,4.782,2.),(s*.296,4.623,1.991),(s*.314,4.348,2.117),
                (s*.278,4.251,2.328),(s*.24,4.228,2.577)],
               .038, LAPIS, CLOTH, 6, 'cheek strap')
        g.disk((s*.249,4.247,2.579), X*s, .085, .085, .044, GOLD, METAL, 'bit rosette', 9)
        line = bez((s*.274,4.231,2.57),(s*.594,2.876,2.178),
                   (s*.757,2.631,1.046),(s*.492,3.655,.55), n=16)
        g.tube(line, .022, RED, CLOTH, 6, 'slack rein')
    g.tube([(.248*cos(a),4.307+.266*sin(a),2.574+.054*sin(a))
            for a in [tau*j/16 for j in range(17)]], .043, RED, CLOTH, 6, 'noseband')
    # Wind-swept hair along the back of the neck, and a darker tuft on the tail.
    g.tube([(0,3.25,1.197),(0,3.493,1.357),(0,3.897,1.485),(0,4.264,1.584),
            (0,4.572,1.749)], [.144,.115,.078,.105,.078], WOOD, CLOTH, 8, 'nape')
    g.tube([(0,2.87,-1.59),(.063,2.68,-1.796),(.137,2.304,-1.936),
            (.21,1.949,-2.01),(.332,1.686,-2.186),(.44,1.443,-2.333)],
           [.134,.108,.079,.047,.11,.02], WOOD, CLOTH, 8, 'tail')
    saddle(g)


def saddle(g):
    # A brocade over the hump. Each row is cut to the animal's dorsal profile.
    back = [(-1.29,3.55),(-1.06,3.712),(-.69,4.143),(-.45,4.33),
            (-.185,4.322),(.043,4.139),(.312,3.94),(.639,3.62)]
    for s in SIDES:
        sections = []
        for z,h in back:
            sections.append([V((s*x,y,z)) for x,y in [(0,h),(.319,h-.096),(.621,h-.401),
                                                        (.819,3.16),(.868,2.41),(.907,2.19)]])
        for j, c in enumerate([SEA, DEEP, SEA, LAPIS, RED]):
            strip(g, [(r[j],r[j+1]) for r in sections], Y*-.045, c, 'hump cloth')
        for j in (1,4,5):
            g.tube([r[j] for r in sections], .027, SUN, METAL, 5, 'brocade')
        for j in range(8):
            z = -1.22+j*.253
            g.tube([(s*.91,2.21,z),(s*.931,2.113,z),(s*.954,1.986,z-.022)],
                   [.029,.034,.066], GOLD if j%2 else RED, CLOTH, 6, 'tassel')
        # Full saddle bags, belts and rolled bed mats are visible from overhead.
        x = s*.984
        g.tiers([(x,2.39,-.293,.23,.413),(x,2.475,-.293,.323,.551),
                 (x,2.83,-.293,.348,.601),(x,3.068,-.293,.332,.542),
                 (x,3.207,-.293,.217,.429)], 12, [WOOD,HIDE,SAND,HIDE,WOOD],
                detail='pannier', smooth=True)
        g.tube([(x,3.263,-.965),(x,3.277,-.751),(x,3.26,.331),(x,3.26,.375)],
               [.194,.207,.207,.171], RED, CLOTH, 12, 'rolled rug')
        for z in (-.633,.044):
            g.tube([(s*.22,4.148,z),(s*.651,3.717,z),(x,3.5,z),
                    (s*1.201,3.316,z),(s*1.346,2.892,z),(s*1.291,2.502,z),
                    (x,2.355,z)], .049, LEATHER, CLOTH, 6, 'pack strap')
            g.disk((s*1.346,2.905,z), X*s, .073,.087,.038, GOLD, METAL, 'buckle', 6)
        compass(g, V((s*1.346,2.818,-.29)), X*s, .21, .025)
        g.tube([(s*.648,3.269,.591),(s*.419,3.763,.524),(s*.132,3.907,.481),
                (0.,3.931,.48)], [.06,.075,.071,.067], LEATHER, CLOTH, 6, 'saddle bow')


def tent(g):
    # The twin masts lift two high points. Lose tension between the poles,
    # including the small scallops where the awning is laced to its front spar.
    def roof(u,v):
        peak = max(0., 1.-2.*abs(abs(u)-.5))**3
        eave = 4.78+.84*cos(2*pi*u)**4+.36*abs(v)**4
        height = eave+(1.-abs(v)**.63)*(3.36+2.38*peak-1.47*u*u)
        return V((10.35*u,height-.093*sin(8*pi*u)**2,8.14*v))

    cuts = [i/16 for i in range(-16,17)]
    rows = [j/8 for j in range(-8,9)]
    for i,(u,w) in enumerate(zip(cuts,cuts[1:])):
        c = (LAPIS, DEEP, SEA, SEA, JADE, SEA, SEA, DEEP)[i%8]
        strip(g, [(roof(u,v),roof(w,v)) for v in rows], -Y*.074, c, 'tensioned sail')
    for i in range(-4,5):
        g.tube([roof(i/4,v) for v in rows], .087, GOLD, METAL, 5, 'roof welting')
    for s in SIDES:
        for j in range(8):
            edge = []
            for k in range(5):
                t = k/4
                p = roof(-1.+(j+t)/4,s)
                edge.append((p,p-Y*(.39+.67*sin(t*pi)**.61)+Z*s*.15))
            strip(g, edge, -Z*s*.081, DEEP if j%2 else SEA, 'scalloped valance')
            g.tube([q for _,q in edge], .079, SUN, METAL, 5, 'valance braid')
            compass(g, edge[2][0]-Y*.42+Z*s*.146, Z*s, .32, .046)
            g.tube([edge[2][1],edge[2][1]-Y*.14,edge[2][1]-Y*.51],
                   [.092,.069,.158], RED, CLOTH, 5, 'fringe')
        for u in (-1.,0.,1.):
            p = roof(u,s)
            turn(g, [(0.,.195,WOOD),(p.y-.46,.128,WOOD),(p.y,.18,GOLD),
                     (p.y+.26,.105,SUN)], 7, 'eave pole', x=p.x, z=p.z)
            if u:
                q = V((12.8*u,0.,10.8*s))
                g.tube([p,(p+q)*.5-Y*.38,q+Y*.18], .055, SAND, CLOTH, 5, 'guy rope')
                turn(g, [(0.,.118,LEATHER),(.39,.141,WOOD),(.51,.171,SAND)],
                     5, 'peg', x=q.x, z=q.z)
        # Back and side curtains leave a clear, brightly lit shop façade at +Z.
        for j in range(10):
            t = j/10.
            pair = []
            for v in (-.995+1.97*t,-.995+1.97*(t+.1)):
                p = roof(s,v)
                pair.append((p,V((s*(9.69+.22*cos(v*17)),.11,v*6.56-.84))))
            strip(g, pair, -X*s*.11, (DEEP,SEA,LAPIS,SEA,DEEP)[j%5], 'wind curtain')
        x = 5.175*s
        y = roof(.5,0).y
        turn(g, [(0.,.263,WOOD),(y,.168,WOOD),(y+.16,.433,GOLD),(y+.33,.24,COPPER),
                 (y+.54,.301,SUN),(y+.96,.047,GOLD)], 8, 'mast finial', METAL, x)
        flag = []
        for j in range(7):
            t = j/6
            p = V((x+2.64*t,y+.64-.44*t,.32*sin(6*t)))
            flag.append((p,p-Y*(.67-.58*t)))
        strip(g, flag, Z*.057, RED, 'pennant')
        # Pair of pendants inside the awning. Light is emissive, never a live lamp.
        az = 6.105
        g.tube([(x,4.23,az),roof(.5*s,.75)], .058, COPPER, METAL, 5, 'pendant chain')
        turn(g, [(2.56,.167,COPPER),(2.96,.62,GOLD),(3.84,.62,GOLD),
                 (4.19,.27,SUN),(4.32,.088,GOLD)], 6, 'lantern housing', METAL, x, az)
        turn(g, [(3.01,.653,'FFB513'),(3.73,.653,LINEN)], 6, 'pendant flame', LIGHT, x, az)
        for j in range(6):
            d = radial(j*pi/3+pi/6)
            q = V((x,0.,az))+d*.639
            g.tube([q+Y*2.95,q+Y*3.8], .064, LEATHER, METAL, 4, 'pendant ribs')
    for j in range(16):
        pair = []
        for t in (j/8-1.,(j+1)/8-1.):
            pair.append((roof(t,-1), V((9.86*t,.096,-7.31+.28*cos(t*pi*8)))))
        strip(g, pair, Z*.14, (PLUM,WINE,RED,WINE)[j%4], 'woven backdrop')
    stall(g)


def stall(g):
    # Raised carpet, broad stepped display, trays of ochre and saffron.
    def plank(x,z,h,w,d,thickness,ink):
        g.piece([[V((x+i*w/2,y,z+j*d/2)) for i,j in [(-1,-1),(-1,1),(1,1),(1,-1)]]
                 for y in (h,h+thickness)], ink, CLOTH, 'stall carpentry')

    plank(0,4.89,0.,18.8,10.31,.125,WINE)
    for z in (8.42,9.35,9.82):
        plank(0,z,.109,18.86,.161,.056,GOLD)
    for x in (-8.84,-8.44,8.44,8.84):
        plank(x,4.54,.106,.17,9.51,.046,SUN)
    plank(0,2.62,.12,15.5,2.21,1.71,LEATHER)
    plank(0,2.62,1.74,15.94,2.42,.15,WOOD)
    plank(0,5.06,.12,14.81,2.28,.981,LAPIS)
    plank(0,5.06,1.1,15.06,2.41,.14,HIDE)
    for j in range(9):
        x = (j-4)*1.645
        h = 1.8+.44*cos(3.56*j)
        ink = (SEA,RED,LAPIS,COPPER)[j%4]
        turn(g, [(1.89,.33,WOOD),(2.07,.433,ink),(1.89+h*.41,.678,ink),
                 (1.89+h*.57,.658,GOLD),(1.89+h*.63,.605,SUN),(1.89+h*.82,.324,ink),
                 (1.89+h*.96,.287,ink),(1.89+h,.39,GOLD),(1.89+h+.075,.373,SUN),
                 (1.89+h+.075,.28,WOOD),(1.89+h*.87,.24,INK)],
             10, 'glazed amphora', x=x, z=2.74)
        turn(g, [(1.24,.46,WOOD),(1.49,.688,HIDE),(1.62,.69,SAND),
                 (1.659,.64,LINEN)], 9, 'spice bowl', x=x, z=5.3)
        spice = (GOLD,RED,'863E2C','A6A837','FC7720')[j%5]
        turn(g, [(1.65,.608,spice),(1.79,.455,spice),(2.13+.11*sin(j),.092,spice)],
             8, 'ground spices', x=x, z=5.3)
        compass(g, V((x,.59,6.216)), Z, .36, .066, SUN if j%2 else RED)


def main():
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    base = material('Star Sand · pigment', .79)
    gold = material('Star Sand · chased gold', .34, .48)
    glass = material('Star Sand · flame', .36, .03, (1.,.392,.043))
    silk = material('Star Sand · firelit silk', .69, .012, (.147,.027,.004))
    limits = [(balloon,19000,39.,12.8,12.8), (palm,1900,17.,7.5,7.5),
              (grass,220,1.2,1.1,1.1), (lantern,1900,13.,1.9,1.9),
              (camel,19000,5.,1.5,3.1), (tent,19000,12.4,13.,11.)]
    audit = {}
    for build, budget, height, half_x, half_z in limits:
        g = Carving(build.__name__)
        build(g)
        triangles = sum(len(face)-2 for face in g.faces)
        print(g.name, triangles, 'triangles', flush=True)
        assert triangles <= budget, (g.name,triangles,budget)
        mats = [base,gold,silk if build is balloon else glass]
        obj = g.finish(mats[:1+max(m for m,_ in g.materials)])
        bpy.ops.object.select_all(action='DESELECT')
        bpy.context.view_layer.objects.active = obj
        obj.select_set(True)
        path = ART/(g.name+'.glb')
        status = bpy.ops.export_scene.gltf(filepath=str(path), export_format='GLB',
                                           use_selection=True, export_yup=True,
                                           export_cameras=False, export_lights=False)
        assert 'FINISHED' in status
        result = inspect(path, g.parts)
        audit[g.name] = result
        x,y,z = result['bounds']
        assert result['primitives'] <= 3 and result['triangles'] == triangles
        assert max(map(abs,x)) <= half_x and max(map(abs,z)) <= half_z, (g.name,x,z)
        assert y[0] == 0. and abs(y[1]-height) <= .58, (g.name,y)
    # Separate the originals only in the editable source scene, after export.
    for name,x in [('balloon',-37),('palm',-13),('grass',-6),('lantern',-2),
                   ('camel',3),('tent',20)]:
        bpy.data.objects[name].location.x = x
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'dunes_caravan.blend'), compress=True)
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2), encoding='utf8')
    print('PASS Star Sand caravan',len(audit),'meshes', flush=True)


if __name__ == '__main__':
    main()
