"""Hand-drawn sinuous skerries around the Dragon Piers and the Raven Passage."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

BOUNDS = (-860,-1420,820,520)
STEP = 4.
x,z = coordinates(BOUNDS,STEP)
sin, cos = np.sin, np.cos
rng = np.random.default_rng(84219)
def block(a,b):
    u,v=(x-x.min())/a,(z-z.min())/b
    i,j=np.floor(u).astype(int),np.floor(v).astype(int)
    w=rng.uniform(-1.,1.,(j.max()+2,i.max()+2))
    f,g=smooth(.14,.86,u-i),smooth(.14,.86,v-j)
    return ((1-f)*w[j,i]+f*w[j,i+1])*(1-g)+((1-f)*w[j+1,i]+f*w[j+1,i+1])*g

macro = block(57,82)
seams = block(19,12)
columns = block(8,13)
u = x+5.25*macro+3.6*seams+1.7*columns
v = z+4.*block(32,28)+2.4*columns
strata = .68*seams+.32*columns
rock = np.full_like(x,-9.,dtype=float)

def ridge(points, shoulder=.57, summit=.18):
    # Each spine has explicit radii, peak heights and ledge cut-offs.
    for (x1,z1,w1,y1),(x2,z2,w2,y2) in zip(points,points[1:]):
        dx,dz=x2-x1,z2-z1
        t=np.clip(((u-x1)*dx+(v-z1)*dz)/(dx*dx+dz*dz),0.,1.)
        width=w1+t*(w2-w1)
        r=np.hypot(u-x1-dx*t,v-z1-dz*t)/width
        high=y1+t*(y2-y1)
        toe=smooth(1.07,.897,r)
        apron=smooth(.88,.68,r)
        crag=smooth(shoulder+.075,shoulder-.105,r-.042*seams)
        peak=smooth(summit+.185,summit-.055,r)
        h=-9.+(high+9.)*(.16*toe+.38*apron+.33*crag+.13*peak)
        h+=(4.1*macro+3.2*strata)*toe+.047*high*crag*columns
        np.maximum(rock,h,out=rock)

# Sunlit spillways. A stepped, sheer wall along the left bank. A saddle on
# its back lets the later return arc cross above the first waterfall.
ridge([(-271,-99,64,60),(-219,-197,88,118),(-168,-299,92,113),(-201,-407,77,87),(-266,-425,82,129)])
ridge([(-449,-202,77,78),(-380,-316,124,170),(-321,-432,113,158),(-302,-467,54,93)],.60)
ridge([(-105,-255,41,28),(-119,-361,36,42)])
ridge([(293,28,73,62),(340,-178,112,220),(274,-290,88,173),(177,-358,78,105)])
ridge([(155,-243,48,43),(205,-291,65,70)])
ridge([(102,-379,37,46),(189,-409,42,43)])
# The eastern fjord, narrow cleft around the carved whale and the high court.
ridge([(271,-713,58,9),(212,-702,63,73),(124,-692,74,69),(88,-735,43,90)])
ridge([(405,-463,55,134),(516,-594,87,209),(539,-777,92,288),(427,-887,39,197)])
ridge([(600,-54,169,210),(676,-317,149,301),(622,-653,111,341),(653,-881,139,258)],.62)
ridge([(361,-1187,159,287),(240,-1099,121,176),(157,-1102,94,132)],.59)
ridge([(56,-1193,60,107),(114,-1323,92,247)])
ridge([(-155,-1281,117,234),(-319,-1193,86,258),(-419,-1108,80,163)])
# The narrow cleft of the Raven Passage crests along this spine.
ridge([(-120,-741,43,64),(-183,-774,103,138),(-264,-802,118,201),(-331,-835,72,164)],.61,.30)
ridge([(-75,-1150,41,129),(-78,-1193,48,94)])
ridge([(-65,-867,37,71),(-104,-895,43,69)])
# The western descent reveals a long fall, then the fishing pier and a
# crescent of light over the final stretch.
ridge([(-618,-999,118,232),(-682,-858,136,236),(-599,-642,93,155),(-546,-505,82,124)])
ridge([(-681,-427,135,244),(-587,-260,100,163),(-639,-40,106,231),(-635,135,113,210),(-511,307,88,96)])
ridge([(-151,-46,49,27),(-199,53,64,59),(-263,64,40,36)])
ridge([(-350,404,119,119),(-138,379,89,97),(-12,415,94,167),(128,301,133,152)])
ridge([(173,101,72,109),(237,24,62,61)])
# Cut the horizontal weirs into the rock where the water animation begins.
for x0,z0,x1,z1,y,r in [(-171,-238,-137,-283,107,13),(-135,-228,-112,-260,45,16),
                          (-370,-739,-330,-705,198,15),(470,-625,455,-675,154,13),
                          (-318,-464,-351,-436,107,12)]:
    dx,dz=x1-x0,z1-z0
    t=np.clip(((x-x0)*dx+(z-z0)*dz)/(dx*dx+dz*dz),0.,1.)
    distance=np.hypot(x-x0-dx*t,z-z0-dz*t)
    rock = np.maximum(rock, -6+(y+6)*smooth(r+8,r-2,distance))
    rock = np.minimum(rock,y+250*smooth(r,r+13,distance))

# Each water ribbon leaves the top shelf and falls clear of the next one.
# Carve the bed beneath the stream rather than letting the cliff cover it.
for ax,az,bx,bz,y,dx,dz,drop in [
        (-171,-238,-137,-283,107,32,24,62),(-135,-228,-112,-260,45,33,23,45),
        (-370,-739,-330,-705,198,-47,54,198),(470,-625,455,-675,154,-47,13,154),
        (-318,-464,-351,-436,107,-26,-42,107)]:
    bx -= ax
    bz -= az
    t=((x-ax)*dz-(z-az)*dx)/(bx*dz-bz*dx)
    d=(bx*(z-az)-bz*(x-ax))/(bx*dz-bz*dx)
    bed=y-1.6-(drop+4.)*smooth(.055,.72,d)
    lateral=smooth(.91,.58,abs(t-.5))*smooth(-.64,-.16,d)*smooth(1.29,1.04,d)
    rock=np.minimum(rock,rock*(1.-lateral)+bed*lateral)
# Shore terraces of the timber settlements.
for cx,cz,r in [(-179,-154,13),(196,-282,17),(293,-193,18),(-212,-811,22),(-358,-838,17),
                 (-563,-648,25),(-303,-419,25),(-199,35,15),(-166,17,15),(141,99,17),
                 (118,285,18),(-291,368,21)]:
    level = rock[round((cz-BOUNDS[1])/STEP),round((cx-BOUNDS[0])/STEP)]
    w = smooth(r+11,r,np.hypot(x-cx,z-cz))
    rock += w*(level-rock)
dz,dx=np.gradient(rock,STEP)
tilt=np.hypot(dx,dz)
gold=np.clip(.48+.26*macro+.14*strata+np.minimum(.45,.06*dz),0.,1.)
schist=tint([.024,.025,.057],[.17,.147,.187],gold)
moss=tint([.018,.049,.033],[.205,.27,.068],np.clip(.56+macro*.35+strata*.28,0,1))
grass=smooth(1.23,.37,tilt+strata*.18)*smooth(1.,6.,rock)
color=tint(schist,moss,grass)
relief("fjord","coast",BOUNDS,STEP,rock,color,floor=-2.4)
