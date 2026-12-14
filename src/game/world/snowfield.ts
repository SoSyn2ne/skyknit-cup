import {
  BufferGeometry, Color, DoubleSide, Float32BufferAttribute, Group, InstancedMesh,
  LOD, Mesh, MeshLambertMaterial, Object3D,
} from 'three'
import { PaintedFacets, type Point } from './airwayStonework'
import { addFrostCitadel, castles, curtain } from './frostCitadel'

export { frostObstacles } from './frostCitadel'
export const frostStart = 14
export const frostGates: [number,number,number][] = [
  [0,20,-215], [-144,47,-388], [-204,78,-608],
  [-128,52,-810], [78,29,-934], [312,20,-910],
]

// Drifts run across the flight path. A single distant range marks the west.
export function frostGround(x: number, z: number): number {
  const drift = Math.sin(.026*x + .012*z + .75*Math.cos(z*.019))
  const swell = Math.cos(.012*x - z*.016) * Math.sin(.008*x + .024*z)
  const ripple = Math.sin(.124*x + .051*z + Math.cos(.093*z))
  const highland = Math.max(0, 1 - Math.abs(x+877+59*Math.sin(z*.014))/323)
  const crest = 175 + 55*Math.sin(z*.036) + 33*Math.cos(x*.026+z*.06) + 17*Math.sin(x*.072-z*.13)
  return 2.7*drift + 4.8*swell + .48*ripple - .5 + crest*highland
}

function addDrifts(root: Group) {
  const vertices = [], colors = [], faces = []
  const shade = new Color(0x7992b6), snow = new Color(0xe4eff7), tint = new Color()
  const cols = 272
  for (let row=0; row<=280; row++) {
    for (let col=0; col<=cols; col++) {
      // Stretch the outer grid into the fog, keeping the crest irregular.
      const u = (col-136)/136, v = (row-140)/140
      const x = u*(690+720*u*u) + 1.5*Math.sin(row*19+col*11)
      const z = v*(750+680*v*v) - 490 + 1.6*Math.cos(row*41-col*29)
      const y = frostGround(x,z)
      const height = y*.035 + .74 + .07*Math.cos(x*.18+z*.11)
      tint.copy(shade).lerp(snow, Math.min(1,height))
      if (y>26) tint.lerp(shade, .28+.26*Math.sin(x*.074+z*.029))
      vertices.push(x,y,z)
      colors.push(tint.r,tint.g,tint.b)
      if (row && col) {
        const i = col+row*(cols+1), j = i-cols-1
        faces.push(j-1,i-1,j,j,i-1,i)
      }
    }
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(vertices,3))
  geometry.setAttribute('color',new Float32BufferAttribute(colors,3))
  geometry.setIndex(faces)
  geometry.computeVertexNormals()
  const ground = new Mesh(geometry,new MeshLambertMaterial({vertexColors:true}))
  ground.name = 'Citadel · Windblown snow'
  ground.receiveShadow = true
  root.add(ground)
}

function fir(detailed: boolean) {
  const shape = new PaintedFacets()
  if (!detailed) {
    shape.drum(0,-1,0,2.5,.1,9,5,0x56748e)
    shape.drum(0,3.8,0,1.72,.04,8,5,0xb8cedd,.43)
    return shape.geometry()
  }
  shape.drum(0,-2,0,.42,.18,8,5,0x473738)
  for (let i=0; i<6; i++) {
    const edge: Point[] = []
    const h = .63 + i*1.53
    for (let j=0; j<14; j++) {
      const a = i-j*Math.PI/7
      const reach = (2.65-.33*i)*(j%2 ? .61 : 1+.19*Math.cos(j*2+i))
      edge.push([reach*Math.cos(a),h+(j%2?.68:0)+.36*Math.sin(j*8+i),reach*Math.sin(a)])
    }
    for (let j=0; j<14; j++) {
      const color = j%2 ? 0x7894a8 : 0xc3d8e6
      shape.face([edge[j],edge[(j+1)%14],[0,h+3.85,0]],color,.57+i*.095)
    }
  }
  return shape.geometry()
}

// Scattered copses leave the saddle and the middle of the open plain bare.
function addFirs(root: Group) {
  const near = fir(true), far = fir(false)
  const material = new MeshLambertMaterial({vertexColors:true,side:DoubleSide})
  const pose = new Object3D()
  let seed = 2773
  const random = () => ((seed = Math.imul(seed,1664525)+1013904223)>>>0)/4294967296
  const groups = [
    [51,-62,24,38], [-86,-99,38,86], [183,-85,39,56], [-262,-112,70,131],
    [-195,-252,52,56], [189,-345,75,120], [-405,-325,54,91], [-30,-426,52,62],
    [-357,-649,58,91], [91,-642,60,81], [-314,-847,71,119], [17,-760,51,78],
    [79,-1074,68,94], [452,-825,64,103], [314,-1152,67,113],
  ]
  for (const [cx,cz,radius,count] of groups) {
    const lod = new LOD()
    lod.position.set(cx,0,cz)
    const matrices = []
    for (let i=0; i<count; i++) {
      const a = random()*Math.PI*2, r = radius*Math.sqrt(random())
      const dx = r*Math.cos(a), dz = r*Math.sin(a), x = cx+dx, z = cz+dz
      if (Math.abs(z-curtain)<23 || castles.some(([bx,bz,s])=>Math.hypot(x-bx,z-bz)<56*s)) continue
      pose.position.set(dx,frostGround(x,z)-.8,dz)
      pose.rotation.set(.07*(random()-.5),a,.13*(random()-.45))
      pose.scale.setScalar(.4+random()*1.1)
      pose.updateMatrix()
      matrices.push(pose.matrix.clone())
    }
    for (const geometry of [near,far]) {
      const batch = new InstancedMesh(geometry,material,matrices.length)
      matrices.forEach((m,i)=>batch.setMatrixAt(i,m))
      geometry.addEventListener('dispose',()=>batch.dispose())
      lod.addLevel(batch,geometry===near?0:226,.1)
    }
    lod.addLevel(new Group(),820,.1)
    root.add(lod)
  }
}

function addRuins(root: Group) {
  const ruins = new PaintedFacets()
  const slate = 0x49586e, snow = 0xcfdeee, stone = 0x7c8698
  for (const [cx,cz,size] of [[-52,-66,.8],[92,-67,.58],[-267,-357,1.2],[46,-312,1],
    [-315,-734,1.35],[78,-841,.85],[210,-1041,1.15],[445,-907,.82]]) {
    const y = frostGround(cx,cz)
    // A fractured vaulted gatehouse, with snow settling on exposed joints.
    ruins.arch(cx,y+9*size,cz,8*size,2.6*size,5*size,0,2.23,13,[slate,stone,stone],.009)
    for (const side of [-1,1]) {
      const x = cx+9.3*size*side
      const height = (side<0 ? 6 : 10)*size
      ruins.box(x,y-7,cz,3.4*size,height+7,6*size,stone)
      ruins.box(x,y+height-.6,cz,4.6*size,.76,6.8*size,slate)
      ruins.box(x,y+height,cz,4.5*size,.44,6.7*size,snow)
      for (let j=0;j<6;j++) {
        const px = x+side*(4+j*3.3)*size
        const top = y+(4.4-.71*j+Math.sin(j*7+side))*size
        ruins.box(px,y-6,cz,3.18*size,Math.max(1,top-y+6),4.6*size,slate)
        ruins.box(px,top,cz,3.4*size,.67,5*size,snow)
      }
    }
  }
  root.add(new Mesh(ruins.geometry(),new MeshLambertMaterial({vertexColors:true})))
}

export function addSnowfield(root: Group): void {
  addDrifts(root)
  addFrostCitadel(root)
  addFirs(root)
  addRuins(root)
}
