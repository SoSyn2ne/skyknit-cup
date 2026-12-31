"""The breathing reef and the fossil pass in the Pearl Sea.

Sculpt in game metres with Y up and the arriving flight on +Z.
Run with python -B tools/world_tour_blender.py coral_reef.
"""
import json
from math import cos, sin, tau, hypot
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
from fjord_ravens import ROOT, X, Y, Z, Carving, blend, tone, material
from tour_paint import painted_glb

ART = ROOT / 'godot/art/coral'
QA = ROOT / 'artifacts/expedition/art/reef'


def branch(g, path, root, tip, pink=False):
    # The centreline ends at the shoulder of a rounded, pale growing tip.
    points = list(map(V, path))
    axis = (points[-1] - points[-2]).normalized()
    n = len(points)
    widths = [tip + (root-tip)*(1-i/(n-1))**1.25 for i in range(n)]
    points.extend((points[-1]+axis*tip*.66, points[-1]+axis*tip*.95))
    widths.extend((tip*.77, tip*.32))
    base, mid, end = ('a22d62', 'ff6693', 'ffc5bd') if pink else ('8a1833', 'ff403b', 'ff9972')

    def paint(j, i, p):
        light = min(1., .14+p.y/(5.5 if pink else 17.)+.07*sin(.73*p.x))
        coral = blend(base, mid, max(0., light))
        coral = blend(coral, end, (.12, .36, .83)[j-n+1] if j >= n-1 else 0.)
        return tone(coral, .98+.22*cos(1.6+i*tau/6)+.085*sin(2*j+i*.4))
    g.tube(points, widths, paint, 0, 6 if pink else 7, 'Rose coral' if pink else 'Staghorn')


def antler():
    g = Carving('Flame tree')
    g.tiers([(0,-.86,0,2.63,2.31),(-.13,.17,.12,2.33,1.83),(-.42,1.38,0,1.57,1.38)],
            10, ['652546','92203b','c52f41'], rough=.21, detail='Encrusting foot')
    # Rising trunk, west crown, low east shelf and the back fork each follow
    # their own path. Keep pieces of sky between the levels of the crown.
    branch(g, [(0,-.44,0),(-.31,2.6,.14),(.28,4.7,.37),(-.46,7.1,0),
               (-.27,9.9,-.32),(.89,11.5,-.11),(1.07,14.15,.1),(.3,16.24,.4),
               (.76,18.31,.79),(.6,19.59,.68)], 1.84,.37)
    branch(g, [(-.34,7,0),(-2,8.17,.12),(-3.21,10.34,.82),(-5.26,11.48,.73),
               (-6.56,13.29,1.28),(-6.7,14.96,1.43),(-7.36,16.13,1.07)], 1.15,.39)
    branch(g, [(-3.26,10.3,.77),(-3.13,12.7,1.09),(-2.32,14.23,.87),(-2.47,16.11,1.28),
               (-1.74,17.82,1.65)], .82,.41)
    branch(g, [(-3.11,12.6,1.04),(-4.24,13.78,1.87),(-4.54,15.24,2)], .57,.33)
    branch(g, [(-2.45,16.04,1.28),(-3.51,16.95,.61),(-3.88,18.45,.45)], .46,.32)
    branch(g, [(-6.58,13.31,1.3),(-8.1,13.68,1.08),(-9.17,14.52,.56),(-9.23,15.3,.45)], .55,.34)
    branch(g, [(-6.68,14.95,1.4),(-5.82,15.96,1.81),(-5.67,17.3,2)], .48,.29)
    branch(g, [(.95,14,.12),(2.72,15.42,-.77),(3.14,17.51,-.98),(4.11,18.63,-.63)], .75,.39)
    branch(g, [(3.14,17.48,-.96),(2.45,18.6,-1.57),(2.41,19.49,-1.52)], .46,.3)
    branch(g, [(.86,11.52,-.09),(2.61,12.87,.7),(4.49,13.3,.32),(6.07,14.7,.12),
               (6.5,16.4,-.84),(7.41,17.56,-1)], .92,.43)
    branch(g, [(4.47,13.26,.24),(5.16,15.24,.92),(4.81,16.48,1.49)], .58,.31)
    branch(g, [(6.05,14.63,.11),(7.77,14.71,.4),(9.23,15.66,.39),(9.67,16.94,.62)], .62,.36)
    branch(g, [(7.71,14.74,.38),(8.43,14.01,1.17),(9.24,14.26,1.74)], .46,.28)
    branch(g, [(.12,4.65,.31),(1.91,6.14,1.01),(4.08,6.78,.73),(5.81,8.31,1.34),
               (6.59,10.15,1.29),(8.52,11.04,.85),(9.46,12.06,.49)], 1.35,.41)
    branch(g, [(1.97,6.14,.99),(2.9,8.53,.86),(3.07,10.03,1.71),(4.32,11.36,2.21)], .86,.42)
    branch(g, [(3.1,10,1.67),(2.43,10.98,2.34),(2.51,11.95,2.42)], .48,.28)
    branch(g, [(6.57,10.16,1.28),(6.04,11.18,1.72),(6.28,12.62,1.88)], .49,.33)
    branch(g, [(5.78,8.29,1.31),(7.68,8.21,2.01),(8.95,8.82,2.31),(9.76,9.81,2.03)], .63,.39)
    branch(g, [(8.84,8.8,2.26),(9.52,8.41,2.85),(10.44,8.58,2.97)], .45,.29)
    branch(g, [(-.25,2.74,.18),(-2.33,4.38,-.7),(-4.76,4.91,-1.06),
               (-6.56,6.89,-1.52),(-6.73,8.59,-1.71),(-7.96,10.05,-1.37),(-8.08,11.42,-1.4)], 1.16,.4)
    branch(g, [(-6.57,6.93,-1.54),(-8.4,7.39,-1.59),(-9.54,8.19,-.72),(-9.91,9.22,-.7)], .69,.35)
    branch(g, [(-8.42,7.4,-1.62),(-9.19,6.7,-2.05),(-10.45,6.91,-2.37)], .46,.3)
    branch(g, [(-4.74,4.9,-1.07),(-4.2,6.73,-1.46),(-4.72,8.71,-1.22)], .68,.4)
    branch(g, [(-4.23,6.79,-1.46),(-3.17,7.63,-2.4),(-2.96,8.92,-2.77)], .46,.33)
    branch(g, [(-.35,7.06,-.14),(.46,8.34,-1.97),(.14,10.79,-3.03),(-1.03,12.02,-3.4),
               (-.79,13.8,-3.28)], .83,.42)
    branch(g, [(.19,10.74,-3),(1.77,11.67,-3.58),(2.02,13.26,-3.76)], .53,.36)
    branch(g, [(.13,4.76,.41),(-.46,6.8,1.94),(-1.73,7.78,3.01),(-2.09,9.18,3.22)], .73,.36)
    branch(g, [(-.44,6.84,1.95),(.43,8.15,2.66),(.56,9.49,2.74)], .48,.33)
    return g


def fan(g, centre, radius, lean, lift, colours):
    # A folded sheet thickening into a rolled nacre edge. Each section goes
    # out along the inside of a fold and returns beneath the crest.
    sections = []
    segment_count = 16
    for i in range(segment_count+1):
        a = (i/segment_count-.5)*2.47
        fold = cos(i*tau/4)
        length = radius*(1+.055*fold+.06*sin(4.4*a))
        ray = X*sin(a+lean) + (Y*lift-Z*(1-lift*lift)**.5)*cos(a+lean)
        normal = Z*lift + Y*(1-lift*lift)**.5
        sections.append([V(centre)+r*length*ray+normal*radius*(h+.062*r*fold)
                         for r,h in ((.03,0),(.63,.09),(.922,.225),(1,.264),
                                     (.99,.216),(.64,.048),(.03,-.04))])
    def paint(j, i, p):
        return tone(colours[(0,1,1,2,2,0,0)[i]], 1+.48*cos(j*tau/4)+.12*sin(j*.8))
    g.piece(sections, paint, detail='Folding fan')


def garden():
    g = Carving('Ribbon anemones and fan coral')
    lilac = ('582272','c476de','ffd1eb')
    gold = ('c05532','ffac44','fff5a4')
    fan(g, (-1.44,-.28,-1.33), 5.62,-.22,.95, ('952958','ff779d','ffdac1'))
    fan(g, (1.33,-.29,-.06), 4.33,.12,.94, gold)
    fan(g, (-3.02,-.15,.52), 4.16,-.29,.79, gold)
    fan(g, (-1.57,-.26,1.65), 3.71,-.31,.8, lilac)
    fan(g, (1.19,-.31,2.79), 3.17,.16,.74, ('632859','d253c1','ffb5da'))
    for x,z,size,n in ((4.01,2.49,3.48,9),(-4.36,2.13,2.51,7)):
        for k in range(n):
            a = k*2.4
            sweep = (.18+.68*k/(n-1))
            length = size*(.85+.12*sin(k*2.9))
            centre = V((x,-.31,z))
            tilt = V((cos(a),0,sin(a)*.59))
            tip = centre+length*(Y*(1-sweep*sweep)**.5+tilt*sweep)
            path = [centre+tilt*.29, centre+length*(Y*.31+tilt*sweep*.23),
                    centre+length*(Y*(.56-.21*sweep)+tilt*sweep*.64), tip]
            end = (tip-path[1]).normalized()
            path.extend((tip+end*.19,tip+end*.34))
            g.tube(path,[.29,.32,.28,.235,.28,.154],
                   lambda j,i,p: ['174656','00827f','1ac3af','30dec4','8bffec','e2ffc9'][j],
                   0,5,'Anemone')
    branch(g, [(3.39,-.38,-.76),(4.48,1.34,-.59),(4.69,2.61,-.49),(5.78,3.73,-.46),
               (5.95,5.26,-.08)], .57,.24, True)
    branch(g, [(4.5,1.42,-.59),(5.91,2.12,-.05),(6.78,3.41,0)], .38,.23, True)
    branch(g, [(4.72,2.59,-.52),(4.21,3.83,-.61),(4.72,4.84,-.53)], .35,.21, True)
    branch(g, [(5.74,3.69,-.47),(6.73,4.09,-.58),(7.08,4.64,-.66)], .29,.19, True)
    branch(g, [(4.22,3.82,-.56),(3.54,4.27,-.42),(3.23,5.21,-.28)], .29,.18, True)
    branch(g, [(5.82,2.09,-.05),(6.66,1.91,.12),(7.22,2.33,0)], .27,.18, True)
    g.tiers([(-.15,-.81,.61,5.81,2.99),(-.28,.17,.73,5.12,2.5),(-.61,.58,.64,3.1,1.49)],
            9, ['233a63','66448a','b4486d'], detail='Spawning bed', rough=.22)
    return g


def column(g, x, z, height, w, d, lean_x=0., lean_z=0., crown=.49, *,
           bottom=-8., n=7, flat=False, small=False, sunny=False):
    """An eroded column of pillow basalt, with a wider wave-cut plinth.

    The given x,z is the crown, lean measures crown displacement from foot.
    Joints follow the same fault lines from one course of strata to the next.
    """
    phase = x*.73+z*.67-height*.061
    span = height-bottom
    lip = 'e6c79e' if sunny else '958f9c'
    high = 'f2d89d' if sunny else 'aaa6b3'
    rock = '596491' if sin(phase) > 0 else '415885'
    layers = [(0,1.03,'194363'), (.23,.98,'67c2be'), (.32,.86,'294f78')]
    if span > 21 and not small:
        break_point = .58+.059*sin(phase)
        layers += [(break_point, .8, rock), (break_point+.037,.76,'737daa'),
                   (break_point+.054,.73,'3b5176')]
    if small:
        layers = [(0,1.,'1a4d6a'),(.37,.88,'4f91a3')]
    if bottom > 0:
        layers[:2] = [(0,.48,'3f547a'),(.37,.86,rock)]
    layers += [(.86, crown+.14, rock),(.966,crown+.08,lip),(1,crown,high)]
    rings = []
    for j,(rise,width,_) in enumerate(layers):
        ring = []
        for i in range(n):
            a = phase+i*tau/n+.041*sin(j+i*1.32)
            b = width*(1+.12*sin(4.11*i+.3*phase)+.085*cos(j*1.28-1.71*i))
            misalignment = .027*sin(phase+2.58*i)*min(rise*4,1)
            if flat:
                misalignment *= min(1,(1-rise)*10)
            else:
                misalignment -= .024*rise
            y = bottom+span*(rise+misalignment)
            ring.append((x-(1-rise)*lean_x+w*b*cos(a),y,z-(1-rise)*lean_z+d*b*sin(a)))
        rings.append(ring)

    def colour(j, i, p):
        if p.y < .4 and j and bottom < -3:
            return blend('21607c','76cfc4',max(0.,1+p.y/5))
        return tone(layers[j][2],.89+.22*sin(phase+4.23*i)+.16*cos(tau*i/n+phase+1.82))
    g.piece(rings, colour, detail='Basalt terrace' if flat else 'Fracture')


def shelf():
    g = Carving('Breakwater')
    column(g,-2,-1,9,11,9,1,-2,.77,bottom=-7,flat=True,n=10,sunny=True)
    column(g,-8,-4,7.6,7,7,1,1,.54,bottom=-7,n=8)
    column(g,6,-5,6.4,8,8,-1,2,.64,bottom=-7,n=8,sunny=True)
    column(g,7,4,5.4,7.4,8,-2,1,.49,bottom=-7)
    column(g,-7,6,4.9,8,7,-.5,0,.68,bottom=-7,sunny=True)
    column(g,-1,8,6.62,4.8,5,.7,-1,.61,bottom=-7)
    for i,(x,z,w,h) in enumerate((
        (-13,-1,4.6,4.5),(-12,-8,3.5,3.8),(-6,-11,5.2,4.9),(1,-12,5.5,3.05),
        (10,-9,4.6,2.8),(12,-2,4.8,3.75),(13,3,3.7,1.76),(9,9,4,2.67),
        (5,12,3.75,2.13),(1,12,4,3.4),(-5,12,3,1.76),(-11,8,4.7,2.72),
        (-13,4,4.6,2),(-10,11,2.6,1.35),(11,10,2.5,1.14),(7,-12,3.4,2),
    )):
        column(g,x,z,h,w,w*.84,.44*sin(i*2.4),.4*cos(i*2.4),.57,
               n=6,bottom=-5,small=True,sunny=i%3==0)
    for i in range(12):
        a = i*tau/12+.11*sin(i)
        w = 1.64+.63*cos(i*1.9)
        column(g,15.6*cos(a),15.6*sin(a),.97+.41*sin(i*4),w,w,0,0,.42,
               n=5,bottom=-2.4,small=True,sunny=i%3==1)
    return g


def turf(g, x, h, z, w, d):
    g.tiers([(x,h-2.1,z,w*.79,d*.82),(x,h-.78,z,w,d),(x,h,z,w*.84,d*.87)],
            10,['235354','447d49','a8b954'],detail='Sea meadow',rough=.11,phase=.08*x)
    for i in range(5):
        a = i*tau/5+.11*x
        b = V((x+w*.85*cos(a),h-1.46,z+d*.83*sin(a)))
        r = 1.2+.69*sin(i*1.29+x)
        g.tiers([(*b,r*.63,r*.5),(*(b+Y*1.12),r,r*.85),(*(b+Y*1.46),r*.51,r*.51)],
                5,['154a48','328a63','8abe50'],detail='Sea purslane',phase=a,rough=.11)


def spires():
    g = Carving('Three Sisters')
    # Four level sites allow houses and pavilions. Set the foot of each
    # building at the listed top height, including the layer of turf.
    for x,h,z,w,d,dx,dz in [(-6,110,-7,9,7,1,3), (15,70,-4,9,8,3,2),
                            (-20,55,10,8.8,7.5,-2,1), (5,33,20,10,7.6,0,3)]:
        column(g,x,z,h-.58,w*1.88,d*1.97,dx,dz,.56,bottom=-10,flat=True,n=10,sunny=True)
        turf(g,x,h,z,w,d)
    # Separately sculpted north, west and eastern teeth, with a split sightline.
    for i,(x,z,h,w,d,dx,dz) in enumerate([
        (-14,-13,101,11.3,12,-.6,1.3),(-16,-5,92,8.2,9,4,.9),(-10,2,97,9,11,1,-2),
        (3,-11,87,11,11,-2,2),(1,3,83,10,9,0,-3),(8,8,61,13,12,-2,-2),
        (-21,-1,74,11,12,3,1),(-26,-7,69,10,10,3,4),(22,-10,61,12,12,-2,1),
        (25,3,49,10,10,0,-2),(-8,16,48,11,11,.6,-1),(-10,9,69,7,11,-1,-4),
        (16,-19,51,10,10,-1,1),(-3,-21,58,13,11,2,2),
    ]):
        column(g,x,z,h,w,d,dx,dz,.24+.11*(i%3),bottom=-10,n=7,sunny=i%5==2)
    for i,(x,z,h,w) in enumerate([
        (-30,8,27,8),(-25,18,24,8),(-16,24,16,10),(-7,24,28,6),
        (13,24,21,9),(20,15,32,10),(29,9,21,8),(31,-5,32,9),(24,-18,26,9),
        (12,-27,19,9),(-8,-28,34,9),(-19,-21,42,12),(-27,-14,23,8),(-32,-1,19,8)
    ]):
        column(g,x,z,h,w,w*1.02,-x*.04,-z*.04,.43,n=6,bottom=-9,small=True,sunny=i%4==0)
    return g


def ammonite(g, x, y, z, size, side):
    # Limestone seams preserve the coiling animal on both faces of the pass.
    centre = V((x,y,z))
    g.disk(centre,side*Z,size,size*.94,3.1,'b48e81',0,'Ochre fossil bed',n=11)
    path, radii = [], []
    for i in range(26):
        t = i/25
        a = 1.69*tau*t-.9
        r = size*(.083+.89*t*t)
        path.append(centre+V((r*cos(a)*side,r*sin(a),2.89*side)))
        radii.append(.23+.55*t)
    g.tube(path,radii,lambda j,i,p: 'ffe1a2' if i%4!=2 else 'c18f61',0,4,'Ammonite')
    for i in range(19,26,2):
        axis = path[i]-centre-side*Z*2.89
        g.tube([path[i]-.13*axis,path[i]-.37*axis+Z*side*.13,path[i]-.61*axis],
               [.34,.29,.23],'f5c78d',0,4,'Septa')


def window():
    g = Carving('Ammonite Gate')
    # Side-to-side sweep of the arch itself. Inner and outer contours follow
    # different fracture planes so the lintel reads as a natural sea bridge.
    profile = [
        (-42,-8,-84,-8,9), (-41,3,-81,5,10),(-43,16,-77,18,8),
        (-39,29,-74,36,10),(-38,39,-65,48,8),(-35,47,-60,56,7),
        (-26,53,-54,62,9),(-19,55,-41,67,8),(-14,58,-24,68,7),
        (-4,60,-12,74,10),(4,59,3,76,8),(13,55,16,79,10),
        (21,51,26,83,8),(29,48,47,80,7),(35,46,58,72,9),
        (39,35,66,65,7),(41,23,73,54,9),(41,12,75,34,9),
        (39,2,82,12,10),(37,-8,85,-8,11)
    ]
    rings = []
    for i,(x0,y0,x1,y1,w) in enumerate(profile):
        rings.append([(x0+t*(x1-x0),y0+t*(y1-y0),w*z+.82*sin(i*1.95+j))
                      for j,(t,z) in enumerate(((0,-.37),(.11,-.84),(.68,-1),(1,-.61),
                                                (.96,.37),(.75,.96),(.39,1),(.12,.78),(0,.31)))])
    paint = ['304365','526b91','61759c','d2b994','928da3','7183a6','53678c','485478','303d63']
    g.piece(rings,lambda j,i,p: tone(paint[i],.84+.17*sin(38*j+i*.46)),detail='Undercut span')
    for i,(x,z,h,w,d,dx) in enumerate([
        (-71,-4,50,13,11,0),(-64,2,57,11,13,-1),(-55,-4,60,9,12,2),
        (-50,4,48,9,11,3),(-78,2,34,9,12,0),(-48,-6,33,7.8,8,2),
        (44,1,75,10,13,-5),(52,-3,82,13,12,-4),(61,3,71,11,13,-3),
        (70,-3,57,10,11,-2),(76,4,47,9.4,11,0),(46,-6,41,8,8,-2)
    ]):
        column(g,x,z,h,w,d,dx,0,.36,n=7,bottom=-8,sunny=i%3==0)
    for i,(x,y,z,w,h) in enumerate([
        (-43,55,-2,8,69),(-32,59,1,7.2,76),(-22,62,-1,6,72),
        (6,69,1,7.5,81),(19,69,-1,8,84),(28,69,1,9,86),
        (36,66,-1,11,90),(46,67,2,8.3,83),(53,63,-2,7,76)
    ]):
        column(g,x,z,h,w,9,2,1,.39,bottom=y,n=6,flat=x==36,small=True,sunny=i%2==0)
    for i,(x,z,h,w) in enumerate([(-78,-7,13,7),(-76,8,11,6),(-61,-9,18,5.7),(-48,9,21,6),
                                  (55,10,17,5),(66,9,25,5.9),(77,-7,16,7),(82,5,8,5)]):
        column(g,x,z,h,w,w,0,0,.57,bottom=-7,n=6,small=True,sunny=i%3==2)
    for x,z,h,w in [(-68,-8,43,7),(-54,8,37,6),(42,7,49,6),(57,-7,46,7)]:
        column(g,x,z,h,w,8,-2,0,.39,bottom=-7,n=7,small=True)
    ammonite(g,-61,23,12.26,9.8,1)
    ammonite(g,60,24,-11.21,9.2,-1)
    return g


def export(make, limit):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g = make()
    key = make.__name__
    # Constrain peripheral scree to the placement footprint in the course.
    for i,(x,d,h) in enumerate(g.vertices):
        if key in ('shelf','spires'):
            radius = 18 if key=='shelf' else 43
            factor = min(1.,radius/max(.01,hypot(x,d)))
            g.vertices[i] = (x*factor,d*factor,h)
        if key=='window':
            g.vertices[i] = (max(-87.,min(87.,x)),max(-17.,min(17.,d)),h)
    obj = g.finish([material(g.name, .63 if key in ('antler','garden') else .81)],
                   release_geometry=True)
    bpy.context.view_layer.update()
    obj.data.calc_loop_triangles()
    tris = obj.data.loop_triangles
    assert 0 < len(tris) <= limit, (key,len(tris))
    if key=='window':
        for tri in tris:
            pts = [obj.data.vertices[i].co for i in tri.vertices]
            assert (max(v.x for v in pts)<-34 or min(v.x for v in pts)>34
                    or min(v.z for v in pts)>45), pts
    path = ART/(key+'.glb')
    painted_glb(obj,path)
    bounds = [(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats = dict(file=path.name, triangles=len(tris), draws=len(obj.data.materials),
                 bytes=path.stat().st_size, parts=dict(g.parts),
                 min=list(map(min,zip(*bounds))), max=list(map(max,zip(*bounds))))
    print(stats,flush=True)
    return stats


if __name__ == '__main__':
    ART.mkdir(parents=True, exist_ok=True)
    QA.mkdir(parents=True, exist_ok=True)
    report = [export(fn, limit) for fn,limit in [(antler,2500),(garden,2500),(shelf,2500),
                                                (spires,4000),(window,4000)]]
    (QA/'statistics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
