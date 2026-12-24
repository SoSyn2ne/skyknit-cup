"""Seamless 1K circuit materials, built with Blender's bundled Python and NumPy."""
import hashlib
import numpy as np
from lake_maps import OUT, N, x, y, save, noise, grad, rng


def smooth(lo, hi, data):
    t = np.clip((data - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2*t)


def emit(kind, base, h, ao, rough, metal, slope):
    dx, dy = -grad(h, 1)*slope, -grad(h, 0)*slope
    inv = .5/np.sqrt(1+dx*dx+dy*dy)
    maps = {
        "base": base,
        "height": (h, h, h),
        "orm": (ao, rough, np.broadcast_to(metal, h.shape)),
        "normal": (.5+dx*inv, .5+dy*inv, .5+inv)
    }
    for role, values in maps.items():
        name = f"circuit_{kind}_{role}.png"
        assert all(a.shape == (N,N) and np.isfinite(a).all() for a in values)
        assert max(a.std() for a in values) > .01
        save(name, *values)
        # Preserve a UID once Godot has allocated one. Use the existing lossless
        # terrain import settings for the first import, with mipmaps enabled.
        meta = OUT / (name + ".import")
        if not meta.exists():
            template = (OUT / "limestone.png.import").read_text()
            def digest(f):
                return hashlib.md5(("res://art/"+f).encode()).hexdigest()
            template = template.replace(digest("limestone.png"),digest(name)).replace("limestone.png",name)
            meta.write_text("\n".join(s for s in template.splitlines() if not s.startswith("uid="))+"\n")
        summary = ", ".join(f"{a.min():.2f}..{a.max():.2f}" for a in values)
        print(name, N, summary)


def masonry(grain, patina):
    # Rounded bed joints and pitted, sun-bleached arrises.
    u = x*6 + (grain-.5)*.032
    v = y*10 + (grain-.5)*.05
    u += .5*np.floor(v)
    tile = rng.random((10,6))[np.floor(v).astype(int)%10,np.floor(u).astype(int)%6]
    a,b = np.abs(u%1-.5), np.abs(v%1-.5)
    edge = np.minimum((.5-a)*1.67,.5-b) - np.maximum(a+b-.86,0)*.33
    worn = smooth(.56,.75,grain)
    chamfer = smooth(.003,.068+worn*.08,edge)
    seam = smooth(.0,.031,edge)
    h = .09 + chamfer*(.56 + .1*tile) + .1*patina + .10*grain
    albedo = .48+.31*seam+.08*tile+.075*grain+.07*patina+.1*(seam-chamfer)
    emit("stone",(albedo,albedo*.98,albedo*(.923+.05*tile)),h,.47+.53*seam,
         .68+.19*grain+.12*(1-chamfer),0,1.2)


def inlay(grain, patina):
    # Gold repoussé diamonds with inset jade and small engraved border lines.
    u,v = np.abs(x*4%1-.5), np.abs(y*4%1-.5)
    d = u+v
    gem = 1-smooth(.132,.146,d)
    ring = 1-smooth(.005,.024,np.abs(d-.219))
    etch = 1-smooth(.001,.011,np.abs(d-.290))
    raised = smooth(.018,.056,.5-np.maximum(u,v))
    h = .35+.17*raised+.21*ring-.16*etch+.20*gem+.105*grain+.06*patina
    tint = .78+.07*grain+.08*patina+.07*ring-.23*etch
    emit("metal",(tint*(1-.85*gem),tint*(.85+.07*gem),tint*(.56+.36*gem)),
         h,.85+.15*raised-.26*etch,.22+.11*grain+.10*patina+.13*etch,.78-.65*gem,1.16)


def outcrop(grain, patina):
    # Weathered, dipping beds cut by less frequent vertical fracture planes.
    v = 6*y+2*x+.27*patina+.19*noise(8,5)+.075*grain
    u = 4*x-y+.19*noise(14,12)+.16*patina+np.floor(v)*.5
    breakage = smooth(.002,.056,np.minimum(.5-abs(u%1-.5),.5-abs(v%1-.5)))
    layers = .5+.5*np.cos(v*np.pi*2)
    h = .035+.3*breakage+.24*patina+.22*grain+.15*layers
    tone = .39+.24*h+.15*grain+.13*patina+.07*layers
    emit("cliff",(tone,tone*(.89+.08*patina),tone*(.78+.16*patina)),
         h,.55+.45*breakage,.71+.21*grain,0,2.1)


if __name__ == "__main__":
    grit = .39*noise(68,68)+.32*noise(164,164)+.29*noise(342,342)
    weather = .5*noise(6,6)+.3*noise(18,16)+.2*noise(41,44)
    for build in (masonry,inlay,outcrop):
        build(grit,weather)
