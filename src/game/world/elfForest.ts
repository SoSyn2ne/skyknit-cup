import {
  AdditiveBlending, BufferGeometry, Color, DoubleSide, Float32BufferAttribute, Group,
  IcosahedronGeometry, InstancedMesh, LOD, Mesh, MeshBasicMaterial, MeshLambertMaterial,
  Object3D, Points, ShaderMaterial, Vector3,
} from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'
import { PaintedFacets, type Point } from './airwayStonework'

export const forestStart = 28
export const forestGates: Point[] = [
  [0,32,-240], [185,55,-372], [390,74,-275],
  [404,52,-64], [233,35,49], [68,21,-49],
]

const route: Point[] = [[0,forestStart,0], ...forestGates]
const tau = 2*Math.PI
const ivory = 0xfcecc7, gold = 0xffbf50, jade = 0x15877e, bark = 0x583e39
// x, z and scale. The oldest tree sits inside the spiral, with inhabited
// branches nearly twice as high as the last bend in the course.
const elders: Point[] = [
  [74,-136,.99], [-75,-159,1], [192,-140,2.1], [44,-376,1.13],
  [275,-432,1.24], [510,-205,1.5], [375,102,1.5], [201,126,1.14],
  [-74,-51,.84], [14,89,1], [335,-135,.74], [141,-260,.72],
]

function bridgePoint(t:number,r=0,h=0): Point {
  return [74-149*t,47+20*Math.sin(t*Math.PI)+h,-136-23*t+r]
}

export const forestObstacles: SphereObstacle[] = [
  ...elders.flatMap(([x,z,s], i) => Array.from({length:6}, (_,j) => ({
    id: 'elder-'+i+'-'+j, center: {x, y: (6+13*j)*s, z}, radius: (j===0?12:8)*s,
  }))),
  ...Array.from({length:25}, (_,j) => {
    const [x,y,z]=bridgePoint(j/24)
    return {id:'forest-bridge-'+j, center:{x,y,z}, radius:3.7}
  }),
]

export function forestGround(x:number,z:number): number {
  return -9 + 4.5*Math.sin(x*.029+z*.011) + 3.7*Math.cos(z*.043-x*.018)
    + 1.7*Math.sin(x*.108+z*.081) + .75*Math.cos(z*.182)
}

function pathDistance(x:number,z:number) {
  let d = Infinity
  for (let i=1; i<route.length; i++) {
    const [a,,b]=route[i-1], u=route[i][0]-a, v=route[i][2]-b
    const t=Math.min(1,Math.max(0,((x-a)*u+(z-b)*v)/(u*u+v*v)))
    d=Math.min(d,Math.hypot(x-a-u*t,z-b-v*t))
  }
  return d
}

function glades() {
  const geo = new BufferGeometry(), positions = [], colors = [], indices = []
  const color = new Color(), moss = new Color(0x699747)
  const width=164
  for (let i=0;i<width;i++) for (let j=0;j<width;j++) {
    const x=j*8-450, z=i*8-815, y=forestGround(x,z)
    positions.push(x,y,z)
    const light=.43+.19*Math.cos(x*.06+z*.115)+.25*Math.sin(x*.064-z*.048)
    color.setHex(0x0d3c3b).lerp(moss,light).multiplyScalar(.83+y*.032)
    colors.push(color.r,color.g,color.b)
    if (i*j>0) {
      const n=i*width+j
      indices.push(n-width-1,n-1,n-width,n-width,n-1,n)
    }
  }
  geo.setAttribute('position',new Float32BufferAttribute(positions,3))
  geo.setAttribute('color',new Float32BufferAttribute(colors,3))
  geo.setIndex(indices)
  geo.computeVertexNormals()
  return geo
}

// A tapered branch with a fluted cross section following the local tangent.
function limb(wood:PaintedFacets, line:Point[], widths:number[], tint:number, sides=7) {
  const points=line.map(p=>new Vector3(...p))
  let last:Point[]=[]
  let guide=new Vector3(0,0,1)
  for(let i=0;i<points.length;i++) {
    const tangent=points[Math.min(i+1,points.length-1)].clone()
      .sub(points[Math.max(0,i-1)]).normalize()
    const u=new Vector3().crossVectors(tangent,guide).normalize()
    guide=new Vector3().crossVectors(u,tangent).normalize()
    const ring=Array.from({length:sides},(_,j)=>{
      const a=tau*j/sides+.09*i, r=widths[i]*(1+.13*Math.cos(j*3.4))
      return points[i].clone().addScaledVector(u,r*Math.cos(a))
        .addScaledVector(guide,r*Math.sin(a)).toArray() as Point
    })
    if (i) for(let j=0;j<sides;j++) {
      const k=(j+1)%sides
      wood.face([last[j],last[k],ring[k],ring[j]],tint,.88+.17*Math.sin(j*15))
    }
    last=ring
  }
}

function pavilion(stone:PaintedFacets, lamps:PaintedFacets, x:number,y:number,z:number,s:number) {
  const drum=(h:number,a:number,b:number,height:number,tint:number) =>
    stone.drum(x,y+h*s,z,a*s,b*s,height*s,12,tint)
  drum(-7,1.5,8,6,ivory)
  drum(-1,9,9,.85,gold)
  drum(0,9.4,8,.8,ivory)
  drum(.7,5,4.9,8,0x164854)
  lamps.drum(x,y+s,z,5.08*s,5*s,6.7*s,12,0xffbb46)
  for(let i=0;i<12;i++) {
    const a=i*tau/12
    const p=(r:number,h:number):Point=>[x+Math.cos(a)*r*s,y+h*s,z+Math.sin(a)*r*s]
    stone.beam(p(6,.8),p(6,8),.84*s,.84*s,ivory)
    stone.beam(p(6,5),p(8.8,8.55),.48*s,.48*s,gold)
    stone.beam(p(5.1,.7),p(5.1,8),.62*s,.62*s,0x145558)
    stone.beam(p(9.5,9),p(5.1,12),.34*s,.34*s,gold)
    stone.beam(p(5.1,12),p(1.6,18),.29*s,.29*s,gold)
    stone.beam(p(9.5,9),p(11,11.5),.34*s,.34*s,gold)
  }
  drum(8,7,9.7,.95,ivory)
  drum(8.95,9.7,9.7,.4,gold)
  drum(9.35,9.6,5,2.65,jade)
  drum(12,5,1.5,6,0x20626b)
  drum(18,2,.1,7,gold)
}

function spiral(stone:PaintedFacets, lamps:PaintedFacets, phase:number) {
  const p=(t:number,r:number,h=0):Point =>
    [Math.sin(t+phase)*r,15+t*4.1+h,Math.cos(t+phase)*r]
  for (let i=0;i<78;i++) {
    const a=i*.125, b=a+.125
    stone.face([p(a,10),p(a,15),p(b,15),p(b,10)],ivory)
    stone.beam(p(a,15),p(b,15),.79,.65,gold)
    stone.beam(p(a,15,2),p(b,15,2),.25,.25,ivory)
    if (i%3===0) stone.beam(p(a,15,-.5),p(a,15,2.2),.29,.29,ivory)
    if (i%6===0) {
      stone.beam(p(a,6,-7),p(a,15),1.1,.8,ivory)
      lamps.drum(...p(a,15,2.1),.61,.1,1.7,5,0xffd25e)
    }
  }
}

function bridge(stone:PaintedFacets,lamps:PaintedFacets) {
  const p=bridgePoint
  for(let i=0;i<48;i++) {
    const a=i/48,b=(i+1)/48
    stone.face([p(a,-3),p(b,-3),p(b,3),p(a,3)],ivory)
    for(const r of [-3,3]) {
      stone.beam(p(a,r),p(b,r),1.4,1.4,ivory)
      stone.beam(p(a,r,2.6),p(b,r,2.6),.28,.28,gold)
      stone.beam(p(a,r,-3),p(b,r,-3),.44,.44,gold)
      stone.beam(p(a,r,-3),p(b,r),.42,.42,ivory)
      if (i%2===0) stone.beam(p(a,r),p(a,r,2.6),.44,.44,ivory)
      if (i%4===0) lamps.drum(...p(a,r,-5),.2,.81,2.4,6,0xffcb4d)
    }
  }
}

export function addElfForest(root:Group):void {
  let seed=127
  const rnd=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const material=new MeshLambertMaterial({vertexColors:true,side:DoubleSide})
  const glow=new MeshBasicMaterial({vertexColors:true,side:DoubleSide})
  const body=new PaintedFacets(), span=new PaintedFacets(), lanterns=new PaintedFacets()
  bridge(span,lanterns)
  root.add(new Mesh(glades(),material),new Mesh(span.geometry(),material),new Mesh(lanterns.geometry(),glow))
  const leaves = new InstancedMesh(new IcosahedronGeometry(1,0),
    new MeshLambertMaterial({flatShading:true}),16000)
  leaves.count=0
  const pose=new Object3D()
  function cluster(x:number,y:number,z:number,r:number,tint:number,h=.48) {
    pose.position.set(x,y,z)
    pose.scale.set(r,r*h,r*(.68+rnd()*.41))
    pose.rotation.set(.24*rnd(),tau*rnd(),.35*(rnd()-.5))
    pose.updateMatrix()
    leaves.setMatrixAt(leaves.count,pose.matrix)
    leaves.setColorAt(leaves.count++,new Color(tint).multiplyScalar(.68+.52*rnd()))
  }
  elders.forEach(([x,z,s],index)=>{
    const wood=new PaintedFacets(), stone=new PaintedFacets(), lamps=new PaintedFacets()
    const phase=index*2.4
    limb(wood,[[0,-27,0],[0,1,0],[-3,21,1],[3,46,-2],[0,64,2],[-2,86,0]],
      [19,14,9,8,6,2],bark,16)
    for(let i=0;i<10;i++) {
      const a=phase+2.4*i
      const p=(r:number,y:number,k=0):Point=>[r*Math.sin(a+k),y,r*Math.cos(a+k)]
      limb(wood,[p(6,21),p(13,2,.19),p(24,-4),p(36,-18,-.11)],[3,6,4,.5],bark)
      const h=46+i*3.9, reach=25+rnd()*11
      limb(wood,[p(0,h-12),p(11,h,.2),p(reach*.8,h+5),p(reach,h+14,-.14)],
        [4.8,3.9,2.5,.7],bark)
      const tint=(i+index)%4===0?0xf5ac39:i%3?0x167161:0x3b9768
      for(let j=0;j<6;j++) {
        const [u,v,w]=p(reach-10+rnd()*13,h+12+rnd()*7,rnd()*.65-.34)
        cluster(x+s*u,s*v,z+s*w,s*(7+rnd()*7),tint)
      }
    }
    spiral(stone,lamps,phase)
    for(let j=0;j<3;j++) {
      const a=(index===0?-1.1:phase)+j*2.3
      const u=18*Math.sin(a), w=18*Math.cos(a), h=23+j*15
      limb(wood,[[0,h-17,0],[u*.58,h-9,w*.58],[u,h,w]],[4,3,2],bark)
      pavilion(stone,lamps,u,h,w,j===0?1.15:.78)
    }
    const elder=new Group(), lod=new LOD()
    const halls=new Group()
    halls.add(new Mesh(stone.geometry(),material),new Mesh(lamps.geometry(),glow))
    lod.addLevel(halls,0)
    lod.addLevel(new Group(),460*s,.12)
    elder.add(new Mesh(wood.geometry(),material),lod)
    elder.position.set(x,0,z)
    elder.scale.setScalar(s)
    root.add(elder)
  })
  // A second growth of smaller trees, with a high crown and an open understory.
  for(let i=0;i<900;i++) {
    const x=rnd()*1190-400, z=rnd()*1190-750
    if (pathDistance(x,z)<50 || elders.some(([u,w,s])=>Math.hypot(u-x,w-z)<31*s)) continue
    const y=forestGround(x,z), h=37+74*rnd(), radius=2+3*rnd()
    limb(body,[[x,y-4,z],[x+4,y+h*.64,z-3],[x,y+h,z]],[radius*1.5,radius,1],0x3b4343,5)
    for(let j=0;j<3;j++) cluster(x+12*rnd()-6,y+h+11*rnd(),z+12*rnd()-6,12+9*rnd(),i%6?0x175e57:0xaca936)
  }
  root.add(new Mesh(body.geometry(),material))
  for(let i=0;i<6500;i++) {
    const x=rnd()*910-240, z=rnd()*840-610
    const r=2+rnd()*6
    cluster(x,forestGround(x,z),z,r,i%7?0x377a4c:0x96a538,.74)
  }
  leaves.geometry.addEventListener('dispose',()=>leaves.dispose())
  root.add(leaves)
  const sparks=new BufferGeometry(), positions=[]
  for(let i=0;i<3900;i++) positions.push(rnd()*600-100,7+rnd()*69,rnd()*640-490)
  sparks.setAttribute('position',new Float32BufferAttribute(positions,3))
  root.add(new Points(sparks,new ShaderMaterial({
    transparent:true,depthWrite:false,blending:AdditiveBlending,
    vertexShader:`
      varying float fade;
      void main(){
        vec4 pos=modelViewMatrix*vec4(position,1.);
        fade=smoothstep(3.,18.,-pos.z)*(1.-smoothstep(45.,155.,-pos.z));
        gl_PointSize=clamp(410./max(-pos.z,1.),1.,15.);
        gl_Position=projectionMatrix*pos;
      }`,
    fragmentShader:`
      varying float fade;
      void main(){
        float d=length(gl_PointCoord-.5);
        gl_FragColor=vec4(1.,.91,.32,fade*(.19*exp(-d*5.)+exp(-d*d*90.)));
      }`,
  })))
}
