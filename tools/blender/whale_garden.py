"""The migratory conservatory. A saddle garden for the last sky whale.

Local Godot metres: broadside +X, toward the head -Z and downwind +Z.
Mount over the dorsal point (0,72,-41) before animating the whole whale.
Run world_tour_blender.ps1 -Model whale_garden.
"""
import json
from math import sin, cos, pi, tau, atan2
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone, blend
from meadow_bakery import Mason
from tour_paint import painted_glb

ART = ROOT / 'godot/art/whale'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/whale_garden'
STONE, METAL, CRYSTAL, SILK, GROVE=range(5)
CREAM, WHITE, SAND, BLUSH, BUFF='ffebc6','fff9db','d3a268','ca8064','f8ca87'
AMBER, SUN, BRONZE, FIRE='ed9f2d','ffda65','a2582c','ff6322'
AZURE, TURQUOISE, TURQUOISE_LIT='083952','09828b','1cc0bc'
NIGHT, INDIGO, TEAL='122944','1e4667','006074'
CEDAR, HIDE, BARK, RUST='8b4831','593543','462941','a7352b'
ROSE, BLOSSOM, BERRY='ff6493','ffd5da','9b205e'
MOSS, BUSH, LEAF, PINE='245736','4c8e34','9abb37','12533c'
SIDES=(-1,1)


def band(g,curve,nu,nv,pigment,material_id,detail,thickness=X*.08):
    """A closed ribbon, curved along and across its breadth."""
    rings=[]
    for j in range(nu+1):
        face=[curve(j/nu,i/nv) for i in range(nv+1)]
        rings.append(face+[p-thickness for p in reversed(face)])
    g.piece(rings,pigment,material_id,detail)


def fabric(u,v):
    # u travels from the leaning mast to the tack, v from foot to leech.
    # The belly of the sail fills downwind, with a ripple through the hem.
    foot=V((-2.6+1.26*sin(pi*u),21.04+5.02*sin(pi*u)-1.13*u,4.7-27.96*u))
    top=V((-2.6+1.79*sin(pi*u),57.13-36.74*u**1.85,12.55-35.51*u))
    full=sin(pi*u)*sin(pi*v)
    p=foot.lerp(top,v)
    p.x+=full*(2.87+.36*sin(u*19.61-v*4.1))+.3*sin(pi*u)*sin(6.73*v+u*26.27)
    p.z+=full*(2.43+.26*cos(7.4*u+v*5.6))
    return p


def feather(g,start,length,base,span,palette):
    """Individual barbs laid on the very same curved cloth as the seams."""
    def mark(t,w=0.):
        u=start+t*length
        v=base+span*(.69*sin(t*pi)-.08*t+w)
        return fabric(u,v)+X*.193
    # Silhouette each cut feather by leaving a sliver of silk between barbs.
    for i in range(8):
        a=i*.112+.068
        for s in SIDES:
            def vane(t,v):
                width=(.077*(1.-t**2)+.004)*v
                stem=a-.139*t*(.41+.81*a)+width
                sweep=s*(.08+(.94-.37*a)*t**.81)
                return mark(stem,sweep)
            band(g,vane,5,2,palette[(i+s)%len(palette)],SILK,'silk feather',X*.064)
    def tip(t,v):
        return mark(.876+t*.124,(v-.5)*(.63*(1.-t)+.022))
    band(g,tip,5,2,palette[1],SILK,'pointed feather tip')
    g.tube([mark(i/24)+X*.034 for i in range(25)],
           [.211-.135*i/24 for i in range(25)],AMBER,METAL,5,'painted rachis')


def sail(g):
    # Sections follow the wind. Narrow seals and subtly warmer panels at
    # the edges frame the two wing motifs against the bright sky.
    for i in range(6):
        def panel(u,v):
            return fabric((u+i)/6.,v)
        def colour(j,k,p):
            hem=k in (0,10,11,21)
            base=BUFF if hem else (WHITE if i%2 else CREAM)
            return tone(base,.88+.091*cos(.51*k-.54*j-i*.4)+.016*sin(p.z))
        band(g,panel,6,10,colour,SILK,'wind-filled gore',X*.104)
        if i:
            g.tube([fabric(i/6.,j/14.)+X*.054 for j in range(15)],
                   .058,SAND,SILK,4,'stitched seam')
    for side in (0.,1.):
        g.tube([fabric(i/32.,side) for i in range(33)],
               [.43-.18*i/32 for i in range(33)],AMBER,METAL,7,'bowed yard')
        g.tube([fabric(i/25.,.023 if side==0. else .975)+X*.091 for i in range(26)],
               .111,FIRE,SILK,5,'orange piping')
    g.tube([fabric(1.,0.),fabric(1.,1.)],.46,BRONZE,METAL,7,'tack')
    feather(g,.044,.829,.274,.253,[TEAL,TURQUOISE,'13929b',TEAL,TURQUOISE_LIT])
    feather(g,.12,.43,.694,.118,[RUST,FIRE,'ec832c',FIRE,'df5e29'])


def braid(g,start,end,sag,thickness=.106):
    # Interwoven right- and left-handed strands with a slight catenary.
    a,b=V(start),V(end)
    tangent=(b-a).normalized()
    out=tangent.cross(X if abs(tangent.x)<.91 else Z).normalized()
    side=out.cross(tangent)
    for s in SIDES:
        strand=[]
        for i in range(34):
            t=i/33
            phi=i*1.23
            center=a.lerp(b,t)-Y*(4*t*(1.-t)*sag)
            strand.append(center+(out*cos(phi)+side*sin(phi))*s*thickness*.91)
        g.tube(strand,thickness,BRONZE if s<0 else SUN,METAL,4,'braided stay')


def spar(g):
    heel=V((-2.6,2.83,.64))
    lower=fabric(0.,0.)
    upper=fabric(0.,1.)
    axis=(upper-lower).normalized()
    mast=[heel,lower]+[fabric(0.,i/8.) for i in range(1,9)]+[upper+axis*2.71]
    g.tube(mast,[1.32,1.11,1.06,1.,.95,.88,.83,.79,.74,.68,.57],
           CEDAR,STONE,13,'raked mast')
    for i in (0,1,3,6,8,9):
        center=mast[i]
        r=1.62-i*.079
        g.tube([center-axis*.56,center-axis*.37,center+axis*.36,center+axis*.56],
               [r,r*1.11,r*1.11,r],AMBER,METAL,10,'gilt collar')
        g.disk(center+X*r*1.07,X,.42,.42,.26,TURQUOISE_LIT,CRYSTAL,'inlaid rivet',6)
    tip=upper+axis*1.92
    g.disk(tip,axis,1.22,1.22,1.23,SUN,METAL,'sun cap',12)
    g.tube([tip+axis*.53,tip+axis*1.14,tip+axis*2.2],[.48,.63,.052],SUN,METAL,8,'finial')
    # An open pierced lyre at the peak, visible between the two crown ropes.
    for s in SIDES:
        g.tube([upper+X*.14,tip+Z*1.84*s-Y*.51,tip+Z*1.41*s+Y*.34,tip+Y*.94],
               [.24,.18,.12,.093],AMBER,METAL,6,'lyre')
    for i in range(2):
        def pennant(t,v):
            phase=12.4*t+i*.61
            return (fabric(0.,.72)+X*1.31
                    +V((.53*sin(17*t),.94*sin(phase)+t*1.76-i*1.41,13.37*t+.08))
                    +Y*((v-.5)*(1.41-1.09*t)))
        band(g,pennant,19,2,FIRE if i==0 else AMBER,SILK,'twin pennants')
    for s in SIDES:
        braid(g,upper+Y*.32,(s*9.,3.51,17.44),1.8)
        braid(g,fabric(1.,0.),(s*7.31,3.51,-18.24),1.71,.084)
    braid(g,fabric(0.,.61),(-14.47,3.17,10.06),1.9,.097)


def deck(a,extra=0.):
    # Offset the forward rim to follow the whale's taper at the breathing fold.
    return V(((19.12+extra)*cos(a)*(1.+.14*sin(a)),0.,(21.77+extra)*sin(a)))


def blanket(g):
    n=56
    rims=[]
    for lift,swelling in ((-1.1,.31),(-.54,.81),(0.,.58),(1.,.37),(1.76,.12)):
        ring=[]
        for i in range(n):
            a=tau*i/n
            t=deck(a,swelling)
            delta=(1.-lift/1.76) if lift>0 else 1.
            t.y=lift-(.00733*t.x*t.x+.0044*t.z*t.z+.91*cos(4*a)**4)*delta
            ring.append(t)
        rims.append(ring)
    g.piece(rims,lambda j,i,p:(HIDE,BRONZE,NIGHT,INDIGO,TEAL)[j],STONE,'padded blanket')
    for i in range(10):
        a=tau*i/10
        x,h,z=deck(a)*.83
        g.tiers([(x,y,z,r,r) for y,r in ((-6.5,2.13),(-3.07,2.33),(.38,1.74),(1.68,2.28))],
                8,[HIDE,BARK,HIDE,BRONZE],detail='mounting strut')
    # A pale chamfered parapet with a deep turquoise and persimmon belt.
    g.piece([[deck(tau*i/n,r)+Y*h for i in range(n)] for h,r in
             ((.93,-.03),(1.56,.19),(1.73,.61),(2.51,.71),(2.94,.91),(3.22,.51))],
            lambda j,i,p:(TEAL,TURQUOISE,BRONZE,AMBER,CREAM,WHITE)[j],STONE,'upper terrace')
    for h,radius,col in ((1.81,.64,AMBER),(2.38,.83,CREAM),(.93,.37,SUN)):
        g.tube([deck(i*tau/n,radius)+Y*h for i in range(n+1)],.19,col,METAL,5,'gilt piping')
    # On the visible side a pair of inlaid reins sweep down to the clasp.
    for side in SIDES:
        for dy in (0.,.79):
            path=[]
            for i in range(20):
                t=i/19
                a=.132+side*1.34*t
                h=-3.73+5.07*t**.59+1.33*sin(t*pi)+dy
                path.append(deck(a,1.11)+Y*h)
            g.tube(path,[.42-i*.011 for i in range(20)],AMBER if not dy else BUFF,METAL,6,'rein')
    with g.at(20.64,-2.66,2.86,pi/2):
        for r,depth,mat,col in ((2.72,.02,METAL,BRONZE),(2.37,.27,METAL,SUN),
                               (1.82,.41,STONE,NIGHT),(1.57,.72,CRYSTAL,TURQUOISE_LIT)):
            g.disk((0,0,depth),Z,r,r,.46,col,mat,'tourmaline brooch',8)
        for i in range(8):
            a=tau*i/8
            g.disk((2.38*cos(a),2.38*sin(a),.42),Z,.32,.32,.31,SUN,METAL,'stud',6)
    # Open cream rails around the two gardens, clear of the flight-facing arcade.
    for start,end,pieces in ((.34,1.55,5),(1.69,3.71,8),(3.83,5.32,6)):
        angles=[start+(end-start)*i/pieces for i in range(pieces+1)]
        for a in angles:
            p=deck(a,-.88)
            g.roll(p.x,3.07,p.z,.34,2.49,CREAM,'marble post',STONE,5)
            g.disk(p+Y*5.62,Y,.48,.48,.45,SUN,METAL,'brass tip',6)
        for h,r,col in ((3.79,.18,SAND),(5.16,.25,WHITE)):
            g.tube([deck(a,-.88)+Y*h for a in angles],r,col,STONE,5,'open rail')
    g.tiers([(4.1,y,-4.57,w,d) for y,w,d in
             ((3.,11.76,14.57),(3.51,11.82,14.65),(3.57,11.06,13.76),
              (4.13,11.03,13.81),(4.21,10.32,13.11),(4.62,10.29,13.13))],26,
            [SAND,CREAM,BUFF,WHITE,BRONZE,WHITE],detail='tiered steps')


FORECOURT = [(6.92,-15.23),(10.46,-11.54),(12.33,-7.31),(12.68,-2.53),
             (11.21,1.94),(7.48,5.67),(2.86,5.38),(.31,.12),(-.04,-5.04),
             (1.03,-10.38),(2.83,-15.27)]


def arch(g,span):
    # Fan stones meet a tiny hanging point below the garden cornice.
    r=span*.5
    for s in SIDES:
        rings=[]
        for i in range(9):
            t=i/8
            x=r*(1.-t*t)
            y=9.54+3.12*t+.38*t**6
            edge=x*s
            rings.append([(edge,y,-.51),(edge,y,.51),(edge,14.08,.51),
                          (edge,14.08,-.51)])
        g.piece(rings,lambda j,i,p: CREAM if i<2 else WHITE,STONE,'pointed vault')
        g.tube([(s*r*(1.-t*t),9.59+3.12*t+.38*t**6,.53)
                for t in (i/8 for i in range(9))],.14,AMBER,METAL,5,'gilt archivolt')
    g.disk((0,13.46,.56),Z,.39,.58,.21,TURQUOISE,CRYSTAL,'keystone',6)
    for h in (5.03,6.38):
        g.block(0,h,.11,span,.21,.37,CREAM,'balcony rail')
    for i in range(1,5):
        x=span*(i/5-.5)
        g.block(x,5.69,.11,.16,1.37,.21,SAND,'baluster')


def loggia(g):
    for i,(x,z) in enumerate(FORECOURT):
        g.tiers([(x,h,z,r,r) for h,r in
                 ((4.18,.72),(4.97,.72),(5.38,.53),(5.64,.44),(9.16,.39),
                  (9.58,.51),(9.87,.61),(10.14,.66))],8,
                [BRONZE,CREAM,BUFF,WHITE,CREAM,AMBER,BRONZE,WHITE],detail='fluted column')
        g.roll(x,9.48,z,.67,.31,AMBER,'impost',METAL,8)
        g.roll(x,5.11,z,.68,.23,AMBER,'collar',METAL,8)
        x1,z1=FORECOURT[(i+1)%len(FORECOURT)]
        v=V((x1-x,0,z1-z))
        with g.at((x+x1)*.5,0,(z+z1)*.5,atan2(v.z,-v.x)):
            arch(g,v.length)
    def border(k,h):
        return [V((5.71+(x-5.71)*k,h,-4.68+(z+4.68)*k)) for x,z in FORECOURT]
    g.piece([border(k,h) for k,h in ((1.046,13.93),(1.081,14.11),(1.076,14.49),
                                     (1.114,14.68),(1.126,14.88),(1.082,15.27))],
            lambda j,i,p: (SAND,AMBER,CREAM,BRONZE,SUN,MOSS)[j],STONE,'roof garden')
    points=border(1.11,14.41)
    g.tube(points+[points[0]],.16,AMBER,METAL,6,'crown molding')
    for i in (0,2,4,6,9):
        x,z=FORECOURT[i]
        g.roll(x,13.88,z,.91,.36,BUFF,'capital',STONE,7)


def crown(g,p,r,shade,depth=1.):
    x,y,z=p
    g.tiers([(x+dx*r,y+dy*r*depth,z+h*r,w*r,d*r)
             for dx,dy,h,w,d in ((0,-.49,0,.42,.48),(.07,-.19,-.01,.98,.91),
                                  (-.03,.29,.09,.92,.79),(.11,.66,0,.42,.43))],7,
            canopy_tones(shade),GROVE,'scalloped crown',phase=z*.53,rough=.19)


def canopy_tones(shade):
    # A cool underside keeps the pink canopy clear of the white steps.
    return [tone(shade,.3),tone(shade,.63),shade,blend(shade,CREAM,.26)]


def rose(g,p,k,shade):
    x,y,z=p
    g.tiers([(x,y-.33*k,z,k*.39,k*.44),(x,y+.08*k,z,k,.95*k),(x,y+.61*k,z,k*.58,k*.57)],
            6,[BERRY,shade,BLOSSOM],GROVE,'rose flower',phase=y,rough=.118)
    g.disk(p+V((k*.74,k*.21,.01)),X+Y*.54,k*.38,k*.32,k*.27,SUN,METAL,'stamen',5)


def tree(g,kind):
    cherry=kind=='rose'
    trunk=[(0,-1.,0),(-.17,1.71,.13),(.62,4.21,.82),(.22,6.51,.39),
           (-.71,8.16,-.52),(-1.36,10.46,.16),(-.81,12.33,.46)]
    g.tube(trunk,[1.55,1.11,.91,.78,.58,.46,.18],BARK,STONE,8,'tree')
    for i in range(6):
        a=tau*i/6
        v=V((sin(a),0,cos(a)))
        g.tube([Y*2.28,v*1.17+Y*.54,v*2.46-Y*.17],[.66,.46,.09],
               CEDAR,STONE,5,'root')
    for i in range(7):
        # Umbrella-shaped maritime pines have much flatter and wider heads.
        a=i*2.387+1.2
        ahead=V((sin(a),0,cos(a)))
        across=ahead.cross(Y)
        length=(4.9 if cherry else 5.39)-.36*i
        start=V(trunk[2+i//2])
        end=ahead*length+Y*(9.51+i*.91)+(V((.46,0,.35)) if cherry else V((0,0,-.47)))
        mid=start.lerp(end,.48)-Y*1.43+.28*across
        g.tube([start,mid,mid.lerp(end,.64)+across*.21,end],
               [.69,.52,.37,.17],CEDAR if cherry else BARK,STONE,7,'bough')
        for s in SIDES:
            twig=end+across*s*1.64+Y*(.51+.64*cos(2.31*i+s))
            g.tube([mid,end-Y*.46+across*s*1.11,twig],[.34,.22,.09],BARK,STONE,5,'branch')
        for j in range(4):
            delta=(j-1.5)*1.05
            p=end+across*delta+ahead*(.88*sin(1.43*j)) +Y*(.54*cos(3.71*i+1.36*j))
            size=(2.69 if cherry else 2.81)-.28*abs(delta)
            palette=(ROSE,'f967a8','ffc1d5','ef739b') if cherry else (MOSS,BUSH,LEAF,'539c32')
            crown(g,p,size,palette[(i+j)%4],.91 if cherry else .57)
            if cherry and j%2:
                for k in range(2):
                    offset=V((size*.69,.26*k*size,(-1+2*k)*size*.47))
                    rose(g,p+offset,.51+.14*k,BLOSSOM if k else ROSE)
            elif kind=='citrus' and j%2:
                g.disk(p+V((.76*size,-.28*size,.49*size)),X,.51,.56,.43,FIRE,STONE,'orange',6)


def trailing(g,p,direction,length,seed):
    # Alternating leaves turn around the cord, ending in a wisteria raceme.
    path=[]
    for j in range(8):
        t=j/7
        path.append(p+direction*(.31+.96*sin(t*pi*.79))-Y*t*length+
                    direction.cross(Y)*(.49*sin(seed+7*t)))
    g.tube(path,[.22-j*.019 for j in range(8)],MOSS,GROVE,4,'creeper')
    for j in range(6):
        v=direction.cross(Y)*(-1 if j%2 else 1)
        tip=path[j]+v*(.88-.085*j)+direction*.34-Y*.58
        g.tube([path[j],path[j].lerp(tip,.43)+Y*.17,tip],[.07,.41-j*.029,.055],
               LEAF if j%2 else BUSH,GROVE,4,'leaves',wide=1.31)
    for j in range(3):
        pp=path[j+5]+direction*.22
        size=.61-j*.13
        g.tiers([(pp.x,pp.y+size*h,pp.z,r*size,r*size)
                 for h,r in ((.39,.22),(.07,.94),(-.74,.61))],5,
                ['ae91ff','aa6dd6','6838bc'] if seed%2 else [BLOSSOM,ROSE,BERRY],
                GROVE,'draped blossoms',rough=.12)


def planter(g):
    # The colour of the front garden alternates between fruit trees and roses.
    with g.at(6.13,3.26,12.23,.32,1.14):
        tree(g,'rose')
    with g.at(-3.6,3.21,10.83,2.41,1.22):
        tree(g,'pine')
    with g.at(-7.86,3.21,-11.84,.17,.81):
        tree(g,'citrus')
    for i,(x,z) in enumerate(FORECOURT):
        x1,z1=FORECOURT[(i+1)%len(FORECOURT)]
        for j in range(3):
            t=(j+.5)/3
            p=V((x*(1-t)+x1*t,15.58+.36*sin(i*2.54+j*.46),z*(1-t)+z1*t))
            crown(g,p,1.41+.27*sin(i+j*2.35),(MOSS,BUSH,LEAF)[(i+j)%3])
            # Keep the upper flowers vivid but small next to the feather.
            g.disk(p+V((.46,.76,.19)),Y+X*.34,.57,.56,.6,
                   (FIRE,AMBER,ROSE,BLOSSOM)[(i+j)%4],STONE,'flowers',5)
        if i in (0,1,3,4,5,8):
            outward=V((x-5.72,0,z+4.68)).normalized()
            plant=V((x,15.48,z))+outward*1.4
            trailing(g,plant,outward,3.5+.91*cos(i),i)
    for i in range(21):
        a=.31*i-.89
        p=deck(a,-1.64)+Y*3.43
        crown(g,p,1.58+.3*sin(a*8),BUSH if i%2 else LEAF)
        g.disk(p+Y*1.07,Y,.51,.46,.55,(ROSE,WHITE,AMBER,BLOSSOM)[i%4],
               STONE,'garden flowers',5)
    for i,a in enumerate((-.92,-.61,-.31,.49,.67,.88,1.19,2.36,3.2,4.11)):
        out=V((cos(a),0.,sin(a)))
        trailing(g,deck(a,.47)+Y*3.69,out,3.78+.58*sin(i*4.78),i)


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g=Mason('Featherwind • travelling conservatory')
    blanket(g)
    loggia(g)
    planter(g)
    spar(g)
    sail(g)
    obj=g.finish([material('Ivory, cedar and dyed leather',.72),
                  material('Antique gilding',.37,.35),
                  material('Tide jewel',.19,.04,(.026,.35,.36)),
                  material('Stitched linen and feather paint',.72),
                  material('Cloud topiary',.79)],release_geometry=True)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    path=ART/'garden.glb'
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'garden.blend'))=={'FINISHED'}
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts),
           'min':list(map(min,zip(*xyz))),'max':list(map(max,zip(*xyz)))}
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print('Conservatory',stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    assert stats['triangles']<=50000
    print('PASS travelling conservatory',flush=True)


if __name__=='__main__':
    build()
