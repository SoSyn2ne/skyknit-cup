import { DoubleSide, Group, LOD, Mesh, MeshBasicMaterial, MeshLambertMaterial } from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'
import { PaintedFacets, type Point } from './airwayStonework'
import { buildVolcanicCourt, getVolcanicQuarterGroundHeight } from './volcanicQuarterTerrain'
export { getVolcanicQuarterGroundHeight } from './volcanicQuarterTerrain'
import { REGIONAL_ACTIVITIES, type QuarterArt } from './regionalActivities'
import { placeVillageHome, villagePalette } from './villageHomes'

const BASALT = 0x474b54, SHALE = 0x67646a, ASH = 0xa79883, SOOT = 0x302f36
const BRICK = 0xb86949, BUFF = 0xd6a276, IRON = 0x53585c, RUST = 0x996449
const COPPER = 0xc48a5c, AQUA = 0x6bb3ae, BLUE = 0x456e7d, IVORY = 0xe3c89a
const FIREBRICKS = [0xb7684b, 0xc9885d, 0xb57956, 0x9c5b48, 0xd49767]
const TAU = Math.PI * 2
type Level = [number, number]
type Home = readonly [kind: Parameters<typeof placeVillageHome>[1], x: number, ground: number, z: number, yaw: number, scale: number]

// Doorways face a shared pedestrian lane. The oven-side dwellings have small
// stone forecourts; the taller potters' galleries are on the sheltered bank.
const houses = {
  kiln: [
    ['weaver', 7.4, 35, 15.9, 2.40, 1.58], ['bakery', 15.8, 35, -5.75, .67, 1.46],
    ['cottage', 15.7, 35, -16.95, .02, 1.18], ['cottage', -15, 35, 11.1, 2.33, 1.35],
    ['weaver', -27.3, 34.7, 18.2, 2.68, 1.43], ['cottage', -38, 34.7, 15.0, 2.93, 1.40],
    ['bakery', -47.5, 36.4, 2.0, 2.52, 1.35], ['cottage', -57.9, 36.4, -21.7, .55, 1.26],
  ],
  watch: [['bakery', -24, 27.1, -16.1, .74, 1.51], ['cottage', -34.8, 27.1, -16.3, .70, 1.36]],
  rim: [['weaver', 34.5, 42, -17.9, 1.05, 1.28], ['cottage', 44.8, 42, -14.2, -.79, 1.30]],
} as const satisfies Record<string, readonly Home[]>
const origins = { kiln: [119, -756], watch: [-240, -720], rim: [-240, -824] } as const

// Cores remain inside their visible flues, walls and gate shoulders. No proxy
// spans the intake, the quench trough lane, the race pad or the thermal column.
const cores = [
  ['east-flue', 114, 39.1, -738, 4.3], ['east-stack', 114, 47.6, -738, 1.38],
  ['north-flue', 106, 38.3, -771, 3.34], ['north-stack', 106, 45.8, -771, 1.08],
  ['test-kiln', 127, 38, -774, 2.53],
  ['water-loft', 72, 38.5, -779, 3.2], ['ore-derrick', 55, 40.3, -776, 1.0],
  ['draft-left', 119, 41.7, -746.65, 1.6], ['draft-right', 119, 41.7, -765.35, 1.6],
  ['draft-crown', 119, 54.45, -756, 1.0], ['mineral-cistern', 56, 38, -757, 2.9],
  ['sampling-hoist', -253, 30.2, -736, 1], ['rim-collector', -216, 45.1, -833, .94],
] as const
export const VOLCANIC_QUARTER_OBSTACLES: readonly SphereObstacle[] = [
  ...cores.map(([id, x, y, z, radius]) => ({ id: 'pottery-' + id, center: { x, y, z }, radius })),
  ...Object.entries(houses).flatMap(([court, homes]) => {
    const [ox, oz] = origins[court as keyof typeof origins]
    return homes.map(([kind, x, y, z, , s], i) => ({
      id: `pottery-${court}-home-${i}`, center: { x: ox + x, y: y + (kind === 'weaver' ? 2.8 : 2.1) * s, z: oz + z }, radius: 1.8 * s,
    }))
  }),
]

// All levels share their circumference, so the top of a fired vessel is open
// and a chimney can show the dark inside of its lip even in a steep bank.
function wheelwork(art: PaintedFacets, x: number, y: number, z: number,
  levels: Level[], shades: number[], sides = 10) {
  for (let j = 1; j < levels.length; j++) {
    const [h, r] = levels[j - 1], [nextH, nextR] = levels[j]
    for (let i = 0; i < sides; i++) {
      const a = TAU * i / sides, b = TAU * (i + 1) / sides
      const at = (angle: number, height: number, radius: number): Point =>
        [x + radius * Math.cos(angle), y + height, z + radius * Math.sin(angle)]
      art.face([at(a, h, r), at(a, nextH, nextR), at(b, nextH, nextR), at(b, h, r)],
        shades[(j - 1) % shades.length], .95 + .065 * Math.cos(a + j * .14))
    }
  }
}

// Arch facing the dragon arriving from the east. The keystone is deeper than
// the surrounding fired wedges. There is no polygon across the airway.
function arch(art: PaintedFacets, x: number, y: number, z: number, r: number, thickness: number, depth: number) {
  const count = 13
  // Mortar behind the front bricks is continuous across the joints, including
  // the ones silhouetted against the sky. The inner arch stays genuinely open.
  for (let i = 0; i < count; i++) {
    const a = Math.PI * i / count, b = Math.PI * (i + 1) / count
    const ring = (at: number): Point[] => [[at, y + (r + .03) * Math.sin(a), z + (r + .03) * Math.cos(a)],
    [at, y + (r + thickness - .04) * Math.sin(a), z + (r + thickness - .04) * Math.cos(a)],
    [at, y + (r + thickness - .04) * Math.sin(b), z + (r + thickness - .04) * Math.cos(b)],
    [at, y + (r + .03) * Math.sin(b), z + (r + .03) * Math.cos(b)]]
    art.shell(ring(x - depth * .43), ring(x + depth * .43), 0x665852)
  }
  for (let i = 0; i < count; i++) {
    const a = Math.PI * i / count + .009, b = Math.PI * (i + 1) / count - .009
    const key = i === 6 ? 1.18 : 1, outer = r + thickness * key
    const points = (face: number): Point[] => [[face, y + r * Math.sin(a), z + r * Math.cos(a)],
    [face, y + outer * Math.sin(a), z + outer * Math.cos(a)], [face, y + outer * Math.sin(b), z + outer * Math.cos(b)],
    [face, y + r * Math.sin(b), z + r * Math.cos(b)]]
    art.shell(points(x - depth * .5), points(x + depth * .5 * key), i === 6 ? BUFF : FIREBRICKS[i % 5])
  }
}

function chimney(art: PaintedFacets, fine: PaintedFacets, x: number, y: number, z: number,
  width: number, height: number) {
  const radius = width * .5
  wheelwork(art, x, y, z, [[0, radius * 1.3], [.8, radius * 1.3], [1, radius], [height * .63, radius * .82],
  [height * .64, radius * .96], [height * .67, radius * .96], [height * .69, radius * .79], [height - .8, radius * .68],
  [height - .73, radius * .9], [height, radius * .88], [height + .05, radius * .58], [height - .88, radius * .54]],
    [SHALE, BUFF, BRICK, COPPER, IRON, RUST, BRICK, BUFF, BASALT, ASH, SOOT], 12)
  for (let i = 0; i < 5; i++) {
    const rise = 1 + (height - 3) * i / 5
    const band = radius * (1 - .34 * rise / height)
    wheelwork(fine, x, y + rise, z, [[0, band + .02], [.16, band + .02]], [i % 2 ? RUST : 0xa57458], 12)
  }
}

function kiln(art: PaintedFacets, fine: PaintedFacets, fire: PaintedFacets,
  x: number, y: number, z: number, size: number, flue: number) {
  const profile: Level[] = [[0, 3.82], [.55, 3.98], [1, 3.67], [4.3, 3.64], [4.61, 3.87], [4.86, 3.8],
  [5.08, 3.45], [6.62, 2.85], [7.98, 1.65], [8.18, 1.36]]
  wheelwork(art, x, y, z, profile.map(([h, r]) => [h * size, r * size]), [BASALT, SHALE, BRICK, BUFF, RUST, IRON, 0xcd8c63, BRICK, BUFF], 14)
  chimney(art, fine, x, y + 8.15 * size, z, size * 2.36, flue)
  // East firebox is recessed behind its masonry arch. A pair of vertical black
  // linings and staggered bricks make the openings visible across the square.
  const doorX = x + 3.64 * size
  art.box(doorX, y + .28 * size, z, .26 * size, 2.59 * size, 2.34 * size, SOOT)
  arch(art, doorX + .05 * size, y + 2.36 * size, z, 1.04 * size, .43 * size, .91 * size)
  for (const side of [-1, 1]) {
    for (let i = 0; i < 4; i++)fine.box(doorX + .08 * size, y + .27 * size + .53 * i * size, z + side * 1.25 * size,
      .82 * size, .50 * size, .44 * size, FIREBRICKS[(i + 2) % 5])
  }
  fire.box(doorX + .167 * size, y + .34 * size, z, .11 * size, .49 * size, 1.86 * size, 0xffab59)
  for (let i = -2; i <= 2; i++)fine.beam([doorX + .34 * size, y + .40 * size, z + i * .32 * size],
    [doorX + .34 * size, y + 1.57 * size, z + i * .32 * size], .08 * size, .11 * size, IRON)
  for (let row = 0; row < 3; row++)for (let i = 0; i < 11; i++) {
    const a = (i + row * .47) * TAU / 11
    if (Math.cos(a) > .88) continue
    const r = 3.66 * size
    fine.beam([x + r * Math.cos(a), y + (1.5 + row * .88) * size, z + r * Math.sin(a)],
      [x + r * Math.cos(a + .20), y + (1.5 + row * .88) * size, z + r * Math.sin(a + .2)], .1 * size, .16 * size, BUFF)
  }
}

function pot(art: PaintedFacets, x: number, y: number, z: number, scale: number, glaze: number) {
  const shape: Level[] = [[0, .36], [.15, .42], [.41, .68], [1.04, .76], [1.34, .49], [1.43, .44],
  [1.49, .49], [1.59, .49], [1.59, .34], [1.27, .29]]
  wheelwork(art, x, y, z, shape.map(([h, r]) => [h * scale, r * scale]),
    [BRICK, BUFF, glaze, glaze, glaze, RUST, glaze, IVORY, SOOT], 8)
}

function pottersHall(art: PaintedFacets, fine: PaintedFacets, x: number, y: number, z: number, scale = 1) {
  const p = (dx: number, dy: number, dz: number): Point => [x + dx * scale, y + dy * scale, z + dz * scale]
  art.box(x, y, z, 11.5 * scale, 4.3 * scale, 7.8 * scale, 0xb5a18b)
  art.box(x, y, z, 12.0 * scale, .58 * scale, 8.04 * scale, BASALT)
  // The stepped northlight roof, clerestory panes and copper eaves mark the
  // drying lofts; the hot yard and houses have different rooflines in flight.
  for (let i = 0; i < 3; i++) {
    const low = -6 + i * 4, high = low + 4.03
    art.face([p(low, 4.40, -4.26), p(high, 6.25, -4.26), p(high, 6.25, 4.26), p(low, 4.40, 4.26)], i === 1 ? 0x74868a : 0x63747a)
    art.face([p(high, 4.24, 4.26), p(high, 6.25, 4.26), p(high, 6.25, -4.26), p(high, 4.24, -4.26)], BLUE)
    for (const side of [-1, 1]) art.face([p(low, 4.25, side * 4.04), p(low, 4.45, side * 4.04),
    p(high, 6.25, side * 4.04), p(high, 4.25, side * 4.04)], 0x977b6c)
    fine.beam(p(high, 6.25, -4.3), p(high, 6.25, 4.3), .21 * scale, .24 * scale, COPPER)
    for (let k = -3; k <= 3; k += 2)fine.beam(p(high + .03, 4.3, k), p(high + .03, 6.13, k), .13 * scale, .13 * scale, IVORY)
  }
  for (const sign of [-1, 1]) for (let bay = -1; bay <= 1; bay++) {
    const bx = x + bay * 3.68 * scale, bz = z + sign * 3.95 * scale
    fine.box(bx, y + 1.1 * scale, bz, 2.4 * scale, 1.87 * scale, .13 * scale, SOOT)
    fine.box(bx, y + 1.34 * scale, bz + sign * .09 * scale, 1.96 * scale, 1.4 * scale, .13 * scale, BLUE)
    fine.box(bx, y + 1.3 * scale, bz + sign * .17 * scale, .14 * scale, 1.52 * scale, .14 * scale, BUFF)
    fine.box(bx, y + 2.04 * scale, bz + sign * .16 * scale, 2 * scale, .13 * scale, .15 * scale, BUFF)
    fine.box(bx, y + 1 * scale, bz, 2.64 * scale, .19 * scale, .47 * scale, SHALE)
  }
  // The kiln approach looks squarely into the east loading door. The broad
  // enamel sign carries a two-handled jar rather than lettering at flight scale.
  const east = x + 5.82 * scale
  fine.box(east, y + .55 * scale, z, .22 * scale, 2.96 * scale, 2.57 * scale, SOOT)
  for (const side of [-1, 1]) {
    fine.box(east + .12 * scale, y + .66 * scale, z + side * .62 * scale, .13 * scale, 2.7 * scale, 1.06 * scale, BLUE)
    fine.box(east + .22 * scale, y + .46 * scale, z + side * 1.41 * scale, .24 * scale, 3.28 * scale, .26 * scale, BUFF)
    fine.beam(p(5.97, 2.3, side * 1.44), p(7.36, 3.17, side * 1.44), .16 * scale, .19 * scale, RUST)
  }
  fine.box(east + .3 * scale, y + .33 * scale, z, 1.1 * scale, .23 * scale, 3.18 * scale, ASH)
  fine.face([p(5.82, 3.79, -2.02), p(7.62, 3.15, -2.02), p(7.62, 3.15, 2.02), p(5.82, 3.79, 2.02)], COPPER)
  fine.beam(p(7.62, 3.15, -2.1), p(7.62, 3.15, 2.1), .16 * scale, .18 * scale, BUFF)
  fine.box(east + .19 * scale, y + 2.87 * scale, z - 2.73 * scale, .18 * scale, 1.28 * scale, 1.32 * scale, BLUE)
  fine.face([p(6.14, 3.00, -3.05), p(6.14, 3.55, -3.16), p(6.14, 3.83, -2.87),
  p(6.14, 3.9, -2.87), p(6.14, 3.9, -2.59), p(6.14, 3.83, -2.59), p(6.14, 3.55, -2.28), p(6.14, 3.00, -2.4)], IVORY)
}

function derrick(art: PaintedFacets, fine: PaintedFacets, x: number, y: number, z: number, size = 1) {
  const p = (dx: number, dy: number, dz: number): Point => [x + dx * size, y + dy * size, z + dz * size]
  art.drum(x, y, z, 1.8 * size, 1.45 * size, .7 * size, 8, SHALE)
  art.drum(x, y + .68 * size, z, .52 * size, .40 * size, 8.28 * size, 8, IRON)
  for (const side of [-1, 1]) {
    art.beam(p(-1, .45, .97 * side), p(0, 6.9, .14 * side), .28 * size, .32 * size, BASALT)
    art.beam(p(0, 8.23, .18 * side), p(5.8, 7.2, .18 * side), .22 * size, .22 * size, COPPER)
    art.beam(p(0, 4.4, .18 * side), p(5.8, 7.2, .18 * side), .22 * size, .23 * size, IRON)
    fine.beam(p(5.57, 7.1, .16 * side), p(5.57, 3.1, .16 * side), .067 * size, .067 * size, SOOT)
  }
  fine.box(x + 5.57 * size, y + 2.86 * size, z, .87 * size, .36 * size, .95 * size, IRON)
  art.box(x - 1.55 * size, y + 7.72 * size, z, 3.35 * size, 1.07 * size, 1.36 * size, BASALT)
}

function trough(art: PaintedFacets, fine: PaintedFacets, x: number, y: number, z: number, len: number) {
  art.box(x, y, z, len, 2.7, 3.05, 0x947a68)
  art.box(x, y + 2.7, z, len + .14, .22, 3.15, IVORY)
  art.box(x, y + 2.92, z, len - .62, .045, 2.54, AQUA)
  for (const side of [-1, 1]) {
    art.box(x, y + 2.86, z + side * 1.43, len + .34, .43, .28, 0xbfad92)
    for (let i = 0; i < 4; i++)fine.box(x - len * .4 + i * len * .267, y + .65, z + side * 1.58, .32, 1.9, .1, IRON)
  }
  for (let i = 0; i < 5; i++)fine.box(x - len * .38 + i * len * .16, y + 2.974, z + .48 * Math.sin(i * 2),
    1.04 + i % 2 * .6, .024, .10, 0xc6e1cd)
}

// Hammered tube with a dark, bolted flange at each end, used to run air from
// the pumping engine into the oven without stretching a beam through the lane.
function airDuct(art: PaintedFacets, a: Point, b: Point, r: number) {
  const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], len = Math.hypot(dx, dy, dz)
  const h = Math.hypot(dx, dz) || 1
  const tangent: Point = [-dz / h, 0, dx / h]
  const normal: Point = [dy * dx / (len * h), -h / len, dy * dz / (len * h)]
  const section = (t: number, radius: number): Point[] => Array.from({ length: 9 }, (_, i) => {
    const u = Math.cos(i * TAU / 9) * radius, v = Math.sin(i * TAU / 9) * radius
    return [a[0] + t * dx + tangent[0] * u + normal[0] * v, a[1] + t * dy + tangent[1] * u + normal[1] * v, a[2] + t * dz + tangent[2] * u + normal[2] * v]
  })
  art.shell(section(0, r), section(1, r), 0xad7958)
  for (const t of [.06, .52, .94]) art.shell(section(t - .024, r * 1.14), section(t + .024, r * 1.14), IRON)
}

function pavedYard(art: PaintedFacets, x: number, y: number, z: number, length: number, width: number) {
  // Five offset courses make the ash yard legible as working ground even when
  // seen end-on. Outer stones are rough offcuts, and the wheel tracks are inset.
  const cols = Math.floor(length / 2.1), rows = Math.floor(width / 1.1)
  for (let j = 0; j < rows; j++)for (let i = 0; i < cols; i++) {
    const px = x + (i - cols * .5 + (j % 2) * .27) * 2.03, pz = z + (j - rows * .5) * 1.08
    const offset = Math.sin(i * 3.17 + j * .92) * .08
    art.face([[px, y, pz + .07], [px + .2 + offset, y, pz + .95], [px + 1.76, y, pz + .98],
    [px + 1.95, y, pz + .74], [px + 1.85, y, pz + .05]],
      [0x9a8373, 0xb1967d, 0xb59a82, 0x9e9281, 0xb09a86][(i * 7 + j * 3) % 5])
  }
}

type LanePoint = readonly [x: number, z: number]
const lanes = {
  kiln: [[23.8, 6], [16.8, 4.7], [9.4, 4.4], [1.9, 3.2], [-7.3, 4.4], [-17.5, 6.8],
  [-26.5, 10.6], [-37.8, 9.2], [-43.2, 4.8], [-43.7, -1.9], [-49.8, -6.8], [-56.7, -10.9]],
  watch: [[-6.9, -15], [-15.3, -15], [-18.6, -12], [-23.3, -9.4], [-29.8, -10.8], [-35.8, -11.3]],
  rim: [[21.2, -8.6], [27.4, -10.5], [32.9, -12.3], [39.3, -12.1], [42.5, -8.9], [47.5, -9.3]],
} as const

// Both the street and door approaches follow the triangulated ground used by
// the flight camera. Pavers continue over the seam between neighboring banks.
function stoneLane(art: PaintedFacets, origin: LanePoint, points: readonly LanePoint[], width: number) {
  const samples: LanePoint[] = [points[0]]
  for (let i = 1; i < points.length; i++) {
    const [x, z] = points[i - 1], dx = points[i][0] - x, dz = points[i][1] - z
    const count = Math.ceil(Math.hypot(dx, dz) / 1.5)
    for (let j = 1; j <= count; j++)samples.push([x + dx * j / count, z + dz * j / count])
  }
  let previous: Point[] = []
  for (let i = 0; i < samples.length; i++) {
    const [x, z] = samples[i], before = samples[Math.max(0, i - 1)], after = samples[Math.min(samples.length - 1, i + 1)]
    const dx = after[0] - before[0], dz = after[1] - before[1], len = Math.hypot(dx, dz) || 1
    const rim = [-.5, 0, .5].map(offset => {
      const u = x - dz / len * width * offset, v = z + dx / len * width * offset
      return [u, (getVolcanicQuarterGroundHeight(origin[0] + u, origin[1] + v) ?? 0) + .075, v] as Point
    })
    if (previous.length) {
      for (let j = 0; j < 2; j++)art.face([previous[j], rim[j], rim[j + 1], previous[j + 1]], villagePalette.paving, .93 + .045 * Math.sin(i * 1.28 + j))
      // Worn flat limestone at the bends, with dust still showing between it.
      // Tiny pointed joints keep this from becoming a stripe in the flight view.
      if (i % 4 === 1 || i % 7 === 2) {
        const side = i % 2, a = previous[side], b = rim[side], c = rim[side + 1], d = previous[side + 1]
        const tile = (along: number, across: number): Point => [
          a[0] * (1 - along) * (1 - across) + b[0] * along * (1 - across) + c[0] * along * across + d[0] * (1 - along) * across,
          a[1] * (1 - along) * (1 - across) + b[1] * along * (1 - across) + c[1] * along * across + d[1] * (1 - along) * across + .032,
          a[2] * (1 - along) * (1 - across) + b[2] * along * (1 - across) + c[2] * along * across + d[2] * (1 - along) * across,
        ]
        art.face([tile(.19, .19), tile(.80, .11), tile(.89, .46), tile(.72, .78), tile(.22, .70)], villagePalette.stone, 1.12)
      }
    }
    previous = rim
  }
}

function dryWall(art: PaintedFacets, origin: LanePoint, a: LanePoint, b: LanePoint) {
  const dx = b[0] - a[0], dz = b[1] - a[1], count = Math.ceil(Math.hypot(dx, dz) / 1.08)
  for (let i = 0; i < count; i++) {
    const t = i / count + .014, u = (i + 1) / count - .014
    const x = a[0] + dx * t, z = a[1] + dz * t, xx = a[0] + dx * u, zz = a[1] + dz * u
    const y = getVolcanicQuarterGroundHeight(origin[0] + x, origin[1] + z) ?? 0
    const yy = getVolcanicQuarterGroundHeight(origin[0] + xx, origin[1] + zz) ?? y
    art.beam([x, y + .31, z], [xx, yy + .31, zz], .55, .60, i % 3 ? villagePalette.stone : ASH)
    art.beam([x, y + .67, z], [xx, yy + .67, zz], .65, .16, villagePalette.slate)
  }
}

function gardenTree(art: PaintedFacets, origin: LanePoint, x: number, z: number, size: number) {
  const base = getVolcanicQuarterGroundHeight(origin[0] + x, origin[1] + z)
  if (base === null) return
  art.beam([x, base - .08, z], [x + .17 * size, base + 1.38 * size, z], .13 * size, .16 * size, villagePalette.timber)
  for (const [offset, h, span, tint] of [[-.23, 1.43, .40, 0x6a7b5d], [.16, 1.81, .52, 0x526d57], [.43, 1.44, .30, 0x788663]]) {
    const cx = x + offset * size
    art.beam([x + .1 * size, base + .71 * size, z], [cx, base + h * size, z + .15 * size], .10 * size, .09 * size, villagePalette.timber)
    const crown: Point[][] = [[.72, .22], [.89, .74], [1.17, 1.0], [1.55, .69], [1.86, .13]].map(([v, r], j) =>
      Array.from({ length: 7 }, (_, i) => {
        const angle = i * TAU / 7 + offset * .8
        const radius = span * r * (1 + .16 * Math.sin(i * 2.89 + j * .74)) * size
        return [cx + j * .05 * size + radius * Math.cos(angle), base + (h - .71 + v) * size, z + radius * Math.sin(angle)]
      }))
    for (let j = 1; j < crown.length; j++)for (let i = 0; i < 7; i++) {
      const next = (i + 1) % 7
      art.face([crown[j - 1][i], crown[j][i], crown[j][next], crown[j - 1][next]], tint, .88 + .11 * Math.cos(i * .88 + j * .19))
    }
  }
}

function herbGarden(art: PaintedFacets, origin: LanePoint, x: number, z: number, turn: number) {
  const c = Math.cos(turn), s = Math.sin(turn)
  const p = (u: number, v: number, rise: number): Point => {
    const xx = x + c * u - s * v, zz = z + s * u + c * v
    return [xx, (getVolcanicQuarterGroundHeight(origin[0] + xx, origin[1] + zz) ?? 0) + rise, zz]
  }
  for (const offset of [-.78, .78]) {
    const corners = [p(-2.25, offset - .56, .1), p(-2.25, offset + .56, .1), p(2.25, offset + .56, .1), p(2.25, offset - .56, .1)]
    art.face(corners, 0x927866)
    art.beam(corners[0], corners[3], .12, .15, villagePalette.stone)
    art.beam(corners[1], corners[2], .12, .15, villagePalette.stone)
    for (let i = 0; i < 7; i++) {
      const u = -1.84 + i * .58
      const [xx, y, zz] = p(u, offset + .13 * Math.sin(i * 2.3), .08)
      art.drum(xx, y, zz, .23, .31, .25, 6, i % 3 ? 0x6b775b : 0x79875f, i * .61)
      art.drum(xx, y + .25, zz, .31, .12, .17, 6, i % 3 ? 0x82916d : 0x949868, i * .61)
    }
  }
}

function potteryStreet(root: Group, court: keyof typeof origins, shell: PaintedFacets, fine: PaintedFacets) {
  const origin = origins[court], main = lanes[court]
  stoneLane(shell, origin, main, court === 'kiln' ? 3.55 : 2.75)
  for (const [kind, x, y, z, yaw, scale] of houses[court]) {
    placeVillageHome(root, kind, origin[0] + x, y, origin[1] + z, yaw, scale)
    const d = 2.3 * scale, front: LanePoint = [x + Math.sin(yaw) * d, z + Math.cos(yaw) * d]
    const nearest = main.reduce<LanePoint>((best, p) => Math.hypot(p[0] - front[0], p[1] - front[1]) < Math.hypot(best[0] - front[0], best[1] - front[1]) ? p : best, main[0])
    stoneLane(fine, origin, [front, nearest], 1.68)
  }
}

function coolingRack(art: PaintedFacets, x: number, y: number, z: number) {
  for (const dx of [-2.5, 0, 2.5]) for (const dz of [-.78, .78]) art.box(x + dx, y, z + dz, .17, 2.48, .19, IRON)
  for (const h of [.42, 1.43]) {
    art.box(x, y + h, z, 5.48, .18, 1.82, RUST)
    for (let i = 0; i < 5; i++)pot(art, x - 2 + i * .98, y + h + .18, z, .53, [AQUA, BLUE, BRICK, BUFF, AQUA][i])
  }
}

function slagBay(art: PaintedFacets, x: number, y: number, z: number) {
  for (const side of [-1, 1]) art.box(x, y, z + side * 2.25, 8.6, 1.05, .48, SHALE)
  art.box(x - 4.1, y, z, .46, 1.05, 4.55, SHALE)
  for (let i = 0; i < 15; i++) {
    const px = x - 2.72 + (i % 5) * 1.18, pz = z - 1.0 + Math.floor(i / 5) * .91
    const height = .96 + .8 * Math.cos(i * 2.3) ** 2
    art.drum(px, y, pz, 1.05, .64, height * .65, 6, i % 3 ? BASALT : 0x946648, i * .68)
    art.drum(px, y + height * .65, pz, .64, .22, height * .35, 6, i % 3 ? SHALE : COPPER, i * .68)
  }
}

const litMaterial = () => new MeshLambertMaterial({ vertexColors: true, side: DoubleSide, flatShading: true })

function worksite(root: Group, name: string, x: number, z: number, focusY: number, material: MeshLambertMaterial) {
  const section = new Group()
  section.name = name
  section.position.set(x, 0, z)
  root.add(section)
  const shell = new PaintedFacets(), fine = new PaintedFacets()
  const bake = (art: PaintedFacets, title: string, mat: MeshLambertMaterial | MeshBasicMaterial = material) => {
    const mesh = new Mesh(art.geometry(), mat)
    mesh.name = title
    section.add(mesh)
    return mesh
  }
  function finish() {
    bake(shell, name + ' masonry')
    // Actual measured camera distance removes small fittings in both tiers.
    // Geometry is authored at local ground heights; center the LOD on the buildings.
    const fittings = new Mesh(fine.geometry(), material)
    fittings.name = name + ' tools and fittings'
    fittings.position.y = -focusY
    const lod = new LOD()
    lod.position.y = focusY
    lod.addLevel(fittings, 0)
    lod.addLevel(new Group(), 210, .1)
    section.add(lod)
  }
  return { shell, fine, bake, finish }
}

export function createVolcanicQuarter(): QuarterArt {
  const root = new Group()
  root.name = 'Volcanic pottery district'
  const [intake, quench] = REGIONAL_ACTIVITIES.volcanic.points
  const material = litMaterial()
  const yard = worksite(root, 'Ashbank pottery works', intake.x, intake.z, intake.y, material)
  const { shell, fine } = yard
  const fire = new PaintedFacets()
  const floor = intake.y - 9, bX = quench.x - intake.x, bZ = quench.z - intake.z
  // Sloping, irregular abutments unite the native headland and the eastern
  // approach. The water court steps down independently on the lower west spur.
  buildVolcanicCourt('kiln', shell)
  potteryStreet(root, 'kiln', shell, fine)
  const padX = 151 - intake.x, padZ = -750 - intake.z
  shell.box(padX, 33.49, padZ, 13.4, .41, 10.4, 0x847468)
  for (let row = 0; row < 3; row++)for (let col = 0; col < 7; col++) {
    shell.box(padX + (col - 3) * 1.91, 33.9, padZ + (row - 1) * 3.45, 1.88, .10, 3.41,
      [0xb9997c, 0xb39379, 0xb99b80, 0xbd9c82][(col + 3 * row) % 4])
  }
  for (const side of [-1, 1]) {
    shell.box(padX, 34.012, padZ + side * 4.53, 10.6, .009, .19, IVORY)
    for (let i = 0; i < 4; i++)fine.box(padX - 5 + i * 3.1, 34.012, padZ + side * 4.95, .60, .018, .5, IRON)
    const x = padX - 5.1, z = padZ + side * 6.05
    fine.drum(x, 32.9, z, .78, .66, 1.25, 8, BASALT)
    fine.drum(x, 34.15, z, .51, .32, side > 0 ? 3.6 : 1.6, 8, IRON)
    if (side > 0) {
      fine.beam([x, 37.7, z], [x - 1.53, 37.7, z], .17, .17, COPPER)
      fine.beam([x, 36.66, z], [x - 1.17, 37.72, z], .10, .11, IRON)
      const lx = x - 1.50
      fine.drum(lx, 35.9, z, .47, .51, .19, 8, IRON)
      fine.drum(lx, 36.09, z, .43, .48, .84, 8, 0xe4bc84)
      fine.drum(lx, 36.94, z, .67, .24, .38, 8, BLUE)
      fine.drum(lx, 37.32, z, .12, .12, .38, 7, COPPER)
      for (let j = 0; j < 4; j++) {
        const a = j * Math.PI * .5 + .35
        fine.beam([lx + .44 * Math.cos(a), 36.06, z + .44 * Math.sin(a)],
          [lx + .46 * Math.cos(a), 37.0, z + .46 * Math.sin(a)], .06, .075, IRON)
      }
    } else {
      fine.drum(x, 35.75, z, .65, .65, .17, 8, COPPER)
      fine.drum(x, 35.92, z, .29, .29, .13, 8, IRON)
    }
  }
  for (let i = 0; i < 6; i++)shell.box(padX - 7.10 - i * .62, 32.6, padZ, .68, 1.12 + i * .22, 5.6, ASH)
  // A firebrick apron and dry-stone firebreak separate the oven mouths from
  // the occupied row. The house side keeps a planted verge all the way uphill.
  for (const [x, z, r] of [[-5, 18, 6.45], [-13, -15, 5.12], [8, -18, 4.12]]) {
    shell.drum(x, floor + .01, z, r, r, .016, 15, 0xab8c75, .26)
  }
  dryWall(fine, origins.kiln, [14.1, -10.7], [19.7, -10.25])
  dryWall(fine, origins.kiln, [-10.5, 15.4], [-9.2, 11.1])
  dryWall(fine, origins.kiln, [-41.3, 12], [-46.6, 6.2])
  for (const [x, z, s] of [[16.9, 17.4, 2.02], [-18.1, 16.1, 2.28], [-34.6, 19.4, 1.97], [-52.7, 5.5, 1.88]]) {
    gardenTree(shell, origins.kiln, x, z, s)
  }
  herbGarden(fine, origins.kiln, 20.75, -2.30, .35)
  herbGarden(fine, origins.kiln, -31.9, 12.1, -.31)
  pavedYard(fine, -6.8, floor + .021, -10.6, 18, 3.8)
  pavedYard(fine, bX + 2, floor + 1.42, bZ, 23, 5.5)
  for (const side of [-1, 1]) {
    fine.beam([22, 33.18, padZ + side * 2.7], [17.9, 35.05, padZ + side * 2.7], .18, .25, IRON)
    fine.beam([17.9, 35.05, padZ + side * 2.7], [4.8, 35.05, padZ + side * 2.7], .14, .18, IRON)
  }
  // The shoulders are a structural bellows mouth. The central 16 metres stay
  // open beside the lower kilns and the flared stone bell carries no lintel.
  for (const s of [-1, 1]) {
    const z = s * 9.35
    shell.box(0, floor, z, 4.7, 1.16, 3.7, BASALT)
    shell.box(0, floor + 1.16, z, 3.2, 9.0, 2.4, BRICK)
    for (let i = 0; i < 4; i++)fine.box(0, floor + 1.48 + i * 2.05, z, 3.4, .28, 2.55, BUFF)
    shell.box(0, intake.y + .72, z, 3.67, .84, 2.86, SHALE)
  }
  arch(shell, 0, intake.y + 1.32, 0, 8.35, 1.64, 3.32)
  kiln(shell, fine, fire, -5, floor, 18, 1.3, 6.5)
  kiln(shell, fine, fire, -13, floor, -15, 1.03, 4.3)
  kiln(shell, fine, fire, 8, floor, -18, .78, 3.4)
  pottersHall(shell, fine, bX + 8, floor + 1.4, bZ - 12, .84)
  coolingRack(fine, 14.6, floor, 12.3)
  slagBay(fine, -3.7, floor, -20.6)
  // Ribbed pressure vessel and its distribution manifold flank the air gate.
  wheelwork(shell, 5.3, floor, -10.1, [[0, 1.24], [.35, 1.61], [1.25, 1.98], [4.49, 1.98],
  [5.12, 1.53], [5.46, .62], [5.72, .62]], [BASALT, IRON, 0x709292, BLUE, COPPER, RUST], 12)
  for (const h of [1.18, 2.59, 4.31]) wheelwork(fine, 5.3, floor + h, -10.1, [[0, 2.02], [.21, 2.02]], [COPPER], 12)
  airDuct(fine, [5.3, floor + 4.23, -10.1], [1.29, floor + 4.23, -9.58], .43)
  airDuct(fine, [3.8, floor + 1.18, -11.36], [-2, floor + 1.18, -13.43], .64)
  airDuct(fine, [-2, floor + 1.18, -13.43], [-9.42, floor + 2.22, -14.6], .64)
  airDuct(fine, [.55, floor + 2.82, 10.25], [-1.8, floor + 2.82, 14.35], .84)
  for (let i = 0; i < 6; i++) {
    const z = 15.9 + i * .66
    fine.box(-.6, floor + .31, z, 2.2, .37, .62, i % 2 ? BUFF : BRICK)
  }
  derrick(shell, fine, bX - 9, floor + 1.4, bZ - 9, .9)
  for (const side of [-1, 1]) trough(shell, fine, bX + 1, floor + 1.42, bZ + side * 8.4, 16.7)
  // Cooling pond below the kiln road: painted mineral edges and fired drainpipes.
  wheelwork(shell, bX - 8, floor + 1.4, bZ + 10, [[0, 3.3], [.35, 3.57], [2.5, 3.24], [2.74, 3.36], [2.78, 2.98], [2.22, 2.86]],
    [SHALE, 0xb8a18a, IVORY, BUFF, BLUE], 12)
  shell.drum(bX - 8, floor + 3.63, bZ + 10, 2.88, 2.88, .08, 12, AQUA)
  for (let i = 0; i < 12; i++) {
    const x = 4.2 + (i % 4) * 1.32, z = 8.8 + Math.floor(i / 4) * 1.26
    pot(fine, x, floor, z, .69 + (i % 3) * .12, [BRICK, BLUE, ASH][i % 3])
  }
  // A loaded kiln car stands just beside the working lane. The drake clears it
  // vertically, while the goods are still visible under its wings in portrait.
  const carX = 5.8, carZ = 3.85
  fine.box(carX, floor + .36, carZ, 3.62, .26, 1.65, IRON)
  for (const dx of [-1.31, 1.31]) for (const dz of [-.66, .66])
    fine.drum(carX + dx, floor + .07, carZ + dz, .33, .33, .32, 8, SOOT)
  pot(fine, carX - .86, floor + .62, carZ, 1.17, 0x69a7a0)
  pot(fine, carX + .30, floor + .62, carZ - .27, .63, BUFF)
  pot(fine, carX + 1.04, floor + .62, carZ + .21, .72, BRICK)
  for (let i = 0; i < 8; i++) {
    const x = bX + 8 + (i % 4) * 1.35, z = bZ - 6 - Math.floor(i / 4) * 1.45
    fine.box(x, floor + 1.43, z, 1.1, .19, .98, BUFF)
    fine.drum(x, floor + 1.62, z, .38, .33, .13, 8, SOOT)
  }
  for (const [px, pz] of [[15, -4.6], [17.5, -7.9], [-9, 11], [bX - 5, bZ - 12.4]]) {
    const y = px < -30 ? floor + 1.4 : floor
    for (let row = 0; row < 3; row++)for (let col = 0; col < 4 - row % 2; col++) {
      fine.box(px + col * .8 + row % 2 * .38, y + row * .29, pz, .76, .28, .94, FIREBRICKS[(row * 2 + col) % 5])
    }
  }
  const fan = new PaintedFacets()
  for (let i = 0; i < 8; i++) {
    const a = TAU * i / 8
    const polar = (radius: number, angle: number): Point => [0, radius * Math.cos(angle), radius * Math.sin(angle)]
    fan.face([polar(.62, a), polar(1.77, a - .22), polar(1.89, a + .13), polar(.70, a + .47)], i % 2 ? COPPER : BUFF)
  }
  const impeller = yard.bake(fan, 'Hammered copper bellows fan')
  impeller.position.set(1.82, intake.y - 2.30, 9.35)
  const hotMaterial = new MeshBasicMaterial({ vertexColors: true, side: DoubleSide })
  // Enamel intake chevrons first show the draft, then brighten at the kiln mouths.
  for (const side of [-1, 1]) for (let i = 0; i < 3; i++) {
    const y = intake.y - 1.95 + i * 1.28, z = side * 9.35
    fire.face([[1.68, y - .28, z - .65], [1.68, y + .31, z], [1.68, y - .28, z + .65], [1.68, y - .02, z]], 0xf9ac68)
  }
  yard.bake(fire, 'Enamel draft arrows and firing apertures', hotMaterial)
  const shutters = new PaintedFacets()
  for (const side of [-1, 1]) for (let i = 0; i < 3; i++)shutters.box(bX - 4 + i * 3.1, 0, bZ + side * 8.42, 1.82, .31, 2.58, BLUE)
  const shutter = yard.bake(shutters, 'Quench bath lids')
  shutter.position.y = floor + 4.72
  const vapour = new PaintedFacets()
  for (const side of [-1, 1]) for (let i = 0; i < 4; i++) {
    const x = bX - 4 + i * 3.05, z = bZ + side * 8.4
    // Open ribbons catch light at their edges; the lane between both banks stays clear.
    for (let j = 0; j < 4; j++) {
      const y = j * .77, offset = Math.sin(i * 1.5 + j * .8) * .42
      const nx = Math.sin(i * 1.5 + (j + 1) * .8) * .42
      vapour.face([[x + offset, y, z], [x + offset + .32, y, z + .14], [x + nx + .19, y + .77, z + .25], [x + nx, y + .77, z + .14]], 0xb7ccc0)
    }
  }
  const jarX = bX - 9.6, jarZ = bZ - 4.30
  shell.drum(jarX, floor + 1.42, jarZ, 2.16, 2.25, .63, 12, SHALE)
  const glazed = new PaintedFacets()
  pot(glazed, jarX, floor + 2.05, jarZ, 2.48, 0xb7d9ca)
  const jarMaterial = litMaterial()
  yard.bake(glazed, 'Commissioned celadon jar', jarMaterial)
  // The pot stands on the far lip, so its quench is still in front of the
  // dragon at the moment of completion, including in the narrow portrait view.
  for (let i = 0; i < 5; i++)for (let j = 0; j < 8; j++) {
    const a = i * 1.26 + j * .31, b = a + .31
    const r = .5 + j * .095, nr = r + .095, h = 1.25 + j * .66
    const x = jarX + r * Math.cos(a), z = jarZ + r * Math.sin(a), nx = jarX + nr * Math.cos(b), nz = jarZ + nr * Math.sin(b)
    vapour.face([[x, h, z], [x + .28, h, z + .07], [nx + .15, h + .66, nz + .08], [nx, h + .66, nz]], 0xd6e4d9)
  }
  const steam = yard.bake(vapour, 'Cooling steam')
  steam.position.y = floor + 4.8
  yard.finish()

  const watch = worksite(root, 'Emberwatch assay yard', -240, -720, 29, material)
  buildVolcanicCourt('watch', watch.shell)
  potteryStreet(root, 'watch', watch.shell, watch.fine)
  gardenTree(watch.shell, origins.watch, -28.9, -20.6, 2.44)
  gardenTree(watch.shell, origins.watch, -38.5, -12.8, 1.98)
  dryWall(watch.fine, origins.watch, [-34.5, -8.5], [-24.3, -7.6])
  herbGarden(watch.fine, origins.watch, -28, -8.7, .14)
  derrick(watch.shell, watch.fine, -13, 27.1, -16, .86)
  for (let i = 0; i < 7; i++)pot(watch.fine, -26 + i * 1.4, 27.1, -11.7, .74 + (i % 3) * .1, i % 2 ? BRICK : BLUE)
  // A fireproof iron crossing joins the yard to the old landing. Cross-braced
  // consoles expose its real support without obscuring the native race beacon.
  watch.shell.box(-8.4, 26.25, -15, 14.2, .65, 3.0, SHALE)
  for (const side of [-1, 1]) for (let i = 0; i < 5; i++) {
    const x = -14.8 + i * 2.86, z = -15 + 1.55 * side
    watch.fine.beam([x, 26.9, z], [x, 28, z], .11, .12, IRON)
    watch.fine.beam([x, 27.97, z], [x + 2.86, 27.97, z], .13, .13, COPPER)
    watch.fine.beam([x, 26.23, z], [x + 1.4, 24.92, z], .14, .14, IRON)
    watch.fine.beam([x + 1.4, 24.92, z], [x + 2.86, 26.23, z], .14, .14, IRON)
  }
  watch.finish()

  const rim = worksite(root, 'Sunheart flue collectors', -240, -824, 44, material)
  buildVolcanicCourt('rim', rim.shell)
  potteryStreet(root, 'rim', rim.shell, rim.fine)
  dryWall(rim.fine, origins.rim, [37.1, -9.2], [42.7, -6.1])
  gardenTree(rim.shell, origins.rim, 47, -18.3, 1.78)
  herbGarden(rim.fine, origins.rim, 44.1, -7.7, -.14)
  for (let i = 0; i < 3; i++) {
    const x = 24 + i * 4.2, z = -9 + i * 1.1
    chimney(rim.shell, rim.fine, x, 42, z, 1.7, 6.3 + i * 1.26)
    rim.fine.beam([x, 43.65, z], [x + 1.0, 43.65, -13.9], .44, .44, COPPER)
  }
  derrick(rim.shell, rim.fine, 39, 42, -16, .70)
  rim.finish()
  return {
    root, update(seconds, stage, celebrating) {
      const charged = stage > 0, quenching = stage > 1 || celebrating
      impeller.rotation.x = seconds * (charged ? 2.96 : .55)
      hotMaterial.color.setScalar(charged ? 1.02 : .67)
      jarMaterial.color.setHex(quenching ? 0x82dbd1 : 0xc39b82)
      shutter.position.z = quenching ? -1.5 : 0
      steam.visible = quenching
      if (quenching) {
        steam.scale.y = .89 + .18 * Math.sin(seconds * 1.37)
        steam.position.y = floor + 4.88 + .12 * Math.sin(seconds * 1.8)
      }
    }
  }
}
