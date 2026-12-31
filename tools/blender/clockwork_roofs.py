"""The clock district's workshops, loom house, campanile and market row.

Build with python -B tools/world_tour_blender.py clockwork_roofs.
Placement in Godot metres, Y up and the main shopfront facing +Z.
"""
from math import cos, pi, sin, tau
from pathlib import Path
import json
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
from mathutils import Vector as V
from fjord_ravens import ROOT, Y, Z, material, tone
from meadow_bakery import Mason
from tour_paint import painted_glb

ART = ROOT / 'godot/art/clockwork'
QA = ROOT / 'artifacts/expedition/art/roofs'
STONE, METAL, GLASS = range(3)
CREAM, SAND, HONEY, TERRA = 'ffe2ba','cf946a','f2ba75','a14532'
CHERRY, WALNUT, OAK, SOOT = '922237','622f28','8c4a2f','261928'
BRONZE, GOLD, LIGHT = '9c571c','f7a731','ffe58c'
SLATE, INDIGO, ZINC, AQUA = '39436a','292843','267d82','49adab'
MOSS, VINE, WINE = '417337','83ab36','b31537'
SIDES = (-1,1)


def lantern(g):
    # Wrought iron scroll and chain, with a flared brass rain hood.
    g.block(0,1.85,0,.68,2.95,.41,SOOT)
    g.tube([(0,1.2,.05),(0,1.6,.92),(0,2.75,1.82),(0,2.97,2.7),
            (0,2.48,2.92),(0,2.25,2.52)],.125,SOOT,STONE,5,'curled bracket')
    g.tube([(0,2.76,.12),(0,2.76,2.21),(0,1.52,2.21)],
           .15,BRONZE,METAL,5,'chain')
    g.tiers([(0, .37, 2.21,1.06,1.06),(0,.57,2.21,1.04,1.04),
             (0,1.29,2.21,.17,.17),(0,1.53,2.21,.24,.24)],6,
            [GOLD,SOOT,BRONZE,GOLD],METAL,'lantern crown')
    g.tiers([(0,-1.37,2.21,.52,.52),(0,.39,2.21,.92,.92)],6,
            [GOLD,'fff9bc'],GLASS,'lantern pane')
    g.tiers([(0,-1.99,2.21,.13,.13),(0,-1.42,2.21,.66,.66),
             (0,-1.21,2.21,.63,.63)],6,[GOLD,SOOT,BRONZE],METAL,'pendant')
    for i in range(6):
        a=i*tau/6
        g.tube([(r*cos(a),h,2.21+r*sin(a)) for r,h in ((.58,-1.3),(.94,.41))],
               .059,SOOT,STONE,4,'cage')


def posies(g, width, count):
    g.block(0,-.33,.54,width,.77,.99,OAK,'flower box')
    g.block(0,-.08,.59,width+.19,.15,1.11,GOLD,'brass edging',METAL)
    for i in range(count):
        x=(i+.5-count/2)*width/count
        h=.34+.29*sin(i*2.61)
        g.tiers([(x,-.42,.82,.24,.39),(x-.15,h,.81,.86,.78),
                 (x+.15,h+.63,.88,.35,.32)],5,[MOSS,VINE,MOSS],
                detail='ivy',phase=i*2.4,rough=.23)
        g.tiers([(x,h+.09,1.25,.29,.21),(x+.16,h+.36,1.23,.48,.38),
                 (x+.13,h+.65,1.19,.18,.13)],5,
                [WINE,'f82b51' if i%3 else GOLD,'ff9886' if i%3 else CREAM],
                detail='nasturtium',phase=i)


def arch(g,x,y,z,w,h,colour,slot=STONE,n=8):
    r=w*.5
    p=[(x-r,y),(x+r,y)]
    p += [(x+r*cos(i*pi/n),y+h-r+r*sin(i*pi/n)) for i in range(n+1)]
    g.relief(p,z-.18,z,colour,'rounded arch',slot)


def light(g,x,y,w,h,arched=False,shutters=False):
    if arched:
        arch(g,x,y,.15,w,h,WALNUT)
        arch(g,x,y+.22,.26,w-.61,h-.58,'ffbd55',GLASS)
    else:
        g.block(x,y+h*.5,.07,w,h,.34,WALNUT)
        g.block(x,y+h*.5,.25,w-.52,h-.5,.1,'ffb33a','lit casement',GLASS)
    g.block(x,y+h*.51,.33,.16,h-.47,.24,SOOT)
    g.block(x,y+h*.59,.35,w-.42,.18,.19,WALNUT)
    g.block(x,y,.32,w+.56,.31,.88,CREAM,'sill')
    if shutters:
        for s in SIDES:
            d=x+s*w*.689
            g.block(d,y+.39*h,.28,w*.33,h*.78,.29,ZINC,'shutters')
            g.brace(d-s*.13*w,y+.12*h,d+s*.13*w,y+.67*h,.47,.17,.19,AQUA)
            for t in (.13,.65):
                g.block(d,y+h*t,.47,w*.35,.18,.15,INDIGO)


def door(g,width,height):
    arch(g,0,.1,.17,width+.91,height+.55,CREAM)
    arch(g,0,.32,.33,width,height,'f3ad47',GLASS)
    g.block(0,height*.385,.55,width,height*.68,.37,WALNUT)
    for s in SIDES:
        g.block(s*width*.232,height*.4,.76,width*.406,height*.57,.2,OAK)
        for t in (.23,.54):
            g.block(s*width*.231,height*t,.88,width*.32,height*.21,.21,WALNUT)
        g.block(s*.38,height*.39,1,.24,.65,.24,GOLD,'latch',METAL)
        g.brace(0,height*.68,s*width*.35,height*.94,.59,.16,.23,SOOT)
    g.block(0,height*.72,.57,width+.38,.39,.63,SOOT)
    for i in range(3):
        g.block(0,.11+.23*i,.72,width+1.81-.43*i,.24,2.17-.41*i,SAND)


def shaft(g, x, y, z, size=1.):
    with g.at(x,y,z,0,size):
        g.block(0,-1,0,2.12,12.4,2.35,TERRA,'brick chimney')
        for h,paint in ((3.79,SAND),(4.16,WALNUT),(5.18,CREAM)):
            g.block(0,h,0,2.54,.42,2.74,paint,'chimney band')
        for d in SIDES:
            g.tiers([(0,5.25,d*.62,.46,.46),(0,6.91,d*.62,.37,.37),
                     (0,7.12,d*.62,.49,.49)],7,[WALNUT,OAK,SOOT],detail='clay pot')


def face(g,w,d,eave,peak,paint,low=0):
    g.relief([(-w/2,low),(w/2,low),(w/2,eave),(0,peak),(-w/2,eave)],
             -d/2,d/2,paint,'plaster gable')
    g.block(0,.62,0,w+.57,1.24,d+.54,'85564e','socle')
    g.block(0,1.21,0,w+.81,.33,d+.72,SAND)


def roof(g,w,d,eave,peak,colour,rows,cols,copper=False,stepped=False):
    """Lapped slate or standing seam copper. The eaves kick out over the walls."""
    a,b=w*.5,d*.5
    kick=1.83 if copper else (.74 if rows>4 else 0)
    def pitch(t):
        return peak+(eave-peak)*t - kick*sin(pi*t)
    for s in SIDES:
        for i in range(rows):
            for j in range(cols):
                rings=[]
                for t,fall in ((i/rows,0),((i+1)/rows,.18)):
                    z=(j-cols*.5)*d/cols
                    y=pitch(t)+fall
                    rings.append([(a*t*s,y+h,z+dz) for h,dz in
                                  ((-.72,.001),(-.72,d/cols),(.08,d/cols),(.12,.001))])
                g.piece(rings,lambda k,r,p: tone(colour,
                        (.52 if r<2 else 1.03)+.16*cos(5.1*j+1.1*i*j+3.16*i)),detail='roofing')
        if copper:
            for i in range(cols+1):
                z=d*i/cols-b
                g.tube([(a*i*s/rows,pitch(i/rows)+.22,z) for i in range(rows+1)],
                       .115,AQUA,METAL,4,'copper seam')
        g.block(a*s,eave-.24,0,.62,.71,d+.27,BRONZE if copper else WALNUT,'gutter')
        for end in ((-1,) if stepped else SIDES):
            for i in range(rows):
                u,v=i/rows,(i+1)/rows
                g.brace(a*u*s,pitch(u)-.25,a*v*s,pitch(v)-.25,
                        end*(b+.03),1.15,.46,WALNUT)
    g.tube([(0,peak+.17,-b-.31),(0,peak+.17,b-.86 if stepped else b+.31)],.5,
           AQUA if copper else SLATE,METAL if copper else STONE,8,'ridge cap')


def dormer(g, w, colour):
    r=w*.5
    profile=[(-r,0),(r,0)]+[(r*cos(i*pi/8),2.52+r*.79*sin(i*pi/8)) for i in range(9)]
    g.relief(profile,-5.66,.12,WALNUT,'dormer')
    with g.at(0,.22,.21):
        light(g,0,0,w*.76,2.04+r*.79,True)
    curve=[(r*1.2*cos(i*pi/10),2.46+r*sin(i*pi/10)) for i in range(11)]
    g.relief(curve+[(x,y-.43) for x,y in reversed(curve)],-5.76,.78,colour,'arched roof')
    g.tube([(x,y-.11,.8) for x,y in curve],.119,GOLD,METAL,4,'dormer rim')


def balcony(g,width,y,depth,ornate=False):
    for h,offset,colour in ((-.54,-.32,SAND),(-.22,.11,CREAM)):
        g.block(0,y+h,depth*.5,width+offset,.41,depth+.35+offset,colour,'balcony')
    for s in SIDES:
        x=s*(width*.5-.45)
        g.block(x,y+1.98,depth*.5,.19,.21,depth,SOOT)
        g.tube([(x,y-2.17,.15),(x,y-.55,depth-.52)],.31,SAND,STONE,5,'corbel')
        for f in (.21,.51,.92):
            g.block(x,y+1.,depth*f,.18,2.,.18,SOOT)
    for h in (.19,1.95):
        g.block(0,y+h,depth-.12,width-.55,.18,.24,SOOT)
    count=round(width/1.58)
    for i in range(count+1):
        x=(i/count-.5)*(width-.9)
        g.block(x,y+1,depth-.13,.15,2,.15,SOOT)
        if ornate and i<count:
            xm=x+(width-.9)*.5/count
            g.tube([(xm+.51*sin(k*tau/8),y+1.09+.81*cos(k*tau/8),depth-.18)
                    for k in range(9)],.078,BRONZE,METAL,4,'wrought loop')


def clock(g,r):
    for z,radius,colour,slot in ((.51,1.,BRONZE,METAL),(.71,.9,GOLD,METAL),(.88,.79,'ffcd6d',GLASS)):
        g.disk((0,0,z),Z,radius*r,radius*r,.31,colour,slot,'clock face',16)
    for i in range(12):
        a=i*tau/12
        g.brace(sin(a)*r*.57,cos(a)*r*.57,sin(a)*r*.78,cos(a)*r*.78,1.24,.13,.09,SOOT)
    g.brace(0,0,-r*.41,r*.32,1.3,.17,.12,SOOT)
    g.brace(0,0,r*.54,r*.32,1.3,.13,.14,WALNUT)
    g.disk((0,0,1.39),Z,.21,.21,.22,GOLD,METAL,'pin',7)


def banner(g):
    g.block(0,0,1.1,4.06,.24,.21,SOOT)
    for s in SIDES:
        g.tube([(s*1.69,-.85,.03),(s*1.69,0,1.1),(s*1.69,.21,1.27)],
               .11,BRONZE,METAL,5,'flag bracket')
    for w,h,z,paint in ((1.57,7.93,1.14,GOLD),(1.39,7.34,1.23,WINE)):
        g.relief([(-w,0),(w,0),(w,-h),(0,-h+1.38),(-w,-h)],z-.14,z,paint,'swallowtail')
    g.disk((0,-3.09,1.26),Z,.59,.59,.1,GOLD,METAL,'sun',12)
    for i in range(12):
        a=i*tau/12
        g.relief([(u*cos(t),-3.09+u*sin(t)) for u,t in
                  ((.48,a-.186), (1.25 if i%2==0 else .99,a),(.48,a+.186))],
                 1.22,1.35,GOLD,'solar rays',METAL)


def gear(g,r,count):
    g.tube([(r*cos(i*tau/24),r*sin(i*tau/24),0) for i in range(25)],
           r*.131,BRONZE,METAL,5,'wheel')
    for i in range(count):
        a=i*tau/count
        g.brace(r*.99*cos(a),r*.99*sin(a),r*1.26*cos(a),r*1.26*sin(a),
                .02,r*.23,.34,BRONZE)
    for i in range(3):
        a=i*pi/3
        g.brace(r*cos(a),r*sin(a),-r*cos(a),-r*sin(a),.05,r*.11,.22,BRONZE)
    g.disk((0,0,.21),Z,r*.27,r*.27,.18,GOLD,METAL,'axle',8)


def watchmaker():
    g=Mason('Gnomon workshop')
    with g.at(0,0,-1.29):
        face(g,19,13,19.07,29.39,TERRA)
        roof(g,21.6,14.1,18.53,30.51,SLATE,8,8,stepped=True)
        shaft(g,-4.5,27.2,-3.65)
        shaft(g,5.31,25.53,2.38,.73)
        for s in SIDES:
            with g.at(7.1*s,22.3,-1.33*s,s*pi/2):
                dormer(g,4.5,SLATE)
            with g.at(9.5*s,0,0,s*pi/2):
                for x in (-4.31,0,4.31):
                    for y in (2.55,11.46):
                        light(g,x,y,3.12,5.31,True)
                for x in (-6.18,6.18):
                    for j in range(10):
                        g.block(x,2.11+j*1.73,.16,1.25 if j%2==0 else 1.87,1.65,.48,SAND)
            for i in range(5):
                g.block(s*9.4,17.99,i*3.03-6.06,2.41,.61,.49,WALNUT)
        g.block(0,9.34,0,19.65,.45,13.68,SAND)
        with g.at(0,0,-6.5,pi):
            for x in (-5.77,0,5.77):
                light(g,x,11.45,3.67,5.66,True,True)
                if x:
                    light(g,x,2.66,3.32,5.14)
            light(g,0,21.14,3.52,5.14,True)
            door(g,4.58,7.26)
        with g.at(0,0,6.5):
            # The crenellated parapet stands proud of the slate slope.
            for j in range(6):
                x=9.54-j*1.57
                y=18.97+j*2.12
                g.block(0,y+.91,.22,x*2,2.17,.84,TERRA,'Flemish gable')
                for s in SIDES:
                    g.block(s*x,y+1.14,.49,.61,2.51,.91,CREAM,'quoins')
                    g.block(s*(x-.62),y+2.19,.52,2.33,.47,1.19,CREAM,'coping')
            g.block(0,32.03,.43,3.94,.59,1.28,CREAM)
            for j in range(19):
                for s in SIDES:
                    x=9.13-j*.07 if j<12 else 8.44-max(0,int((2.23+1.34*j-18.97)/2.12))*1.57
                    g.block(s*(x-.68*(j%3)),2.23+1.34*j,.74 if j>12 else .12,
                            1.3+.34*sin(3*j),.64,.17,'d26a43' if j%3 else '8e3b37','brick bond')
            door(g,4.21,7.47)
            for x in (-6.31,6.31):
                light(g,x,2.41,3.63,5.34,True)
            arch(g,0,9.8,.91,11.51,12.53,CREAM,n=16)
            arch(g,0,10.15,1.09,10.39,11.54,SOOT,n=16)
            arch(g,0,10.48,1.23,9.6,10.85,'ffb552',GLASS,16)
            for x in (-2.38,0,2.38):
                g.block(x,15.59,1.64,.24,11.13 if not x else 9.87,.27,WALNUT)
            for y in (13.2,16.48):
                g.block(0,y,1.69,9.91,.24,.34,WALNUT)
            for s in SIDES:
                g.brace(0,16.47,s*3.51,19.97,1.66,.24,.27,SOOT)
            with g.at(-1.35,13.67,1.32):
                gear(g,1.75,12)
            with g.at(1.8,14.65,1.33):
                gear(g,1.1,9)
            with g.at(0,26.72,.81):
                clock(g,2.72)
            with g.at(-6.73,17.65,.39):
                banner(g)
            with g.at(6.93,13.2,.43):
                lantern(g)
            balcony(g,12.26,9.86,3.34,True)
            with g.at(3.21,11.67,2.75):
                posies(g,4.74,5)
            with g.at(0,23.37,.64):
                posies(g,4.43,4)
            # An armillary sphere rests on a brass stand over the balcony.
            with g.at(-2.61,12.49,2.62):
                g.roll(0,-2.63,0,.34,2.62,BRONZE,'astrolabe',METAL)
                for angle in (0,.77):
                    g.tube([(1.24*cos(a),1.24*sin(a)*cos(angle),1.24*sin(a)*sin(angle))
                            for a in (i*tau/15 for i in range(16))],
                           .113,GOLD,METAL,5,'armillary ring')
                g.tube([(-1.1,-1.36,0),(1.1,1.36,0)],.11,SOOT,STONE,5,'ecliptic')
    return g


def bay(g):
    # Three lights follow the chamfered plan of a timber oriel.
    outline=[(-2.92,-.19),(2.92,-.19),(2.92,1.09),(1.57,2.5),(-1.57,2.5),(-2.92,1.09)]
    rings=[]
    for y,scale in [(-.8,.7),(-.25,1.08),(.2,1.),(5.2,1.),(5.6,1.13),(7.17,.45)]:
        rings.append([(x*scale,y,z*scale) for x,z in outline])
    g.piece(rings,lambda j,i,p:[WALNUT,OAK,HONEY,CREAM,ZINC,AQUA][j],detail='oriel')
    with g.at(0,.36,2.5):
        light(g,0,0,2.85,4.68,True)
    for s in SIDES:
        with g.at(s*2.24,.35,1.79,s*.806):
            light(g,0,0,1.79,4.67)
        for x,z in ((1.57,2.52),(2.88,1.13)):
            g.block(s*x,2.73,z,.29,5.32,.31,WALNUT)
        g.tube([(1.76*s,-2.12,.15),(1.76*s,-.4,1.73)],.19,OAK,STONE,5,'oriel bracket')


def weaver():
    g=Mason('House of the Golden Shuttle')
    # A shallow town lot, including the oriels projecting into the street.
    g.place=lambda p: V((p[0],p[1],p[2]*.9))
    with g.at(0,0,-1.37):
        # A jettied second floor carries the glazed bays clear of the street.
        g.block(0,4.08,0,17.4,8.16,12.76,HONEY,'lower hall')
        g.block(0,.61,0,18.12,1.22,13.2,'895e49','cellar')
        g.block(0,1.31,0,18.4,.32,13.44,SAND)
        g.block(0,7.81,0,19.18,.56,14.46,WALNUT)
        g.block(0,8.24,0,19.51,.34,14.82,OAK)
        g.block(0,13.47,0,19,10.48,14.31,'f6c98b','jetty')
        crest=[(0,33.86),(2,30.12),(4,26.48),(6,23.8),(8,21.04),(9.5,19.55)]
        g.relief([(-9.5,18.41),(9.5,18.41)]+list(reversed(crest))+
                 [(-x,y) for x,y in crest[1:]],-7.14,7.14,CREAM,'carved gable')
        roof(g,22.18,16.34,18.63,34.15,ZINC,6,7,True)
        shaft(g,-4.06,27.41,-4,.86)
        for s in SIDES:
            with g.at(7.13*s,21.41,1.49*s,s*pi/2):
                dormer(g,4.5,ZINC)
            with g.at(9.5*s,0,0,s*pi/2):
                for i in range(5):
                    x=(i-2)*3.36
                    g.block(x,13.35,.17,.31,10.06,.43,WALNUT)
                    g.block(x,18.13,.66,.47,.65,1.95,OAK)
                    g.tube([(x,6.5,-.81),(x,7.91,.24)],.27,WALNUT,STONE,4,'jetty brace')
                for x in (-4.56,0,4.56):
                    with g.at(0,0,-.72):
                        light(g,x,2.28,2.91,4.1)
                for x in (-3.3,3.3):
                    light(g,x,10.1,3.32,6.37,True,True)
                    g.brace(x-2.89,8.43,x+2.9,9.81,.26,.3,.45,WALNUT)
            with g.at(0,0,7.14*s,0 if s>0 else pi):
                posts=(-9.16,-5.01,-1.45,1.45,5.01,9.16) if s>0 else (-9.16,-3,3,9.16)
                for x in posts:
                    g.block(x,13.54,.19,.47,10.57,.47,WALNUT)
                for y in (8.63,17.64,18.54):
                    g.block(0,y,.21,19.46,.52,.56,WALNUT)
                for t in SIDES:
                    if s>0:
                        g.brace(t*1.53,8.69,t*8.94,16.08,.22,.46,.38,OAK)
                        g.brace(t*1.53,17.43,t*8.94,10.04,.21,.46,.41,WALNUT)
                    else:
                        for d in SIDES:
                            g.brace(t*3,8.56,t*3+d*2.33,9.91,.19,.29,.35,WALNUT)
                    g.brace(t*8.95,18.48,t*4.74,23.46,.26,.47,.44,WALNUT)
                    g.block(t*4.53,21.68,.22,.41,6.62,.51,WALNUT)
                    g.brace(t*4.4,24.34,0,29.35,.34,.57,.42,WALNUT)
                    g.brace(0,24.74,t*3.06,26.84,.28,.33,.38,OAK)
                g.block(0,24.52,.15,10.84,.54,.53,WALNUT)
                g.block(0,28.83,.14,.55,8.9,.5,WALNUT)
                light(g,0,19.17,4.16,4.96,True,True)
                with g.at(0,0,-.76):
                    door(g,3.92,6.54)
                    for t in SIDES:
                        light(g,5.42*t,2.1,3.65,4.59,True)
                        g.block(t*8.39,4.45,.16,.53,6.56,.44,WALNUT)
                        g.brace(t*8.39,5,t*6.52,7.75,.26,.45,.51,WALNUT)
                if s>0:
                    g.disk((0,26.67,.62),Z,1.37,1.37,.24,BRONZE,METAL,'guild seal',12)
                    g.disk((0,26.67,.81),Z,1.14,1.14,.16,ZINC,STONE,'enamel',12)
                    g.relief([(-1.08,26.19),(.08,27.27),(1.08,27.13),(-.08,26.06)],
                             .99,1.17,GOLD,'weaving shuttle',METAL)
                    for t in SIDES:
                        with g.at(5.02*t,10.1,.37):
                            bay(g)
                    light(g,0,10.96,2.61,4.96,True)
                    balcony(g,14.81,8.61,3.12,True)
                    for t in SIDES:
                        with g.at(t*4.55,10.39,2.86):
                            posies(g,3.87,4)
                    with g.at(2.67,4.11,-.67,0,.77):
                        lantern(g)
                else:
                    for x in (-5.85,0,5.85):
                        light(g,x,10.11,3.56,6.31,True,True)
            g.tiers([(0,33.86,s*8.21,.48,.48),(0,34.77,s*8.21,.32,.32),
                     (0,35.39,s*8.21,.65,.65),(0,36.59,s*8.21,.066,.066)],
                    8,[BRONZE,GOLD,LIGHT,GOLD],METAL,'gilt acorn')
    return g


def belfry():
    g=Mason('Vigil of the dawn')
    def turning(profile,n=8,slot=STONE,detail='octagonal tower'):
        g.tiers([(0,y,0,r,r) for y,r,_ in profile],n,[col for _,_,col in profile],
                slot,detail,phase=pi/n)
    turning([(0,6.38,TERRA),(1.28,6.22,SAND),(1.58,6.53,CREAM),
             (2.1,5.93,SAND),(12,5.72,CREAM),(12.2,5.97,SAND),
             (12.8,5.77,HONEY),(25.74,5.77,CREAM),(26.21,6.04,SAND),
             (26.88,6.73,HONEY),(27.27,6.75,CREAM)])
    for i in range(8):
        a=i*pi/4
        with g.at(0,0,0,a):
            g.block(2.15,19.19,5.24,.48,13.07,.56,SAND,'pilaster')
            if i==0:
                with g.at(0,12.91,5.32,0,.73):
                    door(g,3.92,6.14)
                with g.at(0,21.78,5.46):
                    clock(g,2.41)
            else:
                with g.at(0,0,5.37):
                    light(g,0,15.96,2.26,7.11,True)
            if i==6:
                with g.at(0,0,5.42,0,.85):
                    door(g,4.08,7.93)
            elif i in (0,4,5,7):
                with g.at(0,0,5.45):
                    light(g,0,4.16,2.67,5.16,True)
    # The cast iron stairs spring from the rear and turn around the east face.
    steps=37
    rail=[]
    for i in range(steps):
        a=pi*(1-i/(steps-1))
        y=(i+1)*12.98/steps
        with g.at(0,0,0,a):
            thickness=.48 if i else y
            g.block(0,y-thickness/2,6.41,.74,thickness,2.87,SLATE if i%2 else INDIGO,'stair tread')
            if not i%2:
                g.block(0,y+.83,7.63,.18,1.92,.18,SOOT,'baluster')
            if i>5 and i%5==0:
                g.tube([(0,y-1.99,5.17),(0,y-.28,7.46)],.22,WALNUT,STONE,4,'stair bracket')
        rail.append((7.63*sin(a),y+1.76,7.63*cos(a)))
    g.tube(rail,.116,BRONZE,METAL,5,'winding rail')
    g.block(-.94,12.71,6.37,2.77,.54,2.96,SAND,'threshold')
    g.block(-2.16,14.65,6.41,.14,.16,2.41,SOOT,'landing guard')
    for z in (5.66,6.65):
        g.block(-2.16,13.8,z,.16,1.72,.16,SOOT,'baluster')
    g.block(-1.12,14.68,7.57,2.11,.18,.17,BRONZE)
    g.block(-2.15,13.82,7.57,.18,1.86,.19,SOOT)
    # The eight open lancets frame a real hollow bell and its suspended clapper.
    for i in range(8):
        with g.at(0,0,0,i*pi/4):
            g.tiers([(2.09,y,5.02,r,r) for y,r in
                     [(27.2,.82),(28.1,.72),(28.43,.55),(34.46,.52),(34.91,.71),(35.51,.95)]],
                    7,[SAND,CREAM,HONEY,CREAM,SAND,CREAM],detail='bell column')
            arc=[(2.13*cos(j*pi/8),34.18+1.89*sin(j*pi/8),5.04) for j in range(9)]
            g.tube(arc,.37,CREAM,STONE,6,'bell arch')
            g.brace(-2.11,27.39,2.11,28.76,5.69,.13,.12,BRONZE)
            g.brace(2.11,27.39,-2.11,28.76,5.69,.13,.12,BRONZE)
            g.block(0,28.78,5.69,4.78,.17,.17,SOOT)
    turning([(30.27,2.39,SOOT),(29.76,2.83,BRONZE),(29.74,3.26,GOLD),
             (30.11,3.27,LIGHT),(30.77,2.72,BRONZE),(31.48,2.5,GOLD),
             (33.74,1.93,BRONZE),(34.22,1.43,GOLD),(34.41,.37,LIGHT),
             (36.79,.33,BRONZE)],16,METAL,'bronze bell')
    turning([(28.34,.18,BRONZE),(28.78,.61,GOLD),(29.23,.54,GOLD),
             (29.54,.21,BRONZE),(30.77,.18,SOOT)],9,METAL,'clapper')
    turning([(35.91,5.94,SAND),(36.66,6.34,CREAM),(36.89,6.61,GOLD),
             (37.56,6.65,BRONZE)],8,METAL,'cupola cornice')
    copper=[(37.47,7.34,INDIGO),(38.09,7.34,ZINC),(39.62,5.21,AQUA),
            (42.83,3.28,ZINC),(50.06,.84,ZINC),(51.75,.32,BRONZE)]
    turning(copper,12,METAL,'ogive')
    for i in range(12):
        a=(i+.5)*tau/12
        g.tube([(r*cos(a),h,r*sin(a)) for h,r,_ in copper[1:]],.128,
               AQUA if i%3 else GOLD,METAL,4,'rib')
    turning([(49.88,.81,BRONZE),(50.21,1.06,GOLD),(50.57,.73,BRONZE),
             (51.19,.57,LIGHT),(52.11,1.13,GOLD),(52.82,.42,BRONZE),(55.76,.07,GOLD)],
            9,METAL,'spire')
    g.relief([(-2.43,54.43),(0,54.27),(.02,53.42),(-2.38,53.19),(-1.56,53.88)],
             -.11,.16,WINE,'weathercock')
    return g


def tenement():
    g=Mason('The three stalls')
    g.place=lambda p: V((p[0],p[1]*.93,p[2]*.91))
    row=[(-17.7,-.65,14.91,23.14,CREAM,SLATE,WINE),
         (0,.09,16.41,26.64,TERRA,INDIGO,OAK),
         (17.7,-.41,13.41,24.56,HONEY,ZINC,ZINC)]
    for i,(x,z,h,peak,facade,tile,stripe) in enumerate(row):
        with g.at(x,0,z-.46):
            face(g,17.66,13.81,h-.26,peak-.66,facade)
            roof(g,18.19,15.12,h,peak,tile,4,4,stepped=i==1)
            shaft(g,-4.21,peak-2.27,-3.36,.52)
            g.block(0,7.62,0,18.02,.51,14.18,WALNUT,'jetty')
            for s in SIDES:
                with g.at(0,0,6.91*s,pi if s<0 else 0):
                    for u in (-5.51,0,5.51):
                        light(g,u,8.71,3.14,h-9.55)
                        if u:
                            light(g,u,2.03,3.64,4.14)
                    g.block(0,3.11,.16,3.86,6.2,.51,WALNUT)
                    g.block(0,4.63,.47,3.24,1.94,.16,'ffb946','transom',GLASS)
                    g.block(0,3.09,.54,.18,6.26,.23,SOOT)
                    g.block(0,.16,.67,4.51,.32,1.79,SAND)
                    g.block(0,h-.27,.17,17.83,.63,.47,WALNUT)
                    for side in SIDES:
                        g.block(side*8.34,h*.5,.15,.49,h,.54,WALNUT)
                        g.brace(0,h+.13,side*4.59,h+3.46,.14,.51,.4,OAK)
                    if s<0 or i!=1:
                        light(g,0,h+.43,3.33,4.37,True)
                    if s>0:
                        # Striped canvas follows a different storefront on every shop.
                        mid=(3.21,0,-3.21)[i]
                        sign=6.86 if i else -6.86
                        g.block(sign,5.91,.96,.19,.18,2.13,SOOT)
                        g.disk((sign,4.98,1.88),Z,1.01,1.08,.2,GOLD,METAL,'shop sign',7)
                        g.relief([(sign-.69,4.98),(sign,5.72),(sign+.69,4.98),(sign,4.24)],
                                 2,2.19,stripe,'lozenge')
                        for k in range(7):
                            x0=mid+(k-3)*1.45
                            tint=stripe if k%2==0 else CREAM
                            g.piece([[(x0+t*.728,y+v,z) for t,v in
                                      ((-1,0),(1,0),(1,.25),(-1,.25))]
                                     for y,z in ((7.09,0),(5.86,2.69))],tint,detail='striped awning')
                            g.block(x0,5.63,2.74,1.46,.56,.18,tint,'valance')
                        if i==1:
                            for j in range(5):
                                a=8.31-1.73*j
                                y=h+j*2.15
                                g.block(0,y+.99,.36,2*a,2.16,.76,TERRA)
                                for t in SIDES:
                                    g.block(t*(a-.69),y+2.09,.47,2.09,.42,.93,CREAM)
                            with g.at(0,0,.73):
                                light(g,0,h+.82,3.33,4.37,True)
                        else:
                            for t in SIDES:
                                g.block(t*3.22,h*.5,.14,.44,h,.44,OAK)
            if i!=1:
                side=i-1
                with g.at(8.83*side,0,0,side*pi/2):
                    for x in (-3.62,3.62):
                        for y in (2.43,8.81):
                            light(g,x,y,3.32,4.37)
                    g.block(0,h/2,.18,.48,h,.52,WALNUT)
    return g


def export(make,limit):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    g=make()
    obj=g.finish([material('Lime, Welsh slate and oak',.78),
                  material('Hammered brass and copper',.42,.37),
                  material('Lit workshop glass',.36,.05,(.66,.235,.027))],release_geometry=True)
    bpy.context.view_layer.update()
    obj.data.calc_loop_triangles()
    triangles=len(obj.data.loop_triangles)
    print(make.__name__,triangles,flush=True)
    assert triangles<=limit,(make.__name__,triangles)
    path=ART/(make.__name__+'.glb')
    painted_glb(obj,path)
    bounds=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats=dict(file=path.name,triangles=triangles,draws=len(obj.data.materials),
               bytes=path.stat().st_size,parts=dict(g.parts),
               min=list(map(min,zip(*bounds))),max=list(map(max,zip(*bounds))))
    print(stats['min'],stats['max'],flush=True)
    return stats


if __name__=='__main__':
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    report=[export(watchmaker,12000),export(weaver,12000),export(belfry,7000),export(tenement,7000)]
    (QA/'statistics.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
