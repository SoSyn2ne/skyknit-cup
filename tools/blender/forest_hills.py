"""The hazy crowns beyond the forest. The ridgeline starts behind the valley."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from race_relief import coordinates, relief, tint, smooth
bounds = (-1980,-2460,1980,1440)
step = 20.
x,z=coordinates(bounds,step)
h=np.full_like(x,-24.)
rng=np.random.default_rng(569)
ridge=[(-1620,-1210,660,360),(-1340,-1390,492,295),(-960,-1690,550,313),
       (-810,-2010,810,340),(-310,-1810,480,353),(116,-1890,553,302),
       (517,-2210,790,460),(860,-1705,503,295),(1309,-1492,593,400),
       (1440,-957,725,300),(1252,-556,521,387),(1685,-252,759,423),
       (1160,-74,405,417),(1029,456,589,264),(889,1019,635,387),
       (454,995,524,450),(107,1010,656,310),(-336,926,543,426),
       (-793,1036,683,358),(-980,586,472,325),(-1318,414,615,488),
       (-1496,-16,718,348),(-1292,-359,434,391),(-1223,-811,544,301)]
for a,b,y,r in ridge:
    d=np.hypot(x-a+np.sin(z*.021+x*.005)*16,z-b+np.sin(x*.023+z*.011)*23)/r
    relief_m=-24.+(y+24.)*(.43*smooth(1.28,.61,d)+.31*smooth(.9,.36,d)+.26*smooth(.57,.08,d))
    np.maximum(h,relief_m,out=h)
cap=np.clip(.46+.11*np.sin(x*.043+z*.036)+rng.uniform(-.35,.35,h.shape),0.,1.)
h+=smooth(24,150,h)*(cap-.5)*68.
color=tint([.008,.046,.066],[.135,.329,.11],cap)
relief("forest","hills",bounds,step,h,color,floor=-9.)
