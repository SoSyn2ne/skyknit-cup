"""Hanging Gardens. The spring connects the hollow sequoia to the elven terraces."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

BOUNDS = (-1068, -1662, 930, 720)
STEP = 6.
x, z = coordinates(BOUNDS, STEP)
rng = np.random.default_rng(767331)
def hill(a, b, scale):
    return np.exp(-((x-a)**2+(z-b)**2)/scale**2)

def ripples(span):
    a, b = (x-x.min())/span, (z-z.min())/span
    i, j = np.int32(a), np.int32(b)
    w = rng.uniform(-1.,1.,(j.max()+2,i.max()+2))
    f, g = smooth(0.,1.,a-i), smooth(0.,1.,b-j)
    return (w[j,i]*(1-f)+w[j,i+1]*f)*(1-g)+(w[j+1,i]*(1-f)+w[j+1,i+1]*f)*g

drift,soil,moss,grit = (ripples(n) for n in (142.,50.,25.,10.))
u = x+drift*7.6+soil*5.2+moss*2.8
v = z+soil*5.6+grit*.9
# The old garden steps and the rows of singing cliffs are different shapes
# along the ascent, along the northern trail and below the west village.
elevation = 25. + drift*11. + soil*5.
for a,b,r,y in [(-288,-608,86,115),(-519,-672,123,139),
                (-653,-369,98,101),(-239,-251,75,56),(-144,-163,59,22),
                (-148,83,62,21),(-91,-463,71,17),(174,-382,97,58),
                (-421,207,72,52),(456,-530,107,117),(330,-951,213,99),
                (79,-1168,185,123),(-97,-1085,124,82),(-198,-920,106,72),
                (-330,-1163,154,84),(-694,-801,155,120),(145,-971,85,48)]:
    d = np.hypot(u-a, v-b)/r
    elevation += y*(.25*smooth(1.17,.86,d)+.49*smooth(.91,.54,d)+.26*smooth(.46,.08,d))
for a,b,sx,sz,y in [(-848,-973,105,383,236),(-586,-1422,244,201,314),
                     (-51,-1526,282,93,358),(511,-1419,173,227,431),
                     (703,-799,152,388,349),(665,-41,150,418,417),
                     (269,487,189,157,331),(-319,604,407,173,270),
                     (-751,231,136,227,269),(-945,-84,73,256,377)]:
    ridge = np.hypot((u-a+drift*38)/sx,(v-b+soil*17)/sz)
    erosion = .084*moss+.068*grit
    face = (.3*smooth(1.43,.88,ridge)+.43*smooth(.95,.63,ridge-erosion)+
            .15*smooth(.72,.46,ridge-erosion)+.12*smooth(.64,.09,ridge))
    elevation = np.maximum(elevation,11.+face*(y+drift*43+moss*17+soil*24))

# Draw river banks individually. Two deep pools below the bell tower receive
# the water from the heartwood, on a different fork from the slalom.
d = np.full_like(x, 1000.)
def brook(points):
    for (x1,z1,w1),(x2,z2,w2) in zip(points,points[1:]):
        dx,dz=x2-x1,z2-z1
        t=np.clip(((u-x1)*dx+(v-z1)*dz)/(dx*dx+dz*dz),0.,1.)
        np.minimum(d,np.hypot(u-x1-dx*t, v-z1-dz*t)-w1-t*(w2-w1),out=d)

brook([(0,127,20),(-3,46,24),(0,-60,25),(1,-121,17),(4,-194,20),
       (-3,-248,21),(7,-331,16),(0,-392,22),(-7,-449,15),(1,-492,22),
       (5,-545,31),(-7,-606,57),(-8,-750,87)])
brook([(-8,-595,18),(89,-654,15),(192,-682,9),(224,-775,4)])
brook([(-420,-485,52),(-427,-335,26),(-376,-246,57),(-315,-177,46),
       (-270,-105,29),(-298,-20,25),(-274,63,21),(-268,129,25),
       (-207,193,21),(-151,216,18),(-85,216,13),(-18,171,17),(0,104,21)])
brook([(-340,-165,14),(-212,-209,11),(-108,-230,9),(0,-325,8)])
brook([(-272,46,14),(-334,82,10),(-384,64,6)])
edge = d+1.6*moss+grit*.72
height = -5.+8.*smooth(-11.,9.,edge)+5.3*smooth(5.,38.,edge)
height += (elevation-8.3)*smooth(22.,108.,edge)
height += (moss*1.75+soil*.86+grit*.48)*smooth(-9.,32.,d)
# Root beds and the water terrace are level where carved stone meets the wood.
for a,b,w,y in [(-8,-755,94,-2.),(-111,-120,27,2),(110,-120,27,2),
                (-420,-485,123,2.),(-77,-217,26,2.),(81,-340,24,2.),(-82,-452,24,2.)]:
    weight = smooth(w+14.,w-3.,np.hypot(x-a,z-b))
    if b == -485: weight *= smooth(37.,78.,np.abs(x-a))
    height += (y-height)*weight

dz,dx = np.gradient(height, STEP)
slopes = np.hypot(dx,dz)
l = np.clip(.48+.15*drift+.14*soil+.16*moss+.18*grit-.02*dx,0.,1.)
grass = tint([.012,.063,.025],[.349,.657,.037],l**1.45)
rock = tint([.021,.045,.056],[.286,.188,.105],l)
loam = tint([.04,.141,.09],[.32,.424,.17],l)
color = rock+(grass-rock)*smooth(1.31,.30,slopes+.24*moss)[..., None]
color += (loam-color)*smooth(4.,-1.,height)[...,None]
relief('forest','valley',BOUNDS,STEP,height,color,floor=-1.8)
