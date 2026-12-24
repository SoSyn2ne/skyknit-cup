"""Ice-carved moraine, east choir village and return fjell. Units in metres."""
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

bounds = (-705,-1350,870,585)
step = 4.5
x,z = coordinates(bounds,step)
sin,cos = np.sin,np.cos


def trace(axis, points):
    return np.interp(axis,*zip(*points))


def cap(cx, cz, rx, rz, top, lean=0.):
    d = ((x-cx-lean*(z-cz))/rx)**2 + ((z-cz)/rz)**2
    return (top+12.)*(1.-smooth(.08,1.,d))-12.


def pad(field, cx, cz, r, top):
    f = smooth(r+19.,r,np.hypot(x-cx,z-cz))
    return field*(1.-f)+f*top


# Three distinct incised banks. Leave clear ice for the returning racer,
# especially at the blind left turn by the western chapel.
fuzz = 2.6*sin(.032*x-.058*z)+3.1*cos(.081*z+.014*x)+12*cos(.034*z-.013*x)
east = x - trace(z,[(-1300,305),(-1110,240),(-970,290),(-884,392),(-719,431),
                     (-542,502),(-468,455),(-410,263),(-395,162),(-326,124),
                     (-239,139),(-181,115),(-94,93),(-19,119),(104,71),(312,93)]) + fuzz
north = -z-trace(x,[(-705,490),(-390,662),(-317,796),(-170,913),(-58,1000),
                      (55,954),(141,942),(248,880),(440,790),(900,605)]) + fuzz
west = trace(z,[(-1350,-249),(-866,-294),(-572,-276),(-480,-220),(-396,-105),
                (-357,-87),(-290,-105),(-249,-138),(-203,-125),(-135,-88),(-93,-100),
                (-40,-331),(33,-319),(116,-260),(194,-235),(350,-221)]) - x + fuzz
south = z - trace(x,[(-705,-80),(-440,84),(-321,165),(-163,239),(-102,263),
                      (1,235),(91,94),(201,-18),(880,-220)]) + fuzz

# Carve the three-step eastern terraces and western cliff top.
b = -9+19*smooth(-23.,38.,east)+26*smooth(25.,68.,east)+42*smooth(97.,177.,east)
b += 32*smooth(82.,191.,east)*cos(.006*z+1.8)
b = np.maximum(b,cap(487,-253,207,205,107,.23)+32*smooth(133,315,east))
b = np.maximum(b,cap(536,-732,127,197,123,-.37))
b = np.maximum(b,cap(283,-941,201,122,72,.21))
b = np.maximum(b,-15+52*smooth(-32.,68.,north)+112*smooth(44.,228.,north))
b = np.maximum(b,-16+48*smooth(-20.,51.,west)+72*smooth(62.,165.,west))
b = np.maximum(b,-13+33*smooth(-28.,47.,south)+81*smooth(41.,165.,south))
b = np.maximum(b,cap(-180,-7,83,106,29,.14))
b = np.maximum(b,cap(-174,52,40,58,34,.06))
b = np.maximum(b,cap(-373,-196,157,187,125,-.3))
b = np.maximum(b,cap(-399,22,103,175,160,.16))
b = np.maximum(b,cap(-63,55,40,60,11,.32))
b = np.maximum(b,cap(-343,-539,146,191,183,-.2))
b = np.maximum(b,cap(-147,-156,80,185,17,.15))
b = np.maximum(b,cap(120,-114,72,130,15,.15))
b = np.maximum(b,cap(174,-683,50,65,19,-.24))
b = np.maximum(b,cap(159,-476,69,45,17,.26))
# Wind planed snow with ridges crossing the prevailing slope.
rng = np.random.default_rng(1103)
def band(width,height):
    u,v = (x-x.min())/width,(z-z.min())/height
    a,c = np.floor(u).astype(int),np.floor(v).astype(int)
    field = rng.uniform(-1,1,(c.max()+2,a.max()+2))
    uu,vv = smooth(0,1,u-a),smooth(0,1,v-c)
    return ((1.-uu)*field[c,a]+uu*field[c,a+1])*(1.-vv) + ((1.-uu)*field[c+1,a]+uu*field[c+1,a+1])*vv
cliff = .97*band(83,109)+.32*band(31,48)+.095*band(9,24)
b += (smooth(9.,120.,b)*16.+1.8)*cliff + .85*band(12,8)
# Open the cavern and the approach on the left, and leave a broad
# reaches of ice by the clock. Only the dedicated glacier spans this.
cut = (np.hypot((x+160)*1.25,(z+663)*.60))
b = np.minimum(b,-6.+smooth(126.,201.,cut)*230.)
b = np.minimum(b,-4.+smooth(64.,130.,np.hypot(x-308,z+569))*238.)

# Terraces are tied to the actual footings, not a scatter of floating houses.
for key in [(-125,-107,49,11),(132,-95,52,13),(-110,-223,32,17),(-175,-327,21,26),
            (141,-270,19,9),(214,-341,31,40),(154,-470,18,14),(-176,-982,28,31),
            (-11,-1028,38,27),(329,-945,41,63),(461,-743,30,58),(504,-251,57,121),
            (546,-176,40,128),(324,-271,41,82),(342,-213,29,77),(340,-63,27,65),
            (-287,-178,33,49),(-148,6,16,22),(-258,218,42,27),(130,63,36,20),
            (407,-283,41,100),(252,-320,29,56),(244,-228,36,53),(383,-365,40,89)]:
    b = pad(b,*key)

# Schist shadows are exposed at the cuts. Sunlight warms only the upper snow.
dz,dx = np.gradient(b,step)
slope = np.hypot(dx,dz)
light = np.clip(.5-.16*dx+.18*dz+.11*cos(.037*x-.014*z),.03,1.)
rock = tint([.035,.094,.203],[.28,.39,.57],light*.82)
snow = tint([.24,.38,.61],[.83,.81,.93],light)
t = smooth(1.84,.66,slope+.18*cliff+band(8,9)*.15)
color = tint(rock,snow,t)
color *= (.923+.034*sin(.046*x-.095*z+.71*cliff)+.043*cos(.65*b)+.037*band(7,12))[...,None]
relief("frost","basin",bounds,step,b,color,floor=-1.5)
