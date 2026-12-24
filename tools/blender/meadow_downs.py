"""Paint the windward face of the chalk Downs, grain country, orchard & lee valley."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

BOUND = (-812, -1424, 1108, 592)
LINE = [[0,64,0],[0,37,-89],[0,32,-162],[0,48,-265],[0,57,-362],[-28,48,-467],[-139,72,-533],[-246,102,-550],[-333,101,-627],[-305,56,-734],[-185,37,-779],[-92,61,-835],[-34,84,-930],[79,81,-985],[198,34,-941],[284,28,-880],[313,56,-781],[328,139,-692],[379,218,-629],[473,251,-583],[522,239,-496],[468,227,-398],[341,220,-362],[220,219,-357],[138,181,-251],[204,136,-147],[353,108,-104],[422,64,-11],[407,39,100],[301,58,176],[191,108,134],[105,111,115],[32,96,116],[0,75,68]]


def field_layers(x, z, distant=False):
    u = x+32*np.sin(z*.016+x*.005)
    v = z+27*np.sin(.011*x)
    swell = (np.sin(u*.0115-v*.0042)*np.cos(v*.0143-.003*u)
             + .51*np.sin(v*.0187+u*.0094)+.21*np.cos(.032*x-.037*v))
    cloud = .5+.26*np.sin(.005*x+.001*z)+.24*np.sin(.007*z-.011*x)
    slope = .49+.26*np.cos(.041*u+.022*z)+.25*np.sin(.018*v-.002*x)
    green = tint([.028,.133,.039],[.41,.586,.050],np.clip(cloud*.40+slope*.61+.21*swell,0,1))
    wheat = tint([.475,.22,.023],[.92,.551,.096],slope*.55+cloud*.45)
    # Lozenge parcels separated by darker green hedges on farm boundaries.
    row = (x*.867-z*.498+.33*swell*23)
    far = (z*.867+x*.498+.48*swell*33)
    ix, iz = np.floor(row/172.), np.floor(far/133.)
    dr, dz = (row%172.), (far%133.)
    k = (.371*ix+.261*iz+.152*np.sin(iz+ix*4.))%1.
    patch = np.minimum(np.minimum(dr,172.-dr),np.minimum(dz,133.-dz))
    dry = smooth(.5,.625,k)*smooth(0.,9.,patch)
    if not distant:
        for a,b,r,t in [(0,-127,70,176),(-198,-775,154,82),(245,-911,151,94),
                         (340,146,117,98),(-333,-448,133,92),(215,-161,77,73)]:
            dry = np.maximum(dry,smooth(1.18,.79,np.hypot((x-a)/r,(z-b)/t)))
    c=tint(green,wheat,dry)
    c *= (1.-.185*smooth(9.,2.,patch))[...,None]
    # Bright grass across the cap, violet-blue distance valleys.
    return swell, c


def dale():
    x,z=coordinates(BOUND,4.)
    s,c=field_layers(x,z)
    h=25.+19.*s+1.9*np.sin(.079*x+.026*z)+.63*np.cos(.115*x-.13*z)
    # These hills switch between rounded grass and thin bands of white chalk.
    # The eastern spine shoulders the windmill and feeds the long thermal.
    for a,b,ra,rb,top,tilt,lip in [
            (-197,-175,182,160,67,.7,0),(-288,-543,236,214,87,.58,.09),
            (-481,-599,169,167,175,.87,.68),(-677,-420,210,213,199,-.5,.41),
            (-571,-781,185,254,121,.31,.45),(-288,-948,190,197,86,.85,.42),
            (-138,-1077,240,140,128,-.41,.33),(25,-1150,182,122,162,-1.29,.53),
            (322,-1138,257,250,92,.3,.48),(482,-791,200,368,210,.13,.71),
            (295,-490,116,210,204,.32,.73),(199,-597,126,184,153,-.15,.88),
            (592,-619,290,352,227,.23,.67),(632,-326,171,169,184,-.7,.81),
            (385,-198,166,92,104,.52,.75),(215,-129,88,153,83,.24,.38),
            (541,193,129,342,110,-.53,.27),(315,309,213,139,115,.31,.65),
            (103,163,185,122,76,.41,.37),(-159,207,180,300,133,-.63,.61),
            (-308,153,236,309,135,-1.3,.52),(-531,98,123,304,157,-.27,.44),
            (222,-370,149,108,87,-.48,.45),(125,-557,107,151,111,-.59,.44)]:
        u=(x-a)*np.cos(tilt)+(z-b)*np.sin(tilt)
        v=(z-b)*np.cos(tilt)-(x-a)*np.sin(tilt)
        d=np.hypot((u+7.*s)/ra,(v+6.*s)/rb)
        q=(.98-.69*lip)*smooth(1.35,.025,d)+.69*lip*smooth(.93,.70,d)
        layer=6.+q*top+3.*s
        h=np.maximum(h,layer)
    # Cut the two railway tunnel mouths horizontally into the shoulders.
    track = np.abs(z+362.)
    entrance=smooth(607.,643.,np.abs(x)+2.5*s)
    h=np.minimum(h,140.+.33*track+80.*smooth(27.,65.,track))
    h+=smooth(91.,14.,track)*smooth(580.,714.,np.abs(x))*48.
    h=np.where(np.abs(x)<616.,np.minimum(h,148.+smooth(15.,62.,track)*115.),h)
    h=np.maximum(h,entrance*(214.+32.*s)*smooth(264.,40.,track))
    # Maintain the natural banks through the orchard and up the eastern ridge.
    limit=np.full_like(x,5000.)
    margin=np.full_like(x,1000.)
    for i,((a,b,p),(f,g,t)) in enumerate(zip(LINE,LINE[1:]+LINE[:1])):
        alpha=np.clip(((x-a)*(f-a)+(z-p)*(t-p))/((f-a)**2+(t-p)**2),0.,1.)
        r=np.hypot(x-a-alpha*(f-a),z-p-alpha*(t-p))
        bed=(b+alpha*(g-b))-(12.5 if i<=2 else 23. if i not in (14,15,16,17) else 30.)
        bank=bed+.14*s+.56*np.maximum(0.,r-39.)+.0013*np.maximum(0.,r-61.)**2
        np.minimum(margin,r,out=margin)
        np.minimum(limit,bank,out=limit)
    h=np.minimum(h,limit)
    # Wind-sown high stalks rise within a few metres of the descending rider.
    h=np.maximum(h, smooth(102.,33.,abs(x))*smooth(112.,-28.,z)*smooth(-290.,-175.,z)
                 *(19.1+2.1*np.cos(.049*z)+4.3*np.cos(.024*x+z*.027)))
    h=np.maximum(h,3.)
    # Bench details are drawn by hand, footprints following the masonry.
    for a,b,ra,rb,level in [
            (-116,-160,64,61,17),(-81,-236,52,43,19),(-125,-289,51,39,27),
            (96,-215,64,65,26),(89,-113,44,44,21),
            (-301,-481,93,82,62),(-32,-932,97,122,20),
            (251,-560,71,72,144),(301,-543,58,57,153),
            (474,-662,57,48,181),(521,-130,64,63,62),
            (326,61,68,63,22),(282,236,76,64,26),(141,41,52,41,52),
            (195,-232,69,60,91),(-131,50,78,95,55)]:
        er=np.hypot((x-a)/ra,(z-b)/rb)
        h=level+(h-level)*smooth(.665,1.22,er)
    # Narrow footpaths climb to the gatehouse and connect the harvest wagons.
    for a,b,f,g,w in [(-102,-121,-69,-245,4.1),(-66,-242,45,-302,3.6),
                       (59,-143,83,-257,3.4),(281,237,375,97,4.),
                       (379,116,349,20,3.5),(-278,-517,-395,-584,4.),
                       (-374,-611,-191,-798,4.5)]:
        A=np.clip(((x-a)*(f-a)+(z-b)*(g-b))/((f-a)**2+(g-b)**2),0.,1.)
        p=1.-smooth(w*.74,w*1.37,np.hypot(x-a-(f-a)*A,z-b-(g-b)*A))
        c=tint(c,[.57,.38,.147],p)
    # Cool cliff beds get sun-warmed seams, with grass over the break of slope.
    gz,gx=np.gradient(h,4.,4.)
    talus=smooth(.59,1.4,np.hypot(gz,gx))
    face=tint([.48,.441,.352],[.92,.88,.744],.5+.35*np.cos(.92*h+.047*x)+.1*s)
    c=tint(c,face,talus)
    return h,c


def weald():
    box=(-3648,-4224,3840,3264)
    x,z=coordinates(box,24)
    s,c=field_layers(x,z,True)
    reach=np.maximum(abs(x-148.)/960.,abs(z+416.)/1008.)
    hills=83.+57.*s+42.*np.cos(.008*x+.009*z)+24.*np.cos(.021*z-.015*x)
    ridge=np.abs(.54*np.sin(x*.006+z*.002)+.48*np.sin(z*.0074-.0024*x)+.31*s)
    h=hills+smooth(1.18,2.4,reach)*(82+231.*ridge)
    h=h*smooth(.985,1.19,reach)-19.-50.*smooth(1.03,.82,reach)
    c=tint(c,[.241,.355,.421],smooth(1.7,3.0,reach)*.55)
    c=tint(c,[.879,.829,.702],smooth(1.93,2.83,reach)*smooth(234.,380.,h))
    relief("meadow","weald",box,24,h,c,floor=-42.,streamed=True)


if __name__=="__main__":
    if sys.argv[-1]!="weald":
        relief("meadow","downs",BOUND,4.,*dale(),floor=-34.,streamed=True)
    if sys.argv[-1]!="downs":
        weald()
