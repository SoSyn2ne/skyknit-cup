"""Generate seamless numeric lake and masonry maps with Blender's bundled NumPy."""
from pathlib import Path
from struct import pack
import zlib
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "godot" / "art"
N = 1024
rng = np.random.default_rng(264)
y, x = np.mgrid[0:N, 0:N] / N

def save(name, *channels):
    def chunk(key, data):
        return pack(">I", len(data)) + key + data + pack(">I", zlib.crc32(key + data))
    rgb = np.asarray(np.clip(np.stack(channels, axis=-1) * 255, 0, 255), dtype=np.uint8)
    data = b"".join(b"\0" + row.tobytes() for row in rgb)
    (OUT / name).write_bytes(b"\x89PNG\r\n\x1a\n" +
        chunk(b"IHDR",pack(">IIBBBBB",N,N,8,2,0,0,0)) +
        chunk(b"IDAT",zlib.compress(data)) + chunk(b"IEND",b""))

def noise(nx, ny):
    a = rng.random((ny,nx))
    u, v = x*nx, y*ny
    i, j = u.astype(int), v.astype(int)
    r, s = (i+1)%nx, (j+1)%ny
    def ease(t): return t*t*(3-2*t)
    t, f = ease(u-i), ease(v-j)
    return ((1-t)*a[j,i]+t*a[j,r])*(1-f)+((1-t)*a[s,i]+t*a[s,r])*f

def grad(z, axis):
    return np.roll(z, -1, axis)-np.roll(z, 1, axis)

def lake():
    # Wrapped wave trains with a small angular spread, plus refracted light density.
    h = np.zeros_like(x)
    for frequency in (6,11,18,27,41,63):
        for _ in range(8):
            k = round(rng.normal(0,frequency*.55))
            m = round(rng.uniform(.66,1.3)*frequency)
            h += np.sin(2*np.pi*(k*x+m*y+rng.random()))/(frequency**1.19)
    u, v = grad(h,1),grad(h,0)
    density = np.zeros_like(x)
    for offset in (13,16,19):
        ix, iy = (N*(x+offset*u*.092)).astype(int)%N, (N*(y+offset*v*.092)).astype(int)%N
        np.add.at(density,(iy,ix),1.)
    for _ in range(7):
        density = sum(np.roll(density,delta,axis) for axis in (0,1) for delta in (-1,1))*.2 + density*.2
    save("ripples.png",.5+u*16,.5+v*10,np.clip((density-3)*.10,0,1))

def stone():
    grain = noise(212,212)*.42+noise(76,76)*.36+noise(30,30)*.22
    rx, ry = x*6+(grain-.5)*.035, y*10+(grain-.5)*.05
    rx += np.floor(ry)*.5
    edge = np.minimum(np.minimum(rx%1,1-rx%1)*1.67,np.minimum(ry%1,1-ry%1))
    tint = rng.random((10,6))[np.floor(ry).astype(int)%10,np.floor(rx).astype(int)%6]
    height = np.clip((edge-.009)*17,0,1)*(.65+.20*grain+.12*tint)
    shade = .38 + .46*height+.18*tint+.14*grain
    save("limestone.png",shade,.5+grad(height,1)*.68,.5+grad(height,0)*.68)
    # Broken cobbles: first and second nearest jittered seed points on a torus.
    px, py = x*19+grain*.17,y*19+grain*.18
    seeds = rng.uniform(.09,.91,(19,19,3))
    first,second,tone = x*0+5,x*0+5,x*0
    for i in range(-1,2):
        for j in range(-1,2):
            a,b = np.floor(px).astype(int)+i,np.floor(py).astype(int)+j
            p,q,r = seeds[b%19,a%19].transpose(2,0,1)
            d = np.hypot(px-a-p,py-b-q)
            tone = np.where(d<first,r,tone)
            second = np.minimum(second,np.maximum(first,d))
            first = np.minimum(first,d)
    relief = np.clip((second-first)*3.8,0,1)**.5
    save("riverbed.png",.15+.34*grain+.25*tone+.33*relief+grad(relief,0)*1.3,
         noise(6,6)*.58+noise(20,20)*.42,grain)

if __name__ == "__main__":
    lake()
    stone()
