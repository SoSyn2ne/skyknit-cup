"""Crescent slipfaces and the sunken masonry of the Moon Library (course 07)."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

# The line follows the three distinct wind regimes rather than a ribbon road.
CENTRAL = (-832, -1504, 1056, 672)
STEP = 4.
LINE = [[0,108,0],[0,76,-98],[0,66,-182],[0,105,-282],[22,94,-391],[22,94,-455],[0,110,-574],[-60,89,-668],[-210,52,-732],[-278,78,-858],[-241,131,-980],[-136,155,-1042],[8,115,-1005],[138,89,-943],[242,69,-990],[358,131,-1019],[464,153,-902],[434,108,-771],[349,69,-693],[326,39,-606],[326,32,-488],[326,34,-376],[326,45,-269],[326,82,-146],[387,152,-46],[441,179,73],[372,153,200],[226,128,258],[100,83,243],[12,86,172],[0,107,90]]


def slipfaces(x, z):
    # Across the dune lies a long stoss slope then a sharp, steeper lee face.
    s = x+.42*z+17.*np.cos(.018*z+.007*x)+9.*np.cos(.037*x-.016*z)
    t = z-.41*x+23.*np.sin(.021*x+.012*z)
    w = .46*np.cos(s*.025)*np.sin(.019*t)+.4*np.cos(t*.068-.017*s)
    f = ((.0038*s+.0071*t+.25*np.sin(.014*s)+.11*w) % 1.)
    edge = np.where(f<.69, f/.69, (1.-f)/.31)
    second = .5+.5*np.cos(.029*t+.065*s+.27*np.sin(t*.042))
    amber = np.sin(.0085*s+.0134*t-.4)*np.cos(.0117*s+.0046*t)
    return 12.+12.*amber+21.*edge**1.37 + 6.3*second + 2.1*w, edge, amber


def hollow(x,z,x0,z0,rx,rz):
    return np.sqrt(((x-x0)/rx)**2+((z-z0)/rz)**2)


def garland(x,z):
    r = np.full_like(x,1.e4)
    roof = np.full_like(x,4.e3)
    for (a,b,c),(d,e,f) in zip(LINE,LINE[1:]+LINE[:1]):
        t = np.clip(((x-a)*(d-a)+(z-c)*(f-c))/((d-a)**2+(f-c)**2),0.,1.)
        dist = np.hypot(x-a-(d-a)*t,z-c-(f-c)*t)
        np.minimum(r,dist,out=r)
        np.minimum(roof,b-28.+(e-b)*t+.42*np.maximum(0.,dist-39.),out=roof)
    return r, roof


def dunes():
    x,z = coordinates(CENTRAL,STEP)
    h,wind,band = slipfaces(x,z)
    # Winds bend around high plateau outcrops. Explicit horns catch the sunset.
    for a,b,w,d,r,angle in [(-191,-239,124,86,72,-.4),(-43,-167,96,69,35,.37),
          (125,-592,226,122,93,-1.1),(-109,-649,144,90,44,.88),
          (-310,-403,165,146,70,.19),(-523,-892,239,152,98,-.22),
          (-66,-1201,265,137,102,.68),(228,-799,133,152,73,1.8),
          (535,-768,227,114,94,-1.44),(595,-99,187,148,73,-.73),
          (503,275,327,131,116,.67),(12,364,199,176,81,.36),
          (-201,95,121,211,95,1.42),(-349,235,231,169,53,1.65)]:
        side=((x-a)*np.cos(angle)+(z-b)*np.sin(angle))/w
        back=((z-b)*np.cos(angle)-(x-a)*np.sin(angle))/d
        crest=back-.4*side*side
        width=smooth(1.,.22,np.abs(side))
        berm=smooth(-.98,.0,crest)*smooth(.43,-.01,crest)
        h=np.maximum(h,16.+width*berm*(r+4.*band+3.*wind))
    margin,ceiling=garland(x,z)
    h=np.minimum(ceiling,h)
    # Level the foundations only inside their terraces.
    for a,b,w,d,base in [(-128,-419,58,56,15),(128,-419,58,56,15),
           (-105,-47,89,85,29.),(-262,-805,159,74,8.),
           (242,-990,104,175,12.),(242,64,100,116,31.)]:
        level=smooth(.54,1.3,hollow(x,z,a,b,w,d))
        h=base+(h-base)*level
    # Rock shoulders surround an actual sunken hall. The roof is a separate
    # library with an open oculus. Never cap the interior with a height map.
    dx,dz=np.abs(x-326),np.abs(z+417)
    pit=np.maximum(dx/114.,dz/183.)
    shoulder=smooth(1.72,.85,pit)*(1.-smooth(.51,.98,dz/200.))
    rampart=smooth(66.,137.,dx)*smooth(276.,112.,dx)
    h += (127.+11.*band+8.*wind)*shoulder*rampart
    h=np.minimum(h,ceiling)
    grade=smooth(.9,1.27,pit)
    h=h*grade-3.*(1.-grade)
    light=np.clip(.4+.52*wind+.16*band+.045*np.sin(x*.06-z*.11),0.,1.)
    color=tint([.396,.079,.043],[1.,.528,.156],light)
    gilt=smooth(63.,122.,h)*rampart*shoulder
    color=tint(color,[.413,.105,.073],gilt)
    return h,color


def sands():
    bounds=(-3140,-3640,3340,2840)
    step=24.
    x,z=coordinates(bounds,step)
    h,wind,band=slipfaces(x,z)
    d=np.maximum(np.abs(x-112.)/944.,np.abs(z+416.)/1088.)
    h=h*(1.+smooth(1.12,1.6,d)*1.38)-10.-70.*smooth(1.25,1.,d)
    color=tint([.36,.085,.091],[.85,.43,.212],np.clip(wind*.59+.23+.18*band,0.,1.))
    relief("dunes","sands",bounds,step,h,color,floor=-5.,streamed=True)


if __name__=='__main__':
    if sys.argv[-1] != "sands":
        relief("dunes","erg",CENTRAL,STEP,*dunes(),floor=-8.,streamed=True)
    if sys.argv[-1] != "erg":
        sands()
