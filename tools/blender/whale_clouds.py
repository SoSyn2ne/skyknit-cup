"""Cloud sculptures for the flight over the whale islands.

The silhouettes are built as continuous surfaces, not layers of billboards.
One smooth, vertex-painted Blender mesh per bank. World coordinates here are
Godot metres, with the sun coming from the upper left in the +Z front view.
"""
import json
from itertools import product
from math import sqrt
from pathlib import Path
import sys

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import inspect, linear, material
from tour_paint import painted_glb

ROOT = Path(__file__).resolve().parents[2]
QA = ROOT/'artifacts/grand-prix/world-tour/qa/whale_clouds'
ART = ROOT/'godot/art/whale'

# Half widths X, minimum and maximum Y, half depth Z, triangle limit,
# initial sampling pitch and characteristic diameter of the secondary rolls.
SIZES = {
    'cumulus':(150,-58,143,110,15000,5.96,28.),
    'billow':(108,-45,75,80,4000,8.39,23.),
    'bank':(213,-60,95,116,2800,15.18,45.),
    'squall':(106,-49,73,85,5800,7.27,21.),
}

# (centre, half axes) in three dimensions. Shapes interlock vertically as well
# as fore and aft. The crest, shelf and little rising tufts are hand placed.
SCULPT = {
    'cumulus':(
        (3,-16,2,121,37,83),(-24,17,-11,94,62,80),(71,9,-7,58,46,58),
        (-18,69,-16,63,59,58),(-34,104,-15,38,38,37),(-9,109,-19,32,29,26),
        (-54,96,-39,26,28,27),(-67,74,-7,29,31,31),(2,90,15,30,31,26),
        (-32,89,25,31,35,31),(-64,67,28,23,27,23),(-47,61,52,28,29,22),
        (-12,47,48,47,48,37),(-20,37,73,29,35,25),(7,55,68,22,21,21),
        (35,48,36,32,32,31),(38,76,-23,29,27,28),(51,52,-43,29,33,39),
        (-79,22,-47,44,50,51),(-108,21,-13,30,35,33),
        (-102,33,26,26,31,27),(-78,3,41,45,47,44),(-101,-15,22,44,31,35),
        (-126,5,18,22,21,25),(-67,-2,75,24,23,23),(-39,-13,82,35,32,26),
        (33,2,63,42,40,32),(69,6,54,36,40,32),(63,39,32,25,25,28),
        (93,28,8,31,34,32),(108,-9,21,40,33,41),(129,5,26,18,17,24),
        (92,-22,-37,34,30,42),(53,16,-64,45,47,42),(-11,31,-73,39,42,34),
        (16,-31,-55,51,24,30),(-56,-25,-41,53,29,32)),
    'billow':(
        (3,-12,4,91,32,60),(27,15,-3,53,46,58),(36,45,-13,31,30,31),
        (56,31,-17,27,26,35),(11,38,12,32,26,30),(39,26,35,26,30,27),
        (69,7,22,31,34,32),(81,-7,3,26,22,38),(26,0,-45,30,31,34),
        (-23,13,-31,39,37,42),(-52,13,-12,34,35,37),
        (-42,4,19,48,37,46),(-78,-4,16,30,27,36),(-14,-10,48,39,33,31),
        (56,-16,47,27,23,23),(-43,-21,-36,34,23,33)),
    'bank':(
        (9,-15,1,178,42,81),(-62,12,-4,87,57,82),(-84,43,-22,58,49,55),
        (-81,45,24,48,36,38),(-34,26,38,38,32,49),(-149,16,-9,46,42,44),
        (-166,-10,17,45,28,54),(-132,-2,32,50,41,52),(-71,-17,75,46,31,35),
        (13,15,-21,50,43,65),(69,7,19,68,52,69),(41,-3,67,51,38,48),
        (99,37,18,46,43,42),(133,1,8,63,44,52),(172,-7,-16,39,39,50),
        (98,-11,-45,42,45,69),(40,-24,-69,61,33,43),(-69,0,-71,60,34,42)),
    'squall':(
        (-4,4,3,89,29,68),(-35,-4,21,53,33,48),(16,17,-15,68,33,53),
        (-61,15,-3,39,36,37),(-30,38,-25,42,34,38),(-2,36,-45,35,28,31),
        (32,25,-39,41,32,42),(58,19,-17,44,29,38),(73,6,10,31,25,28),
        (61,-9,39,31,28,28),(25,-19,50,45,25,29),(-16,-18,58,42,27,24),
        (-57,-9,51,33,24,26),(-21,17,46,32,25,24),(6,12,22,28,31,31),
        (10,-13,-42,44,27,36),(-29,-15,-35,36,27,42),(-66,1,-34,37,25,27),
        (35,-31,11,25,19,28),(37,-36,-16,22,14,24)),
}


def envelope(name,x,y,z):
    scale = SIZES[name][-1]
    if name=='squall':
        # Hook the cap back over the lower scud. Different heights rotate in
        # opposite directions so a run of these rolls has a breaking silhouette.
        a = .021*y+.0021*x-.19
        x,z = x*np.cos(a)-z*np.sin(a), z*np.cos(a)+x*np.sin(a)
        y = y+5.8*np.sin(.062*x-.039*z)+.086*x
    u,v,w = x/scale,y/scale,z/scale
    x = x + scale*(.13*np.sin(v*1.82+w*.85)+.087*np.sin(v*3.2-u*1.41))
    y = y + scale*(.15*np.sin(w*1.95+u*1.08)+.07*np.sin(w*2.71-u*2.49))
    z = z + scale*(.15*np.sin(u*2.3-v*.96)+.079*np.sin(v*3.78+w*.736))
    distance = 1.e6
    for a,b,c,r,s,t in SCULPT[name]:
        d = (np.sqrt(((x-a)/r)**2+((y-b)/s)**2+((z-c)/t)**2)-1.)*min(r,s,t)
        width = min(.35*min(r,s,t),.314*scale)
        shared = np.maximum(0.,width-np.abs(d-distance))
        distance = np.minimum(d,distance)-.25/width*shared**2
    return distance


def florets(x,y,z):
    # Distance to the nearest displaced cell centre, in a rotated lattice.
    # Peaked crevices form where one new billow runs into the next one.
    u,v,w = .8*x-.6*z,.36*x+.8*y+.48*z,.48*x-.6*y+.64*z
    i,j,k = np.rint(u),np.rint(v),np.rint(w)
    base = i*31.83+j*83.17+k*127.17
    f,g,h = u-i,v-j,w-k
    result = 2.
    for a,b,c in product((-1.,0.,1.),repeat=3):
        key = base+a*31.83+b*83.17+c*127.17
        q = ((f-a+.31*np.sin(key))**2 +
             (g-b+.31*np.cos(key*1.145))**2 +
             (h-c+.31*np.sin(key*1.784))**2)
        result = np.minimum(q,result)
    return np.sqrt(result)


def field(name,step):
    rx,low,high,rz,_,_,scale = SIZES[name]
    # The domain includes the whole warped envelope, including the storm curl.
    pad = max(39.,scale*1.36) if name!='squall' else 76.
    origin = np.array([-rx-pad,low-pad,-rz-pad])
    upper = np.array([rx+pad,high+pad,rz+pad])
    x,y,z = np.meshgrid(*(np.arange(left,right+step,step,dtype=np.float32)
                         for left,right in zip(origin,upper)),indexing='ij',sparse=True)
    d = envelope(name,x,y,z)
    # Warp only the near-surface shell, keeping the authoring pass small.
    mask = np.nonzero(np.abs(d)<scale*.66)
    a,b,c = (p.ravel()[idx]/scale for p,idx in zip((x,y,z),mask))
    relief = florets(a+.14*np.sin(2.6*c),b+.19*np.cos(2.75*a),c+.15*np.sin(2.6*b))
    d[mask] += scale*(.475 if name=='squall' else .397)*(relief-.493)
    if name in ('cumulus','squall'):
        d[mask] += scale*.169*(florets(a*1.895+4.6,c*1.895,b*1.895)-.484)
    return d,origin


def regularize(d,step):
    # An edge of the dual mesh is shared by four faces when a 2x2 slice
    # contains alternating signs. Resolve only these ambiguous saddles and
    # isolated one-voxel tips, leaving nearby cauliflower relief untouched.
    d = d.copy()
    for _ in range(4):
        inside = d<0
        neighbours = sum(np.roll(inside,s,axis=j).astype(np.int8)
                         for j in range(3) for s in (-1,1))
        d[inside & (neighbours<2)] = .12*step
        d[~inside & (neighbours>4)] = -.12*step
        for a,b in ((0,1),(1,2),(2,0)):
            v = np.moveaxis(d,(a,b),(0,1))
            p,q,r,s = v[:-1,:-1],v[1:,:-1],v[:-1,1:],v[1:,1:]
            bad = np.nonzero(((p<0)==(s<0)) & ((q<0)==(r<0)) & ((p<0)!=(q<0)))
            if not len(bad[0]):
                continue
            values = np.array([w[bad] for w in (p,q,r,s)])
            closest = np.argmin(np.abs(values),axis=0)
            at = (bad[0]+closest%2,bad[1]+closest//2,bad[2])
            v[at] = np.where(v[at]<0,.09*step,-.09*step)
    return d


def crossings(d):
    edges = []
    for axis in range(3):
        a,b = [slice(None)]*3,[slice(None)]*3
        a[axis],b[axis] = slice(None,-1),slice(1,None)
        left,right = d[tuple(a)],d[tuple(b)]
        hit = np.nonzero((left<0)!=(right<0))
        edges.append((np.stack(hit,axis=1),left[hit],right[hit]))
    return edges


def surface(edges,shape):
    # Dual grid. Each cell surrounding a zero crossing contributes one shared
    # vertex. Four neighbouring cells close a quad perpendicular to the crossing.
    strides = np.array([shape[1]*shape[2],shape[2],1])
    quads,points = [],[]
    for axis,(cells,a,b) in enumerate(edges):
        p,q = strides[(axis+1)%3],strides[(axis+2)%3]
        index = (cells@strides)[:,None]+np.array([-p-q,-q,0,-p])
        index[a>=0] = index[a>=0,::-1]
        quads.append(index)
        crossing = cells.astype(float)
        crossing[:,axis] += a/(a-b)
        points.append(crossing)
    unique,ids = np.unique(np.vstack(quads).ravel(),return_inverse=True)
    faces = ids.reshape(-1,4)
    # Reject a checkerboard cell, detached flake or tunnel. Moving the
    # isosurface by a fraction of a cell is cheaper than repairing short edges.
    if len(unique)!=len(faces)+2:
        return None
    bars = np.stack([faces,np.roll(faces,-1,axis=1)],axis=-1).reshape(-1,2)
    _,count = np.unique(np.sort(bars,axis=1),axis=0,return_counts=True)
    if np.any(count!=2):
        return None
    ends = np.vstack(points)
    weight = np.bincount(ids)
    xyz = np.column_stack([np.bincount(ids,weights=np.repeat(v,4))/weight for v in ends.T])
    neighbours = np.roll(faces,-1,axis=1).ravel()
    for amount in (.35,-.18,.28):
        avg = np.column_stack([np.bincount(ids,weights=v[neighbours])/weight for v in xyz.T])
        xyz += amount*(avg-xyz)
    return xyz,faces


def sculpt(name):
    _,_,_,_,limit,step,_ = SIZES[name]
    target = limit*.948
    for attempt in range(8):
        d,origin = field(name,step)
        if attempt>=3:
            # Suppress subcell protrusions if they disrupt the manifold.
            for _ in range(1+(attempt-3)//2):
                d = .64*d+.06*sum(np.roll(d,s,axis=j) for j in range(3) for s in (-1,1))
        for bias in (0.,-.08,.099,-.164,.213,-.271,.322):
            edges = crossings(regularize(d-step*bias,step))
            count = 2*sum(len(e[0]) for e in edges)
            if count>limit or count<.905*target:
                if bias==0.:
                    break
                continue
            result = surface(edges,d.shape)
            if result is not None:
                verts,faces = result
                return verts*step+origin,faces,step
        step *= sqrt(count/target) if count>limit or count<.905*target else 1.018
    raise RuntimeError('Could not build a closed surface within budget: '+name)


def unit(p):
    lengths = np.linalg.norm(p,axis=-1,keepdims=True)
    assert np.min(lengths)>.000001
    return p/lengths


def normals(vertices,faces):
    quads = vertices[faces]
    n = np.cross(quads[:,2]-quads[:,0],quads[:,3]-quads[:,1])
    assert np.sum(quads[:,0]*n)>0.
    result = np.zeros_like(vertices)
    for k in range(4):
        np.add.at(result,faces[:,k],n)
    return unit(result)


def ease(a,b,t):
    u = np.clip((t-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)


def mix(rgb,hex_code,f):
    return rgb+(np.array(linear(hex_code))-rgb)*f[:,None]


def light(name,verts,n):
    # Sample the sculpt, rather than a generic height map, so overhanging
    # shelves, curled folds and the lips of small cavities shade one another.
    scale = SIZES[name][-1]
    sun = unit(np.array([-.701,.679,.267]))
    base = envelope(name,*verts.T)
    occlusion = np.zeros(len(verts))
    visible = np.ones(len(verts))
    for k,w in ((.29,.34),(.786,.385),(1.74,.275)):
        r = scale*k
        probe = envelope(name,*(verts+n*r).T)
        occlusion += np.clip(1.-(probe-base)/r,0.,1.)*w
    for distance in (.48,1.1,2.3,4.53):
        r = scale*distance
        probe = envelope(name,*(verts+sun*r).T)
        visible = np.minimum(visible,ease(-.32,.53,(probe-.55*base)/r))
    x,y,z = verts.T/scale
    shade = np.clip(1.-occlusion,0.,1.)
    high = (y-y.min())/(y.max()-y.min())
    dapple = .54*np.sin(6.33*x+5.6*y)*np.cos(6.28*z-3.26*x)+.46*np.cos(11.*y+4.23*z+3.9*x)
    facing = n@sun
    soft = (.485*high+.263*(.5+.5*n[:,1])+.157*(.5+.5*facing)+.095*shade
            -.27*occlusion+.049*dapple)
    rim = visible*ease(.098,.951,facing)*(.36+.64*shade)
    if name=='squall':
        colour = mix(np.array(linear('101434')),'1e4c7d',ease(.045,.665,soft))
        colour = mix(colour,'247f9b',ease(.49,.972,soft)*(.39+.61*visible))
        colour = mix(colour,'42eada',rim**2*.694*ease(.05,.81,high))
    else:
        colour = mix(np.array(linear('505a91')),'89bedf',ease(.081,.51,soft))
        colour = mix(colour,'d7f4ff',ease(.375,.784,soft))
        colour = mix(colour,'ffe1c5',ease(.115,.821,rim)*(.32+.58*high))
        colour = mix(colour,'fffff5',ease(.71,.984,soft+.12*rim))
    colour *= (1.-.363*occlusion+.036*dapple)[:,None]
    return np.clip(colour,0.,1.)


def model(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    x,low,high,z,limit = SIZES[name][:5]
    points,faces,step = sculpt(name)
    tint = light(name,points,normals(points,faces))
    lo,hi = np.array([-x,low,-z])+.42,np.array([x,high,z])-.42
    points = (points-points.min(axis=0))/np.ptp(points,axis=0)*(hi-lo)+lo
    xyz = points[:,[0,2,1]].copy()
    xyz[:,1] *= -1
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(xyz.tolist(),[],faces.tolist())
    mesh.update()
    assert not mesh.validate(verbose=True)
    assert len(mesh.vertices)-len(mesh.edges)+len(mesh.polygons)==2
    mesh.materials.append(material('Baked cloud scattering',.978))
    for f in mesh.polygons:
        f.use_smooth = True
    paint = mesh.color_attributes.new(name='Chisel',type='FLOAT_COLOR',domain='POINT')
    rgba = np.column_stack([tint,np.ones(len(tint))]).astype(np.float32)
    paint.data.foreach_set('color',rgba.ravel())
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    path = ART/(name+'.glb')
    painted_glb(obj,path)
    stats = inspect(path,{'primary_lobes':len(SCULPT[name])})
    assert stats['triangles']==2*len(faces)<=limit and stats['primitives']==1
    assert all(v[0]>=a and v[1]<=b for v,a,b in zip(stats['bounds'],lo-.01,hi+.01))
    stats.update(vertices=len(points),grid_m=step,euler=2,
                 colour_low=tint.min(axis=0).tolist(),colour_high=tint.max(axis=0).tolist())
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/(name+'.blend')))=={'FINISHED'}
    return stats


def main():
    QA.mkdir(exist_ok=True,parents=True)
    ART.mkdir(exist_ok=True,parents=True)
    audit = {name:model(name) for name in SIZES}
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf8')
    print('PASS whale clouds',{k:v['triangles'] for k,v in audit.items()},flush=True)


if __name__=='__main__':
    main()
