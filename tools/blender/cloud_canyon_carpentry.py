"""Carved timber, clay roofing and signal glass for the windmill landing."""

import math

import bpy
from mathutils import Vector

from cloud_canyon_rock import RockMesh, tone


WOOD = (.245, .144, .074)
ENDGRAIN = (.113, .067, .043)
STONE = (.31, .305, .237)
PLASTER = (.70, .55, .36)
TILE = (.49, .155, .076)
CANVAS = (.087, .264, .225)
IRON = (.098, .133, .121)
COPPER = (.53, .287, .102)
PATINA = (.041, .264, .246)
CREAM = (.79, .59, .33)


def quad(mesh, points, shade):
    mesh.face(mesh.ring(points), shade)


def solid(mesh, bottom, top, shade):
    lo, hi = mesh.ring(bottom), mesh.ring(top)
    mesh.face(tuple(reversed(lo)), tone(shade, .68))
    mesh.face(hi, shade)
    for i in range(4):
        j = (i+1) % 4
        mesh.face((lo[i], lo[j], hi[j], hi[i]), shade)


def block(mesh, x, y, z, width, depth, height, shade):
    corners = [(x+a*width/2, y+b*depth/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    solid(mesh, [(a,b,z) for a,b in corners], [(a,b,z+height) for a,b in corners], shade)


def timber(mesh, start, end, width, depth, shade=WOOD):
    start, end = Vector(start), Vector(end)
    axis = (end-start).normalized()
    side = axis.cross(Vector((0,0,1)) if abs(axis.z) < .9 else Vector((0,1,0))).normalized()
    normal = axis.cross(side)
    corners = [a*width/2*side + b*depth/2*normal for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    solid(mesh, [start+p for p in corners], [end+p for p in corners], shade)


def signal_glass(mesh, name):
    obj = mesh.finish(name)
    mat = bpy.data.materials.get("Eastbank honey glass")
    if mat is None:
        mat = bpy.data.materials.new("Eastbank honey glass")
        mat.use_nodes = True
        surface = mat.node_tree.nodes.get("Principled BSDF")
        surface.inputs["Base Color"].default_value = (.99,.51,.17,1)
        surface.inputs["Emission Color"].default_value = (1,.53,.16,1)
        surface.inputs["Emission Strength"].default_value = 2.1
        surface.inputs["Roughness"].default_value = .35
    obj.data.materials[0] = mat
    return obj


def facade(mesh, xz, near, far, shade):
    """Extrude an outline drawn in the front elevation, depth along local Y."""
    front = mesh.ring([(x,near,z) for x,z in xz])
    back = mesh.ring([(x,far,z) for x,z in xz])
    mesh.face(front, shade)
    mesh.face(tuple(reversed(back)), shade)
    for i in range(len(xz)):
        j = (i+1)%len(xz)
        mesh.face((front[i],back[i],back[j],front[j]),tone(shade,.91))


def plinth(mesh, width, depth):
    def corners(w,d,z):
        return [(a*w/2,b*d/2,z) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
    solid(mesh,corners(width+.64,depth+.64,-.69),corners(width+.29,depth+.29,.54),tone(STONE,.72))
    block(mesh,0,0,.49,width+.46,depth+.46,.20,STONE)
    for side in (-1,1):
        for v in (-1,1):
            block(mesh,side*(width/2-.08),v*(depth/2-.08),.59,.39,.39,2.7,WOOD)
            block(mesh,side*(width/2-.08),v*(depth/2-.08),.62,.52,.50,.47,tone(STONE,1.16))


def roof(mesh, half_depth, profile, tiles):
    """Overlapping staggered clay courses follow a gable or a broken gambrel."""
    for side in (-1,1):
        for (x0,z0),(x1,z1) in zip(profile,profile[1:]):
            runs = max(2,round(math.hypot(x1-x0,z1-z0)/.52))
            for r in range(runs):
                near,far = r/runs,(r+1)/runs
                def top(t,y,lift):
                    return (side*(x0+(x1-x0)*t),y,z0+(z1-z0)*t+lift)
                extent = half_depth+.44
                pitch = 2*extent/7
                marks = [-extent] + [-extent+pitch*(j+(.46 if r%2 else 0)) for j in range(0,8)
                                     if 0 < j+(.46 if r%2 else 0) < 7] + [extent]
                for j,(a,b) in enumerate(zip(marks,marks[1:])):
                    color = tone(tiles,.91+.11*math.sin(2.1*j+r*.72)+.055*(r%2))
                    t = far-.035
                    contour = [top(near,a,.018),top(t,a,.085),top(far,a+.065*(b-a),.085),
                               top(far,b-.065*(b-a),.085),top(t,b,.085),top(near,b,.018)]
                    mesh.face(mesh.ring(contour if side > 0 else contour[::-1]),color)
                    # A deep rolled lip breaks the flat roof into readable courses.
                    lip = [contour[2],top(far,a+.065*(b-a),-.025),top(far,b-.065*(b-a),-.025),contour[3]]
                    quad(mesh,lip if side > 0 else lip[::-1],tone(color,.68))
            for end in (-1,1):
                v = end*(half_depth+.44)
                timber(mesh,(side*x0,v,z0-.07),(side*x1,v,z1-.07),.22,.22,ENDGRAIN)
                timber(mesh,(side*x0,v+end*.095,z0+.012),(side*x1,v+end*.095,z1+.012),.075,.10,COPPER)
            bed = [(side*x0,-half_depth-.44,z0-.045),(side*x1,-half_depth-.44,z1-.045),
                   (side*x1,half_depth+.44,z1-.045),(side*x0,half_depth+.44,z0-.045)]
            quad(mesh,bed if side>0 else bed[::-1],tone(tiles,.60))
        x,z = profile[-1]
        block(mesh,side*x,0,z-.18,.19,2*half_depth+.94,.24,tone(WOOD,.88))
    z = profile[0][1]
    for j in range(8):
        v = (-1+(j+.5)/4)*(half_depth+.52)
        block(mesh,0,v,z+.06,.31,(half_depth+.52)/4+.025,.20,tone(tiles,1.12+.08*(j%2)))


def rose_window(mesh, glass, v, z):
    """Heavy copper oculus, four illuminated panes and a raised kite tracery."""
    outer,inner = .84,.62
    rim,lip,lens = [],[],[]
    for i in range(32):
        a = math.tau*i/32
        rim.append((outer*math.cos(a),v-.21,z+outer*math.sin(a)))
        lip.append((inner*math.cos(a),v-.25,z+inner*math.sin(a)))
        lens.append((inner*math.cos(a),v-.16,z+inner*math.sin(a)))
    for i in range(32):
        j = (i+1)%32
        quad(mesh,[rim[i],rim[j],lip[j],lip[i]],tone(COPPER,.90+.13*math.sin(i*.25)))
        quad(mesh,[lip[i],lip[j],lens[j],lens[i]],ENDGRAIN)
        if i%4 == 0:
            x,_,h = rim[i]
            block(mesh,x*.87,v-.27,z+(h-z)*.87,.086,.065,.07,CREAM)
    glass.face(glass.ring(lens),(1,1,1))
    for x,h in ((0,inner),(inner,0),(0,-inner),(-inner,0)):
        timber(mesh,(x*.49,v-.23,z+h*.49),(x,v-.23,z+h),.072,.085,ENDGRAIN)
    diamond = [(0,v-.26,z+.35),(.29,v-.26,z),(0,v-.26,z-.35),(-.29,v-.26,z)]
    for a,b in zip(diamond,diamond[1:]+diamond[:1]):
        timber(mesh,a,b,.066,.079,ENDGRAIN)


def casement(mesh, glass, a, y, tall):
    """Two recessed windows, side-on to the stone path."""
    w,z = .94,1.26
    block(mesh,-a-.034,y,z-.14,.16,w+.22,tall+.32,ENDGRAIN)
    block(glass,-a-.121,y,z,.035,w-.05,tall,(1,1,1))
    block(mesh,-a-.16,y,z,.06,.095,tall,WOOD)
    block(mesh,-a-.17,y,z+tall*.61,.065,w,.082,WOOD)
    block(mesh,-a-.15,y,z-.19,.32,w+.30,.15,tone(STONE,1.18))
    for off in (-1,1):
        block(mesh,-a-.075,y+off*(w/2+.22),z-.015,.15,.33,tall+.08,PATINA)
        for level in (.19,.52,.82):
            block(mesh,-a-.17,y+off*(w/2+.22),z+tall*level,.045,.29,.073,tone(CANVAS,1.24))


def workshop():
    mesh,glass = RockMesh(),RockMesh()
    a,b,e = 3.05,2.175,3.32
    plinth(mesh,2*a,2*b)
    facade(mesh,[(-a,.63),(a,.63),(a,e),(0,5.79),(-a,e)],-b,b,PLASTER)
    roof(mesh,b,[(0,5.92),(a+.46,3.19)],TILE)
    # Deep gable collar, sill and two braces keep the upper floor distinct.
    block(mesh,0,-b-.08,3.21,2*a+.18,.23,.27,WOOD)
    for side in (-1,1):
        timber(mesh,(side*1.38,-b-.07,3.43),(side*2.30,-b-.07,3.94),.15,.16,WOOD)
        for u in (-a+.38,a-.38):
            block(mesh,u,side*b,.62,.18,.19,e-.48,WOOD)
    rose_window(mesh,glass,-b,4.25)
    for v in (-.51*b,.53*b):
        casement(mesh,glass,a,v,1.08)
    # The covered counter and arched door share a deep socket below the window.
    block(mesh,-.76,-b-.045,.67,1.57,.16,2.07,ENDGRAIN)
    block(mesh,-.91,-b-.14,.68,1.11,.12,1.88,tone(PATINA,.72))
    for off in (-.52,.52):
        block(mesh,-.83+off,-b-.215,.76,.09,.08,1.71,WOOD)
    block(mesh,.92,-b-.18,1.38,1.57,.22,1.10,ENDGRAIN)
    block(mesh,.92,-b-.44,1.36,1.88,.78,.15,WOOD)
    for j in range(3):
        block(mesh,-.75,-b-.45-.24*j,.37-.18*j,1.92+.12*j,.36,.25,tone(STONE,.98-.04*j))

    # Bent standing-seam copper, with six true scallops below the painted hem.
    def canopy(u,t):
        return (u,-b-2.04*t,3.24-.92*t+.21*math.sin(math.pi*t))
    for j in range(12):
        lo,hi = -3.22+j*6.44/12, -3.22+(j+1)*6.44/12
        metal = tone(PATINA,.85+.17*(j%3))
        for k in range(3):
            n,f = k/3,(k+1)/3
            quad(mesh,[canopy(lo,f),canopy(hi,f),canopy(hi,n),canopy(lo,n)],metal)
            timber(mesh,canopy(lo,n),canopy(lo,f),.044,.058,tone(CANVAS,1.52))
        v,h = -b-2.04,2.32
        wave = lambda u: h-.13-.23*math.sin(math.pi*(u+3.22)/(6.44/6))**2
        for k in range(3):
            u,w = lo+(hi-lo)*k/3, lo+(hi-lo)*(k+1)/3
            low, high = wave(u),wave(w)
            quad(mesh,[(u,v,low),(w,v,high),(w,v,h),(u,v,h)],metal)
            quad(mesh,[(u,v-.014,low),(w,v-.014,high),(w,v-.014,high+.055),(u,v-.014,low+.055)],CREAM)
    for u in (-2.78,2.78):
        block(mesh,u,-b-1.90,-.17,.24,.23,2.52,ENDGRAIN)
        block(mesh,u,-b-1.90,.04,.36,.36,.37,STONE)
        block(mesh,u,-b-1.90,1.77,.33,.32,.13,COPPER)
        for sign in (-1,1):
            timber(mesh,(u,-b-1.90,1.71),(u+.48*sign,-b-1.90,2.33),.10,.13,WOOD)
    # The loading bay sign uses a cut brass kite and split tail, visible at grazing angles.
    v = -b-2.08
    plate = [(-2.38,2.18),(-1.42,2.18),(-1.44,1.48),(-1.91,1.19),(-2.36,1.48)]
    facade(mesh,plate[::-1],v-.10,v+.04,COPPER)
    inset = [(-1.90+(x+1.90)*.87,1.73+(z-1.73)*.86) for x,z in plate]
    facade(mesh,inset[::-1],v-.128,v-.105,tone(PATINA,.64))
    facade(mesh,[(-1.90,1.52),(-1.66,1.77),(-1.90,2.03),(-2.13,1.77)],v-.155,v-.13,CREAM)
    timber(mesh,(-1.90,v-.16,1.52),(-1.99,v-.16,1.40),.055,.066,CREAM)
    for u in (-2.27,-1.53):
        block(mesh,u,v+.03,2.14,.070,.08,.30,IRON)
    # A west-facing dormer projects its own small slate roof across the clay tiles.
    u,v,h = -2.30,.34,4.52
    block(mesh,u+.41,v,h-.78,.97,1.36,1.12,PLASTER)
    block(mesh,u-.10,v,h-.59,.09,.80,.63,ENDGRAIN)
    for off in (-.25,0,.25):
        block(mesh,u-.17,v+off,h-.54,.05,.12,.54,tone(CANVAS,1.45))
    for side in (-1,1):
        quad(mesh,[(u-.32,v,h+.86),(u+1.20,v,h+.86),
                   (u+1.20,v+side*.87,h+.24),(u-.32,v+side*.87,h+.24)],tone(PATINA,1.+side*.09))
        timber(mesh,(u-.33,v,h+.86),(u-.33,v+side*.87,h+.24),.13,.14,WOOD)
    block(mesh,1.55,.88,3.88,.68,.69,2.30,STONE)
    block(mesh,1.55,.88,5.97,.91,.90,.19,TILE)
    block(mesh,1.55,.88,6.16,.53,.55,.29,tone(TILE,.74))
    return mesh.finish("Tile-roofed packing house"),signal_glass(glass,"Packing house amber panes")


def granary():
    mesh,glass = RockMesh(),RockMesh()
    a,b = 2.23,1.86
    plinth(mesh,2*a,2*b)
    gambrel = [(0,5.81),(1.63,5.26),(a+.40,3.18)]
    facade(mesh,[(-a,.65),(a,.65),(a,3.23),(1.52,5.12),(0,5.63),
                 (-1.52,5.12),(-a,3.23)],-b,b,(.63,.46,.294))
    roof(mesh,b,gambrel,(.273,.171,.090))
    # An upper hay door opens onto a cantilever. The two storeys have
    # different widths, so their shadows break up the limestone end wall.
    v = -b-.12
    for x in (-1.72,1.72):
        block(mesh,x,v,.66,.22,.22,3.17,tone(WOOD,.82))
        timber(mesh,(x,v,2.18),(x*.49,v,3.00),.13,.15,WOOD)
    block(mesh,0,v,2.96,3.93,.31,.22,WOOD)
    block(mesh,0,v,3.13,2.16,.23,1.53,ENDGRAIN)
    for side in (-1,1):
        block(mesh,side*.53,v-.15,3.18,.93,.13,1.39,tone(CANVAS,.69))
        for j in range(3):
            block(mesh,side*(.16+j*.29),v-.232,3.21,.062,.041,1.31,WOOD)
        timber(mesh,(side*.15,v-.25,3.34),(side*.91,v-.25,4.41),.10,.075,WOOD)
    block(mesh,0,v-.24,3.00,2.65,1.08,.19,WOOD)
    for x in (-.94,.94):
        timber(mesh,(x,v,2.40),(x,v-.70,2.98),.12,.15,ENDGRAIN)
    block(mesh,0,v-.29,4.77,.24,1.11,.23,WOOD)
    timber(mesh,(0,v-.78,4.69),(0,v-.78,4.16),.055,.06,IRON)
    for j in range(3):
        block(glass,(j-1)*.23,v,4.99,.085,.14,.30,(1,1,1))
    # Recessed carriage opening with two alternating bands of stone voussoirs.
    half, sill, spring = .79,.63,1.83
    arc = [(half*math.cos(math.pi*i/12),spring+half*math.sin(math.pi*i/12)) for i in range(13)]
    opening = [(-half,sill),(half,sill)]+arc
    facade(mesh,opening,v-.10,v+.03,ENDGRAIN)
    for i in range(9):
        n,f = math.pi*i/9,math.pi*(i+1)/9
        slab = [(r*math.cos(t),spring+r*math.sin(t)) for r,t in
                ((half,n),(half+.20,n),(half+.20,f),(half,f))]
        facade(mesh,slab,v-.18,v-.08,tone(STONE,1.05+.12*(i%2)))
    for x in (-.86,.86):
        block(mesh,x,v-.13,sill,.19,.23,spring-sill,STONE)
    for off in (-.35,.35):
        block(mesh,off,v-.13,.67,.65,.08,1.28,tone(WOOD,.74))
        block(mesh,off,v-.19,1.50,.56,.065,.09,IRON)
    for side in (-1,1):
        for off in (-.60,.60):
            block(mesh,side*(a+.03),off,1.43,.10,.36,1.09,ENDGRAIN)
            block(glass,side*(a+.095),off,1.57,.03,.13,.79,(1,1,1))
    return mesh.finish("Mill granary"), signal_glass(glass,"Granary transom glass")


def build_buildings(ground):
    objects = []
    for make,name,x,y,angle,a,b in (
        (workshop,"Dispatch oculus",35,73,-.27,3.05,2.175),
        (granary,None,25.5,88,-.71,2.23,1.86),
    ):
        c,s = math.cos(angle),math.sin(angle)
        z = max(ground(x+c*u-s*v,y+s*u+c*v) for u in (-a,a) for v in (-b,b))
        for obj in make():
            obj.location = (x,y,z)
            obj.rotation_euler.z = angle
            objects.append(obj)
        if name:
            anchor = bpy.data.objects.new(name,None)
            bpy.context.collection.objects.link(anchor)
            anchor.location = (x+s*(b+.22),y-c*(b+.22),z+4.25)
            objects.append(anchor)
    # A loaded handcart stands outside the granary, clear of its central path.
    cart = RockMesh()
    x,y = 28.5,85.3
    z = ground(x,y)
    for v in (-.48,-.17,.14,.45):
        block(cart,x,y+v,z+.48,1.95,.30,.15,WOOD)
    for side in (-1,1):
        v = y+side*.72
        for i in range(12):
            a,b = math.tau*i/12,math.tau*(i+1)/12
            def rim(t):
                return (x+.14+.46*math.cos(t),v,z+.48+.46*math.sin(t))
            timber(cart,rim(a),rim(b),.13,.11,ENDGRAIN)
            if i%2 == 0:
                timber(cart,(x+.14,v,z+.48),rim(a),.051,.060,WOOD)
        timber(cart,(x-.64,y+side*.47,z+.45),(x-2.1,y+side*.49,z+.29),.090,.11,WOOD)
    for dx,dy,h in ((-.43,-.10,.61),(.29,.04,.73),(.04,.38,.56)):
        previous = None
        for t,r in ((0,.65),(.16,1.),(.65,.88),(.88,.26),(1.,.38)):
            ring = cart.ring([(x+dx+.40*r*math.cos(i*math.tau/8),y+dy+.31*r*math.sin(i*math.tau/8),
                               z+.62+t*h) for i in range(8)])
            if previous:
                cart.bridge(ring,previous,[tone(CREAM,.79+.075*math.sin(i*1.2)) for i in range(8)])
            previous = ring
        cart.face(previous,tone(CREAM,.84))
    objects.append(cart.finish("Granary flour cart"))
    return objects


def build_beacon(site, floor):
    """A split amber lens hangs inside an open bronze navigation fork."""
    x,y,z = 15.15,75.23,floor+3.49
    glass = RockMesh()
    circle = [(math.cos(math.tau*i/8),math.sin(math.tau*i/8)) for i in range(8)]
    for low,high,bottom,top in ((-.56,-.08,.15,.485),(.02,.50,.48,.21)):
        lo = glass.ring([(bottom*a,bottom*b,low) for a,b in circle])
        hi = glass.ring([(top*a,top*b,high) for a,b in circle])
        glass.face(tuple(reversed(lo)),(1,1,1))
        glass.face(hi,(1,1,1))
        glass.bridge(hi,lo,[(1,1,1)]*8)
    def casing(h1,r1,h2,r2,col):
        lo = site.ring([(x+r1*a,y+r1*b,z+h1) for a,b in circle])
        hi = site.ring([(x+r2*a,y+r2*b,z+h2) for a,b in circle])
        site.bridge(hi,lo,[col]*8)
        site.face(tuple(reversed(lo)),col)
        site.face(hi,col)
    casing(-.68,.086,-.50,.22,COPPER)
    casing(-.08,.51,.025,.51,tone(COPPER,.69))
    casing(.49,.25,.61,.28,COPPER)
    casing(.60,.34,.79,.10,PATINA)
    # A pair of slender rails sweeps from the post around the glass.
    block(site,x+.89,y,floor-.16,.33,.33,2.89,ENDGRAIN)
    block(site,x+.89,y,floor+.18,.47,.47,.41,STONE)
    for side in (-1,1):
        profile = [(x+.89,y+side*.12,z-.90),(x+.89,y+side*.36,z+.16),
                   (x+.64,y+side*.42,z+.86),(x+.18,y+side*.19,z+1.06),(x,y,z+.95)]
        for a,b in zip(profile,profile[1:]):
            timber(site,a,b,.095,.13,tone(COPPER,.83))
    timber(site,(x,y,z+.76),(x,y,z+1.04),.089,.089,IRON)
    lens = signal_glass(glass,"Eastbank beacon lens")
    lens.location = (x,y,z)
    return lens


def deck_freight(mesh, floor):
    # Coopered casks tucked against the rail. The staves swell between dark hoops.
    for x,y,r,h in ((19.45,76.20,.50,1.12),(20.48,76.05,.42,.94)):
        last = None
        for level,rad,hoop in ((0,.83,False),(.10,.87,False),(.12,.94,True),(.20,.96,False),
                               (.52,1.00,False),(.79,.96,False),(.81,.98,True),(.89,.91,False),(1.,.83,False)):
            loop = mesh.ring([(x+r*rad*math.cos(i*math.tau/12),y+r*rad*math.sin(i*math.tau/12),floor+level*h) for i in range(12)])
            if last:
                colors = [tone(IRON,1.05) if hoop else tone(WOOD,1.15+.20*math.sin(1.7*i)) for i in range(12)]
                mesh.bridge(loop,last,colors)
            last = loop
        mesh.face(last,tone(WOOD,.99))
        block(mesh,x,y,floor+h,.09,1.52*r,.04,WOOD)

    # The cloth is creased across the top and hangs over one face of the tall crate.
    for j in range(5):
        x = 17.54+j*.17
        color = tone(PATINA,.70+.08*(j%2)) if j != 3 else tone(CREAM,.80)
        z = floor+1.66
        quad(mesh,[(x,76.00,z),(x+.17,76.00,z+.027),(x+.17,76.64,z+.027),(x,76.64,z)],color)
        quad(mesh,[(x,75.96,z-.54),(x+.17,75.96,z-.48),(x+.17,76.00,z+.027),(x,76.00,z)],color)

    # Hoist drum and brake wheel. Two dark lines follow the timber jib to a sheave.
    x,y,z = 18.55,77.9,floor+1.25
    front = y-.38
    for h in (-.36,.36):
        timber(mesh,(x,y-.23,z+h),(x,y+.23,z+h),.53,.14,IRON)
    for i in range(16):
        a,b = i*math.tau/16,(i+1)*math.tau/16
        def wheel(t,r):
            return (x+r*math.cos(t),front,z+r*math.sin(t))
        timber(mesh,wheel(a,.56),wheel(b,.56),.093,.11,COPPER)
        if i%4 == 0:
            timber(mesh,(x,front,z),wheel(a,.53),.075,.074,IRON)
    timber(mesh,(x,front-.18,z),(x,front+.31,z),.17,.17,WOOD)
    timber(mesh,(x,y+.02,floor+4.72),(14.18,y-.35,floor+5.03),.067,.067,ENDGRAIN)
    # Low concentric coils give the otherwise bare platform a working end.
    for j in range(3):
        radius = .24+.087*j
        strand = [(21.12+radius*math.cos(i*math.tau/18),77.55+.75*radius*math.sin(i*math.tau/18),
                   floor+.077+.014*math.sin(2*i)) for i in range(18)]
        for p,q in zip(strand,strand[1:]+strand[:1]):
            timber(mesh,p,q,.072,.068,tone(CREAM,.69))
