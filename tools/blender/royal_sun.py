"""Cast-gold solar relief for the royal palace. Blender X/Z, facing -Y."""
from math import cos, sin, tau

from eldorado_temple import BRONZE, GLINT, JADE, MAZE, SUN, front, loft, mesh


def sun_mask(x, y, z):
    """Append one mask to the shared temple geometry buffer at the given centre."""
    def plate(points, depth, thickness, colour):
        # Mirrored outlines must still face the lake.
        area = sum(a*d-b*c for (a,b),(c,d) in zip(points, points[1:]+points[:1]))
        if area < 0:
            points = points[::-1]
        front([(x+u,z+v) for u,v in points], y-depth, thickness, colour)

    def oval(u, v, w, h, depth, thickness, colour, count=20):
        plate([(u+w*cos(tau*i/count),v+h*sin(tau*i/count))
               for i in range(count)], depth, thickness, colour)

    # Broad fluted rays alternate with short gold shafts set into the rim.
    for i in range(32):
        angle = i*tau/32
        def ray(r, t):
            return (r*cos(angle)-t*sin(angle), r*sin(angle)+t*cos(angle))
        if i%2:
            plate([ray(34,-1.15),ray(45,-.72),ray(46,0),ray(45,.72),ray(34,1.15)],
                  -2.4, 3, SUN)
            continue
        length = 57 if i%4 == 0 else 54
        contour = [ray(33,-3.5),ray(length-1,-5),ray(length,0),
                   ray(length-1,5),ray(33,3.5)]
        plate(contour,-3,4.75,BRONZE)
        plate(contour,1.7,1.3,SUN)
        for side in (-1,1):
            plate([ray(35,2.38*side),ray(length-2,3.63*side),
                   ray(length-1,4.9*side),ray(35,3.55*side)],2.97,.67,GLINT)
        plate([ray(37,0),ray(46,-1.93),ray(length-2,0),ray(46,1.93)],3,.55,BRONZE)
        plate([ray(39,0),ray(46,-1.04),ray(length-3,0),ray(46,1.04)],3.5,.7,GLINT)

    # Bevelled annular rims catch sunlight independently of the face plane.
    rings = [(36,-4),(36,3.8),(34.6,5.7),(32.9,5.7),(31.9,4.6),(30,4.6),(28.7,6.1)]
    for (r0,d0),(r1,d1),col in zip(rings,rings[1:],[BRONZE,GLINT,SUN,BRONZE,MAZE,SUN]):
        for i in range(64):
            a,b = i*tau/64,(i+1)*tau/64
            mesh([(x+r*cos(t),y-d,z+r*sin(t)) for r,d,t in
                  [(r0,d0,a),(r0,d0,b),(r1,d1,b),(r1,d1,a)]],[(0,1,2,3)],col)
    oval(0,0,28.75,28.75,-4.01,10.12,SUN,64)
    oval(0,0,36,36,-4.25,.25,BRONZE,64)
    for side in (-1,1):
        def half(shape, depth, thickness, colour):
            plate([(side*u,v) for u,v in shape],depth,thickness,colour)
        # Enamel-lined eye sockets, raised lids and obsidian pupils.
        half([(2,2),(5,8),(13,9.5),(22,7.4),(18,-.3),(9,-1.8)],
             6,1.1,BRONZE)
        half([(3.6,2.6),(6,6.6),(12,8),(20,6.4),(17,1),(10,-.4)],
             7,.84,MAZE)
        half([(5,3),(8,5.85),(12,6.56),(18.1,5.6),(15.7,1.8),(10,1.07)],
             7.75,.95,GLINT)
        oval(side*11.8,3.9,2.55,2.7,8.6,1.1,MAZE)
        oval(side*11.8-.62,4.7,.72,.73,9.65,.33,GLINT,10)
        half([(0,9),(0,13.7),(10,14),(21,12),(24,8.5),(14,10.4),(6,10)],
             6,3.1,BRONZE)
        half([(0,10),(0,13.8),(10,14.4),(21,12.5),(23,10),(11,11.5)],
             9,1.3,GLINT)
        # Circular ear ornaments frame the jaw.
        for r,d,h,c in [(8.05,6,1.3,BRONZE),(7.24,7.25,1.4,GLINT),
                        (5.51,8.6,.42,BRONZE),(4.1,9,.94,SUN),(2.3,9.9,.67,JADE)]:
            oval(side*18.7,-10.1,r,r,d,h,c,24)
        for j in range(3):
            u=6+j*3.7
            half([(u,15),(u+1.4+j,22-j*1.6),(u+4+j,21-j*1.6),(u+2.3,15)],
                 6,1.47,BRONZE)
    # A single ridged central nose projects past the cheek rings.
    base = [(-6,-6),(-3,11),(3,11),(6,-6),(0,-8)]
    tip = [(-4.5,-5),(-1.25,10),(1.25,10),(4.5,-5),(0,-6)]
    loft([(x+u,y-6,z+v) for u,v in reversed(base)],
         [(x+u,y-12,z+v) for u,v in reversed(tip)],SUN)
    plate([(-.7,10),(.7,10),(1.3,-4),(0,-5),(-1.3,-4)],12,.45,GLINT)
    for w,h,d,t,c in [(10,4.6,6,2,BRONZE),(9.5,3.8,7.9,1.2,GLINT),(7.8,1.56,9,.59,MAZE)]:
        oval(0,-14,w,h,d,t,c)
    plate([(-7,-21),(0,-23.5),(7,-21),(4,-19),(0,-20),(-4,-19)],6,2,BRONZE)
    for r,d,c in [(5.68,6,BRONZE),(4.56,7,SUN),(3.18,8,MAZE),(2,9,JADE)]:
        plate([(0,19-r),(r,19),(0,19+r),(-r,19)],d,1.03,c)
