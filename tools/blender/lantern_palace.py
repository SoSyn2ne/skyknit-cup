"""Moon Reader Court, the royal observatory above the plum ridge.

Y up, +Z faces the canal. The white central stair rises between the archives
and the great meridian instrument. The rear has its own star watch gallery.
Run tools/world_tour_blender.ps1 -Model lantern_palace.
"""
import json
from math import sin, cos, pi, tau
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, material, tone, X, Y, Z
from lantern_hall import Hall, STONE, METAL, TIMBER, TILE, COLOR, FLAME, PAPER, SIDES

from tour_paint import painted_glb

ART = ROOT/'godot/art/lantern'
QA = ROOT/'artifacts/grand-prix/world-tour/qa/lantern_palace'
WHITE, CLOUD, MARBLE, GREY, ROCK = 'fff8df','f8e3d7','ddc9bb','ada0ae','646582'
NIGHT, INDIGO, LILAC, COBALT, CELESTE = '101333','24214e','6261a6','344b91','7999d6'
BLACK, CHERRY, PLUM, RUBY, RED = '2e1830','621831','a02039','bb2a36','ef4f31'
MINT, TEAL, TURQUOISE, LEAF = '74debd','15565b','1b9087','329955'
BRONZE, GOLD, SUN, PEACH, AMBER = 'ad6226','eea235','ffdf78','fcc080','ff7926'


def wall(g,x,y,z,s,side=False):
    if side:
        g.place = lambda p: V((x+p[2]*s,y+p[1],z-p[0]*s))
    else:
        g.front(x,y,z,s)


def arc(g,p,u,v,r,d,c,slot,n=32,part='orbit',t0=0.,t1=tau-.002):
    # Raised, faceted brass bands stay legible when seen edge-on.
    normal = u.cross(v).normalized()
    sections = []
    for i in range(n+1):
        t = t0+(t1-t0)*i/n
        axis = u*cos(t)+v*sin(t)
        sections.append([V(p)+axis*(r+dr*d)+normal*(dz*d) for dr,dz in
                         ((-.91,-.64),(.81,-.77),(1.,.23),(.47,1.),(-.58,1.),(-1.,.17))])
    g.piece(sections,lambda j,i,p:tone(c,(.66,.61,.83,1.12,1.,.89)[i]),slot,part)


def octagon(g,x,z,w,d,bevel,levels,part='terrace',mat=STONE):
    rings = []
    for y,k,c in levels:
        a,b = w+k,d+k
        rings.append([(x+u,y,z+v) for u,v in
                      ((-a+bevel,-b),(a-bevel,-b),(a,-b+bevel),(a,b-bevel),
                       (a-bevel,b),(-a+bevel,b),(-a,b-bevel),(-a,-b+bevel))])
    g.piece(rings,lambda j,i,p:levels[j][2],mat,part)


def wall_relief(g,width,count):
    # Scalloped screens alternate between the pale stone piers.
    pitch = width/count
    for i in range(count):
        x = (i+.5)*pitch-width*.5
        h = 3.43
        g.panel([(x+pitch*u,h*v) for u,v in ((-.4,-1),(.4,-1),(.45,.07),
                (.3,.68),(0,1.),(-.3,.68),(-.45,.07))],.38,1.07,GREY,STONE,'niche')
        for s in SIDES:
            g.petal((x,-1.89,1.03),(x+s*pitch*.39,.63,1.17),1.11,.49,MARBLE,STONE,'cloud')
            g.petal((x,-1.87,1.12),(x+s*pitch*.15,1.56,1.26),.91,.57,CLOUD,STONE,'lily')
        g.box(x-pitch*.5,0,.41,1.28,8.3,1.46,WHITE,STONE,'pier')


def rail(g,width,count):
    g.box(0,1.87,0,width,.66,.73,MARBLE,STONE,'middle rail')
    g.box(0,3.62,0,width,.82,1.19,CLOUD,STONE,'handrail')
    for i in range(count+1):
        x = i*width/count-.5*width
        g.box(x,2.14,0,1.19,5.01,1.23,MARBLE,STONE,'baluster')
        g.box(x,4.57,0,1.71,.79,1.74,WHITE,STONE,'cap')
        if i%3==0:
            g.turn(x,0,[(4.86,.69,GREY),(5.46,1.06,CLOUD),(6.61,.25,WHITE)],
                   6,STONE,'peach')


def stair(g,x,z0,z1,base,top,w,count,ceremonial=False):
    # Two independent rising parapets tie the front landings to the wall.
    dz,dy = (z0-z1)/count,(top-base)/count
    for i in range(count):
        y = base+(i+1)*dy
        z = z0-(i+.5)*dz
        g.box(x,(base+y-1.4)*.5,z,w*2.03,y-base+1.4,dz+.078,
              CLOUD if i%2 else MARBLE,STONE,'stair')
        g.box(x,y+.05,z+dz*.41,w*2.06,.23,.45,WHITE,STONE,'nosings')
    for s in SIDES:
        u = x+w*s
        g.beam((u,base+.44,z0),(u,top+.44,z1),2.18,2.6,GREY,STONE,'cheek')
        g.beam((u,base+3.2,z0),(u,top+3.2,z1),1.13,1.43,CLOUD,STONE,'raking rail')
        for j in range(7):
            t = j/6
            z = z0*(1.-t)+z1*t
            y = base*(1.-t)+top*t
            g.box(u,y+1.68,z,1.59,4.92,1.48,MARBLE,STONE,'parapet')
            g.box(u,y+4.3,z,2.1,.69,1.93,WHITE,STONE,'parapet cap')
            if ceremonial:
                g.turn(u,z,[(y+4.46,.69,BRONZE),(y+5.37,.97,SUN),
                            (y+6.51,.16,GOLD)],7,METAL,'bud')
    if ceremonial:
        g.beam((x,base+1.05,z0),(x,top+1.05,z1),7.4,.92,INDIGO,TILE,'dragon ramp')
        for j in range(20):
            t = (j+.5)/20
            z = z0*(1.-t)+z1*t
            y = base*(1.-t)+top*t
            for s in SIDES:
                g.beam((x,y+1.59,z),(x+s*2.93,y+2.1,z-1.04),.4,.34,
                       GOLD if j%3 else MINT,METAL,'ramp feather')


def terraces(g):
    octagon(g,0,-1.,127.7,69.1,9.6,[(-38.,2.11,ROCK),(-24.,1.51,GREY),
            (-18.,1.33,ROCK),(-16.,2.1,MARBLE),(-5.,.46,GREY),
            (-1.05,1.43,CLOUD),(.07,1.29,WHITE)])
    octagon(g,0,-8.,121.6,55.88,7.1,[(-.34,1.,GREY),(1.31,.21,ROCK),
            (3.07,.76,MARBLE),(12.74,.08,CLOUD),(13.47,1.41,GREY),
            (14.76,1.53,WHITE)])
    octagon(g,0,-10.,68.62,36.1,5.7,[(12.3,1.6,GREY),(17.47,.54,CLOUD),
            (23.71,.52,GREY),(24.38,1.41,MARBLE),(25.67,1.42,WHITE)])
    for s in SIDES:
        wall(g,s*121.78,7.74,-8.,s,True)
        wall_relief(g,94.,5)
        wall(g,0,7.74,-8.+55.92*s,s)
        wall_relief(g,226.,12)
        wall(g,s*123.37,14.83,-6.66,s,True)
        rail(g,93.,10)
        wall(g,-s*79.,14.82,-61.84,-1)
        rail(g,69.4,7)
        wall(g,s*94.,14.82,47.97,1)
        rail(g,42.64,5)
        wall(g,s*42.23,25.67,25.91,1)
        rail(g,32.13,4)
        g.place = V
    stair(g,0.,71.,46.7,0.,14.8,22.7,18,True)
    stair(g,0.,45.,25.31,14.81,25.68,18.,14,True)
    for s in SIDES:
        stair(g,s*63.,66.1,46.9,.22,14.91,7.91,15)
    # A balcony at the rear looks out over the cypresses on the ridge.
    wall(g,0,25.71,-46.12,-1)
    rail(g,124.,14)
    g.place = V


def gallery(g,w,h,n,ornate):
    dx = w/n
    g.box(0,h-.55,0,w+4.,1.76,4.31,CHERRY,TIMBER,'lintel')
    g.box(0,h-2.28,.54,w+4.1,2.11,3.43,TEAL,COLOR,'green band')
    g.box(0,h-3.47,.75,w+4.,.49,3.36,GOLD,METAL,'gold ribbon')
    g.box(0,1.16,.31,w+4.34,2.16,3.22,PLUM,TIMBER,'sill')
    for j in range(n+1):
        x = -w/2+dx*j
        g.box(x,h*.5,1.69,1.42,h,1.83,RUBY,TIMBER,'column')
        g.box(x,h-3.3,1.98,2.41,1.63,2.57,RED,TIMBER,'capital')
        g.box(x,h-1.67,2.36,3.41,.89,3.14,GOLD,METAL,'cloud arm')
        if j==n:
            continue
        x += .5*dx
        # The tall paper doors are set back in a white plaster reveal.
        hi = h-6.17
        lo = 5.11
        g.box(x,(lo+hi)/2,.72,dx*.74,hi-lo,.9,PEACH if j%3 else AMBER,PAPER,'moon paper')
        for s in SIDES:
            g.box(x+s*dx*.362,(lo+hi)/2,1.42,.54,hi-lo+.16,.84,CHERRY,TIMBER,'jamb')
        for y in (lo,hi,lo+(hi-lo)*.64):
            g.box(x,y,1.46,dx*.78,.61,.56,PLUM,TIMBER,'muntin')
        for k in (-1,0,1):
            g.box(x+k*dx*.18,(lo+hi)/2,1.31,.26,hi-lo,.29,BRONZE,METAL,'lattice')
        if ornate:
            g.panel([(x-dx*.3,h-2.19),(x,h-3.22),(x+dx*.3,h-2.19),(x,h-1.17)],
                    2.36,.36,RED,COLOR,'lozenge')
            g.panel([(x-1.51,h-2.19),(x,h-2.91),(x+1.51,h-2.19),(x,h-1.48)],
                    2.63,.19,SUN,COLOR,'lozenge')


def house(g,x,y,z,w,d,h,n,m):
    g.box(x,y+h*.5,z,w*2.,h,d*2.,WHITE,STONE,'limewash')
    for s in SIDES:
        wall(g,x,y,z+s*d,s)
        gallery(g,w*2.,h,n,True)
        wall(g,x+s*w,y,z,s,True)
        gallery(g,d*2.,h,m,False)
        g.place = V
    g.box(x,y+h+.48,z,w*2+6.82,1.1,d*2.+5.81,INDIGO,TIMBER,'ceiling')


def halls(g):
    house(g,0.,25.69,-11.74,59.23,27.47,31.04,9,4)
    house(g,0.,63.1,-10.,37.84,21.72,28.83,6,3)
    house(g,0.,94.68,-10.,37.12,21.08,27.11,6,3)
    house(g,-96.46,14.86,-8.,22.13,28.48,24.6,3,4)
    for h in (65.3,93.42):
        g.box(0,h,-10.,88.27,2.25,54.64,CHERRY,TIMBER,'star watch')
        g.box(0,h+.91,-10.,89.01,.69,55.23,GOLD,METAL,'balcony lip')
        wall(g,0,h+1.27,-36.94,-1)
        rail(g,86.6,9)
        for s in SIDES:
            wall(g,s*43.,h+1.27,-10.,s,True)
            rail(g,54.12,6)
        g.place = V


def bird(g,x,y,z,s):
    # The two gilded magpies on the ridge lift their long tails towards
    # each other. Gold edges and a pierced beak silhouette against the moon.
    g.place = lambda p:V((x+s*p[0],y+p[1],z+s*p[2]))
    g.tiers([(-.27,.34,0,.94,.81),(-.66,1.12,0,2.37,1.28),(.1,2.28,0,2.14,1.49),
             (.84,2.93,0,1.48,1.17),(1.88,3.84,0,.97,.89),(2.48,4.76,0,1.21,1.03),
             (2.67,5.62,0,1.14,.89),(2.56,6.04,0,.66,.63)],
            9,[BRONZE,GOLD,SUN,GOLD,BRONZE,GOLD,SUN,GOLD],METAL,'magpie')
    g.panel([(3.23,4.96),(5.87,5.27),(3.27,5.71)],0,.56,SUN,METAL,'beak')
    for k in SIDES:
        g.disk((3.,5.38,k*.91),Z*k,.24,.27,.13,INDIGO,TILE,'eye',6)
        g.petal((1.41,1.71,1.08*k),(-3.56,3.1,1.48*k),.89,.51,SUN,METAL,'wing')
        for j in range(3):
            g.petal((-1.,1.54,k*.47),(-7.46+j*.74,4.19-j*1.03,k*.93),
                    .46,.28,GOLD if j%2 else SUN,METAL,'tail')
    g.place = V


def roof(g,x,y,z,w,d,rise,lift,n,finial):
    def point(a,t,s):
        width = w*(1.-.24*t)
        h = y+rise*(.26*t+.74*t*t)+lift*abs(a)**3.17*(1.-.61*t)
        return V((x+a*width,h,z+s*d*(1.-t)))

    steps = (0.,.17,.36,.61,.83,1.)
    for s in SIDES:
        panels = []
        for j in range(n+1):
            a = 2.*j/n-1.
            path = [point(a,t,s) for t in steps]
            panels.append(path+[p-Y*1.09 for p in reversed(path)])
        g.piece(panels,lambda j,i,p: (INDIGO if i>=6 else LILAC if j%3==1 else COBALT),
                TILE,'glazed field')
        for j in range(n):
            a = 2.*(j+.5)/n-1.
            path = [point(a,t,s)+Y*.37 for t in steps]
            path[0] += s*Z*.53
            g.tube(path,[.93,.87,.81,.78,.72,.69],(LILAC,COBALT,INDIGO,COBALT)[j%4],
                   TILE,5,'cover tile')
            g.disk(path[0]+Z*s*.11,Z*s,.86,.86,.29,CELESTE if j%4==1 else INDIGO,
                   TILE,'tile end',5)
            g.beam(point(a,.03,s)-Y*1.46,point(a,.41,s)-Y*1.61,
                   1.16,1.12,TEAL if j%2 else RUBY,TIMBER,'rafter')
        for k in SIDES:
            path = [point(k,t,s)+Y*.74 for t in steps]
            path[0] += V((.81*k,1.31,.77*s))
            g.tube(path,[1.12,1.43,1.31,1.28,1.26,1.14],LILAC,TILE,8,'ridge return')
            g.tube([p+Y*1.06 for p in path],.31,CLOUD,TILE,5,'ridge bead')
        front = [point(j/10-1.,0.,s)-Y*1.63 for j in range(21)]
        g.tube(front,.71,CHERRY,TIMBER,6,'swept eave')
        g.tube([p-Y*.57 for p in front],.27,SUN,METAL,4,'gilt eave')
        # Triangular end boards, filled with a moon window, close each gable.
        rings = []
        for t in (0.,.16,.34,.54,.72,.84,.985):
            p,q = point(s,t,-1),point(s,t,1)
            h = y-1.39
            rings.append([(p.x,p.y-.37,p.z),(p.x,q.y-.37,q.z),
                          (p.x,h,q.z),(p.x,h,p.z)])
        g.piece(rings,lambda j,i,p:CLOUD if i in (0,1) else RED,
                TIMBER,'plaster return')
        wall(g,x+s*w*.814,y+rise*.38,z,s,True)
        r = rise*.32
        g.tube([(0,0,-w*.088),(0,0,.11)],r,GOLD,METAL,20,'window frame')
        g.disk((0,0,.04),Z,.88*r,.88*r,.34,PEACH,PAPER,'moon window',15)
        arc(g,(0,0,.29),X,Y,.87*r,.27,PLUM,TIMBER,18,'window return')
        for t in (-.42,0.,.42):
            v = r*.79*(1.-abs(t)*.31)
            g.box(t*r,0,.51,.25,v*2.,.28,CHERRY,TIMBER,'muntin')
            g.box(0,t*r,.51,v*2.,.25,.28,CHERRY,TIMBER,'muntin')
        g.place = V
        # A dark cornice pockets the second line of flying brackets.
        g.box(x+s*w*.78,y-1.39,z,w*.37,1.31,d*1.78,TEAL,TIMBER,'gable cornice')
        if finial:
            p = point(s,1.,1)
            bird(g,p.x,p.y+1.64,p.z,s)
    ridge = [point(j/12-1.,1.,1)+Y*.84 for j in range(25)]
    g.tube(ridge,1.34,INDIGO,TILE,9,'tile ridge')
    g.tube([p+Y*1.11 for p in ridge],.41,CLOUD,TILE,6,'frosted bead')


def crowns(g):
    roof(g,0.,58.83,-11.74,74.8,42.12,13.74,6.36,36,False)
    roof(g,0.,123.71,-10.,54.8,36.8,14.64,5.74,27,True)
    roof(g,-96.46,41.12,-8.,31.21,39.74,9.81,4.43,15,True)
    # Central chased-gold finial rises above the magpies on either end.
    g.turn(0,-10.,[(139.31,3.35,BRONZE),(140.87,2.81,SUN),(141.54,1.18,GOLD),
                    (143.64,2.74,BRONZE),(144.93,2.21,SUN),(146.51,.71,GOLD),
                    (149.97,.11,SUN)],12,METAL,'star finial')


def star(g,x,y,z,r,c=WHITE,mat=FLAME):
    rays = [(x+u*r,y+v*r) for u,v in ((1.,0.),(.24,.24),(0.,1.36),(-.24,.24),
                                       (-1.,0.),(-.24,-.24),(0.,-1.36),(.24,-.24))]
    g.panel(rays,z,.21,c,mat,'star')


def chart(g):
    # An astrolabe seen straight from the first canal. The luminous Sun
    # follows an inclined amber ecliptic; the outer ring holds 28 divisions.
    g.front(0.,95.82,18.4)
    g.tube([(0.,0.,-7.86),(0.,0.,-.26)],27.12,BRONZE,METAL,64,'wheel body')
    g.tube([(0.,0.,-.31),(0.,0.,0.)],26.28,INDIGO,TILE,64,'star field')
    for r,d,c,m in ((27.13,1.16,GOLD,METAL),(25.86,.27,WHITE,PAPER),
                    (23.26,.46,GOLD,METAL),(21.41,.15,CELESTE,COLOR),
                    (16.1,.16,SUN,METAL),(9.07,.13,PEACH,PAPER)):
        arc(g,(0,0,.19),X,Y,r,d,c,m,56,'azimuth scale')
    for j in range(84):
        a = j*tau/84
        axis = V((cos(a),sin(a),0.))
        start = 23.41 if j%3==0 else 24.47
        g.beam(axis*start+Z*.47,axis*25.66+Z*.47,
               .44 if j%3==0 else .26,.44,SUN if j%3==0 else PEACH,METAL,'tick')
        if j%3==0:
            g.disk(axis*27.1+Z*1.24,Z,.63,.63,.42,WHITE if j%6==0 else AMBER,
                   FLAME if j%6==0 else PAPER,'mansion',6)
    for j in range(12):
        a = (j+.12)*tau/12
        axis = V((cos(a),sin(a),0.))
        g.beam(axis*4.+Z*.32,axis*21.58+Z*.32,.11,.21,CELESTE,COLOR,'latitude')
        star(g,axis.x*22.23,axis.y*22.23,.61,.58)
    # The seven-star ladle, the net, the crow, the crescent and two fish.
    paths = [[(-16.4,3.2),(-14.5,6.8),(-11.,8.91),(-7.53,7.56),(-4.2,10.6),
              (-.84,14.26),(2.78,12.72),(2.21,9.61),(-4.2,10.6)],
             [(4.6,16.92),(7.39,14.62),(9.32,14.77),(12.34,12.28),(9.62,10.31),(7.39,14.62)],
             [(11.28,6.6),(14.53,8.1),(18.36,4.9),(15.81,1.69),(18.64,-1.41)],
             [(-13.1,-9.29),(-9.12,-13.44),(-4.91,-15.93),(-.43,-17.09),(5.15,-16.68)],
             [(6.1,-4.13),(8.91,-5.1),(12.62,-7.52),(17.01,-5.36),(14.36,-9.43),(12.62,-7.52)],
             [(-19.97,-2.43),(-15.7,-1.17),(-12.13,-4.36),(-9.16,-2.79),(-6.06,-6.24)]]
    for curve in paths:
        for (a,b),(c,d) in zip(curve,curve[1:]):
            g.beam((a,b,.73),(c,d,.73),.21,.19,SUN,PAPER,'constellation')
        for i,(u,v) in enumerate(dict.fromkeys(curve)):
            star(g,u,v,.83,1.19 if not i else .73)
    for i in range(62):
        a = i*2.41
        r = 6.8+13.75*((i*29)%61)/61
        star(g,r*cos(a),r*sin(a),.52,.19+(i%4)*.061,PEACH,PAPER)
    for j in range(12):
        a = tau*j/12
        g.petal((0,0,1.01),(6.03*cos(a),6.03*sin(a),1.32),
                .88,.47,GOLD if j%2 else SUN,METAL,'sunray')
    g.disk((0,0,1.74),Z,3.57,3.57,.93,WHITE,FLAME,'solar disc',22)
    # A second, elliptical band for the moon with the same direction as
    # the brass ring on the separate meridian platform.
    u = V((.889,.458,0.))
    v = V((-.458,.889,0.))
    arc(g,(0,0,1.46),u,v*.37,20.8,.26,GOLD,METAL,48,'ecliptic')
    g.disk((u*15.93-v*4.94+Z*1.82),Z,1.67,1.67,1.09,PEACH,PAPER,'moon',12)
    for s in SIDES:
        g.panel([(27.3*s,2.41),(31.3*s,1.79),(37.61*s,4.86),(35.16*s,.83),
                 (38.4*s,-.52),(31.37*s,-2.51),(27.3*s,-2.31)],
                -.92,3.01,BRONZE,METAL,'pinion support')
        g.disk((31.01*s,0.,.73),Z,1.77,1.77,.92,SUN,METAL,'fulcrum',11)
    g.place = V


def meridian(g):
    # Royal pinion on an octagonal drum, an independent instrument with
    # its own elevated observer's path and tilted rings around a polar axle.
    x,z = 97.,-6.7
    g.turn(x,z,[(14.62,22.41,GREY),(16.44,23.16,CLOUD),(18.6,21.61,MARBLE),
                (20.46,20.8,ROCK),(38.12,17.62,CLOUD),(41.43,18.32,GREY),
                (42.61,20.84,WHITE),(43.93,20.2,MARBLE)],12,STONE,'stone drum')
    g.turn(x,z,[(43.82,19.6,PLUM),(45.31,18.92,RED),(46.27,21.84,TEAL),
                (47.78,23.1,LEAF),(48.53,24.51,CHERRY),(49.59,24.87,INDIGO),
                (50.61,23.17,COBALT),(52.03,20.17,LILAC),(54.23,15.92,INDIGO),
                (55.61,14.32,GOLD)],24,TILE,'turned roof')
    g.turn(x,z,[(55.44,13.71,BRONZE),(57.84,12.61,GOLD),(58.21,8.97,SUN),
                (60.4,8.31,CHERRY),(61.65,5.31,GOLD)],16,METAL,'bearing')
    for i in range(12):
        a = tau*i/12
        u = V((cos(a),0.,sin(a)))
        v = Y.cross(u)
        p = V((x,0.,z))+u*18.93
        g.place = lambda q:p+v*q[0]+Y*q[1]+u*q[2]
        g.panel([(-2.53,22.9),(2.53,22.9),(2.53,33.4),(1.36,35.81),(0.,36.87),
                 (-1.36,35.81),(-2.53,33.4)],.74,1.32,CHERRY,TIMBER,'lancet')
        g.panel([(-1.88,24.3),(1.88,24.3),(1.88,33.11),(0.,35.48),(-1.88,33.11)],
                1.61,.48,AMBER,PAPER,'night light')
        g.box(0,29.48,1.94,.34,11.47,.34,PLUM,TIMBER,'lattice')
        g.box(0,30.,1.94,4.31,.31,.37,PLUM,TIMBER,'lattice')
        g.tube([(0.,49.72,5.92),(0.,51.46,2.04),(0.,55.09,-4.33)],
               [.81,.76,.58],LILAC,TILE,6,'drum tile')
        g.place = V
    p = V((x,85.73,z))
    equinox = V((.61,.72,-.34)).normalized()
    east = equinox.cross(Z).normalized()
    north = equinox.cross(east).normalized()
    for radius,w,u,v,c in ((24.,1.44,X,Y,GOLD),(22.04,.66,X,Y,SUN),
                            (21.77,1.02,X,-Z,BRONZE),(20.41,.86,X,-Z,GOLD),
                            (18.01,1.46,east,north,GOLD),(15.58,.37,east,north,SUN),
                            (14.04,.76,equinox,north,BRONZE),(11.45,.53,equinox,east,SUN)):
        arc(g,p,u,v,radius,w,c,METAL,40,'armillary')
    for i in range(36):
        a = i*tau/36
        d = X*cos(a)+Y*sin(a)
        g.beam(p+d*22.24+Z*1.12,p+d*24.89+Z*1.12,
               .64 if not i%3 else .27,.52,BRONZE,METAL,'meridian tick')
        if i%3==0:
            g.disk(p+d*24.04+Z*1.67,Z,.97,.97,.51,SUN,FLAME,'hour',6)
    g.tube([p-equinox*29.1,p+equinox*30.2],[1.14,.89],BRONZE,METAL,10,'polar axis')
    g.tube([p+equinox*29.,p+equinox*31.12,p+equinox*38.41],[1.3,3.05,.15],
           SUN,METAL,9,'pointer')
    g.tube([p-equinox*30.91,p-equinox*28.71,p-equinox*25.01],[1.43,3.18,1.44],
           GOLD,METAL,9,'counterweight')
    g.turn(x,z,[(80.36,1.55,RED),(81.93,3.71,AMBER),(85.73,5.47,WHITE),
                (89.44,3.77,PEACH),(91.12,1.47,SUN)],14,FLAME,'lamp globe',True)
    for s in SIDES:
        g.beam((x+s*8.,55.71,z),(x+s*17.82,69.42,z),1.99,1.83,GOLD,METAL,'yoke')
        g.beam((x+s*17.83,69.31,z),(x+s*24.1,85.73,z),1.87,1.44,BRONZE,METAL,'yoke')
        g.disk((x+s*24.,85.73,z+1.27),Z,2.82,2.82,1.84,SUN,METAL,'cog',10)


def banners(g):
    # The hillside-facing balconies have a set of four indigo standards
    # and amber lanterns. Their hems stay behind the terrace parapet.
    for s in SIDES:
        for x in (11.21,31.61):
            g.front(x*s,0,-38.47,-1)
            rows = []
            for j in range(11):
                t = j/10
                y = 94.4-24.48*t
                d = 1.07*sin(pi*2.62*t+.2*x)+.67*t
                u = .77*t*s
                rows.append([(u+w,y+(w*.11 if j>8 else 0.),d+v)
                             for w,v in ((-3.74,.05),(-3.36,.21),(0.,.32),(3.52,.17),
                                         (3.74,.07),(3.61,-.23),(-3.71,-.23))])
            g.piece(rows,lambda j,i,p: (GOLD if i in (0,4) else
                                       COBALT if x>15. else PLUM),COLOR,'silk banner')
            g.tube([(-4.22,94.5,0),(4.22,94.5,0)],.37,GOLD,METAL,6,'banner rod')
            for k in SIDES:
                g.tube([row[0 if k==-1 else 4] for row in rows],.14,SUN,METAL,4,'silk hem')
            star(g,.24*s,81.18,1.,2.47,GOLD,METAL)
            g.place = V
        for x in (23.,45.):
            g.front(x*s,0.,-42.36,-1)
            g.tube([(0,40.,0),(0,56.,0)],.19,GOLD,METAL,6,'silk cord')
            g.turn(0,0,[(37.2,1.53,RED),(38.1,2.63,AMBER),(41.21,2.98,PEACH),
                        (44.24,2.47,WHITE),(45.13,1.81,SUN)],10,PAPER,'paper lantern')
            for h in (37.11,45.11):
                g.turn(0,0,[(h-.63,1.44,BRONZE),(h,1.98,GOLD),(h+.28,1.86,SUN)],
                       10,METAL,'cap')
            g.tube([(0,36.83,0),(.29,33.11,.23),(.57,30.63,.57)],
                   [.36,.56,.72],RED,COLOR,6,'silk fringe')
            g.place = V


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    ART.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    g = Hall('Moon Reader Court')
    total,stats = 0,{}
    for sculpt in (terraces,halls,crowns,chart,meridian,banners):
        first = len(g.faces)
        sculpt(g)
        stats[sculpt.__name__] = sum(len(face)-2 for face in g.faces[first:])
        total += stats[sculpt.__name__]
        print(sculpt.__name__,stats[sculpt.__name__],total,flush=True)
    assert total<95000
    mats = [material('Alabaster and moonstone',.78,.0,(.014,.014,.024)),
            material('Chased gilding',.31,.49,(.074,.035,.006)),
            material('Vermilion wood',.47,.06,(.011,.002,.004)),
            material('Violet glazed tile',.28,.18,(.006,.007,.024)),
            material('Velvet and pigment',.67,.01,(.013,.011,.016)),
            material('Constellation lamps',.31,.0,(1.6,.72,.18)),
            material('Amber paper',.51,.0,(.58,.15,.029))]
    obj = g.finish(mats,release_geometry=True)
    g.pigment.clear()
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    path = ART/'palace.glb'
    painted_glb(obj,path)
    with path.open('rb') as f:
        magic,ver,size,length,kind = struct.unpack('<4sIII4s',f.read(20))
        assert (magic,ver,size,kind)==(b'glTF',2,path.stat().st_size,b'JSON')
        scene = json.loads(f.read(length))
    assert len(scene['nodes'])==len(scene['meshes'])==1
    parts = scene['meshes'][0]['primitives']
    assert len(parts)==7 and 'images' not in scene
    assert all('COLOR_0' in p['attributes'] and 'NORMAL' in p['attributes'] for p in parts)
    draws = [scene['accessors'][p['indices']]['count']//3 for p in parts]
    assert sum(draws)==total
    points = [scene['accessors'][p['attributes']['POSITION']] for p in parts]
    low = [min(a['min'][i] for a in points) for i in range(3)]
    high = [max(a['max'][i] for a in points) for i in range(3)]
    print('Y-up bounds',low,high,flush=True)
    assert low[0]>=-133. and high[0]<=133.
    assert low[1]>=-38. and 149.<=high[1]<=151.
    assert low[2]>=-74. and high[2]<=74.
    audit = dict(file=path.name,bytes=size,min=low,max=high,triangles=total,draws=len(parts),
                 triangles_by_draw=draws,sections=stats,details=dict(g.parts),
                 chart=[0.,95.82,18.4],armillary=[97.,85.73,-6.7])
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'lantern_palace.blend'))=={'FINISHED'}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('PASS Moon Reader Court',total,'triangles',flush=True)


if __name__ == '__main__':
    main()
