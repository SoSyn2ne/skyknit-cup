"""The oath stones of the Northern Passage.

Coordinate convention throughout: local game metres, X across, Y up, Z front.
Exports are performed with tools/world_tour_blender.ps1 -Model fjord_ravens.
Only the two original, colour-painted sculptures in this file are exported.
"""
from collections import Counter
from pathlib import Path
import json
import math
from math import cos, sin, pi, tau, hypot
import struct

import bmesh
import bpy
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'godot/art/fjord'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/fjord_ravens'
X, Y, Z = map(V, [(1,0,0), (0,1,0), (0,0,1)])
SLATE, METAL, LIGHT = range(3)
BASALT = '354465'
NIGHT = '17253d'
BLUE = '4e6787'
SHADOW = '101b32'
TURQUOISE = '43efed'
SUN = 'ffd172'
BRONZE = 'ac5733'
GOLD = 'eea641'


def linear(hex_value):
    if isinstance(hex_value, tuple):
        return hex_value
    def channel(n):
        n /= 255.
        return n / 12.92 if n < .04045 else ((n + .055) / 1.055) ** 2.4
    return tuple(channel(int(hex_value[i:i+2],16)) for i in (0,2,4))


def tone(rgb, gain):
    return tuple(min(1., max(0., v*gain)) for v in linear(rgb))


def blend(a,b,mix):
    return tuple((1-mix)*p+mix*q for p,q in zip(linear(a),linear(b)))


def lerp(a,b,t):
    return a*(1.-t)+b*t


def bez(a,b,c,d,n=12):
    a,b,c,d = map(V, (a,b,c,d))
    return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*t*t*(1-t))+d*t**3
            for t in (j/n for j in range(n+1))]


def material(name, roughness, metal=0, glow=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    tree = m.node_tree
    paint = tree.nodes.new("ShaderNodeVertexColor")
    paint.layer_name = 'Chisel'
    shader = tree.nodes.get('Principled BSDF')
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metal
    tree.links.new(paint.outputs['Color'], shader.inputs['Base Color'])
    if glow:
        shader.inputs['Emission Color'].default_value = (*glow,1.)
        shader.inputs['Emission Strength'].default_value = 2.35
    return m


class Carving:
    """Closed, individually shaped relief solids merged into one painted mesh."""
    def __init__(self,name):
        self.name = name
        self.vertices, self.faces, self.pigment, self.materials = [],[],[],[]
        self.parts = Counter()
        self.place = lambda p: V(p)

    def piece(self, rings, colour, mat=SLATE, detail='stone', smooth=False):
        self.parts[detail] += 1
        start, size = len(self.vertices), len(rings[0])
        for j, ring in enumerate(rings):
            assert len(ring) == size
            for i, local in enumerate(ring):
                p = self.place(local)
                rgb = colour(j,i,p) if callable(colour) else colour
                if mat == SLATE:
                    band = p.y*.77 + p.x*.076 + .43*sin(.083*p.z)
                    grain = .94 + .078*cos(band) + .047*sin(.19*p.x+p.y*.254+p.z*.13)
                elif mat == METAL:
                    grain = .94+.15*sin(p.y*.60+p.z*.19)+.06*cos(i*3.7)
                else:
                    grain = 1.
                self.vertices.append((p.x,-p.z,p.y))
                self.pigment.append((*tone(rgb,grain),1.))
        def face(indices, softened=False):
            self.faces.append(indices)
            self.materials.append((mat,softened))
        for k in range(len(rings)-1):
            a = start+k*size
            for i in range(size):
                b = (i+1)%size
                face((a+i,a+b,a+size+b,a+size+i),smooth)
        stop = start+(len(rings)-1)*size
        face(tuple(reversed(range(start,start+size))))
        face(tuple(range(stop,stop+size)))

    def tiers(self, data, n, colours, mat=SLATE, detail='vault', phase=0., rough=0., smooth=False):
        # Every tier is independently offset to sculpt beaks, throats and crowns.
        rings = []
        for j,(x,y,z,w,d) in enumerate(data):
            ring = []
            for i in range(n):
                a = phase+i*tau/n
                rib = 1.+rough*(.55*sin(3*a+.27*j)+.32*cos(5*a-.12*j)+.18*sin(11*a))
                ring.append(V((x+w*cos(a)*rib,y,z+d*sin(a)*rib)))
            rings.append(ring)
        def paint(j,i,p):
            base = colours[j] if isinstance(colours,list) else colours
            return tone(base,1. if rough==0 else .92+.09*sin(4.53*i)+.07*cos(2.*i+.31*j))
        self.piece(rings,paint,mat,detail,smooth)

    def tube(self, points, radii, rgb=GOLD, mat=METAL, n=6, detail='filigree', wide=1.):
        pts = list(map(V,points))
        rings = []
        prev = None
        for i,c in enumerate(pts):
            a,b = pts[max(0,i-1)],pts[min(len(pts)-1,i+1)]
            tangent = (b-a).normalized()
            if prev is None:
                prev = Z if abs(tangent.z)<.87 else X
            r = prev - tangent * prev.dot(tangent)
            if r.length < .01:
                r = tangent.orthogonal()
            r.normalize()
            u = tangent.cross(r)
            prev = r
            width = radii[i] if isinstance(radii,list) else radii
            rings.append([c+width*(r*wide*cos(tau*k/n)+u*sin(tau*k/n)) for k in range(n)])
        self.piece(rings,rgb,mat,detail, smooth=(mat==LIGHT))

    def disk(self, center, outward, r1, r2, h, colour, mat, detail='boss', n=12):
        normal = V(outward).normalized()
        top = Y if abs(normal.y)<.97 else Z
        side = top.cross(normal).normalized()
        top = normal.cross(side)
        rings = []
        for offset,radius in [(-.35,.91),(.12,1.),(.79,.82),(1.,.37)]:
            rings.append([V(center)+normal*(offset*h)+(side*(r1*cos(a))+top*(r2*sin(a)))*radius
                          for a in (tau*k/n for k in range(n))])
        self.piece(rings,colour,mat,detail)

    def finish(self, mats, release_geometry=False):
        m = bpy.data.meshes.new(self.name)
        m.from_pydata(self.vertices,[],self.faces)
        if release_geometry:
            self.vertices.clear()
            self.faces.clear()
        for mat in mats:
            m.materials.append(mat)
        for poly,(mat,smooth) in zip(m.polygons,self.materials):
            poly.material_index = mat
            poly.use_smooth = smooth
        if release_geometry:
            self.materials.clear()
        m.update()
        assert not m.validate()
        # Outward faces for mirrored guardians and the inward-facing recesses.
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges)
        bm.to_mesh(m)
        bm.free()
        paint = m.color_attributes.new(name='Chisel',type='FLOAT_COLOR',domain='POINT')
        for i,rgba in enumerate(self.pigment):
            paint.data[i].color = rgba
        obj = bpy.data.objects.new(self.name,m)
        bpy.context.collection.objects.link(obj)
        return obj


def basalt_feet(g):
    # Wave-worn pentagonal basalt columns wrap the spreading support.
    g.tiers([(105,-11,0,56,48),(106,11,0,53,45),(107,24,-2,47,40),
             (106,44,-1,43,35),(106,69,-2,33,32)],18,
            ['122b40','294059','435366','2f4566','5c6c78'],rough=.079)
    for i in range(17):
        a = tau*i/17
        x,z = 105+45*cos(a),40*sin(a)
        h,r = (17+8*cos(i*2.86)+19*cos(2*a)**2,6.9+2.5*cos(i*3.11))
        g.tiers([(x,-6,z,r*1.43,r),(x,h*.7,z,r,r*.92),(x+.6,h,z-.7,r*.85,r*.9),
                 (x+.2,h+1,z-.8,r*.61,r*.74)],6,[NIGHT,BASALT,'5a7390','73807b'],
                detail='outcrop',phase=a,rough=.07)
    # The lower band is grooved, then inlaid with a two-strand carved braid.
    steps = [(30,45),(34,47),(40,44),(42,43),(46,42),(48,40),(65,40),(69,43),
             (72,43),(74,41),(77,43),(102,37),(110,39),(116,39),(119,35)]
    g.tiers([(105,y,0,r,r*.96) for y,r in steps],16,
            ['394c5c',BLUE,'32445c',SHADOW,'77808b',BASALT,'26334c',BLUE,
             '324a6a',NIGHT,BLUE,'39455e',BLUE,'374962','6f7181'],detail='oath plinth',phase=pi/16)
    for y,r in [(39,45.),(47,41.4),(66,41.5),(75,43.),(106,39.1),(116,39.7)]:
        g.tiers([(105,y-1.,0,r-1,(r-1)*.96),(105,y,0,r+.4,(r+.4)*.96),
                 (105,y+1.35,0,r,(r)*.96)],16,[BRONZE,SUN,GOLD],METAL,'belt',pi/16)
    for phase in [0.,pi]:
        path = []
        for k in range(121):
            a = k*tau/120
            r = 40.15+.46*cos(8*a+phase)
            path.append((105+r*cos(a),56.6+5.65*sin(8*a+phase),r*.96*sin(a)))
        g.tube(path,.79,GOLD if phase else 'd08232',n=5,detail='braid')
    for i in range(12):
        a = i*tau/12
        step = V((cos(a),0,sin(a)))
        side = Y.cross(step)
        p = V((105,90,0))+step*41.
        tilt = Y-step*.19
        g.tube([p-tilt*10.,p+tilt*10.],1.04,GOLD,n=5,detail='runes')
        g.tube([p+tilt*4.+side*5.,p-tilt*1.15,p+tilt*4.-side*5.],.86,SUN,n=5,detail='runes')
        if i%3==0:
            g.tube([p-tilt*5.1+side*4.3,p-tilt*1.,p-tilt*5.1-side*4.3],.74,GOLD,n=5,detail='runes')


def vane(g, control, width, shade, cap, shaft=True, n=8, part='quill'):
    # Chiselled primary with rolled spine, internal facet, metallic leading edge
    # and a narrow light-catching line laid a little proud of the stone.
    spine = bez(*control,n=n)
    rim = []
    rings = []
    inlay = []
    for i,p in enumerate(spine):
        t = i/n
        f = spine[min(n,i+1)]-spine[max(0,i-1)]
        axis = V((f.y,-f.x,0)).normalized()
        w = (.05+pow(max(0.,sin(pi*t)),.72)*(1.22-.49*t))*width
        if i==n: w *= .54
        d = min(w*.52,5.9)
        rings.append([p-axis*w-Z*(d*.22),p-axis*w*.66+Z*(d*.6),p+Z*d,
                      p+axis*w*.7+Z*d*.55,p+axis*w-Z*d*.16,p-Z*(d*.7)])
        rim.append(p-axis*w*.83+Z*(d*.26))
        inlay.append(p+Z*d)
    def paint(j,i,p):
        t = j/n
        base = blend(shade,cap,t**1.5)
        return tone(base,[.68,.85,1.26,.98,.75,.6][i])
    g.piece(rings,paint,SLATE,part)
    if shaft:
        w = min(.76,width*.098)
        g.tube(rim[2:],[w*.70]*(n-2)+[.08],GOLD,n=5,detail='blade gilding')
        g.tube(inlay[1:-1],[w*.62]*(n-2)+[.10],BRONZE,n=4,detail='shaft')


def vanes(g, variation):
    # Wing volumes grow from the shoulder into an upraised broken fan.
    g.tiers([(127,151,-12,9,6),(132,167,-12,25,13),(137,189,-8,34,20),
             (137,210,-6,31,21),(133,227,-4,23,17),(135,235,-5,13,8)],
            16,[NIGHT,NIGHT,BASALT,BLUE,BASALT,NIGHT],detail='shoulder',rough=.045)
    # Folded outer wing seen in silhouette above the fjord.
    tips = [(153,291),(170,302),(185,298),(199,290),(210,280),(216,267),
            (213,252),(211,235),(205,220),(198,204),(187,187),(176,168),(160,151)]
    for i,(x,y) in enumerate(tips):
        h = variation*max(0.,1.-i*.12)
        z = -13.+i*.66
        control = [(124,184-i*1.27,z-3.),(150,215-i*.54,z),
                   (x-13.,y-31.+i*3.45,z+5.),(x,y+h,z+4.)]
        vane(g,control,12.75-i*.12,'1b243d' if i%2 else '27334f',
             '7591ac' if i%2 else '526e96',n=10,part='primary')
    for i in range(10):
        a = 1.46-i*.218
        x,y = 132+61*cos(a),209+57*sin(a)
        c = [(117,181-i*.45,-4),(137,205-i*.6,1),(x-10,y-12+i*2,6),(x,y,5.1-i*.1)]
        vane(g,c,10.1,'1c243e' if i%2 else '303c5f','7191a4',n=8,part='secondary')
    for i in range(8):
        a = 1.5-i*.298
        x,y = 131+41*cos(a),202+45*sin(a)
        vane(g,[(115,178,9),(125,188,12),(x-9,y-10,15),(x,y,13)],
             8.8,'253149',BLUE,shaft=i%2==0,n=7,part='coverts')
    # Shoulder spiral shield, knots and hammered brass rim.
    centre = V((135,200,16))
    g.disk(centre,Z,16,17,5.,NIGHT,SLATE,n=16)
    rim = [centre+V((15.5*cos(a),16.5*sin(a),2.8)) for a in (tau*j/28 for j in range(29))]
    g.tube(rim,1.16,GOLD,n=6)
    for phase in (0,pi):
        spiral = []
        for j in range(30):
            a = j*.228+phase
            spiral.append(centre+V((cos(a),sin(a),0))*(2.+.38*j)+Z*5.)
        g.tube(spiral,.78,SUN,n=5,detail='spiral')
    g.disk(centre+Z*4.,Z,3.2,3.5,2.6,TURQUOISE,LIGHT,n=10)
    # Descending stone tail fins anchor each wing to the plinth.
    for i in range(6):
        vane(g,[(116+i*4,179,0),(126+i*5,146,1),(131+i*7,134,-8),
                (133+i*5.6,84+i*10,-16)],9.,NIGHT,'587496',n=8,part='tail')


def chest(g):
    g.tiers([(104,121,-7,18,17),(104,131,-6,24,24),(103,152,-3,30,29),
             (102,169,2,35,31),(102,188,3,34,31),(102,203,5,27,24),
             (99,217,4,22,20),(99,236,4,16,16)],22,
            [NIGHT,'1c2941',BASALT,'415475',BASALT,'203354','344665',NIGHT],
            rough=.053,detail='breast')
    for side in [-1,1]:
        ankle = 104+side*14
        g.tiers([(ankle,118,3,6,6),(ankle,125,4,7.7,8),(ankle,136,-2,7.2,6),
                 (ankle,152,-2,9.9,9)],10,['765133','b57732',NIGHT,BASALT],detail='ankle')
        for n in [-1,0,1]:
            x = ankle+n*7
            digits = bez((ankle,125,6),(ankle+4*n,126,19),(x,119,24),(x,117,29),6)
            g.tube(digits,[3.,3.4,3.8,3.4,3.,2.6,2.1],GOLD,METAL,n=7,detail='claws')
            g.tube(bez((x,117,29),(x,117,31),(x,115,32),(x,110,32),4),
                   [2.2,2.2,1.5,.89,.11],BRONZE,METAL,n=6,detail='claws')
    # Raised lamellar breast plates, with the more pointed tips at the throat.
    for row in range(3):
        for i in range(7-row):
            a = (i-(6-row)*.5)*.345
            x = 101+30*sin(a)
            z = 5+(29-row*2.5)*cos(a)
            y = 188+row*15+abs(a)*4.
            vane(g,[(x,y,z),(x,y-8,z+1.4),(x+sin(a)*4,y-15,z+4.),
                    (x+sin(a)*5,y-32,z-1.7)],7.7,BASALT if i%2 else NIGHT,
                 '546d8d',shaft=(row==2),n=6,part='breast feather')
    # Three concentric downturned braids around a turquoise keystone.
    for side in [-1,1]:
        for i in range(3):
            g.tube(bez((102+side*(28-i*2),201+i*2,16),
                       (102+side*31,181+i*6,35),
                       (102+side*11,175+i*3,42),
                       (102,154+i*5,39),13),1.25-i*.18,SUN if i==1 else GOLD,
                   n=6,detail='collar')
    for r,z,mat,col in [(11,40,METAL,GOLD),(7.8,41.9,SLATE,NIGHT),(5.,43.8,LIGHT,TURQUOISE)]:
        g.disk((102,163,z),Z,r,r*1.4,2.6,col,mat,n=4)


def head(g,variation):
    # Both ravens look inward in 3/4 profile. Origin of the brow is 238 m up.
    before = g.place
    pivot = V((96.,238.+variation*.36,2.))
    forward = V((-.675,0.,.738)).normalized()
    across = Y.cross(forward)
    def local(p): return before(pivot+across*p[0]+Y*p[1]+forward*p[2])
    g.place = local
    g.tiers([(0,-27,-2,17.1,17),(0,-18,-3,22,21),(0,-10,-3,24,25),
             (0,-1,0,25,26),(0,10,-1,24,24),(0,17,-4,21,20),
             (0,23,-4,16,17),(0,26,-5,9,10),(0,27,-6,3,4)],
             22,['213558',NIGHT,BASALT,'354465','364b72','455f86',BLUE,'6985a1',BLUE],
             rough=.037,detail='head')
    # Pointed crest of three carved and gold-edged locks.
    for j in range(3):
        z = -8.-7*j
        g.tube(bez((0,18-j*7,z+9),(0,33-j*7,z-2),(0,34-j*6,z-14),
                   (0,39-j*8,z-31),8),[8.7,8.5,7.9,6.2,5.,4.25,3.1,1.78,.17],
               GOLD if not j else '465a7b',METAL if j==0 else SLATE,n=8,detail='crest')
    # Split hooked upper and lower mandibles. Bronze edging makes their
    # carved parting line visible in profile against the blue horizon.
    for upper in (True,False):
        data = [(13,0,14,10),(22,.2,12.9,9.4),(35,-.4,9.7,6.1),
                (44,-2.1,5.85,4.65),(51,-5.1,2.4,3.07),(53,-9,.5,.55)] if upper else [
                (13,-11.4,11.5,4.8),(23,-11.,10.7,4.8),(32,-10.6,7.8,3.7),
                (43,-10,3.4,2.1),(49,-9.3,.45,.44)]
        rings = []
        for z,y,w,h in data:
            rings.append([V((w*x,y+h*a,z)) for x,a in [
                (-1,0),(-.66,.66),(0,1.),(.66,.66),(1,0),(.78,-.67),(0,-.81),(-.78,-.67)]])
        def beakpaint(j,i,p):
            colors = ['c98537','efb958','ffe69a','dc9137','a75024','7e3a23','552521','8e4829']
            return colors[i] if upper else tone(colors[i],.67)
        g.piece(rings,beakpaint,METAL,'hooked beak')
    for s in [-1,1]:
        g.tube(bez((s*12,-5.3,16),(s*10,-6.3,27),(s*9,-4.8,37),(s*3,-6.,49),7),
               .61,NIGHT,SLATE,n=4,detail='mouth')
        g.disk((s*9.8,3.,29),V((s*.9,.66,.41)),1.7,.98,.9,NIGHT,SLATE,n=8)
        gaze = V((s*.809,.015,.587))
        eye = V((s*19.55,5.3,13.2))
        for dist,r,h,d,c,m in [(-.5,9.7,9.35,2.6,SHADOW,SLATE),
                                 (1.55,8.25,7.5,2.4,GOLD,METAL),
                                 (3.,6.68,5.7,1.9,'073753',SLATE),
                                 (4.36,5.75,4.75,2.05,TURQUOISE,LIGHT),
                                 (6.22,1.96,3.,1.,SHADOW,SLATE)]:
            g.disk(eye+gaze*dist,gaze,r,h,d,c,m,n=16)
        g.disk(eye+gaze*7.12+V((0,1.3,.9)),gaze,.91,.86,.45,TURQUOISE,LIGHT,n=8)
        brow = bez((s*7,7.7,25),(s*20,10.,22),(s*28,19.,8),(s*24,15.,-14),12)
        g.tube(brow,[2.2,2.4,3.,3.35,3.6,3.5,3.4,3.1,3.,2.7,2.5,1.4,.24],
               SUN,METAL,n=7,detail='brow')
        # Back-swept auricular carvings and cheek guilloche.
        g.tube(bez((s*17,-4.,21),(s*32,-8.,6),(s*25,-15.,-9),(s*14,-22.,-32),11),
               1.24,GOLD,n=6,detail='cheek')
        for row in range(3):
            trail = bez((s*21,11-row*7,2),(s*29,13-row*8,-13),
                        (s*24,6.-row*8,-27),(s*13,12-row*12,-45+row*6),8)
            g.tube(trail,[3.,4.8,5.5,5.6,4.4,3.4,2.7,1.73,.2],
                   BLUE if row%2==0 else BASALT,SLATE,n=7,detail='ear feather')
        g.tube(bez((s*21,12,-12),(s*22,22,-10),(s*10,23,13),(0,16,20),9),
               1.52,GOLD,METAL,n=6,detail='crown')
    g.disk((0,17,18),V((0,.44,.89)),5.9,7.4,3.24,SUN,METAL,n=4)
    g.disk((0,18,20),V((0,.44,.89)),3.6,5.6,2.5,TURQUOISE,LIGHT,n=4)
    g.place = before


def pair():
    g = Carving('ravens')
    for side,tilt in [(-1,2.7),(1,-1.5)]:
        g.place = lambda p: V((side*p[0],p[1],p[2]))
        basalt_feet(g)
        vanes(g,tilt)
        chest(g)
        head(g,tilt)
    return g


def fin(g, controls, widths, axis, colour, part, n=8):
    path = bez(*controls,n=n)
    rings = []
    edge = []
    for i,p in enumerate(path):
        tangent = (path[min(n,i+1)]-path[max(0,i-1)]).normalized()
        thick = tangent.cross(V(axis)).normalized()
        side = thick.cross(tangent)
        w = widths[i]
        rings.append([p+w*(side*cos(a)+thick*.34*sin(a)) for a in (j*tau/8 for j in range(8))])
        edge.append(p+side*(w*.86)+thick*(w*.183))
    def fade(j,i,p):
        return tone(blend(colour,'7692a8',.37*j/n),1. if i<5 else .68)
    g.piece(rings,fade,SLATE,part)
    g.tube(edge,[.76]*(n-1)+[.43,.08],GOLD,METAL,n=5,detail='fin spiral trim')


def leviathan():
    g = Carving('stonewhale')
    # The curling tail rises from a stack of columnar basalt in the shallows.
    g.tiers([(-7,-9,1,38,38),(-6,6,1,36,35),(-8,11,0,29,31),(-12,22,0,19,18)],
            17,['12293d','23425d','305167','45606d'],rough=.15,detail='reef')
    for i in range(20):
        a = tau*i/20.
        x,z = -5+34*cos(a),34*sin(a)
        h = 9.+5.*cos(5*a+.41)+4.*cos(8*a)
        w = 5.+2.5*sin(4*a+.21)
        g.tiers([(x,-6,z,w*1.33,w*1.24),(x+1.,h-2,z,w*.97,w*.91),
                 (x+1.5,h,z-.46,w*.70,w*.76)],6,
                ['213446','42596d','658555' if i%3 else '5c6a79'],phase=i*2.15,rough=.095,detail='stack')
    # Broad moving centreline and off-centred rising brow create the breach
    # in 3D, so both the high route and the waterline see the same silhouette.
    body = [(-19,11,0,10,9),(-23,23,0,11,12),(-22,38,0,14,14),
            (-15,55,0,19,16),(-9,68,0,23,21),(-5,80,0,26.5,24),
            (0,91,0,28,25.5),(4,103,0,29,25.3),(9,115,0,28,23.7),
            (15,125,0,26.5,21),(21,134,0,23,18),(24,139,0,18.,15.),
            (24,142,0,12,11),(24,143.4,0,6,5)]
    watercolours = ['214557','375372','354d62','496374','3f5a75','30485b','384f64',
                    '405d76','48657e','365773','2d5162','54735e','73934d','91aa55']
    def bodypaint(j,i,p):
        a = i*tau/32.
        # Curve of the pale, grooved throat folds into the dark back.
        moon = min(1.,max(0.,(cos(a)-.51)*2.27)) if j<=9 else 0.
        rock = blend(watercolours[j],'a1a7a3',moon*.93)
        return tone(rock,1.+.11*sin(4.1*i)+.07*cos(3.3*i+.2*j))
    rings = []
    for j,(x,y,z,rx,rz) in enumerate(body):
        ring = []
        for i in range(32):
            a = tau*i/32.
            distortion = 1.+.029*sin(3.12*i+j*.5)+.018*cos(i*1.91)
            ring.append(V((x+rx*distortion*cos(a),y+1.2*sin(2*a+.24*j),z+rz*distortion*sin(a))))
        rings.append(ring)
    g.piece(rings,bodypaint,SLATE,'breaching whale')
    # Basalt vanes, split flukes, flippers and gilded cheek line.
    fin(g,[(-24,19,0),(-37,22,0),(-51,32,-5),(-48,53,-9)],
        [8.,9.,9.8,9.7,8.,5.83,3.6,1.9,.2],(1,0,0),BASALT,'left fluke')
    fin(g,[(-24,19,0),(-22,22,16),(-25,18,36),(-33,6,40)],
        [8.,8.,9.7,9.1,8.,6.,4.5,2.5,.26],(1,0,0),BASALT,'right fluke')
    fin(g,[(-26,68,0),(-33,64,0),(-41,72,0),(-44,78,0)],
        [6.,7.,6.,5.,5.1,3.8,2.3,1.5,.2],(0,1,0),'34515f','dorsal')
    for s in (-1,1):
        fin(g,[(4,86,s*18),(1.,70,s*38),(-12,59,s*40),(-27,39,s*39)],
            [8.,9.6,9.7,9.1,8.,7.1,5.2,3.3,.21],(1,0,0),'224360','flipper')
        # The whale's broad lachrymal is mirrored on the stone's other side.
        c = V((13,104,s*24.))
        normal = V((.29,-.07,s)).normalized()
        for w,h,d,offset,rgb,mat in [(6.9,5.,2.1,-.2,NIGHT,SLATE),
                                     (5.6,4.1,1.8,1.7,SUN,METAL),(4.7,3.25,1.3,3.3,SHADOW,SLATE),
                                     (2.6,2.43,1.27,4.06,TURQUOISE,LIGHT),(1.2,1.43,.88,5.22,SHADOW,SLATE)]:
            g.disk(c+normal*offset,normal,w,h,d,rgb,mat,detail='eye',n=16)
        path = []
        for j in range(42):
            a = (j/41)*tau*1.49+.8
            r = 6.84+j*.192
            x,y = 12.+cos(a)*r,104.+sin(a)*r*.73
            # radius of the local cylinder, following the slope near the nose
            rx = (x-(4.+.36*(y-103.)))/28.6
            layer = (25.6-.07*(y-103.))*math.sqrt(max(.1,1.-rx*rx))
            path.append((x,y,s*(layer+.46)))
        g.tube(path,[.41+j*.014 for j in range(42)],SUN,n=6,detail='golden vortex')
        jaw = bez((21,101,s*21),(33.,106,s*11.),(39.4,118,s*6.),(43.8,129.,0.),17)
        g.tube(jaw,1.12,SHADOW,SLATE,n=6,detail='jaw')
        g.tube([p+V((0,.75,s*.59)) for p in jaw],.54,GOLD,n=5,detail='jaw rim')
        g.tube(bez((-18,87,s*19),(-11,112,s*27),(1,117,s*23),(23,124,s*21),16),
               [.52+.32*sin(pi*j/16.) for j in range(17)],GOLD,n=5,detail='whale crest')
    for i in range(-4,5):
        a = i*.197
        points = [(x+cos(a)*rx*1.019,y,sin(a)*rz*1.039) for x,y,z,rx,rz in body[3:9]]
        g.tube(points,[.14,.44,.8,.84,.68,.19],'526e72',SLATE,n=5,detail='throat groove')
    # The broaching crown is capped by layered wind-stippled patches of turf.
    for i in range(14):
        a = i*tau/14
        x,z = 23+11.2*cos(a),10.4*sin(a)
        h = 143.2+1.27*cos(i*2.73)
        g.tiers([(x,139.6,z,5.8,5.8),(x,h-.85,z,5.,4.8),(x,h,z,3.2,3.1)],
                7,['405448','6c8e4b','9db04c' if i%2 else '86a35b'],
                detail='turf',phase=a,rough=.08)
    return g


def inspect(path, parts):
    blob = path.read_bytes()
    magic, version, total, size, kind = struct.unpack_from('<4sIII4s',blob)
    assert magic==b'glTF' and version==2 and total==len(blob) and kind==b'JSON'
    doc = json.loads(blob[20:20+size])
    raw = memoryview(blob)[28+size:]
    assert len(doc['meshes']) == 1 and 'images' not in doc
    assert all(key not in doc['nodes'][0] for key in ('matrix','rotation','translation','scale'))
    import numpy as np

    def data(slot):
        acc = doc['accessors'][slot]
        view = doc['bufferViews'][acc['bufferView']]
        width = {'SCALAR':1,'VEC3':3,'VEC4':4}[acc['type']]
        dtype = np.dtype({5126:'<f4',5123:'<u2',5125:'<u4',5121:'u1'}[acc['componentType']])
        start = view.get('byteOffset',0)+acc.get('byteOffset',0)
        stride = view.get('byteStride',dtype.itemsize*width)
        return np.ndarray((acc['count'],width),dtype,raw,start,strides=(stride,dtype.itemsize))

    # The arrays above are views. A material with elaborate carvings can contain
    # hundreds of thousands of corners. Keep temporary vectors local to a batch.
    low, high = np.full(3,np.inf), np.full(3,-np.inf)
    counts = []
    radius, min_area, clearance = 0., 1.e9, 1.e9
    for primitive in doc['meshes'][0]['primitives']:
        attrs = primitive['attributes']
        pos, normal, colors = (data(attrs[a]) for a in ('POSITION','NORMAL','COLOR_0'))
        assert len(pos)==len(colors)==len(normal) and np.isfinite(pos).all()
        assert np.all(np.abs(np.linalg.norm(normal,axis=1)-1.) < .0001)
        assert np.all((colors>=0.) & (colors<=1.))
        indices = data(primitive['indices']).reshape(-1,3)
        assert indices.max()<len(pos)
        low,high = np.minimum(low,pos.min(0)),np.maximum(high,pos.max(0))
        radius = max(radius,float(np.hypot(pos[:,0].astype(float),pos[:,2]).max()))
        counts.append(len(indices))
        for i in range(0,len(indices),8192):
            p = pos[indices[i:i+8192]]
            area = np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1)*.5
            min_area = min(min_area,float(area.min()))
            if path.stem=='ravens':
                x = p[p[:,:,1].max(axis=1)>=140.,:,0]
                if len(x):
                    assert np.all((x.min(axis=1)>50.)|(x.max(axis=1)<-50.))
                    clearance = min(clearance,float(np.abs(x).min()))
    bounds = [[round(a,4),round(b,4)] for a,b in zip(low.tolist(),high.tolist())]
    result = dict(file=path.name,bytes=len(blob),triangles=sum(counts),primitives=len(counts),
                  bounds=bounds,max_radius=round(radius,4),min_area=round(min_area,7),detail=dict(parts))
    if path.stem=='ravens':
        result['half_clearance_above_140'] = round(clearance,4)
    print('Verified',path.name,'bounds',bounds,'radius',radius,'min area',min_area,
          'triangles',sum(counts),'primitives',len(counts),'half clear',clearance,flush=True)
    assert min_area>1.e-8
    return result


def main():
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    mats = [material('Norðr · chiseled gneiss',.82),
            material('Norðr · beaten bronze',.34,.41),
            material('Norðr · aurora glass',.24,.08,(.035,.88,1.))]
    summary = {}
    for builder in (pair,leviathan):
        carving = builder()
        obj = carving.finish(mats)
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        target = ART/(obj.name+'.glb')
        outcome = bpy.ops.export_scene.gltf(filepath=str(target),export_format='GLB',use_selection=True,
                                            export_yup=True,export_cameras=False,export_lights=False)
        assert 'FINISHED' in outcome
        summary[obj.name] = inspect(target,carving.parts)
        del carving
    (QA/'glb-audit.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    a,b = summary['ravens'],summary['stonewhale']
    assert a['triangles'] + b['triangles'] < 120000
    assert a['primitives']+b['primitives']<12
    assert a['half_clearance_above_140'] >= 50.
    assert max(map(abs,a['bounds'][2])) <= 55.
    assert b['max_radius'] <= 54.
    assert 138 <= b['bounds'][1][1] <= 149.
    bpy.data.objects['stonewhale'].location.x = 342.
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Oath Stones.blend'))
    print('PASS',a['triangles']+b['triangles'],'triangles',a['primitives']+b['primitives'],'draws')


if __name__ == '__main__':
    main()
