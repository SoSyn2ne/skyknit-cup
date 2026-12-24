"""Three mountain passes and the floodplain of the nine lanterns. In metres."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, smooth, tint

BASIN = (-1016,-1440,1096,616)
LINE = [[0,14,0],[0,14,-71],[0,13,-138],[0,12,-231],[0,13,-310],[23,28,-378],[87,37,-418],[127,22,-491],[107,19,-559],[33,47,-597],[-67,54,-602],[-169,54,-595],[-270,54,-602],[-364,43,-614],[-436,18,-672],[-432,35,-765],[-347,57,-834],[-221,102,-857],[-107,160,-919],[28,154,-931],[121,95,-867],[233,57,-843],[339,40,-803],[413,32,-724],[390,22,-637],[309,25,-609],[256,51,-542],[293,85,-447],[382,141,-388],[452,169,-283],[404,122,-174],[324,56,-162],[271,23,-113],[308,18,-25],[322,27,75],[249,38,140],[116,24,149],[28,15,114],[0,14,57]]


def folds(x,z):
    # Broken seams and fluted karst walls; angles vary across the river.
    u = x+19.*np.sin(z*.012+.009*x)
    v = z+31.*np.cos(.017*x+.005*z)
    return (.54*np.sin(.027*u+.003*v)*np.cos(.012*v-.004*x)+.30*np.cos(.048*v-.029*u)
            + .18*np.cos(.081*u-.070*v)+.084*np.cos(.169*u+.14*v))


def island(x,z,cx,cz,rx,rz,angle):
    u=(x-cx)*np.cos(angle)+(z-cz)*np.sin(angle)
    v=(z-cz)*np.cos(angle)-(x-cx)*np.sin(angle)
    return np.hypot(u/rx,v/rz)


def basin():
    x,z=coordinates(BASIN,4.)
    grain=folds(x,z)
    # Courtyards at several heights, protected by an outer horseshoe of crags.
    h=np.full_like(x,5.85)+.28*grain
    for a,b,r,t,ang,rise,hard in [
        (-730,-1380,208,387,.7,352,.4),(-893,-1000,165,431,.6,318,.77),
        (-727,-839,228,331,1.2,202,.62),(-579,-925,104,190,-.1,171,.88),
        (-592,-613,129,216,-.22,103,.46),(-711,-498,107,295,.43,256,.84),
        (-822,-377,92,187,1.24,166,.9),(-846,-20,214,361,.3,184,.42),
        (-581,23,173,275,1.1,264,.46),(-492,172,201,224,-.53,156,.67),
        (-321,335,156,406,.91,199,.78),(-210,521,145,119,.39,131,.55),
        (99,463,206,175,.3,128,.59),(282,581,168,291,1.2,212,.91),
        (458,460,189,319,-.49,163,.62),(578,301,164,313,-1.2,248,.83),
        (738,158,133,317,.6,198,.7),(882,384,171,190,-.9,252,.69),
        (958,6,153,432,-.5,323,.87),(842,-407,132,437,-.38,253,.74),
        (738,-670,164,252,.18,221,.85),(595,-532,124,287,.65,158,.55),
        (561,-846,143,363,-.86,165,.63),(830,-1013,242,361,-.02,299,.81),
        (960,-1111,126,238,-.63,369,.95),(602,-1243,200,266,-1.21,232,.88),
        (439,-1183,163,165,1.3,176,.69),(292,-1315,143,307,.32,264,.73),
        (227,-1155,89,160,-.81,193,.88),(-16,-1288,245,157,.67,248,.73),
        (-231,-1259,167,295,-.93,263,.85),(-415,-1133,154,192,.39,172,.75),
        (-316,-980,82,93,-.83,94,.57),(-365,-338,144,282,.38,122,.61),
        (-272,-99,120,191,-.58,69,.42),(-188,-330,81,199,.65,94,.71),
        (-119,-755,152,102,-.3,83,.29),(292,-305,136,175,.35,67,.44),
        (123,-184,72,154,.6,44,.73),(589,-212,118,196,-.7,103,.66)]:
        d=island(x+14*grain,z-12*grain,a,b,r,t,ang)
        k=.62*hard
        ridge=(1.-k)*smooth(1.14,0.,d)+k*smooth(.91,.37,d)
        h=np.maximum(h,4.3+ridge*rise*(.916+.14*grain))
    # The second half can be flown over tiled roofs, the first follows the lake.
    channel=np.full_like(x,2000.)
    for i,((a,b,p),(f,g,t)) in enumerate(zip(LINE,LINE[1:]+LINE[:1])):
        alpha=np.clip(((x-a)*(f-a)+(z-p)*(t-p))/((f-a)**2+(t-p)**2),0.,1.)
        r=np.hypot(x-a-alpha*(f-a),z-p-alpha*(t-p))
        clearance=max(9.,min(b,g)-37.)
        h=np.minimum(h,clearance+np.maximum(0.,r-36.)*.81+.002*np.maximum(0.,r-51.)**2)
        if i in (16,17,18,19,20,27,28,29,30):
            continue
        width = 30. if i in (0,1,2,3,38) else 31. if 9<=i<=12 else 55. if 32<=i<=37 else 39.
        np.minimum(channel,r-width,out=channel)
    # East bank ship wharf and the mouth of the west willow river.
    for a,b,r,t,turn in [(229,48,142,109,.22),(148,159,175,88,.4),(-417,-700,95,59,1.04),
                         (395,-676,66,82,.82),(93,-475,57,118,-.27),(112,114,132,86,.32)]:
        channel=np.minimum(channel,(island(x,z,a,b,r,t,turn)-1.)*75.)
    # Hand-level shrine platforms and planted stepped terraces.
    for a,b,r,t,turn,level in [
        (-74,-1076,172,104,0.,53.),(348,-301,78,77,0.,34.),(-39,-746,56,52,.3,58.),
        (-493,-810,87,76,.8,32.),(-153,-298,81,121,.7,22.),(161,-211,69,127,.4,21.),
        (274,-416,109,62,-.51,9.),(473,-612,92,67,.28,11.),(574,-264,64,89,.6,47.),
        (-237,-51,89,89,.37,29.),(-181,-704,128,57,.08,23.),(14,-871,157,43,.2,26.)]:
        d=island(x,z,a,b,r,t,turn)
        if level==53.: d=np.maximum(abs(x-a)/r,abs(z-b)/t)
        h=level+(h-level)*smooth(.91,1.29,d)
    # The central wharf has square edges in contrast to the neighbouring gardens.
    town=np.maximum(abs(x)/111.,abs(z+133.)/219.)
    h=5.9+(h-5.9)*smooth(1.,1.26,town)
    h=np.minimum(h,5.9+.33*np.maximum(0.,channel-13.)+.008*np.maximum(0.,channel-30.)**2)
    bank=channel+3.2*grain*(smooth(110.,203.,np.abs(x))+smooth(-314.,-446.,z))
    h=np.minimum(h,-7.4+smooth(-3.,7.4,bank)*13.29+smooth(7.,184.,bank)*240.)
    # Semicircular lotus ponds among the backs of the houses.
    for a,b,r,t,turn in [(-231,-481,99,43,-.33),(212,-11,98,54,1.),(348,-941,87,66,.6),
                         (-238,116,69,132,.72),(-486,-186,94,219,-.7),(103,-692,132,59,.47)]:
        d=island(x,z,a,b,r,t,turn)
        h=np.minimum(h,-5.+smooth(.81,1.11,d)*12.+smooth(1.04,1.56,d)*246.)
    # Cut rectangular benches under each course of hillside townhouses.
    for cx,cz,angle,span,depth in [
            (-128,-518,181,50,19),(-221,-519,177,46,18),(-319,-680,4,42,18),
            (-230,-704,-12,53,20),(-135,-699,6,47,18),(-38,-711,15,54,22),
            (-145,-192,72,55,21),(-155,-311,74,66,25),(-10,-857,183,64,23),
            (-406,-488,151,45,18),(-501,-811,67,68,27),(-375,-913,-23,66,25),
            (126,-982,-13,55,23),(241,-998,12,57,21),(158,-770,-173,57,24),
            (415,-854,-35,70,26),(197,-657,76,52,21),(187,-403,120,46,19),
            (569,-228,-116,69,25),(219,-186,98,45,16),(254,-757,163,42,17),
            (493,-142,-147,46,17),(467,-576,-141,56,21),(104,-272,-102,42,16)]:
        angle=np.radians(angle)
        u=(x-cx)*np.cos(angle)-(z-cz)*np.sin(angle)
        v=(z-cz)*np.cos(angle)+(x-cx)*np.sin(angle)
        r=np.sqrt(np.maximum(np.abs(u)-span+5.,0.)**2+np.maximum(np.abs(v)-depth+5.,0.)**2)
        grade=max(5.7,h[round((cz-BASIN[1])/4),round((cx-BASIN[0])/4)])
        h+=((grade-h)*smooth(16.,4.,r))
    h-=smooth(.79,1.,np.maximum(abs(x-40.)/1056.,abs(z+412.)/1028.))*313.
    gz,gx=np.gradient(h,4.,4.)
    talus=smooth(.42,1.12,np.hypot(gz,gx))
    c=tint([.023,.088,.072],[.113,.231,.175],np.clip(.45+.38*grain+.13*np.sin(x*.035),0.,1.))
    face=tint([.062,.074,.146],[.285,.263,.363],.45+.23*np.cos(.097*h+.019*x)+.16*grain)
    c=tint(c,face,talus)
    c=tint(c,[.202,.190,.237],smooth(9.,4.,np.abs(h-2.7))*.52)
    c=tint(c,[.285,.152,.241],.18*smooth(58.,122.,h))
    # Narrow moss paths and strata viewed from above the rooftops.
    roof=smooth(.41,.14,np.hypot(gz,gx))*(1.-smooth(12.,27.,h))
    flag=np.cos(z*.143+x*.022)*np.cos(x*.27+z*.116)*.036+.012
    c+=roof[...,None]*flag[...,None]
    return h,c


def backdrop():
    box=(-3800,-4256,3880,3424)
    x,z=coordinates(box,24)
    k=folds(x*.32,z*.32)
    reach=np.maximum(abs(x-40.)/1056.,abs(z+412.)/1028.)
    edge=abs(.46*np.sin(x*.013)+.49*np.sin(z*.008-x*.005)+.31*k)
    h=144.+66.*k+edge*141.+smooth(1.25,2.47,reach)*(62.+285.*edge)
    h=(h+85.)*smooth(.88,1.23,reach)-86.
    c=tint([.062,.095,.212],[.219,.24,.43],.56+k*.33)
    c=tint(c,[.5,.479,.603],smooth(361.,730.,h))
    relief("lantern","karst",box,24,h,c,floor=-25.,streamed=True)


if __name__=="__main__":
    if sys.argv[-1]!="karst":
        relief("lantern","basin",BASIN,4.,*basin(),floor=-12.,streamed=True)
    if sys.argv[-1]!="basin":
        backdrop()
