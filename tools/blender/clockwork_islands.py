"""The hanging terraces of the sunset city and its light field above the clouds."""
import re
import sys
from math import cos, sin, tau
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
from mathutils import Vector
from fjord_ravens import ROOT, Carving, blend, tone, material
from tour_paint import painted_glb

ART = ROOT / 'godot/art/clockwork'
survey = (ROOT / 'godot/regions/clockwork/terraces.gd').read_text(encoding='utf8')
islands = [list(map(int,row.split(','))) for row in re.findall(r'\[(-?\d+,-?\d+,\d+,\d+,\d+,\d+)\]', survey)]
assert len(islands)==54


def terrace(g, j, site):
    x,z,w,d,y,h=site
    angle=j*1.331
    n=16+j%5
    # Four outcrops in each shelf taper into offset keels. Cut warm exposed
    # edges through the purple schist, then dress the rim with hanging gardens.
    for k in range(4):
        a=angle+.5*tau*k/2
        rx,rz=w*(.32+.09*cos(a*4.8)),d*(.29+.12*sin(a*6.2))
        cx,cz=x+w*.69*cos(a),z+d*.69*sin(a)
        jaw=h*(.41+.42*sin(a*7.31)**2)
        dx,dz=-.084*w*cos(a),-.112*d*sin(a)
        g.tiers([(cx+dx,y-jaw,cz+dz,.09*rx,.12*rz),
                 (cx+dx*.68,y-jaw*.62,cz+dz*.8,.55*rx,.64*rz),
                 (cx,y-jaw*.2,cz,rx,rz),
                 (cx,y-jaw*.12,cz,rx*.87,rz*.95),
                 (cx,y-.88,cz,rx*.69,rz*.61)],7,
                ['32233e','543764','724365','935c70','8c8750'],0,rough=.19,phase=a)
    profile=[(-1.,.053),(-.87,.222),(-.61,.37),(-.54,.455),(-.29,.71),(-.183,.932),
             (-.075,.978),(-.032,.96),(-.017,.952),(0.,.889)]
    palette=['211839','302146','36234f','664776','4b315d','402447','703a56','916372','465a28','908d43']
    rings=[]
    for k,(l,r) in enumerate(profile):
        row=[]
        for i in range(n):
            a=tau*i/n
            radius=r*(1.+(.107*sin(4*a+angle)+.107*cos(6*a-angle)+.058*cos(a*9.14+angle))*(1.+l*l))
            u=radius*cos(a)+.19*l*cos(angle)-.043*l*l
            v=radius*sin(a)-.18*l*sin(angle)
            level=l*h
            if k<8:level+=min(.021,abs(l)*.32)*h*cos(a*4.3+angle+k*.54)
            row.append(Vector((x+w*u,y+level,z+d*v)))
        rings.append(row)
    def paint(k,i,p):
        return tone(palette[k],.86+.14*sin(i*3.73+angle)+.2*cos(2.324*i-k*.48)+.09*sin(p.y*.38))
    g.piece(rings,paint,0,'Schist keel')
    # Buttresses of fractured basalt fan out under the masonry. These form
    # the fluted silhouette of the crags when seen against the horizon.
    for k in range(11):
        a=angle+tau*k/11
        crest=y-2.-.046*h*(1.+sin(a*4.19+.16*j))
        depth=(.27+.42*cos(k*5.58+j*2.43)**2)*h
        size=.093+.065*sin(k*1.62-j)**2
        dx,dz=w*cos(a),d*sin(a)
        g.tiers([(x+.58*dx,crest-depth,z+.54*dz,w*.023,d*.028),
                 (x+.78*dx,crest-depth*.49,z+.75*dz,w*size*.81,d*size*.87),
                 (x+.885*dx,crest-depth*.135,z+.898*dz,w*size*1.2,d*size),
                 (x+.88*dx,crest,z+.91*dz,w*size*.78,d*size*.85)],
                6,['34224c','4b2a53','986276','bc7a66' if k%4 else '63712d'],
                0,rough=.31,phase=a,detail='Pillar')
    g.tiers([(x,y-5.54,z,.86*w,.86*d),(x,y-1.65,z,.939*w,.939*d),
             (x,y-.32,z,.941*w,.941*d),(x,y+.014,z,.93*w,.93*d)],
            24,['543348','ba7863','ffdda0','957264'],0,detail='Cut stone cornice')
    for k in range(12):
        a=angle+tau*k/12
        u,v=cos(a),sin(a)
        r=min(w,d)*(.042+.039*cos(4.08*k+angle)**2)
        p=x+w*.924*u
        q=z+d*.924*v
        top=y+r*.72
        bottom=top-(1.6+.067*r)*r
        g.tiers([(p,bottom,q,.37*r,.46*r),(p,y,q,1.55*r,1.48*r),(p,top,q,.74*r,.62*r)],
                6,['1c2d31','425a28','b6c73a'],0,detail='Hanging moss',rough=.33,phase=a)
        if j<45 and k%3==1:
            for i in (0,1):
                length=r*(1.68+.95*cos(angle+k*.41)**2+i)
                px,pz=p+(i-.5)*v*r,q+(i-.5)*u*r
                g.tiers([(px,bottom-length*.45,pz,r*.07,r*.1),
                         (px,top-1.14*r,pz,.47*r,.48*r),(px,top-r*.58,pz,.24*r,.24*r)],
                        5,['314936','75912a','c4bc33'],0,detail='Trailing ivy',phase=a+i)

def weather():
    # Orthographic cloud relief, oblique sunlight, and atmospheric turbulence
    # share one tiled linear texture so the phone needs no volumetric pass.
    n=768
    v,u=np.mgrid[n-1:-1:-1,0:n].astype('float32')/n
    generator=np.random.default_rng(48371)
    def noise(x,y,cells):
        grid=generator.uniform(-.5,.5,(cells,cells)).astype('float32')
        i,j=np.floor(x*cells).astype(int),np.floor(y*cells).astype(int)
        a,b=x*cells-i,y*cells-j
        a,b=a*a*(3-2*a),b*b*(3-2*b)
        lo=grid[i%cells,j%cells]*(1-a)+grid[(i+1)%cells,j%cells]*a
        hi=grid[i%cells,(j+1)%cells]*(1-a)+grid[(i+1)%cells,(j+1)%cells]*a
        return (lo+(hi-lo)*b).astype('float32')
    warp=.043*noise(u,v,9)+.024*noise(u,v,17)+.007*noise(u,v,54)
    grain=sum(noise(u+warp,v-warp,8<<i)/1.72**i for i in range(6))
    def bubble(x,y,cells):
        offsets=generator.uniform(.08,.92,(cells,cells,3)).astype('float32')
        x,y=x*cells,y*cells
        i,j=np.floor(x).astype(int),np.floor(y).astype(int)
        m=np.full_like(x,-1.)
        for dx in range(-1,2):
            for dy in range(-1,2):
                ox,oy,r=offsets[(i+dx)%cells,(j+dy)%cells].transpose((2,0,1))
                dist=(x-i-dx-ox)**2+(y-j-dy-oy)**2
                m=np.maximum(m,.48+.51*r-dist*1.16)
        return np.sqrt(np.maximum(m,0.)).astype('float32')
    x=u+warp+grain*.019
    y=v+warp*.74+grain*.017
    surf=.43*noise(u,v,4)+.17*noise(u,v,8)+.13*grain
    surf+=.35*bubble(x,y,7)+.165*bubble(x,y,17)+.092*bubble(x,y,37)+.042*bubble(x,y,78)
    glow=np.zeros_like(x)
    for d in [1,3,7,16,39,73]:
        diff=surf-np.roll(surf,(d,-d),axis=(0,1))
        glow+=np.tanh(1.55*diff/(.013+d*.0049))
    image=bpy.data.images.new('Evensong',width=n,height=n,alpha=False)
    image.colorspace_settings.name='Non-Color'
    pixels=np.stack((.51+(surf-.44)*1.34,.5+glow*.089,.5+grain*.73,np.ones_like(x)),axis=2)
    image.pixels.foreach_set(np.clip(pixels,0.,1.).astype('float32').ravel())
    image.filepath_raw=str(ART/'evensong.png')
    image.file_format='PNG'
    image.save()


def shadow_volume():
    # One low-detail caster for the two sun cascades on a phone. Neither
    # the faceted terraces nor these barrel openings enter the colour pass.
    g=Carving('Evensong shadow')
    for x,z,w,d,y,h in islands:
        g.tiers([(x,y-h,z,.07*w,.07*d),(x,y-h*.2,z,.84*w,.84*d),
                 (x,y-2,z,.88*w,.88*d)],10,'222143',0,'Rock')

    def block(x,z,low,high,w,d):
        g.tiers([(x,low,z,w*1.4142,d*1.4142),(x,high,z,w*1.4142,d*1.4142)],
                4,'232449',0,'Pier',phase=tau/8)
    for side in (-1,1):
        block(90*side,-268,23,249,34,20)
        block(83*side,-268,236,301,15,15)
        block(439+65*side,-28,143,270,15,88)
        block(-225+44*side,-605,122,152,21,19)
    block(0,-268,218,306,70,20)
    block(0,-268,295,320,39,15)
    block(439,-28,273,289,70,87)
    block(439,-28,151,167,75,87)
    block(-225,-605,122,166,23,20)
    for z in [-637,-457]:
        block(-229,z,117,122,131,5)
        for i in range(6):block(-98-52.4*i,z,15,118,4,5)
    for x,sign in [(-360,-1),(-98,1)]:
        rims=[]
        for i in range(26):
            a=tau*i/50
            u,v=sign*sin(a),cos(a)
            rims.append([(x+u*r,h,-547+v*r) for r,h in [(85,117),(85,122),(95,122),(95,117)]])
            if i%5==0 and i not in (0,25):block(x+90*u,-547+90*v,15,118,4,4)
        g.piece(rims,'232449',0,'Curve')
    obj=g.finish([material('Silhouette',.9)],release_geometry=True)
    bpy.context.view_layer.update()
    obj.data.calc_loop_triangles()
    assert len(obj.data.loop_triangles)<4300 and all(t.area>.000001 for t in obj.data.loop_triangles)
    painted_glb(obj,ART/'shadow.glb')


def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ART.mkdir(parents=True,exist_ok=True)
    groups=[Carving('Bell rock %d'%i) for i in range(6)]
    for i,site in enumerate(islands):
        x,z=site[:2]
        cell=int(x>111)+2*(int(z>-442)+int(z>18))
        terrace(groups[cell],i,site)
    total=0
    for i,g in enumerate(groups):
        obj=g.finish([material('Setting sun',.89)],release_geometry=True)
        bpy.context.view_layer.update()
        obj.data.calc_loop_triangles()
        assert all(t.area>.000001 for t in obj.data.loop_triangles)
        total+=len(obj.data.loop_triangles)
        painted_glb(obj,ART/('ledge-%d.glb'%i))
    assert total<110000
    print('Hanging terraces',len(islands),total,'triangles')
    shadow_volume()
    weather()


export()
