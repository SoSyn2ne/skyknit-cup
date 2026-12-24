"""The broken conduits of the Swallow Queen. Metres in the Godot X/Z plane."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

BOUNDS = (-1072,-1548,624,716)
STEP = 4.
x,z = coordinates(BOUNDS,STEP)
rng=np.random.default_rng(90237)

def noise(sx,sz):
    a,b=(x-x.min())/sx,(z-z.min())/sz
    i,j=np.int32(a),np.int32(b)
    n=rng.uniform(-1,1,(j.max()+2,i.max()+2))
    s,t=smooth(.11,.91,a-i),smooth(.16,.84,b-j)
    return ((1-s)*n[j,i]+s*n[j,i+1])*(1-t)+((1-s)*n[j+1,i]+s*n[j+1,i+1])*t

big=noise(84,52)
fault=noise(29,19)
cap=noise(13,15)
sand=noise(6,8)
fractures=.68*fault+.28*cap+.13*sand
u=x+7.4*big+3.4*fractures+.9*sand
v=z+6.5*noise(93,113)+4.1*noise(14,28)+.65*cap
h=np.full_like(x,-12.)

def mesa(a,b,w,d,top,angle=0.,lip=.46):
    r=np.deg2rad(angle)
    dx=np.abs((u-a)*np.cos(r)-(v-b)*np.sin(r))/w
    dz=np.abs((v-b)*np.cos(r)+(u-a)*np.sin(r))/d
    dist=(dx**3.8+dz**3.8)**(1/3.8)
    cut=.065*fractures
    skirt=smooth(1.03,.9,dist)
    wall=smooth(.92,.79,dist-cut)
    bench=smooth(.74,.62,dist+cut*.66)
    cliff=smooth(lip+.084,lip-.046,dist-cut*.42)
    y=-12.+(top+12.)*(.12*skirt+.36*wall+.14*bench+.38*cliff)
    y+=skirt*(3.8*big+1.6*cap+.78*sand+top*.017*fractures)
    np.maximum(h,y,out=h)

# Cliff city and great dive
mesa(231,132,154,227,349,12,.68)
mesa(214,-168,161,215,267,-8,.58)
mesa(238,-442,173,250,362,9,.67)
mesa(113,-548,101,124,229,1,.65)
mesa(196,-756,177,207,276,-4,.68)
mesa(257,-954,144,150,370,24)
mesa(-185,-405,112,145,122,3,.69)
mesa(-148,-277,107,62,85,0,.69)
mesa(-157,-538,77,112,173,-7,.47)
mesa(-207,-309,73,125,201,-13)
mesa(-203,-272,80,134,225,16,.62)
mesa(-123,-127,90,119,160,11)
mesa(-157,-211,121,69,107,6,.65)
# Gorge below the veil. West fork breaks off into a much lower dip.
mesa(99,-932,55,86,126,0,.68)
mesa(171,-1114,156,157,195,-5,.55)
mesa(103,-1281,178,121,272,-22,.63)
mesa(-126,-1323,185,118,363,8)
mesa(-335,-1312,82,108,258,9,.6)
mesa(-545,-1283,221,175,430,-14)
mesa(-201,-936,94,129,121,-10,.56)
mesa(-174,-727,79,131,163,4,.61)
mesa(-525,-956,91,160,232,-5,.66)
mesa(-627,-805,184,119,344,-22,.54)
mesa(-463,-791,63,109,167,7,.46)
mesa(-357,-527,43,91,117,15)
mesa(-543,-658,98,57,211,2,.68)
# The lifted gate of the amphorae and the western, narrow climb
mesa(-860,-501,211,225,392,11,.5)
mesa(-742,-328,78,116,266,3,.66)
mesa(-750,-135,129,148,217,16,.55)
mesa(-436,-323,77,123,164,0,.63)
mesa(-457,-285,116,73,117,10,.55)
mesa(-505,-47,119,58,123,-4,.65)
mesa(-578,49,128,202,293,-5,.58)
mesa(-688,290,139,199,319,15)
mesa(-430,176,73,139,260,-7,.61)
mesa(-435,344,101,83,232,-7,.68)
mesa(-294,503,183,120,347,-4,.64)
mesa(-66,477,132,109,195,0,.55)
mesa(-167,212,51,78,127,2)
mesa(133,407,127,112,289,-3,.63)
# Satellite stacks provide parallax near the turns.
for a,b,r,t in [(-92,-176,27,51),(-210,-604,23,141),(-101,-851,23,59),(59,-1053,29,45),
               (-78,-1218,26,129),(-274,-1004,22,57),(-305,-922,24,69),(-461,-1015,21,98),
               (-388,-777,22,32),(-266,-539,26,145),(-516,-426,29,187),(-668,-456,32,191),
               (-535,-337,26,102),(-621,-112,24,74),(-396,-94,19,71),(-242,-184,32,89),
               (-205,7,34,118),(-381,41,25,112),(-371,329,23,171),(-61,334,26,123)]:
    mesa(a,b,r,r*1.23,t,(a-b)%61,.49)

# Cut the river cross-section with explicit widths at bends and approach mouths.
river=np.full_like(x,1.0e4)
def carve(path):
    for (a,b,width),(c,d,end) in zip(path,path[1:]):
        t=np.clip(((u-a)*(c-a)+(v-b)*(d-b))/((c-a)**2+(d-b)**2),0.,1.)
        dist=np.hypot(u-a-(c-a)*t,v-b-(d-b)*t)-width-(end-width)*t
        np.minimum(river,dist,out=river)
carve([(0,314,53),(0,138,58),(0,-108,74),(0,-308,62),(0,-424,53),
       (-50,-561,48),(-65,-646,48),(-49,-754,57),(0,-943,53),(-50,-1069,59),
       (-196,-1130,72),(-340,-1041,58),(-378,-884,58),(-295,-743,44),
       (-273,-624,50),(-397,-530,70),(-518,-550,63),(-581,-489,48),(-607,-346,44),
       (-562,-228,46),(-428,-158,45),(-312,-71,56),(-280,93,45),(-301,217,44),
       (-205,298,53),(-60,268,47),(0,169,44)])
carve([(-3,-476,33),(4,-647,31),(-3,-825,34)])
carve([(-605,-384,27),(-663,-246,26),(-696,-148,14)])
edge=river+cap*3.4+1.45*sand
h=np.minimum(h,-5.+13.*smooth(-8.,4.,edge)+392.*smooth(1.,24.,edge))
# Foundation under the statue. Surrounding spur lies behind the plinth.
def dais(a,b,w,d,top):
    t=smooth(1.22,.93,((np.abs(x-a)/w)**3+(np.abs(z-b)/d)**3)**(1/3))
    np.add(h,t*(top-h),out=h)
dais(-187,-401,77,72,121.)
# Grotto shell is hollow, fully carved by the separate mouth asset.
h += (-5.-h)*smooth(43.,29.,x)*smooth(128.,101.,np.abs(z+649.))*smooth(-46.,-31.,x)
h=np.maximum(h,-8.+216.*smooth(47.,77.,x)*smooth(154.,88.,np.abs(z+649.)))

# The game extrudes transparent ribbons over these individual rock lips.
lips=[
    (110,-113,87,-252,223,-53,2),
    (101,-295,81,-477,245,-49,-7),
    (-126,-356,-115,-473,120,56,13),
    (-215,-301,-122,-282,89,-5,52),
    (-131,-724,-105,-793,141,35,-20),
    (150,-872,107,-1023,158,-42,14),
    (58,-1233,-67,-1211,148,13,58),
    (-437,-1063,-468,-909,163,55,9),
    (-237,-963,-227,-853,114,-45,6),
    (-467,-731,-563,-707,192,10,58),
    (-692,-492,-716,-331,174,39,11),
    (-502,-330,-475,-252,108,-49,13),
    (-314,-247,-222,-250,91,0,44),
    (-428,121,-415,219,184,61,5),
    (-295,441,-102,409,200,15,-51),
    (137,284,166,114,253,-51,-3),
]
for ax,az,bx,bz,y,dx,dz in lips:
    bx-=ax
    bz-=az
    t=((x-ax)*dz-(z-az)*dx)/(bx*dz-bz*dx)
    p=(bx*(z-az)-bz*(x-ax))/(bx*dz-bz*dx)
    dist=np.abs(t-.5)
    plateau=smooth(.69,.53,dist)*smooth(-.95,-.41,p)*smooth(.38,.05,p)
    h+=plateau*(y-.7-h)
    downstream=smooth(.64,.505,dist)*smooth(-.1,.01,p)*smooth(1.67,1.21,p)
    under=y-2.-(y+8.)*smooth(.04,.81,p)
    h+=downstream*(np.minimum(under,h)-h)
# Hand-leveled villa plots on upper mesas.
for a,b,w,d,y in [(184,-201,39,43,247),(170,-367,43,47,262),(152,-571,49,37,224),
                    (170,-774,38,43,232),(-249,-308,42,43,210),(-154,-704,39,44,163),
                    (-207,-915,46,37,119),(33,-1312,41,47,256),(-543,-940,36,43,232),
                    (-671,-800,48,43,333),(-759,-347,41,32,265),(-741,-125,48,39,204),
                    (-478,-28,45,35,125),(-430,203,37,40,217),(-239,506,52,45,344),
                    (107,403,45,35,277)]:
    dais(a,b,w,d,y)
dz,dx=np.gradient(h,STEP)
tilt=np.hypot(dx,dz)
band=np.clip(.57+big*.1+fault*.15+sand*.078+.085*np.sin(h*.45+u*.009),0.,1.)
stone=tint([.186,.033,.031],[.71,.387,.217],band)
grass=tint([.009,.043,.034],[.32,.413,.082],np.clip(.56+.24*cap+fault*.28,0.,1.))
color=stone+(grass-stone)*np.expand_dims(smooth(1.19,.22,tilt)*smooth(-.4,.43,big+fault+cap),-1)
relief('falls','canyon',BOUNDS,STEP,h,color,floor=-2.1)
# In the distance, the mesa tops crowd together in shades of apricot.
bounds=(-1944,-2304,1476,1476)
step=18.
x,z=coordinates(bounds,step)
big=noise(126.,159.)
fault=noise(48.,72.)
cap=noise(21.,32.)
sand=noise(14.,13.)
fractures=.8*fault+.2*cap
u=x+21.*big+12.*cap
v=z+17.*fault+8.*sand
h=np.full_like(x,-14.)
for i in range(34):
    a=i*2*np.pi/34.
    r=1390.+105.*np.sin(3*a+.7)+93.*np.sin(5*a)
    mesa(-215+r*np.cos(a),-469+r*np.sin(a),rng.uniform(163.,393.),rng.uniform(170.,343.),rng.uniform(345.,798.),i*11.,rng.uniform(.42,.72))
for a,b,r,top in [(479,-1250,225,601),(434,-635,167,523),(407,-143,169,558),(-871,-1051,177,498),
                  (-820,372,193,435),(-934,-225,178,461),(-734,-1475,177,573),(149,-1441,139,443)]:
    mesa(a,b,r,r*1.28,top,23)
color=tint([.201,.083,.101],[.63,.325,.24],np.clip(.52+.14*big+.16*cap+.17*sand,0,1))
relief('falls','rim',bounds,step,h,color,floor=-2.2)
