"""Swallow Gorge. Sculpted verge details and the warden's lateen boat.
The model axes are Godot metres (+Y up). Felucca bows face +Z. The swallow
flies toward -Z. Bougainvillea trails down the +Z side of a parapet.
Run with tools/world_tour_blender.ps1 -Model falls_grove.
"""
from math import pi, tau, cos, sin
from pathlib import Path
from random import Random
import json
import sys

import bpy
from mathutils import Vector as V
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_scarps import ROOT, Sculpture, paint
from forest_woods import timber, radial, dyes, frond, fit, audit

OUT = ROOT / 'godot/art/falls'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/falls_grove'
R = Random(218391)
j = R.uniform
X, Y, Z = V((1,0,0)), V((0,1,0)), V((0,0,1))
BARK = dyes('3D2232','74402E','BE7140','E5AA63')
CYPRESS = dyes('112935','103933','155344','54832B','BCC845')
GOLDEN = dyes('1B3842','235134','6C8C26','C2B632','F9DF69')
OLIVE = dyes('193C43','225646','498043','A5B437','F4D569')
ROSE = dyes('950B32','DD1641','FC165A','FF4974','FF951B')
MAGENTA = dyes('770947','BB0660','E4117D','FF5699','FFC044')
BLOOM = dyes('E26B21','FFBB37','FFF1C1','FFF8D9','F6C535')
BLACK, LAPIS, AZURE, TEAL, WAVE = dyes('172236','1B439B','196DE5','0E547C','0D9AA7')
ASH, PEARL, BONE, SAFFRON, ORANGE = dyes('B69370','FFEDCB','FFF6DC','FFCE4C','FF631C')
DARK, OAK, WOOD, COPPER, GILT, SUN = dyes('392330','6E3225','A85428','D17226','F29E24','FFE592')


def face(s, points, color):
    ids = [s.point(*p,color) for p in points]
    for k in range(2,len(ids)):
        s.faces.append((ids[0],ids[k-1],ids[k]))


def course(s, path, widths, color, count=6):
    """Closed, tapering sections for carving, spars, cords and painted lines."""
    points = list(map(V,path))
    axis = Y.copy()
    last = None
    for i,p in enumerate(points):
        line = (points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
        axis = axis-line*axis.dot(line)
        if axis.length_squared < .01:
            axis = line.orthogonal()
        axis.normalize()
        normal = line.cross(axis)
        w = widths[i] if isinstance(widths,list) else widths
        col = color[i] if isinstance(color,list) else color
        ring = []
        for k in range(count):
            a = tau*k/count
            ring.append(s.point(*(p+w*(cos(a)*axis+sin(a)*normal)),paint(col,.9+.15*cos(a))))
        if i:
            s.band(last,ring)
        else:
            s.cap(ring[::-1],s.point(*p,col))
        last = ring
    s.cap(last,s.point(*points[-1],col))


def cypress(s):
    timber(s,[(0,-.9,0,.9),(.18,1.,0,.85),(-.12,4.,.5,.55),(.1,12.,-.14,.24)],7,BARK)
    # Flame-like ascending curls, tapering on the exposed windward side.
    for k,(mid,r,reach) in enumerate([(6,3.1,8.),(10.,3.,9.2),(14.5,2.55,10.),
                                       (18.9,1.81,9.6),(23.,1.2,7.7)]):
        a = k*2.51
        frond(s,radial(a,.33,mid),r,reach,CYPRESS,8,4,.09)
        if k<4:
            for az in (a,):
                p = radial(az,r*.89,mid)
                timber(s,[(*(p-Y*1.65),.26), (*(p+Y*.86),.85),
                          (*(p*1.06+Y*2.24),.67), (*(p+Y*4.21),.065)],4,CYPRESS)


def olive(s):
    timber(s,[(0,-1.,0,2.05),(.33,.4,-.3,1.55),(.21,2.,-.41,1.45),
              (-.71,3.46,-.05,1.03),(-1.06,5.5,.69,1.01),
              (.22,7.7,.7,1.17),(1.81,9.6,.5,.94),(2.12,12.,.22,.61),
              (.94,14.1,1.1,.36),(.27,16.,1.42,.24)],9,BARK,.39,.34)
    frond(s,(.55,16.95,1.14),4.5,4.,GOLDEN,9,4)
    for i,(a,d,h) in enumerate([(0.,7.3,11.6),(1.,5.7,14.3),(1.92,8.,11.9),
                                (3.36,7.27,10.2),(4.13,5.42,14.03),(5.42,6.04,13.)]):
        p = radial(a,d,h)
        q = radial(a-.27,d*.62,h-1.72)
        o = V((-.83,5.18,.43)) if i%2 else V((.31,8.,.53))
        timber(s,[(*o,.91), (*o.lerp(q,.54),.77), (*q,.54), (*p,.13)],5,BARK,.24,.32)
        f = q+radial(a+.93,3.11,1.2)
        timber(s,[(*q,.4),(*f,.12)],4,BARK)
        frond(s,p,4.53,4.71,OLIVE if i%3==0 else GOLDEN,7)
        frond(s,f,3.41,3.,OLIVE,5)
    for i in range(6):
        a = tau*i/6
        timber(s,[(.1,2.18,-.11,.61),(*radial(a+.21,1.58,.37),.55),
                  (*radial(a,3.28,-.12),.24)],4,BARK,.33)
        for turn in (a-.5,a+.48):
            start = radial(turn,2.65,.02)
            face(s,[start,start+radial(turn+.85,.64),start+radial(turn-.2,1.03,1.41)],OLIVE[3])


def blossom(s, center, axis, radius, colors, count=3):
    # Petals turn up around a folded throat, visible from below the wall.
    v = axis.orthogonal().normalized()
    w = axis.cross(v).normalized()
    center_id = s.point(*center,colors[4])
    phase=j(-.32,.32)
    for k in range(count):
        a = phase+tau*k/count
        front = v*cos(a)+w*sin(a)
        across = v*sin(a)-w*cos(a)
        p = center+axis*(.23*radius)+front*(.48*radius)
        l,r = [s.point(*(p+across*radius*t),colors[2]) for t in [-.4,.4]]
        tip = s.point(*(center+radius*(front+axis*j(.04,.5))),colors[3])
        s.faces.extend(((center_id,r,tip),(center_id,tip,l)))


def vine(s):
    # Broken coils along the lip and five descending sprays of different length.
    for k in range(5):
        x = -4.32+k*2.16
        top = V((x,j(.33,.68),.45))
        frond(s,top,1.95,2.5,OLIVE,6)
        for n in range(4):
            p=top+V((j(-1.42,1.42),j(.91,1.32),j(-.25,1.03)))
            blossom(s,p,V((j(-.3,.3),.65,.74)).normalized(),j(.78,1.),ROSE if k%2 else MAGENTA)
        previous = top
        count = (7,4,9,6,5)[k]
        anchor = [(x,.31,-1.42),(x,.63,.55)]
        for i in range(count):
            a = (i+1)/count
            p = V((x+.64*sin(k*2.81+i*1.86),-.93-i*1.82,.69+.34*cos(k+i*.82)))
            anchor.append(tuple(p))
            width = 1.22-.72*a
            for side in [-1.,1.]:
                q = previous.lerp(p,.68)+X*(side*width*.93)+Z*.18
                middle = p.lerp(q,.66)
                root = s.point(*previous,OLIVE[1])
                left = s.point(*(middle+V((-.35,-.37,.36))),OLIVE[2])
                mid = s.point(*(middle+Y*.35),OLIVE[3])
                end = s.point(*(q-Y*width*.88),CYPRESS[3])
                s.faces.extend(((root,left,mid),(end,mid,left)))
                if a<.93:
                    blossom(s,q+Z*.21,V((side*.4,-.34,.85)),
                            width*.81,MAGENTA if (i+k)%3 else ROSE)
            previous=p
        course(s,anchor,.115,CYPRESS[1],3)


def shard(s):
    shadow,umber,rust,tan,cream = dyes('542C43','903D35','BF593C','E18956','FFC478')
    # Hand-split fins with a warm stratum on the ledges.
    for x,z,w,d,h,tilt in [(-2,-1,4.5,4.,23,.42),(2.,-2.1,3.5,3.,19.,-.31),
                           (2.,2.5,5.,3.,11.,.22),(-5.,3.,3.1,2.55,7.3,.11)]:
        last=None
        for v,rad,c in [(-.12,1.,shadow),(.19,.99,umber),(.48,.87,rust),
                        (.53,.88,tan),(.56,.78,umber),(.91,.77,rust),(.99,.68,cream)]:
            row=[]
            for i,(u,t) in enumerate([(1,0),(.71,-.79),(-.54,-1.),(-1.,-.22),(-.91,.7),(.43,.88),(.87,.52)]):
                dx = w*(u*rad+tilt*v)
                y = h*v+.7*u+.47*t
                row.append(s.point(x+dx,y,z+t*d*rad+.6*v,paint(c,.78+.23*sin(i*1.77))))
            if last:
                s.band(last,row)
            else:
                s.cap(row[::-1],s.point(x,-h*.12,z,shadow))
            last=row
        s.cap(last,s.point(x+tilt*w,h,z+.6,tan))


def shrub(s):
    for k in range(5):
        p=radial(k*2.21,2.38 if k else 0.,(.99 if k else 2.31))
        frond(s,p,2.48,3.41,OLIVE,7,3,.22)
        for i in range(4):
            a = k*2.21+i*1.39
            q = p+radial(a,j(.92,1.91),j(1.21,1.65))
            blossom(s,q,(radial(a,.68,.72)).normalized(),j(.45,.73),BLOOM if k%2 else ROSE,4)


def tern(s):
    # A true breast and mantle section, with paired tapered sickle wings.
    last=None
    for z,height,w,h in [(-.84,.05,.025,.022),(-.66,.07,.126,.083),
                         (-.52,.083,.18,.18),(-.33,.021,.21,.199),
                         (-.062,.0,.24,.195),(.18,-.01,.191,.162),
                         (.51,.035,.143,.097),(.72,.07,.12,.05)]:
        row=[]
        for i in range(10):
            a=tau*i/10
            c = BONE if sin(a)<-.18 else (LAPIS if sin(a)>.28 else BLACK)
            if z<-.59: c = GILT if z<-.83 else BLACK
            if -.65<z<-.26 and sin(a)<-.33: c=ORANGE
            row.append(s.point(cos(a)*w,height+h*sin(a),z,c))
        if last:s.band(last,row)
        else:s.cap(row[::-1],s.point(0,height,z,GILT))
        last=row
    s.cap(last,s.point(0,.07,.72,BLACK))
    for side in (-1.,1.):
        course(s,[(side*.157,.127,-.52),(side*.197,.127,-.52)],[.042,.033],BLACK,4)
        sections=[]
        for span,y,lead,trail in [(.14,.04,-.29,.53),(.45,.19,-.42,.59),
                                  (.94,.38,-.49,.42),(1.51,.48,-.36,.26),
                                  (1.99,.47,-.092,.326),(2.41,.389,.284,.421),
                                  (2.5,.33,.445,.49)]:
            row=[]
            for k,(t,rise,c) in enumerate([(0.,0.,BLACK),(.21,.09,LAPIS),
                     (.43,.12,TEAL),(.66,.08,BLACK),(1.,0.,LAPIS),(.68,-.05,BLACK),(.28,-.04,BONE)]):
                row.append(s.point(span*side,y+rise*(1.-span*.35),lead+(trail-lead)*t,c))
            if side<0:row.reverse()
            if sections:s.band(sections[-1],row)
            sections.append(row)
        for i in range(5):
            u=.59+.29*i
            face(s,[(side*u,.12+.17*u,.41-.113*i),(side*(u+.63),.28+.03*i,.64-.033*i),
                    (side*(u+.42),.196+.14*u,.36-.045*i)],BLACK if i%2 else LAPIS)
        course(s,[(side*.05,.057,.46),(side*.124,.05,.71),(side*.253,.072,1.13),
                  (side*.49,.122,1.74)],[.138,.102,.068,.012],BLACK,4)
        face(s,[(side*.06,.11,.6),(side*.241,.10,1.16),(0,.09,.84)],TEAL)


def felucca(s):
    # Hand-faired stem and stern. The keel dips through the surface.
    def beam(z):
        return .115+3.36*max(0.,1.-(z/15.)**2)**.81
    def rim(z):
        return 1.51+.84*(z/15.)**2+.94*(z/15.)**8
    def hull(z,u):
        return V((u*beam(z),rim(z),z))
    for side in (-1.,1.):
        stations = [-15+30*i/26 for i in range(27)]
        curves=[]
        for width,height,c in [(.03,-2.64,DARK),(.63,-2.02,OAK),(.87,-1.39,WOOD),
                               (.947,-1.19,COPPER),(.944,-1.02,OAK),(.986,-.91,TEAL),
                               (.982,-.67,LAPIS),(.994,-.55,SUN),(.998,-.45,ORANGE),
                               (1.,-.28,GILT),(1.,-.14,TEAL),(1.,0.,WOOD),
                               (1.03,.12,GILT),(.93,.14,SUN),(.925,-.28,OAK)]:
            line=[]
            for z in stations:
                point=hull(z,side*width)
                taper=1.-.45*abs(z/15.)**4
                point.y+=height*taper
                line.append(s.point(*point,c))
            if curves:
                for k in range(26):
                    a,b=curves[-1][k:k+2]
                    d,e=line[k:k+2]
                    if side>0:s.faces.extend(((a,d,e),(a,e,b)))
                    else:s.faces.extend(((e,d,a),(b,e,a)))
            curves.append(line)
        for k in range(26):
            lo,hi=stations[k:k+2]
            for q in range(3):
                left,right=side*q*.31,side*(q+1)*.31
                pts=[hull(w,t)-Y*.24 for w,t in [(lo,left),(hi,left),(hi,right),(lo,right)]]
                face(s,pts if side>0 else pts[::-1],paint(WOOD,.86+.24*((k+q)%2)))
        # Raised sweep of the prow, stern carving, guard-rail and brass eyes.
        for end in (-1.,1.):
            path=[(end*side*.13,rim(end*15.)-1.31,end*15.),
                  (end*side*.11,rim(end*15.)+.25,end*15.),
                  (end*side*.105,rim(end*14.)+1.78,end*14.64),
                  (end*side*.08,rim(end*14.)+1.71,end*14.04)]
            course(s,path,[.23,.17,.149,.085],[DARK,WOOD,COPPER,SUN],8)
        for z in range(-12,13,3):
            p=hull(z,side*.968)
            course(s,[p,p+Y*.72],.086,WOOD,6)
        course(s,[hull(z,side*.968)+Y*.74 for z in range(-12,13)],.092,GILT,6)
        for z in (-11.4,-7.5,7.5,11.4):
            center=hull(z,side*1.01)-Y*.52
            line=X*side+Z*(.374*side*side*z/10.)
            course(s,[center+line*sc for sc in [-.12,.02,.16,.19,.276]],
                   [.37,.447,.38,.32,.181],[OAK,COPPER,SUN,LAPIS,AZURE],12)
    for z in (-10.,-7.7,-4.1,-.5,4.73,7.45,9.7):
        a=hull(z,-.94)
        b=hull(z,.94)
        course(s,[a+Y*.06,b+Y*.06],.252,ASH,5)

    # Swept lateen spar, with bronze collars, linen bindings and reef points.
    foot=V((0.,1.15,2.65))
    head=V((0.,16.35,2.54))
    course(s,[foot,foot+Y*.64,foot+Y*3.,head-Y*1.,head],[.41,.39,.275,.197,.15],
           [DARK,OAK,WOOD,COPPER,GILT],11)
    for y in (1.9,2.2,11.8,12.07,15.74):
        p=V((0.,y,2.635-.006*(y-1.15)))
        course(s,[p,p+Y*.19],.36 if y<7 else .258,PEARL if y<14 else SUN,9)
    low=V((.48,3.78,11.89))
    high=V((.48,23.8,-10.21))
    clew=V((1.04,5.69,-11.79))
    course(s,[low.lerp(high,n) for n in [-.02,.03,.56,.96,1.009]],
           [.138,.187,.18,.135,.1],[GILT,COPPER,WOOD,OAK,SUN],9)
    for side in (-1.,1.):
        for n,z in enumerate((-9.,-.9,5.7,10.4)):
            p=hull(z,.958*side)
            q=head-Y*(n*.52)
            course(s,[p,q.lerp(p,.57)-Y*.14,q],.037,ASH,4)
        for p in (clew,low):
            b=hull(p.z,.93*side)
            course(s,[p,b.lerp(p,.5)-Y*.17,b],.044,BONE,4)
    for k in range(11):
        t=(k+.52)/11
        course(s,[low.lerp(high,t),low.lerp(high,t+.011)],.212,PEARL,6)

    def cloth(u,v):
        p=low.lerp(high.lerp(clew,v),u)
        p.x+=2.14*sin(v*pi)*sin(u*pi)+.31*sin(u*pi)*v
        p.y+=.133*sin(u*3*pi)*v
        return p
    # The bands follow the curvature of the sewn panels.
    def dye(i,k):
        if i==21 or k in (0,15):return ORANGE
        if i==20 or k in (1,14):return SUN
        if i==19 or k in (2,13):return BONE
        if k==3 or i<5:return WAVE
        return paint(LAPIS if k%4 else AZURE,1.+.13*((i+1)%2))
    for i in range(22):
        u,v=i/22.,(i+1.)/22.
        for k in range(16):
            q,r=k/16.,(k+1.)/16.
            points=[cloth(u,q),cloth(v,q),cloth(v,r)]
            if i:points.append(cloth(u,r))
            face(s,points,dye(i,k))
    for v in (1.,):
        course(s,[cloth(k/20.,v) for k in range(21)],.047,PEARL,4)
    course(s,[cloth(1.,k/16.) for k in range(17)],.047,PEARL,4)

    # Inset swallow, wing stripes and streaming silk pennant in the port's livery.
    def embroidery(path,c,shift=.044):
        for side in (-1.,1.):
            points=[cloth(u,v)+X*(side*shift) for u,v in path]
            face(s,points,c)
    for side in (-1.,1.):
        embroidery([(.656,.48),(.635,.49+side*.11),(.73,.49+side*.23),
                    (.838,.49+side*.24),(.765,.49+side*.172)],BONE)
        embroidery([(.67,.49+side*.106),(.759,.49+side*.247),(.826,.49+side*.261)],SUN,.058)
        embroidery([(.72,.49),(.86,.49+side*.16),(.8,.49+side*.03)],BONE)
    embroidery([(.495,.496),(.586,.462),(.686,.435),(.79,.496),(.678,.569),(.587,.551)],BONE,.052)
    course(s,[high-Y*.42,high+Y*.21],.093,GILT,6)
    for i in range(14):
        def tip(k,v):
            a=k/14.
            return high+V((.43*sin(a*7),.14-.52*a-.88*v*(1.-a*.75),-3.77*a))
        for q,r,c in [(0.,.16,SUN),(.16,.84,ORANGE),(.84,1.,SUN)]:
            face(s,[tip(i,q),tip(i+1,q),tip(i+1,r),tip(i,r)],c)

    # Hemp coils, amphorae, a rudder and tied sail bundles break up the deck.
    for side in (-1.,1.):
        base=V((side*1.61,1.45,-5.83))
        for k in range(3):
            course(s,[base+radial(tau*i/16,.43+.134*k,.1+.022*k) for i in range(17)],.061,ASH,4)
        for z in (-3.14,6.31):
            p=hull(z,side*.61)
            course(s,[p+Y*h for h in [-.27,.01,.62,.93,1.04,1.21,1.3,1.35]],
                   [.27,.41,.56,.45,.238,.216,.28,.23],
                   [OAK,ORANGE,COPPER,ORANGE,PEARL,TEAL,GILT,BLACK],9)
            for t in (-1.,1.):
                course(s,[p+V((0,h,t*w)) for h,w in [(.76,.44),(.92,.63),(1.11,.59),(1.19,.23)]],.059,GILT,4)
        p=hull(-7.,side*.69)+Y*.32
        course(s,[p,p+Z*3.63],.33,PEARL,8)
        for u in (.17,.77):
            course(s,[p+Z*u*3.63,p+Z*(u*3.63+.15)],.35,ASH,7)
    course(s,[(0,-.91,-14.93),(0,1.72,-14.81),(0,3.77,-13.21)],[.27,.17,.104],OAK,7)

def build():
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    reports={}
    for model,limit,radius,height in [(cypress,545,3.,26.),(olive,1230,12.,19.),
            (vine,1300,None,None),(shard,520,9.,23.),(tern,449,None,None),
            (shrub,420,5.,4.),(felucca,13000,None,None)]:
        name=model.__name__
        piece=Sculpture(name)
        model(piece)
        print('Carving',name,len(piece.faces))
        if radius:
            fit(piece,radius,height)
        else:
            coords=np.array(piece.vertices)
            if model==vine:
                coords[:,0]*=6./abs(coords[:,0]).max()
                coords[:,2]*=16./-coords[:,2].min()
            if model==felucca:
                coords[:,0]*=3.5/abs(coords[:,0]).max()
                coords[:,1]*=15./abs(coords[:,1]).max()
                coords[:,2]*=24./coords[:,2].max()
            radius=float(np.linalg.norm(coords[:,:2],axis=1).max())
            height=float(coords[:,2].max())
            piece.vertices=coords.tolist()
        obj=piece.finish()
        mat=obj.data.materials[0]
        mat.name='Swallow Court • '+name.title()
        mat.use_backface_culling=model in (cypress,shard)
        obj.data.color_attributes[0].name='Glaze'
        for node in mat.node_tree.nodes:
            if node.type=='VERTEX_COLOR':
                node.layer_name='Glaze'
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        dest=OUT/(name+'.glb')
        result=bpy.ops.export_scene.gltf(filepath=str(dest),export_format='GLB',
                use_selection=True,export_yup=True,export_cameras=False,export_lights=False)
        assert 'FINISHED' in result
        reports[name]=audit(dest,len(piece.faces),limit,radius,height)
        lo,hi=reports[name]['bounds']
        if model==tern:
            assert hi[0]-lo[0]==5. and hi[2]>1.7 and lo[2]<-.8
        elif model==vine:
            assert lo[1]<=-15.99 and hi[2]>1.1 and hi[0]-lo[0]>10.
        elif model==felucca:
            assert lo[1]<-.8 and hi[1]==24. and hi[2]-lo[2]>29.9 and hi[0]-lo[0]>6.9
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'falls_grove.blend'))
    (QA/'glb-audit.json').write_text(json.dumps(reports,indent=2),encoding='utf8')
    print('PASS', {name:stats['triangles'] for name,stats in reports.items()})

if __name__=='__main__':
    build()
