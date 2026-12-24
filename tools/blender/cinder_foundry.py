"""Twin-smelter works, a Z-axis overshot wheel and two lava sluices for Lava Kingdom.

Blender 4.5 -b --factory-startup -t 1 -P tools/blender/cinder_foundry.py
The building faces Godot +Z. Install turbine.glb at (0,46,10), rotating on Z.
"""
import sys
from math import sin, cos, pi, tau, hypot
from pathlib import Path

import bpy

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from cinder_fortress import (
    Frame, facet, lancet, POINTS, FACES, TINTS, OUT,
    INK, NIGHT, SHALE, SLATE, ASH, CUT, CLARET,
    BRASS, COPPER, GOLD, EDGE, PANE, FIRE,
)


class Radial(Frame):
    """Rotate a profile in the elevation plane. Positive local y points to the rim."""
    def __init__(self, f, angle):
        self.frame, self.c, self.s = f, cos(angle), sin(angle)

    def vertex(self, x, y, z):
        return self.frame.vertex(x*self.c+y*self.s, y*self.c-x*self.s, z)


def band(f, inner, outer, back, face, color, segments=48, arch=False):
    # A closed cross-section makes deep rings readable even edge-on.
    count = segments+1 if arch else segments
    rows = []
    for i in range(count):
        a = pi*(i/segments-.5) if arch else tau*i/segments
        p = Radial(f,a)
        rows.append([p.vertex(0,r,z) for r,z in ((inner,back),(outer,back),
                                                 (outer,face),(inner,face))])
    if arch:
        facet(rows[0][::-1],BRASS)
        facet(rows[-1],BRASS)
    for i in range(segments):
        a,b = rows[i],rows[(i+1)%count]
        paint = color[i%len(color)] if isinstance(color,tuple) else color
        for j,c in enumerate((paint,paint,paint,BRASS if paint==GOLD else paint)):
            k=(j+1)%4
            facet([a[j],a[k],b[k],b[j]],c)


def disk(f, r, back, front, color, n=24, rim=None):
    f.panel([(r*sin(i*tau/n),r*cos(i*tau/n)) for i in range(n)],back,front,color,rim)


def paddle_inlay(f, start, end, w, color):
    # Gripping bands wrap across the bucket, visible from upstream.
    def corners(height):
        return [f.vertex(u,34.71-.078*u+height,z) for u,z in [
                (-w,start),(-w,end),(w,end),(w,start)]]
    a,b=corners(-.14),corners(.11)
    f.connect(a,b,BRASS)
    facet(a[::-1],NIGHT)
    facet(b,color)


def turbine(f):
    # Bearing housing and two interlocked, openwork copper rims.
    disk(f,6.85,-5,2.44,NIGHT,24,COPPER)
    band(f,6.12,8.27,-3.63,2.68,BRASS,32)
    band(f,7.64,8.32,2.57,3.08,GOLD,32)
    band(f,26.7,30.35,-3.68,3.68,(NIGHT,SHALE))
    band(f,26.03,27.52,-3.98,3.98,COPPER)
    band(f,26.35,26.87,3.86,4.14,EDGE)
    band(f,29.9,30.96,-4.08,4.08,GOLD)
    band(f,27.68,29.79,3.61,3.87,BRASS)
    band(f,28.17,29.09,3.71,3.99,(NIGHT,CLARET))
    band(f,14.37,15.16,-2.61,2.61,BRASS,32)
    band(f,14.53,14.91,2.51,2.93,EDGE,32)
    for i in range(8):
        ray=Radial(f,i*tau/8)
        # Raised fluting on the load-bearing spoke, splayed feet against the rim.
        ray.panel([(-2.61,6.3),(-1.26,15.3),(-3.94,20.8),(-1.13,25.46),
                   (-3.44,27.65),(3.44,27.65),(1.13,25.46),(3.94,20.8),
                   (1.26,15.3),(2.61,6.3)],-2.84,2.84,NIGHT,COPPER,.08)
        ray.panel([(-1.4,7),(-.64,15.6),(-3.44,20.8),(0,26.27),
                   (3.44,20.8),(.64,15.6),(1.4,7)],2.67,3.13,COPPER,GOLD,.14)
        ray.diamond(0,20.8,2.62,4.18,3.04,3.46,INK,EDGE)
        ray.diamond(0,20.8,1.67,2.82,3.32,3.72,FIRE)
        ray.diamond(0,20.8,.69,1.67,3.61,3.94,PANE)
        for sign in (-1,1):
            # Fan tracery, tapering towards a gap that shows the fire chamber.
            ray.panel([(sign*x,y) for x,y in [(1,11.25),(2.04,11.7),(7.74,21.79),
                                                (8.19,26.94),(6.69,25.39),(6.41,21.88)]],
                      -1.55,1.67,BRASS,GOLD,.09)
            ray.stripe((sign*3.2,19.95),(sign*7.82,24.83),.54,1.51,COPPER,3.21)
        ray.diamond(0,11.12,1.26,3.23,3.08,3.55,PANE,GOLD)
        ray.diamond(0,28.43,2.33,1.76,3.85,4.24,GOLD,EDGE)
        ray.diamond(0,28.43,1.28,1.05,4.15,4.43,FIRE)
        short=Radial(f,(i+.5)*tau/8)
        short.panel([(-1.24,7),(-2.25,11),(0,18.25),(2.25,11),(1.24,7)],
                    -.87,1.31,COPPER,GOLD,.16)
        short.diamond(0,11.39,1.44,3.67,1.2,1.95,FIRE)
        short.diamond(0,11.36,.56,2.34,1.78,2.28,PANE)
        short.diamond(0,26.46,2.42,4.55,1.12,3.87,NIGHT,COPPER)
        short.diamond(0,26.28,1.51,3.13,3.64,4.21,GOLD)
        short.diamond(0,26.38,.62,1.89,4.13,4.48,PANE)
    for i in range(24):
        blade=Radial(f,i*tau/24)
        # Raked iron buckets, curled into a lip over a recessed orange scoop.
        blade.panel([(-1.64,30.46),(-2.65,33.72),(-1.83,34.72),
                     (1.78,34.39),(2.91,32.8),(1.98,30.36)],-4.14,4.14,
                    SHALE if i%2 else NIGHT,BRASS,.15)
        blade.panel([(-2.62,33.62),(-1.99,34.87),(1.95,34.56),(2.82,33.04)],
                    -4.49,4.49,COPPER,EDGE,.16)
        paddle_inlay(blade,-4.49,-3.37,1.03,GOLD)
        paddle_inlay(blade,-2.92,2.92,.74,PANE if i%3==0 else FIRE)
        paddle_inlay(blade,3.37,4.49,1.03,GOLD)
        blade.diamond(0,32.1,1.29,1.14,4.08,4.59,GOLD)
        blade.diamond(0,32.1,.73,.76,4.41,4.72,FIRE if i%3 else PANE)
        if i%3:
            blade.diamond(0,28.62,.94,.76,3.93,4.18,COPPER)
            blade.diamond(0,28.62,.47,.42,4.06,4.32,PANE)
    # Glass heart under a serrated setting. The back face meets the fixed axle.
    disk(f,6.97,2.32,3.13,CLARET,16,GOLD)
    band(f,5.36,6.33,3.05,3.51,EDGE,32)
    for i in range(16):
        tooth=Radial(f,tau*i/16)
        tooth.panel([(-.75,5.16),(-.94,6.51),(0,8.97),(.94,6.51),(.75,5.16)],
                    3.0,3.68,GOLD if i%2 else FIRE)
    disk(f,5.45,3.12,3.93,NIGHT,16,COPPER)
    disk(f,4.71,3.83,4.31,FIRE,16)
    disk(f,3.48,4.24,4.66,PANE,8)
    f.diamond(0,0,2.59,3.37,4.57,4.85,FIRE)
    f.diamond(0,0,1.51,2.54,4.75,5,PANE)


def chimney(f):
    # A faceted black stack girdled by the two molten reservoirs.
    f.tower(8,(-17,10.51),[(3.14,10.5,(SHALE,NIGHT)),(4.51,10.2,SLATE),
            (5,10.41,COPPER),(5.61,10.57,GOLD),(7.43,9.25,ASH),
            (28.11,9.19,(SHALE,SLATE)),(30,9.7,NIGHT),(31.48,9.82,SLATE),
            (32.13,9.98,GOLD),(32.85,10.12,BRASS),(35.12,8.73,SLATE),
            (57.62,8.44,(NIGHT,SHALE)),(59,9,ASH),(60.14,9.22,COPPER),
            (60.98,9.33,GOLD),(63.18,8.35,SHALE),(79,7.78,(SHALE,NIGHT)),
            (80.45,8.49,BRASS),(81.12,8.67,EDGE),(84.34,9.4,SLATE),
            (85.42,9.73,BRASS),(86.28,9.88,GOLD),(88.98,9.77,NIGHT),
            (89.43,9.81,COPPER),(90.34,8.95,ASH),(90.42,7.24,INK),
            (90.65,6.94,FIRE)])
    for i in range(8):
        bay=f.child(yaw=i*tau/8)
        lancet(bay,0,11.3,1.33,13.54,8.57,FIRE,True)
        lancet(bay,0,39.93,1.08,15.62,8.1,PANE,True)
        for k in (-1,1):
            lancet(bay,k*2.14,40.5,.39,10.62,8.16,FIRE)
        bay.diamond(0,71.45,2.31,7.25,7.06,7.74,CLARET,BRASS)
        bay.diamond(0,71.45,1.38,5.38,7.56,8.13,GOLD)
        bay.diamond(0,71.45,.84,3.96,8.06,8.48,FIRE)
        bay.diamond(0,87.61,1.97,1.77,8.97,9.4,BRASS,EDGE)
        bay.diamond(0,87.61,1.22,1.06,9.24,9.73,PANE)
        rib=f.child(yaw=(i+.5)*tau/8).child(z=8.88)
        rib.tower(5,(-16,2.12),[(5.36,2.16,SLATE),(6.27,2.27,BRASS),
                  (9.22,1.76,ASH),(28.46,1.38,(SHALE,SLATE)),
                  (31.36,1.86,BRASS),(33,1.7,COPPER),(40.88,1.19,SLATE),
                  (57.76,.71,ASH),(62.25,.91,GOLD),(68,.05,SHALE)])
        # Rising tongues spread outwards, then curl back into the furnace.
        horn=bay.child(z=6.14,yaw=-pi/2)
        top=109.5 if i%2 else 101.5
        horn.panel([(-2.8,89.3),(3.23,88.2),(4.36,94.68),(3.37,98.55),
                    (4.43,top),(.45,top-4.47),(-1.61,95.96)],
                   -1.68,1.68,NIGHT,COPPER,.1)
        horn.panel([(-1.19,91.43),(2.3,91.2),(3.08,95.1),(2.6,97.71),
                    (3.28,top-1.85),(.49,top-4.21)],1.52,2.01,GOLD,EDGE)
        # Raised flame along the outer fold of each wing. The angular rib
        # changes depth with the profile to catch the light at grazing angles.
        for side in (-1,1):
            for y0,y1,z0,z1,w0,w1 in [(88.46,94.68,9.13,10.7,1.6,1.15),
                                        (94.68,98.55,10.7,9.68,1.15,.88),
                                        (98.55,top,9.68,10.77,.88,.04)]:
                points = [bay.vertex(side*w0,y0,z0), bay.vertex(side*w1,y1,z1),
                          bay.vertex(0,y1,z1+.26), bay.vertex(0,y0,z0+.26)]
                facet(points if side>0 else points[::-1],GOLD if side>0 else COPPER)
        bay.panel([(-1.76,89.16),(-1.06,94.88),(0,top-5.82),
                   (.89,95.36),(1.59,89.3)],5.51,6.23,FIRE)
    f.tower(8,(86,5.43),[(92.68,5.04,FIRE),(99.16,3.45,PANE),
                         (107,1.03,FIRE),(112.85,.07,GOLD)])


def sluice(f):
    # Hot channel is ten metres wide, open from the glass weir to the outer lip.
    f.panel([(-10.5,-17),(10.5,-17),(10.5,65),(7.66,73.84),(0,84.12),
             (-7.66,73.84),(-10.5,65)],-23,-5.25,SHALE,SLATE,.038)
    f.panel([(-8.06,2.2),(8.06,2.2),(8.06,64.07),(-8.06,64.07)],-6,-4.42,
            INK,BRASS,.06)
    # Bracket under the forward end of the spout.
    f.panel([(-4.75,63),(-4.1,56.5),(0,52.25),(4.1,56.5),(4.75,63)],
            -5.54,1.04,NIGHT,COPPER,.1)
    f.diamond(0,58.53,2.27,4.38,.99,1.61,GOLD,EDGE)
    f.diamond(0,58.53,1.44,2.63,1.43,1.91,FIRE)
    f.panel([(-7.16,66),(7.16,66),(7.16,71.87),(0,79.98),(-7.16,71.87)],
            -5.53,-3.72,INK,GOLD,.12)
    f.panel([(-5,65.8),(5,65.8),(5,71.26),(0,77.23),(-5,71.26)],-4,-3.2,FIRE)
    f.panel([(-3.43,65.8),(3.43,65.8),(3.43,70),(0,74.77),(-3.43,70)],
            -3.4,-2.96,PANE)
    f.panel([(-6.32,62.32),(6.32,62.32),(7.31,65.74),(-7.31,65.74)],
            -6,2.81,COPPER,GOLD,.099)
    f.panel([(-5,65.55),(5,65.55),(5,66),(-5,66)],-4,4,FIRE)
    for s in (-1,1):
        cheek=f.child(x=6.22*s)
        cheek.panel([(-1.09,64.24),(1.09,64.24),(1.09,69.5),
                     (0,71.46),(-1.09,69.5)],-5,3.7,NIGHT,BRASS,.23)
        cheek.diamond(0,67.22,.71,2.38,3.32,3.98,GOLD)
        # Recesses within each flanking spillway.
        post=f.child(x=8.11*s,z=-4)
        post.tower(6,(-17,2.29),[(4.71,2.34,SLATE),(5.38,2.4,COPPER),
                   (7.4,1.69,SHALE),(34,1.49,SLATE),(36.1,1.74,GOLD),
                   (59.41,1.28,SHALE),(64.21,1.51,BRASS),(66,1.58,GOLD),
                   (72.11,1.04,(SLATE,SHALE)),(82.8,.15,CLARET),(85,.05,GOLD)])
        # Two armatures flank the descending lava ribbon without crossing it.
        for y in (12,26,40,54):
            post.tower(6,(y,1.81),[(y+.42,1.96,BRASS),(y+.87,1.97,GOLD),
                        (y+1.16,1.78,COPPER)])
            post.diamond(0,y+.61,.85,2.31,1.1,2.16,COPPER)
            post.diamond(0,y+.61,.52,1.43,2.08,2.41,PANE)
        for y in (13,27,41):
            lancet(f,5.52*s,y,.75,8.64,-4.32,FIRE)
        f.stripe((s*6,74.13),(0,81.18),.81,-3.84,COPPER,1.75)
    f.diamond(0,80,1.83,2.71,-5.92,-2.86,GOLD)
    f.diamond(0,80,1.12,1.58,-3,-2.49,PANE)


def foundry(f):
    roof=[(44*sin(j*pi/40),46+44*cos(j*pi/40)) for j in range(-20,21)]
    f.panel([(-44,-17),(44,-17),*reversed(roof)],-25,-9.31,SHALE)
    # Stepped enclosing ring cut into the masonry. The open wheel passes in
    # front of a dark inner wall so individual blades are legible from afar.
    chamber=f.child(y=46)
    disk(chamber,35.93,-9.75,-8.42,INK,48)
    disk(chamber,27.95,-8.61,-7.91,NIGHT,48)
    band(chamber,34.56,36.5,-9.73,-6.69,BRASS)
    band(chamber,35.46,36.12,-6.82,-5.75,FIRE)
    band(chamber,36.42,40.22,-9.86,-5.46,(SLATE,SHALE))
    band(chamber,39.14,40.47,-6.25,-4.61,COPPER)
    band(chamber,40.23,43.88,-14.31,-6.48,(NIGHT,SHALE),32,True)
    band(chamber,43.65,44.94,-16.14,-5.5,GOLD,32,True)
    band(chamber,44.21,45.48,-13.73,-5.91,BRASS,32,True)
    for i in range(32):
        wall=Radial(chamber,i*tau/32)
        wall.diamond(0,37.9,1.81,1.21,-6.08,-5.04,COPPER,GOLD)
        wall.diamond(0,37.9,1.07,.63,-5.22,-4.74,FIRE if i%2 else PANE)
        if not i%2:
            wall.stripe((0,7),(0,34.71),1.71,-7.43,SHALE,1.24)
            wall.diamond(0,18.32,2.18,5.14,-8.08,-7.05,CLARET)
    # Fixed bearing ends exactly at the rear face of the rotating hub (local Z=-5).
    disk(chamber,10.57,-8.73,-4.22,SLATE,16,ASH)
    disk(chamber,8.85,-4.99,-1.2,BRASS,24,GOLD)
    disk(chamber,4.53,-1.8,5,SHALE)
    # Radial stone ribs with narrow bronze reveals along the face.
    for i in range(-8,9):
        rib=Radial(chamber,i*pi/18)
        tip=49.54+(1-abs(i)%2)*2.65
        rib.panel([(-1.92,41.38),(-2.03,45.48),(0,tip),(2.03,45.48),(1.92,41.38)],
                  -14.53,-4.43,SHALE,ASH)
        rib.diamond(0,44.83,1.22,3.17,-4.77,-3.9,COPPER)
        rib.diamond(0,44.83,.69,1.93,-4.12,-3.54,GOLD)
    # Hearth wickets and vents recessed below the central wheel.
    f.panel([(-42,-17),(42,-17),(42,2.71),(-42,2.71)],-23,-1.71,NIGHT,ASH,.061)
    f.stripe((-42,2.66),(42,2.66),.92,-1.21,COPPER,1.27)
    # Heat escapes through the grating beneath the wheel and up the flues.
    for i in range(-7,8):
        x=2.77*i
        h=4.7+.012*x*x
        f.panel([(x-1.11,1.12),(x+1.11,1.12),(x+1.13,h+1.08),
                 (x,h+2.32),(x-1.13,h+1.08)],-9.56,-1.92,SHALE,BRASS)
        lancet(f,x,3.19,.55,h-2.09,-1.79,PANE if i%3==0 else FIRE)
    for side in (-1,1):
        chimney(f.child(62.73*side,0,-12.71))
        sluice(f.child(x=47*side))
        f.panel([(side*x,y) for x,y in [(21,1.84),(40,1.84),(40,41.39),
                                         (36,29.43),(30,18.31),(21,11.32)]],
                -10,-3.74,SHALE,CUT,.073)
        for x,h in [(24,7),(28,10),(32,14),(36,20)]:
            lancet(f,x*side,4.61,1.07,h,-3.45,FIRE,True)
        # Ornaments at the ridge, aligned with both chimney finials.
        for i in range(3):
            x=side*(9.15+i*8.34)
            guard=f.child(x,83-i*2.51,-16.56)
            guard.tower(6,(-6,3.75),[(3.7,3.16,NIGHT),(5.08,3.71,BRASS),
                  (5.84,3.62,GOLD),(9.1,3.03,(SHALE,NIGHT)),
                  (10.33,2.63,COPPER),(21.46-i*1.75,.36,CLARET),
                  (23.43-i*1.75,.05,GOLD)])
            for j in range(6):
                lancet(guard.child(yaw=j*tau/6),0,6,.59,2.84,2.89,PANE)
    f.panel([(-4.96,85.11),(-5.74,92.22),(0,107.39),(5.74,92.22),(4.96,85.11)],
            -22.45,-4.61,NIGHT,COPPER,.108)
    # Two high bronze wings support the crest above the wheel.
    for sign in (-1,1):
        for i in range(3):
            x,y=5.46+3.45*i,92.96-2.68*i
            f.panel([(sign*x,y-5.2),(sign*(x+3.6),y-2.35),(sign*(x+6.3),y+7.5),
                     (sign*x,y+2.62)],-12.31,-6.41,CLARET,GOLD,.12)
            f.diamond(sign*(x+1.29),y,1.17,2.41,-6.58,-6.09,COPPER,EDGE)
        side=f.child(yaw=sign*pi/2)
        # The steeply sloped central crest narrows towards the top.
        for w,y0,y1,d,color in [(7.2,92,105.56,.14,BRASS),
                                (6.42,92.44,104.85,.29,CLARET),
                                (4.16,93.24,102.56,.42,GOLD),
                                (2.65,94.13,101.6,.55,FIRE)]:
            def blade(offset):
                return [side.vertex(13.66*sign+x,y,5.74-.3784*(y-92.22)+offset)
                        for x,y in [(-w,y0),(w,y0),(0,y1)]]
            a,b=blade(-.27),blade(d)
            side.connect(a,b,BRASS)
            facet(a[::-1],INK)
            facet(b,color)
    f.diamond(0,94.62,4.06,10.44,-4.92,-3.16,GOLD)
    f.diamond(0,94.62,2.94,7.44,-3.61,-2.38,FIRE)
    f.diamond(0,94.62,1.62,5.08,-2.51,-1.81,PANE)


def export(model):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    POINTS.clear()
    FACES.clear()
    TINTS.clear()
    model(Frame())
    name=model.__name__
    geo=bpy.data.meshes.new('Smelter '+name)
    geo.from_pydata(POINTS,[],FACES)
    geo.update()
    assert not geo.validate(verbose=True)
    obj=bpy.data.objects.new('Smelter '+name.title(),geo)
    bpy.context.collection.objects.link(obj)
    # Metal on the wheel catches more skylight than the masonry. Its vertex
    # tints are orientation-independent so the wheel can turn without baked shadows.
    wheel=model is turbine
    for label,rough,metal,glow in [
            ('Cast iron',.57 if wheel else .84,.32 if wheel else .05,None),
            ('Hammered brass',.31,.43,None), ('Melt',.44,.14,(1,.119,.008)),
            ('Fire heart',.22,.14,(1,.44,.062))]:
        mat=bpy.data.materials.new(label)
        mat.use_nodes=True
        mat.use_backface_culling=True
        tree=mat.node_tree
        bs=tree.nodes['Principled BSDF']
        bs.inputs['Roughness'].default_value=rough
        bs.inputs['Metallic'].default_value=metal
        if glow:
            bs.inputs['Emission Color'].default_value=(*glow,1)
            bs.inputs['Emission Strength'].default_value=2.1 if wheel else 1.51
        paint=tree.nodes.new('ShaderNodeVertexColor')
        paint.layer_name='Tint'
        tree.links.new(paint.outputs['Color'],bs.inputs['Base Color'])
        geo.materials.append(mat)
    attr=geo.color_attributes.new(name='Tint',type='BYTE_COLOR',domain='CORNER')
    for face,code in zip(geo.polygons,TINTS):
        if code in (COPPER,BRASS,GOLD,EDGE):
            face.material_index=1
        elif code in (FIRE,PANE):
            face.material_index=2 if code==FIRE else 3
        value=.929+.071*sin(face.index*171.433)
        rgb=[v*value/255 for v in bytes.fromhex(code)]
        for i in face.loop_indices:
            attr.data[i].color_srgb=(*rgb,1)
    geo.calc_loop_triangles()
    count=len(geo.loop_triangles)
    for triangle in geo.loop_triangles:
        assert triangle.area>1e-7
        assert triangle.normal.dot(geo.polygons[triangle.polygon_index].normal)>0
    xs,ys,zs=zip(*[(x,h,-depth) for x,depth,h in POINTS])
    bounds=[(round(min(a),3),round(max(a),3)) for a in (xs,ys,zs)]
    print(f'FORTRESS {name}: {count} tris, Godot bounds {bounds}',flush=True)
    if wheel:
        r=max(map(hypot,xs,ys))
        print(f'FORTRESS turbine swept radius {r:.3f}',flush=True)
        assert r<=35.2 and min(zs)==-5 and max(zs)==5
    else:
        assert max(map(abs,xs))<=74 and min(ys)==-17 and max(ys)<=114
        assert min(zs)>=-25 and max(zs)==5
        for x,y,z in zip(xs,ys,zs):
            if z>4:
                assert hypot(x,y-46)<4.54
            elif z>3:
                assert abs(abs(x)-47)<7.5 and (y>=65.55 or abs(abs(x)-47)>5)
    OUT.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',
                                      export_yup=True,export_cameras=False,export_lights=False)
    assert result=={'FINISHED'}
    return count


if __name__=='__main__':
    total=export(foundry)+export(turbine)
    assert total<=45000
