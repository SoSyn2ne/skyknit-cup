// Trace the actual low-detail island meshes onto the pilot's chart.
import { readFileSync, writeFileSync } from 'node:fs'
import { Mesh, Vector3 } from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { createServer } from 'vite'

const terrain = {
  'festival-hub': ['FestivalAirfield'],
  'wind-canyon': ['CanyonCliffs'],
  'cloud-ruins': ['FloatingSlabs', 'CloudTemple'],
  'volcanic-archipelago': ['ObsidianIslands', 'VolcanoCaldera'],
}
const spacing = 5
const map = {}
for (const [region, names] of Object.entries(terrain)) {
  const bytes = readFileSync(new URL(`../public/assets/models/world/${region}-low.glb`, import.meta.url))
  const { scene } = await new GLTFLoader().parseAsync(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset+bytes.byteLength), '')
  scene.updateMatrixWorld(true)
  const cells = new Set()
  scene.traverse(root => {
    if (!names.includes(root.name)) return
    root.traverse(node => {
      if (!(node instanceof Mesh)) return
      const positions = node.geometry.getAttribute('position')
      const vertices = Array.from({ length:positions.count }, (_, index) =>
        new Vector3().fromBufferAttribute(positions,index).applyMatrix4(node.matrixWorld).divideScalar(spacing))
      const indices = node.geometry.index
      for (let i = 0; i < (indices?.count ?? positions.count); i += 3) {
        const triangle = [i,i+1,i+2].map(j => vertices[indices ? indices.getX(j) : j])
        const xs = triangle.map(p => p.x), zs = triangle.map(p => p.z)
        for (let x = Math.floor(Math.min(...xs)); x <= Math.max(...xs); x++) {
          for (let z = Math.floor(Math.min(...zs)); z <= Math.max(...zs); z++) {
            const signs = triangle.map((a,j) => {
              const b = triangle[(j+1)%3]
              return (b.x-a.x)*(z+.5-a.z) - (b.z-a.z)*(x+.5-a.x)
            })
            if (signs.some(v => v > 0) && signs.some(v => v < 0)) continue
            if (signs.some(v => v !== 0)) cells.add(`${x},${z}`)
          }
        }
      }
    })
  })
  const edges = new Map()
  function edge(a,b) {
    const list = edges.get(a) ?? []
    list.push(b)
    edges.set(a,list)
  }
  for (const cell of cells) {
    const [x,z] = cell.split(',').map(Number)
    const corners = [`${x},${z}`,`${x+1},${z}`,`${x+1},${z+1}`,`${x},${z+1}`]
    const neighbors = [`${x},${z-1}`,`${x+1},${z}`,`${x},${z+1}`,`${x-1},${z}`]
    neighbors.forEach((p,i) => { if (!cells.has(p)) edge(corners[i],corners[(i+1)%4]) })
  }
  const paths = []
  while (edges.size) {
    const start = edges.keys().next().value
    const points = []
    let p = start
    do {
      const next = edges.get(p)
      points.push(p.split(',').map(v => Number(v)*spacing))
      const end = next.pop()
      if (!next.length) edges.delete(p)
      p = end
    } while (p !== start)
    const turns = points.filter(([x,z],i) => {
      const a = points[(i+points.length-1)%points.length], b = points[(i+1)%points.length]
      return (x-a[0])*(b[1]-z) !== (z-a[1])*(b[0]-x)
    })
    if (turns.length >= 3) {
      // The grid determines survey precision. Round the turns at cell centres.
      const mid = (a,b) => a.map((v,j) => (v+b[j])/2).join(' ')
      const path = ['M'+mid(turns.at(-1),turns[0])]
      turns.forEach((v,i) => path.push('Q'+v.join(' ')+' '+mid(v,turns[(i+1)%turns.length])))
      paths.push(path.join('')+'Z')
    }
  }
  map[region] = paths.join('')
}

// Clip the same triangles that meet the water in the renderer. Shared interior
// edges cancel, leaving the shoreline and the outer edge of the actual terrain.
function contour(tiles, level) {
  const edges = new Map()
  const key = (p) => `${Math.round(p.x*10)/10},${Math.round(p.z*10)/10}`
  function addEdge(a,b) {
    if (a === b) return
    if (edges.get(b)?.delete(a)) {
      if (!edges.get(b).size) edges.delete(b)
    } else {
      if (!edges.has(a)) edges.set(a,new Set())
      edges.get(a).add(b)
    }
  }
  for (const tile of tiles) {
    const positions = tile.geometry.getAttribute('position')
    const indices = tile.geometry.index
    const vertices = Array.from({ length:positions.count },(_,i) =>
      new Vector3().fromBufferAttribute(positions,i).applyMatrix4(tile.matrixWorld))
    for (let i=0; i<indices.count; i+=3) {
      const triangle = [i,i+1,i+2].map(j => vertices[indices.getX(j)])
      const clipped = []
      for (let j=0; j<3; j++) {
        const a = triangle[j], b = triangle[(j+1)%3]
        if (a.y >= level) clipped.push(key(a))
        if ((a.y < level) !== (b.y < level)) {
          clipped.push(key(a.clone().lerp(b,(level-a.y)/(b.y-a.y))))
        }
      }
      for (let j=0; j<clipped.length; j++) addEdge(clipped[j],clipped[(j+1)%clipped.length])
    }
  }
  const rings = []
  while (edges.size) {
    const start = edges.keys().next().value
    const points = []
    let current = start
    do {
      points.push(current.split(',').map(Number))
      const next = edges.get(current)
      if (!next?.size) throw new Error(`Open contour at ${current} (${level} m)`)
      const end = next.values().next().value
      next.delete(end)
      if (!next.size) edges.delete(current)
      current = end
    } while (current !== start)
    if (points.length < 3) continue
    // At chart scale an error of 1.5 m is below one CSS pixel even at desktop size.
    points.push(points[0])
    const corners = simplify(points,1.5)
    if (corners.length >= 4) rings.push('M'+corners.slice(0,-1).map(p => p.join(' ')).join('L')+'Z')
  }
  return rings.join('')
}

function simplify(points,tolerance) {
  const a = points[0], b = points.at(-1)
  const dx = b[0]-a[0], dz = b[1]-a[1], length2 = dx*dx+dz*dz
  let largest = tolerance, pivot = 0
  for (let i=1; i<points.length-1; i++) {
    const [x,z] = points[i]
    const t = length2 === 0 ? 0 : Math.max(0,Math.min(1,((x-a[0])*dx+(z-a[1])*dz)/length2))
    const error = Math.hypot(x-a[0]-t*dx,z-a[1]-t*dz)
    if (error > largest) { largest = error; pivot = i }
  }
  if (!pivot) return [a,b]
  return [...simplify(points.slice(0,pivot+1),tolerance).slice(0,-1),...simplify(points.slice(pivot),tolerance)]
}

const vite = await createServer({
  server: { middlewareMode:true, hmr:false },
  optimizeDeps: { noDiscovery:true, include:[] },
  cacheDir: 'artifacts/airway-chart-cache',
  logLevel: 'error',
})
try {
  const { createAirwayLandscape } = await vite.ssrLoadModule('/src/game/world/airwayLandscape.ts')
  const landscape = createAirwayLandscape()
  landscape.updateMatrixWorld(true)
  const water = landscape.getObjectByName('Tidal inlets')
  const tiles = landscape.children.filter(node => node.isMesh && node.name.startsWith('EstuaryTile-'))
  if (!water || !tiles.length) throw new Error('Missing estuary terrain or tide plane')
  map.estuary = contour(tiles,water.getWorldPosition(new Vector3()).y)
  map.highlands = contour(tiles,24)
  if (!map.estuary || !map.highlands) throw new Error('Missing land contours')
} finally {
  await vite.close()
}
const output = new URL('../src/game/ui/airwayCoastlines.json', import.meta.url)
const generated = JSON.stringify(map,null,2)+'\n'
if (process.argv.includes('--check')) {
  if (generated !== readFileSync(output,'utf8').replaceAll('\r\n','\n')) throw new Error('Regenerate coastlines with node tools/build-airway-chart.mjs')
} else {
  writeFileSync(output,generated)
}
