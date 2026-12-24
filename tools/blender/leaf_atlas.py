"""Generate the original botanical cutouts with Blender's bundled Python."""
from pathlib import Path
from struct import pack
import zlib
import numpy as np


def chunk(name, data):
    return pack(">I", len(data)) + name + data + pack(">I", zlib.crc32(name + data))


def rgba(r, g, b, mask):
    return np.stack([r, g, b, mask * 255], axis=-1).clip(0, 255).astype('uint8')


v, u = (np.mgrid[0:512, 0:512] + .5) / 512.
x = u * 2 - 1
ax = np.abs(x)
grain = np.random.default_rng(630).normal(0, 3., x.shape)

# A bent central vein with painterly secondary ribs.
rib = np.abs(x + .102 * np.sin(v * 5.3))
span = np.sin(v*np.pi)**.85 * (.66 + .38*v)
rays = np.sin((v - .21 * rib - .14 * rib**2)*68.)
glaze = 28 * (rib < .024) + 9 * rays + grain + 19 * (x < 0)
blade = rgba(21 + v*96 + glaze, 78 + 99*v + glaze, 46 + 9*v + glaze*.4,
             (rib < span) & ((rays < .985) | (rib < span*.66)))

# Feathered pinnae slope outward from the rachis.
span = np.sin(np.pi * v**.82)**.62
t = v - .16 * ax - .055 * ax**2
leaflets = np.sin(t*107.) > -.83 + .83*ax
frond = rgba(24 + v*114 + glaze, 91 + v*92 + glaze, 57 + glaze*.5,
             (ax < span) & ((leaflets & (t > .03)) | (ax < .044)))

# Five flared petals and a golden eye.
y = 2*v - 1
angle = np.arctan2(y, x)
r = np.hypot(x,y)
petal = np.cos(angle*5 - .88*r)
bloom = rgba(250 - 41*r + grain, 46 + 57*petal + 136*(r < .27),
             55 + 53*r + 8*petal, r < .683 + .261*petal)

fibres = 9*np.sin(85*u + np.sin(v*9.)) + 6*np.sin(253*u + v)
fleck = grain + fibres + 22*np.cos(27*u + 1.7*np.cos(3*v)) - 23*(np.sin(61*v + x) > .90)
bark = rgba(123 + fleck, 83 + fleck*.76, 49 + fleck*.65, np.ones_like(v))

atlas = np.vstack([np.hstack([blade, frond]), np.hstack([bloom, bark])])
assert atlas.shape == (1024,1024,4)
for tile in [blade,frond,bloom]:
    density = (tile[:,:,3] > 0).mean()
    assert .25 < density < .80
    print("Coverage", round(density,3))
rows = b''.join(b'\0' + row.tobytes() for row in atlas)
file = Path(__file__).resolve().parents[2] / "godot/art/leaf_atlas.png"
file.write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR',pack(">IIBBBBB",1024,1024,8,6,0,0,0))
                 + chunk(b'IDAT',zlib.compress(rows)) + chunk(b'IEND',b''))
