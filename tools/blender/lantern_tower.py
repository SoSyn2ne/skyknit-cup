"""Cloud bell pagoda, on the east ridge of Lantern City.

Build with tools/world_tour_blender.ps1 -Model lantern_tower.
Coordinates are Godot metres. +Z faces the canal, +Y is the vertical axis.
The opening in the fourth storey is also visible from the two flanks.
"""
import json
from math import cos, sin, pi, tau
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, V, X, Y, Z, bez, bpy, inspect, material, tone,
                          SLATE as PAINT, METAL, LIGHT as HANJI)
from tour_paint import painted_glb

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_tower'
A, B = cos(pi/8), sin(pi/8)
WOOD, RED, CORAL, DARK = '742337','b72332','ff5c39','361730'
INK, TILES, TEAL, JADE = '112345','204665','227d85','36be9d'
MINT, BLUE = 'b7ffe0','17479b'
CREAM, GOLD, WARM, COPPER = 'ffebaa','eea42b','ffc054','af5723'
STONE, SHALE, IVORY = 'b3afac','65667d','f2dca5'
BRASS, PATINA = 'a36a3a','387272'

# Floor, eave, wall radius, outer radius, roof crown, corner lift,
# convexity of the tiled pitch, inset of the centre of each eave.
LEVELS = (
    (13.,39.,38.,58.5,49.,5.7,1.52,.034),
    (47.,69.,34.,53.,80.,5.2,1.86,.045),
    (78.,101.,30.,50.,114.,6.4,1.66,.056),
    (119.,172.,26.,47.,188.,8.2,1.79,.075),
    (186.,205.,21.,39.,216.,4.6,1.48,.044),
    (214.,233.,17.,33.,251.,6.1,1.86,.089),
)


def radial(a):
    return V((sin(a),0,cos(a)))


def axis(k):
    n = radial(k*pi/4)
    return n,Y.cross(n)


def courses(g, profile, colours, detail, mat=PAINT, count=8, origin=None):
    p = V((0,0,0)) if origin is None else origin
    g.tiers([(p.x,p.y+y,p.z,r,r) for y,r in profile],count,colours,mat,
            detail,pi/count)


def block(g,p,right,normal,w,h,d,col,detail,mat=PAINT):
    x,y,z = right*w*.5,Y*h*.5,normal*d*.5
    g.piece([[p+dz+dx+dy for dx,dy in ((-x,-y),(x,-y),(x,y),(-x,y))]
             for dz in (-z,z)],col,mat,detail)


def beam(g,a,b,r,col,detail,mat=PAINT):
    g.tube([a,b],r,col,mat,4,detail)


def petal(g,base,tip,mid,width,keel,colour,rim,name,mat=PAINT):
    # Eight triangles with a raised crest. Both faces remain solid at grazing angles.
    g.parts[name] += 1
    start = len(g.vertices)
    for p,c in ((base,colour),(tip,rim),(mid+width,colour),(mid+keel,rim),
                (mid-width,colour),(mid-keel,rim)):
        g.vertices.append((p.x,-p.z,p.y))
        g.pigment.append((*tone(c,1.),1.))
    for i in range(2,6):
        j = i+1 if i<5 else 2
        g.faces.extend(((start,start+i,start+j),(start+1,start+j,start+i)))
        g.materials.extend(((mat,False),(mat,False)))


def flower(g,p,n,u,v,r,col,glazed=False):
    """Eight broad leaves like painted lotus panels on the bracket ends."""
    for k in range(8):
        a = k*pi/4
        d,t = u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)
        petal(g,p+n*r*.044,p+r*d,p+d*r*.55+n*r*.065,t*r*.218,n*r*.121,
              col if k%2 else CORAL,CREAM,'lotus relief',METAL if glazed else PAINT)
    g.disk(p+n*(.17*r),n,r*.278,r*.278,r*.16,WARM,METAL,'lotus heart',7)


def chime(g,tip,n):
    u = Y.cross(n)
    # Bronze cup, clapper and a pierced wind catcher shaped like a carp.
    beam(g,tip,tip-Y*2.65,.112,GOLD,'bell cord',METAL)
    courses(g,[(-2.2,.255),(-2.65,.83),(-3.88,1.04),(-4.28,1.49),(-4.45,1.5)],
            [WARM,BRASS,PATINA,GOLD,WARM],'eave bell',METAL,9,tip)
    beam(g,tip-Y*4.23,tip-Y*7.42,.107,GOLD,'gong string',METAL)
    g.disk(tip-Y*4.72,Y,.37,.37,.52,WARM,METAL,'clapper',6)
    c = tip-Y*7.97
    petal(g,c-u*1.46,c+u*1.32,c,Y*.778,n*.273,TEAL,MINT,'carp vane',METAL)
    for s in (-1,1):
        petal(g,c+u*1.04,c+u*2.11+Y*(.886*s),c+u*1.6+Y*(.34*s),Y*.32,n*.17,
              WARM,GOLD,'carp tail',METAL)
    g.disk(c-u*.59+n*.23,n,.166,.166,.133,CREAM,METAL,'carp eye',5)


def lion(g,p,n):
    """A crouching, horned roof guardian with a tawny brow and coiled tail."""
    u = Y.cross(n)
    def local(x,y,z):
        return p+u*x+Y*y+n*z

    def shape(profile,cols,name):
        rings = [[local(x*cos(tau*i/7),y,z+d*sin(tau*i/7)) for i in range(7)]
                 for y,z,x,d in profile]
        g.piece(rings,lambda j,i,q:cols[j],METAL,name)

    shape([(0.,-.51,.64,1.19),(.32,-.68,1.32,2.13),(.6,-.69,1.48,2.37),
           (1.41,-.54,1.28,2.03),(2.4,-.06,.89,1.16)],
          [INK,GOLD,TEAL,PATINA,BRASS],'lion haunches')
    shape([(1.47,.41,.65,.82),(2.24,.76,1.21,1.08),(2.93,.81,1.51,1.21),
           (3.57,.52,1.04,.91),(3.83,.53,.56,.59)],
          [BRASS,TEAL,JADE,PATINA,GOLD],'lion mask')
    g.disk(local(0,2.48,1.75),n,.91,.53,.71,BRASS,METAL,'lion snout',7)
    g.disk(local(0,2.67,2.31),n,.49,.23,.267,INK,METAL,'lion nose',6)
    for s in (-1,1):
        paw = local(.785*s,.53,1.11)
        g.tube([paw,paw+Y*.54,local(.825*s,2.25,.483)],
               [.536,.385,.51],PATINA,METAL,5,'lion shins')
        g.disk(paw-Y*.18,n,.55,.48,.81,GOLD,METAL,'lion paws',6)
        g.disk(local(.635*s,3.,1.835),n,.275,.244,.17,CREAM,HANJI,'lion eyes',5)
        for a,b in [((.201,3.087,1.87),(1.44,3.62,1.044)),
                    ((.856,3.47,.59),(1.42,4.4,.07))]:
            va,vb = local(a[0]*s,a[1],a[2]),local(b[0]*s,b[1],b[2])
            petal(g,va,vb,(va+vb)*.5,Y*.254,n*.232,GOLD,CREAM,'lion flame',METAL)
        mane = [local(x*s,y,z) for x,y,z in [(1.,3.2,.54),(1.62,2.7,.55),
                (1.59,2.18,.53),(1.34,1.93,.52),(1.17,2.25,.53)]]
        g.tube(mane,[.3,.38,.36,.285,.089],GOLD,METAL,5,'mane curl')
    g.tube([local(0,y,z) for y,z in [(1.,-2.),(1.67,-3.12),(2.6,-3.71),(3.43,-3.41),
            (3.8,-2.59),(3.19,-2.06),(2.61,-2.37)]],
           [.39,.31,.27,.41,.49,.48,.19],WARM,METAL,6,'lion tail')


def roof(g,k):
    low,eave,wall,outer,top,flare,power,inset = LEVELS[k]
    start = wall-6. if k<5 else 4.27
    for i in range(8):
        n,u = axis(i)
        corner = radial(i*pi/4+pi/8)
        def point(s,t):
            # Radius is pinched along the edge then drawn into a raised corner.
            r = start+(outer-start)*t
            bend = t*t*((1.-s*s)*inset)
            y = eave+(top-eave)*(1.-t)**power + flare*(s*s)*t**2.55
            return n*(r*A*(1.-bend))+u*(r*s*B)+Y*y

        for j in range(8):
            a,b = j*.25-1.,(j+1)*.25-1.
            rows = []
            for step in range(7):
                t = step/6
                l,r = point(a,t),point(b,t)
                thick = Y*(1.22+.7*t)
                rows.append([l,r,r-thick,l-thick])
            g.piece(rows,lambda h,f,p: (TILES if (i+j+k)%3 else INK) if f<2 else TEAL,
                    PAINT,'glazed courses')
            if j>0:
                stem = [point(a,h/6)+Y*.104 for h in range(7)]
                g.tube(stem,[.257,.315,.343,.38,.44,.521,.574],
                       TEAL if (i+j)%3 else '4395a3',PAINT,4,'convex roof tile')
                g.disk(stem[-1],n,.49,.49,.228,JADE,PAINT,'end tile',4)
        for depth,r,col in ((.65,.55,TEAL),(1.617,.36,GOLD)):
            g.tube([point(h*.25-1.,1.)+n*.06-Y*depth for h in range(9)],
                   r,col,PAINT,4,'curved fascia')
        hip = [point(1.,h/7)+Y*.343 for h in range(8)]
        g.tube(hip,[.716,.766,.816,.91,.996,1.17,1.25,1.35],
               TEAL,PAINT,6,'raised hip')
        g.tube([p+Y*.808 for p in hip],.318,WARM,METAL,5,'ridge gilding')
        tip = hip[-1]
        g.tube([tip-corner*1.16,tip+Y*.7,tip+corner*.72+Y*1.7,tip+corner*.86+Y*3.31],
               [1.15,1.26,.835,.171],JADE,METAL,5,'acroterion')
        if k in (1,3,5):
            chime(g,tip-Y*1.61,corner)
        if k==3 or (k==5 and i%2==0):
            lion(g,hip[-2]+Y*.52,corner)
        # Fan brackets step outwards under the soffit.
        for j in (-.78,0.,.78):
            root = n*(wall*A)+u*(j*wall*B)+Y*(eave-5.3)
            peak = point(j,.84)-Y*1.9
            for inset2,col in ((0.,RED),(.88,JADE),(1.69,GOLD)):
                beam(g,root+Y*inset2,peak+Y*(inset2*.29)-n*inset2,
                     .791 if inset2<1. else .43,col,'interlocking corbel')


def paper_lantern(g,top,size):
    # Folded hanji cylinder between lacquered caps. A split silk tassel hangs below.
    profiles = [(0.,.33),(-.36,1.33),(-.71,1.19),(-1.09,1.78),(-2.17,2.01),
                (-3.43,1.72),(-3.76,1.04),(-4.08,1.25),(-4.29,.74)]
    for s,e,m,c in [(0,3,PAINT,[GOLD,WOOD,RED]),(2,7,HANJI,[CORAL,WARM,CREAM,WARM,CORAL]),
                    (6,9,METAL,[RED,COPPER,GOLD])]:
        courses(g,[(y*size,r*size) for y,r in profiles[s:e]],c,'silk lamp',m,8,top)
    for j in range(4):
        d = radial(j*pi/2+pi/8)
        g.tube([top+Y*(y*size)+d*(r*size) for y,r in profiles[2:7]],
               .085*size,WOOD,PAINT,4,'lamp seam')
    g.tube([top-Y*(h*size) for h in (4.11,4.71,5.34,7.06)],
           [size*r for r in (.22,.35,.29,.54)],RED,PAINT,5,'lamp tassel')


def foundation(g):
    courses(g,[(-29.,49.),(-2.,48.),(.41,48.),(1.,46.66),(1.6,45.33),
               (2.7,45.33),(3.3,44.),(9.37,43.66),(10.8,44.),(11.,46.),
               (11.57,46.3),(12.36,46.3),(13.,45.64)],
            [INK,SHALE,STONE,IVORY,SHALE,STONE,SHALE,STONE,IVORY,SHALE,STONE,IVORY,STONE],
            'octagonal moonstone embankment')
    for i in range(8):
        n,u = axis(i)
        if i:
            for x in (-10.,0.,10.):
                p = n*40.88+u*x+Y*6.61
                block(g,p,u,n,9.,6.,.78,IVORY,'recessed panel')
                block(g,p+n*.35,u,n,8.06,4.98,.523,SHALE,'lotus cartouche')
                flower(g,p+n*.84,n,u,Y,2.31,IVORY)
        for x in (-13.,13.):
            p = n*40.46+u*x
            block(g,p+Y*6.25,u,n,2.,8.86,2.3,STONE,'fluted buttress')
    # Asymmetric approach from the canal steps, with a carved lamp at each side.
    for i in range(18):
        d = 58.67-i
        h = (i+1)*13./18
        block(g,Y*(h*.5)+Z*d,X,Z,20.7,h,1.112,IVORY if i%3 else STONE,'stair tread')
    for side in (-1,1):
        a = V((side*11.,.34,58.894))
        b = V((side*11.,13.89,41.))
        beam(g,a,b,1.33,IVORY,'stair stringer')
        beam(g,a+Y*2.66,b+Y*2.66,.45,STONE,'handrail')
        for j in range(7):
            p = a.lerp(b,j/6)
            beam(g,p,p+Y*3.,.51,STONE,'baluster')
            g.disk(p+Y*3.,Y,.63,.63,.93,IVORY,PAINT,'peach knop',6)
        p = V((side*14.93,0.,53.21))
        courses(g,[(0.,3.32),(.73,3.28),(1.45,2.42),(2.35,1.06),(6.83,1.39),
                   (7.46,2.77),(7.82,2.82),(8.07,2.37)],
                [SHALE,STONE,IVORY,STONE,STONE,IVORY,IVORY,GOLD],'stone lantern foot',
                PAINT,8,p)
        courses(g,[(8.,1.77),(12.,1.77)],CREAM,'stone lantern glow',HANJI,8,p)
        for j in range(8):
            q = p+radial((j+.5)*pi/4)*1.81
            beam(g,q+Y*8.,q+Y*12.,.278,STONE,'lantern grille')
        courses(g,[(12.,2.),(12.47,3.56),(13.,2.31),(14.6,.61),(15.16,.86),(16.,.04)],
                [STONE,IVORY,STONE,IVORY,STONE,GOLD],'sculpted lantern cap',PAINT,8,p)


def screens(g,k):
    low,high,w = LEVELS[k][:3]
    courses(g,[(low-3.,w-.45),(low-1.46,w+2.),(low-.37,w+2.7),
               (low+.37,w+2.39),(low+.98,w),(low+1.71,w),
               (high-4.,w),(high-1.,w+1.),(high+.62,w)],
            [WOOD,RED,TEAL,WARM,RED,WOOD,DARK,TEAL,GOLD],'storey drum')
    bottom,top = low+1.67,high-6.39
    mid = (top+bottom)*.5
    height = top-bottom
    half = w*B-.878
    for j in range(8):
        n,u = axis(j)
        p = n*(w*A+.26)
        paper = CREAM if (j+k)%3 else WARM
        block(g,p+Y*mid,u,n,half*2.,height,.44,paper,'amber paper',HANJI)
        for s in (-1.,-.64,-.295,.295,.64,1.):
            block(g,p+Y*mid+n*.389+u*(s*half),u,n,.38 if abs(s)<.9 else .81,
                  height+.31,.42,WOOD,'window mullion')
        for h in (bottom,bottom+.191*height,bottom+.27*height,top-1.46,top):
            block(g,p+Y*h+n*.49,u,n,half*2.,.625 if h in (bottom,top) else .28,.36,
                  WOOD,'lattice transom')
        c = p+n*.63+Y*(mid+.087*height)
        # Clipped diamond at the centre of the paper screen.
        corners = [c+u*(.29*half),c+Y*(height*.246),c-u*(.29*half),c-Y*(height*.246)]
        for a,b in zip(corners,corners[1:]+corners[:1]):
            beam(g,a,b,.224,WOOD,'lattice diamond')
        block(g,p+Y*(high-4.28),u,n,w*B*2.,3.98,1.74,BLUE,'dancheong fascia')
        block(g,p+Y*(high-6.16)+n*.73,u,n,w*B*2.,.51,.94,JADE,'edge line')
        flower(g,p+Y*(high-4.12)+n*1.06,n,u,Y,1.92,RED)
        post = radial(j*pi/4+pi/8)*(w+.23)
        courses(g,[(low,1.68),(low+1.,1.77),(low+1.38,1.27),
                   (high-6.,1.16),(high-5.19,1.33),(high-4.97,1.62),(high-.41,1.66)],
                [TEAL,GOLD,RED,RED,JADE,GOLD,RED],'vermillion post',PAINT,8,post)
        railing = n*((w+2.)*A)+Y*(low+.21)
        for h in (.52,2.72):
            block(g,railing+Y*h,u,n,(w+2.)*B*2.,.39,.55,
                  GOLD if h>1. else TEAL,'gallery rail')
        for pos in (-.96,-.343,.343,.96):
            beam(g,railing+u*(pos*half),railing+u*(pos*half)+Y*3.06,.34,TEAL,'gallery post')


def dragon_hook(g,base,n):
    """Cast twin dragon handles on the crown of the bell."""
    u = Y.cross(n)
    def point(x,y,z):
        return base+u*x+Y*y+n*z
    spine = [point(0,y,z) for y,z in [(0.,6.56),(.68,5.89),(2.74,4.67),
            (5.97,2.26),(6.11,.21),(5.77,-1.57),(4.11,-2.31),(2.09,-1.37),(.81,-.64)]]
    g.tube(spine,[1.29,1.14,.96,.759,.663,.634,.86,.725,.98],
           COPPER,METAL,8,'dragon handle')
    for i in range(1,len(spine)-1):
        p = spine[i]
        outward = (p-(base+Y*2.4)).normalized()
        petal(g,p,p+outward*1.578,p+outward*.877,u*.66,outward.cross(u)*.53,
              BRASS,GOLD,'dragon crest',METAL)
    for s in (-1,1):
        g.disk(point(s*.849,1.012,5.812),s*u,.37,.337,.382,GOLD,METAL,'dragon eye',7)
        g.tube([point(x*s,y,z) for x,y,z in [(.857,.82,6.32),(1.675,1.012,6.9),
               (1.811,1.672,6.27),(1.42,1.711,6.032)]],
               [.228,.173,.159,.086],GOLD,METAL,5,'dragon moustache')


def phoenix(g,p,n,u,sign):
    # The pair of birds between the four strike plates are raised on the metal.
    side = u*sign
    def local(x,y,z):
        return p+side*x+Y*y+n*(z-x*x*.045)
    spine = [local(x,y,z) for x,y,z in [(1.392,1.41,.55),(2.042,2.138,.58),
             (2.649,1.52,.659),(2.17,.45,.719),(2.94,-.56,.824),
             (4.28,-1.31,.91),(4.41,-2.69,1.04),(3.42,-3.55,1.16),(2.58,-2.92,1.14)]]
    g.tube(spine,[.302,.386,.236,.382,.779,.398,.221,.19,.093],GOLD,METAL,6,'bronze phoenix')
    for j in range(6):
        a = local(2.447,-.532,.822)
        b = local(1.78+.651*j,3.21+.711*sin(.65*j)-.211*j,.32)
        d = (b-a).normalized()
        petal(g,a,b,(a+b)*.5+Y*.266+n*.489,d.cross(n)*.289,n*.124,
              COPPER,CREAM,'pinion',METAL)
    g.disk(spine[1]+n*.338,n,.139,.139,.106,CREAM,HANJI,'phoenix eye',6)


def bronze(g):
    # Start inside the hollow. The flared lip is visible from below on approach.
    profile = [(153.,5.92),(150.,8.33),(143.,9.05),(136.,9.94),(132.,11.27),
               (131.,11.79),(131.,12.682),(131.49,12.961),(132.338,12.83),
               (133.186,12.124),(136.,11.583),(140.,11.06),(145.,10.58),
               (152.,9.98),(155.,9.526),(157.46,8.905),(159.,7.795),(159.51,5.66),(159.84,3.41)]
    courses(g,profile,[DARK,INK,WOOD,COPPER,BRASS,GOLD,WARM,GOLD,BRASS,
            COPPER,PATINA,BRASS,'b4753f','be8842',PATINA,BRASS,COPPER,GOLD,BRASS],
            'hollow temple bell',METAL,40)
    for y,r in ((132.62,12.69),(136.54,11.554),(138.12,11.42),(149.11,10.34),
                (155.17,9.55),(157.43,8.91)):
        courses(g,[(y-.236,r),(y,r+.293),(y+.217,r-.066)],
                [BRASS,WARM,GOLD],'hammered fillet',METAL,40)
    for j in range(32):
        a = j*tau/32
        n,u = radial(a),radial(a+pi*.5)
        p = Y*134.582+n*12.035
        petal(g,p-Y*1.873+n*.526,p+Y*1.766-n*.274,p+Y*.388,
              u*.99,n*.332,BRASS,GOLD,'folded lotus',METAL)
    for j in range(20):
        n = radial(j*tau/20)
        u = Y.cross(n)
        petal(g,n*9.576+Y*155.192,n*7.69+Y*159.214,n*9.02+Y*157.48,
              u*1.35,n*.45,COPPER,WARM,'lotus shoulder',METAL)
    for j in range(8):
        n,u = axis(j)
        if j%2:
            for s in (-1,1):
                phoenix(g,n*10.42+Y*143.63,n,u,s)
            p = n*10.018+Y*152.234
            flower(g,p,n,u,Y,2.233,TEAL,True)
            continue
        # Strike plate medallion with the sun at the centre.
        p = Y*143.826+n*10.68
        g.disk(p,n,4.706,4.738,.588,GOLD,METAL,'strike plate',20)
        g.disk(p+n*.403,n,4.332,4.311,.516,TEAL,METAL,'patina',20)
        for h in range(16):
            a = h*tau/16
            d,s = u*cos(a)+Y*sin(a),Y*cos(a)-u*sin(a)
            c = p+n*.823
            petal(g,c+d*1.56,c+d*4.394,c+d*3.321,
                  s*.53,n*.194,COPPER,WARM,'gilded rays',METAL)
        flower(g,p+n, n,u,Y,2.312,BRASS,True)
        for s in (-1,1):
            # The nine projecting petals within each square are lotus buds.
            a = p+u*(s*2.946)
            beam(g,a+n*(-.714)+Y*5.441,a+n*(-1.364)+Y*11.302,.194,GOLD,'bud frame',METAL)
            for y,z in ((149.27,10.274),(155.02,9.534)):
                q = n*(z-.041)+Y*y
                beam(g,q+u*(s*2.95),q,.222,GOLD,'bud frame',METAL)
        for col in (-1,0,1):
            for row in (-1,0,1):
                q = n*(10.003-row*.181)+Y*(152.16+row*1.66)+u*(col*1.797)
                g.disk(q,n,.68,.68,.58,BRASS,METAL,'lotus boss',7)
                g.disk(q+n*.413,n,.473,.473,.518,WARM,METAL,'raised bud',6)
        # An engraved cloud scroll between each plaque and the birds.
        for s in (-1,1):
            flow = []
            for k in range(13):
                x = 4.83+.463*sin(k*tau/12)
                r = 11.218-.08*k
                flow.append(n*(r*r-x*x)**.5 + u*(s*x) + Y*(138.851+9.616*k/12))
            g.tube(flow,.124,GOLD,METAL,5,'cloud border')
    for n in (Z,-Z):
        dragon_hook(g,Y*159.127,n)
    g.tube([Y*163.051-X*20.516,Y*163.051+X*20.516],
           1.26,WOOD,PAINT,10,'suspension timber')
    # A gold tongue just inside the unlit lower rim.
    g.tube([Y*130.79,Y*146.,Y*155.], [1.4,.551,.534], BRASS,METAL,10,'clapper rod')
    g.disk(Y*130.85,-Y,1.63,1.63,1.497,WARM,METAL,'clapper',12)


def bell_storey(g):
    # Only four main columns. Keep all side-on and head-on views of the bell clear.
    courses(g,[(108.,25.),(112.,28.),(113.,33.),(113.64,34.),(114.6,35.),
               (117.047,35.1),(117.775,36.),(118.52,35.88),(119.,35.65)],
            [INK,RED,JADE,GOLD,BLUE,TEAL,WOOD,WARM,WOOD],'open bell gallery')
    courses(g,[(167.63,23.95),(168.17,25.68),(168.84,27.35),(170.93,28.912),
               (173.15,28.81),(174.063,29.33),(176.77,26.71),(182.73,23.9)],
            [BLUE,GOLD,RED,JADE,RED,BLUE,TEAL,WOOD],'painted canopy')
    for j in range(8):
        n,u = axis(j)
        middle = n*(34.47*A)
        half = 34.5*B
        for y,d,w,c in ((119.16,.8,.83,TEAL),(120.3,.58,.67,RED),
                        (122.825,.56,.54,JADE),(123.66,.806,.784,RED)):
            block(g,middle+Y*y,u,n,half*2.,d,w,c,'openwork balcony')
        for i in range(6):
            offset = -half+half*i/3
            beam(g,middle+Y*119.+u*offset,middle+Y*124.69+u*offset,
                 .535 if i else .776,TEAL,'balustrade')
            center = middle+Y*121.55+u*(offset+half/6)
            diamond = [center+Y*1.261,center+u*(half/6),center-Y*1.261,center-u*(half/6)]
            for a,b in zip(diamond,diamond[1:]+diamond[:1]):
                beam(g,a,b,.211,WARM,'gilt fretwork',METAL)
        flower(g,Y*115.821+n*32.646,n,u,Y,1.865,RED)
        # Bright green and coral cloud brackets on the exposed soffit.
        board = Y*168.184+n*25.014
        block(g,board,u,n,21.57,4.73,2.082,BLUE,'cloud bracket')
        flower(g,board+n*1.19,n,u,Y,2.217,RED)
        for s in (-1,1):
            for row,c in enumerate((JADE,GOLD,CORAL)):
                curve = [board+u*(s*(2.25+d*.914))+n*1.282+Y*(.772*sin(d*.779)+row*.7-.611)
                         for d in range(10)]
                g.tube(curve,.211,c,PAINT,4,'cloud scroll')
        # Gallery corners glimmer at the same height as the dragon on approach.
        tip = Y*168.59+radial(j*pi/4+pi/8)*31.
        keel = Y*171.031+radial(j*pi/4+pi/8)*26.
        beam(g,keel,tip,.923,RED,'projecting support')
        beam(g,tip,tip-Y*7.401,.157,GOLD,'oil lamp cord',METAL)
        paper_lantern(g,tip-Y*7.25,1.736)

    for i in range(4):
        p = radial(pi/4+i*pi/2)*27.6
        courses(g,[(119.,3.95),(119.72,3.81),(121.54,3.63),(122.09,2.85),
                (122.88,3.35),(123.58,3.21),(125.,2.614),(126.53,2.44),
                (158.,2.18),(159.81,2.38),(160.47,2.95),(161.66,2.99),(163.017,2.71),
                (164.18,3.897),(166.83,4.11),(168.7,4.68)],
                [STONE,IVORY,SHALE,IVORY,TEAL,GOLD,RED,CORAL,RED,GOLD,
                 JADE,TEAL,GOLD,RED,TEAL,JADE],'entasis column',PAINT,12,p)
        for j in range(12):
            a = radial(j*tau/12)
            u = Y.cross(a)
            for y,d,r in ((122.73,1.,2.762),(161.1,-1.,2.532)):
                c = p+Y*y+a*r
                petal(g,c,c+Y*(d*5.471)-a*.519,c+Y*(d*2.128),
                      u*.656,a*.332,BLUE,JADE,'column lotus')
        for height,rad in ((123.58,3.212),(125.81,2.67),(159.68,2.466),(163.811,3.868)):
            courses(g,[(height-.174,rad),(height,rad+.184),(height+.19,rad)],
                    [COPPER,WARM,GOLD],'collar',METAL,12,p)
    # Four straight tie beams, with curling arms framing each corner.
    for i in range(4):
        n,u = axis(i*2)
        top = n*(27.6*cos(pi/4))+Y*165.386
        block(g,top,u,n,43.34,3.29,3.12,TEAL,'bell frame')
        block(g,top-Y*1.67,u,n,44.53,.695,3.47,GOLD,'bell frame edging')
        for s in (-1,1):
            left = top+u*(s*19.5)-Y*9.69
            right = top+u*(s*7.37)-Y*1.943
            arch = bez(left,left+Y*5.422,right+u*(s*7.969),right,8)
            g.tube(arch,.991,RED,PAINT,6,'bent knee brace')
            g.tube([p+n*.86 for p in arch],.243,GOLD,METAL,4,'brace edging')
            lamp = top+u*(s*13.262)-Y*2.34
            beam(g,lamp+Y*1.,lamp-Y*1.073,.138,GOLD,'inner lamp cord',METAL)
            paper_lantern(g,lamp-Y*.916,.874)
    # The hanging beam for the two dragon-shaped handles rests in mortises.
    for s in (-1,1):
        beam(g,X*(19.538*s)+Y*163.035,X*(19.538*s)+Y*166.82,1.97,RED,'mortise')
    for j in range(16):
        n = radial(j*tau/16)
        u = Y.cross(n)
        petal(g,Y*167.383+n*3.39,Y*167.422+n*23.114,
              Y*167.18+n*15.07,u*2.672,Y*.384,RED,JADE,'ceiling lotus')


def finial(g):
    # Turning the parasol thread into one continuous, narrowing gilt spiral
    # keeps its pitch and swept silhouette clear against the moon.
    courses(g,[(248.24,6.19),(249.74,6.87),(250.12,6.52),(251.7,4.68),
               (252.74,4.848),(253.28,3.172),(255.14,1.251),(268.19,.78),
               (270.23,1.23),(271.,1.84),(272.81,.891),(274.,.091)],
            [TEAL,JADE,GOLD,BRASS,WARM,GOLD,COPPER,WARM,COPPER,WARM,GOLD,CREAM],
            'bronze mast',METAL,16)
    for j in range(12):
        n = radial(j*tau/12)
        petal(g,Y*250.18+n*4.81,Y*254.91+n*6.51,Y*252.77+n*5.83,
              Y.cross(n)*1.343,n*.85,COPPER,WARM,'parasol lotus',METAL)
    for j in range(5):
        y = 256.15+j*2.605
        r = 5.129-.676*j
        courses(g,[(y-.33,r*.6),(y,r),(y+.325,r*.985),(y+.846,r*.22)],
                [COPPER,GOLD,WARM,BRASS],'parasol',METAL,16)
    twist = []
    for i in range(101):
        t = i/100.
        twist.append(Y*(254.22+15.4*t)+radial(tau*t*5.77)*(6.81-4.49*t))
    g.tube(twist,.301,WARM,METAL,6,'gold braid')
    for j in range(8):
        n = radial(j*pi/4)
        beam(g,Y*253.66+n*1.57,Y*256.23+n*5.041,.223,GOLD,'canopy rib',METAL)
        beam(g,Y*256.23+n*5.041,Y*252.18+n*5.887,.099,GOLD,'pendant cord',METAL)
        g.disk(Y*252.18+n*5.887,-Y,.464,.464,.774,CREAM,HANJI,'dew pearl',6)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    mats = [material('Lacquered timber, ceramic tile and stone',.61,.026),
            material('Gilt and patinated bronze',.36,.37,(.036,.012,.0019)),
            material('Lamplight through mulberry paper',.617,0.,(.846,.222,.048))]
    g = Carving('pagoda')
    counts = {}
    def capture(label,operation,*args):
        start = len(g.faces)
        operation(g,*args)
        counts[label] = sum(len(f)-2 for f in g.faces[start:])
    capture('plinth',foundation)
    for k in range(6):
        if k==3:
            capture('bell chamber',bell_storey)
            capture('bronze',bronze)
        else:
            capture('screens %s'%(k+1),screens,k)
        capture('eaves %s'%(k+1),roof,k)
    capture('spire',finial)
    tris = sum(counts.values())
    print('Pagoda triangles',tris,counts,flush=True)
    assert tris<=150000
    obj = g.finish(mats,release_geometry=True)
    detail = g.parts
    del g
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    model = OUT/'pagoda.glb'
    painted_glb(obj,model)
    audit = inspect(model,detail)
    audit['sections'] = counts
    audit['opening'] = {'axis':'X or Z', 'sill':125., 'bell_center':[0.,148.,0.],
                        'lip_radius':12.961, 'post_clear_half_width':16.5, 'soffit':161.25}
    assert audit['triangles']==tris and audit['primitives']==3
    assert audit['max_radius']<=62. and audit['bounds'][1]==[-29.,274.]
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Cloud Bell.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS Cloud Bell',tris, 'triangles, radius',audit['max_radius'],flush=True)


if __name__=='__main__':
    main()
