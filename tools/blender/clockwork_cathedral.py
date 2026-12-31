"""The Cathedral of Noon. Static stonework for both sides of the clock.

Local Godot metres, Y up and +Z toward the approaching flight. The dial,
hands, gears and toothed half-ring are separate parts mounted by the game.
Run python -B tools/world_tour_blender.py clockwork_cathedral.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, bez, blend, material, tone
from meadow_bakery import Mason
from tour_paint import painted_glb

STONE, BRASS, COPPER, LIGHT = range(4)
IVORY, LIME, BUFF, BISQUE = 'fff3d7', 'ffdfaf', 'd48f65', 'efb68c'
ROSE, LAVENDER, PLUM, NIGHT = 'ad635f', '795975', '583549', '231c35'
RUST, BRONZE, GOLD, SUN, FLARE = '803820', 'cd7123', 'ffb925', 'ffd964', 'fff6bb'
AZURE, TEAL, JADE, MINT = '112d49', '155566', '238b8a', '59c4a8'
SIDES = (-1,1)


class Gilder(Mason):
    """Leave sharp facets on chiselled edges. Round the wire and rivet heads."""
    rounded = {'helical mainspring','chased volute','gilt acanthus','orbital band',
               'leaf vein','gold crest stem','bracket lip','crown flashing',
               'gilt rivet','arch rivet','chased bolt','plate rivet','bracket nail',
               'solar orb','gallery baluster','gilt finial','lamp stud','glass stud'}

    def piece(self,rings,colour,mat=STONE,detail='stone',smooth=False):
        super().piece(rings,colour,mat,detail,smooth or detail in self.rounded)


def column(g,x,z,levels,n=12,mat=STONE,name='limestone column'):
    g.tiers([(x,h,z,r,r) for h,r,c in levels],n,[c for h,r,c in levels],
            mat,name,pi/n)


def ledge(g,x,z,w,d,levels,mat=STONE,name='bevelled stone'):
    rings = []
    for y,k,c in levels:
        a,b = w/2+k,d/2+k
        clip = min(a*.27,b*.27,5)
        rings.append([(x+u,y,z+v) for u,v in [
            (-a,b-clip),(clip-a,b),(a-clip,b),(a,b-clip),
            (a,clip-b),(a-clip,-b),(clip-a,-b),(-a,clip-b)]])
    g.piece(rings,lambda j,i,p: levels[j][2],mat,name)


def sweep(g,start,stop,steps,profile,mat,name):
    """Lathe in the vertical plane. Each profile point has radius, Z and paint."""
    rings = []
    for j in range(steps+1):
        a = start+(stop-start)*j/steps
        rings.append([(r*cos(a),r*sin(a),z) for r,z,c in profile])
    g.piece(rings,lambda j,i,p:profile[i][2],mat,name)


def scroll(g,x,y,z,r,phase,hand=1,width=1,paint=GOLD):
    line,radii = [],[]
    for i in range(19):
        u=i/18
        a=phase+hand*tau*u*1.09
        line.append((x+r*(1-.9*u)*cos(a),y+r*(1-.9*u)*sin(a),z+.5*u))
        radii.append(width*(1.32-.91*u))
    g.tube(line,radii,paint,BRASS,6,'chased volute')


def flame(g,x,y,z,r):
    """Pointed gilded pear finial and the collar it rests on."""
    with g.at(x,y,z,scale=r):
        column(g,0,0,[(-.58,1.3,RUST),(.31,1.6,SUN),(.7,.92,BRONZE),
                      (1.47,.57,GOLD),(2.58,1.1,BRONZE),(3.21,.86,SUN),
                      (4.1,.31,GOLD),(6.47,.049,FLARE)],8,BRASS,'gilt finial')


def lantern(g,w,h,full=True):
    """Amber leading set well behind a stone archivolt, with a star fanlight."""
    r=w*.5
    spring=h-r
    def outline(offset):
        rr=r+offset
        return [(-rr,-offset),(rr,-offset)]+[
            (rr*cos(a*pi/10),spring+rr*sin(a*pi/10)) for a in range(11)]
    for distance,depth,paint,mat in [(.82,0,IVORY,STONE),(.35,.45,PLUM,STONE),
                                      (0,.71,BRONZE,BRASS)]:
        g.relief(outline(distance),depth-1.25,depth,paint,'splayed light',mat)
    pane=outline(-.52)
    g.piece([[(x,y,z) for x,y in pane] for z in (.63,.8)],
            lambda j,i,p: 'faba34' if i<2 else 'ff7924',LIGHT,'sun glass')
    lead = '793122'
    g.block(0,h*.48,.96,.33,h*.95,.32,lead,'window mullion',BRASS)
    for y in (spring*.42,spring):
        g.block(0,y,.965,w-.69,.35,.33,lead,'window transom',BRASS)
    if full:
        for sign in SIDES:
            g.tube([(0,spring,.96),(sign*r*.62,spring+r*.65,.96)],
                   .17,lead,BRASS,4,'fanlight')
            g.tube([(0,spring*.12,.94),(sign*r*.8,spring*.45,.94),
                    (0,spring*.87,.94)],.14,RUST,BRASS,4,'diamond leading')
        g.disk((0,spring,.98),Z,.61,.61,.21,SUN,BRASS,'glass stud',6)
    g.block(0,-.77,.02,w+2.36,.71,2.38,LIME,'dripstone')


def barrel(g):
    # One uninterrupted shell backs the entire soffit. Recesses in it are
    # framed with projecting brass ribs that respect the 54 metre opening.
    rings=[]
    for i in range(65):
        a=pi*i/64
        x,h=55.85*cos(a),55.85*sin(a)
        rings.append([(x,h,z) for z in (21.4,16.9,9.2,0,-9.2,-16.9,-21.4)]
                     +[(x,72.4,-21.4),(x,72.4,21.4)])
    g.piece(rings,lambda j,i,p:(BUFF,ROSE,PLUM,NIGHT,PLUM,ROSE,BUFF,BISQUE,LIME)[i],
            STONE,'carved barrel vault')
    # True voussoirs turn inwards towards the viewer flying under the arch.
    for bay in range(19):
        a,b=bay*pi/19+.002,(bay+1)*pi/19-.002
        for sign in SIDES:
            with g.at(0,0,0,0 if sign==1 else pi):
                sweep(g,a,b,3,[(55.9,1.55,PLUM),(55.26,1.96,ROSE),
                               (55.26,15.54,BISQUE),(55.96,16.3,PLUM)],
                      STONE,'soffit voussoir')
                sweep(g,a+.013,b-.013,3,[(55.6,3.54,RUST),(55.18,3.54,GOLD),
                                        (55.1,4.07,BRONZE),(55.1,13.37,PLUM),
                                        (55.18,13.9,GOLD),(55.6,13.9,BRONZE)],
                      BRASS,'inset vault coffer')
                mid=(a+b)*.5
                g.disk((55.26*cos(mid),55.26*sin(mid),8.8),
                       (-cos(mid),-sin(mid),0),1.46,1.46,.76,
                       FLARE if bay%3==0 else GOLD,LIGHT if bay%3==0 else BRASS,
                       'arch rivet',7)
    for z in (-17.8,0,17.8):
        sweep(g,0,pi,56,[(56.1,z-1.67,PLUM),(54.66,z-1.27,BRONZE),
                         (54.1,z-.72,SUN),(54.1,z+.72,GOLD),
                         (54.66,z+1.27,BRONZE),(56.1,z+1.67,RUST)],
              BRASS,'vault binder')


def entry(g):
    # The moving teeth occupy radii 55..65, with the inner surface at Z=22.3.
    sweep(g,0,pi,56,[(55.8,18.8,ROSE),(54.11,20.38,BUFF),(54.11,21.71,IVORY),
                      (55.39,22.01,BISQUE),(65.43,22.01,NIGHT),(65.86,21.3,PLUM),
                      (65.86,18.9,PLUM)],STONE,'gear seat')
    sweep(g,0,pi,56,[(65.45,20.8,RUST),(65.72,23.21,PLUM),(66.42,24.8,IVORY),
                      (67.49,24.8,IVORY),(68,23.91,BUFF),(69,24.17,BISQUE),
                      (69.55,25.21,IVORY),(70.41,25.21,LIME),(70.82,23,ROSE),
                      (70.82,20.71,ROSE)],STONE,'marble triumphal ring')
    sweep(g,0,pi,56,[(67.76,23.69,RUST),(67.85,25.01,GOLD),(68.67,25.01,SUN),
                      (68.79,23.61,BRONZE)],BRASS,'ring fillet')
    for i in range(25):
        a=(i+.5)*pi/25
        g.disk((68.28*cos(a),68.28*sin(a),25.13),Z,.36,.36,.34,FLARE,
               BRASS,'gilt rivet',6)


def foundations(g):
    # Slender, deeply stepped piers fall away into the cloud layer. The
    # stone darkens toward the foot so the central opening retains contrast.
    for side in SIDES:
        with g.at(0,0,0,0 if side==1 else pi):
            ledge(g,86,0,56,37,[(-145,-1,NIGHT),(-110,-1,PLUM),(-66,0,LAVENDER),
                                  (-17,1.5,ROSE),(2,1.5,BISQUE),(6,2.5,IVORY)])
            ledge(g,114,0,29,31,[(-145,-4,NIGHT),(-98,-2,PLUM),(-54,1,LAVENDER),
                                   (15,2,BISQUE),(55,1.5,LIME),(76,.21,BISQUE)])
            g.block(62,-72.55,0,13.2,144.9,41.7,PLUM,'inset jamb')
            for x,z,r in [(57,-18.3,2.7),(57,18.3,2.7),(56.9,0,2.62)]:
                column(g,x,z,[(-145,r,NIGHT),(-84,r,PLUM),(-46,r,LAVENDER),
                              (-20,r,BUFF),(-4,r,LIME),(-2.11,r,BISQUE)],10)
            ledge(g,62.48,0,14.6,42,[(-4,-.37,BRONZE),(-3,.82,GOLD),
                                      (-.3,.82,SUN),(.3,.17,BRONZE)],BRASS,'arch shoe')
            ledge(g,83,0,26,45.5,[(.1,-2,PLUM),(2,0,BUFF),(3.7,.6,IVORY),
                                   (4,-.1,BUFF),(5.3,1.06,LIME),(6,1.2,IVORY)])
            # Tall light wells are visible across the passage as well as
            # from outside. Leave the bottom forty metres in unlit shadow.
            for row in range(10):
                for z in (-9,9):
                    with g.at(55.29,-10.5-row*9,z,-pi/2):
                        g.block(0,0,0,14.72,8.67,.52,
                                blend(BISQUE,NIGHT,min(1,.18+row*.097)),'jamb blocks')
            for z in (-9,9):
                for y in (-49,-24):
                    with g.at(55.18,y,z,-pi/2,scale=.83):
                        lantern(g,7,17,False)
            for sign in SIDES:
                with g.at(0,0,0,0 if sign==1 else pi):
                    x=sign*86
                    for row in range(9):
                        count=4+row%2
                        for k in range(count):
                            color=blend(LIME if (row+k)%3 else BISQUE,PLUM,.13+.091*row)
                            g.block(x+((k+.5)/count-.5)*52,-2.4-row*6.3,20.31,
                                    52/count-.19,6.14,.62,color,'ashlar')
                    for dx in (-15,10):
                        off=x+sign*dx
                        column(g,off,20.6,[(-111,4.4,NIGHT),(-61,4.3,PLUM),
                                          (-23,3.55,ROSE),(-7,3.55,BISQUE),
                                          (-4,4.45,IVORY),(3,4.45,LIME)],9)
                        g.block(off,-5,21.87,10,1.33,5.64,GOLD,'pier tie',BRASS)
                    with g.at(x,-33,20.84):
                        lantern(g,8.5,22)
                    with g.at(sign*116,24,18.01):
                        lantern(g,10.2,19)
                    g.block(sign*116,20.5,16.97,20,2.84,3.65,IVORY,'outer shoulder')
            with g.at(130.17,21,0,pi/2):
                lantern(g,10,23)
            # The flank of the belfry is visible long after passing the
            # clock face. Side pilasters return the same stone courses.
            column(g,102.7,0,[(76,8.24,BUFF),(79.83,10.03,LIME),
                              (83,9.35,BISQUE),(106.72,8.98,IVORY),
                              (109.11,9.9,SUN)],12)
            with g.at(111.31,86.29,0,pi/2):
                lantern(g,7.63,15.3)
            with g.at(130.3,-16,0,pi/2):
                lantern(g,10,22)
            for z in (-10.42,10.42):
                column(g,129,z,[(-102,3.4,NIGHT),(-36,3.62,LAVENDER),
                                (2,3.89,BISQUE),(47,3.2,IVORY),
                                (51,4.24,BUFF),(54,4.45,LIME)],8)
            ledge(g,119,0,23,32,[(12.32,0,ROSE),(14.2,2.04,BISQUE),
                                  (15.2,2.27,LIME),(16.4,1.22,IVORY)])
            ledge(g,120,0,21,32,[(50,0,BUFF),(51,2,LIME),(52.18,3.22,IVORY),
                                  (53.24,3.23,GOLD),(54.61,2.14,IVORY)])
            ledge(g,120,0,20,29,[(72,0,BUFF),(74.1,2.4,IVORY),
                                  (74.83,3.27,LIME),(75.73,3.29,GOLD)])
            for z in (-11,11):
                flame(g,126,76,z,1.3)
            for row in range(7):
                for j in (-1,1):
                    g.block(129.27,-25.63-row*6.26,j*6.76,.76,6,13.27,
                            blend(BISQUE,PLUM,.5+row*.082),'lateral ashlar')


def escapement(g,s):
    """Compression spring and the socket of the separate eighteen-metre wheel."""
    x=80*s
    # Gunmetal in the interstices gives the windings a readable silhouette.
    column(g,x,24,[(5.8,4,PLUM),(8,3.94,RUST),(12,2.73,NIGHT),
                   (31,2.73,NIGHT),(34,4.34,BRONZE),(36,4.73,PLUM)],14,BRASS,'piston')
    for y in (6.32,33.64):
        column(g,x,24,[(y-.49,6.44,RUST),(y+.11,7.01,GOLD),(y+1.09,7.01,SUN),
                        (y+1.76,6.01,BRONZE),(y+2.36,5.64,PLUM)],16,BRASS,'spring seat')
    spring=[]
    for i in range(85):
        t=i/84
        a=s*t*tau*5.25
        spring.append((x+5.49*cos(a),8.67+24.67*t,24+5.49*sin(a)))
    g.tube(spring,1.11,lambda j,i,p: blend(BRONZE,SUN,.59+.4*sin(j*.4)),
           BRASS,7,'helical mainspring')
    with g.at(x,56,0):
        g.disk((0,0,20.21),Z,20.55,20.55,1.89,NIGHT,BRASS,'gear well',36)
        sweep(g,0,tau-.001,40,[(18.68,21.67,PLUM),(19.16,24.63,BRONZE),
                                 (19.93,25.13,SUN),(20.48,24.71,GOLD),
                                 (20.74,22.36,RUST),(20.74,20.12,RUST)],
              BRASS,'wheel race')
        for j in range(12):
            a=j*pi/6
            g.disk((19.94*cos(a),19.94*sin(a),25.12),Z,.49,.49,.32,
                   FLARE,BRASS,'chased bolt',6)
        # Keep the spokes clear. Only the hub meets the rotating part.
        g.disk((0,0,22.22),Z,5.19,5.19,3.65,BRONZE,BRASS,'axle seat')
    # Shoulders of the suspended brackets follow the sweep of the cogs.
    x2=103*s
    column(g,x2,21.47,[(-105,5.43,NIGHT),(-39,5.16,LAVENDER),
                        (1,5.03,BUFF),(3,5.4,BISQUE),(5,6,IVORY),
                        (6,4.8,ROSE),(19,4.33,LIME),
                        (20,5.33,RUST),(24,5.51,SUN),(26,4.7,BRONZE),
                        (29,3.18,BUFF),(70.74,3.18,LIME),(71,4.34,GOLD),
                        (73.81,5.24,BRONZE),(75,5.74,IVORY)],12)
    g.tube(bez((s*85,35,24),(s*99,36,23.7),(s*105,29,23.7),(s*105,17,23),14),
           1.76,BISQUE,STONE,7,'bracket')
    g.tube(bez((s*85,34,25.61),(s*99,35,25.26),(s*104.16,29,25.26),
               (s*104.16,17,24.75),14),.56,GOLD,BRASS,5,'bracket lip')
    scroll(g,s*68.71,34.66,24.36,3.16,0 if s==1 else pi,-s,.78)
    # A secondary sloping cornice extends out to the end of the belfry.
    for h,z,w,color in [(74,21.26,3.43,IVORY),(75.72,23.87,1.25,GOLD)]:
        g.tube(bez((s*106,h,z),(s*119,h,z),(s*112,h-12,z-1),
                   (s*128,h-16,z-5),12),w,color,
               STONE if color==IVORY else BRASS,7,'swept cornice')
    with g.at(s*117,0,18.37):
        column(g,0,0,[(-98,4,NIGHT),(-51,4.7,LAVENDER),(.7,5.3,BUFF),
                       (1.4,5.67,LIME),(2.8,6.36,IVORY),(4.1,4.82,BUFF),
                       (14.9,4.62,BISQUE),(18.2,6.83,IVORY)],9)
        g.block(0,48.17,.3,16.03,1.23,3.56,GOLD,'cap line',BRASS)
    for x0 in (110.5,122.4):
        column(g,x0*s,18.43,[(18.96,2.66,BISQUE),(21,2.53,LIME),(22.18,1.73,BUFF),
                            (46,1.69,IVORY),(48.77,2.62,BUFF),(50,2.39,LIME)],8)
    flame(g,114*s,76,14,1.18)


def haunch(g,s):
    # A carved field growing out of the outer curve of the arch. Its volutes
    # relieve the transition from ivory masonry to the dark winding chambers.
    field=[(14,70.46),(28,65.69),(41,58.11),(52,49.46),(56,44.75),
           (61,44.36),(58,57),(60,67.11),(57.57,74.94),(30,74.81)]
    g.relief([(s*x,y) for x,y in field],19.7,21.94,BUFF,'haunch')
    inset=[(28.8,69.91),(44.6,60.37),(53.24,52.94),(54.54,63.41),
           (52,70.53),(36.61,71.37)]
    g.relief([(s*x,y) for x,y in inset],21.4,22.26,PLUM,'volute ground')
    scroll(g,s*46.08,65.16,23.11,5.82,0 if s>0 else pi,-s,1.21,BISQUE)
    scroll(g,s*46.08,65.16,24.17,5.82,0 if s>0 else pi,-s,.49,GOLD)
    vine=bez((s*25,71.37,23.29),(s*32,69.89,23.36),(s*39,77.36,23.3),
             (s*51.41,67.31,23.52),9)
    g.tube(vine,[.21,.52,.82,1.12,1.51,1.67,1.77,1.79,1.52,1.33],
           IVORY,STONE,6,'crown leaf')
    g.tube([v+Z*1.23 for v in vine],.49,SUN,BRASS,5,'leaf edge')
    g.disk((s*55.73,69.77,22.42),Z,2.61,2.61,1.31,GOLD,BRASS,'corner rosette',9)
    g.disk((s*55.73,69.77,23.77),Z,1.76,1.76,.73,TEAL,COPPER,'rosette center',8)
    with g.at(80*s,0,0):
        # Tall recessed, dark ribs frame the suspension spring.
        for k in SIDES:
            g.block(k*10.23,18.17,20.68,1.12,24.79,1.72,RUST,'winding slide',BRASS)
            g.block(k*10.23,18.17,21.58,.33,24.79,.27,GOLD,'slide edge',BRASS)
        for y in (11,16,21,26):
            g.disk((s*14.41,y,20.51),Z,.94,.94,.64,BRONZE,BRASS,'plate rivet',6)


def crest(g):
    """Panel-beaten verdigris crown. Cut a double ogee from the side of the roof."""
    ridge = [(0,171.3),(5,170.4),(11,168),(17,165.7),(23,164.84),
             (29,164.67),(34,163.6),(38,161.6),(41.5,157.9),
             (45,152.38),(49.5,146.84),(52.73,144.57),(57,143.28),
             (60,142.81),(64,140.59),(68,137.42),(72.48,135.7)]
    rings=[]
    for x,h in [(-u,y) for u,y in reversed(ridge[1:])]+ridge:
        base=147-.0041*x*x
        rings.append([(x,base-5.41,15.9),(x,base,21.23),(x,base+4.1,21.54),
                      (x,.5*(base+h),17.88),(x,h-2.8,11.76),(x,h,4.3),
                      (x,h,-4.3),(x,h-2.8,-11.76),(x,.5*(base+h),-17.88),
                      (x,base+4.1,-21.54),(x,base,-21.23),(x,base-2,-15.9)])
    palette=(AZURE,TEAL,JADE,TEAL,JADE,MINT,MINT,JADE,TEAL,JADE,TEAL,AZURE)
    g.piece(rings,lambda j,i,p:tone(palette[i],.88+.29*cos(.72*j+.13*i)),
            COPPER,'S-curve crown')
    for face in SIDES:
        with g.at(0,0,0,0 if face==1 else pi):
            for j in range(1,len(rings)-1):
                if j%2==0 or abs(j-16)<=6:
                    line=[V(p)+Z*.37 for p in rings[j][1:6]]
                    g.tube(line,[.67,.47,.31,.36,.52],MINT,COPPER,5,'standing seam')
            g.tube([(r[4][0],r[4][1]+1.69,10.38) for r in rings],
                   1.53,TEAL,COPPER,8,'curved ridge')
            g.tube([(r[4][0],r[4][1]+2.92,9.38) for r in rings],
                   .69,GOLD,BRASS,6,'crown flashing')
            for s in SIDES:
                for x,y,rad in ((28,160.94,4.16),(56.95,139.66,3.21)):
                    scroll(g,s*x,y,13.3,rad,pi*.55,s,1.15,TEAL)
                    scroll(g,s*x,y,14.31,rad,pi*.55,s,.43,SUN)
                    flame(g,s*x,y+rad+.18,11.86,.86)
                line=[]
                for j in range(6,17):
                    x,h=ridge[j]
                    y=147-.0041*x*x
                    line.append((s*x,y+.35,21.66))
                g.tube(line,1.77,BUFF,STONE,6,'curved eave')
                g.tube([V(p)+Z*1.09+Y*.96 for p in line],.68,SUN,BRASS,5,'gilt eave')
    for s in SIDES:
        x=s*48.17
        column(g,x,0,[(125,4.8,BISQUE),(150,3.34,LIME),(152,4.1,IVORY),
                      (154,3.11,GOLD)],8)
        flame(g,x,154,0,1.14)


def dial_casing(g):
    with g.at(0,113,0):
        # Broad flat mounting pad against the independent clock back at Z=23.
        g.piece([[(r*cos(i*tau/64),r*sin(i*tau/64),z) for i in range(64)]
                 for r,z in ((44.1,17.18),(44.1,22),(40.27,22.96))],
                AZURE,STONE,'clock seat')
        sweep(g,0,tau-.0005,88,[(41.01,20.08,PLUM),(41.26,22.84,RUST),
                                  (41.47,24.11,GOLD),(42.17,24.16,SUN),
                                  (42.88,23.21,BRONZE),(43.34,23.94,GOLD),
                                  (44.32,23.21,RUST),(44.58,20.03,RUST)],
              BRASS,'gilt dial bezel')
    for s in SIDES:
        # Acanthus leaves taper from a short stem to an outward point. The
        # crimped gold edge repeats the roof silhouette above the clock.
        for i in range(3):
            pts=bez((s*(i*7+.4),159-i*2,22.76),(s*(i*7+6),167-i*2,22.76),
                    (s*(i*7+12),157-i*2.6,22.74),(s*(i*7+17),160-i*2.72,22.74),13)
            g.tube(pts,[.42+1.34*abs(sin(pi*j/13))**.86 for j in range(14)],
                   GOLD,BRASS,7,'gilt acanthus',wide=.7)
            g.tube([p+Z*.96 for p in pts],.38,SUN,BRASS,4,'leaf vein')
        scroll(g,35*s,147.28,22.71,5.04,.28 if s>0 else pi-.28,-s,1.03)
        scroll(g,39*s,76.97,23.67,5.41,1 if s>0 else pi-1,-s,1.22)
        g.tube(bez((s*39,83.01,23.51),(s*35.92,82.58,23.51),
                   (s*36.65,88.22,23.51),(s*33,88.15,23.51),10),
               [.11+.99*sin(i*pi/10) for i in range(11)],GOLD,BRASS,5,'clock tail')
        column(g,45.91*s,21.89,[(81,3,BISQUE),(84.98,2.39,IVORY),
                                 (87,1.71,BUFF),(126.7,1.71,IVORY),
                                 (129.4,2.61,BUFF),(133,3,GOLD)],10)
    g.tube([(0,155.83,23.81),(0,160,23.21),(0,164.41,21.01),(0,170.18,9.3)],
           [1.61,2.38,1.61,.83],GOLD,BRASS,8,'gold crest stem')


def armillary(g,hero=False):
    """Open meridians with the sun at the crossing of the axes."""
    steps=40 if hero else 20
    g.disk((0,0,0),Z,3.7,3.7,3.63,SUN,BRASS,'solar orb',14)
    g.disk((0,0,0),-Z,3.7,3.7,3.63,GOLD,BRASS,'solar orb',14)
    for i,(u,v) in enumerate(((9*X,8.9*Y),(6*X+6*Z,8.65*Y),
                              ((15 if hero else 10)*X,3.54*Y+9*Z),
                              (9.91*X+4.1*Y,8.41*Z-3.1*Y))):
        if not hero and i==3:
            break
        pts=[u*cos(j*tau/steps)+v*sin(j*tau/steps) for j in range(steps+1)]
        g.tube(pts,.49 if hero else .64,GOLD,BRASS,6 if hero else 4,'orbital band')
    g.tube([(0,-9.4,0),(0,9.1,0)],.74,BRONZE,BRASS,8,'astrolabe axis')
    if hero:
        for i in range(12):
            a=i*tau/12
            g.tube([(q*cos(a),q*sin(a),.66) for q in (2.54,4.04,5.87+i%2)],
                   [.31,.81,.054],SUN,BRASS,5,'sun ray')
        flame(g,0,8.37,0,.46)
        for s in SIDES:
            g.tube(bez((s*4,-8.14,1),(s*6,-5.31,1),(s*9,-9,1),
                       (s*13.76,-11.73,1),8),.85,GOLD,BRASS,6,'globe stand')


def clock_bay(g,s):
    x=55.94*s
    with g.at(x,0,0):
        # Stained glass above, a small orrery in the shadowed loggia below.
        g.relief([(-9,77),(9,77),(9,121),(5,127),(0,129.9),
                  (-5,127),(-9,121)],16.7,20.68,PLUM,'shadow niche')
        g.block(0,91,20.44,17.43,17.67,1.28,NIGHT,'orrery niche')
        with g.at(0,102.96,20.99):
            lantern(g,11.63,20.29)
        g.block(0,100.39,21.24,17.6,1.2,3.3,IVORY,'transom')
        with g.at(0,90.3,22.22,scale=.62):
            armillary(g)
        for j in range(7):
            column(g,2.29*(j-3),24.57,[(77.43,.71,PLUM),(79.88,.44,GOLD),
                                       (82.09,.58,PLUM)],5,BRASS,'balustrade')
        g.block(0,82.23,24.51,18.11,.64,.81,SUN,'gallery rail',BRASS)
        g.block(0,77.88,22.07,21.64,1.84,7.91,LIME,'gallery')
        for j in range(3):
            g.block((j-1)*6.4,76.44,22.9,3.16,1.47,4.74,BUFF,'corbel')
        arc=bez((-9.34,120.87,21.7),(-7,131.42,21.74),(7,131.42,21.74),
                (9.34,120.87,21.7),13)
        g.tube(arc,1.59,LIME,STONE,6,'pendant arch')
        g.tube([p+Y*1.03+Z*.94 for p in arc],.77,GOLD,BRASS,5,'archivolt')
        g.disk((0,129.72,21.46),Z,1.98,2.37,1.33,BRONZE,BRASS,'window crown',8)
        g.disk((0,129.72,22.79),Z,1.25,1.67,.75,SUN,BRASS,'window crown',8)
        for j in range(6):
            g.block((j-2.5)*2.23,104.98,22,.63,5.18,1.27,
                    PLUM,'gallery baluster',BRASS)
        g.block(0,107.51,22.48,15,.58,1.7,GOLD,'gallery rail',BRASS)


def spire(g):
    roof=[(148,10.3,AZURE),(149.3,10.67,JADE),(151.1,9.23,JADE),
          (153,7.7,TEAL),(157,6.14,JADE),(163.4,5.02,TEAL),
          (164.13,5.61,MINT),(164.95,4.71,AZURE),(174.38,1.7,JADE)]
    column(g,0,0,roof,12,COPPER,'copper spire')
    for i in range(8):
        a=tau*i/8
        line=[(r*cos(a),y,r*sin(a)) for y,r,c in roof]
        g.tube(line,.34,TEAL if i%2 else MINT,COPPER,4,'raised copper seam')
    column(g,0,0,[(173.37,1.83,BRONZE),(174.32,2.04,GOLD),(175.5,1.68,SUN)],
           10,BRASS,'spire collar')
    flame(g,0,175.4,0,1.42)


def belfry(g,large):
    # The slimmer flank belfry has a round copper cap, the main one carries
    # a pierced lantern and a much taller broken-pitch spire.
    radius,top=(13.66,119) if large else (11.17,109)
    column(g,0,0,[(74.78,radius-.46,ROSE),(77.5,radius+1.07,IVORY),
                   (79.82,radius+.92,BISQUE),(82.5,radius+.34,LIME),
                   (84.2,radius*.87,BUFF),(top-6,radius*.86,IVORY),
                   (top-3.16,radius*.89,BISQUE),(top-1.42,radius+.26,LIME),
                   (top-.41,radius+1,IVORY),(top+.86,radius+.61,BISQUE)],16)
    for y in (80.1,top-.74):
        column(g,0,0,[(y,radius+.76,RUST),(y+.57,radius+1.34,SUN),
                      (y+1.18,radius+.82,GOLD)],16,BRASS,'bell cornice')
    for a in (-pi/3,0,pi/3):
        with g.at(0,0,0,a):
            with g.at(0,89 if large else 87,radius*.875):
                lantern(g,7.46 if large else 6.24,18.57 if large else 13.2,a==0)
            column(g,0,radius*.87,[(top-5.16,1.64,BUFF),(top-3.22,2.34,IVORY),
                                   (top-1.91,2.11,BRONZE)],8,STONE,'hood bracket')
            g.disk((0,top-3.24,radius*.87+2.06),Z,.69,.69,.56,
                   GOLD,BRASS,'bracket nail',6)
    for i in (-3,-1,1,3):
        a=i*pi/6
        x,z=radius*.86*sin(a),radius*.86*cos(a)
        column(g,x,z,[(81.67,2.38,BUFF),(84.26,2.02,IVORY),(85.09,1.57,BISQUE),
                      (top-6.49,1.48,IVORY),(top-3.12,2.44,BUFF),
                      (top-1.13,2.46,IVORY)],8)
        column(g,x,z,[(top-5.7,2.13,BRONZE),(top-5,2.46,SUN),
                      (top-4.27,2.41,GOLD)],8,BRASS,'capital')
    if large:
        column(g,0,0,[(119.33,11.94,ROSE),(121.73,11.98,IVORY),
                      (137.58,11.21,LIME),(138.1,12.63,BISQUE),
                      (139.49,13.01,IVORY),(140.12,12.53,BUFF),
                      (141,12.51,SUN)],16)
        for a in (-pi/3,0,pi/3):
            with g.at(0,0,0,a):
                with g.at(0,125.41,11.6):
                    lantern(g,4.57,9.39,False)
                column(g,5.66,9.95,[(122,1.69,BUFF),(123.44,1.16,IVORY),
                                     (136.83,1.13,LIME),(138.5,1.95,BISQUE)],8)
        column(g,0,0,[(140.63,8.44,AZURE),(149.31,8.1,TEAL)],12,COPPER,
               'spire base')
        with g.at(0,142.02,8.18,scale=.72):
            lantern(g,4.44,6.34,False)
        spire(g)
    else:
        column(g,0,0,[(108.92,11.8,AZURE),(111.43,11.69,JADE),
                       (115.29,9.67,TEAL),(118.82,4.93,MINT),(119.37,2,TEAL)],
               12,COPPER,'side cupola')
        for i in range(6):
            with g.at(0,0,0,i*pi/3):
                g.tube([(0,110,11.9),(0,115.51,9.91),(0,119.21,4.5),(0,120,1.7)],
                       .43,GOLD,BRASS,4,'little dome rib')
        flame(g,0,119.58,0,.95)


def facade(g):
    entry(g)
    dial_casing(g)
    for s in SIDES:
        escapement(g,s)
        haunch(g,s)
        clock_bay(g,s)
        with g.at(101*s,0,10.62):
            belfry(g,False)
        with g.at(79.18*s,0,14.2):
            belfry(g,True)


def cathedral(g):
    foundations(g)
    barrel(g)
    # Full thickness behind the windows and machine beds. The central curved
    # roof returns across the ridge to a fully articulated outbound face.
    g.relief([(-73.3,70),(73.3,70),(73.3,121),(61,132),(28,145),
              (0,156),(-28,145),(-61,132),(-73.3,121)],-17.6,17.6,BUFF,'nave')
    for s in SIDES:
        g.block(s*81.57,40,0,52.37,76,40.83,PLUM,'machinery chamber')
        ledge(g,s*89.84,0,56.67,43,[(70.91,0,ROSE),(73.42,2.34,BISQUE),
                                     (75.53,2.91,IVORY),(77,1.88,LIME)],
              STONE,'belfry terrace')
        column(g,s*78,0,[(77,19.21,BUFF),(125,16.11,BISQUE),
                          (139.28,11,IVORY)],14)
        with g.at(0,0,0,0 if s==1 else pi):
            facade(g)
    crest(g)
    with g.at(0,176.43,0):
        armillary(g,True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g=Gilder('Cathedral of Noon | Fixed masonry')
    cathedral(g)
    obj=g.finish([material('Apricot limestone',.71),
                  material('Fire gilding',.33,.36),
                  material('Verdigris copper',.48,.14),
                  material('Honey panes',.31,.08,(.39,.125,.009))],
                 release_geometry=True)
    bpy.context.view_layer.update()
    mesh=obj.data
    mesh.calc_loop_triangles()
    assert len(mesh.loop_triangles)<=125000
    for triangle in mesh.loop_triangles:
        assert triangle.area>1e-8
        # Blender Z is vertical. Clip the entire face to the height of the
        # race line so large slanted faces cannot bridge the safe corridor.
        points=[mesh.vertices[i].co for i in triangle.vertices]
        xs=[v.x for v in points if v.z<29]
        if xs:
            for a,b in zip(points,points[1:]+points[:1]):
                if (a.z<29)!=(b.z<29):
                    xs.append(a.x+(b.x-a.x)*(29-a.z)/(b.z-a.z))
            assert min(xs)>=44 or max(xs)<=-44
    path=ROOT/'godot/art/clockwork/cathedral.glb'
    path.parent.mkdir(parents=True,exist_ok=True)
    painted_glb(obj,path)
    xyz=[(x,z,-y) for x,y,z in obj.bound_box]
    print('bounds',list(map(min,zip(*xyz))),list(map(max,zip(*xyz))))
    print(len(obj.data.loop_triangles),'triangles',len(obj.data.materials),'materials',
          path.stat().st_size,'bytes')


if __name__=='__main__':
    main()
