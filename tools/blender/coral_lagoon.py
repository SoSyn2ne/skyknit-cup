"""Sculpt the limestone terraces and distant volcanic rim of the Pearl Sea."""
from math import sin, cos, tau
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from fjord_ravens import ROOT, Carving, blend, tone, material
from tour_paint import painted_glb

ART = ROOT / 'godot/art/coral'
extent = (ROOT / 'godot/regions/coral/coast.gd').read_text(encoding='utf8')
headlands = [list(map(int, row.split(','))) for row in re.findall(r'\[(-?\d+,-?\d+,\d+,\d+,\d+)\]', extent)]
assert len(headlands) > 40

def headland(g, index, rock):
    x,z,w,d,h = rock
    n = 15 + index % 6
    angle = index * 1.48
    tilt = .071 * sin(angle)
    # The wave-cut notch is cooler than the dry ledges. Alternating ledges
    # and shear faces break up the high cliffs on a steep banking turn.
    rings = []
    profile = [(-.32, 1.04), (0, .996), (.071, .934), (.20, .97), (.256, .899),
               (.53, .852), (.59, .761), (.938, .748), (.99, .706), (1., .665)]
    for j, (level,rad) in enumerate(profile):
        row = []
        for i in range(n):
            a = tau*i/n
            rim = 1. + .11*sin(3*a+angle) + .084*sin(5*a-angle) + .061*cos(8*a+1.1*angle)
            r = rim*rad + .017*sin(j*1.43 + a*3)
            u = r*cos(a) + tilt*level
            v = r*sin(a) + .078*level*cos(angle*1.83)
            y = h*level
            if 1<j<8:
                y += h*(.034*sin(3*a+angle)+.024*cos(a*6+level))
            row.append(Vector((x+w*u,y,z+d*v)))
        rings.append(row)
    def paint(j,i,p):
        palette = ['08364d','157e8b','28587b','303c62','525d85','3f4e79',
                   '56648c','627da0','8cb5b8','5bbcb3']
        moss = blend('63ada2','9cd9ac',.5+.44*cos(i+angle)) if j==9 else palette[j]
        return tone(moss,.9+.09*sin(4.24*i+angle)+.145*cos(i*1.334+.48*j)+.09*sin(p.y*.64))
    g.piece(rings,paint,0,'Undercut cliff')
    for i in range(1,n,2):
        a = tau*i/n
        cx,cz = x+w*.853*cos(a),z+d*.853*sin(a)
        h1 = (.38+.66*(.5+.5*sin(a*3+angle)))*h
        cw,cd = w*(.166+.063*cos(i+angle)),d*.175
        dx,dz = -.087*w*cos(a),-.087*d*sin(a)
        g.tiers([(cx,-8,cz,cw*1.29,cd*1.28),(cx,3.,cz,cw,cd),
                 (cx+dx*.6,h1*.49,cz+dz*.6,cw*.91,cd*.87),
                 (cx+dx,h1*.93,cz+dz,cw*.87,cd*.8),(cx+dx,h1,cz+dz,cw*.7,cd*.64)],
                7,['164459','18384a','26395f','3c5577','6eb69d'],0,rough=.18,phase=angle)
        # Ragged joints stagger the ledges and break the cap into fragments.
        for side in (-1,1):
            u,v=cx+side*cw*.7*sin(a),cz-side*cd*.7*cos(a)
            top=h1*(.49+.38*sin(i*1.4+side*3.28)**2)
            g.tiers([(u,-5,v,cw*.78,cd*.76),(u,top*.17,v,cw*.57,cd*.53),
                     (u+dx*.4,top*.92,v+dz*.44,cw*.41,cd*.44),
                     (u+dx*.4,top,v+dz*.44,cw*.34,cd*.35)],
                    5,['125766','1f4568','435780','789caa'],0,rough=.19,phase=-angle)
    # Small eroded needles shelter low green crowns, leaving the centre
    # of each platform open to the individually placed buildings.
    for j in range(7):
        a=angle+.48*j
        px,pz=x+w*.51*cos(a),z+d*.48*sin(a)
        r=min(w,d)*(.047+.066*sin(2.2*j+angle)**2)
        dh=r*(.71+1.7*sin(1.83*j+angle)**2)
        g.tiers([(px,h-3,pz,r*1.24,r),(px,h+.31*dh,pz,r,r*.87),
                 (px-.22*r,h+dh,pz+.18*r,r*.28,r*.43)],6,
                ['155366','128a81','8dceaf'],0,rough=.19,phase=a)

def horizon(g):
    # The distant chain has distinct low passes and a high, eroded spine.
    for bearing, span, distance, height in [(0,1.26,1390,382),(1.25,1.42,1620,577),
            (2.65,1.60,1580,405),(4.14,1.16,1740,632),(5.27,1.02,1580,427)]:
        for k in range(14):
            a=bearing+span*k/14.
            t=distance*(.94+.046*cos(5.8*a)+.056*sin(k*3.48))
            x,z=183+t*cos(a),-506+t*sin(a)
            h=height*(.13+.87*sin(4.2*a+.21*sin(k))**2)*(.61+.41*cos(k*2.36)**2)
            w,d=143+76*cos(k*2.19)**2,142+41*sin(a*7.46)
            g.tiers([(x,-35,z,w,d),(x+17,h*.25,z,w*.77,d*.74),
                     (x+43,h*.56,z-6,w*.36,d*.38),(x+39,h*.92,z-18,w*.172,d*.16),
                     (x+47,h,z-28,w*.075,d*.09)],9,
                    ['1d4067','213c66','30598a','526895','6facb7'],0,rough=.41,phase=a)

def tides():
    # One linear texture. Red encodes the seabed in world space. The two
    # seamless channels share UVs for caustic ribbons and cumulus clouds.
    n=512
    z,x=np.mgrid[n-1:-1:-1,0:n].astype('float32')/n
    depth=np.full_like(x,220.)
    for cx,cz,w,d,_ in headlands:
        delta=np.hypot((x*1800-720-cx)/w,(z*1800-1340-cz)/d)
        depth=np.minimum(depth,(delta-.93)*min(w,d))
    seed=np.random.default_rng(791)
    def field(cells):
        values=seed.uniform(-.5,.5,(cells,cells)).astype('float32')
        i,j=(x*cells).astype(int),(z*cells).astype(int)
        u=x*cells-i
        v=z*cells-j
        u=u*u*(3.-2.*u)
        v=v*v*(3.-2.*v)
        a=values[i,j]*(1-u)+values[(i+1)%cells,j]*u
        b=values[i,(j+1)%cells]*(1-u)+values[(i+1)%cells,(j+1)%cells]*u
        return a+(b-a)*v
    mist=.5+.74*field(5)+.42*field(10)+.23*field(20)+.12*field(40)+.045*field(80)
    warp=field(7)*.12+field(17)*.034
    u=tau*(x+warp*.5)
    v=tau*(z+warp*.42)
    light=np.zeros_like(x)
    for p,q,r in [(5,3,7),(4,-7,2),(-6,-2,3)]:
        wave=np.sin(u*p+q*v+1.43*np.cos(v*r+u))
        light+=np.exp(-wave**2*14.)*.56
    shoal=np.exp(-np.maximum(0.,depth+15*field(22))/50)
    image=bpy.data.images.new('Coral caustics',width=n,height=n,alpha=False)
    image.colorspace_settings.name='Non-Color'
    image.pixels.foreach_set(np.clip(np.stack((shoal,light,mist,np.ones_like(x)),axis=2),0.,1.).astype('float32').ravel())
    image.filepath_raw=str(ART/'tides.png')
    image.file_format='PNG'
    image.save()

def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Each of the six coastal regions has tight bounds for camera culling.
    # The remote islands need no shadow caster in the local sun atlas.
    shores=[Carving('Limestone %d' % i) for i in range(7)]
    for i,entry in enumerate(headlands):
        x,z=entry[:2]
        cell=int(x>208)+2*(int(z>-699)+int(z>-166))
        headland(shores[cell],i,entry)
    horizon(shores[-1])
    budget=0
    for j,g in enumerate(shores):
        obj=g.finish([material('Sea glass limestone',.86)],release_geometry=True)
        bpy.context.view_layer.update()
        obj.data.calc_loop_triangles()
        assert all(t.area > .00001 for t in obj.data.loop_triangles)
        budget+=len(obj.data.loop_triangles)
        painted_glb(obj,ART/('coast.glb' if not j else 'coast-%d.glb' % j))
    assert budget<90000
    print('Sculpted',len(headlands),'islands',budget,'triangles')
    tides()

export()
