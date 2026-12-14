import { DoubleSide, Group, Mesh, MeshBasicMaterial } from 'three'
import { PaintedFacets, type Point } from './airwayStonework'
import { getWindmillVillageGroundHeight } from './windmillVillage'
import { AIRWAY_SITES } from './airwayAtlas'

type Height = (x: number, z: number) => number | null
type Grove = readonly [x: number, z: number, spread: number]

// Plant in sheltered groups. The clearings between them reveal the shape of the river.
const groves: readonly Grove[] = [
  [159,-230,50], [201,-339,57], [136,-272,37], [72,-173,65], [293,-225,56],
  [361,-489,56], [446,-349,61], [535,-475,65], [585,-548,42], [638,-654,53],
  [674,-530,61], [613,-401,72], [370,-700,69], [445,-751,49], [313,-816,76],
  [195,52,63], [290,129,46], [377,62,78], [493,-49,67], [530,112,63],
  [-83,-646,49], [-70,-740,73], [51,-809,52], [-252,-580,81], [214,-577,65],
  [-159,61,73], [18,197,73], [-141,-333,61], [42,-449,73], [285,-400,66],
]
const farms: readonly [x:number,z:number,angle:number][] = [
  [155,-287,-.42], [226,-306,-.42], [323,-424,.27], [578,-554,-.28],
  [630,-570,-.28], [415,-530,.15], [297,82,.18], [422,-80,.46], [111,-146,-.22],
]
const leaves = [0x586b52,0x687953,0x455f54,0x78815a,0x536d5c]
const crops = [0xaea077,0x92955f,0xa38c69,0x839068,0xb1a679]
const soil = 0x8a8166

function randomSequence(seed: number): () => number {
  return () => {
    seed = (Math.imul(seed,1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
}

// Asymmetric foliage, with a dark underside and a sunlit shoulder at the crown.
function plantTree(facets: PaintedFacets, x: number, ground: number, z: number, height: number,
  radius: number, color: number, random: () => number): void {
  const bx = x + radius*.20
  const base = ground-.35
  facets.face([[x-.19,base,z],[x+.21,base,z],[bx+.16,base+height*.67,z],[bx-.14,base+height*.67,z]],0x71634c)
  facets.face([[x,base,z-.18],[x,base,z+.18],[bx,base+height*.67,z+.12],[bx,base+height*.67,z-.12]],0x625945)
  const phase = random()*Math.PI
  const light: Point = [bx+radius*.14,base+height,z-radius*.15]
  const low: Point = [bx,base+height*.37,z]
  const ring: Point[] = []
  const shoulder: Point[] = []
  for (let i=0; i<6; i++) {
    const theta = phase+i*Math.PI/3
    const rx = radius*(.78+random()*.33)*Math.cos(theta)
    const rz = radius*(.73+random()*.31)*Math.sin(theta)
    ring.push([bx+rx,base+height*(.58+random()*.07),z+rz])
    shoulder.push([bx+rx*.65+radius*.12,base+height*(.79+random()*.08),z+rz*.65])
  }
  for (let i=0; i<6; i++) {
    const j=(i+1)%6
    const sun = Math.cos(phase+i*Math.PI/3-.5)
    facets.face([low,ring[i],ring[j]],color,.67+sun*.06)
    facets.face([ring[i],shoulder[i],shoulder[j],ring[j]],color,.90+sun*.14)
    facets.face([shoulder[i],light,shoulder[j]],color,1.09+sun*.08)
  }
}

function field(facets: PaintedFacets, heightAt: Height, cx:number, cz:number, angle:number, index:number, sea:number) {
  const c=Math.cos(angle), s=Math.sin(angle)
  const sample=(u:number,v:number):Point => {
    const x=cx+u*c-v*s, z=cz+u*s+v*c
    return [x,(heightAt(x,z) ?? sea)+.28,z]
  }
  const footprint = [[-25,-16],[0,-16],[27,-16],[-25,0],[0,0],[27,0],[-25,16],[0,16],[27,16]]
  for (const [u,v] of footprint) {
    const [x,y,z] = sample(u,v)
    const grade = Math.hypot((heightAt(x+4,z) ?? sea)-y,(heightAt(x,z+4) ?? sea)-y)/4
    if (grade > .42 || y < sea+2 || getWindmillVillageGroundHeight(x,z)!==null) return
  }
  // Narrow strips follow the rendered ground in both directions, even on a hillside.
  for (let row=0; row<4; row++) {
    const v=-16+row*8, far=27-(row%2)*4
    for (let u=-25; u<far; u+=5) {
      const end = Math.min(u+5,far)
      for (const [lo,hi,tint] of [[0,6.6,crops[(index+row)%crops.length]],[6.6,7.15,soil]]) {
        const corners=[sample(u,v+lo),sample(end,v+lo),sample(end,v+hi),sample(u,v+hi)]
        if (corners.some(p=>p[1]<sea+2)) continue
        facets.face(corners,tint,.98+.018*Math.sin(row*3.4+u*.12))
      }
    }
  }
}

export function plantEstuary(root: Group, heightAt: Height, sea: number): void {
  const material = new MeshBasicMaterial({vertexColors:true,side:DoubleSide})
  const chunks = new Map<string,PaintedFacets>()
  const at = (x:number,z:number) => {
    const key = Math.floor(x/256)+'/'+Math.floor(z/256)
    let chunk=chunks.get(key)
    if (!chunk) {
      chunk=new PaintedFacets()
      chunks.set(key,chunk)
    }
    return chunk
  }
  groves.forEach(([cx,cz,spread],index) => {
    const random=randomSequence((index+7)*7919)
    const facets=at(cx,cz)
    for (let i=0; i<39; i++) {
      const theta=random()*Math.PI*2, distance=Math.sqrt(random())*spread
      const x=cx+Math.cos(theta)*distance, z=cz+Math.sin(theta)*distance*.64
      const ground=heightAt(x,z)
      if (ground===null || ground<sea+.9 || getWindmillVillageGroundHeight(x,z)!==null) continue
      if (AIRWAY_SITES.some(site=>Math.hypot(site.position.x-x,site.position.z-z)<site.radius+12)) continue
      const height=(3+random()*4.8)*(1-distance/spread*.26)
      plantTree(facets,x,ground,z,height,height*(.24+random()*.19),leaves[Math.floor(random()*leaves.length)],random)
    }
  })
  farms.forEach(([x,z,angle],i) => field(at(x,z),heightAt,x,z,angle,i,sea))
  for (const [key,facets] of chunks) {
    const mesh = new Mesh(facets.geometry(),material)
    mesh.name='Estuary groves and fields '+key
    root.add(mesh)
  }
}
