/* global D, C, fs, ba, params */
// Run in an empty Baku session. Set --root and params.dir to the output directory.
const palette = ['172934','294349','355358','856027','e8a83e','ffdc74','086867','23b8a9','95e3bb'];
const {PI, cos, sin} = Math;
const materials = palette.map(code => {
    const m = D.materials.new('Inlay ' + code);
    m.diffuse_color = [0,2,4].map(i => (parseInt(code.slice(i,i+2),16)/255)**2.2).concat(1);
    m.metallic = ['856027','e8a83e','ffdc74'].includes(code) ? .5 : 0;
    const shader = m.node_tree.nodes.get('Principled BSDF');
    shader.inputs.get('Base Color').default_value = m.diffuse_color;
    shader.inputs.get('Metallic').default_value = m.metallic;
    return m;
});
const doors = [];
for (let side of [-1, 1]) {
    const name = side < 0 ? 'LeftDoor' : 'RightDoor';
    const verts = [], faces = [], shades = [];
    function carve(points, depth, color, back=.24, inset=.92) {
        const center = [0, 1].map(i => points.reduce((a,b) => a+b[i],0)/points.length);
        const k = verts.length, n = points.length;
        const area = points.reduce((a,p,i) => a+p[0]*points[(i+1)%n][1]-p[1]*points[(i+1)%n][0],0);
        if (side*area < 0) points.reverse();
        for (const [y,scale] of [[back,1],[depth-.055,1],[depth,inset]]) {
            for (const [x,z] of points) {
                verts.push([side*(center[0]+(x-center[0])*scale-13.5),-y,center[1]+(z-center[1])*scale]);
            }
        }
        function face(f,c) { faces.push(f); shades.push(c); }
        const indices = points.map((p,i) => i+k);
        face(indices.map(i => i+2*n),color);
        face(indices.slice().reverse(),color);
        for (let j=0; j<n; j++) {
            const a=indices[j], b=indices[(j+1)%n];
            face([a,b,b+n,a+n], color===4 || color===5 ? 3 : color);
            face([a+n,b+n,b+2*n,a+2*n],color===4 ? 5 : color);
        }
    }
    const rect=(x,z,w,h,d,c,b)=>carve([[x,z],[x+w,z],[x+w,z+h],[x,z+h]],d,c,b,.975);
    function gem(x,z,r,h,d) {
        for (const [q,v,c] of [[1,0,4],[.76,.1,6],[.48,.2,7]]) {
            carve([[x-r*q,z],[x,z+h*q],[x+r*q,z],[x,z-h*q]],d+v,c);
        }
    }
    rect(0,0,27,49,.25,0,-1.5);
    for (let i=0;i<7;i++) for (let j=0;j<3;j++)
        rect(j*9+.03,i*7+.035,8.94,6.93,.36,1+(i+j)%2);
    for (const x of [.1,20.5,25.65]) rect(x,0,1.25,49,.62,4);
    rect(21.8,0,3.8,49,.53,6);
    for (let i=0;i<9;i++) gem(23.7,2.73+i*5.44,1.75,2.53,.7);
    // Stepped frets and the four corner gems.
    for (const flip of [1,-1]) {
        const strip=(x,z,w,h,d,c)=>rect(x,flip>0?z:49-z-h,w,h,d,c);
        strip(0,0,27,1.1,.79,4);
        strip(1.4,1.4,19.1,.33,.64,5);
        for (let i=0;i<6;i++) {
            strip(1.4+3.2*i,2.1,3.05,1.8,.65,3);
            strip(1.4+3.2*i,2.1,1.38,1.8,.76,4);
            strip(1.4+3.2*i,3.9,3.05,.35,.65,4);
        }
        for (let i=0;i<4;i++) {
            strip(9.5+2.5*i,5.1+i*1.85,2.5,1.9,.62,4);
            strip(10+2.5*i,5.4+i*1.85,1.5,1.1,.74,6);
        }
        gem(17.5,24.5-flip*16.9,2.15,2.45,.81);
    }
    const polar=(a,r)=>[cos(a)*r,24.5+sin(a)*r];
    function ring(inner,outer,n,d,colors) {
        for (let i=0;i<n;i++) {
            const a=PI*(i/n-.5), b=a+PI/n;
            carve([polar(a,inner),polar(a,outer),polar(b,outer),polar(b,inner)],d,colors[i%colors.length],.39,.972);
        }
    }
    ring(11.1,12.1,32,.88,[4]);
    ring(9,11.1,32,.93,[7,6,6,6]);
    ring(7.9,9,32,1.02,[5]);
    ring(.08,7.9,32,1.09,[4]);
    for (let i=0;i<13;i++) {
        const a=PI*((i+.5)/13-.5);
        const r=i%2 ? 15.4 : 18.85;
        carve([polar(a-.11,12.1),polar(a-.049,r-.8),polar(a,r),polar(a+.049,r-.8),polar(a+.11,12.1)],.92,4);
        carve([polar(a-.07,12.8),polar(a,r-.55),polar(a+.07,12.8)],1.05,5);
    }
    // Sun mask, divided at the seam so the leaves part independently.
    rect(.01,20.6,1.08,7.3,1.46,5);
    carve([[.1,28.2],[6.25,28.2],[5.1,26.6],[.1,26.85]],1.5,5);
    carve([[1.35,26.25],[5.48,26.25],[4.05,24.2],[2.51,24.2]],1.37,0);
    gem(3.31,25.32,.91,.87,1.25);
    rect(.02,18.9,2.7,.99,1.33,3);
    rect(.02,19.66,2.74,.48,1.44,5);
    const m = D.meshes.new(name);
    m.from_pydata(verts,[],faces);
    m.update();
    for (const material of materials) m.materials.append(material);
    m.polygons.foreach_set('material_index',new Int32Array(shades));
    const obj=D.objects.new(name,m);
    C.scene.collection.objects.link(obj);
    obj.location=[side*13.5,0,0];
    // Read the Baku mesh back after construction to bridge Blender file versions.
    const coordinates = new Float32Array(verts.length*3);
    m.vertices.foreach_get('co',coordinates);
    const indices = new Int32Array(m.loops.length);
    m.loops.foreach_get('vertex_index',indices);
    const paint = new Int32Array(m.polygons.length);
    m.polygons.foreach_get('material_index',paint);
    doors.push({name,x:obj.location.x,coordinates:Array.from(coordinates),indices:Array.from(indices),
                sizes:faces.map(f=>f.length),paint:Array.from(paint)});
}
C.view_layer.update();
fs.write('solar_gate.json',JSON.stringify({doors,palette}));
await ba.session.save({path:params.dir+'/solar_gate.blend'});
return doors.map(door=>[door.name,door.x,door.coordinates.length/3,door.sizes.length]);
