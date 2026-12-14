import { DoubleSide, Group, Mesh, MeshLambertMaterial, type BufferGeometry } from 'three'
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js'
import type { SphereObstacle } from '../collision/obstacleCollision'
import { getAirwaySurfaceHeight } from './airwayLandscape'
import { PaintedFacets, type Point } from './airwayStonework'
import { REGIONAL_ACTIVITIES, type QuarterArt } from './regionalActivities'
import { placeVillageHome, villagePalette } from './villageHomes'

const chalk = 0xdac6a5, honey = 0xcfad77, clay = 0xbb7958, limestone = 0xada38a
const timber = 0x60473f, oak = 0x946d4f, slate = 0x4e6170, shadow = 0x414952
const brass = 0xc7a461, linen = 0xe3d2a7, indigo = 0x476d87, saffron = 0xd2a449, madder = 0xb56252
const dyes = [indigo, saffron, madder] as const
type XZ = readonly [number, number]

// The quay is on the estuary floor below the old signal terrace. A single inhabited
// spur bridges that height change. Its cap and bank use the same triangles for flight.
const ridgeOutline: readonly XZ[] = [
  [121, -236], [124, -227], [131, -222], [140, -222], [151, -228], [161, -233],
  [173, -232], [181, -230], [189, -233], [195, -240], [199, -248], [201, -258],
  [204, -282], [200, -297], [190, -310], [175, -313],
  [163, -305], [153, -298], [144, -285], [137, -270], [128, -253],
]
function makeDyersRidge() {
  const cx = 164, cz = -265
  const triangles: { a: Point; b: Point; c: Point; tint: number; inverse: number }[] = []
  function add(a: Point, b: Point, c: Point, tint: number) {
    const denominator = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
    triangles.push({ a, b, c, tint, inverse: 1 / denominator })
  }
  const cap = (x: number, z: number) => 34.48 - .047 * (x - 134) + .008 * (z + 232)
  const crown: Point[] = ridgeOutline.map(([x, z]) => [x, cap(x, z), z])
  const shoulder: Point[] = ridgeOutline.map(([x, z], i) => {
    // The eastern bank falls away before the original low race approach.
    const spread = x > 176 && z > -251 ? 1.045 : 1.12 + .023 * Math.sin(i * 1.9)
    const u = cx + (x - cx) * spread, v = cz + (z - cz) * spread
    const native = getAirwaySurfaceHeight(u, v) ?? -18
    return [u, Math.max(native - .4, cap(x, z) - 4.2 - .9 * Math.cos(i)), v]
  })
  const toe: Point[] = ridgeOutline.map(([x, z], i) => {
    const spread = x > 176 && z > -251 ? 1.115 : 1.23 + .055 * Math.sin(.6 + i * 1.9)
    const u = cx + (x - cx) * spread, v = cz + (z - cz) * spread
    return [u, (getAirwaySurfaceHeight(u, v) ?? -18) - .9, v]
  })
  const center: Point = [cx, cap(cx, cz), cz]
  for (let i = 0; i < crown.length; i++) {
    const j = (i + 1) % crown.length
    add(center, crown[i], crown[j], i % 3 === 0 ? 0x879478 : 0x879276)
    add(crown[i], shoulder[i], crown[j], i % 4 === 0 ? 0x8b9874 : 0x819071)
    add(crown[j], shoulder[i], shoulder[j], 0x78876e)
    add(shoulder[i], toe[i], shoulder[j], i % 3 === 1 ? 0x837b76 : 0x777c76)
    add(shoulder[j], toe[i], toe[j], i % 4 === 2 ? 0x8d837b : 0x797b77)
  }
  return triangles
}
let ridge: ReturnType<typeof makeDyersRidge> | undefined
function ridgeHeight(x: number, z: number): number | null {
  if (x < 107 || x > 219 || z < -332 || z > -204) return null
  ridge ??= makeDyersRidge()
  for (const { a, b, c, inverse } of ridge) {
    const dx = x - c[0], dz = z - c[2]
    const u = ((b[2] - c[2]) * dx + (c[0] - b[0]) * dz) * inverse
    const v = ((c[2] - a[2]) * dx + (a[0] - c[0]) * dz) * inverse
    if (u >= -1e-8 && v >= -1e-8 && u + v <= 1.00000001) return u * a[1] + v * b[1] + (1 - u - v) * c[1]
  }
  return null
}
function surface(x: number, z: number): number {
  return Math.max(getAirwaySurfaceHeight(x, z) ?? -18, ridgeHeight(x, z) ?? -Infinity)
}

// Bake each street or facility into one cullable mesh. The three cloth gates retain separate hinges.
class Street {
  private parts: BufferGeometry[] = []

  place(facets: PaintedFacets, x: number, y: number, z: number, yaw = 0) {
    const geometry = facets.geometry()
    geometry.rotateY(yaw).translate(x, y, z)
    this.parts.push(geometry)
  }

  finish(name: string, root: Group, material: MeshLambertMaterial) {
    const geometry = mergeGeometries(this.parts)!
    geometry.computeBoundingSphere()
    const mesh = new Mesh(geometry, material)
    mesh.name = name
    root.add(mesh)
    for (const part of this.parts) part.dispose()
  }
}

function rotate(x: number, z: number, yaw: number, u: number, v: number): XZ {
  const c = Math.cos(yaw), s = Math.sin(yaw)
  return [x + c * u + s * v, z - s * u + c * v]
}

function terrace(mesh: PaintedFacets, w: number, d: number, depth: number) {
  const rim: XZ[] = [[-w / 2 + 1, -d / 2], [-w / 2, -d / 2 + 1], [-w / 2, d / 2 - 1], [-w / 2 + 1, d / 2],
  [w / 2 - 1, d / 2], [w / 2, d / 2 - 1], [w / 2, -d / 2 + 1], [w / 2 - 1, -d / 2]]
  const contour = (y: number, scale: number): Point[] => rim.map(([u, v]) => [u * scale, y, v * scale])
  mesh.shell(contour(-depth, 1.04), contour(-.65, .99), 0x8d867b)
  mesh.shell(contour(-.65, 1.01), contour(0, 1), limestone)
}

function foundation(x: number, z: number, yaw: number, w: number, d: number, fixedFloor?: number) {
  const heights = [[0, 0], [-.5, -.5], [-.5, .5], [.5, .5], [.5, -.5]].map(([a, b]) =>
    surface(...rotate(x, z, yaw, a * w, b * d)))
  const floor = fixedFloor ?? Math.max(...heights) + .4
  return { floor, depth: Math.max(1.2, floor - Math.min(...heights) + 1) }
}

function sunshade(mesh: PaintedFacets, x: number, z: number, height: number, width: number, depth: number, dye: number) {
  const strips = 7
  for (let i = 0; i < strips; i++) {
    const u = x - width / 2 + i * width / strips, v = u + width / strips
    const y = height - .68, front = z + depth, k = z + .38 * depth
    const tint = i % 3 === 1 ? linen : dye
    mesh.face([[u, height, z], [v, height, z], [v, height - .48, k], [u, height - .48, k]], tint)
    mesh.face([[u, height - .48, k], [v, height - .48, k], [v, y, front], [u, y, front]], tint, .95)
    mesh.face([[u, y, front], [v, y, front], [v - .08, y - .35, front], [u + .28 * (v - u), y - .48, front]], tint, .83)
  }
  for (const side of [-1, 1]) {
    const u = x + side * (width / 2 - .19)
    mesh.beam([u, 0, z + depth], [u, height - .61, z + depth], .17, .17, oak)
  }
}

// Colour the woven surface itself so its borders and lozenges read from either side.
function wovenCloth(mesh: PaintedFacets, x: number, y: number, z: number, width: number, height: number, dye: number, forked: boolean) {
  const columns = 6, rows = 9
  const point = (col: number, row: number): Point => {
    const u = col / columns, v = row / rows
    const tail = forked ? 1 - .25 * (1 - Math.abs(2 * u - 1)) : 1 - .032 * Math.cos(u * Math.PI * 4)
    return [x + u * width, y - v * height * tail, z + height * .075 * v * (1.2 + Math.cos(u * Math.PI * 2.7))]
  }
  for (let r = 0; r < rows; r++) for (let c = 0; c < columns; c++) {
    const diamond = Math.abs(c - 2.5) + Math.abs(r - 4)
    const light = r === 1 || (!forked && r === 7) || diamond < 1.5
    mesh.face([point(c, r), point(c + 1, r), point(c + 1, r + 1), point(c, r + 1)], light ? linen : dye, .91 + .09 * Math.cos(c * .92))
  }
}

function exchange(street: Street) {
  // The old signal headland becomes the roof terrace of a cloth exchange.
  const x = 192, z = -274, yaw = -.8, floor = 36.65
  const mesh = new PaintedFacets()
  mesh.box(0, -.28, 7.5, 32, .39, 5.8, limestone)
  for (let i = 0; i < 5; i++) {
    const u = (i - 2) * 5.65
    const ground = surface(...rotate(x, z, yaw, u, 10.3)) - floor - 1
    mesh.box(u, ground, 9.12, 5.86, -ground + .08, 3.60, i % 2 ? 0x968877 : 0xa19381)
    const shutterTop = -2.27, shutterBottom = shutterTop - 2.05
    mesh.box(u, shutterBottom, 10.98, 2.65, 2.05, .24, shadow)
    mesh.box(u, shutterTop, 11.07, 3.13, .28, .39, limestone)
    for (const side of [-1, 1]) {
      mesh.box(u + side * .55, shutterBottom + .09, 11.15, .99, 1.68, .1, i % 2 ? slate : oak)
      mesh.beam([u + side * .12, shutterBottom + .25, 11.26], [u + side * .94, shutterTop - .39, 11.26], .12, .12, clay)
    }
    for (let course = ground + 1; course < -.48; course += 1.1) {
      const f = 10.94
      mesh.face([[u - 2.91, course, f], [u + 2.91, course, f], [u + 2.91, course + .07, f], [u - 2.91, course + .07, f]], 0x85796e)
    }
    if (i === 1 || i === 3) {
      mesh.beam([u - 2.1, .28, 11.4], [u + 2.1, .28, 11.4], .16, .16, brass)
      wovenCloth(mesh, u - 1.7, .2, 11.44, 3.4, i === 1 ? 4.2 : 5.1, i === 1 ? madder : indigo, false)
    }
    mesh.arch(u, 1.23, 9.80, 2.26, .48, 1.02, 0, Math.PI, 11, [chalk, limestone, honey], .002)
    for (const side of [-1, 1]) {
      mesh.box(u + side * 2.49, 0, 9.8, .74, 1.32, 1.13, limestone)
      mesh.box(u + side * 2.49, 1.15, 9.8, .96, .27, 1.38, chalk)
    }
    mesh.box(u, 0, 7.27, 5.7, .3, 3.7, oak)
    mesh.box(u, .29, 8.9, 3.72, .83, .93, oak)
    for (let j = 0; j < 3; j++) {
      const a = u - 1.57 + j * 1.03, tint = dyes[(i + j) % 3]
      mesh.box(a + .44, 1.12, 8.96, .87, .27, .91, tint)
      mesh.face([[a, 1.36, 9.39], [a + .88, 1.36, 9.39], [a + .88, .52, 9.53], [a, .58, 9.53]], tint)
      mesh.face([[a, .70, 9.54], [a + .88, .64, 9.54], [a + .88, .77, 9.52], [a, .83, 9.52]], linen)
      const length = i % 2 ? 1.81 + j * .27 : 1.27
      const top = 3.65, back = 7.71, b = a + .63
      mesh.face([[a, top, back], [b, top, back], [b, top - length, back + .27], [a, top - length - .12, back + .31]], tint)
    }
  }
  mesh.box(0, 3.92, 8.4, 29.3, .36, 3.5, oak)
  for (let i = 0; i < 17; i++) {
    const u = -14.6 + i * 1.72, tint = i % 4 === 0 ? linen : indigo
    mesh.face([[u, 4.92, 6.02], [u + 1.72, 4.92, 6.02], [u + 1.72, 4.1, 10.69], [u, 4.1, 10.69]], tint)
    mesh.face([[u, 4.1, 10.69], [u + 1.72, 4.1, 10.69], [u + 1.48, 3.69, 10.69], [u + .14, 3.61, 10.69]], tint, .88)
  }
  for (let j = 0; j < 13; j++) {
    mesh.box(-10.7, -.52 - j * .45, 11.25 + j * .69, 4.35, .55, .75, limestone)
  }
  // The uphill side shelters the dye stores underneath the signal masts.
  for (const u of [-8, 0, 8]) {
    const v = u === 0 ? -9.1 : -8.2
    const bottom = surface(...rotate(x, z, yaw, u, v)) - floor - .75
    mesh.box(u, bottom, v, 7.9, -bottom + .05, 2.55, 0x9e9481)
    mesh.arch(u, -3.5, v - 1.31, 1.57, .35, .45, 0, Math.PI, 7, [limestone, chalk], .003)
    mesh.box(u, -4.48, v - 1.3, 3.05, 1.75, .17, oak)
    for (const sign of [-1, 1]) {
      mesh.box(u + sign * 3.12, bottom - .36, v - .99, .87, -bottom + .53, 2.72, limestone)
      mesh.box(u + sign * 3.12, -.23, v - .99, 1.18, .36, 2.98, honey)
    }
    mesh.box(u, -.18, v - .24, 7.9, .35, 3.2, limestone)
  }
  street.place(mesh, x, floor, z, yaw)
}

function silkPavilion(street: Street) {
  const { x, z, yaw, width, depth: span } = silkTent
  const { floor, depth } = foundation(x, z, yaw, width, span)
  const crown = Math.max(11.6, 44 - floor), eave = crown * .48
  const mesh = new PaintedFacets()
  terrace(mesh, width, span, depth)
  for (const end of [-1, 1]) {
    mesh.drum(0, .1, end * 3.4, .36, .2, crown + .69, 7, oak)
    mesh.drum(0, crown + .27, end * 3.4, .3, .03, .96, 7, brass)
  }
  for (const side of [-1, 1]) {
    for (const end of [-1, 1]) mesh.drum(side * 7.5, .1, end * 5.8, .29, .19, eave + .32, 7, oak)
    // Strands of silk hang in arcs between the two ridge poles and four corner pegs.
    const vertex = (u: number, v: number): Point => {
      const peak = crown - Math.abs(Math.abs(v) - .57) * 2.1
      const h = peak * (1 - u) + eave * u - Math.sin(Math.PI * u) * 1.39 - u * (1 - v * v) * .9
      return [side * u * 7.65, h, v * (3.4 + u * 2.5)]
    }
    for (let j = 0; j < 9; j++) {
      const a = -1 + 2 * j / 9, b = a + 2 / 9, tint = j % 3 === 1 ? linen : madder
      for (let r = 0; r < 3; r++) mesh.face([vertex(r / 3, a), vertex((r + 1) / 3, a), vertex((r + 1) / 3, b), vertex(r / 3, b)], tint)
      const p = vertex(1, a), q = vertex(1, b)
      mesh.face([p, q, [q[0], q[1] - .51, q[2]], [p[0], p[1] - .77, p[2]]], tint)
    }
  }
  for (let i = 0; i < 5; i++) {
    const u = -4.9 + i * 2.23
    mesh.box(u, .18, 1.13, 1.9, 1.2, 1.29, oak)
    mesh.box(u, 1.37, 1.13, 1.74, .44, 1.17, dyes[i % 3])
  }
  street.place(mesh, x, floor, z, yaw)
}

function boltsStall(street: Street, x: number, z: number, yaw: number, tint: number) {
  const mesh = new PaintedFacets()
  const { floor, depth } = foundation(x, z, yaw, 7.6, 5.8)
  terrace(mesh, 7.6, 5.8, depth)
  for (const u of [-3.1, 3.1]) mesh.box(u, 0, -1.46, .18, 4.2, .2, timber)
  mesh.beam([-3.34, 4.05, -1.48], [3.34, 4.05, -1.48], .22, .24, oak)
  sunshade(mesh, 0, -1.5, 4.11, 6.7, 3.45, tint)
  mesh.box(0, .23, .52, 5.6, .82, 1.18, oak)
  mesh.box(0, 1.03, .52, 5.88, .16, 1.35, timber)
  for (let i = 0; i < 5; i++) {
    const u = -2.12 + i * .99
    mesh.box(u, 1.2, .71, .83, .3, 1.0, dyes[(i + 1) % 3])
    mesh.drum(u, 1.2, -.48, .27, .23, .92, 8, i % 2 ? linen : tint)
  }
  street.place(mesh, x, floor, z, yaw)
}

function dyeYard(street: Street, x: number, z: number, yaw: number) {
  const mesh = new PaintedFacets()
  const { floor, depth } = foundation(x, z, yaw, 15, 11)
  terrace(mesh, 15, 11, depth)
  for (let i = 0; i < 3; i++) {
    const u = -4.6 + i * 4.1, v = 1.55 - (i % 2) * .5
    mesh.drum(u, .1, v, 1.49, 1.76, 1.75, 12, oak)
    mesh.drum(u, .37, v, 1.56, 1.6, .19, 12, shadow)
    mesh.drum(u, 1.53, v, 1.77, 1.79, .23, 12, shadow)
    mesh.drum(u, 1.82, v, 1.49, 1.49, .055, 12, dyes[i])
    mesh.beam([u + .3, 1.87, v + .3], [u + 1.78, 3.4, v + .55], .13, .16, linen)
  }
  for (const u of [-6, 0, 6]) mesh.box(u, 0, -3.5, .27, 5.3, .24, timber)
  mesh.beam([-6.35, 5.16, -3.5], [6.35, 5.16, -3.5], .23, .22, oak)
  for (let i = 0; i < 7; i++) {
    const u = -5.66 + i * 1.65, low = 1.35 + i % 3 * .34
    mesh.face([[u, 5.14, -3.45], [u + 1.41, 5.14, -3.45], [u + 1.41, low + .12, -3.12], [u, low, -3.12]], dyes[i % 3])
    mesh.face([[u, low + .37, -3.18], [u + 1.41, low + .49, -3.18], [u + 1.41, low + .62, -3.20], [u, low + .50, -3.20]], linen)
  }
  street.place(mesh, x, floor, z, yaw)
}

function streetPath(street: Street, points: readonly XZ[], width: number, fixedFloor?: number) {
  const road = new PaintedFacets()
  const offsets = points.map((_, i) => {
    const a = points[Math.max(0, i - 1)], b = points[Math.min(points.length - 1, i + 1)]
    const dx = b[0] - a[0], dz = b[1] - a[1], factor = width / (2 * Math.hypot(dx, dz))
    return [dz * factor, -dx * factor] as const
  })
  for (let i = 1; i < points.length; i++) {
    const [x, z] = points[i - 1], [endX, endZ] = points[i]
    const dx = endX - x, dz = endZ - z, length = Math.hypot(dx, dz), n = Math.ceil(length / 3)
    const edge = (t: number, side: number): Point => {
      const a = offsets[i - 1], b = offsets[i]
      const u = x + t * dx + side * (a[0] * (1 - t) + b[0] * t)
      const v = z + t * dz + side * (a[1] * (1 - t) + b[1] * t)
      const ground = fixedFloor ?? Math.max(surface(u, v), getFestivalQuarterGroundHeight(u, v) ?? -Infinity)
      return [u, ground + .13, v]
    }
    for (let j = 0; j < n; j++) {
      road.face([edge(j / n, -1), edge(j / n, 1), edge((j + 1) / n, 1), edge((j + 1) / n, -1)], villagePalette.paving)
      if (width < 3 || (i + j) % 3 !== 0) continue
      const p = edge((j + .42) / n, .48 * Math.cos(i * 1.7 + j))
      road.drum(p[0], p[1] + .03, p[2], .34, .34, .04, 5, 0xb6ad98, i + j)
    }
  }
  street.place(road, 0, 0, 0)
}

function villageSquare(street: Street) {
  const x = 165, z = -257
  const mesh = new PaintedFacets()
  const spot = (r: number, t: number, h: number): Point => {
    const u = x + Math.cos(t) * r, v = z + Math.sin(t) * r * .83
    return [u, surface(u, v) + h, v]
  }
  const segments = 24, center = spot(0, 0, .16)
  for (let i = 0; i < segments; i++) {
    const a = i * 2 * Math.PI / segments, b = (i + 1) * 2 * Math.PI / segments
    mesh.face([center, spot(8.1, b, .16), spot(8.1, a, .16)], villagePalette.paving)
    mesh.face([spot(7.65, a, .19), spot(7.65, b, .19), spot(8.06, b, .19), spot(8.06, a, .19)], i % 3 === 0 ? limestone : 0xb4aa92)
    mesh.face([spot(2.65, a, .17), spot(2.65, b, .17), spot(3.10, b, .17), spot(3.10, a, .17)], limestone)
  }
  const y = surface(x, z) + .18
  mesh.drum(x, y, z, 1.65, 1.48, .52, 12, villagePalette.stone)
  mesh.drum(x, y + .51, z, 1.46, 1.48, .98, 12, limestone)
  mesh.drum(x, y + 1.48, z, 1.62, 1.61, .30, 12, honey)
  mesh.drum(x, y + 1.79, z, 1.22, 1.24, .025, 12, 0x688b87)
  for (const sign of [-1, 1]) {
    mesh.box(x + sign * 1.48, y + .45, z, .24, 3.60, .28, timber)
    mesh.beam([x + sign * 1.48, y + 3.3, z], [x + sign * .69, y + 4.06, z], .15, .19, oak)
  }
  mesh.beam([x - 1.90, y + 4.03, z], [x + 1.9, y + 4.03, z], .28, .31, timber)
  mesh.beam([x + .21, y + 1.69, z], [x + .21, y + 3.97, z], .06, .07, brass)
  street.place(mesh, 0, 0, 0)
}

function gardenWalls(street: Street) {
  const mesh = new PaintedFacets()
  const walls: readonly [XZ, XZ][] = [
    [[137, -251], [142, -253]], [[151, -232], [155, -235]], [[147, -272], [151, -274]],
    [[157, -282], [160, -285]], [[166, -289], [170, -292]], [[177, -295], [180, -297]],
  ]
  for (const [[x, z], [toX, toZ]] of walls) {
    const n = Math.ceil(Math.hypot(toX - x, toZ - z) / 1.2)
    for (let j = 0; j < n; j++) {
      const u = x + (toX - x) * (j + .5) / n, v = z + (toZ - z) * (j + .5) / n
      const y = surface(u, v)
      mesh.drum(u, y - .22, v, .73, .61, .79, 6, j % 2 === 0 ? villagePalette.stone : limestone, j)
      mesh.drum(u, y + .48, v, .60, .52, .15, 6, 0xa3a182, j)
      if (j === 1 || j === n - 2) {
        mesh.drum(u - .36, y + .59, v - .38, .44, .78, .59, 6, 0x728762, j)
        mesh.drum(u - .36, y + 1.13, v - .38, .78, .17, .48, 6, 0x91a46f, j)
      }
    }
  }
  for (const [x, z, size] of [[135, -250, 3.4], [152, -228.5, 3.9], [156, -259.1, 2.7], [181, -241.7, 3.5], [161, -293.9, 3.8], [191, -302.7, 3.6]]) {
    const y = surface(x, z)
    mesh.beam([x, y - .24, z], [x + .16 * size, y + .78 * size, z], .16 * size, .15 * size, oak)
    for (const [u, v, h, r, tint] of [[-.29, .11, .74, .35, 0x77926c], [.31, -.12, .84, .40, 0x678769], [.09, .03, 1.05, .38, 0x91a571]]) {
      const bx = x + u * size, bz = z + v * size
      mesh.beam([x + .09 * size, y + .42 * size, z], [bx, y + h * size, bz], .08 * size, .085 * size, timber)
      mesh.drum(bx, y + (h - .2) * size, bz, r * size * .48, r * size, .17 * size, 7, tint)
      mesh.drum(bx, y + (h - .03) * size, bz, r * size, .09 * size, .19 * size, 7, tint)
    }
  }
  street.place(mesh, 0, 0, 0)
}

function launchDeck(street: Street, first: { x: number; z: number }) {
  const { x, z, y: floor } = REGIONAL_ACTIVITIES.festival.pad.position
  const yaw = Math.atan2(first.x - x, first.z - z)
  const mesh = new PaintedFacets()
  mesh.box(0, -.42, 0, 10.6, .38, 14.8, timber)
  for (let i = 0; i < 23; i++) mesh.box(0, -.10, -7.07 + i * .642, 10.5, .10, .62, i % 3 === 0 ? 0xb18e66 : 0xc39e74)
  for (const side of [-1, 1]) {
    for (const v of [-6.65, -.4, 6.55]) {
      const base = surface(...rotate(x, z, yaw, side * 4.91, v)) - floor - .65
      mesh.drum(side * 4.91, base, v, .78, .53, -base + 1.1, 7, oak)
      mesh.drum(side * 4.91, .73, v, .61, .61, .24, 7, brass)
    }
    mesh.beam([side * 4.91, 1.03, -6.65], [side * 4.91, 1.03, 6.55], .18, .19, timber)
    mesh.beam([side * 4.91, -.7, -6.65], [side * 4.91, -4, 5.1], .3, .45, timber)
  }
  mesh.face([[-2.5, .015, 1.4], [0, .015, 4.5], [2.5, .015, 1.4], [0, .015, 2.74]], linen)
  street.place(mesh, x, floor, z, yaw)
}

function pennantGate(street: Street, root: Group, material: MeshLambertMaterial, i: number) {
  const gates = REGIONAL_ACTIVITIES.festival.points
  const { x, y, z } = gates[i], prev = gates[i - 1] ?? REGIONAL_ACTIVITIES.festival.pad.position
  const yaw = Math.atan2(x - prev.x, z - prev.z)
  const posts = new PaintedFacets(), hanging = new PaintedFacets()
  for (const sign of [-1, 1]) {
    const u = sign * 13.1
    const ground = surface(...rotate(x, z, yaw, u, 0)) - y
    posts.drum(u, ground - .7, 0, 2.2, 1.39, 3.3, 8, limestone)
    posts.drum(u, ground + 2.55, 0, .67, .34, 12.1 - ground, 8, oak)
    posts.drum(u, 12.70, 0, .48, .49, .8, 8, brass)
    posts.beam([u, 11.35, 0], [sign * 7.85, 11.35, 0], .27, .27, timber)
    posts.beam([u, 8.1, 0], [sign * 9.4, 11.24, 0], .26, .23, oak)
    wovenCloth(hanging, sign * 8.02, 0, 0, sign * 4.48, 7.75, dyes[i], true)
    // The number of small lanterns distinguishes the three stations even without colour.
    for (let k = 0; k <= i; k++) {
      posts.drum(sign * (8.1 + k * 1.24), 11.57, 0, .42, .2, .78, 6, linen)
    }
  }
  const cable = (t: number): Point => [t * 13.1, 12.04 - 1.61 * (1 - t * t), 0]
  for (let k = 0; k < 8; k++) {
    const p = cable(k / 4 - 1), q = cable((k + 1) / 4 - 1)
    posts.beam(p, q, .12, .12, oak)
    posts.face([p, q, [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2 - 1.2, .19]], k % 2 ? linen : dyes[i])
  }
  street.place(posts, x, y, z, yaw)
  const group = new Group()
  group.position.set(x, y + 11.30, z)
  group.rotation.y = yaw
  const banners = new Mesh(hanging.geometry(), material)
  banners.name = 'Dye pennants ' + (i + 1)
  group.add(banners)
  root.add(group)
  return banners
}

type HomeKind = 'cottage' | 'weaver' | 'bakery'
type HomePlan = readonly [street: 'west' | 'east' | 'guild' | 'hub', kind: HomeKind, x: number, z: number,
  scale: number, doorstep: XZ, fixedFloor?: number]
const homes: readonly HomePlan[] = [
  ['west', 'bakery', 138.4, -247.8, 1.40, [145, -241]],
  ['west', 'cottage', 146.0, -251.1, 1.27, [150, -244]],
  ['west', 'weaver', 150.0, -258.4, 1.32, [157, -251]],
  ['east', 'cottage', 148.6, -228.4, 1.26, [148, -241]],
  ['east', 'weaver', 159.0, -234.0, 1.43, [157, -246]],
  ['east', 'bakery', 173.5, -241.6, 1.32, [168, -251]],
  ['west', 'cottage', 155.1, -267.8, 1.42, [162, -261]],
  ['west', 'weaver', 153.3, -279.2, 1.49, [163, -278]],
  ['guild', 'cottage', 159.4, -289.3, 1.31, [167, -285]],
  ['guild', 'bakery', 166.1, -297.1, 1.39, [173, -290]],
  ['guild', 'weaver', 178.0, -300.8, 1.50, [181, -294]],
  ['guild', 'cottage', 193.2, -296.0, 1.30, [185, -294]],
  ['east', 'cottage', 199.8, -256.2, 1.20, [195, -251]],
  ['east', 'cottage', 206.9, -260.4, 1.31, [200, -254]],
  ['hub', 'weaver', -27.4, -46.9, 1.35, [-21, -45], 5.50],
  ['hub', 'cottage', 43.7, -34.8, 1.32, [38, -38], 4.63],
]
const yards = [
  ['west', 143.2, -265.7, .9], ['east', 184.7, -255.8, -.70], ['guild', 187.9, -306.4, .16],
] as const
const stalls = [
  ['west', 154.2, -249.5, 1.15, indigo], ['east', 174.2, -254.2, -1.35, madder], ['guild', 183.5, -287.8, -2.6, saffron],
] as const
const silkTent = { x: 184.1, z: -239.7, yaw: -.36, width: 17, depth: 13 }
const lanes: readonly (readonly XZ[])[] = [
  [[140.75, -235.28], [148, -241], [157, -247], [165, -255], [171, -265], [171, -269]],
  [[144, -243], [145, -253], [149, -264], [153, -272], [162, -275], [167, -285], [173, -290], [181, -294], [189, -298]],
  [[148, -241], [157, -242], [168, -248], [176, -249], [184, -249], [193, -251], [200, -254]],
  [[165, -255], [161, -262], [162, -275]],
]
function homeLot([, kind, x, z, scale, doorstep, fixed]: HomePlan) {
  const yaw = Math.atan2(doorstep[0] - x, doorstep[1] - z)
  const width = (kind === 'bakery' ? 6.45 : 5.65) * scale
  const depth = (kind === 'weaver' ? 5.45 : 4.85) * scale
  const slab = foundation(x, z, yaw, width, depth, fixed)
  return { ...slab, x, z, yaw, width, span: depth }
}

interface Walkable {
  x: number; z: number; cosine: number; sine: number; halfWidth: number; halfDepth: number
  boundX: number; boundZ: number; top: number; corner: number
}

function walkableSurfaces() {
  const surfaces: Walkable[] = []
  function add(x: number, z: number, yaw: number, width: number, depth: number, top: number, corner = 0) {
    const cosine = Math.cos(yaw), sine = Math.sin(yaw), halfWidth = width / 2, halfDepth = depth / 2
    surfaces.push({
      x, z, cosine, sine, halfWidth, halfDepth, top, corner,
      boundX: Math.abs(cosine) * halfWidth + Math.abs(sine) * halfDepth,
      boundZ: Math.abs(sine) * halfWidth + Math.abs(cosine) * halfDepth
    })
  }
  function lot(x: number, z: number, yaw: number, width: number, depth: number, fixed?: number) {
    add(x, z, yaw, width, depth, foundation(x, z, yaw, width, depth, fixed).floor, 1)
  }
  for (const home of homes) {
    const { x, z, yaw, width, span, floor } = homeLot(home)
    add(x, z, yaw, width, span, floor, 1)
  }
  for (const [, x, z, yaw] of yards) lot(x, z, yaw, 15, 11)
  for (const [, x, z, yaw] of stalls) lot(x, z, yaw, 7.6, 5.8)
  lot(silkTent.x, silkTent.z, silkTent.yaw, silkTent.width, silkTent.depth)
  const { pad, points } = REGIONAL_ACTIVITIES.festival
  const { x, y, z } = pad.position
  add(x, z, Math.atan2(points[0].x - x, points[0].z - z), 10.5, 14.74, y)

  function arcadeDeck(u: number, v: number, width: number, depth: number, top: number) {
    const [x, z] = rotate(192, -274, -.8, u, v)
    add(x, z, -.8, width, depth, 36.65 + top)
  }
  arcadeDeck(0, 7.5, 32, 5.8, .11)
  for (let i = 0; i < 5; i++) arcadeDeck((i - 2) * 5.65, 7.27, 5.7, 3.7, .30)
  for (let j = 0; j < 13; j++) arcadeDeck(-10.7, 11.25 + j * .69, 4.35, .75, .03 - j * .45)
  for (const u of [-8, 0, 8]) arcadeDeck(u, (u === 0 ? -9.1 : -8.2) - .24, 7.9, 3.2, .17)
  return surfaces
}

let decks: Walkable[] | undefined
/** Top of a raised yard, quay or stair tread. The terrain remains authoritative outside the footprint. */
export function getFestivalQuarterGroundHeight(x: number, z: number): number | null {
  const inMarket = x >= 107 && x <= 246 && z >= -334 && z <= -204
  const inAirfield = x >= -38 && x <= 52 && z >= -58 && z <= -25
  if (!inMarket && !inAirfield) return null
  decks ??= walkableSurfaces()
  let height: number | null = inMarket ? ridgeHeight(x, z) : null
  for (const deck of decks) {
    const dx = x - deck.x, dz = z - deck.z
    if (Math.abs(dx) > deck.boundX || Math.abs(dz) > deck.boundZ) continue
    const edgeX = deck.halfWidth - Math.abs(dx * deck.cosine - dz * deck.sine)
    const edgeZ = deck.halfDepth - Math.abs(dx * deck.sine + dz * deck.cosine)
    if (edgeX >= 0 && edgeZ >= 0 && edgeX + edgeZ >= deck.corner) height = Math.max(height ?? -Infinity, deck.top)
  }
  return height
}

export const FESTIVAL_QUARTER_OBSTACLES: readonly SphereObstacle[] = homes.map((home, i) => {
  const [row, kind, x, z, scale] = home
  const { floor } = homeLot(home)
  return { id: `dyers-${row}-${kind}-${i}`, center: { x, y: floor + 2.15 * scale, z }, radius: 1.88 * scale }
})

export function createFestivalQuarter(): QuarterArt {
  const root = new Group()
  root.name = 'Festival dyers quarter'
  // All neighbours share one culling cell per house design; the outpost stays independent.
  const marketHomes = new Group()
  marketHomes.name = 'Homes of the dyers ridge'
  marketHomes.position.set(165, 0, -258)
  root.add(marketHomes)
  const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide, flatShading: true })
  const quays = new Street(), west = new Street(), east = new Street(), guild = new Street(), hub = new Street()
  const streets = { west, east, guild, hub }
  const headland = new PaintedFacets()
  ridge ??= makeDyersRidge()
  for (const { a, b, c, tint } of ridge) headland.face([a, b, c], tint)
  quays.place(headland, 0, 0, 0)
  exchange(quays)
  silkPavilion(east)
  launchDeck(quays, REGIONAL_ACTIVITIES.festival.points[0])
  lanes.forEach((lane, i) => streetPath(quays, lane, i === 0 ? 4.9 : 3.1))
  villageSquare(quays)
  gardenWalls(west)
  for (const home of homes) {
    const [row, kind, x, z, scale, doorstep, fixed] = home
    const { yaw, floor, depth, width, span } = homeLot(home)
    const plinth = new PaintedFacets()
    terrace(plinth, width, span, depth)
    streets[row].place(plinth, x, floor, z, yaw)
    const parent = row === 'hub' ? root : marketHomes
    placeVillageHome(parent, kind, x - parent.position.x, floor, z - parent.position.z, yaw, scale)
    streetPath(streets[row], [rotate(x, z, yaw, 0, span / 2 - .18), doorstep], 1.65 * scale, fixed)
  }
  for (const [row, x, z, yaw] of yards) dyeYard(streets[row], x, z, yaw)
  for (const [row, x, z, yaw, dye] of stalls) boltsStall(streets[row], x, z, yaw, dye)
  const gates = REGIONAL_ACTIVITIES.festival.points.map((_, i) => pennantGate(quays, root, material, i))
  quays.finish('Ribbon regatta and departure deck', root, material)
  west.finish('Master dyers row', root, material)
  east.finish('Weavers market', root, material)
  guild.finish('Cloth exchange and rinsing yards', root, material)
  hub.finish('Festival dispatch offices', root, material)
  return {
    root,
    update(seconds, stage, celebrating) {
      for (let i = 0; i < gates.length; i++) {
        const active = i === stage || celebrating
        gates[i].rotation.x = Math.sin(seconds * 1.56 + i * .71) * (active ? .13 : .045)
        gates[i].scale.y = celebrating ? .78 : active ? 1.16 : i < stage ? .55 : .88
      }
    },
  }
}
