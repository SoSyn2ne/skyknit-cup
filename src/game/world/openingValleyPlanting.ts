import {
  BufferGeometry, DataTexture, DoubleSide, Float32BufferAttribute, Group,
  LinearFilter, LinearMipmapLinearFilter, Mesh, MeshBasicMaterial, SRGBColorSpace, type Vector3,
} from 'three'
import { PaintedFacets, type Point } from './airwayStonework'
import { WORLD_ISLANDS } from './worldLayout'
import { lakeRouteDistance, openingRenderedGroundHeight, openingRiverX } from './openingValleyTerrain'

type Species = 'fir' | 'larch'
interface Tree {
  x: number
  z: number
  y: number
  width: number
  height: number
  angle: number
  variant: number
  tint: number
  kind: Species
}

type Stand = [x: number, z: number, width: number, length: number, count: number, maxHeight: number, larchFraction: number]

// Fir thickets hug the shaded bank. Larch occupy the sunny broken slopes and clearings.
const stands: Stand[] = [
  [-54,-11,20,18,53,14,.08], [-64,-49,32,35,97,16,.09], [-47,-90,16,22,52,13,.16],
  [-78,-107,32,28,87,16,.68], [-40,-139,23,24,65,13,.24], [-54,-170,29,20,67,14,.23],
  [59,-35,24,25,59,12,.20], [77,-77,34,33,86,15,.71], [84,-121,32,30,84,16,.62],
  [75,-162,23,20,55,15,.23], [-72,-197,36,35,92,18,.33], [-80,-252,35,40,102,17,.27],
  [106,-205,22,33,71,15,.17], [100,-270,40,44,93,16,.19],
  [-123,-288,54,47,125,15,.12], [132,-326,55,53,131,16,.18], [-84,-352,42,39,96,15,.11],
  [-144,-118,40,66,116,14,.08], [172,-75,48,65,103,12,.21],
  [239,-373,55,58,129,14,.19], [-153,-485,67,72,117,14,.18],
]
// Outcrops and headlands carry the same trees as the riverbanks.
const lakeside: Stand[] = [
  [-105,-580,72,152,245,20,.13], [276,-870,158,66,265,21,.43],
  [475,-495,125,72,315,23,.28], [618,-857,129,56,218,20,.15],
  [973,-602,85,154,292,21,.52], [766,-278,115,69,232,21,.16],
  [10,-710,115,110,385,17,.32], [185,-443,105,84,304,17,.19],
  [382,-937,218,72,452,19,.12], [661,-775,113,79,345,17,.37],
  [647,-448,89,115,334,16,.15], [1020,-397,95,154,442,19,.31],
]
for (const {center, collisionRadius: r} of WORLD_ISLANDS) {
  if (r && center.z <= -300) lakeside.push([center.x, center.z, r*1.7, r*1.7, 65, 14, .32])
}
const tau = Math.PI * 2
const cellW = 128, cellH = 256, columns = 4

function randomSource(seed: number) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
}

/** Each cell is one original conifer portrait. Sweep each radial limb, then
 * paint its pendant branchlets and needles from the rear of the crown forward. */
function woodlandAtlas(): DataTexture {
  const width = cellW * columns, height = cellH * 2
  const pixels = new Uint8Array(width * height * 4)
  for (let variant = 0; variant < 8; variant++) {
    const larch = variant >= columns
    const random = randomSource(87059 + variant * 637)
    const ox = (variant % columns) * cellW, oy = Math.floor(variant / columns) * cellH
    const palette = larch
      ? [0x644937, 0x816139, 0x9a7137, 0xb38740, 0xcb9a47, 0xdaae57, 0xe2be71]
      : [0x213b39, 0x2c4843, 0x35564c, 0x466450, 0x59765a, 0x778965, 0x99926a]

    function stroke(x0: number, y0: number, x1: number, y1: number, radius: number, rgb: number) {
      const dx = x1-x0, dy = y1-y0
      const length2 = Math.max(.01, dx*dx + dy*dy)
      const padding = radius + 1
      const left = Math.max(1, Math.floor(Math.min(x0,x1)-padding))
      const right = Math.min(cellW-2, Math.ceil(Math.max(x0,x1)+padding))
      const top = Math.max(1, Math.floor(Math.min(y0,y1)-padding))
      const bottom = Math.min(cellH-2, Math.ceil(Math.max(y0,y1)+padding))
      const red = rgb >> 16, green = (rgb >> 8) & 255, blue = rgb & 255
      for (let y=top; y<=bottom; y++) for (let x=left; x<=right; x++) {
        const t = Math.max(0, Math.min(1, ((x-x0)*dx+(y-y0)*dy)/length2))
        const dist = Math.hypot(x-x0-t*dx, y-y0-t*dy)
        const coverage = Math.min(1, radius*(1-.55*t) + .7 - dist)
        if (coverage <= 0) continue
        const i = ((y+oy)*width+x+ox)*4
        const old = pixels[i+3]/255*(1-coverage), alpha = coverage+old
        pixels[i] = (red*coverage+pixels[i]*old)/alpha
        pixels[i+1] = (green*coverage+pixels[i+1]*old)/alpha
        pixels[i+2] = (blue*coverage+pixels[i+2]*old)/alpha
        pixels[i+3] = alpha*255
      }
    }
    const lean = (random()-.5)*11
    const trunkX = (t: number) => 62 + lean*t + 1.8*Math.sin(t*5.7+variant)*t
    for (let k=0; k<11; k++) {
      const t=k/11, end=(k+1)/11
      stroke(trunkX(t),252-247*t,trunkX(end),252-247*end,2.25-1.45*t,0x695440)
    }
    interface Bough { t: number; angle: number; extent: number; drop: number }
    const boughs: Bough[] = []
    const whorls = larch ? 30 : 37
    for (let i=0; i<whorls; i++) {
      const t = .12+.862*(i+.55*random())/whorls
      const spread = 59*Math.pow(1-t,.71)*Math.min(1,.63+(t-.12)*3.7)
      for (let arm=0; arm<4; arm++) {
        boughs.push({t, angle:i*2.39996+arm*tau/4+random()*.69,
          extent:spread*(.71+.38*random()), drop:(larch? .13:.26)+random()*.17})
      }
    }
    boughs.sort((a,b)=>Math.sin(a.angle)-Math.sin(b.angle))
    for (const {t,angle,extent,drop} of boughs) {
      const side = Math.cos(angle), depth = Math.sin(angle)
      const originX = trunkX(t), originY = 251-246*t
      const reachX = extent*side, fall = extent*(drop + .13*depth)
      const bow = extent*(larch?.13:.20)
      const atY = (s: number) => originY+fall*s+bow*Math.sin(s*Math.PI)
      const mx=originX+reachX*.54, my=atY(.54), ex=originX+reachX, ey=atY(1)
      const grade = Math.max(1, Math.min(4, Math.round(2.1-side*.90+depth*.64+random()*.68)))
      stroke(originX,originY,mx,my,1.4,depth>0 ? 0x64533f : palette[0])
      stroke(mx,my,ex,ey,1,palette[grade-1])
      const sprays = 5+Math.round(extent*(larch?.19:.27))
      for (let j=0; j<sprays; j++) {
        const s=(j+.27*random())/sprays, x=originX+reachX*s, y=atY(s)
        const mass=(.26+.70*(1-s))*(.54+extent/64)
        const fringe=(larch?8.5:10.6)*mass*(.7+.66*random())
        const drift=(side*.67+(.5-random())*.95)*fringe
        const tx=x+drift, ty=y+fringe*(.77+.46*random())
        stroke(x,y,tx,ty,(larch?1.38:2.18)*mass+.50,palette[grade-1])
        stroke(x+.35,y-.46,tx+drift*.16,ty-1.0,1.02*mass+.34,palette[grade])
        for (let n=0; n<4; n++) {
          const u=(n+random()*.5)/4, nx=x+(tx-x)*u, ny=y+(ty-y)*u
          const length=(1.7+random()*2.7)*mass
          const offset=(n%2===0?-1:1)*length+side*.55
          stroke(nx,ny,nx+offset,ny+length*(larch?.56:.85),.53+mass*.32,
            palette[Math.min(6,grade+(n===0&&side<.2?2:0))])
        }
      }
    }
  }
  const texture = new DataTexture(pixels,width,height)
  texture.name = 'Alpine fir and autumn larch portraits'
  texture.colorSpace = SRGBColorSpace
  texture.magFilter = LinearFilter
  texture.minFilter = LinearMipmapLinearFilter
  texture.generateMipmaps = true
  texture.needsUpdate = true
  return texture
}

function gatherTrees(): Tree[] {
  const trees: Tree[] = []
  const occupied = new Map<string, Tree[]>()
  const allStands = stands.concat(lakeside)
  allStands.forEach(([cx,cz,rx,rz,count,maxHeight,larchFraction], index) => {
    const random = randomSource(5843+index*8339)
    let accepted=0
    for (let i=0; i<count*6 && accepted<count; i++) {
      const angle=random()*tau, r=Math.sqrt(random())
      const z=cz+Math.sin(angle)*rz*r
      const x=cx+Math.cos(angle)*rx*r + Math.sin(z*.058)*rx*.17
      const h=maxHeight*(.33+random()*.61)*(1.05-.18*r)
      const width=h*(.20+random()*.124)
      const fallsLine=38*Math.max(0,Math.min(1,-z/199))
      const lake = index >= stands.length
      if (!lake && (Math.abs(x)<(z < -190 ? 25 : 12)+width ||
          (x>0 && z>-215 && x<fallsLine+7+width) ||
          (x>16 && x<88 && z>-242 && z< -177) ||
          Math.abs(x-openingRiverX(z))<width+4)) continue
      const y=openingRenderedGroundHeight(x,z)
      if (lake && y + h > 6 && lakeRouteDistance(x, z) < 29) continue
      if (y < (lake ? -44 : -3.9) || Math.hypot(openingRenderedGroundHeight(x+1,z)-y,
        openingRenderedGroundHeight(x,z+1)-y)>1.20) continue
      // Crowns and saplings overlap at the boughs, but keep individual stems distinct.
      const sx=Math.floor(x/7), sz=Math.floor(z/7)
      let blocked=false
      for (let ix=sx-1;ix<=sx+1&&!blocked;ix++) for (let iz=sz-1;iz<=sz+1;iz++) {
        if (occupied.get(ix+','+iz)?.some(t=>Math.hypot(t.x-x,t.z-z)<(width+t.width)*.44)) {
          blocked=true
          break
        }
      }
      if (blocked) continue
      const larch=random()<larchFraction
      const tree: Tree = {x,z,y,height:h,width,angle:(random()-.5)*.85,
        variant:(larch?4:0)+Math.floor(random()*4),kind:larch?'larch':'fir',tint:.79+random()*.23}
      const key=sx+','+sz
      if (!occupied.has(key)) occupied.set(key,[])
      occupied.get(key)!.push(tree)
      trees.push(tree)
      accepted++
    }
  })
  // The river narrows between two stands of amber larch. Their trunks are
  // beyond the flying line and stay put after the dragon has passed.
  const banks = [
    [-26, -218, 18], [-31, -214, 13], [-29, -224, 15], [-34, -226, 19],
    [-38, -220, 12], [-33, -234, 11], [-26, -229, 9], [-43, -226, 16],
    [24, -222, 14], [26, -226, 18], [28, -230, 13], [26, -232, 11],
  ]
  for (const [i, [x, z, height]] of banks.entries()) {
    trees.push({x, z, y: openingRenderedGroundHeight(x, z), width: height * .25, height,
      angle: .36 * Math.sin(i * 2.1), kind: 'larch', tint: 1.27, variant: 4 + i % 4})
  }
  return trees
}

function crowns(trees: Tree[], material: MeshBasicMaterial, detailed: boolean): Mesh {
  const xyz: number[] = [], uv: number[] = [], rgb: number[] = [], indices: number[] = []
  const nearProfile = [[0,.13],[.15,.84],[.34,1],[.69,.62],[1,.13]]
  const farProfile = [[0,1],[1,1]]
  for (const tree of trees) {
    const {x,y,z,width,height,angle,variant,tint} = tree
    const profile = detailed ? nearProfile : farProfile
    // Two crossed views intersect in the trunk. Taper off the unused transparent corners
    // before rasterization to keep dense woods cheap along the valley floor.
    for (let plane=0; plane<2; plane++) {
      const theta=angle+(plane===0?0:Math.PI*.48)
      const dx=Math.cos(theta)*width*1.06, dz=Math.sin(theta)*width*1.06
      const cell=(variant%4+(plane===0?0:1))%4
      const vCell=Math.floor(variant/4)
      const nearTrunk=xyz.length/3
      for (const [v,halfWidth] of profile) {
        for (const side of [-1,1]) {
          xyz.push(x+dx*side*halfWidth,y-.25+height*v,z+dz*side*halfWidth)
          uv.push((cell+.5+side*halfWidth*.497)/4,(vCell+.998-v*.996)/2)
          const warm = .78 * v * (1.3 - side * halfWidth * .5)
          const light = tint * (.38 + .62*v)
          rgb.push(light*(.82+.66*warm),light*(.96+.19*warm),light*(1.2-.33*warm))
        }
      }
      for (let j=0;j<profile.length-1;j++) {
        const a=nearTrunk+j*2
        indices.push(a,a+1,a+2,a+2,a+1,a+3)
      }
    }
  }
  const g=new BufferGeometry()
  g.setAttribute('position',new Float32BufferAttribute(xyz,3))
  g.setAttribute('uv',new Float32BufferAttribute(uv,2))
  g.setAttribute('color',new Float32BufferAttribute(rgb,3))
  g.setIndex(indices)
  g.computeBoundingSphere()
  const mesh=new Mesh(g,material)
  mesh.name=detailed ? 'Near crowns' : 'Distant crowns'
  return mesh
}

// An open fan of slender cut leaves breaks up the grassy margins of the oldest stands.
function fern(facets: PaintedFacets, x: number, z: number, size: number, phase: number) {
  const y = openingRenderedGroundHeight(x, z)
  for (let i = 0; i < 5; i++) {
    const angle = phase + i * tau / 5
    const dx = Math.cos(angle) * size, dz = Math.sin(angle) * size
    const vertex = (along: number, side: number, height: number): Point =>
      [x + dx * along - dz * side, y + size * height, z + dz * along + dx * side]
    const foot = vertex(0, 0, -.08), rib = vertex(.57, 0, .57), tip = vertex(1, 0, .34)
    const green = i % 2 ? 0x76814a : 0x697b4c
    facets.face([foot, vertex(.49, .20, .39), rib], green, .94)
    facets.face([foot, rib, vertex(.42, -.17, .36)], green, .84)
    facets.face([rib, vertex(.72, .13, .45), tip], green)
    facets.face([rib, tip, vertex(.73, -.14, .46)], green, .88)
  }
}

// The setting light projects an irregular patch through the crown. Soft edges,
// breaks and the unshadowed grass between stems stay visible even on low tier.
function forestFloor(trees: Tree[]): Mesh {
  const positions: number[] = [], colors: number[] = [], indices: number[] = []
  const cross = [-1, -.46, .33, 1]
  trees.forEach(({ x, z, height, width, kind }, n) => {
    const stride = z > -145 && Math.abs(x) < 58 ? (height > 13 ? 2 : 3) : 7
    if (z < -261 || n % stride !== 0) return
    const first = positions.length / 3, seed = n * 2.39996
    const long = height * (1.24 + .21 * Math.sin(seed))
    const end = [.10, .71, 1, .78, .48, .06]
    for (let row = 0; row < end.length; row++) {
      const t = row / (end.length - 1)
      const drift = width * .19 * Math.sin(seed + t * 8)
      for (let j = 0; j < cross.length; j++) {
        const s = cross[j]
        const w = drift + s * width * end[row] * (1 + .19 * Math.cos(row * 2.2 + j + seed))
        const along = long * (t - .09)
        const px = x + .70 * along - .71 * w
        const pz = z + .71 * along + .70 * w
        const py = openingRenderedGroundHeight(px, pz)
        positions.push(px, py + .047, pz)
        const edge = j === 0 || j === cross.length - 1 || row === end.length - 1
        const alpha = edge || py < -4.86 ? 0 : (.23 + .14 * (1 - t)) * (.70 + .30 * Math.sin(seed + row * 2.2 + j))
        colors.push(.023, .040, .050, alpha * (kind === 'fir' ? 1 : .85))
        if (row > 0 && j > 0) {
          const d = first + row * cross.length + j, a = d - cross.length - 1
          indices.push(a, d, a + 1, a, d - 1, d)
        }
      }
    }
  })
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new Float32BufferAttribute(positions, 3))
  geometry.setAttribute('color', new Float32BufferAttribute(colors, 4))
  geometry.setIndex(indices)
  geometry.computeBoundingSphere()
  const material = new MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 })
  const mesh = new Mesh(geometry, material)
  mesh.name = 'Broken woodland shade'
  return mesh
}


function barkAndFerns(near: Tree[]) {
  const details=new PaintedFacets()
  const random=randomSource(19793)
  for (const {x,y,z,width,height,angle,kind} of near) {
    const bark=kind==='fir'?0x55493e:0x70604b
    const foot: Point[]=[], top: Point[]=[]
    for (let k=0;k<5;k++) {
      const a=angle-tau*k/5, dx=Math.cos(a), dz=Math.sin(a)
      foot.push([x+dx*height*.015,y-.42,z+dz*height*.015])
      top.push([x+dx*height*.008,y+height*.40,z+dz*height*.008])
    }
    for (let k=0;k<5;k++) {
      const j=(k+1)%5
      details.face([foot[k],foot[j],top[j],top[k]],bark,.77-.20*Math.cos(angle-tau*(k+.5)/5))
    }
    if (random()<.38) fern(details,x+width*.75,z+width*.4,.7+random()*.7,random()*tau)
  }
  const forestLitter=new Mesh(details.geometry(),new MeshBasicMaterial({vertexColors:true,side:DoubleSide}))
  forestLitter.name='Bark and understorey'
  return forestLitter
}

export function createOpeningValleyPlanting() {
  const root=new Group()
  root.name='First river valley woodlands'
  const trees=gatherTrees()
  const atlas=woodlandAtlas()
  const foliage=new MeshBasicMaterial({map:atlas, vertexColors:true, side:DoubleSide, alphaTest:.30})
  foliage.addEventListener('dispose',()=>atlas.dispose())
  // Both levels use the same tree centres and atlas. Switching changes the
  // cropped geometry and the trunk detail without moving canopy silhouettes.
  const bands: { near: Mesh; far: Mesh; litter: Mesh; center: Vector3 }[]=[]
  const patches = new Map<string, Tree[]>()
  for (const tree of trees) {
    const key = Math.round(tree.x / 180) + ',' + Math.floor((tree.z + 40) / 100)
    const patch = patches.get(key)
    if (patch) patch.push(tree)
    else patches.set(key, [tree])
  }
  for (const patch of patches.values()) {
    const near=crowns(patch,foliage,true)
    const far=crowns(patch,foliage,false)
    const litter=barkAndFerns(patch)
    const center=far.geometry.boundingSphere!.center
    bands.push({ near, far, litter, center })
    root.add(near,far,litter)
  }
  const shade=forestFloor(trees)
  root.add(shade)
  function update(eye: Vector3, tier: 'low'|'high') {
    const range=tier==='high'?168:84
    for (const { near, far, litter, center } of bands) {
      const distance=eye.distanceTo(center)
      near.visible=distance<range+(near.visible?12:0)
      // At this distance the local mist completely covers the canopy.
      far.visible=!near.visible && distance < 840
      litter.visible=near.visible&&tier==='high'
    }
    shade.visible=eye.z>-490 && Math.abs(eye.x)<380
  }
  return {root,update}
}
