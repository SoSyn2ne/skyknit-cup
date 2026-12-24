"""The Wind-Bearer, the patron of the fallen aqueduct.

Original sculpture in Godot metres, with +Y vertical and +Z towards the
upstream camera. Build through tools/world_tour_blender.ps1 -Model falls_swallow.
"""
from pathlib import Path
from math import atan2, cos, sin, exp, pi, tau, hypot, radians, sqrt
import json
import sys
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import (Carving, material, inspect, bez, V, X, Y, Z, bpy,
                           SLATE as STONE, METAL, LIGHT, tone, blend)

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT/'godot/art/falls'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/falls_swallow'
BISQUE, IVORY, MARBLE, CREAM = 'DBAE84', 'FFF2D8', 'FFF7E9', 'F5DBB5'
SHADOW, SIENNA, VEIN, INDIGO = '9C5839', 'C67B40', 'C9946D', '092049'
BLUE, LAPIS, AZURE, JADE, TIDE = '13328B','274ECF','198CCD','03666E','16A9B6'
BRONZE, GOLD, SUN, LAMP = 'B06926','EBA82B','FFD46F','FFF5CF'


def smooth(a, b, t):
    t=max(0.,min(1.,(t-a)/(b-a)))
    return t*t*(3.-2.*t)


def cable(g, path, widths, ink, mat=METAL, part='chasing', count=7, flat=1.):
    """A tapered sculpted strand with thickness also along the depth axis."""
    points=list(map(V,path))
    if callable(widths):
        widths=[widths(i/(len(points)-1)) for i in range(len(points))]
    if isinstance(widths,(float,int)):
        widths=[widths]*len(points)
    rings=[]
    pole=Z if abs((points[1]-points[0]).normalized().z)<.88 else X
    for i,p in enumerate(points):
        along=(points[min(len(points)-1,i+1)]-points[max(0,i-1)]).normalized()
        out=pole-along*along.dot(pole)
        if out.length<.001: out=along.orthogonal()
        pole=out.normalized()
        cross=along.cross(pole)
        rings.append([p+(pole*flat*cos(tau*j/count)+cross*sin(tau*j/count))*widths[i]
                      for j in range(count)])
    g.piece(rings,ink,mat,part,smooth=True)


def carving(g, controls, widths, ink=IVORY, mat=STONE, part='scroll', count=7, flat=1., n=12):
    cable(g,bez(*controls,n=n),widths,ink,mat,part,count,flat)


def tile(g,a,b,c,d,depth,colour,mat=STONE,part='tessera'):
    step=V(depth)
    f=[V(p) for p in (a,b,c,d)]
    g.piece([f,[p+step for p in f]],colour,mat,part)


def ellipsoid(g,p,w,h,d,colour,mat=STONE,part='stone',n=18,layers=10):
    x,y,z=p
    rings=[]
    for k in range(layers+1):
        a=(k/layers-.5)*3.05
        rings.append([V((x+w*cos(a)*cos(tau*j/n),y+h*sin(a),z+d*cos(a)*sin(tau*j/n)))
                      for j in range(n)])
    g.piece(rings,colour,mat,part,True)


def aureole(g):
    # A stepped annulus with 24 rays and three rings of tessellated blue stone.
    def point(a,r,z):
        return V((-8+r*cos(a),142+r*sin(a),z))
    g.disk((-8,142,-30),Z,65,65,6.,INDIGO,STONE,'deep blue backing',96)
    for r,width,ink,mat in [(40,.85,SUN,METAL),(42,1.,GOLD,METAL),
                            (53,1.6,GOLD,METAL),(55,.6,LAMP,LIGHT),(66,1.,SUN,METAL),
                            (68,2.3,GOLD,METAL),(70.5,.85,IVORY,STONE)]:
        path=[point(tau*i/112,r,-17.4) for i in range(113)]
        g.tube(path,width,ink,mat,7,'hammered aureole')
    for band,(a,b,colour) in enumerate([(13.,39.7,JADE),(42.4,52.6,AZURE),(55.5,66.7,LAPIS),(66.9,70.8,GOLD)]):
        count=72 if band==0 else 120
        for i in range(count):
            t=tau*i/count
            shape=lambda ang,r:point(t+tau*ang/count,r,-24.1)
            color=tone(colour,.78+.27*sin(i*5.341+band)+.24*(i%5==1))
            tile(g,shape(.011,a),shape(.984,a),shape(.984,b),shape(.011,b),Z*5.7,color,
                 METAL if band==3 else STONE,'smalt')
    for i in range(48):
        t=i*tau/48
        length=71.8 if i%2==0 else 65.5
        if i%2==0:
            p=point(t,69.2,-19.)
            g.disk(p,Z,1.44,1.44,2.5,LAMP,LIGHT,'halo light',8)
        a=point(t,30.,-17.8)
        b=point(t+.037,47,-17.8)
        c=point(t,length,-17.8)
        d=point(t-.037,47,-17.8)
        tile(g,a,b,c,d,Z*.94,SUN if i%2 else GOLD,METAL,'sunbeam')
        if not i%2:
            g.disk(point(t,47,-16.8),Z,1.31,1.27,.7,'39D6EA',STONE,'enamel',8)
    for i in range(24):
        t=i*tau/24
        for side in [-1,1]:
            p=[point(t+side*.131*j/7,58.4+5.2*sin(pi*.5*j/7),-16.65) for j in range(8)]
            g.tube(p,.43,SUN,METAL,5,'wave ring')


# The cheek-to-jaw silhouette is a series of cross sections. The orbits, brow
# ridge and muscles of the face are modeled into these sections, not painted.
PROFILE = [
    (128.9,1.6,10.,3.8),(129.4,4.2,9.65,6.32),(130.2,6.8,7.6,9.32),
    (131.3,8.24,5.52,11.28),(132.4,9.72,3.28,13.03),(134.,11.7,1.91,14.06),
    (135.7,13.12,.2,16.02),(137.5,14.07,-.41,16.92),(139.,14.53,-.91,17.58),
    (140.,14.85,-1.03,17.83),(141.,15.13,-1.3,18.1),(142.,15.34,-1.44,18.37),
    (143.,15.63,-1.64,18.79),(144.5,15.98,-1.62,18.94),(146.,16.54,-1.64,19.02),
    (148.,16.79,-1.61,18.67),(149.3,16.71,-1.57,18.31),(150.7,16.55,-1.51,18.17),
    (152.,16.56,-1.42,18.19),(153.,16.7,-1.41,18.67),(154.6,16.91,-1.36,19.27),
    (156.,17.12,-1.23,19.33),(158.,17.12,-1.21,19.21),(160.,16.96,-1.36,19.03),
    (162.,16.71,-1.54,18.88),(164.3,16.13,-1.73,18.25),(166.,15.25,-1.89,16.95),
    (168.,13.17,-2.,14.73),(170.,10.62,-2.28,11.42),(171.5,7.8,-2.52,8.78),
    (172.55,3.28,-2.81,4.06),(172.88,1.47,-2.71,1.8)
]


def relief(x,y):
    # Positive offsets build the nose bridge, cheek and muzzle. Negative
    # offsets carve the nostrils, sockets and corners of the mouth.
    p=abs(x)
    def bump(ax,ay,w,h):
        return exp(-((p-ax)/w)**2-((y-ay)/h)**2)
    ridge = (4.0*bump(0.,146.,2.47,5.2)+2.61*bump(.24,143.3,2.04,1.63)
             +1.38*bump(.1,152.,2.31,3.9)+1.86*bump(2.72,142.42,1.11,1.05))
    sculpt = (1.03*bump(9.6,146.4,4.6,3.12)-1.41*bump(6.65,150.71,3.64,2.16)
              +1.24*bump(6.1,154.,4.63,1.65)+.73*bump(1.72,137.35,3.41,2.3)
              -.54*bump(5.1,136.68,1.94,1.7)-.58*bump(.15,139.7,.8,1.43))
    return ridge+sculpt


def face_at(x,y):
    rows=next((i for i in range(1,len(PROFILE)) if PROFILE[i][0]>=y),len(PROFILE)-1)
    a,b=PROFILE[rows-1],PROFILE[rows]
    u=(y-a[0])/(b[0]-a[0])
    _,w,c,d=[v*(1.-u)+t*u for v,t in zip(a,b)]
    return V((x,y,c+d*sqrt(max(.0,1.-(x/w)**2))+relief(x,y)))


def face(g):
    yaw=radians(37)
    lift=radians(5.5)
    front=(Z*cos(yaw)+X*sin(yaw))
    def posed(p):
        x,y,z=p
        return V((-5.,151.,9.))+x*(X*cos(yaw)-Z*sin(yaw)) + \
            (y-151.)*(Y*cos(lift)-front*sin(lift)) + z*(front*cos(lift)+Y*sin(lift))
    g.place=posed
    rings=[]
    for y,w,c,d in PROFILE:
        row=[]
        for i in range(110):
            a=tau*i/110.
            x=w*sin(a)
            row.append(V((x,y,c+d*cos(a)+relief(x,y)*smooth(.01,.28,cos(a)))))
        rings.append(row)
    def marble(j,i,p):
        x,y,z=rings[j][i]
        orbit=exp(-((abs(x)-7.)/4.4)**2-((y-150.52)/2.5)**2) if z>6. else 0.
        return blend('FFEADB','B67D59',min(.65,.62*orbit+.3*smooth(140,129,y)))
    g.piece(rings,marble,STONE,'face',True)
    for side in [-1.,1.]:
        ellipsoid(g,(side*16.,146.2,.17),2.03,5.5,3.3,BISQUE,part='ear')
        ellipsoid(g,(side*17.6,146.9,.55),.58,3.45,1.88,VEIN,part='concha')
        g.disk((side*17.,142.,2.1),Z,1.64,1.65,1.75,SUN,METAL,'earring')
        g.disk((side*17.,142.,3.3),Z,1.06,1.06,.87,AZURE,STONE,'earring')
        cable(g,[(side*17.,141.,2.6),(side*18.2,136.2,1.9),(side*18.4,132.6,1.5)],
              [.22,1.35,.12],GOLD,METAL,'ear pendant',9)
        # Eyelids follow the actual surface that surrounds them.
        def eye_path(height, depth, ext=0., arch=.0):
            path=[]
            for i in range(17):
                u=i/16.
                s=sin(pi*u)
                x=side*(2.79+u*(8.4+ext))
                y=149.55+.87*u+height+arch*s+.31*sin(tau*u)
                path.append(face_at(x,y)+Z*(depth+.4*s))
            return path
        eyelid=eye_path(.20,.08,arch=.87)
        cable(g,eyelid,lambda t:.19+.91*sin(pi*t)**.75,'FFEDE0',STONE,'upper lid',11,1.07)
        cable(g,eye_path(-.03,.46,.74,-.31),lambda t:.085+.41*sin(pi*t)**.58,'73412F',STONE,'iris line',9,.74)
        cable(g,eye_path(-.59,.06,.0,-.49),lambda t:.08+.31*sin(pi*t)**.79,CREAM,STONE,'lower lid')
        cable(g,eye_path(3.58,.09,1.8,.86),lambda t:.15+.67*sin(pi*t)**.68,'9A603F',STONE,'eyebrow',9,.67)
        cable(g,eye_path(4.22,.10,1.17,.91),lambda t:.06+.27*sin(pi*t),IVORY,STONE,'brow ridge')
        tip=face_at(side*2.44,141.76)
        ellipsoid(g,tip+V((0,-.05,.1)),1.12,.41,.45,'AD6547',part='nostril',n=10,layers=4)
    for lip in [-1.,1.,0.]:
        path=[]
        for i in range(23):
            u=i/22.
            x=(u-.5)*10.7
            c=cos(x*.279)
            y=136.94+.32*(x/5.35)**2+.08*cos(x*1.33)
            if lip>0: y+=c*(.69-.19*cos(x*1.79))
            if lip<0: y-=c*.76
            path.append(face_at(x,y)+Z*(.38+.57*c if lip else .61+1.18*c))
        cable(g,path,lambda t:.08+(.77 if lip else .14)*sin(t*pi)**.59,
              ('E2AB85' if lip>0 else 'F1C4A7') if lip else '854538',STONE,'smile',8,1.35 if lip else .65)
    # Crown sets at the hairline with paired gull-like flights of feathers.
    for i in range(2):
        path=[]
        for j in range(29):
            a=(j/28.-.5)*2.82
            path.append(V((17.25*sin(a),157.7+2.54*abs(sin(1.44*a))+2.01*i,18.64*cos(a)-1.12)))
        cable(g,path,1.77 if not i else .93,BLUE if not i else SUN,METAL,'diadem',9)
    g.disk((0,158.7,18.31),Z,2.64,3.83,1.36,GOLD,METAL,'keystone',17)
    g.disk((0,158.7,19.56),Z,1.71,2.88,.84,TIDE,STONE,'keystone',13)
    g.disk((0,159.82,20.38),Z,.6,.75,.41,LAMP,LIGHT,'diadem spark')
    for side in [-1,1]:
        for k in range(5):
            e=V((side*(22.3+k*2.29),175.-k*3.46,-5.-k*2.2))
            path=bez((side*4.1,159.8,16.6),(side*9.,164.-k*1.65,16.),
                     (side*16.,159.5-k*.61,13.-k*1.3),e,12)
            cable(g,path,lambda t:.24+3.4*sin(pi*t)**.7,
                  IVORY if k%2 else 'E4BA75',STONE,'temple feather',8,.41)
            cable(g,[p+Z*.94 for p in path],lambda t:.08+.37*sin(pi*t),GOLD,METAL,'headdress spine',5)
    g.place=V

def locks(g):
    # Staggered, tapering locks leave room around both eyes. The ends peel
    # away from the main mass in the wind, crossing the halo and left wing.
    ellipsoid(g,(-11.5,157.,-1.2),19.84,18.3,17.1,'D4A566',part='hair mass',n=26,layers=14)
    curls=[
        ((-21,154,12),(-34,131,24),(-38,144,36),(-81,107,25)),
        ((-18,160,14),(-36,148,31),(-45,121,25),(-66,121,22)),
        ((-13,165,17),(-43,171,19),(-44,135,26),(-91,146,16)),
        ((-4,168,15),(-36,185,19),(-51,169,13),(-82,183,5)),
        ((-3,171,10),(-37,183,16),(-53,144,6),(-89,165,8)),
        ((-2,167,13),(-33,184,22),(-48,106,17),(-93,130,18)),
        ((-22,152,17),(-26,119,24),(-50,124,31),(-65,90,28)),
        ((-19,153,15),(-38,142,35),(-22,112,38),(-64,99,31)),
        ((-17,151,15),(-24,136,33),(-13,135,31),(-55,110,34)),
        ((6,156,-3),(19,134,-2),(22,135,1),(32,119,1)),
        ((6,160,-4),(28,143,-5),(22,130,-4),(42,121,-1)),
        ((2,164,-8),(25,138,-11),(16,139,-10),(36,107,-12)),
        ((4,166,-7),(31,138,-8),(22,120,-9),(55,121,-8)),
    ]
    for i,control in enumerate(curls):
        pts=bez(*control,n=17)
        w=4.83 if i<9 else 3.21
        widths=[w*(1.-j/17)**.7*(1.+.16*sin(i+j*.46))+.16 for j in range(18)]
        cable(g,pts,widths,[CREAM,'F4D3AF','E9BE8B','FFE2B5'][i%4],STONE,'swept curl',11,.92)
        for side in [-1,1]:
            chase=[p+Z*r*.81+side*Y*r*.45 for p,r in zip(pts,widths)]
            cable(g,chase,[.048+.096*r for r in widths],MARBLE if side>0 else VEIN,STONE,'hair vein',5)
    for s in [-1.,1.]:
        for k in range(5):
            p=bez((-1.7+k*1.96,169.1,16.-k*2.6),(-12,182,19.-k*3.),
                  (-30,174.,16.-k*2.5),(-25.5,150.-k*2.,15-k*2.9),12)
            if s>0:
                p=[V((-p0.x-12,p0.y,-p0.z+4)) for p0 in p]
            cable(g,p,lambda t:.8+2.13*sin(pi*t),'EDC392' if k%2 else CREAM,STONE,'coronet',9)


def wing(g,side):
    # A concave sweep of flight feathers, then three curved tiers of coverts.
    # Light and dark lines follow the shaft, so the silhouette reads in profile.
    pos=lambda x,y,z:V((side*x, y+(0 if side<0 else -13.), z+(0 if side<0 else -11.)))
    styles=[(13,1.,-7.),(11,.79,-1.6),(10,.60,2.),(8,.43,4.87)]
    for tier,(count,scale,depth) in enumerate(styles):
        for i in range(count):
            u=i/(count-1.)
            root=pos(12.+u*13.,102.-u*19.,depth-6.)
            tip=pos(19.+(80.6+7.9*sin(pi*u)-39.*u**2)*scale,
                    98.+(99.-118.*u)*scale,depth-7.5+u*16.)
            arc=pos((33.+scale*13.)+14.*sin(pi*u),105.+scale*38.-32.*u,depth-3.1)
            end=tip+V((-side*6.,-19.+22.*u,-3.))
            path=bez(root,arc,end,tip,11)
            width=[.18+9.48*scale*(.39+.51*sin(t*pi*.9))*smooth(1.,.67,t)**.52
                   for t in [j/11. for j in range(12)]]
            color=([IVORY,'EDD1A8','FFF6DB'][i%3] if tier<2 else
                   [JADE,AZURE,TIDE,'326797'][i%4] if tier==2 else [BLUE,LAPIS,AZURE][i%3])
            cable(g,path,width,color,STONE,'first feathers' if not tier else 'mantle feathers',8,.42)
            # Raised shaft and gold barbs are visible from the aqueduct.
            ridge=[p+Z*w*.43 for p,w in zip(path,width)]
            cable(g,ridge,[.055+w*.085 for w in width],GOLD if tier else CREAM,METAL,'quills',5)
            if tier in (0,2):
                for j in (6,8):
                    radial=(ridge[j+1]-ridge[j-1]).cross(Z).normalized()
                    cable(g,[ridge[j],ridge[j+1]+radial*width[j]*.41,
                             ridge[j+2]+radial*width[j+2]*.85-Z*.26],[.39,.27,.09],
                          BRONZE if not tier else SUN,METAL,'barbs',5)
    rim=bez(pos(12,89,10),pos(61,131,12),pos(47,162,10),pos(102,195,-12),18)
    cable(g,rim,lambda t:.21+5.5*(1.-t),CREAM,STONE,'leading edge',11,.53)
    cable(g,[p+Z*(1.-i/18)*3.12 for i,p in enumerate(rim)],
          lambda t:.19+1.32*(1.-t),GOLD,METAL,'leading trim',6)


def robe(g):
    # The dress twists into a long, swept trailing flare. The folds are
    # longitudinal strips built into the surface of the whole mantle.
    courses=[(-7,33,0,50,41),(-12,41,2,49,39),(-17,51,6,45,37),(-17,63,8,36,30),
             (-16,72,10,31,28),(-13,84,12,30,27),(-10,94,12,34,28),(-6,103,10,38,27),
             (-5,110,9,37,23),(-5,114,8,33,19),(-5,118,7,25,17),(-5,122,7,14,12)]
    def point(i,a):
        x,y,z,w,d=courses[i]
        wobble=1.+.06*sin(13*a+i*.91)+.057*cos(7*a+i*.49)+.038*sin(5*a+i*.32)
        return V((x+sin(a)*w*wobble, y+2.4*sin(a*2+i*.27), z+cos(a)*d*wobble))
    rings=[[point(i,tau*j/112.) for j in range(112)] for i in range(len(courses))]
    def textile(j,i,p):
        a=tau*i/112.
        highlight=.59+.15*sin(13*a+j*.91)+.21*cos(7*a+j*.49)
        return blend('BA7D54','FFF0D5',highlight)
    g.piece(rings,textile,STONE,'robe',True)
    for i in range(23):
        a=i*tau/23.
        path=[point(j,a-j*.075) for j in range(12)]
        cable(g,path,lambda t:.94+.92*sin(t*pi),[IVORY,CREAM,'E2B891'][i%3],STONE,'robe pleat',8,.83)
        if i%2==0:
            cable(g,[p+V((sin(a),0,cos(a)))*1.38 for p in path],.43,GOLD,METAL,'robe edging',5)
    g.tiers([(-5.,110.,6.,15.,14.),(-5.,122.,6.,11.,11.),(-6.,130.,6.,9.14,10.23),
             (-5.,136.,6.,10.56,11.14),(-5.,142.,5.,12.87,11.14)],32,
            [BISQUE,CREAM,BISQUE,IVORY,CREAM],detail='neck',smooth=True)
    for i in range(4):
        pts=[]
        for j in range(35):
            t=j/34*pi
            width=16.44+i*4.51
            pts.append(V((-5-width*cos(t),122.-i*2.-(12.+i*3.5)*sin(t)**1.6,
                          8+(24.+3.*i)*sin(t)**.86)))
        cable(g,pts,[1.9,2.8,1.12,1.17][i],[GOLD,BLUE,SUN,IVORY][i],
              METAL if i%2==0 else STONE,'collar',8)
        if i==2:
            for p in pts[4::2]:
                g.disk(p+Z*.42,Z,1.72,2.61,1.45,SUN,METAL,'pearl',8)
                g.disk(p+Z*1.63,Z,1.01,1.56,.78,TIDE,STONE,'turquoise',8)
    g.disk((-5,91,43),Z,8.,10.2,2.83,GOLD,METAL,'heart brooch',21)
    g.disk((-5,91,45.2),Z,6.2,8.,2.24,LAPIS,STONE,'heart enamel',21)
    g.disk((-5,91,46.8),Z,3.21,4.32,1.1,'46DCEA',LIGHT,'spring',15)
    # Mosaicked sash, taken down diagonally from the shoulder.
    for i in range(6):
        path=bez((19-i*2.4,116.+i*.51,24.+i*.37),(32.-i*5.,86.,42.-i),
                 (-21.-i*6.,61.,49.-i),(-25.-i*6.8,38.,36.-i*2.),24)
        w=1.64 if i in (0,5) else 3.14
        cable(g,path,w,GOLD if i in (0,5) else [LAPIS,BLUE,AZURE,JADE][i-1],
              METAL if i in (0,5) else STONE,'mosaic sash',9,.83)
        if i%2:
            for j,p in enumerate(path[1:-1]):
                g.disk(p+Z*w*.79,Z,.92,1.32,.68,SUN if j%2 else IVORY,METAL,'tessera',6)
    for i in range(7):
        path=bez((-28+i*1.2,111.-i*2.,20.+i),(-66.,100.-i*4.,44.+i*.5),
                 (-61.,66.-i*3.,12.+i*2.),(-93.+i,87.-i*6.,12.+i*.6),19)
        cable(g,path,lambda t:.23+3.17*(1.-t*.9),
             [SUN,CREAM,IVORY,LAPIS,AZURE,TIDE,GOLD][i],STONE,'wind-swept stole',8,.63)

def hand(g):
    # Tapered upper arm into a narrow wrist, with asymmetric tendons and
    # thumb. The open hand lies across +X, fingers reaching over the river.
    path=bez((18.,108.,9.),(25.,105.,14.),(32.,92.,21.),(41.,90.,24.),13)
    width=[10.5,11.4,11.8,11.8,11.,10.,9.5,9.,8.5,8.1,7.7,7.5,7.3,7.1]
    cable(g,path,width,'F8D8AD',STONE,'shoulder',22,.94)
    path=bez((39.2,90.,23.4),(50.16,87.5,25.6),(55.,115.1,33.1),(66.,126.2,34.6),17)
    widths=[7.,7.31,7.4,7.52,7.3,7.22,7.,6.72,6.43,6.,5.48,5.08,4.64,4.43,4.14,3.89,3.76,3.65]
    cable(g,path,widths,'FFE9CA',STONE,'forearm',21,.95)
    for i in (11,12,14,15):
        l=path[i+1]-path[i-1]
        pos=path[i]
        thick=1.32 if i==12 else .82
        ring=[pos+l.normalized()*(-thick*.71),pos,pos+l.normalized()*(thick*.71)]
        cable(g,ring,[widths[i]+.4,widths[i]+.83,widths[i]+.52],
              BLUE if i==12 else SUN,METAL,'cuff',16,.97)
    ellipsoid(g,(40.,90.7,24.7),7.88,7.48,6.67,'F5D1AB',part='elbow',n=16,layers=7)
    p=bez((64.,124.1,34.4),(67.5,129.,36.1),(73.,127.7,38.6),(79.8,127.9,39.6),9)
    cable(g,p,[3.88,4.31,4.42,4.24,4.01,3.45,3.12,2.63,2.49,2.12],
          IVORY,STONE,'palm',15,1.49)
    for i in range(4):
        z=34.58+3.14*i
        x,y=([90.,92.2,91.13,87.71][i],[134.4,134.0,132.4,131.4][i])
        path=bez((77.4,128.05,z),(81.4,127.3,z-.34),(x-3.,y-3.65,z+.43*(i-1)),
                 (x,y,z+1.05*(i-1)),9)
        cable(g,path,[1.6,1.56,1.43,1.38,1.34,1.32,1.22,1.08,.88,.44],
              'FFE6C9' if i%2 else IVORY,STONE,'finger',11,.94)
        tip=path[-1]
        ellipsoid(g,tip-V((.14,.1,0.)),.67,.7,.66,IVORY,part='finger tip',n=8,layers=4)
    carving(g,[(67.,127.,38.),(70.,131.6,43.),(76.,130.,47.),(78.1,134.2,48.1)],
            lambda t:2.59-1.59*t*t,IVORY,STONE,'thumb',12,.92)
    # Large draped sleeve caught in the cross-current.
    for i in range(9):
        a=i/8
        path=bez((38.-i*1.3,98.8+i*1.33,15.+i*1.87),
                 (52.+i*.1,68.+i*.8,25.+i*2.),(14.-i,43.+i,31.+i*2.),
                 (15.8-i*2.,35.+i*2.,39.2+i),17)
        cable(g,path,lambda t:2.1+3.8*sin(pi*t),[TIDE,LAPIS,SUN,IVORY,CREAM,IVORY,BLUE,JADE,GOLD][i],
              STONE,'broad sleeve',9,.79)
        if i%2==0:
            cable(g,[p+V((.86,0.,3.66)) for p in path],.57,GOLD,METAL,'sleeve piping',6)


def bird(g):
    # The blessing is a small gilded swallow with forked tail and two
    # sharply pointed leading edges. A narrow rising stream supports it.
    carving(g,[(73.,129.,34.),(69.,139.,35.),(82.,135.,36.),(82.8,145.,36.4)],
            lambda t:.67+.41*cos(t*tau),GOLD,METAL,'bird support',7,.9,n=17)
    path=bez((74.6,142.6,37.),(79.1,142.,36.),(84.1,146.5,36.),(90.5,147.6,35.6),10)
    cable(g,path,[.73,1.01,1.86,2.65,3.02,3.43,3.14,2.62,2.43,1.91,.73],
          GOLD,METAL,'gilded swallow',12,.82)
    ellipsoid(g,(89.7,148.,35.9),2.67,2.41,2.36,LAPIS,part='blue crown')
    ellipsoid(g,(91.1,147.2,36.9),1.76,1.24,1.33,'DF651E',part='throat')
    g.disk((90.7,148.7,38.16),Z,.53,.53,.47,INDIGO,STONE,'eye')
    g.disk((90.78,148.81,38.58),Z,.19,.19,.24,LAMP,LIGHT,'glint',8)
    cable(g,[(91.,148.,36.4),(93.,148.35,36.32),(95.55,148.27,36.2)],
          [.89,.71,.08],SUN,METAL,'beak')
    for i,side in enumerate([-1.,1.]):
        z=36.+side*15.
        for k in range(6):
            tip=V((62.8+k*1.9+(i*17),162.-k*2.+i*2.8,z+side*k*.68))
            control=[(82.,145.,36.),(78.+i*8,150.+k*.3,36.+side*8.),
                     (72.+16.*i,159.-k*1.57,36.+side*16.),tip]
            carving(g,control,lambda t:.18+2.27*sin(t*pi)**.63,
                    [SUN,BLUE,AZURE,INDIGO,LAPIS,IVORY][k],STONE,'swallow wing',7,.52,n=9)
        carving(g,[(78.,143.,36.),(73.,142.,36.+side*2.),
                   (68.,142.+side,37.+side*7.),(59.,141.+side*4.6,36.+side*12.)],
                lambda t:1.48*(1.-t)+.12,BLUE,STONE,'forked tail',7,.7)


def arcade(g):
    # A 12-bay stone belvedere, accessible from the adjacent cliff road.
    n=12
    g.tiers([(0,y,0,r,r) for y,r in [(-3.,65.),(0.,65.),(2.1,64.),(3.,62.),(4.,60.),(5.,59.)]],
            48,[SIENNA,VEIN,CREAM,IVORY,BISQUE,CREAM],detail='pedestal')
    g.tiers([(0,y,0,r,r) for y,r in [(3.,45.),(7.,44.),(29.,45.),(36.,55.),
                                    (37.8,62.),(40.6,63.),(42.3,65.),(43.,65.),(44.,61.)]],
            48,[VEIN,SHADOW,'694633',SIENNA,GOLD,BLUE,SUN,IVORY,CREAM],detail='terrace')
    for i in range(n):
        a=tau*i/n
        out=V((sin(a),0,cos(a)))
        right=V((cos(a),0,-sin(a)))
        center=out*54.+right*14.45
        profile=[(3.3,5.25,VEIN),(5.21,5.07,IVORY),(6.4,4.66,'D8A579'),
                 (7.2,3.9,SUN),(8.,3.5,CREAM),(19.,2.84,IVORY),(22.,3.36,CREAM),
                 (22.8,4.14,GOLD),(23.6,4.76,CREAM),(25.,5.03,BISQUE)]
        g.tiers([(center.x,y,center.z,r,r) for y,r,_ in profile],12,
                [c for _,_,c in profile],detail='pilaster',phase=a)
        for k in range(6):
            b=a+k*tau/6.
            step=V((cos(b),0,sin(b)))
            g.tube([center+step*3.25+Y*7.9,center+step*2.88+Y*20.8],
                    .44,IVORY,STONE,5,'flutes')
        def arch(t,r,d):
            return out*d+right*(r*cos(t))+Y*(22.9+r*sin(t))
        for k in range(15):
            a0,a1=(k+.008)*pi/15.,(k+.992)*pi/15.
            for inner,outer,d,ink in [(10.3,11.2,60.2,IVORY),(11.3,13.4,59.2,[BISQUE,CREAM,'E4BC89'][k%3]),
                                      (13.4,14.1,59.53,BLUE)]:
                tile(g,arch(a0,inner,48.),arch(a1,inner,48.),arch(a1,outer,48.),
                     arch(a0,outer,48.),out*(d-48.),ink,part='voussoir')
        g.disk(out*59.47+Y*35.,out,1.98,2.69,1.18,GOLD,METAL,'arch key',10)
        g.disk(out*60.5+Y*35.,out,1.02,1.72,.89,BLUE,STONE,'arch enamel',10)
        for j in range(12):
            theta=a+pi/n*(j-5.5)/6.
            p=V((sin(theta),0,cos(theta)))*63.15
            g.disk(p+Y*(39.87+.46*sin(j*pi/2.)),p,.86,.91,.66,
                   GOLD if j%3 else SUN,METAL,'parapet mosaic',5)
    for y,r,w,ink in [(5.2,59.,.5,IVORY),(37.9,62.3,.57,GOLD),
                      (41.3,64.,.67,IVORY),(43.4,63.1,.65,SUN)]:
        points=[(r*cos(tau*j/72),y,r*sin(tau*j/72)) for j in range(73)]
        g.tube(points,w,ink,METAL,6,'cornice')


# We see the obverse in full sun and then fly beneath the shadowed reverse.
# These low emissive glazes keep the blue, gold and nacre readable over mist.
GLASS, GILT, PEARL = 3, 4, 5
PLACEMENT = (-187.,177.,-401.)


def windrose(g):
    """Reverse of the aureole. The reader looks north, in the +Z direction."""
    centre=V((-8.,142.,-32.))
    def mark(a,r,h):
        return centre+V((-r*cos(a),r*sin(a),-h))
    # Recessed ground, radially offset smalt tiles and fluted metal bezels.
    g.disk(centre,-Z,64.8,64.8,1.46,INDIGO,STONE,'reverse shield',96)
    bands=[(4.,16.,32,AZURE),(16.,24.,48,BLUE),(24.,34.,64,LAPIS),
           (34.,44.,72,'0B3284'),(44.,51.,88,BLUE),(51.,57.,96,TIDE),
           (57.,63.6,112,LAPIS)]
    for band,(inside,outside,count,col) in enumerate(bands):
        for i in range(count):
            a=(i+band*.5)*tau/count
            ink=tone(col,.78+.39*cos(4.7*i+band)+.26*(i%3==0))
            h=2.14+.17*sin(2.17*i+band)
            def at(n,r): return mark(a+tau*n/count,r,.61)
            tile(g,at(.016,inside+.1),at(.984,inside+.1),
                 at(.984,outside-.1),at(.016,outside-.1),-Z*h,ink,
                 GLASS if band in (0,5) or (band==2 and i%4==0) else STONE,
                 'reverse tessera')
    for r,w,h,ink,mat in [(8,.92,4.,SUN,GILT),(25,.53,3.,GOLD,GILT),
                          (50.8,.94,3.,GOLD,GILT),(56.8,.69,3.,SUN,GILT),
                          (63.2,1.63,2.84,SUN,GILT)]:
        g.tube([mark(i*tau/88,r,h) for i in range(89)],w,ink,mat,6,'marine bezel')
    for i in range(64):
        a=i*tau/64
        tail=52. if i%4==0 else 56.8
        tile(g,mark(a,tail,3.),mark(a+.022,59.,3.),mark(a,62.56,3.),
             mark(a-.022,59.,3.),-Z*1.2,SUN if i%2 else GOLD,GILT,'degrees')
    # Faceted needle tips stand proud of the compass. Two diagonals are
    # deliberately longer, to frame the birds without bisecting their wings.
    for i in range(16):
        a=pi/8*i
        length=44. if i in (0,8) else 28.5 if i%2==0 else 19.
        for sign,col in [(1.,SUN),(-1.,BRONZE)]:
            tile(g,mark(a,5.,3.1),mark(a+sign*.19,11.5,3.1),
                 mark(a,length,3.1),mark(a+sign*.026,11.6,3.1),-Z*1.14,col,
                 GILT if sign>0 else METAL,'compass needle')
        if not i%2:
            g.tube([mark(a,9.,4.38),mark(a,length-.35,4.38)],[.71,.12],LAMP,LIGHT,6,'needle glint')
        if i%4==0:
            g.disk(mark(a,54.,4.),-Z,2.33,2.33,1.8,GOLD,GILT,'cardinal',9)
            g.disk(mark(a,54.,5.22),-Z,1.38,1.38,1.1,LAMP,LIGHT,'cardinal gem',8)
    g.disk(centre-4.4*Z,-Z,8.31,8.31,1.84,GOLD,GILT,'heart of north',28)
    g.disk(centre-5.86*Z,-Z,5.83,5.83,2.32,TIDE,GLASS,'amazonite',12)
    g.disk(centre-8.14*Z,-Z,2.42,2.42,.84,LAMP,LIGHT,'compass spark',12)
    # A radial wave motif in the narrow blue-green band.
    for i in range(16):
        a=i*pi/8
        trail=[mark(a+pi/8*j/12,53.9+1.51*sin(tau*j/12),3.61) for j in range(13)]
        g.tube(trail,.53,IVORY,PEARL,5,'ivory surf')
    # Two opposed swallows circling clockwise. Raised wings have two sharp
    # leading edges, swept outer primaries and deeply forked tails.
    for sign in (1.,-1.):
        def bird_point(x,y,h):
            return centre+V((-sign*x,sign*(34.+y+.13*x),-h))
        body=[(-13.,-.16,1.53),(-8.,0.,2.67),(-3.,.22,4.54),(4.,.6,4.92),
              (10.,.82,4.21),(14.,.67,3.1),(16.,.38,1.39)]
        cable(g,[bird_point(x,y,6.1) for x,y,_ in body],[r for _,_,r in body],
              IVORY,PEARL,'racing swallow',10,.42)
        g.disk(bird_point(13.7,.84,6.68),-Z,4.17,3.97,1.85,IVORY,PEARL,'swallow head',12)
        g.disk(bird_point(14.86,1.39,8.6),-Z,1.17,1.17,.5,INDIGO,STONE,'swallow eye',9)
        cable(g,[bird_point(16.,1.61,6.91),bird_point(21.,1.1,6.96)],
              [1.42,.11],SUN,GILT,'swallow bill',6,.55)
        for s in [-1.,1.]:
            wire=[bird_point(-8.,-.11,5.91),bird_point(-14.,.18+s,5.82),
                  bird_point(-20.,4.*s,5.81),bird_point(-30.,8.*s,5.6)]
            carving(g,wire,lambda t:.17+2.67*(1.-t)**.64,IVORY,PEARL,'forks',8,.58,n=9)
            for j in range(5):
                height=(16.4 if s>0 else 21.4)-2.12*j
                end=-13.5-j*1.65
                wing=[bird_point(8.-j*2.56,1.24*s,5.38),
                      bird_point(13.-j*3.,s*(10.3-j),5.89),
                      bird_point(-7.-j*2.31,s*(height-.4),6.27),
                      bird_point(end,s*height,6.2)]
                carving(g,wing,lambda t:.14+(4.16-.29*j)*sin(pi*t)**.78,
                        IVORY if j<4 else SUN,PEARL if j<4 else GILT,'racing wing',8,.43,n=10)
                if j in (0,2):
                    trim=[p-Z*1.58 for p in wing]
                    carving(g,trim,lambda t:.08+.52*sin(pi*t),GOLD,GILT,'feather edge',5,n=9)
        # Wind wakes sweep down on the trailing side and continue the curve.
        for j in range(2):
            pts=[bird_point(-20.-j,-1.+2.*j,4.73),
                 bird_point(-30.-j*2.,-1.-j,4.42),
                 bird_point(-39.-j*3.,-11.-j*2.,3.86),
                 bird_point(-43.-j*3.,-24.,3.91)]
            carving(g,pts,lambda t:.11+.78*(1.-t),SUN,GILT,'wind wake',5,n=11)


def footing(g):
    # The upper drum tapers in below the existing colonnade; sixteen metres of
    # the wider rock shoe remain below the sandstone ledge at world Y=122.
    layers=[(-71.,64.,'95563A'),(-64.,64.7,'BF7449'),(-58.,62.6,BISQUE),
            (-55.,61.2,CREAM),(-50.,59.5,'DDA677'),(-46.,54.,SIENNA),
            (-41.,52.,'B57859'),(-16.,48.,'E2AD7C'),(-14.,49.,IVORY),
            (-11.,51.4,VEIN),(-8.,55.6,CREAM),(-5.,58.,BISQUE),(-1.,62.6,CREAM)]
    g.tiers([(0.,y,0.,r,r) for y,r,_ in layers],48,[ink for _,_,ink in layers],
            detail='aqueduct foundation')
    for i in range(24):
        a=tau*(i+.5)/24
        u=V((sin(a),0,cos(a)))
        along=V((cos(a),0,-sin(a)))
        rings=[]
        for y,r,w,d in [(-62.,56.,6.1,7.21),(-55.,54.,5.62,7.54),(-44.,49.,5.,7.),
                        (-18.,45.,3.64,6.2),(-11.,46.,4.38,8.2),(-5.4,52.,5.,7.3)]:
            base=u*r+Y*y
            rings.append([base+along*(x*w)+u*(z*d) for x,z in
                          [(-1,-.5),(-1.,.76),(-.69,1.),(.69,1.),(1.,.76),(1.,-.5)]])
        g.piece(rings,lambda j,k,p: [SHADOW,VEIN,BISQUE,CREAM,VEIN,BISQUE][j],
                STONE,'talus buttress')
        if i%2==0:
            eye=u*54.+Y*(-29.)
            g.disk(eye,u,3.75,6.37,1.23,GOLD,METAL,'spring seal',9)
            g.disk(eye+u*1.07,u,2.57,4.72,.86,LAPIS,STONE,'spring enamel',9)
        for j,(y,r,w) in enumerate([(-48.1,57.,1.39),(-13.1,50.,1.2),(-5.,58.3,1.5)]):
            p=[V((sin(a+tau*(t/4.-.5)/24.)*r,y,cos(a+tau*(t/4.-.5)/24.)*r))
               for t in range(5)]
            g.tube(p,w,BLUE if j==1 else IVORY,STONE,6,'foundation course')


def visibility(g):
    """Cast into the full sculpture from the game-facing side, without a renderer."""
    tree=BVHTree.FromPolygons(g.vertices,g.faces)
    yaw=radians(10.)
    origin=V(PLACEMENT)
    def point(x,y,z):
        return V((x,-z,y))
    def view(p):
        x,y,z=V(p)-origin
        return point(x*cos(yaw)-z*sin(yaw),y,x*sin(yaw)+z*cos(yaw))
    source=view((0,245,22))
    look=radians(37.)
    tilt=radians(5.5)
    def facial(x,y):
        _,_,z=face_at(x,y)
        fwd=(z*cos(tilt)-(y-151.)*sin(tilt))
        return (-5.+x*cos(look)+fwd*sin(look),151.+(y-151.)*cos(tilt)+z*sin(tilt),
                9.-x*sin(look)+fwd*cos(look))
    features={'nose':facial(.0,143.),'lips':facial(.0,137.),
              'left eye':facial(-6.3,150.),'right eye':facial(6.3,150.),
              'brooch':(-5,91,47.),'cuff':(62.35,121.67,37.8),
              'palm':(74.,127.8,38.),'swallow':(89.7,148.,35.9),
              'fingertips':(92.,134.,36.8)}
    front={}
    for name,target in features.items():
        p=point(*target)
        direct=(p-source).normalized()
        hit,_,_,_=tree.ray_cast(source,direct)
        assert hit is not None, name
        front[name]=round((hit-p).length,3)
    print('Distance from reference to first surface',front,flush=True)
    return front


def main():
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    mats=[material('Wind-Bearer, shell limestone and cobalt',.72),
          material('Wind-Bearer, gold leaf',.31,.48),
          material('Wind-Bearer, sun inlays',.27,.22,(1.,.54,.08)),
          material('Wind-Bearer, reverse turquoise glaze',.26,.11,(.011,.205,.42)),
          material('Wind-Bearer, reverse gilding',.36,.31,(.49,.238,.028)),
          material('Wind-Bearer, reverse nacre',.35,.04,(.78,.805,.71))]
    g=Carving('swallow')
    totals={}
    for name,builder in [('terrace',arcade),('halo',aureole),
                         ('pinions',lambda s:[wing(s,d) for d in [-1.,1.]]),
                         ('drapery',robe),('hair',locks),('portrait',face),
                         ('hand',hand),('swallow',bird),('reverse',windrose),('foundation',footing)]:
        start=len(g.faces)
        builder(g)
        totals[name]=sum(len(poly)-2 for poly in g.faces[start:])
    print('Wind-Bearer sections',totals,flush=True)
    checks=visibility(g)
    obj=g.finish(mats)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=ART/'swallow.glb'
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Wind-Bearer.blend'))
    status=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',
                                    use_selection=True,export_yup=True,export_cameras=False,
                                    export_lights=False)
    assert 'FINISHED' in status
    audit=inspect(path,g.parts)
    audit['sections']=totals
    audit['recommended_position']=list(PLACEMENT)
    audit['yaw_degrees']=10
    audit['materials']=[m.name for m in mats]
    audit['distance_to_first_surface']=checks
    audit['bounds_contract']={'x':104,'min_y':-71,'y':215,'z':75,'radius':112}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    low,high,depth=audit['bounds']
    assert max(map(abs,low))<=104. and high[1]<=215. and max(map(abs,depth))<=75.
    assert audit['max_radius']<=112.
    assert high[0]==-71. and len(mats)==audit['primitives']
    assert 100000<=audit['triangles']<=190000
    assert sum(totals.values())==audit['triangles']
    assert all(v<6. for v in checks.values())
    print('PASS swallow',audit['triangles'],'triangles,',audit['primitives'],'draws')

if __name__=='__main__':
    main()
