"""The Meridian Limited, its observation car and the vaults at Sundial Station.

Run python -B tools/world_tour_blender.py clockwork_express from the project.
Godot metres. Train heads +X, gauge 4.9, couplers at X +/-13.2 and Y 2.45.
Trail steam from (6.8, 11.65, 0). The station platform faces the route at +Z.
"""
import json
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, X, Y, Z, material, tone
from meadow_bakery import Mason, SIDES
from tour_paint import painted_glb

OUT = ROOT / 'godot/art/clockwork'
QA = ROOT / 'artifacts/expedition/art/express'
PAINT, METAL, LIGHT = range(3)
INK, IRON, STEEL, SILVER = '111731', '27304b', '566885', '94a3bb'
OXIDE, COPPER, BRASS, GILT, SUN = '803722', 'bc622d', 'dd8d32', 'ffbf47', 'ffe587'
TAR, WINE, RED, VERMILION = '3b1928', '811c35', 'c42035', 'ef4234'
NIGHT, TEAL, TURQUOISE, CREAM = '133558', '146377', '40b5a7', 'ffdfa6'
BRICK, ROSE, STONE = '994547', 'cb7051', 'e59b6a'


def spindle(g, profile, y, z, n, name, mat=METAL):
    """Turn a horizontal profile about the X axle."""
    g.piece([[(x,y+r*cos(tau*i/n),z+r*sin(tau*i/n)) for i in range(n)]
             for x,r,_ in profile], lambda j,i,p: profile[j][2], mat, name, smooth=True)


def ring(g, x,y,z, radius, width, depth, paint, n=24, name='brass lip'):
    # A bevel on the outside catches the sun on the clock and the wheel tires.
    profile = ((radius-width,-depth),(radius-width,depth),(radius-width*.24,depth),
               (radius,depth*.44),(radius,-depth))
    g.piece([[(x+r*cos(a),y+r*sin(a),z+d) for r,d in profile]
             for a in (i*tau/n for i in range(n+1))],
            lambda j,i,p: tone(paint,(.59,.84,1.14,.94,.56)[i]), METAL, name)


def star(g, x,y,z, r, paint, rays=4):
    points = [(x+r*k*cos(i*pi/rays),y+r*k*sin(i*pi/rays))
              for i in range(2*rays) for k in [.34 if i%2 else (1 if i%4==0 else .76)]]
    g.relief(points,z-.04,z+.07,paint,'compass star',METAL)


def vault_x(g, left,right,y, half, rise, paint, name):
    # A curved crown over a rebated soffit, including the roof's dark underside.
    profile = [(-half,y-.22),(half,y-.22)]
    profile += [(half*cos(i*pi/10),y+rise*sin(i*pi/10)) for i in range(11)]
    g.piece([[(x,v,z) for z,v in profile] for x in (left,right)],
            lambda j,i,p: tone(paint,.5 if i<2 else 1.), PAINT,name)


def wheels(g, x,r, driver=False, simple=False):
    g.block(x,r,0,.53,.56,4.92,IRON,'axle',METAL)
    if not driver:
        for s in SIDES:
            g.block(x,r+.59,s*1.81,1.05,1.42,.57,IRON,'axle box',METAL)
    for side in SIDES:
        with g.at(x,r,2.45*side,pi if side<0 else 0):
            if simple:
                g.tube([(0,0,-.29),(0,0,.18)],r,STEEL,METAL,12,'carriage tire')
                g.tube([(0,0,.12),(0,0,.27)],r*.77,IRON,METAL,10,'pressed wheel')
            else:
                n = 20 if driver else 12
                ring(g,0,0,0,r,r*.18,.24,SILVER,n,'steel tire')
                ring(g,0,0,.18,r*.9,r*.13,.12,RED,n,'driving rim')
                for j in range(6 if driver else 4):
                    a = j*pi/(6 if driver else 4)
                    dx,dy = .81*r*cos(a),.81*r*sin(a)
                    g.brace(-dx,-dy,dx,dy,.12,.11*r,.19,VERMILION)
            g.tube([(0,0,-.25),(0,0,.36)],.26*r,
                   BRASS if driver else COPPER,METAL,8,'wheel hub')
            if driver:
                g.tube([(0,0,.34),(0,0,.47)],.16*r,GILT,METAL,8,'grease cap')


def coupler(g, end):
    g.block(end*12.35,2.45,0,1.5,.37,.55,STEEL,'drawbar',METAL)
    g.block(end*12.93,2.45,0,.54,.60,1.03,IRON,'coupler',METAL)
    for side in SIDES:
        spindle(g,[(end*11.62,.24,IRON),(end*12.3,.26,STEEL),
                   (end*12.39,.43,COPPER),(end*12.56,.43,IRON)],
                2.58,side*1.93,8,'buffer')


def coach():
    g = Mason('Meridian observation saloon')
    g.block(0,2.36,0,23.55,.69,5.44,IRON,'undercarriage')
    g.block(0,1.48,0,8.6,.98,3.6,STEEL,'luggage hold')
    for end in SIDES:
        for x in (6.95,10.14):
            wheels(g,end*x,1.13,simple=True)
        coupler(g,end)
        for side in SIDES:
            g.block(end*8.52,1.87,side*2.75,5.36,.43,.22,IRON,'bogie')
            for k in range(3):
                g.block(end*8.52,1.28+k*.16,side*2.82,1.26+k*.33,.105,.21,
                        COPPER,'leaf spring',METAL)
            for i in range(2):
                g.block(end*10.23,1.78+i*.37,side*(3.12-i*.27),2.18,.15,.67,
                        COPPER,'stirrup',METAL)
    g.block(0,5.2,0,23.37,5.21,5.76,WINE,'lacquered coach')
    for side in SIDES:
        with g.at(0,0,side*2.88,pi if side<0 else 0):
            for y,h,w,col in [(2.68,.36,.5,TAR),(2.94,.14,.43,GILT),(4.67,.21,.28,BRASS),
                              (4.88,.15,.35,SUN),(7.39,.26,.42,RED),(7.75,.23,.61,GILT)]:
                g.block(0,y,.02,23.66,h,w,col,'belt rail')
            for k in range(-3,4):
                with g.at(2.57*k,0,0):
                    g.block(0,3.78,.04,2.22,1.36,.12,RED,'mahogany panel')
                    g.block(0,3.78,.12,2.01,1.07,.09,WINE,'raised field')
                    star(g,0,3.78,.19,.51,GILT)
                    g.block(0,6.08,.08,2.39,2.32,.2,TAR,'window reveal')
                    g.relief([(-1.01,5.08),(1.01,5.08),(1.01,6.78),(.68,7.05),
                              (-.68,7.05),(-1.01,6.78)],.17,.21,
                             SUN if k%3 else 'ff9e47','saloon window',LIGHT)
                    g.block(0,6.57,.26,2.14,.1,.13,COPPER,'muntin')
                    g.block(-1.28,5.18,.13,.12,4.37,.23,BRASS,'oak post')
                    if k%2:
                        g.block(-.86,5.99,.25,.34,2.08,.11,RED,'curtain')
            for s in SIDES:
                x = s*10.26
                g.block(x,5.08,.09,2.32,4.26,.26,TAR,'vestibule')
                g.block(x,5.06,.21,1.88,4.2,.15,RED,'door')
                g.block(x,5.95,.31,1.36,1.85,.1,CREAM,'door light',LIGHT)
                g.block(x,3.68,.29,1.39,.98,.13,WINE,'door inset')
                g.block(x-s*.49,4.69,.33,.55,.13,.23,GILT,'door handle',METAL)
                g.block(x,6.42,.39,1.39,.09,.14,COPPER,'door transom')
                for dx in SIDES:
                    g.block(x+dx*1.1,4.51,.36,.14,3.25,.18,BRASS,'grab rail',METAL)
        with g.at(side*11.67,0,0,side*pi/2):
            g.block(0,5.,.08,2.82,4.62,.27,INK,'gangway')
            g.block(0,5.,.22,2.31,4.21,.19,TAR,'sliding door')
            g.block(0,5.85,.34,1.43,1.79,.12,SUN,'door light',LIGHT)
            for s in SIDES:
                g.block(2.1*s,5.62,.19,.4,.83,.32,'ff7d37','tail lamp',LIGHT)
                g.block(2.1*s,6.11,.19,.62,.18,.53,BRASS,'tail lamp hood',METAL)
                g.block(2.1*s,5.12,.19,.59,.17,.48,IRON,'tail lamp cup',METAL)
    vault_x(g,-12.05,12.05,7.97,3.41,1.04,NIGHT,'car roof')
    g.block(0,8.95,0,18.93,.87,2.97,BRASS,'clerestory')
    for s in SIDES:
        g.block(0,9.07,1.49*s,18.14,.36,.14,SUN,'upper lights',LIGHT)
        for k in range(-4,5):
            g.block(2.14*k,9.04,1.57*s,.21,.61,.13,IRON,'skylight frame')
    vault_x(g,-9.7,9.7,9.55,1.9,.45,TEAL,'clerestory cap')
    for k in (-11.4,-8.,-4.,0,4.,8.,11.4):
        vault_x(g,k-.085,k+.085,7.99,3.44,1.13,BRASS,'roof rib')
    for k in (-6.,0.,6.):
        g.roll(k,9.93,0,.48,.42,BRASS,'vent',METAL,8)
        g.roll(k,10.26,0,.71,.24,IRON,'vent cap',METAL,8)
    return g


def locomotive():
    g = Mason('Meridian Limited')
    for x in (-4.7,-.6,3.5):
        wheels(g,x,2.,driver=True)
    for x,r in [(-9.38,1.31),(7.51,1.13),(10.08,1.13)]:
        wheels(g,x,r)
    coupler(g,-1)
    g.block(-.31,2.67,0,22.95,.89,3.73,IRON,'chassis')
    g.block(-.84,4.14,0,21.96,.39,6.16,RED,'running board')
    g.block(-.84,4.39,0,22.04,.15,6.22,GILT,'running board trim',METAL)
    for side in SIDES:
        z = side*3.03
        for x in (-9.38,8.8):
            g.block(x,1.99,side*1.83,4.82,.52,.62,STEEL,'idler beam',METAL)
        for k in range(3):
            g.block(-.6,2.73-k*.26,side*1.91,11.69,.15,.26,WINE,'suspension',METAL)
        g.block(-.6,1.41,z,8.63,.26,.23,BRASS,'coupling rod',METAL)
        for x in (-4.7,-.6,3.5):
            g.brace(x,2,x+.11,1.41,z,.33,.27,IRON)
            g.tube([(x,1.41,z),(x,1.41,side*3.31)],.245,SUN,METAL,8,'crankpin')
        g.brace(-.6,1.41,7.12,2.89,side*3.19,.26,.17,SILVER)
        spindle(g,[(6.85,.52,BRASS),(6.97,.72,GILT),(7.22,.72,COPPER),
                   (7.35,.7,RED),(9.31,.7,WINE),(9.39,.74,GILT),(9.58,.73,BRASS)],
                2.98,side*2.64,10,'steam cylinder')
        g.block(-9.44,3.23,side*2.42,4.44,1.88,.86,WINE,'coal bunker')
        for j in range(5):
            g.block(-8.86+.51*j,3.41,side*2.87,.23,1.06,.17,COPPER,'firebox vent',METAL)
        for i in range(3):
            g.block(-10.12,2.46+.5*i,side*3.,1.98,.18,.69,BRASS,'cab step')
    # Boiler jacket and six separately raised brass bands.
    spindle(g,[(-6.21,2.34,OXIDE),(-5.1,2.35,RED),(-4.84,2.27,IRON),(5.35,2.22,INK),
               (5.46,2.34,RED),(5.71,2.35,WINE),(6.03,2.25,IRON),(9.48,2.21,INK),
               (9.63,2.15,COPPER),(9.73,1.84,GILT),(9.79,1.58,IRON),(9.96,.53,INK)],
            6.08,0,24,'smokebox')
    for x,r in [(-4.81,2.39),(-2.36,2.35),(.45,2.34),(3.08,2.33),(5.78,2.4),(9.38,2.34)]:
        spindle(g,[(x-.12,r,BRASS),(x+.12,r,GILT)],6.08,0,20,'boiler band')
    for s in SIDES:
        g.tube([(-5.62,6.11,2.55*s),(8.19,6.11,2.55*s),(8.67,5.75,2.55*s),
                (8.67,4.29,2.55*s)],.105,GILT,METAL,6,'hand rail')
        for x in (-4.81,.45,5.78):
            g.block(x,6.08,2.37*s,.21,.21,.51,BRASS,'stanchion',METAL)
        g.block(1.4,5.16,2.25*s,13.37,.51,.32,RED,'speed stripe')
        g.block(2.1,5.19,2.43*s,11.64,.13,.1,SUN,'pinstripe')
        for x in (-1.11,1.79,4.41):
            g.disk((x,7.04,2.03*s),s*Z,.39,.39,.21,COPPER,METAL,'washout plug',8)
            g.disk((x,7.04,2.26*s),s*Z,.24,.24,.14,GILT,METAL,'hex bolt',6)
        for j in range(12):
            g.tube([(-5.33+j*1.23,4.14,3.05*s),(-5.33+j*1.23,4.14,3.16*s)],
                   .095,SUN,METAL,6,'rivet')
    with g.at(9.98,6.08,0,pi/2):
        ring(g,0,0,-.12,1.57,.12,.17,BRASS,24,'fire door')
        g.disk((0,0,.06),Z,.96,.96,.24,RED,PAINT,'red seal',16)
        star(g,0,0,.36,.86,SUN,8)
        for j in range(12):
            a = j*tau/12
            g.tube([(1.29*cos(a),1.29*sin(a),-.19),(1.29*cos(a),1.29*sin(a),.12)],
                   .084,GILT,METAL,6,'dog bolt')
    # The forward lamp sits above the smokebox door, with a deep brass hood.
    g.block(9.59,8.,0,1.15,.98,.88,COPPER,'lamp foot',METAL)
    for y,z,r,x in [(8.59,0,.76,10.04),(4.84,-2.38,.47,10.28),(4.84,2.38,.47,10.28)]:
        spindle(g,[(x-1.23,r*.61,IRON),(x-.45,r,IRON),(x-.12,r*1.13,GILT),
                   (x+.13,r*1.08,BRASS)],y,z,12,'lamp housing')
        g.disk((x+.13,y,z),X,.9*r,.9*r,.4*r,CREAM,LIGHT,'lamp lens')
    for x,r,h in [(-2.88,1.08,10.),(2.41,.78,9.29)]:
        g.tiers([(x,y,0,r*k,r*k) for y,k in [(7.95,1.34),(8.63,1.09),(h-.49,1.),
                 (h-.15,.87),(h,.41)]],12,[COPPER,BRASS,GILT,SUN,BRASS],METAL,'steam dome',smooth=True)
        g.roll(x,8.41,0,1.29*r,.24,RED,'dome plinth',PAINT,12)
    g.tiers([(6.8,y,0,r,r) for y,r in [(7.9,1.35),(8.54,.96),(8.8,.72),(9.71,.74),
             (10.71,1.39),(11.35,1.46),(11.41,1.58),(11.65,1.58),(11.65,1.18),(11.13,1.14)]],
            16,[COPPER,GILT,IRON,IRON,INK,IRON,BRASS,SUN,OXIDE,INK],METAL,'flared stack',smooth=True)
    g.roll(6.8,10.7,0,1.47,.19,RED,'stack ribbon',PAINT,16)
    # The cab wraps around the firebox, and the driver looks through an arched light.
    g.block(-8.87,7.,0,5.89,5.1,5.79,RED,'cab')
    for s in SIDES:
        with g.at(-8.87,0,s*2.88,pi if s<0 else 0):
            g.block(0,5.57,.1,5.58,1.76,.14,WINE,'enamel field')
            g.block(0,5.57,.18,5.18,1.43,.09,RED,'enamel frame')
            for x in (-1.33,1.33):
                with g.at(x,6.56,.33):
                    g.crown(1.94,1.24,.57,0,TAR)
                    g.crown(1.87,1.01,.41,.09,SUN,LIGHT)
                    g.block(0,1.2,.18,.13,2.43,.14,BRASS,'muntin')
            for x in (-2.82,2.82):
                g.block(x,7.04,.15,.21,5.1,.26,BRASS,'cab corner',METAL)
            star(g,0,5.54,.27,.68,GILT)
            for dx in SIDES:
                g.block(1.42*dx,5.54,.25,1.48,.13,.13,GILT,'wing')
        with g.at(-8.87+s*2.95,0,0,s*pi/2):
            for x in (-1.86,1.86):
                g.block(x,8.03,.06,1.56,2.22,.12,TAR,'windscreen frame')
                g.block(x,8.03,.16,1.24,1.93,.14,SUN,'windscreen',LIGHT)
            if s<0:
                g.block(0,5.94,.1,1.88,4.5,.24,TAR,'rear door')
                g.block(0,6.13,.25,1.58,3.72,.12,WINE,'door inset')
                g.block(0,7.34,.37,1.13,1.61,.16,CREAM,'rear light',LIGHT)
                for dx in SIDES:
                    g.block(dx*2.49,5.32,.19,.21,3.27,.27,GILT,'cab rail',METAL)
    vault_x(g,-12.23,-5.44,9.82,3.41,.91,NIGHT,'cab roof')
    for s in SIDES:
        g.block(-8.84,9.6,s*3.16,6.84,.27,.56,GILT,'roof edge',METAL)
    for x in (-12.03,-8.82,-5.65):
        vault_x(g,x-.1,x+.1,9.87,3.45,.94,BRASS,'copper roof strap')
    g.block(-8.83,10.66,0,2.63,.41,2.21,TEAL,'cab hatch')
    for i in range(5):
        g.block(-9.74+.45*i,10.92,0,.25,.18,1.86,BRASS,'hatch louvre',METAL)
    # A swept wedge of overlapping open bars, with a gold leading edge.
    g.block(10.86,3.37,0,.71,.69,6.38,RED,'buffer beam')
    g.block(11.24,3.42,0,.13,.26,6.47,GILT,'buffer trim',METAL)
    for s in SIDES:
        g.tube([(11.91,.51,3.29*s),(13.04,.51,0)],.16,GILT,METAL,6,'pilot edge')
        for j in range(6):
            k = (j+.5)/6
            g.tube([(11.09,3.23,s*2.91*k),(13.04-1.13*k,.51,s*3.29*k)],
                   [.11,.14],RED,PAINT,5,'pilot bar')
    return g

def dial(g):
    # Nested stepped bezels frame a sunburst escapement. Hands read 10:09.
    for z,r,paint,mat in [(-.45,11.49,OXIDE,METAL),(.04,11.04,GILT,METAL),
                          (.41,10.43,INK,PAINT),(.68,9.71,CREAM,LIGHT),(.98,8.18,NIGHT,PAINT)]:
        g.tube([(0,0,z-.58),(0,0,z)],r,paint,mat,40,'clock dial')
    for r,w,z,c in [(11.12,.48,.15,SUN),(9.67,.22,.68,BRASS),
                    (8.29,.29,1.,GILT),(6.56,.18,1.08,BRASS),(4.73,.12,1.08,GILT)]:
        ring(g,0,0,z,r,w,.16,c,40,'dial bezel')
    for j in range(48):
        a = j*tau/48
        v = V((cos(a),sin(a),0))
        h = V((-sin(a),cos(a),0))
        major = j%4==0
        p = [v*r+h*d for r,d in [(8.28 if major else 8.94,0),(9.,.37 if major else .13),
                                 (9.59,0),(9.,-.37 if major else -.13)]]
        g.relief([(u.x,u.y) for u in p],.65,.96,INK,'hour index')
        if major:
            g.disk(v*7.38+Z*1.09,Z,.34,.34,.19,SUN,LIGHT,'zodiac light',6)
            for k in (-1,1):
                g.brace(4.81*v.x,4.81*v.y,6.36*v.x+.87*k*h.x,
                        6.36*v.y+.87*k*h.y,1.05,.18,.23,TEAL)
    star(g,0,0,1.24,4.69,BRASS,12)
    for t,r,z in [(10.15,5.64,1.52),(1.8,8.42,1.84)]:
        a = pi/2-t*pi/6
        points = [(d*cos(a)-h*sin(a),d*sin(a)+h*cos(a))
                  for d,h in [(-1.58,0),(-.79,-.49),(r*.62,-.19),(r*.77,-.64),
                              (r,0),(r*.77,.64),(r*.62,.19),(-.79,.49)]]
        g.relief(points,z-.13,z+.16,SUN,'clock hand',METAL)
    g.disk((0,0,2.07),Z,1.,1.,.6,RED,PAINT,'garnet hub',12)
    star(g,0,0,2.71,.57,CREAM)


def winged_wheel(g):
    """Wear the express's sun emblem in a toothed brass setting."""
    for s in SIDES:
        for k in range(3):
            h = 1.15-1.13*k
            end = 15.28-2.43*k
            g.relief([(3.*s,h+.74),(.57*end*s,h+1.),(end*s,h+2.62),
                      ((end-2.08)*s,h+.52),(.53*end*s,h-.07),(3.*s,h-.22)],
                     -.11,.39-k*.13,GILT if k==0 else BRASS,'brass flight feather',METAL)
    g.tube([(0,0,-1.83),(0,0,.41)],4.18,TEAL,PAINT,24,'pediment')
    ring(g,0,0,.49,4.32,.51,.31,GILT,24)
    for i in range(16):
        a = tau*i/16
        x,y = cos(a),sin(a)
        g.brace(4.03*x,4.03*y,4.81*x,4.81*y,.31,.75,.57,BRASS)
    star(g,0,0,.57,3.72,SUN,8)
    g.disk((0,0,.72),Z,.97,.97,.41,RED,PAINT,'ruby',8)


def hall(g, w, spring, rise, back, center):
    """Iron ribs follow the barrel of each hall, with overlapping copper shingles."""
    n = 16 if center else 12
    def arc(t,z,dr=0):
        return ((w+dr)*cos(t),spring+(rise+dr)*sin(t),z)
    outline = [(-w,1),(w,1)]+[arc(i*pi/n,0)[:2] for i in range(n+1)]
    g.relief(outline,back,0,NIGHT,'vault')
    g.block(0,spring*.5,-.16,2*w,spring,.96,BRICK,'transept wall')
    g.block(0,spring-.86,.4,2*w,.98,1.18,STONE,'spring course')
    tile = ('194569','195078','146478','195575','167783','1d456e','22788b')
    for i in range(n):
        # Three-dimensional lap and dark return give each band a cast edge.
        for k in range(8):
            z0,z1 = back-1+(1-back)*k/8,back-1+(1-back)*(k+1)/8
            col = tile[(i*3+k*5+i*k)%len(tile)]
            g.piece([[arc(t,z0,.08),arc(t,z1+.18,.08),arc(t,z1+.18,.84),arc(t,z0,.52)]
                     for t in [i*pi/n,(i+1)*pi/n]],
                    lambda j,m,p: tone(col,(.5,.57,1.16,.93)[m]),PAINT,'lapping tiles')
        if i%2==0:
            t = i*pi/n
            g.tube([arc(t,back-1,.77),arc(t,1,.77)],.31,BRASS,METAL,6,'seam')
    for z,r,dr,c in [(back-.44,.55,.77,BRASS),(-14.,.42,.88,TEAL),
                     (.42,1.03,.07,COPPER),(.81,.51,.62,SUN),(1.03,.36,-1.,GILT)]:
        g.tube([arc(i*pi/n,z,dr) for i in range(n+1)],r,c,METAL,7,'vault rib')
    for k in range(n):
        a,b = (k+.035)*pi/n,(k+.965)*pi/n
        def shard(t,f):
            return ((w-1.67)*cos(t)*f,spring+(rise-1.67)*sin(t)*f)
        for lo,hi,palette in [(.19,.73,('ff7b38',TURQUOISE,'cd4545','ffbf49')),
                               (.75,1.,(GILT,TEAL,'4ec5b7',SUN))]:
            tint = palette[(k if k<n/2 else n-k-1)%4]
            pane = [shard(a,lo),shard(b,lo),shard(b,hi),shard(a,hi)]
            mat = LIGHT if tint in (SUN,GILT,'ff7b38') else PAINT
            g.relief(pane,.06,.36,tint,'stained quartz',mat)
            g.relief(pane,back-.84,back+.04,tint,'rear fanlight',mat)
        if not k%2:
            a,b = shard(k*pi/n,.24),shard(k*pi/n,1.03)
            g.brace(*a,*b,.56,.23,.25,BRASS)
    if center:
        with g.at(0,9.27+spring,1.43):
            dial(g)
        for s in SIDES:
            # Swept metal crest and a turned volute to either side of the dial.
            scroll = [(s*x,y,1.81) for x,y in [(0,42.77),(4.6,42.63),(7.51,41.52),
                      (10.72,39.27),(13.41,38.81),(14.82,39.48),(14.94,40.69),
                      (14.07,41.21),(13.48,40.69)]]
            g.tube(scroll,[.58,.55,.5,.44,.42,.41,.35,.29,.18],GILT,METAL,7,'volute')
            g.tube([(s*9.65,24.,1.86),(s*13.,22.41,1.86),(s*15.73,22.83,1.86),
                    (s*17.93,25.17,1.86)], [.57,.48,.36,.13],BRASS,METAL,7,'volute')
    else:
        with g.at(0,spring+1.93,2.09):
            winged_wheel(g)
    with g.at(0,spring+.91,back-1.27,pi):
        g.tube([(0,0,-.86),(0,0,.19)],4.86,TEAL,PAINT,16,'rear pediment')
        ring(g,0,0,.21,4.88,.55,.26,BRASS,16)
        star(g,0,0,.52,3.89,SUN,8)
    for i in range(-2,3):
        with g.at(i*w*.378,1.11,.82):
            high = spring-4.56
            g.crown(high,w*.18,2.51,0,OXIDE)
            g.crown(high-.25,w*.152,2.29,.22,INK)
            g.crown(high-.48,w*.131,1.91,.46,'ff9a37' if i%2 else 'ffbe4d',LIGHT)
            g.block(0,high*.5+1.,.58,.38,high+2.,.31,IRON,'tracery')
            for h in (high,high*.71,high*.44):
                g.block(0,h,.55,w*.28,.32,.33,IRON,'transom')
            for s in SIDES:
                g.brace(0,high+.98,s*w*.102,high-.96,.71,.19,.21,COPPER)
                g.brace(s*w*.102,high-.96,0,high-3.,.68,.19,.21,COPPER)
            g.block(0,3.67,.68,w*.28,7.43,.31,WINE,'oak doors')
            for s in SIDES:
                g.block(s*w*.067,4.51,.84,w*.105,4.3,.24,'ff9c45','door lights',LIGHT)
                g.block(s*w*.067,1.34,.84,w*.104,1.62,.19,RED,'door panel')


def pinnacle(g,inner):
    h = 29.4 if inner else 23.
    g.block(0,h/2,0,5.6,h,7.32,ROSE,'corner pier')
    for y,w,d,col in [(.97,6.49,8.12,OXIDE),(2.41,6.11,7.85,STONE),
                      (h-6.04,5.94,7.72,BRASS),(h-.74,6.32,8.26,CREAM)]:
        g.block(0,y,0,w,1.29,d,col,'ashlar')
    for s in SIDES:
        g.block(2.42*s,h*.5,3.73,.55,h-1.31,.52,STONE,'corner moulding')
    with g.at(0,0,4.05):
        g.relief([(-1.71,h-7),(1.71,h-7),(1.71,11.81),(0,13.21),(-1.71,11.81)],
                 -.38,.08,RED,'station pennant')
        star(g,0,h-10,.16,1.48,GILT)
        g.block(0,h-3.54,-.2,3.82,4.19,.52,NIGHT,'belfry')
        for i in (-1,0,1):
            g.block(1.07*i,h-3.47,.09,.68,3.35,.27,SUN,'lantern window',LIGHT)
    g.tiers([(0,h+y,0,r,r*1.14) for y,r in [(0,4.42),(.79,4.71),(3.27,3.07),
             (7.51,2.3),(9.05,1.97),(12.43,.76),(14.66,.14)]],
            8,[COPPER,GILT,NIGHT,TEAL,TURQUOISE,BRASS,GILT],PAINT,'fleche',pi/8)
    for y,r in [(3.35,3.32),(8.41,2.42),(12.18,1.17)]:
        g.tiers([(0,h+y+t,0,r,r*1.14) for t in (0,.45)],
                8,GILT,METAL,'spire collar',pi/8)
    for s in SIDES:
        with g.at(s*2.82,h-6.23,0,s*pi/2):
            g.block(0,2.84,.03,4.44,4.41,.36,NIGHT,'belfry reveal')
            for i in (-1,0,1):
                g.block(1.33*i,2.9,.31,.87,3.73,.36,'ffad48','side lights',LIGHT)
        if not inner:
            with g.at(s*2.81,3.,0,s*pi/2):
                g.crown(10.98,2.48,2.51,.21,OXIDE)
                g.crown(10.98,1.94,1.98,.38,TEAL)
                for j in range(6):
                    g.block(0,.78+j*1.29,.49,3.61,.37,.53,NIGHT,'belfry louvre')
                star(g,0,10.31,.59,1.83,GILT,8)
    g.roll(0,h+13.87,0,.23,3.63,BRASS,'finial',METAL)
    g.disk((0,h+16.12,0),Y,.93,.93,1.34,GILT,METAL,'spire bead',8)


def canopy(g):
    # Cantilever trusses at each pier and a shallow lattice arch between them.
    span = 15.
    for i in range(-4,5):
        x = i*span
        g.roll(x,.91,10.51,.51,9.24,IRON,'cast post',METAL)
        for y,r,h in [(1.,.98,1.29),(2.29,.73,.34),(7.56,.69,.43),(9.17,.93,.68)]:
            g.roll(x,y,10.51,r,h,BRASS,'socket',METAL,6)
        g.tube([(x,7.62,10.52),(x,8.66,9.49),(x,9.51,7.92),(x,10.56,1.89)],
               .32,IRON,METAL,6,'cantilever')
        if i==4:
            continue
        with g.at(x+span/2,0,10.55):
            g.block(0,9.96,0,span,.53,.56,IRON,'lintel',METAL)
            g.block(0,10.32,.04,span,.23,.65,GILT,'lintel edge',METAL)
            arch = [(-7.52*cos(j*pi/10),6.01+3.62*sin(j*pi/10),0) for j in range(11)]
            g.tube(arch,.31,IRON,METAL,6,'platform arch')
            for j in (0,1,2,7,8,9):
                u,v,_ = arch[j]
                w,h,_ = arch[j+1]
                g.brace(u,v,w,9.86,.05,.18,.26,COPPER)
                g.brace(w,h,u,9.86,.05,.18,.26,IRON)
            for j in range(4):
                xx = (j-1.5)*3.75
                g.piece([[(u,9.93,.94),(u,10.43,.94),(u,12.31,-13.21),(u,11.55,-13.21)]
                         for u in (xx-1.87,xx+1.87)],TEAL if j%2 else NIGHT,PAINT,'canopy panel')
                g.tube([(xx-1.85,10.52,1.),(xx-1.85,12.39,-13.25)],
                       .18,BRASS,METAL,5,'glazing rail')
            g.block(0,9.91,1.,span,.59,.54,BRASS,'gutter',METAL)
            g.block(0,8.99,.33,.18,1.59,.19,IRON,'lamp hanger')
            g.tiers([(0,y,.35,r,r) for y,r in [(6.12,.23),(6.76,.76),(7.97,.83),(8.11,.52)]],
                    6,[COPPER,GILT,CREAM,SUN],LIGHT,'hanging lantern')
            g.tiers([(0,y,.35,r,r) for y,r in [(7.93,.98),(8.27,.63),(8.61,.14)]],
                    6,[GILT,BRASS,IRON],METAL,'lamp hood')
            g.roll(0,6.06,.35,.43,.4,BRASS,'lamp foot',METAL,6)
            for s in SIDES:
                g.tube([(s*.53,8.13,.56),(s*.35,7.59,.97),(s*.36,6.93,.95),
                        (s*.21,6.4,.56)],.068,BRASS,METAL,4,'lantern cage')


def station():
    g = Mason('Sundial Station')
    g.block(0,.55,-10.1,132.3,1.1,45.5,OXIDE,'platform')
    g.block(0,1.02,-10.1,132.67,.34,45.99,STONE,'platform lip')
    for i in range(-14,15):
        g.block(i*4.48,1.22,12.27,4.39,.14,.79,CREAM,'edge paving')
    with g.at(0,0,.42):
        hall(g,22.23,21.61,25.11,-32.08,True)
    for s in SIDES:
        with g.at(s*41.97,0,-2.4):
            hall(g,19.98,18.61,15.1,-29.73,False)
        with g.at(s*62.,0,-1.45):
            pinnacle(g,False)
        with g.at(s*22.34,0,.47):
            pinnacle(g,True)
        # End walls are visible before the train arrives. Keep windows and
        # pilasters wrapped around the side instead of ending at the facade.
        with g.at(s*61.82,0,-18.19,s*pi/2):
            g.block(0,9.36,0,28.13,18.72,.96,ROSE,'return wall')
            g.block(0,17.89,.47,28.65,.81,1.91,STONE,'coping')
            for k in range(-2,3):
                with g.at(k*5.39,2.16,1.21):
                    g.crown(11.19,2.27,2.8,0,OXIDE)
                    g.crown(11.14,1.84,2.21,.35,'ffb741',LIGHT)
                    g.block(0,6.87,.43,.36,13.76,.34,IRON,'mullion')
                    for y in (4.61,8.22,11.28):
                        g.block(0,y,.48,3.92,.27,.36,IRON,'transom')
        g.block(s*30.99,10.31,-32.16,61.98,18.32,.7,BRICK,'rear wall')
        for j in range(8):
            x = s*(3.87+j*7.74)
            g.block(x,9.82,-32.68,5.39,14.15,.56,OXIDE,'window recess')
            g.block(x,10.28,-33.01,4.04,11.87,.19,'ffab4b','rear glazing',LIGHT)
            g.block(x,10.28,-33.23,.34,12.21,.29,IRON,'rear mullion')
            for h in (7.51,13.14):
                g.block(x,h,-33.24,4.21,.36,.29,IRON,'rear transom')
    canopy(g)
    with g.at(0,46.23,-.22):
        g.tiers([(0,y,0,r,r) for y,r in [(0,2.22),(1.45,1.76),(2.02,.78),(9.,.21)]],
                8,[COPPER,GILT,BRASS,GILT],METAL,'weather vane')
        ring(g,0,5.36,0,2.46,.46,.34,BRASS,16)
        star(g,0,5.36,.37,3.48,SUN,8)
        g.disk((0,5.36,.46),Z,.84,.84,.31,RED,PAINT,'ruby')
    return g


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    OUT.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    mats = [material('Lacquer and slate',.58),material('Burnished metal',.33,.34),
            material('Amber glass',.29,0,(.41,.11,.022))]
    stats = {}
    for name,make,budget in [('express',locomotive,15000),('coach',coach,6000),('station',station,35000)]:
        g = make()
        obj = g.finish(mats,release_geometry=True)
        bpy.context.view_layer.update()
        path = OUT / (name+'.glb')
        painted_glb(obj,path)
        vertices = [(x,z,-y) for x,y,z in obj.bound_box]
        stats[name] = {'bytes':path.stat().st_size,'triangles':len(obj.data.loop_triangles),
                       'min':list(map(min,zip(*vertices))),'max':list(map(max,zip(*vertices))),
                       'draws':len(mats),'budget':budget,'parts':dict(g.parts)}
        print(name,stats[name]['triangles'],stats[name]['min'],stats[name]['max'],flush=True)
        obj.hide_set(name!='station')
    (QA/'glb-audit.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'meridian.blend')) == {'FINISHED'}
    assert all(v['triangles']<=v['budget'] for v in stats.values())


if __name__ == '__main__':
    main()
