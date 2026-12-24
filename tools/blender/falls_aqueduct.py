"""The swallow aqueduct. Sculpt in Godot metres with +Z facing the start.
Run via tools/world_tour_blender.ps1 -Model falls_aqueduct. No source assets.
"""
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random
import json
import struct
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy
import numpy as np
import frost_village as geom
from frost_village import Frame, face, join

QA = geom.ROOT / 'artifacts/grand-prix/world-tour/qa/falls_aqueduct'
ART = geom.ROOT / 'godot/art/falls'
rng = Random(710384)
STONE = ['E9BF93', 'F5D4AF', 'E4B087', 'FFD7AE', 'C89777', 'F0C89B']
DARK, SHADE, LIME, RIM, CREAM = '6F483D','A86B54','FFE3BA','F2BD85','FFF0CC'
BRONZE, GOLD, LEAF = '99502D','F5AB38','FFE08D'
NAVY, BLUE, COBALT, CYAN, SKY = '192650','11338F','1F50BC','029DAF','51DDD2'
RUST, FIRE, CORAL = '9E2A17','ED4E0D','FF8424'
MOSS = ['24421E','526D23','959F23','97B923','356A21']
ROSE = ['B5113E','E01C69','FF4072','FF8891']


def radial(x,y,r,a):
    return (x+r*cos(a), y+r*sin(a))


def quoins(f, left, right, y, h, depth, n, chip=.16):
    for i in range(n):
        s = (right-left)/n
        a, b = left+i*s+.03, left+(i+1)*s-.03
        c=chip*rng.uniform(.4,1.)
        f.prism([(a,y+c),(a+c,y),(b-c,y),(b,y+c),(b,y+h-c),(b-c,y+h),
                 (a+c,y+h),(a,y+h-c)], -depth, depth+rng.uniform(.02,.24), rng.choice(STONE),RIM)


def pier(f,x):
    # Broad chamfered cutwaters on the bottom foot. Upper scars mirror the
    # marks of the rock saws being hoisted up the structure.
    def section(h,w,d,nose):
        return [f.v(x+u,h,v) for u,v in [(w,-d+1.6),(w-1.7,-d),(0,-d-nose),
                                           (1.7-w,-d),(-w,1.6-d),(-w,d-1.6),
                                           (1.7-w,d),(0,d+nose),(w-1.7,d),(w,d-1.6)]]
    rim=section(-5.,11.75,13,4.7)
    face(rim[::-1], DARK)
    for y,w,d,nose,ink in [(6.,11.75,13,4.7,DARK),(12.,11.,12.,4.,SHADE),
                           (14.,11.3,12.5,4.,LIME),(21.,10.8,11.5,3.5,SHADE),
                           (52.,9.4,11.,3.8,STONE[4]),(53.7,9.75,11.4,3.8,LIME),
                           (56.2,9.,10.5,3.8,STONE[0]),(62.,8.8,10.,.94,STONE[0]),
                           (112.,7.,9.8,.4,STONE[1]),(124.,7.,9.8,.5,STONE[4]),
                           (126.,8.6,11.,.6,LIME),(129.,8.6,11.,.6,RIM)]:
        upper=section(y,w,d,nose)
        join(rim,upper,ink)
        rim=upper
    face(rim,LIME)
    for j in range(14):
        width=7.+(13-j)*.131
        y=62.+j*4.4
        f.box(x,y,0,width*2+.18,.34,20.21,rng.choice([SHADE,STONE[4]]))
    for side in [0,pi]:
        g=f.offset(x,0,0,side)
        for sign in (-1,1):
            g.prism([(4.15*sign,59.),(7.64*sign,59.),(6.72*sign,121.),
                     (4.11*sign,121.)],9.65,10.76,STONE[3],RIM)
            g.box(5.46*sign,119.,10.26,3.47,3.04,2.84,LIME)
            g.prism([(4.1*sign,119.),(7.5*sign,119.),(5.82*sign,113.)],
                    10.6,11.5,RIM)
        g.prism([(-3.15,108.),(-3.15,88.),(0,80.),(3.15,88.),(3.15,108.),(0,113.)],
                10.05,10.46,SHADE)
        g.prism([(-2.76,107.8),(-2.76,88.3),(0,81.2),(2.76,88.3),(2.76,107.8),(0,112.1)],
                10.35,10.62,BLUE)
        for i in range(5):
            y=86.2+4.95*i
            g.prism([(-1.85,y),(0,y-2.28),(1.85,y),(0,y+2.28)],10.57,10.72,CYAN if i%2 else GOLD)
    for high in [False,True]:
        w=5.65 if high else 7.
        d=8.25 if high else 10.
        sy=223. if high else 129.
        if high:
            f.box(x,201.,0,10.8,40.,16.16,STONE[0])
            for sign in (-1,1):
                f.box(x+sign*4.2,201.,0,1.9,41.,17.6,LIME)
            for i in range(11):
                y=184.+i*3.63
                f.box(x,y,0,10.98,.32,16.62,STONE[4])
        for y,extra,h,c in [(-6,.7,1.,LIME),(-4.9,.46,1.4,SHADE),
                            (-3.3,1.,1.72,RIM),(-1.45,1.6,1.94,CREAM)]:
            f.box(x,sy+y,0,2*(w+extra),h,2*(d+extra),c)
        f.box(x,sy-.23,0,2*w,.49,2*d,STONE[2])


def bird(g,x,y,z,size,tint):
    # Carved racing swallow, with two tips split into the blue field.
    for shape,d in [
          ([(-.62,-.09),(-.23,.19),(.13,.21),(.30,.29),(.54,.22),(.75,.08),
            (.51,.08),(.28,-.10),(-.11,-.18),(-.72,-.43),(-.4,-.14)],.00),
          ([(-.37,.02),(-.47,.25),(-.7,.71),(-.42,.64),(.06,.34),(.26,.10)],.06),
          ([(-.41,.01),(-.41,-.24),(-.63,-.74),(-.29,-.57),(.18,-.21),(.29,.07)],.10)]:
        g.prism([(x+u*size,y+v*size) for u,v in shape],z+d,z+d+.09,tint,LEAF)


def seal(g,r):
    # A radial arrangement of cobalt tesserae set in a raised brass ring.
    for rr,depth,c in [(1.12,.18,RIM),(1.04,.41,GOLD),(.96,.58,NAVY)]:
        g.prism([radial(0,0,rr*r,i*tau/24) for i in range(24)],-.08,depth,c,BRONZE)
    for i in range(20):
        a,b=(i+.04)*tau/20,(i+.96)*tau/20
        g.prism([radial(0,0,rr*r,t) for rr,t in [(.69,a),(.94,a),(.94,b),(.69,b)]],
                .56,.64,[SKY,CYAN,COBALT,BLUE][i%4])
    bird(g,0,0,.64,r*.87,CREAM)


def ring(f,x,y,r0,r1,a,b,depth,color,shade=SHADE):
    f.prism([radial(x,y,r0,a),radial(x,y,r1,a),radial(x,y,r1,b),radial(x,y,r0,b)],
            -depth,depth,color,shade)


def arch(f,x,step,high,broken,west):
    y = 223. if high else 129.
    width = 5.65 if high else 7.
    d = 8.25 if high else 10.
    roof = 253. if high else 166.
    r = step*.5-width
    # Broken arch: retain the east half (mirrored for the western wing).
    # The two arches fail at different keystones, retaining hanging bolsters.
    last = (11 if west else 8) if high else (8 if west else 12)
    count = last if broken else 19
    for i in range(count):
        a,b=pi*i/19, pi*(i+1)/19
        if broken and i+1==last: b-=.027
        pa,pb=radial(x,y,r+3.64,a),radial(x,y,r+3.64,b)
        shoulder = [(x+(step*.5-width)*cos(t),roof) for t in (b,a)]
        if broken and i+1==last:
            shoulder[0]=(shoulder[0][0]+.71,roof-1.52)
        f.prism([pa,pb,*shoulder],-d,d,rng.choice(STONE),STONE[4])
        key = i==9 and not broken
        aa,bb=a+.002,b-.002
        inner=r-(.92 if key else .0)
        outer=r+(4.31 if key else 3.32)
        # Massive vault stones are visible from the side on approach.
        ring(f,x,y,inner,outer,aa,bb,d+(1.18 if key else .47),
             RIM if key else rng.choice([CREAM,LIME,STONE[0],STONE[1]]),STONE[4])
        ring(f,x,y,r+3.23,r+4.05,aa,bb,d+.68,[BLUE,COBALT,CYAN][i%3],RIM)
        ring(f,x,y,r+4.04,r+4.5,aa,bb,d+.74,LIME)
        ring(f,x,y,inner-.12,inner+.51,aa,bb,d+.74,CREAM,RIM)
        if i%3==0:
            q=radial(x,y,r+1.72,(aa+bb)*.5)
            f.prism([radial(q[0],q[1],.53,j*tau/4) for j in range(4)],-d-.82,d+.82,GOLD)
    if broken:
        # A strand of stone still attached to the battered edge of the span.
        p=radial(x,y,r+2.,b-.07)
        for n in range(4 if west==high else 2):
            scale=2.1-n*.25
            px=p[0]+.62*n
            py=p[1]-n*2.15
            f.prism([(px-scale,py+.47),(px+.27,py+scale),(px+scale,py+.48),
                     (px-.29,py-scale*1.19)],-d*.85,d*.67,rng.choice(STONE),SHADE)
    # Internal ashlar lines are carved into the curved tunnel.
    for i in range(0,count,2):
        a,b=pi*(i+.01)/19,pi*(i+.98)/19
        for sign in [-1,1]:
            t=f.offset(z=sign*d*.57)
            ring(t,x,y,r-.22,r+.16,a,b,.4,STONE[4],RIM)


def drum(f,x,high):
    y = 223. if high else 129.
    d = 8.25 if high else 10.
    h = 30. if high else 37.
    hw = 5.65 if high else 7.
    f.box(x,y+h*.5,0,hw*2,h,d*2-.01,STONE[2])
    for i in range(7):
        f.box(x,y+(i+.5)*h/7,0,hw*2-.11,h/7-.08,2*d+.18,rng.choice(STONE),STONE[4])
    for angle in (0.,pi):
        g=f.offset(x,y+h-9.1,d+.06 if not angle else -d-.06,angle)
        seal(g,4.92 if high else 5.63)
        for side in (-1.,1.):
            g.prism([(0.,-6.2),(side*2.26,-5.32),(side*1.29,-9.18),(0.,-12.9)],
                    -.51,.14,CREAM,RIM)
    f.box(x,y+h-24.,0,hw*1.71,1.1,2*d+1.,RIM)

def top(f,inside,end,high,west):
    # A continuous lip at the far cliff; tidal stair-step break toward the gap.
    y=253. if high else 166.
    w=8.25 if high else 10.
    reach=(54.5 if west else 67.3) if high else (68.7 if west else 56.1)
    for j,(h,depth,shade) in enumerate([(1.4,.55,RIM),(.94,1.03,CREAM),
                                          (.95,1.46,SHADE),(1.25,1.72,LIME)]):
        left=reach+[1.3,-1.8,1.6,.42][j]
        if west!=high:left+=1.54*j
        f.prism([(left+.88,y),(end,y),(end,y+h),(left-.23,y+h),(left-1.2,y+.53*h)],
                -w-depth,w+depth,shade,STONE[4])
        y+=h
    lip=268. if high else 182.
    # Three-tier raised channel floor and blue glazed lining.
    left=reach+(.56 if west==high else 4.9)
    f.box((left+end)*.5,y+.38,0,end-left,.76,2*w+.42,RIM)
    f.box((left+end)*.5,y+.87,0,end-left,.24,2*w-2.35,CYAN)
    for side in (-1,1):
        s=f.offset(z=side*(w+.23))
        n=max(1,round((end-left)/8.3))
        step=(end-left)/n
        for i in range(n):
            cx=left+step*(i+.5)
            tx=left+step*i
            broken=i==0 or (i==1 and not high and west) or (i==3 and high and not west)
            h=lip-y-1.85
            if broken:
                s.prism([(tx,y+.05),(tx+step*.88,y+.05),(tx+step*.86,y+h*.57),
                         (tx+step*.73,y+h*.68),(tx+step*.47,y+h*.21),(tx+.68,y+h*.30)],
                        -1.28,1.28,STONE[0],SHADE)
                continue
            sy=y+h-2.51
            s.box(tx+.64,y+h*.5,0,1.40,h,2.06,rng.choice(STONE),RIM)
            for j in range(6):
                a,b=(j/6)*pi,(j+1)/6*pi
                r=(step-1.42)*.5
                x=cx+.68
                lo,hi=radial(x,sy,r*.76,a),radial(x,sy,r*.76,b)
                s.prism([lo,hi,(hi[0],lip-1.72),(lo[0],lip-1.72)],
                        -.91,.91,rng.choice(STONE),SHADE)
            s.box(cx,lip-1.54,0,step,.49,2.34,COBALT)
            s.box(cx,lip-.71,0,step-.06,1.14,2.71,rng.choice([CREAM,LIME,STONE[3]]))
            s.box(tx+.71,sy-.21,0,1.85,.81,2.51,RIM)
            if i%3==2:
                s.box(tx+.68,lip+.2,0,1.66,1.11,2.18,RIM)
                s.box(tx+.68,lip+.91,0,1.41,.61,1.8,LIME)
        s.box(end-.695,y+(lip-y)*.5,0,1.39,lip-y,2.64,LIME)
    quoins(f,left+2.,end-.33,y-4.,.61,w+1.72,18)
    # Scar in the exposed section and a shattered wedge of blue paving.
    anchor=inside-.23
    f.prism([(anchor-2,y-2.7),(anchor-4.34,y-5.6),(anchor+.93,y-11.34),
             (anchor+4.1,y-2.8)],-w+1,w-1.3,SHADE,DARK)
    for i in range(11):
        z=rng.uniform(-w,w)
        x=left+rng.uniform(2,9)
        h=rng.uniform(.61,1.9)
        g=f.offset(x,y+.74,z,rng.random()*tau)
        g.prism([(-1.1,.28),(.64,-.38),(1.17,.72),(.27,h),(-.52,h*.86)],
                -.81,.92,rng.choice(STONE),STONE[4])


def pennon(g,x,y,width,height,orange,lean):
    silk = [RUST,FIRE,CORAL] if orange else [BLUE,CYAN,SKY]
    # Forked cloth with a curling edge. Use continuous sections across folds.
    def pos(t,v):
        dy = v*height*(1.-.28*max(0.,1.-abs(t-.51)*3.)*v**6)
        return x+t*width-width*.5+lean*v**2+sin(v*6)*.76, y-dy, (v*1.8+
              sin(v*7+t*3)*(.64+v*.64)+cos(t*tau*1.38)*.49)
    cols=[0.,.044,.18,.37,.51,.72,.86,.956,1.]
    for i in range(19):
        for j,(a,b) in enumerate(zip(cols,cols[1:])):
            v=i/19.
            w=(i+1)/19.
            tone = GOLD if j in (0,7) or i in (1,16) else silk[2 if j in (1,4) else 1]
            face([g.v(*pos(a,v)),g.v(*pos(a,w)),g.v(*pos(b,w)),g.v(*pos(b,v))],tone)
    # A hand-cut white fork-tail emblem lies directly over the folds.
    for points in [[(.2,.28),(.43,.31),(.57,.19),(.61,.31),(.76,.32),(.6,.36),
                    (.51,.39),(.68,.51),(.39,.40),(.11,.43),(.29,.36)],
                   [(.42,.61),(.49,.55),(.55,.61),(.49,.67)]]:
        p=[]
        for u,v in points:
            px,py,pz=pos(u,v)
            p.append(g.v(px,py,pz+1.05))
        face(p[::-1],CREAM)
    g.box(x,y+.24,0.,width+1.84,.44,.52,BRONZE)
    for sign in [-1,1]:
        g.box(x+sign*(width*.5+.69),y+.21,0,.74,.76,.81,GOLD)
        g.box(x+sign*(width*.5+.69),y+.21,-1.57,.46,.53,3.64,BRONZE)


def sprig(g,x,y,length,flowers):
    # Irregular cascades of dark wax leaves and bougainvillea.
    count=round(length/.92)
    a,b=x,y
    for k in range(count):
        t=k/(count-1)
        u=x+1.3*sin(t*6.1+x)+.45*sin(t*13.)
        v=y-t*length
        d=.7+1.1*t
        if k%3==2:
            g.beam((a,b),(u,v),.2,d,.19,MOSS[0])
            a,b=u,v
        scale=(2.17-1.43*t)*rng.uniform(.67,1.37)
        for s in [-1.,1.]:
            w=scale*s*rng.uniform(.74,1.63)
            ring=[(u,v,d),(u+w*.26,v+scale*.38,d+.2),
                  (u+w,v-scale*.63,d+.39),(u+w*.36,v-scale*.61,d+.2)]
            id0=g.v(u+w*.35,v-scale*.12,d+.64)
            vertices=[g.v(*p) for p in ring]
            leaf=MOSS[rng.randrange(len(MOSS))]
            for j in range(4):face([vertices[j-1],vertices[j],id0],leaf)
            if flowers and rng.random()>.46:
                c=rng.choice(ROSE)
                p,q=ring[2][:2]
                id1=g.v(p,q,d+.84)
                ids=[g.v(p+scale*.62*cos(j*tau/5.),q+scale*.62*sin(j*tau/5.),d+.97) for j in range(5)]
                for j in range(5):face([ids[j-1],ids[j],id1],c)


def vine(f,x,y,z,count,extent,flowers=False):
    g=f.offset(z=z)
    for j in range(count):
        sprig(g,x+(j-count*.5)*1.78,y+rng.uniform(-1.,1.64),
              max(4.,extent*rng.uniform(.28,1.)*(1.-.43*abs(2*j/count-1.))),flowers)


def broken_cap(f,x,y,h,west):
    # Chipped vertical pedestal spanning just above the lower deck.
    w=4.7 if west else 3.71
    for k in range(5):
        h1=h*(k+1)/5.
        w1=w-.34*k
        shift=k*.32
        q=f.offset(x+shift,y+h1-h*.1,.26*k,.026*k)
        q.prism([(-w1,-h*.1),(w1,-h*.1),(w1,h*.1),
                 (-w1*.19,h*.1*(.23 if k==4 else 1.)),(-w1,h*.086)],
                -4.69,4.74,rng.choice(STONE),STONE[4])
    f.box(x,y+1.83,0,w*2+1.35,2.4,11.1,LIME)


def chains(f,x,y,z,n):
    # Jagged remains of a hanging tide gauge. Each hollow link threads the
    # previous link. A broken glazed counterweight hangs below the arcade.
    f.box(x,y,z-2.,3.2,3.8,4.4,BRONZE)
    f.box(x,y,z+.23,2.75,3.32,.62,GOLD)
    f.box(x,y,z+.58,1.24,1.96,.62,DARK)
    for k in range(n):
        g=f.offset(x,y-1.21-k*1.81,z+.67,(k%2)*pi*.5+.11)
        for j in range(12):
            a,b=tau*j/12,tau*(j+1)/12
            g.prism([(r*cos(t),1.35*r*sin(t)) for r,t in
                     [(.65,a),(.95,a),(.95,b),(.65,b)]],-.13,.13,BRONZE,DARK)
    g=f.offset(x,y-1.21-(n-1)*1.81,z+.67,.38)
    g.prism([(-1.1,-.82),(1.21,-.98),(2.43,-3.25),(.85,-5.47),
             (-1.5,-5.91),(-2.6,-3.64)],-1.24,1.3,LIME,STONE[4])
    g.prism([(0,-1.05),(1.87,-3.43),(0,-5.31),(-1.94,-3.48)],1.28,1.43,CYAN)
    g.prism([(0,-1.65),(1.3,-3.42),(0,-4.91),(-1.29,-3.48)],1.42,1.51,BLUE)
    bird(g,0,-3.46,1.5,1.2,CREAM)


def bank(f,west):
    x0,span,end=(96.25,54.,216.) if west else (100.25,57.,226.)
    for k in range(3):
        x=x0+k*span
        pier(f,x)
        for high in (False,True):
            drum(f,x,high)
            arch(f,x-span*.5,span,high,k==0,west)
    top(f,x0-span*.5,end,False,west)
    top(f,x0-span*.5,end,True,west)
    if west:
        broken_cap(f,79.,174.,16.,True)
        chains(f,60.,255.7,11.68,14)
        chains(f,78.,169.,13.,7)
        # A deep apron of blossom on the warm-facing terrace.
        vine(f,127.,268.,10.,13,31.,True)
        vine(f,170.,181.,11.7,11,42.)
        vine(f,90.,182.,11.7,9,22.,True)
        vine(f,181.,267.,10.,9,24.)
        vine(f,65.,257.,10.,5,15.)
        ships=[(99.,267.,11.0,13.,32.,False,-4.),(112.,267.,11.,10.,44.,True,-3.),
               (137.,181.,12.5,12.,45.,True,-1.5),(150.,181.,12.5,11.,35.,False,-2.)]
    else:
        broken_cap(f,78.,173.,36.,False)
        chains(f,79.,255.7,11.68,8)
        chains(f,63.,169.,13.,15)
        vine(f,169.,267.,10.,8,36.)
        vine(f,116.,268.,10.,11,41.,True)
        vine(f,119.,180.,11.7,11,37.)
        vine(f,174.,182.,11.7,9,36.,True)
        vine(f,201.,264.,10.,7,26.,True)
        vine(f,73.,182.,11.7,6,31.)
        ships=[(137.,267.,11.0,9.7,34.,True,2.),(150.,267.,11.0,12.,39.,False,3.),
               (189.,181.,12.5,11.,43.,False,2.3)]
    for x,y,z,w,h,warm,lean in ships:
        pennon(f.offset(z=z),x,y,w,h,warm,lean)


def ruin():
    bank(Frame(),True)
    # First half lies to the west. Reflect winding and positions together.
    for j,(x,y,z) in enumerate(geom.points):geom.points[j]=(-x,y,z)
    for j,indices in enumerate(geom.faces):geom.faces[j]=indices[::-1]
    bank(Frame(),False)

def export():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ruin()
    mesh=bpy.data.meshes.new("Swallow ravine • two western spans and two eastern")
    mesh.from_pydata(geom.points,[],geom.faces)
    mesh.update()
    assert not mesh.validate(verbose=True)
    mesh.calc_loop_triangles()
    assert min(t.area for t in mesh.loop_triangles)>1.e-7
    obj=bpy.data.objects.new("Swallow aqueduct • fractured crowns",mesh)
    bpy.context.collection.objects.link(obj)
    for name,metal,rough,double in [("Travertine",.0,.81,False),
                                   ("Lapis, glazed tile and vermeil",.33,.31,False),
                                   ("Woven pennants and flowers",.0,.75,True)]:
        mat=geom.paint(name)
        mat.use_backface_culling=not double
        bsdf=mat.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Metallic"].default_value=metal
        bsdf.inputs["Roughness"].default_value=rough
        mesh.materials.append(mat)
    enamel={CYAN,SKY,NAVY,BLUE,COBALT,GOLD,BRONZE,LEAF}
    weave=set(MOSS+ROSE+[RUST,FIRE,CORAL])
    paint=mesh.color_attributes.new(name="Paint",type="BYTE_COLOR",domain="CORNER")
    for poly,c in zip(mesh.polygons,geom.colors):
        mat = 2 if c in weave else (1 if c in enamel else 0)
        poly.material_index=mat
        factor=.965+.035*sin(poly.index*.563)
        rgba=(*[v/255.*factor for v in bytes.fromhex(c)],1.)
        for index in poly.loop_indices:paint.data[index].color_srgb=rgba
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"falls_aqueduct.blend"))
    path=ART/"ruin.glb"
    assert bpy.ops.export_scene.gltf(filepath=str(path),export_format="GLB",export_yup=True,
                                     use_selection=True,export_cameras=False,
                                     export_lights=False)=={"FINISHED"}
    return path


def audit(path):
    data=path.read_bytes()
    magic,version,size,n,kind=struct.unpack_from("<4sIII4s",data)
    assert (magic,version,size,kind)==(b"glTF",2,len(data),b"JSON")
    doc=json.loads(data[20:20+n])
    assert len(doc["nodes"])==1 and len(doc["meshes"])==1
    assert not {"matrix","rotation","scale","translation"} & set(doc["nodes"][0])
    assert not doc.get("images") and not doc.get("textures")
    def stream(i):
        a=doc["accessors"][i]
        view=doc["bufferViews"][a["bufferView"]]
        dtype=np.dtype({5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']])
        num={'VEC3':3,'VEC4':4,'SCALAR':1}[a['type']]
        return np.ndarray((a['count'],num),dtype,buffer=data,
               offset=28+n+view.get('byteOffset',0)+a.get('byteOffset',0),
               strides=(view.get('byteStride',dtype.itemsize*num),dtype.itemsize))
    triangles=[]
    colors=set()
    batches=[]
    for p in doc['meshes'][0]['primitives']:
        attr=p['attributes']
        v=stream(attr['POSITION'])
        assert np.isfinite(v).all() and 'NORMAL' in attr
        palette=stream(attr['COLOR_0'])
        colors.update(map(tuple,np.unique(palette,axis=0)))
        ids=stream(p['indices']).reshape(-1,3)
        assert ids.max()<len(v)
        triangles.append(v[ids])
        batches.append(len(ids))
    t=np.concatenate(triangles)
    assert len(t)<=130000 and 1<=len(batches)<=6
    assert len(colors)>=40
    aa=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)*.5
    assert aa.min()>1.e-7
    lo=t.min(axis=(0,1))
    hi=t.max(axis=(0,1))
    assert lo[0]>=-216.001 and hi[0]<=226.001 and lo[1]<0 and 268<hi[1]<280,(lo,hi)
    assert lo[2]>-20 and hi[2]<20
    # Use the nearest edge of each triangle, including triangles straddling
    # the centre of the route and triangles crossing the y152 threshold.
    side=np.maximum(t[:,:,0].min(axis=1),-t[:,:,0].max(axis=1))
    clear=float(side.min())
    low_clear=float(side[t[:,:,1].min(axis=1)<152.].min())
    assert clear>48. and low_clear>50.
    vertices=t.reshape(-1,3)
    occupied={}
    for lower,upper in [(-5,129),(129,182),(182,223),(223,270)]:
        band=vertices[(vertices[:,1]>=lower)&(vertices[:,1]<=upper)]
        occupied[f"y{lower}_{upper}"]=[round(float(band[band[:,0]<0,0].max()),3),
                                        round(float(band[band[:,0]>0,0].min()),3)]
    report=dict(asset="ruin",min=lo.tolist(),max=hi.tolist(),triangles=len(t),draws=len(batches),
        by_draw=batches,colors=len(colors),bytes=size,min_area=float(aa.min()),
        half_gap=clear,half_gap_below_y152=low_clear,inner_edges=occupied)
    (QA/"glb-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("PASS",report,flush=True)


if __name__=="__main__":
    QA.mkdir(parents=True,exist_ok=True)
    ART.mkdir(parents=True,exist_ok=True)
    audit(export())
