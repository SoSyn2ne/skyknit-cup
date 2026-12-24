"""The Turquoise Navigator, a one-off lantern dhow over the camel caravan.
Local +X points toward the carved bird prow. Both sides seen on approach.
"""
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import sys
import json
sys.path.insert(0,str(Path(__file__).resolve().parent))
from fjord_ravens import ROOT, Carving, X, Y, Z, V, bez, bpy, material, inspect, tone
from tour_paint import painted_glb

ART=ROOT/'godot/art/dunes'
QA=ROOT/'artifacts/grand-prix/world-tour/qa/dunes_dhow'
GILT='ffce73'
GOLD='dda039'
WOOD='773243'
INDIGO='1d2147'
MARINE='036786'
MINT='18ccbe'
PARCHMENT='fff1c5'
GLASS='68e3ff'
RUST='9d4140'
CORD='483149'
TEAL='0a999d'


def rim(t,high=1.,side=1.):
    # The longer bow and rounded stern share a high sweep near the waterline.
    x=-61.+128.*t
    flare=abs(t*2.-1.)**2.8
    rise=(.5-t)*3.+flare*(12.+t*6.)
    breadth=(3.2+19.5*max(.0,sin(t*pi))**.62)*(1.05-.18*t)
    return V((x, -4.9+18.*high+rise, side*breadth*(.24+.76*sin(high*.5*pi))))


def hull(g):
    def rib(s):
        return [rim(s,h,-1.) for h in (.03,.17,.36,.59,.78,.9,.99)]+[
                rim(s,h,1.) for h in (.99,.9,.78,.59,.36,.17,.03)]
    shells=[rib(j/32.) for j in range(33)]
    g.piece(shells,lambda j,i,p:[INDIGO,'483759',WOOD,'a24c42','95404c','1b4059',INDIGO][min(i,13-i)],0,'swept cedar hull')
    g.tube([rim(i/32.,0.,0.) for i in range(33)],1.19,GOLD,1,8,'raked keel')
    for sign in (1.,-1.):
        for h,r,tint in ((.19,.36,GOLD),(.39,.71,GILT),(.53,.31,GOLD),(.84,.44,GILT),(.97,.78,GOLD)):
            g.tube([rim(i/48.,h,sign) for i in range(49)],r,tint,1,6,'bow moulding')
        g.tube([rim(i/32.,1.,sign)+Y*3.4 for i in range(33)],.43,GILT,1,7,'railing')
        for i in range(1,32):
            a=rim(i/32.,1.,sign)
            g.tube([a-Y*.42,a+Y*3.45],.28,GOLD,1,6,'railing')
            if i%2:
                g.disk(a+Y*3.45,Y,.69,.69,.84,GLASS,3,'railing opal',9)
            if 2<=i<=29:
                p=rim(i/32.,.69,sign)
                normal=(Z*sign+X*(i/16.-1.)*.63).normalized()
                g.disk(p,normal,1.76,1.97,.62,GILT,1,'raised port',9)
                g.disk(p+normal*.47,normal,1.28,1.36,.5,'fff0ab',2,'golden window',10)
        for i in range(1,15):
            a=rim(i/16.,.17,sign)
            b=rim(i/16.,.46,sign)
            c=rim((i+.5)/16.,.23,sign)
            g.tube([a,b-Z*.09*sign,c],.21,GOLD,1,5,'trefoil')
    for x,z,w in [(-37.,0.,12.5),(24.,4.,9.),(36.,-7.,5.4)]:
        y=rim((x+61.)/128.).y
        g.tiers([(x,y-2.,z,w*.9,w*.83),(x,y+1.,z,w,w*.92),(x,y+1.6,z,w*.87,w*.74),
                (x,y+7.,z,w*.87,w*.74),(x,y+8.5,z,w,w*.92),(x,y+9.2,z,w,w*.92)],
                12,[INDIGO,GILT,MARINE,MARINE,GOLD,GILT],0,'lantern rooms')
        for j in range(12):
            a=tau*j/12.
            out=V((cos(a),0,sin(a)))
            spot=V((x+.86*w*out.x,y+4.4,z+.74*w*out.z))
            g.disk(spot,out,.55*w*.24,2.27,.42,'fff8c9',2,'lattice window',8)
        g.tiers([(x,y+9.,z,w*1.02,w*.9),(x,y+10.,z,w,w*.89),(x,y+13.,z,w*.8,w*.69),
            (x,y+17.,z,w*.39,w*.34),(x,y+22.,z,.69,.59)],16,
            [GILT,TEAL,'145d75',MARINE,GILT],0,'pointed cupola')
        for j in range(0,16,2):
            a=tau*j/16
            g.tube([V((x+w*k*cos(a),y+h,z+w*k*.88*sin(a))) for k,h in [(1.02,9.),(1.,10.),(.8,13.),(.39,17.),(.065,22.)]],
                   .31,GOLD,1,6,'cupola rib')


def bird(g):
    # An ibis forms the leading edge of the prow, rising from the stem.
    g.tiers([(60,18,0,5,2.3),(68,26,0,7,3.2),(74,32,0,6.1,3.1),(72,38,0,4.8,2.8),
             (69,43,0,4.5,3.4),(72,47,0,6.9,4.),(75.,51,0,6.1,3.4),(75.,52.5,0,3.5,2.)],
             13,[GOLD,GILT,GOLD,'a24c25','b97329',GOLD,GILT,PARCHMENT],1,'carved ibis')
    g.tube(bez((76,48,0),(83,51,0),(92,47,0),(93,42,0)),[2.88*(1-i/12.)+.16 for i in range(13)],GILT,1,9,'brass bill')
    for s in (-1.,1.):
        g.disk(V((75.6,49.,s*3.69)),s*Z,1.86,1.4,.6,INDIGO,0,'ibis eye socket')
        g.disk(V((75.5,49.,s*4.1)),s*Z,1.25,.88,.4,GLASS,3,'ibis eyes')
        for j in range(5):
            a=bez((70,33,s*3.5),(61,33+j,s*8),(55,37+2*j,s*(8+j)),(53.-j*3.86,50+j*1.38,s*(8+1.6*j)),9)
            g.tube(a,[.12+1.76*sin(pi*i/9.)**.5 for i in range(10)],TEAL if j%2 else GILT,1,7,'ibis wing',.6)
        g.tube([V((60.,20.,s*4)),V((68.,24.,s*5)),V((72.,32.,s*3.8)),V((70.,38.,s*3.))],.53,'ffec9c',1,7,'stem rail')


def canvas(g, foot, length, height, lean, hue, face):
    # Broad concave luff, a filled leech and individually topstitched gores.
    def panel(u,v):
        w=(length*(1.-.48*v)-4.*sin(pi*v))
        x=foot[0]+lean*v+w*(u-.44)
        y=foot[1]+v*height+(4.+5.*v)*sin(pi*u)-u*6.4*(1.-v)
        z=foot[2]+face*(10.*sin(pi*u)*(1.-.23*v)+5.1*sin(pi*v)+
                      .7*sin(pi*u*16)*sin(pi*u)+1.2*cos(4.*v+u*3.2))
        return V((x,y,z))
    def place(u,v,amount=.38):
        return panel(u,v)+Z*(face*amount)
    for i in range(16):
        rings=[]
        for j in range(15):
            a,b=panel(i/16,j/14),panel((i+1)/16,j/14)
            rings.append([a-Z*.12,b-Z*.12,b+Z*.12,a+Z*.12])
        g.piece(rings,lambda j,k,p:tone(hue,(.83+.11*(i%2))*(.68+j*.039)),0,'billowed cloth',True)
    for i in range(17):
        g.tube([place(i/16.,j/14.,.18) for j in range(15)],.31 if i%4==0 else .095,
               GILT if i%4==0 else '74dcce',1 if i%4==0 else 0,5,'warp')
    for v in (.005,.052,.93,.992):
        g.tube([place(i/32.,v) for i in range(33)],.43,GILT,1,7,'gold braid')
    for i in range(12):
        for v in (.01,.94):
            g.tube([place((i+x)/12.,v+y,.47) for x,y in [(0,0),(.49,.041),(.98,0)]],.26,PARCHMENT,1,5,'sun stitch')
        x=(i+.5)/12
        tip=place(x,0.)
        g.tube([tip,tip-Y*2.8,tip-Y*5.], [.146,.36,.59],GILT,1,5,'fringe')
    for scale in (1.,.48):
        g.tube([place(.5+.271*scale*cos(tau*i/52),.493+.208*scale*sin(tau*i/52),.72) for i in range(53)],.48,
               GILT,1,6,'wind compass')
    for i in range(8):
        a=tau*i/8.
        span=1. if i%2 else 1.32
        g.tube([place(.5+cos(a+u)*.246*k,.493+sin(a+u)*.202*k,.72) for u,k in [(-.38,.41),(0.,span),(.38,.41)]],
               .61,PARCHMENT,1,7,'compass point')
    for edge in (0.,1.):
        for v in (0.,1.):
            p=panel(edge,v)
            g.tube([p, V((foot[0]+lean*(1. if v else .1),foot[1]+height*v+1.,0))],.66,GOLD,1,7,'yard')
        top=panel(edge,1.)
        g.tube(bez(top,top-Y*27.-X*9.,V((foot[0],31.,0.)),V((foot[0]+length*(edge-.4),15,13*face))),.16,CORD,0,5,'rope')
    x=foot[0]; y=foot[1]+height
    g.tube([(x,12,0),(x+lean*.13,foot[1],0),(x+lean,y+4,0)],[1.4,.92,.51],WOOD,0,10,'mast')
    at=V((x+lean,y+3.1,0.))
    g.disk(at,Y,2.,2.,3.,GILT,1,'staff finial')
    ribbons(g,at,-1.,face)

def ribbons(g,base,direction,sign):
    for i,width in enumerate([2.3,1.08]):
        rings=[]
        for j in range(29):
            t=j/28.
            p=base+V((direction*(.55+t*35.),-2.6-3.4*i-5.*t+sin(t*8.+i*.19)*2.,
                   1.6*sign*sin(11.*t+i*.48)))
            dy=Y*width*(1.-.83*t)
            dz=Z*.09
            rings.append([p-dy-dz,p+dy-dz,p+dy+dz,p-dy+dz])
        g.piece(rings,'0ad1c4' if i==0 else 'ffad48',0,'twin pennant',True)


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    QA.mkdir(parents=True,exist_ok=True)
    g=Carving('dhow')
    hull(g)
    bird(g)
    canvas(g,(-33.,42.,-4.),46.,48.,-8.3,MARINE,-1.)
    canvas(g,(11.,47.,3.),68.,78.,-7.,'0bc6b6',1.)
    for x in (-43,-14,13,42):
        for sign in (1.,-1.):
            # Hanging astrolabe engines with brass spokes, glazed saucer and
            # separate blue lanterns shining under the curved keel.
            h=(x/48.)**2*6.
            p=V((x,h,8*sign))
            g.tube([p+Y*5.,p-Y*6.],1.1,GOLD,1,7,'fan hanger')
            levels=[(-5.,2.1),(-7.,6.),(-7.5,6.3),(-8.,5.9),(-9.,3.5),(-12.,1.4)]
            g.tiers([(p.x,p.y+y,p.z,r,r) for y,r in levels],14,
                   [GILT,'5a2837',GOLD,GILT,'37214c',GILT],1,'hover cap')
            g.tube([p-Y*8.7+V((cos(tau*i/20.)*5.7,0,sin(tau*i/20.)*5.7)) for i in range(21)],
                   .44,'63ebff',3,5,'fan vein')
            g.disk(p-Y*12.,-Y,2.,2.,4.,GLASS,3,'fan core')
    count=sum(len(f)-2 for f in g.faces)
    materials=[material('Marine silk',.68),material('Gilded acacia',.38,.38),
               material('Hanging lamp',.28,.04,(1.,.33,.051)),material('Jade eye',.19,.08,(.08,.88,1.))]
    detail=g.parts
    obj=g.finish(materials,release_geometry=True)
    del g
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    assert bpy.ops.wm.save_as_mainfile(filepath=str(QA/'Turquoise Navigator.blend'))=={'FINISHED'}
    painted_glb(obj,ART/'dhow.glb')
    audit=inspect(ART/'dhow.glb',detail)
    assert audit['triangles']==count and audit['primitives']==4
    assert 22000<count<97000 and max(map(abs,audit['bounds'][2]))<28.
    (QA/'glb-audit.json').write_text(json.dumps(audit,indent=2),encoding='utf-8')
    print('PASS Turquoise Navigator',count,'triangles')


if __name__=="__main__":
    main()
