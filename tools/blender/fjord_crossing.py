"""Raven watch rope crossing, middle section of the northern isles.

The chain bridge and both towers share one sea-level origin. +Z is the
view from the west bank as the racer flies under the centre. The beams,
hanging lamellar links, braziers, streamers and tusks are solid geometry.
"""
from pathlib import Path
from math import cos, sin, tau, pi, sqrt
import json
import struct
import sys

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import fjord_wharf as harbor
from fjord_wharf import (Frame,geom,face,join,axe_knot,pennon,fire_bowl,swept_roof,
                         archglass,GOLD,BRASS,STRAW,LIGHT,IVORY,CEDAR,OAK,ASH,
                         WALNUT,SLATE,CRIMSON,EMBER,SHALE,STONE,HONEY)


QA = geom.ROOT / 'artifacts/grand-prix/world-tour/qa/fjord_crossing'
ART = geom.ROOT / 'godot/art/fjord'


def tusk(f, height, sign):
    # Whale bone curves inwards from the outer corners of each observation deck.
    prev=None
    for dx,dy,r,c in [(0,0,.16,OAK),(.01,.06,.16,BRASS),(.02,.09,.17,GOLD),
                      (.035,.13,.162,LIGHT),(.055,.18,.15,BRASS),(.141,.31,.122,IVORY),
                      (.256,.5,.084,IVORY),(.286,.65,.06,STRAW),(.254,.82,.047,IVORY),
                      (.191,.91,.028,IVORY),(.097,1.,.006,IVORY)]:
        layer=[f.v(sign*height*dx+sin(j*tau/7)*r*height,dy*height,
                   cos(j*tau/7)*r*height) for j in range(7)]
        if prev is None:
            face(layer[::-1],c)
        else:
            join(prev,layer,c)
        prev=layer
    face(prev,IVORY)


def streamer(f,sign,length,height,reverse=False):
    # Cloth folds increase from pole to fork. A narrow gold border follows each fold.
    for side in [-1,1]:
        prev=None
        for i in range(9):
            t=i/8
            row=[]
            for u in [-1.,-.81,-.56,0,.56,.81,1.]:
                tail=1.-(.19*(1.-abs(u))) if i==8 else (1.-.084*(1.-abs(u))) if i==7 else 1.
                x=length*t*tail
                y=height*(u*(.49-.12*t)+sin(t*6.4)*.17-.1*t)
                z=height*t*.3*sin(t*6.2+1.4)+side*.032
                row.append(f.v(sign*x,y,z))
            if prev:
                for index,paint in enumerate([GOLD,EMBER,IVORY,IVORY,EMBER,GOLD] if reverse
                                                 else [GOLD,IVORY,CRIMSON,CRIMSON,IVORY,GOLD]):
                    poly=[prev[index],row[index],row[index+1],prev[index+1]]
                    face(poly[::side*sign],paint)
            prev=row


def deck_height(x):
    return 132.+22.*(x/82.)**2


def rope_height(x):
    return 141.5+42.5*(x/70.5)**2


def chain(f, z, count=44):
    # Shift alternate links around the sloping centreline to make the
    # interleaved strands readable against the blue wall.
    for j in range(count):
        x0=-70.5+141.*j/count
        x1=-70.5+141.*(j+1)/count
        y0=rope_height(x0)
        y1=rope_height(x1)
        dx,dy=x1-x0,y1-y0
        half=sqrt(dx*dx+dy*dy)*.5
        ux,uy=dx/(half*2),dy/(half*2)
        c,s=cos((.16 if j%2 else .36)*pi),sin((.16 if j%2 else -.36)*pi)
        def point(h,v,d):
            return f.v((x0+x1)*.5+h*ux+(v*c-d*s)*uy,
                       (y0+y1)*.5+h*uy-(v*c-d*s)*ux,z+v*s+d*c)
        sections=[]
        for thickness in [.29,-.29]:
            a,b=half-.04,.9+thickness
            w=half+.54+thickness
            loop=[(-w,-.43),(-a,-b),(a,-b),(w,-.43),(w,.43),(a,b),(-a,b),(-w,.43)]
            sections.extend([[point(h,v,d) for h,v in loop] for d in [.24,-.24]])
        join(sections[0],sections[1],BRASS)
        join(sections[1],sections[3],GOLD)
        join(sections[3],sections[2],WALNUT)
        join(sections[2],sections[0],LIGHT)


def bridge(f):
    step=164./52
    for i in range(52):
        x=-82.+step*i
        nxt=x+step
        a=(x+.028,deck_height(x))
        b=(nxt-.028,deck_height(nxt))
        f.beam(a,b,.91,0,13.79,[ASH,OAK,CEDAR,OAK][i%4])
        for side in [-1,1]:
            z=side*6.28
            f.beam((x,a[1]-.65),(nxt,b[1]-.65),.81,z,.82,WALNUT)
            f.beam((x,a[1]+.06),(nxt,b[1]+.06),.41,z+side*.77,.37,BRASS)
            f.beam((x,a[1]+3.58),(nxt,b[1]+3.58),.32,z,.38,LIGHT)
            if not i%2 and abs(x)<70.5:
                h=rope_height(x)
                f.box(x,(h+a[1])*.5,z,.59,h-a[1]+1.6,.64,STRAW)
                f.box(x,a[1]+1.59,z,.81,4.58,.92,OAK)
                f.box(x,a[1]+3.85,z,1.12,.49,1.18,GOLD)
                f.box(x,h-.16,z,1.3,2.41,1.17,BRASS)
            if i%4==2:
                h=deck_height(x)
                g=f.offset(x=x,y=h-1.29,z=z)
                g.box(0,0,0,1.24,.61,1.16,SLATE)
                g.lathe(6,(-2.92,.54),[(-2.59,1.,BRASS),(-1.24,.96,HONEY),
                                    (-.83,1.14,GOLD),(-.11,.39,WALNUT)])
    for side in [-1,1]:
        chain(f,6.28*side)
        for i in range(12):
            x=-65.45+i*11.9
            h=rope_height(x)-.33
            g=f.offset(x=x,y=h,z=side*7.12)
            g.box(.22,-.1,-side*.47,.32,.31,1.34,GOLD)
            # A garland above eye level; lowest point y=135.4.
            g.prism([(-2.14,0),(2.14,0),(1.16,-2.95),(0.,-5.1),
                     (-.77,-2.7)],-.09,.09,CRIMSON if i%2 else IVORY,GOLD)
            g.box(0,-.07,0,4.46,.31,.4,BRASS)


def trestle(f):
    # Footing of interlocking blocks with a battered collar and long
    # flaring knees. The upper watch room is open to all four winds.
    f.lathe(8,(-7.,18.81),[(2.31,18.2,[SHALE,STONE,SHALE]),(3.08,18.51,BRASS),
            (6.3,16.9,[SHALE,STONE]),(7.15,16.4,BRASS),(8.1,16.8,GOLD),
            (12.44,15.8,STONE),(13.,15.8,BRASS),(14.53,15.26,WALNUT)])
    levels=[(12.,11.51),(39.,10.7),(65.,10.),(91.,9.41),(120.,8.9),(152.97,8.3)]
    for a in [0,pi/2,pi,3*pi/2]:
        g=f.offset(yaw=a)
        for i,((lo,r),(hi,r1)) in enumerate(zip(levels,levels[1:])):
            # Posts incline around two axes so the four jettied floors step back.
            c0=[g.v(r+u,lo,r+v) for u,v in [(-1.55,1.55),(1.55,1.55),(1.55,-1.55),(-1.55,-1.55)]]
            c1=[g.v(r1+u,hi,r1+v) for u,v in [(-1.54,1.54),(1.54,1.54),(1.54,-1.54),(-1.54,-1.54)]]
            join(c0,c1,[OAK,CEDAR,ASH,WALNUT])
            face(c1,BRASS)
            face(c0[::-1],WALNUT)
            g.beam((-r,lo),(r1,hi),1.84,r1,1.61,ASH)
            g.beam((r,lo),(-r1,hi),1.44,r1+1.17,1.36,CEDAR)
            g.beam((r,lo),(-r1,hi),.24,r1+1.91,.26,GOLD)
            g.box(0,hi-1.12,r1,2*r1+4.2,1.75,3.65,ASH)
            g.box(0,hi-.72,r1+1.95,2*r1+4.6,.39,.64,GOLD)
            g.box(r1,hi-1.19,r1,3.84,3.53,4.24,BRASS)
            g.box(r1,hi-.55,r1,4.23,.66,4.49,LIGHT)
            if i in (1,3) and a in (0,pi):
                axe_knot(g.offset(y=(lo+hi)*.5,z=r1+2.1),3.7)


def lookout(f):
    # Exposed covered platform; its nested cabin is recessed behind an
    # arcaded porch. Spiral chains run into the four vertical yokes.
    for y,d,h,c in [(152.3,28.,2.5,WALNUT),(153.64,28.4,.51,GOLD),
                    (154.26,29.,.77,CEDAR),(154.76,29.3,.345,LIGHT)]:
        f.box(0,y,0,11.9,h,d,c)
        for x in [-1,1]:
            for z in [-1,1]:
                f.box(x*(d+11.9)/4,y,z*(d+11.)/4,(d-11.9)/2,h,(d-11.)/2,c)
    for angle in [0,pi/2,pi,pi*1.5]:
        g=f.offset(yaw=angle)
        for x in [-11.05,-3.7,3.7]:
            post=g.offset(x=x,z=11.05)
            post.box(0,164.61,0,1.,19.76,1.,ASH)
            post.box(0,164.68,.44,.27,19.7,.23,GOLD)
            for y in [156.,170.5]:
                post.box(0,y,0,1.51,.84,1.55,BRASS)
            g.beam((x,169.98),(x+3.67,173.84),.81,11.2,.9,CEDAR)
            g.beam((x+3.67,173.84),(x+7.35,169.98),.81,11.2,.9,CEDAR)
        g.box(0,173.81,11.04,25.64,1.28,1.41,BRASS)
        g.box(0,174.,11.8,25.74,.4,.44,LIGHT)
        for j in range(2):
            g.box(11.38*(j*2-1),157.16,13.8,6.59,.62,.74,GOLD)
        archglass(g.offset(y=158.01,z=5.48),4.04,10.18)
    f.box(0,164.4,0,10.81,19.,10.81,WALNUT)
    f.prism([(-11.18,173.3),(11.18,173.3),(11.18,174.56),(6.,178.33),
             (0,186.77),(-6.,178.33),(-11.18,174.56)],-10.93,10.93,ASH)
    swept_roof(f.offset(y=174.5),24.,23.,13.13,False,3.92)
    for side in [0,pi]:
        g=f.offset(yaw=side).offset(z=11.22)
        axe_knot(g.offset(y=178.34),3.13)
        for sign in [-1,1]:
            tusk(g.offset(x=sign*11.41,y=173.89,z=1.39),11.3,sign)
            g.box(8.*sign,174.,0,1.11,2.,1.2,GOLD)

def stair_ladder(f,side):
    # The donkey ladder moves from side to side between landings. Each
    # platform is supported directly by the trestle or a raking knee.
    cuts=[20.,39.,65.,91.,120.,154.8]
    for i,base in enumerate(cuts):
        h=base
        span=11.+(154.-base)*.018
        x=side*(5.4 if i%2 else -5.4)
        g=f.offset(y=h)
        for j in [-1,1]:
            g.beam((j*8.,-7.46),(j*10.4,-.98),1.21,span,1.57,OAK)
            q=g.offset(x=j*8.,yaw=-pi/2)
            q.beam((span-3.6,-7.3),(18.33,-.77),1.08,0,1.17,ASH)
            q.beam((span-2.05,-6.84),(17.9,-1.62),.26,.63,.22,GOLD)
        for j in range(7):
            g.box(0,-.46,11.12+j*1.2,21.41,.8,1.23,ASH if j%2 else CEDAR)
        g.box(0,-.54,19.05,22.11,.93,1.,BRASS)
        g.box(0,-.11,19.54,22.48,.28,.18,LIGHT)
        for j in [-10,-2,2,10]:
            g.box(j,1.16,19.18,.68,3.66,.76,ASH)
            g.box(j,2.96,19.18,.86,.57,.93,GOLD)
        g.box(0,2.52,19.13,21.35,.39,.46,STRAW)
        for j in [-1,1]:
            g.box(j*10.,2.55,15.48,.48,.53,7.43,OAK)
            g.box(j*10.,1.26,12.16,.68,3.4,.73,GOLD)
        if i==len(cuts)-1:
            continue
        # Bamboo-fibre rope stiles and iron rungs against the open water.
        height=cuts[i+1]-base
        z=19.9
        for sign in [-1,1]:
            g.box(x+sign*1.39,height*.5,z,.37,height+2.2,.43,STRAW)
            g.box(x+sign*1.39,height+.89,z,.46,.71,.57,GOLD)
            for y in (0,height):
                g.box(x+sign*1.39,y,19.65,.91,.81,2.34,BRASS)
        steps=int(height/1.21)
        for j in range(steps):
            g.box(x,(j+.54)*height/steps,z,3.42,.39,.41,GOLD if j%4==0 else CEDAR)


def sentinel(f,side):
    # Braced yawl landings and signal fires on the faces towards the racing line.
    for height,z,size in [(79.,10.,3.51),(95.,-10.,3.14)]:
        g=f.offset(y=height,z=z)
        for dz in [-2.68,2.68]:
            g.beam((-side*9.,-13.4),(-side*21.9,-.84),1.67,dz,1.42,ASH)
            g.beam((-side*9.,-11.52),(-side*19.81,-1.04),.46,dz+.8,.36,BRASS)
            g.box(-side*16.,-1.04,dz,16.41,1.22,1.71,OAK)
            g.box(-side*16.,-.59,dz,17.07,.39,1.84,GOLD)
        for i in range(8):
            g.box(-side*(9.42+1.96*i),-.16,0,1.94,.61,7.51,CEDAR if i%2 else OAK)
        # Inlaid vents below the fire.
        g.lathe(8,(0,size*.73),[(.71,size*.83,BRASS),(1.31,size*.82,HONEY),
                               (1.65,size*.91,GOLD)],x=-side*20.42)
        fire_bowl(g.offset(x=-side*20.42,y=1.6),size)
        for dz in [-3.43,3.43]:
            g.box(-side*15.,1.56,dz,.79,3.43,.77,OAK)
            g.box(-side*12.,2.78,dz,6.62,.56,.51,STRAW)
    # Swallowtails caught in the rising air between platform and cliff.
    for front in [1,-1]:
        g=f.offset(yaw=0 if front==1 else pi,y=144.2)
        x=-16.45*side*front
        g.box(x*.74,0,11.97,18.41,.97,1.3,BRASS)
        g.beam((x*.54,-9.),(x*1.11,.04),1.02,11.97,1.12,OAK)
        g.box(x*.54,-9.,10.5,1.22,1.22,4.43,GOLD)
        pennon(g.offset(x=x,y=-.33,z=12.83),10.3,28.8,EMBER)
        g.box(x*.5,.14,10.41,2.,2.11,5.64,GOLD)
    # Seat the two bridge cables in gold-capped timbers beyond the roof eaves.
    for z in [6.28,-6.28]:
        g=f.offset(x=-14.5*side,z=z)
        g.box(0,166.2,0,1.79,38.,1.64,OAK)
        g.box(0,165.,.83,.48,36.91,.19,LIGHT)
        for y in [151.,155.,168.,174.,182.8]:
            g.box(0,y,0,2.25,.97,2.04,BRASS)
            g.box(0,y+.59,0,2.28,.32,2.12,GOLD)
        g.beam((0,182.),(side*5.3,174.66),1.28,0,1.03,ASH)
        g.box(0,184.,0,2.53,1.25,2.41,GOLD)
        g.lathe(7,(184.47,1.34),[(185.2,1.17,BRASS),(187.26,.053,IVORY)])
    # Outboard gate to the lookout, inboard stair above the last two planks.
    f.box(side*10.,154.3,0,8.6,1.18,11.03,ASH)
    for j in range(7):
        x=side*(-15.31+j*1.4)
        h=148.9+.91*j
        f.box(x,h-.46,0,1.44,1.17,10.95,CEDAR if j%2 else ASH)
        f.box(x-side*.67,h+.099,0,.19,.2,10.92,GOLD)


def crossing(f):
    bridge(f)
    for side in [-1,1]:
        g=f.offset(x=85.*side)
        trestle(g)
        lookout(g)
        stair_ladder(g,side)
        sentinel(g,side)
        g.lathe(8,(186.,.69),[(201.45,.51,BRASS),(202.39,.78,GOLD),
                             (202.96,.69,BRASS),(205.,.059,LIGHT)])
        streamer(g.offset(y=198.6),side,21.4,7.81,side>0)


def measure_clearance(path):
    # Inspect the exported triangles after Blender's Z-up to Godot Y-up
    # conversion. Include any overlapping face, even across the entire lane.
    data=path.read_bytes()
    n=struct.unpack_from("<I",data,12)[0]
    meta=json.loads(data[20:20+n])
    def stream(code,components):
        attr=meta['accessors'][code]
        view=meta['bufferViews'][attr['bufferView']]
        fmt=struct.Struct('<'+str(components)+{5126:'f',5123:'H',5125:'I',5121:'B'}[attr['componentType']])
        start=28+n+view.get('byteOffset',0)+attr.get('byteOffset',0)
        step=view.get('byteStride',fmt.size)
        for i in range(attr['count']):
            yield fmt.unpack_from(data,start+i*step)
    lowest=205.
    for part in meta['meshes'][0]['primitives']:
        coords=list(stream(part['attributes']['POSITION'],3))
        indices=stream(part['indices'],1)
        for a,b,c in zip(indices,indices,indices):
            tri=[coords[p[0]] for p in (a,b,c)]
            if min(p[0] for p in tri)<=55. and max(p[0] for p in tri)>=-55.:
                lowest=min(lowest,min(p[1] for p in tri))
    assert 126.<lowest<132.,lowest
    return round(lowest,3)


if __name__=="__main__":
    ART.mkdir(exist_ok=True,parents=True)
    QA.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats=[geom.paint("Raven Watch - oak, bronze, sailcloth and whalebone"),
          geom.paint("Raven Watch - hearth and lanterns",(1.,.389,.041))]
    report=harbor.build(crossing,mats)
    report['clearance_over_abs_x55']=measure_clearance(ART/'crossing.glb')
    assert report['triangles']<58000 and report['draws']<8,report
    assert report['min'][2]>=-24. and report['max'][2]<=24.
    assert report['max'][1]==205. and report['min'][1]<0.
    (QA/'glb-audit.json').write_text(json.dumps(report,indent=2),encoding="utf-8")
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(QA/"fjord_crossing.blend"))
