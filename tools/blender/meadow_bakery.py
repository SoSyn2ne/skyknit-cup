"""Three buildings for the Red Sheaf mill village, sculpted in local Godot metres.

Front faces +Z. Origins mark the line of the courtyard, with masonry below
that line for sloping ground. Export with world_tour_blender.ps1 -Model meadow_bakery.
"""
from contextlib import contextmanager
import json
from math import cos, sin, pi, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import Carving, ROOT, X, Y, Z, material, tone
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/meadow'
QA = ROOT / 'artifacts/grand-prix/world-tour/qa/meadow_bakery'
CHALK, COPPER, GLASS = range(3)
LIME, BUTTER, SUN, GILT = 'ffebc9', 'efc685', 'ffcd49', 'cf8130'
TEAL, AQUA, BLUE, SKY = '126369', '3ca49c', '13669d', '3899dc'
WOOD, WINE, HONEY, BARK = '874338', '963044', 'bc7242', '482c35'
BRICK, SOOT, INK = 'ad5232', '302338', '112947'
MOSS, LEAF, POPPY = '28613d', '71ab43', 'ff4538'
ASHLAR = ('c99877', 'd6ad86', 'e2be97', 'edcca6', 'b78267')
TERRA = ('d95223', 'f07a36', 'ae3924', 'df6326', 'd54a21', 'f39943', 'e46429')
SIDES = (-1, 1)


class Mason(Carving):
    @contextmanager
    def at(self, x, y, z, yaw=0., scale=1.):
        """Set up a local facade or roof, with the same signs as Godot's yaw."""
        last = self.place
        c, s = cos(yaw)*scale, sin(yaw)*scale
        self.place = lambda p: last((x+p[0]*c+p[2]*s, y+p[1]*scale, z+p[2]*c-p[0]*s))
        try:
            yield
        finally:
            self.place = last

    def relief(self, poly, back, face, paint, name, mat=CHALK):
        self.piece([[(x,y,z) for x,y in poly] for z in (back,face)],
                   lambda j,i,p: tone(paint,1. if j else .71),mat,name)

    def block(self, x,y,z, w,h,d, paint, name='joinery', mat=CHALK):
        self.relief([(x+a*w/2,y+b*h/2) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))],
                    z-d/2,z+d/2,paint,name,mat)

    def brace(self, x1,y1,x2,y2, z, width, depth, color=WOOD):
        line = V((x2-x1,y2-y1,0)).normalized()
        dx,dy = line.y*width/2,-line.x*width/2
        self.relief([(x1-dx,y1-dy),(x2-dx,y2-dy),(x2+dx,y2+dy),(x1+dx,y1+dy)],
                    z-depth*.5,z+depth*.5,color,'mortised strut')

    def crown(self, y, radius, height, z, color, mat=CHALK):
        curve = [(radius*cos(i*pi/10),y+height*sin(i*pi/10)) for i in range(11)]
        self.relief([(-radius,0),(radius,0)] + curve,z-.23,z,color,'arched opening',mat)

    def roll(self, x, y, z, r, height, paint, name='moulding', mat=CHALK, n=8):
        self.tiers([(x,y,z,r,r),(x,y+height,z,r,r)],n,paint,mat,name)


def foundation(g, width, depth, low=-16, top=1.25):
    g.block(0,(top+low)/2,0,width,top-low,depth,'996e57','cellar')
    g.block(0,top-.32,0,width+.83,.67,depth+.82,ASHLAR[3],'paving lip')
    for w,z,angle in ((width,depth,0.),(depth,width,pi/2)):
        for side in SIDES:
            with g.at(side*z/2*sin(angle),0,side*z/2*cos(angle),angle+(pi if side<0 else 0.)):
                for line in range(4):
                    n = round(w/5)+line%2
                    for i in range(n):
                        g.block((i+.5)*w/n-w/2,top-1.52-1.83*line,.06,
                                w/n-.07,1.76,.42,ASHLAR[(i*7+line*3)%5],'cut limestone')


def roof(g, w, d, eave, peak, cols, rows, small=False):
    """Paired pantile roofs. Each clay tile overlaps the lip of the next row."""
    a, b = w/2,d/2
    fall = peak-eave
    g.relief([(-a,eave),(0,peak),(a,eave),(a,eave-.65),(0,peak-.65),(-a,eave-.65)],
             -b,b,'782e25','roof underlay')
    step = d/cols
    # The scallops have cast edges and a curved sunlit crown.
    profile = ((-.495,-.08),(-.49,.15),(-.26,.34),(.045,.4),(.37,.29),(.495,.13),(.495,-.08))
    for side in SIDES:
        for row in range(rows):
            for col in range(cols):
                tint = TERRA[(row*5+col*3+row*col+side)%7]
                rings = []
                for t,overlap in ((row/rows,-.04),((row+1)/rows,.135)):
                    ring = []
                    for v,h in profile:
                        ring.append((a*t*side,peak-fall*t+overlap+h*step*.64,
                                     step*(v+col+.5)-b))
                    rings.append(ring)
                g.piece(rings,lambda j,i,p: tone(tint,(.53,.8,1.,1.11,1.,.78,.56)[i]),
                        CHALK,'barrel tile')
        g.block(side*(a-.07),eave-.55,0,.62,.7,d+.48,WOOD,'fascia')
        for end in SIDES:
            g.brace(0,peak-.15,side*(a+.25),eave-.46,end*(b+.12),.91,.51,WOOD)
            g.brace(0,peak,side*(a+.22),eave-.22,end*(b+.41),.23,.14,BUTTER)
        if not small:
            for i in range(0,cols,2):
                g.block(side*(a-.72),eave-.93,(i+.55)*step-b,1.85,.73,.52,HONEY,'rafter tail')
    for i in range(cols//2+1):
        count=cols//2+1
        g.tube([(0,peak+.19,-b+i*d/count-.055),(0,peak+.19,-b+(i+1)*d/count+.055)],
               [.57,.5],TERRA[(2*i+1)%7],CHALK,7,'ridge cap')


def gabled(g, w,d,base,eave,peak,cols,rows,paint=LIME,small=False):
    # The roof overhang follows the line of the plaster gable.
    shoulder = (peak-eave)*1.12/(w/2+1.12)
    g.relief([(-w/2,base),(w/2,base),(w/2,eave+shoulder-.22),(0,peak-.22),
              (-w/2,eave+shoulder-.22)],-d/2,d/2,paint,'lime rendered gable')
    roof(g,w+2.24,d+2.24,eave,peak,cols,rows,small)
    for s in SIDES:
        g.block(s*(w/2-.17),(base+eave)/2,0,.67,eave-base,d+.28,WOOD,'corner post')
        with g.at(0,0,s*d/2,0. if s>0 else pi):
            g.block(0,eave-.19,.09,w+.11,.5,.61,WOOD)
            for k in SIDES:
                g.brace(k*w*.475,eave-.1,k*w*.24,eave+(peak-eave)*.36,.25,.53,.37)
                g.brace(k*w*.16,eave+(peak-eave)*.72,0,peak-.62,.15,.5,.33)


def posies(g, size=4.4):
    g.block(0,-.54,.94,size,.85,1.18,'89412e','window box')
    for h in (-.77,-.29):
        g.block(0,h,1.,size+.16,.16,1.25,HONEY)
    for i in range(5):
        x = (i-2)*size*.19
        h = .33+.22*sin(i*4.63)
        g.tiers([(x,-.17,1.,.56,.46),(x,h,1.27,.68,.52),(x+.2,h+.28,1.31,.2,.15)],5,
                [MOSS,LEAF,MOSS],detail='leaves',phase=i)
        g.disk((x,h+.17,1.67),(.1,.35,1),.4,.36,.25,'fffbe0' if i%3 else POPPY,
               CHALK,'geranium',5)


def window(g, flowers=False, color=BLUE, simple=False):
    # Set the origin on the stone sill.
    g.crown(4.31,2.34,1.82,.24,BARK)
    g.crown(4.14,2.,1.55,.31,INK)
    g.crown(4.06,1.79,1.29,.37,'367795',GLASS)
    g.block(0,2.76,.47,.22,5.36,.29,HONEY)
    for y in (2.02,4.04):
        g.block(0,y,.47,3.78,.2,.24,HONEY)
    g.block(0,.04,.38,5.33,.51,.91,ASHLAR[3],'sill')
    if not simple:
        for side in SIDES:
            for i in range(3):
                height=5.5-.26*i
                g.block(side*(2.61+.52*i),height*.5+.11,.43,.5,height,.32,
                        color if i!=1 else tone(color,1.24),'shutter')
            for height in (1.27,4.24):
                g.block(side*3.13,height,.63,1.67,.37,.21,SKY if color==BLUE else AQUA)
                g.block(side*2.79,height,.78,.93,.19,.1,BARK,'strap hinge')
    if flowers:
        posies(g)


def chimney(g, x,z,low,high,r):
    g.block(x,(low+high-2.25)/2,z,r*2,high-low-2.25,r*1.83,BRICK,'brick chimney')
    for i in range(6):
        h = high-3.4-i*1.58
        g.block(x,h,z,2*r+.08,.08,r*1.83+.1,'de9963','brick joint')
        g.block(x+(-1)**i*r*.4,h-.71,z+r*.916,.11,1.41,.11,BUTTER,'brick joint')
    for y,k,tint in ((-2.55,1.19,ASHLAR[3]),(-2.93,1.09,BUTTER),(-.22,1.24,ASHLAR[2])):
        g.block(x,high+y,z,2*k*r,.44,1.85*k*r,tint,'stone chimney cap')
    for a in SIDES:
        for b in SIDES:
            g.block(x+.77*r*a,high-1.4,z+.7*r*b,.6,2.16,.61,ASHLAR[3],'vent post')
    g.block(x,high-2.22,z,1.66*r,.26,1.48*r,SOOT,'flue')


def arcade(g, r, height, door=False):
    """Jointed arch stones around a dark cellar opening or a carved timber door."""
    g.crown(height,r,r,.21,SOOT)
    if door:
        g.crown(height-.07,r*.907,r*.93,.29,WOOD)
        for j in range(-3,4):
            h = height+r*(.86-.052*j*j)
            g.block(j*r*.239,h/2,.36,r*.228,h,.15,HONEY if j%2 else 'a95930','door stave')
        for h in (1.01,height*.7):
            for s in SIDES:
                g.block(s*r*.56,h,.51,r*.62,.29,.2,BARK,'forged strap')
        g.disk((.63,height*.52,.64),Z,.33,.33,.25,SUN,COPPER,'door latch',7)
    else:
        for x in (-.63,-.31,0,.31,.63):
            h=height+r*(.86-.63*x*x)
            g.block(r*x,h*.5,.4,.16,h,.14,'6a4237','cellar bars')
        g.block(0,height,.45,r*1.92,.31,.21,WOOD)
    for s in SIDES:
        g.block(s*(r+.45),height*.5,.2,.95,height,.94,ASHLAR[2],'dressed jamb')
        g.block(s*(r+.45),height,.28,1.3,.46,1.1,BUTTER,'impost')
    for k in range(11):
        start,end=pi*(k+.04)/11,pi*(k+.96)/11
        key=k==5
        outer=r+(1.29 if key else .92)
        g.relief([(cos(a)*w,height+sin(a)*w) for a,w in
                  ((start,r),(start,outer),(end,outer),(end,r))],
                 -.03,.93 if key else .68,ASHLAR[(3 if key else k%4)],'voussoir')


def stook(g, x,y,z, size):
    # Sack with a pinched neck, tied cord and a small painted wheat emblem.
    with g.at(x,y,z,0.,size):
        g.tiers([(0,0,0,1.22,1.22),(0,.52,0,1.62,1.35),(-.1,2.62,0,1.53,1.32),
                 (.18,3.51,0,.53,.6),(.1,4.,0,.95,.94)],9,
                ['966646','dcad76','f5d490',BUTTER,LIME],detail='linen sack',rough=.065,smooth=True)
        g.roll(.17,3.38,0,.72,.22,WINE,'drawstring')
        g.block(0,1.58,1.37,.11,1.6,.15,WINE)
        for s in SIDES:
            for i in range(2):
                g.brace(.04*s,1.33+i*.53,.61*s,1.76+i*.53,1.32,.23,.12,WINE)


def loaf(g, x, y, z, scale=1., gilded=False):
    with g.at(x,y,z,0.,scale):
        g.tube([(-2.,0,0),(-1.61,.15,0),(-.67,.25,0),(.67,.25,0),
                (1.61,.15,0),(2.,0,0)],[.25,.69,.78,.78,.69,.25],
               SUN if gilded else 'd77d2b',COPPER if gilded else CHALK,8,'split loaf')
        for i in (-1,0,1):
            g.tube([(i*.86-.22,.82,.31),(i*.86,.67,.64),(i*.86+.23,.34,.78)],
                   .102,LIME,CHALK,4,'scored crust')


def bread_oven(g):
    # A broad chimney throat leans back to join the narrow flue.
    g.block(0,1.9,0,12.1,3.8,10.24,'a76140','brick hearth')
    for row in range(3):
        for i in range(6):
            g.block((i-2.5)*2,.64+1.2*row,5.14,1.92,1.12,.35,
                    ASHLAR[(row*2+i)%5],'bread oven stonework')
    g.block(0,3.94,0,12.68,.74,11.52,ASHLAR[2],'hearthstone')
    g.tiers([(0,4.24,0,5.87,5.03),(0,7.,0,5.86,5.02),(0,9.3,0,5.02,4.45),
             (0,10.47,-.21,4.02,3.71),(0,11.81,-1.,2.58,2.53)],15,
            ['b77a56','f6ce8a','ffebc9','f2cb91','ab5334'],detail='oven vault')
    for h,r in ((4.38,5.98),(8.85,5.37),(10.85,4.02)):
        g.tiers([(0,h,0,r,r*.86),(0,h+.37,0,r-.14,r*.86-.14)],15,
                BRICK,detail='oven belt')
    with g.at(0,4.27,5.21):
        g.crown(1.37,2.93,2.85,.24,SOOT)
        g.crown(1.,2.28,2.11,.32,'952d15')
        for i in range(13):
            a,b=(i+.04)*pi/13,(i+.96)*pi/13
            g.relief([(r*cos(theta),1.37+r*sin(theta)) for theta,r in
                      ((a,2.92),(a,3.84),(b,3.84),(b,2.92))],
                     -2.84,.42,TERRA[(2*i+2)%7],'fire brick')
        for s in SIDES:
            g.block(3.39*s,.68,-.55,.92,1.42,2.,BRICK)
        for i in range(5):
            g.tube([((i-2)*.72,.1,.39),((i-2)*.69,.82,.45),
                    ((i-2)*.55-.26,1.98+.62*cos(2.87*i),.41)],
                   [.32,.39,.036],SUN if i%2 else 'ff742b',GLASS,5,'firelight')
        g.block(0,.14,1.16,6.78,.42,2.81,ASHLAR[2],'baking shelf')
    chimney(g,0,-1.,11.,29.75,1.87)


def striped_stall(g):
    # A striped cloth awning bows under its own weight. The terminal fringe
    # is silhouetted against the shade, and edged in a thin gold binding.
    for x in (-10.,0.,10.):
        g.block(x,3.92,9.94,.55,7.94,.55,WOOD,'stall pole')
        g.block(x,.41,9.94,.81,.73,.81,ASHLAR[3])
        g.block(x,7.19,9.94,.85,.38,.85,HONEY)
        for s in SIDES:
            if abs(x+s*2.18)<11.:
                g.brace(x,5.14,x+s*2.18,7.7,9.94,.34,.38)
    g.block(0,7.61,9.94,21.55,.37,.54,WOOD)
    for i in range(13):
        left = (i-6.5)*1.65
        right = left+1.65
        tint = WINE if i%2==0 else LIME
        rings = []
        for h,dist in ((11.83,-.56),(9.37,2.21),(8.13,5.23),(7.74,8.54),(7.78,10.37)):
            rings.append([(left,h,dist),(left+.83,h+.11,dist),(right,h,dist),
                          (right,h-.12,dist),(left+.83,h-.01,dist),(left,h-.12,dist)])
        g.piece(rings,tint,CHALK,'striped canvas',smooth=True)
        g.relief([(left,7.81),(right,7.81),(right,7.08),(left+1.26,6.7),
                  (left+.83,6.57),(left+.39,6.7),(left,7.08)],10.3,10.43,tint,'scalloped fringe')
    g.block(0,7.75,10.45,21.56,.16,.14,SUN,'binding')
    g.block(0,1.44,8.57,18.73,2.64,3.49,WOOD,'stall')
    for i in range(20):
        g.block((i-9.5)*.92,1.41,10.37,.87,2.47,.17,HONEY if i%2 else 'b36030','planks')
    g.block(0,2.78,8.7,19.31,.37,4.,BUTTER,'counter')
    for i in (-1,0,1):
        g.block(i*6.,3.11,8.86,5.85,.27,2.72,WOOD,'bakers tray')
        for s in SIDES:
            g.block(i*6.+s*2.79,3.33,8.85,.25,.58,3.14,HONEY,'tray rim')
        for j in range(2):
            loaf(g,i*6.,3.84,8.12+j*1.35,1.02)
        loaf(g,i*6.-.23,5.,8.81,.94)


def guild_sign(g):
    g.block(0,3.,-1.62,.44,.49,4.93,WOOD,'sign bracket')
    for x in (-2.66,2.66):
        g.block(x,3.,-1.62,.44,.47,4.96,WOOD)
        for k in range(2):
            g.roll(x,1.33+k*.81,0,.14,1.,GILT,'suspension chain',COPPER)
    g.block(0,3.,0,6.36,.52,.55,HONEY)
    g.disk((0,0,0),Z,4.76,2.46,.38,SUN,COPPER,'bread guild seal',16)
    g.disk((0,0,.27),Z,4.39,2.19,.33,WINE,CHALK,'enameled sign',16)
    loaf(g,0,-.24,.69,1.69,True)
    for s in SIDES:
        g.disk((s*3.78,0,.63),Z,.25,.25,.18,SUN,COPPER,'rivet',6)


def crock(g, x,z,scale,paint):
    with g.at(x,1.25,z,0.,scale):
        g.tiers([(0,0,0,.91,.91),(0,.64,0,1.32,1.32),(0,1.29,0,1.48,1.48),
                 (0,1.84,0,1.31,1.31),(0,2.34,0,1.01,1.01),(0,2.5,0,1.24,1.24),
                 (0,2.73,0,1.11,1.11)],10,[WOOD,paint,paint,paint,paint,BUTTER,paint],
                detail='glazed crock',smooth=True)
        g.roll(0,2.71,0,.88,.07,MOSS,'soil')
        for i in range(4):
            p=V((1.61*cos(i*1.79),3.46+.49*sin(i*3.53),1.58*sin(i*1.79)))
            g.tube([(0,2.66,0),p*.65+Y*1.26,p],[.15,.55,.22],
                   LEAF if i%2 else MOSS,CHALK,5,'sweet pea')
            g.disk(p,(p.x,.79,p.z),.59,.54,.43,POPPY if i%3 else SUN,CHALK,'flower',6)
            g.disk(p+V((p.x,.79,p.z)).normalized()*.41,(p.x,.79,p.z),.19,.16,.17,
                   LIME,CHALK,'heart',5)


def basket(g, x,z,k):
    with g.at(x,1.25,z,0.,k):
        g.tiers([(0,0,0,1.69,1.),(0,1.77,0,2.12,1.41)],12,WOOD,detail='wicker')
        for i in range(6):
            w=1.72+.076*i
            h=i*.287+.19
            g.tiers([(0,h,0,w,w-.68),(0,h+.163,0,w+.04,w-.64)],12,
                    BUTTER if i==5 else HONEY,detail='willow band')
        for s in SIDES:
            g.tube([(s*1.8,1.23,-.61),(s*2.31,1.68,-.55),(s*2.31,1.68,.55),
                    (s*1.8,1.23,.61)],.15,BUTTER,CHALK,5,'basket grip')
        for j in (-1,1):
            loaf(g,0,2.08,j*.65,.82)
        loaf(g,.23,3.,0.,.73)


def barrel(g, x,z):
    with g.at(x,1.25,z):
        g.tiers([(0,0,0,1.22,1.22),(0,1.87,0,1.48,1.48),(0,3.86,0,1.22,1.22)],
                12,HONEY,detail='rain barrel')
        for i in range(12):
            a=tau*i/12
            g.tube([(cos(a)*r,h,sin(a)*r) for r,h in ((1.22,.12),(1.49,1.87),(1.23,3.74))],
                   .044,WOOD,CHALK,4,'stave')
        for h,r in ((.28,1.34),(1.17,1.48),(2.54,1.49),(3.46,1.36)):
            g.roll(0,h,0,r,.22,BARK,'iron hoop',COPPER,12)


def sheaf(g, x,y,z):
    with g.at(x,y,z):
        g.disk((0,0,0),Z,2.95,2.99,.54,GILT,COPPER,'guild plaque',18)
        g.disk((0,0,.32),Z,2.64,2.65,.45,WINE,CHALK,'guild enamel',18)
        for i in SIDES:
            g.brace(i*.43,-1.89,-i*1.24,1.09,.84,.18,.14,BUTTER)
            for j in range(4):
                a=V((i*(.38+.32*j),-.24+j*.51,.86))
                g.tube([a,a+V((i*.31,.08,.02)),a+V((i*.67,.33,.05))],
                       [.064,.24,.026],SUN,COPPER,5,'barley ear')
        g.tube([(0,-1.8,.93),(0,1.44,.98)],.11,SUN,COPPER,5,'barley stem')
        for i in range(-1,2):
            g.tube([(0,.91,.97),(.26*i,1.63,.97),(.55*i,2.05,.97)],
                   [.084,.24,.037],SUN,COPPER,6,'wheat')


def bakery():
    g = Mason('The Golden Crust • oven and flour market')
    with g.at(0,0,-.45):
        foundation(g,57.6,35.5)
    # Taller western shop first, with a lower flour loft set further back.
    with g.at(-15,0,-4.35):
        gabled(g,25.7,25,1.18,23.,38.34,14,9)
    with g.at(11.96,0,-5.31):
        gabled(g,28.56,22.83,1.03,18.,29.5,13,8,'f4d4a2')
    chimney(g,-22.,-6.,23.,42.,1.97)
    # A tiny casement set into each outer slope.
    for x,y,z,s in ((-25.3,25.5,1.1,-1),(24.18,20.1,-9.,1)):
        with g.at(x,0,z,s*pi/2):
            gabled(g,6.71,5.47,y-3,y+3.3,y+6.,5,3,BUTTER,True)
            with g.at(0,y-.86,2.78,0.,.64):
                window(g,simple=True)
    for x,z,w,y in ((-15,8.15,25.7,12.72),(11.96,6.105,28.56,10.55)):
        g.block(x,y,z,w+.3,.6,.87,HONEY,'oak overhang')
    with g.at(-18.45,1.26,8.16):
        arcade(g,3.4,5.84,True)
    with g.at(-18.45,13.0,12.01):
        guild_sign(g)
    for x in (-22.21,-10.68):
        with g.at(x,15.15,8.15):
            window(g,True)
    with g.at(-15.,26.25,8.15,0.,.83):
        window(g,True)
    for x in (3.64,11.81,20.25):
        with g.at(x,12.29,6.105,0.,.74):
            window(g,False,TEAL)
    with g.at(11.96,20.04,6.105,0.,.7):
        window(g,simple=True)
    for x,z,side,n in ((-27.85,-4.35,-1,3),(26.24,-5.31,1,2)):
        with g.at(x,0,z,side*pi/2):
            for j in range(n):
                c=(j-(n-1)*.5)*8.63
                for h in (3.45,13.06 if side<0 else 10.78):
                    with g.at(c,h,0.,0.,.84):
                        window(g,flowers=h>11,simple=h<10.)
    # The reverse slopes face the ridge on the return leg.
    for x,z in ((-15.,-16.85),(11.96,-16.725)):
        with g.at(x,0,z,pi):
            with g.at(-4.8,1.28,0.):
                arcade(g,2.98,5.32,True)
            for side in SIDES:
                with g.at(side*6.,13.47 if x<0 else 11.2,0.,0.,.85):
                    window(g)
            with g.at(0,24.86 if x<0 else 19.18,0.,0.,.72):
                window(g,simple=True)
            g.block(0,10.26,0,25.69,.84,.79,WOOD)
    with g.at(21,1.25,11.):
        bread_oven(g)
    with g.at(.59,1.25,6.22):
        striped_stall(g)
    for x,z,k in ((-25,11.,1.09),(-24.1,13.49,.9),(-13.68,12.,1.18),(-11.83,14.71,.86),
                  (12.97,13.47,.98),(14.18,16.32,.75),(-26.,15.66,.85)):
        stook(g,x,1.25,z,k)
    for j in range(4):
        g.block(-18.45,.99-.34*j,17.73+j*.56,9.1+j*.29,.55,.96,ASHLAR[3-j%3],'steps')
    basket(g,-12.03,16.54,.82)
    basket(g,10.73,16.19,.77)
    crock(g,26.34,15.09,.89,TEAL)
    crock(g,-22.19,15.58,.83,BRICK)
    crock(g,-22.63,-17.94,.79,BLUE)
    for x,y in ((-26.22,9.59),(-11.47,9.23)):
        lantern(g,x,y,9.79)
    return g


def lantern(g, x,y,z):
    g.tube([(x,y+1.76,z-1.65),(x,y+1.83,z-.61),(x,y+1.55,z),
            (x,y+1.19,z)],.13,BARK,CHALK,5,'forged crook')
    for s in SIDES:
        g.roll(x,y+s*.76-.1,z,.77,.21,GILT,'lamp collar',COPPER)
    g.tiers([(x,y-.69,z,.47,.47),(x,y+.63,z,.72,.72)],6,
            'ffbc4e',GLASS,'amber lantern')
    g.tiers([(x,y+.87,z,.87,.87),(x,y+1.32,z,.17,.17)],6,TEAL,COPPER,'lamp hood')
    for i in range(6):
        a=tau*i/6
        g.tube([(x+.47*cos(a),y-.8,z+.47*sin(a)),(x+.73*cos(a),y+.7,z+.73*sin(a))],
               .086,BARK,CHALK,4,'lamp ribs')


def rooster(g):
    """Wrought iron weather vane and a repoussé cock with a split tail."""
    g.roll(0,-1.,0,.14,7.39,BARK,'spindle',COPPER)
    g.disk((0,3.12,0),Y,.61,.61,.72,SUN,COPPER,'bearing',9)
    g.brace(-4.21,3.46,4.47,3.46,0.,.21,.23,GILT)
    g.relief([(3.11,2.53),(5.18,3.46),(3.11,4.35)],-.15,.15,SUN,'direction arrow',COPPER)
    for k in range(3):
        for s in SIDES:
            g.brace(-2.91-.53*k,3.46,-3.72-.53*k,3.46+s*.86,0.,.23,.2,SUN)
    g.relief([(-1.92,6.21),(-1.38,5.34),(-1.05,4.69),(-.44,4.28),(.69,4.28),
              (1.27,4.99),(1.09,6.35),(1.86,6.33),(.98,6.87),(.69,7.43),
              (.41,7.02),(.12,7.31),(.04,6.76),(-.42,6.97),(-.18,6.19),
              (-.41,5.66),(-1.19,5.77)],-.18,.18,SUN,'rooster',COPPER)
    for k in range(3):
        g.tube([(-.85,5.04,0.),(-1.66,6.24-.38*k,0.),(-2.6,6.53-.53*k,0.),
                (-3.12,6.24-.64*k,0.),(-3.36,5.66-.7*k,0.)],
               [.19,.24,.22,.13,.041],GILT if k==1 else SUN,COPPER,5,'tail feathers')
    for s in SIDES:
        g.disk((-.34,5.2,.22*s),s*Z,.83,.45,.13,GILT,COPPER,'wing',8)
        g.disk((.69,6.54,.21*s),s*Z,.105,.105,.1,BARK,CHALK,'eye',6)
        g.brace(s*.4,4.63,s*.6,3.56,0.,.15,.18,GILT)


def balcony(g):
    # Long roofed loggia with crossed rails, carved corbels and flower boxes.
    g.block(0,10.97,4.07,27.54,1.15,8.37,BARK,'veranda joists')
    g.block(0,11.52,4.07,28.07,.31,8.75,HONEY,'parapet cap')
    for side in SIDES:
        with g.at(side*13.07,0.,4.04,side*pi/2):
            for h in (11.91,14.37):
                g.block(0,h,0.,8.13,.31,.46,WOOD)
            for x in (-2.,2.):
                for k in SIDES:
                    g.brace(x+k*2.,11.91,x-k*2.,14.37,.04,.33,.38,HONEY)
    for j in range(5):
        x = (j-2)*6.5
        g.block(x,12.13,7.82,.74,21.92,.74,WOOD,'oak pier')
        for h in (2.45,10.01,14.56,21.32):
            g.block(x,h,7.82,1.04,.49,1.04,HONEY,'pier collar')
        for s in SIDES:
            if abs(x+s*2.12)<13.:
                for h in (10.45,21.95):
                    g.brace(x,h-2.71,x+s*2.31,h,7.82,.54,.61,HONEY)
        if j<4:
            for s in SIDES:
                g.brace(x+3.25+s*3.11,11.86,x+3.25-s*3.11,14.36,7.82,.36,.48,HONEY)
            if j%2:
                with g.at(x+3.25,14.44,7.19,0.,.91):
                    posies(g,5.37)
            else:
                lantern(g,x+3.25,19.69,7.72)
    for y in (11.93,14.37,21.9):
        g.block(0,y,7.83,26.95,.53,.69,WOOD)
    # Single pitched green copper roof breaks up the larger terracotta roof.
    g.piece([[(-14.,y,z),(14.,y,z),(14.,y-.53,z),(-14.,y-.53,z)]
             for y,z in ((25.38,-.48),(22.1,8.01),(22.09,8.63))],TEAL,COPPER,'loggia roof')
    for i in range(-7,8):
        g.tube([(i*1.98,25.4,-.48),(i*1.98,22.16,8.01),(i*1.98,22.13,8.64)],
               .17,AQUA,COPPER,5,'raised copper seam')


def inn():
    g=Mason('The Weathercock • inn and barrel cellar')
    with g.at(0,0,-.33):
        foundation(g,50.1,32.)
    # Gable ends face the bridge and orchard, with a cross-wing over the entrance.
    with g.at(0.,0.,-3.26,pi/2):
        gabled(g,23.84,47.,1.19,27.72,40.91,23,8,'f4d092')
    with g.at(-12.83,0.,6.19):
        gabled(g,17.44,15.1,1.21,31.92,44.41,9,6,LIME)
    chimney(g,12.,-7.22,34.,45.89,1.87)
    with g.at(-12.83,44.57,10.8):
        rooster(g)
    # A high, narrow guild-room gable faces the square.
    with g.at(-12.83,0.,13.74):
        for h in (10.39,11.16,20.84,29.97):
            g.block(0,h,.13,17.72,.58,.8,WOOD,'storey rail')
        for x in (-7.86,0.,7.86):
            g.block(x,20.92,.27,.68,20.5,.66,WOOD)
        for s in SIDES:
            for h in (12.22,22.25):
                with g.at(3.94*s,h,0.,0.,.85):
                    window(g,flowers=True,color=TEAL)
                for sign in SIDES:
                    g.brace(3.94*s+sign*3.27,h+5.1,3.94*s+sign*1.14,h+7.81,.29,.34,.37)
        with g.at(0.,1.26,0.):
            arcade(g,4.28,4.16,True)
        for s in SIDES:
            lantern(g,s*6.44,8.09,1.67)
        with g.at(0.,33.,0.,0.,.85):
            window(g,color=TEAL)
        for i in range(3):
            g.block(0,.9-i*.42,2.19+i*.56,11.65+i*.53,.5,.73,ASHLAR[i],'squared stoop')
    with g.at(9.62,0.,8.54):
        for x in (-8.83,.18,9.19):
            with g.at(x,1.26,0.):
                arcade(g,3.4,4.36)
            with g.at(x,13.18,0.):
                window(g,False,TEAL)
        balcony(g)
    # Recessed timber braces continue around the side and rear facades.
    for s in SIDES:
        with g.at(23.5*s,0,-3.26,s*pi/2):
            for h in (10.31,20.23):
                g.block(0,h,.21,23.84,.72,.66,WOOD)
            for x in (-10.83,0,10.83):
                g.block(x,14.16,.21,.65,26.85,.64,WOOD)
            for k in SIDES:
                for h in (2.85,12.48,21.16):
                    with g.at(k*5.49,h,0.,0.,.84):
                        window(g,flowers=h==12.48,color=TEAL,simple=h>20)
                g.brace(k*.41,25.43,k*3.66,27.69,.21,.48,.5)
                g.brace(k*10.53,24.19,k*8.45,27.66,.21,.5,.5)
            with g.at(0.,29.32,0.):
                window(g,simple=True)
    with g.at(0.,0.,-15.18,pi):
        for h in (10.25,20.15):
            g.block(0,h,.14,47.,.74,.73,WOOD,'tie beam')
        for j in range(6):
            x=(j-2.5)*9.24
            g.block(x,14.21,.21,.62,26.86,.69,WOOD)
            if j==5:
                break
            for h in (1.87,12.54):
                with g.at(x+4.62,h,0.,0.,.8):
                    window(g,flowers=j%2==1 and h>10.,simple=h<10.)
            for s in SIDES:
                g.brace(x+4.62+s*4.29,20.66,x+4.62-s*4.29,27.36,.17,.57,.51)
    sheaf(g,9.62,25.86,8.88)
    for x,z in ((18.,13.32),(14.86,13.66),(-.35,12.99)):
        barrel(g,x,z)
    crock(g,-21.91,13.71,1.18,BRICK)
    crock(g,-4.17,14.31,.84,TEAL)
    crock(g,21.17,12.85,1.27,BLUE)
    return g


def cote():
    g=Mason('Letter house • tower of the homing pigeons')
    with g.at(-3.24,0.,0.):
        foundation(g,21.38,20.16,-15)
    with g.at(-5.53,0.,.02):
        gabled(g,13.74,17.82,1.21,15.28,23.92,8,5,'ffe9bf',True)
    with g.at(-6.1,1.25,8.95,0.,.77):
        arcade(g,2.68,5.01,True)
    with g.at(-6.15,9.24,8.95,0.,.74):
        window(g,flowers=True)
    for x,y,z,angle in ((-12.4,6.37,-3.5,-pi/2),(-5.45,8.61,-8.9,pi),
                        (-5.45,16.62,-8.9,pi)):
        with g.at(x,y,z,angle,.67):
            window(g,simple=True)
    # A raised dovecote with three concentric courses of nest boxes. Alternating
    # entrances keep the pigeons clear of one another at take-off.
    with g.at(7.29,0.,1.64):
        g.tiers([(0,-15,0,6.79,6.79),(0,1.76,0,6.72,6.72),(0,2.52,0,5.78,5.78),
                 (0,14.,0,5.36,5.36),(0,16.41,0,6.12,6.12),(0,23.98,0,6.12,6.12)],16,
                ['825343',ASHLAR[0],BUTTER,LIME,'c57546','f2c079'],detail='tower drum')
        for y,r,tint in ((2.12,6.64,ASHLAR[2]),(14.,5.92,WOOD),(16.2,6.47,HONEY),
                         (18.55,6.51,WOOD),(20.91,6.52,WOOD),(23.54,6.57,WOOD)):
            g.roll(0,y,0,r,.41,tint,'landing shelf',n=16)
        for course in range(3):
            for i in range(12):
                a=tau*(i+.5*(course%2))/12
                with g.at(5.98*sin(a),16.59+2.35*course,5.98*cos(a),a):
                    g.relief([(-.56,0),(.56,0),(.56,.89),(0,1.41),(-.56,.89)],
                             -.3,.26,SOOT,'nest opening')
        for i in range(4):
            a=pi*.5*i
            with g.at(5.52*sin(a),5.6,5.52*cos(a),a,.59):
                window(g,simple=True)
        # Flared copper cap, four rain courses and a gilded ball at the apex.
        for j in range(4):
            r=6.95-j*1.64
            h=23.85+j*2.08
            g.tiers([(0,h,0,r,r),(0,h+.41,0,r-.34,r-.34),
                     (0,h+2.22,0,r-1.78,r-1.78)],16,
                    [AQUA,TEAL,'25827d'],COPPER,'copper courses',pi/16)
        g.roll(0,31.,0,.23,2.92,GILT,'finial',COPPER)
        g.disk((0,32.78,0),Y,.85,.85,.91,SUN,COPPER,'ball',9)
    crock(g,-11.53,9.64,.79,TEAL)
    for i in range(3):
        g.block(-6.1,.98-.38*i,10.62+.59*i,7.11+.38*i,.59,.61,ASHLAR[3-i],'steps')
    return g


def export(key, sculpt):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    g=sculpt()
    obj=g.finish([material('Warm masonry and chestnut',.78),
                  material('Hammered brass and verdigris',.42,.26),
                  material('Amber and sky glass',.26,.08,(.074,.038,.009))],
                 release_geometry=True)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.context.view_layer.update()
    path=OUT/(key+'.glb')
    painted_glb(obj,path)
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(key+'.blend'))) == {'FINISHED'}
    stats={'file':path.name,'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
           'draws':len(obj.data.materials),'parts':dict(g.parts)}
    xyz=[(v[0],v[2],-v[1]) for v in obj.bound_box]
    stats.update(min=list(map(min,zip(*xyz))),max=list(map(max,zip(*xyz))))
    assert 0 < stats['triangles'] and stats['min'][1] <= -15
    print(key,stats['triangles'],'triangles',stats['min'],stats['max'],flush=True)
    return stats


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    QA.mkdir(parents=True,exist_ok=True)
    report=[export(key,make) for key,make in (('bakery',bakery),('inn',inn),('cote',cote))]
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    total=sum(item['triangles'] for item in report)
    assert total <= 105000 and report[2]['triangles']<=10000
    print('PASS Red Sheaf village',total,'triangles',flush=True)


if __name__ == '__main__':
    main()
