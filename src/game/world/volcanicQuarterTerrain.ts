import { getAirwaySurfaceHeight } from './airwayLandscape'
import type { PaintedFacets, Point } from './airwayStonework'
import { villagePalette } from './villageHomes'

const SHALE = 0x67646a, ASH = 0xa79883, ASH_GRASS = 0x8f9275
type Ground = (x: number, z: number) => number
type FloorFace = (points: Point[]) => void
type Court = 'kiln' | 'watch' | 'rim'
const courts = {
  kiln: {
    x: 119, z: -756, terraces: [[0, 0, 22, 28, 35], [-49, -11, 22, 19, 36.4], [28, 6, 17, 12, 32.9],
    [-25, 13.8, 23.4, 10.8, 34.7], [10.4, -9.8, 14.4, 13.2, 34.95]],
    slopes: [[0, 0, 35.025, 1], [-43, -11, 36.43, .60]]
  },
  watch: { x: -240, z: -720, terraces: [[-23.4, -17.2, 19.4, 12.6, 27.1]], slopes: [] },
  rim: { x: -240, z: -824, terraces: [[35, -14.2, 17.7, 12.2, 42]], slopes: [] },
} as const

function terrace(art: PaintedFacets | null, ground: Ground, x: number, z: number,
  width: number, depth: number, top: number, floorFace?: FloorFace) {
  const edge = [[-1, -.54], [-.78, -.88], [-.34, -1], [.49, -.95], [.93, -.65], [1, -.14],
  [.86, .78], [.53, .95], [-.37, 1], [-.85, .71], [-1, .3]]
  const course = (spread: number, drop: number): Point[] => edge.map(([u, v], i) => {
    const ledge = Number.isFinite(drop) ? drop : 17
    const fracture = Math.min(1, ledge * .18) * .11 * Math.sin(i * 3.14 + u * 2.31 + ledge * .28)
    const px = x + u * width * (spread + fracture), pz = z + v * depth * (spread + fracture)
    return [px, drop === Infinity ? Math.min(top - 4, ground(px, pz) - 2) :
      top - drop + Math.min(.16 * drop, 1.2) * Math.sin(i * 1.9 + drop * .20), pz]
  })
  // Sheltered residential ground fans outward into fallen scree. At Emberwatch
  // the foot reaches the hillside below the harbour and at Sunheart it joins
  // the flank of the caldera, leaving both native flight beacons above it.
  let previous = course(1.96, Infinity)
  for (const [spread, drop, tint] of [[1.58, 13.8, 0x7d756b], [1.26, 7.6, 0x867d70],
  [1.11, 4.8, 0x88827d], [1.09, 3.7, 0x978b78], [1.065, 2.5, 0x8b8275], [1.052, 1.1, 0x968b74],
  [1.014, .45, ASH], [.985, 0, ASH_GRASS]]) {
    const ring = course(spread, drop)
    for (let i = 0; i < ring.length; i++) {
      const next = (i + 1) % ring.length
      const ledge = [previous[i], ring[i], ring[next], previous[next]]
      art?.face(ledge, drop === 4.8 && i % 4 === 1 ? SHALE : tint, .91 + .1 * Math.cos(i * 2.4))
      floorFace?.(ledge)
    }
    previous = ring
  }
  const cap = [...previous].reverse()
  art?.face(cap, ASH_GRASS)
  floorFace?.(cap)
}

// The inhabited stone terraces expose only a narrow retaining course at the
// brow. Broken basalt and continuous talus take their weight down to native
// terrain. The uneven contour follows the front of the inhabited east slope.
function quarrySlope(art: PaintedFacets | null, ground: Ground, shiftX: number, shiftZ: number,
  high: number, scale: number, floorFace?: FloorFace) {
  const brow = [[-27, 3], [-23, 11], [-17, 17], [-11, 20], [-4, 21.7], [3.5, 21.1], [9.2, 20.4],
  [15.2, 18.5], [21.1, 14.5], [25.5, 8.2], [27, 1]] as const
  const bands = [[0, 0], [2.9, .30], [5.6, .88], [10.2, 1.8], [14.6, 4.8], [19.7, 9.2], [28, 18], [32, 32]]
  const surface: Point[][] = bands.map(([out, drop], row) => brow.map(([v, u], i) => {
    const outer = Math.min(1, out / 13), waviness = Math.sin(i * 2.34 + row * .83)
    const x = shiftX + (u + out + (row ? 1.4 * waviness : -2.4)) * scale
    const z = shiftZ + (v * (1 + .33 * outer) + outer * waviness * 1.2) * scale
    let y = high - drop * scale + outer * .43 * waviness
    if (row >= bands.length - 2) {
      const native = ground(x, z)
      y = row === bands.length - 1 ? native - .84 : Math.max(native - .2, Math.min(y, native + 2.4 * scale))
    }
    return [x, y, z]
  }))
  for (let band = 1; band < surface.length; band++)for (let i = 1; i < brow.length; i++) {
    const a = surface[band - 1][i - 1], b = surface[band - 1][i], c = surface[band][i], d = surface[band][i - 1]
    floorFace?.([a, b, c, d])
    if (!art) continue
    const s = brow[i][0], lane = Math.abs(s - 5) < 9 && band < 5
    const colors = lane ? [0xb59c83, 0xae9680, villagePalette.paving, 0xbba38d] :
      band < 4 ? [0x939379, 0xa09d81, ASH_GRASS, 0x9f967c] : [0x797476, villagePalette.stone, 0x857c78, 0x938478]
    art.face([a, b, c], colors[(band + i) % 4]); art.face([a, c, d], colors[(band * 2 + i) % 4])
    const grain = Math.sin(i * 15.19 + band * 3.61)
    if (band < 2 || band > 5 || lane || grain < -.26) continue
    const u = .29 + .23 * Math.cos(i * 5.91 - band), v = .27 + .12 * grain
    const x = a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0])
    const z = a[2] + u * (b[2] - a[2]) + v * (c[2] - a[2])
    const y = a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1])
    const span = (.52 + 1.14 * grain * grain) * scale
    art.drum(x, y - 1.22 * span, z, span * 1.37, span, 1.29 * span, 6, 0x817971, i * .84)
    art.drum(x, y + .07 * span, z, span, span * .43, .36 * span, 6, 0x9d9385, i * .84)
  }
}

export function buildVolcanicCourt(court: Court, art: PaintedFacets | null, floorFace?: FloorFace) {
  const site = courts[court]
  const ground: Ground = (x, z) => getAirwaySurfaceHeight(site.x + x, site.z + z) ?? -18
  for (const [x, z, w, d, y] of site.terraces) terrace(art, ground, x, z, w, d, y, floorFace)
  for (const [x, z, y, s] of site.slopes) quarrySlope(art, ground, x, z, y, s, floorFace)
}

interface FloorTriangle {
  x: number; y: number; z: number
  ux: number; uz: number; vx: number; vz: number
  riseU: number; riseV: number
}
const floorCell = (x: number, z: number) => Math.floor((x + 320) / 10) * 32 + Math.floor((z + 880) / 10)
let floors: Map<number, FloorTriangle[]> | undefined
function compileFloors() {
  const bins = new Map<number, FloorTriangle[]>()
  for (const court of ['kiln', 'watch', 'rim'] as const) {
    const origin = courts[court]
    const face: FloorFace = points => {
      const [ax, ay, az] = points[0]
      for (let i = 1; i + 1 < points.length; i++) {
        const [bx, by, bz] = points[i], [cx, cy, cz] = points[i + 1]
        const dx = bx - ax, dz = bz - az, ex = cx - ax, ez = cz - az, det = dx * ez - dz * ex
        if (Math.abs(det) < .0001) continue
        const triangle = {
          x: origin.x + ax, y: ay, z: origin.z + az, ux: ez / det, uz: -ex / det, vx: -dz / det, vz: dx / det,
          riseU: by - ay, riseV: cy - ay
        }
        const west = Math.floor((origin.x + Math.min(ax, bx, cx)) / 10) * 10
        const north = Math.floor((origin.z + Math.min(az, bz, cz)) / 10) * 10
        for (let x = west; x <= origin.x + Math.max(ax, bx, cx); x += 10)for (let z = north; z <= origin.z + Math.max(az, bz, cz); z += 10) {
          const cell = floorCell(x, z), bucket = bins.get(cell)
          if (bucket) bucket.push(triangle)
          else bins.set(cell, [triangle])
        }
      }
    }
    buildVolcanicCourt(court, null, face)
    if (court === 'kiln') {
      // The rim, deck and six masonry treads have fixed, walkable elevations.
      face([[25.3, 34, .8], [38.7, 34, .8], [38.7, 34, 11.2], [25.3, 34, 11.2]])
      for (let i = 0; i < 6; i++) {
        const x = 24.9 - i * .62, y = 33.72 + i * .22
        face([[x - .34, y, 3.2], [x + .34, y, 3.2], [x + .34, y, 8.8], [x - .34, y, 8.8]])
      }
    }
    if (court === 'watch') face([[-15.5, 26.9, -16.5], [-1.3, 26.9, -16.5], [-1.3, 26.9, -13.5], [-15.5, 26.9, -13.5]])
  }
  return bins
}

/** A height lookup uses the same cap and slope vertices as both render tiers.
 * Areas between the three outposts retain the estuary or caldera's own floor. */
export function getVolcanicQuarterGroundHeight(x: number, z: number): number | null {
  if (x < -304 || x > 190 || z < -868 || z > -691) return null
  floors ??= compileFloors()
  const bucket = floors.get(floorCell(x, z))
  if (!bucket) return null
  let highest = -Infinity
  for (const t of bucket) {
    const dx = x - t.x, dz = z - t.z, u = t.ux * dx + t.uz * dz, v = t.vx * dx + t.vz * dz
    if (u >= -1e-7 && v >= -1e-7 && u + v <= 1.0000001) highest = Math.max(highest, t.y + u * t.riseU + v * t.riseV)
  }
  return highest === -Infinity ? null : highest
}
