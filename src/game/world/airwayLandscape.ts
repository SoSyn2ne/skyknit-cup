import { BufferGeometry, Color, Float32BufferAttribute, Group, Mesh, MeshBasicMaterial, PlaneGeometry, Uint16BufferAttribute } from 'three'
import type { RenderQualityTier } from '../quality/qualityPolicy'
import { OPEN_WORLD_REGIONS } from './openWorldRegions'
import { plantEstuary } from './airwayPlanting'
import { AIRWAY_SITES } from './airwayAtlas'
import { getWindmillVillageGroundHeight } from './windmillVillage'

// The flight corridors follow the estuary floor. The skyline rises on its shoulders.
const WEST = -1024
const NORTH = -1472
const STEP = 16
const TILE = 16
const SEA = -18
const smoothstep = (low: number, high: number, value: number) => {
  const t = Math.max(0, Math.min(1, (value-low)/(high-low)))
  return t*t*(3-2*t)
}
const hillWeight = (x: number, z: number, dx: number, dz: number) => Math.exp(-(x*x/(dx*dx) + z*z/(dz*dz)))

const peaks = [
  [-410,-980,144,240,158], [-540,-625,130,197,100], [-330,-245,108,190,92],
  [856,-739,140,300,156], [775,-316,93,157,72], [890,93,142,279,132],
  [220,-1090,195,93,115], [504,448,211,95,102], [-72,373,187,113,86],
] as const
const headlands = AIRWAY_SITES.filter(site =>
  site.id === 'bluecloth-beacon' || site.id === 'reed-belfry' ||
  site.id === 'kiln-headland' || site.id === 'chartmakers-quay')

function relief(x: number, z: number): number {
  const channel = 205 + 126*Math.sin((z+190)*.005) + 63*Math.sin(z*.0102)
  const westFork = -125 + .36*(z+440) + 59*Math.sin(z*.007)
  const eastFork = 484 + 69*Math.sin((z+600)*.0076)
  const river = Math.min(Math.abs(x-channel), Math.abs(x-westFork)*1.58, Math.abs(x-eastFork)*1.28)
  const shelf = smoothstep(16,68,river)
  const folds = Math.sin(.008*x+.006*z) + .64*Math.sin(.020*x-.012*z) + .22*Math.cos(.038*z+.024*x)
  let h = -32 + 32*shelf + folds*(3+6*shelf)
  // Long oblique mountain chains, with saddles that break the horizon.
  for (const [px,pz,rx,rz,height] of peaks) {
    const along = (x-px) + .29*(z-pz)
    h += height*hillWeight(along,z-pz,rx,rz)*(.88+.10*Math.sin(.036*x+.019*z))
  }
  // The canal under the aqueduct cuts across a raised bank into the eastern inlet.
  const crossCanal = Math.abs(z + 607 + (x-596)*.22)
  const reach = hillWeight(x-587,z+607,109,69)
  const bank = smoothstep(11,35,crossCanal)
  h += ((-33 + bank*57) - h) * reach
  for (const site of headlands) {
    const spur = hillWeight(x-site.position.x+16,z-site.position.z+12,72,53)
    h += Math.max(0,site.position.y-10-h)*spur
  }
  // Preserve the approaches to authored landing pads, including older saved routes.
  for (const { landingPad } of OPEN_WORLD_REGIONS) {
    const distance = Math.hypot(x-landingPad.position.x,z-landingPad.position.z)
    if (distance < 105) h -= Math.max(0,h-landingPad.position.y+5) * (1-smoothstep(45,105,distance))
  }
  // Leave approaches to authored landmarks open, while grounding their piers.
  for (const site of AIRWAY_SITES) {
    const distance = Math.hypot(x-site.position.x,z-site.position.z)
    if (distance >= 86) continue
    const weight = 1-smoothstep(25,86,distance)
    h += (Math.min(h,site.position.y-14)-h)*weight
  }
  const canyon = getWindmillVillageGroundHeight(x,z)
  if (canyon !== null) h = Math.min(h,canyon-3.5)
  return h
}

const X_TILES = 9, Z_TILES = 9
const stride = X_TILES*TILE+1

// Keep the full perimeter in a distant tile so adjacent fine and coarse meshes share their seam.
function distantTileIndex() {
  const indices: number[] = []
  const at = (x: number, z: number) => z*(TILE+1)+x
  for (let z=0; z<TILE; z+=4) for (let x=0; x<TILE; x+=4) {
    const rim = [at(x,z)]
    if (x === 0) for (let j=1; j<4; j++) rim.push(at(x,z+j))
    rim.push(at(x,z+4))
    if (z+4 === TILE) for (let j=1; j<4; j++) rim.push(at(x+j,z+4))
    rim.push(at(x+4,z+4))
    if (x+4 === TILE) for (let j=3; j>0; j--) rim.push(at(x+4,z+j))
    rim.push(at(x+4,z))
    if (z === 0) for (let j=3; j>0; j--) rim.push(at(x+j,z))
    const center = at(x+2,z+2)
    for (let j=0; j<rim.length; j++) indices.push(center,rim[j],rim[(j+1)%rim.length])
  }
  return new Uint16BufferAttribute(indices,1)
}

export function updateAirwayTerrainDetail(root: Group, x: number, z: number, tier: RenderQualityTier): void {
  const range = tier === 'low' ? 330 : 530
  for (const tile of root.children) {
    const data = tile.userData
    if (!(tile instanceof Mesh) || !data.fineIndex) continue
    const far = Math.hypot(x-data.centerX,z-data.centerZ) > range
    tile.geometry.setIndex(far ? data.distantIndex : data.fineIndex)
  }
}

let field: Float32Array | undefined
function heights(): Float32Array {
  if (!field) {
    field = new Float32Array(stride*(Z_TILES*TILE+1))
    for (let row=0; row<=Z_TILES*TILE; row++) for (let col=0; col<stride; col++) {
      field[row*stride+col] = relief(WEST+col*STEP,NORTH+row*STEP)
    }
  }
  return field
}

/** Same two triangles per cell as the rendered terrain. Native canyon terrain wins along the cliff lip. */
export function getAirwaySurfaceHeight(x: number, z: number): number | null {
  const u = (x-WEST)/STEP, v = (z-NORTH)/STEP
  const col = Math.floor(u), row = Math.floor(v)
  if (col < 0 || row < 0 || col >= stride-1 || row >= Z_TILES*TILE) return null
  const map = heights()
  const i = row*stride+col
  const a = map[i], b = map[i+1], c = map[i+stride], d = map[i+stride+1]
  const tx = u-col, tz = v-row
  const hillside = tx+tz<=1 ? a+(b-a)*tx+(c-a)*tz : d+(c-d)*(1-tx)+(b-d)*(1-tz)
  return Math.max(SEA, hillside, getWindmillVillageGroundHeight(x,z) ?? -Infinity)
}

export function createAirwayLandscape(): Group {
  const root = new Group()
  root.name = 'Airway estuary and highlands'
  const map = heights()
  const land = new MeshBasicMaterial({ vertexColors: true })
  const grass = new Color(0x75865f), heath = new Color(0x99936d), shore = new Color(0xb8a485)
  const slate = new Color(0x626377), highStone = new Color(0xa49aa1), ash = new Color(0x726463)
  const tint = new Color()
  const distantIndex = distantTileIndex()
  for (let tz=0; tz<Z_TILES; tz++) for (let tx=0; tx<X_TILES; tx++) {
    const vertex: number[]=[], rgb: number[]=[], faces: number[]=[]
    for (let j=0; j<=TILE; j++) for (let k=0; k<=TILE; k++) {
      const col=tx*TILE+k, row=tz*TILE+j, i=row*stride+col
      const x=WEST+col*STEP, z=NORTH+row*STEP, y=map[i]
      const dx = (map[row*stride+Math.min(stride-1,col+1)]-map[row*stride+Math.max(0,col-1)])/(2*STEP)
      const dz = (map[Math.min(Z_TILES*TILE,row+1)*stride+col]-map[Math.max(0,row-1)*stride+col])/(2*STEP)
      const slope = Math.hypot(dx,dz)
      const patches = .50+.27*Math.cos(x*.018+z*.015)+.19*Math.sin(z*.031-x*.021)
      tint.copy(grass).lerp(heath,patches).lerp(ash,.72*hillWeight(x+249,z+808,200,173))
        .lerp(slate,smoothstep(.30,.80,slope)*.86).lerp(highStone,smoothstep(50,106,y)*.79)
        .lerp(shore,(1-smoothstep(0,8,Math.abs(y-SEA)))*.86)
        .multiplyScalar(.91 + Math.max(-.18,Math.min(.17, dx*.19+dz*.10)))
      vertex.push(x,y,z)
      rgb.push(tint.r,tint.g,tint.b)
      if (j<TILE && k<TILE) {
        const a=j*(TILE+1)+k, c=a+TILE+1
        faces.push(a,c,a+1,a+1,c,c+1)
      }
    }
    const geo = new BufferGeometry()
    geo.setAttribute('position',new Float32BufferAttribute(vertex,3))
    geo.setAttribute('color',new Float32BufferAttribute(rgb,3))
    geo.setIndex(faces)
    const tile = new Mesh(geo,land)
    tile.name = `EstuaryTile-${tx}-${tz}`
    tile.userData = {
      centerX: WEST+(tx+.5)*TILE*STEP, centerZ: NORTH+(tz+.5)*TILE*STEP,
      fineIndex: geo.index, distantIndex,
    }
    root.add(tile)
  }
  plantEstuary(root, getAirwaySurfaceHeight, SEA)
  // A fixed water plane intersects the terrain at tide level, so every inlet has a real shoreline.
  const water = new Mesh(new PlaneGeometry(4200,4200),new MeshBasicMaterial({color:0x598889}))
  water.name = 'Tidal inlets'
  water.rotation.x = -Math.PI/2
  water.position.set(120,SEA,-300)
  root.add(water)
  return root
}
