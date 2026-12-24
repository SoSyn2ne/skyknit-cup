"""Bake the caldera height, lava channels and surface gradients as one grid.

Run with NumPy from the repository root when changing cinder/path.gd.
The CPU collision query and the shader both read this exact grid.
"""
import re
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / "godot"
OUT = ROOT / "art" / "cinder"
OUT.mkdir(parents=True, exist_ok=True)
STEP = 4
COUNT = 641
X0, Z0 = -1024, -1856
z, x = np.mgrid[:COUNT, :COUNT].astype("f")
x = x * STEP + X0
z = z * STEP + Z0
rng = np.random.default_rng(50321)


def clamp(t):
    return np.clip(t, 0., 1.)


def smooth(a, b, v):
    t = clamp((v - a) / (b - a))
    return t * t * (3. - 2. * t)


def noise(x, z, cell, n=128):
    # Periodic cubic lattice. Use different lattices at each octave.
    samples = rng.uniform(-1, 1, (n, n)).astype("f")
    u, v = x / cell, z / cell
    a, b = np.floor(u).astype(int), np.floor(v).astype(int)
    f, g = smooth(0., 1., u-a), smooth(0., 1., v-b)
    c, d = (a + 1) % n, (b + 1) % n
    a, b = a % n, b % n
    return ((1-g) * ((1-f)*samples[b,a] + f*samples[b,c]) +
            g * ((1-f)*samples[d,a] + f*samples[d,c])).astype("f")


def path_samples():
    text = (ROOT / "cinder" / "path.gd").read_text(encoding="utf-8")
    nodes = np.array([list(map(float, p.split(','))) for p in re.findall(r"Vector3\(([^)]+)\)", text)])
    delta = np.roll(nodes, -1, axis=0) - nodes
    lengths = np.linalg.norm(delta, axis=1, keepdims=True)
    direction = delta / lengths
    tangent = direction + np.roll(direction, 1, axis=0)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    tangent[[0, 1, 2]] = (0, 0, -1)
    tangent[[16, 17]] = (0, 0, 1)
    a = nodes[:, None, :]
    b = np.roll(a, -1, axis=0)
    u = a + tangent[:, None, :] * lengths[:, None] * .34
    v = b - np.roll(tangent, -1, axis=0)[:, None, :] * lengths[:, None] * .34
    t = np.arange(52)[None, :, None] / 52.
    path = ((1-t)**3*a + 3*t*(1-t)**2*u + 3*t*t*(1-t)*v + t**3*b).reshape(-1, 3)
    along = np.r_[0., np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    return path, along


def river():
    dist2 = np.full_like(x, 220.**2)
    elev = np.zeros_like(x)
    track = np.zeros_like(x)
    points, offsets = path_samples()
    for (px, py, pz), s in zip(points, offsets):
        i, j = int((px-X0)/STEP), int((pz-Z0)/STEP)
        sl = np.s_[j-53:j+54, i-53:i+54]
        d = (px-x[sl])**2 + (pz-z[sl])**2
        update = d < dist2[sl]
        np.copyto(dist2[sl], d, where=update)
        elev[sl][update] = py
        track[sl][update] = s
    return np.sqrt(dist2), elev, track


def caldera(cx, cz, scale, peak, arms, phase):
    # A broken, fluted rim surrounds a depressed molten basin. Tributaries
    # follow individual gullies instead of equally spaced radial lines.
    dx, dz = (x-cx)/scale, (z-cz)/scale
    ang = np.arctan2(dx, dz)
    r = np.hypot(dx, dz)
    distortion = (np.sin(5*ang+phase)*.065 + np.sin(9*ang+phase)*.042 +
                  np.sin(19*ang)*.03 + .04*coarse + .025*middle)
    d = r * (1 + distortion)
    ribs = np.abs(np.sin(ang*11 + np.sin(7*ang)*1.7 + coarse*1.9 + middle*.28))
    ridge = (1 - ribs)**1.55
    rise = clamp((555.-d)/437.)**1.95
    walls = (rise * (peak + 40*ridge + 29*coarse + 21*middle + 9*fine) +
             smooth(240, 122, d) * (22 * ridge + 26 * np.sin(ang*8+phase)))
    basin = smooth(76, 123, d)
    level = peak*.787
    volcano = level * (1-basin) + walls * basin
    fissure = (90.-d)*.085
    for axis, width, run, shift in arms:
        twist = axis + np.sin(r*.019 + shift)*.055 + np.sin(r*.048+shift)*.016
        gap = np.abs(dx*np.cos(twist)-dz*np.sin(twist) + 3.8*middle + 1.6*fine)
        reached = dx*np.sin(twist)+dz*np.cos(twist)
        width = width*(1+.24*middle) * (.9+.28*np.sin(r*.029 + shift))
        flow = (width-gap)*.105
        fissure = np.maximum(fissure, np.minimum(flow, np.minimum(reached*.1, (run-r)*.045)))
    volcano -= (smooth(-3.2,.15,fissure)*15 + 6*smooth(-1.2,.13,fissure))*basin*rise
    return volcano, fissure


dist, altitude, along = river()
coarse, middle, fine, grit = (noise(x,z,d) for d in (137., 48., 17., 6.5))
bed = 4. + 6*middle + 2*fine + .85*grit
# Individual massifs frame the view in each flight direction.
for cx, cz, width, depth, height in [
    (-333,-830,249,336,140),(-563,-528,294,295,119),(-312,-139,227,234,83),
    (-321,235,318,232,140),(45,549,307,209,158),(380,494,215,273,99),
    (654,435,284,187,161),(884,193,265,268,104),(806,-206,198,216,134),
    (959,-433,262,244,207),(913,-667,218,228,117),(996,-935,291,307,232),
    (776,-1281,233,264,193),(556,-1533,265,311,150),(104,-1543,302,244,182),
    (-444,-1392,272,285,214),(304,-348,212,280,115),(162,-566,156,153,92),
    (499,-801,145,223,130),(420,-58,134,165,67),(233,93,137,123,50),
    (-113,-689,107,142,83),(295,-963,95,132,252),(407,-1397,143,197,208),
    (770,-1086,96,120,136),(537,-939,101,136,131),(567,-430,85,145,103),
    (653,58,90,105,90),(-86,207,93,119,64),(-123,-357,123,94,75)
]:
    radius = np.hypot((x-cx)/width, (z-cz)/depth)
    t = 1.-smooth(.04,1.04,radius + (.096*coarse+.083*middle+.037*fine))
    ridge = t**1.23 * height * (1. + .26*coarse + .21*middle + .081*fine + .035*grit)
    bed = np.maximum(bed,ridge)
# Distant saw-tooth horizon.
edge = np.hypot((x-300)*1.26, (z+540)*.91)
bed += smooth(824,1270,edge)*(159.+108*coarse+57*middle+24*fine+9*grit)
main, rivers = caldera(156.,-1090.,1.,292.,[
    (-.13,13,557,1.4), (-.52,7,511,.2), (-.95,12,604,1.),(-1.52,6,467,.3),
    (-2.28,9,429,2.6),(2.7,16,462,4.),(1.91,17,414,2.8),(1.39,7,589,.6),
    (.95,10,363,1.),(.61,14,606,1.33),(.36,4,443,3.)],.19)
west, left = caldera(-420.,-1082.,.64,164.,[
    (-.21,8,471,1.2),(.76,14,554,.2),(1.18,6,508,2.4),(-1.,8,377,1.7)],1.7)
base = np.maximum(bed,np.maximum(main,west))
rivers = np.maximum(rivers, left)
# Vary the height of the banks. The quiet areas let the city, arch and
# fossil dominate, while the climb and return have tall basalt shoulders.
shoulders = smooth(24.,86.,dist+7.*middle+3.*fine) * (1.-smooth(90.,165.,dist))
height = np.interp(along,[0,242,300,512,667,934,1150,1600,1860,2140,2320,2620,2870,3140,3320,3580,3927],
                   [7,13,28,53,42,34,0,20,87,49,17,42,48,92,37,19,7])
base = np.maximum(base, shoulders*height*(1.+.29*coarse+.32*middle+.14*fine+.06*grit))
# Cool rough shelves above the liquid, sloped steps near the thermal.
h = np.interp(along,[0,264,460,600,784,990,1065,1140,1245,1415,1510,1660,1910,2080,2220,2540,2730,2890,3070,3210,3410,3740,3927],
              [0,0,2,12,72,198,247,256,228,222,235,196,35,6,1,2,2,14,21,9,1,0,0])
h = np.minimum(h,altitude - 21.)
chasm = dist + 4.1*middle + 3.1*fine + 1.6*grit
width = 17. + 5*np.sin(along*.021) + 9*coarse + 16*smooth(2020.,2210.,along)*(1.-smooth(2340.,2480.,along))
width = np.clip(width,9.,48.)
channel = (width-chasm)*.105
# The first 240 metres are a winding stream, with a vista to the crater.
opening = smooth(0.,45.,-z)*(1.-smooth(197.,285.,-z))*(1.-smooth(35.,135.,abs(x)))
brook = abs(x-9.*np.sin(z*.034)-6.*np.sin(z*.022)-4.*middle-1.8*fine)
channel = channel*(1-opening)+opening*(14.5-brook+3.*middle+1.3*grit)*.12
lava = np.maximum(channel, rivers)
terrace = (.9-np.cos(base*.44)) * .98 + .48*grit
banks = base + terrace + 1.4*grit
t = smooth(21,77,chasm)
blended = h + (4.5+3*middle+1.35*fine)*smooth(-.8,1.7,-channel)
relief = blended*(1.-t)+banks*t
# Don't mold a runway across the caldera lake.
pool = smooth(1140.,1240.,along)*(1.-smooth(1310.,1430.,along)) * (1.-smooth(42.,98.,dist))
relief = relief*(1.-pool)+np.minimum(relief,229.+grit*.35)*pool
# A high pass through the core must never close in on a steep pitch.
cap = altitude-17. + smooth(12.,56.,dist)*133.
relief = np.where(dist<56.,np.minimum(relief,cap),relief)
relief += (.38*fine+.23*grit)*(1.-smooth(0.,.5,lava))
# Round the single-cell tips on eroded ridges without filling the channels.
for _ in range(3):
    smoothed = relief
    for axis in (0, 1):
        pad = np.pad(smoothed, ((1, 1), (0, 0)) if axis == 0 else ((0, 0), (1, 1)), mode="edge")
        smoothed = np.moveaxis(pad,axis,0)
        smoothed = np.moveaxis((smoothed[:-2] + 2*smoothed[1:-1] + smoothed[2:])*.25,0,axis)
    relief += (smoothed-relief)*smooth(21.,56.,dist)*.78
# A carved bench in the eastern escarpment supports the foundry. The two
# downpipes hit the rock near +Z=16 and run downhill into the main river.
a = -2.47
dx, dz = x-562., z-173.
u = dx*np.cos(a) - dz*np.sin(a)
v = dx*np.sin(a) + dz*np.cos(a)
mill = (1.-smooth(71.,90.,abs(u))) * smooth(-48.,-18.,v) * (1.-smooth(27.,64.,v))
bench = np.interp(v,[-24,1,8,22,37,58], [38,37,25,19,13,7])
bench += (fine*2.+middle+grit)*smooth(2.,14.,v)
trench = abs(abs(u+2.2*middle)-47.)
stream = smooth(6.,13.,v)*(1.-smooth(87.,100.,v))
bench -= stream*3.*(1.-smooth(4.,10.,trench))
relief = relief*(1.-mill) + bench*mill
lava = np.maximum(lava,np.minimum((5.1-trench)*.22,stream*3.-2.))
# Save half-float height + channel and X/Z gradients, 8 bytes per point.
gz, gx = np.gradient(relief, STEP)
field = np.stack([relief,np.clip(lava,-7.,4.),gx,gz],axis=-1).astype("<f2")
assert np.isfinite(field).all()
field.tofile(OUT/"relief.bin")
print("Relief grid",field.shape, float(relief.min()),float(relief.max()))
# Seamless fields for moving crust, mineral grain, smoke and clouds.
v,u = np.mgrid[:512,:512].astype("f")
bands = [noise(u,v,512./n,n) for n in (4,8,16,32,64,128,256)]
broad = (bands[0]+bands[1]*.57+bands[2]*.33+bands[3]*.22+bands[4]*.12+bands[5]*.064)*.38+.5
rough = (bands[3]+bands[4]*.65+bands[5]*.34+bands[6]*.25)*.37+.5
ridged = (abs(bands[1])+abs(bands[2])*.6+abs(bands[3])*.41+abs(bands[4])*.26)*.54
q,w = (u+bands[2]*4+bands[4]*1.6)/32.,(v+bands[2]*3+bands[5]*1.2)/32.
sx,sz = np.floor(q).astype(int),np.floor(w).astype(int)
seeds = rng.uniform(.08,.92,(16,16,2))
first,second = np.full_like(u,10.),np.full_like(u,10.)
for di in (-1,0,1):
    for dj in (-1,0,1):
        a,b = sx+di,sz+dj
        d = seeds[b%16,a%16]
        ds = (q-a-d[:,:,0])**2+(w-b-d[:,:,1])**2
        second = np.minimum(second,np.maximum(first,ds))
        first = np.minimum(first,ds)
crack = np.sqrt(second)-np.sqrt(first)
tex = np.stack([broad,rough,crack*1.9,ridged],axis=-1)
(clamp(tex)*255.).astype("uint8").tofile(OUT/"currents.bin")
print("Flow field",tex.shape)
