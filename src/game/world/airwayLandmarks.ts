import { DoubleSide, Group, Mesh, MeshLambertMaterial, Scene } from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'
import type { Vec3Value } from '../flight/flightModel'
import type { RenderQualityTier } from '../quality/qualityPolicy'
import { AIRWAY_SITES, type AirwaySite, type AirwaySiteId } from './airwayAtlas'
import { PaintedFacets, type Point } from './airwayStonework'

const STONE = 0xb4a597, SHALE = 0x6e7074, DARK = 0x53565e, TURF = 0x80886c
const OAK = 0x906647, ENDGRAIN = 0x68513f, TILE = 0xa7624f, PAPER = 0xe5cf95
const BRASS = 0xb99862, COPPER = 0x9e7761, PATINA = 0x5c9488, NAVY = 0x526f83
const FIRE = 0xef9859, PI = Math.PI
const limestone = [0xb6a99a, 0xa79a8f, 0xb9aa98, 0xaa9f94]

type Motion = (time: number, pulse: number, age: number) => void
type AnimatedPart = (name: string, art: PaintedFacets, at: Point) => Mesh
type SiteArt = {
  site: AirwaySite
  stone: PaintedFacets
  trim: PaintedFacets
  animated: AnimatedPart
  motions: Motion[]
}

function pile(art: SiteArt, x: number, z: number, top: number, radius: number) {
  const bottom = -24 - art.site.position.y
  const middle = bottom + (top - bottom) * .63
  art.stone.drum(x, bottom, z, radius * 1.35, radius * .88, middle - bottom, 7, DARK, .22)
  art.stone.drum(x, middle, z, radius * .88, radius, top - middle, 7, SHALE, .22)
  art.stone.drum(x, top - .8, z, radius * 1.025, radius * .98, .82, 7, TURF, .22)
}

function headland(art: SiteArt, x: number, z: number, top: number, width: number, depth: number, volcanic = false) {
  // Each outcrop widens into the low cloud bank; the exposed stratigraphy
  // carries the masonry instead of leaving a tower balanced on a bare post.
  const outline = [[-1, -.22], [-.79, -.76], [-.19, -1], [.52, -.83], [1, -.32], [.91, .48], [.41, .93], [-.12, .85], [-.82, .61]]
  const ledge = (h: number, reach: number): Point[] => outline.map(([u, v], i) =>
    [x + u * width * reach, h + Math.sin(i * 1.7) * .25, z + v * depth * reach])
  const bottom = -45 - art.site.position.y
  const cuts = [[bottom, 1.34], [top - 8.4, 1.02], [top - 6.5, .95], [top - 5.8, 1.02], [top - 2.5, 1.01], [top - 1.5, 1.05], [top, .98]]
  const palette = volcanic ? [0x514551, 0x705554, 0xa16854, 0x78605e, 0xa17f6e, 0x70605a] :
    [0x666777, 0x85808b, 0xab9b94, 0x827d85, 0xb4a599, 0x8b867d]
  let lower = ledge(...cuts[0] as [number, number])
  for (let level = 1; level < cuts.length; level++) {
    const upper = ledge(...cuts[level] as [number, number])
    for (let i = 0; i < outline.length; i++) {
      const j = (i + 1) % outline.length
      art.stone.face([lower[i], upper[i], upper[j], lower[j]], palette[level - 1], .95 + .05 * Math.cos(i * 4.2))
    }
    lower = upper
  }
  art.stone.face([...lower].reverse(), volcanic ? 0x8d7769 : TURF)
}

function windTree(mesh: PaintedFacets, x: number, y: number, z: number, size: number) {
  mesh.beam([x, y, z], [x + .18 * size, y + .76 * size, z], .12 * size, .12 * size, ENDGRAIN)
  for (const [along, h, span, shade] of [[-.12, .63, .27, 0x698772], [.33, .71, .36, 0x628772], [.14, .89, .32, 0x7d966b]]) {
    const bx = x + along * size
    mesh.beam([x + .10 * size, y + .38 * size, z], [bx, y + h * size, z], .074 * size, .095 * size, OAK)
    mesh.drum(bx, y + (h - .13) * size, z, span * .43 * size, span * size, .14 * size, 7, shade)
    mesh.drum(bx, y + (h + .01) * size, z, span * size, .07 * size, .17 * size, 7, shade)
  }
}

function pitchedRoof(mesh: PaintedFacets, x: number, eave: number, z: number,
  halfSpan: number, halfDepth: number, rise: number, tint: number) {
  const front = z + halfDepth, back = z - halfDepth, ridge = eave + rise
  mesh.face([[x - halfSpan, eave, front], [x, ridge, front], [x, ridge, back], [x - halfSpan, eave, back]], tint, .9)
  mesh.face([[x, eave + rise, front], [x + halfSpan, eave, front], [x + halfSpan, eave, back], [x, ridge, back]], tint)
  mesh.beam([x, ridge, back - .25], [x, ridge, front + .25], .35, .36, COPPER)
  for (const f of [front, back]) {
    mesh.beam([x - halfSpan, eave, f], [x, ridge, f], .34, .38, OAK)
    mesh.beam([x, ridge, f], [x + halfSpan, eave, f], .34, .38, OAK)
  }
}

function pennant(mesh: PaintedFacets, width: number, height: number, tint: number) {
  const low: Point = [0, -height, 0], upper: Point = [0, 0, 0], belly: Point = [width * .44, -height * .42, .29]
  mesh.face([low, upper, belly], tint, .83)
  mesh.face([upper, [width, -height * .24, .12], belly], tint)
  mesh.face([belly, [width, -height * .80, .18], low], tint, .92)
}

function harbor(art: SiteArt) {
  const { site, stone, trim, animated } = art
  const village = site.id === 'windmill-village'
  const x = village ? -11 : site.radius * .79, z = village ? 21 : 1.5
  const floor = village ? -10.6 : site.id === 'emberwatch-landing' ? -7.6 : -5.7
  stone.drum(x, floor - .6, z, 1.0, .75, .96, 8, SHALE)
  stone.drum(x, floor + .33, z, .23, .13, 7.1, 8, OAK)
  trim.beam([x - 1.1, floor + 6.3, z], [x + 1.2, floor + 6.3, z], .17, .17, BRASS)
  const flag = new PaintedFacets()
  pennant(flag, 3.7, 1.15, village ? TILE : site.id === 'emberwatch-landing' ? FIRE : PAPER)
  const part = animated('Departure pennant', flag, [x, floor + 6.1, z])
  art.motions.push((t, p) => {
    part.position.y = floor + 5.9 + p * 1.22
    part.rotation.y = Math.sin(t * 1.7) * .16 + p * .38
    part.scale.x = .86 + p * .14
  })
}

function bridge(art: SiteArt) {
  const { stone, trim, site } = art
  const native = site.id === 'crown-race-arch'
  if (!native) {
    // A walkable water channel crosses all three arch spans on one grade.
    for (const side of [-1, 1]) {
      headland(art, side * 27.8, -1.5, -4.5, 11.3, 9.8)
      windTree(trim, side * 30.1, -4.45, -5.1, 4.7)
      windTree(trim, side * 33.0, -4.45, -3.4, 3.4)
      pile(art, side * 14.1, 0, -4.25, 3.2)
      pile(art, side * 26.3, 0, -4.5, 2.6)
      for (const x of [side * 14.1, side * 26.3]) {
        stone.box(x, -4.8, 0, 3.9, 6, 4.4, STONE)
        stone.box(x, .7, 0, 4.3, .57, 4.85, limestone[2])
      }
      stone.arch(side * 20.4, -.4, 0, 4.35, 1.4, 4.4, 0, PI, 13, limestone, .006)
      stone.box(side * 20.4, 5.31, 0, 11.8, 8.1, 4.20, STONE)
      for (let j = 0; j < 8; j++) {
        const ax = side * 20.4 + 5.75 * Math.cos(j * PI / 8), ay = -.4 + 5.75 * Math.sin(j * PI / 8)
        const bx = side * 20.4 + 5.75 * Math.cos((j + 1) * PI / 8), by = -.4 + 5.75 * Math.sin((j + 1) * PI / 8)
        for (const z of [-2.1, 2.1]) stone.face([[ax, 5.38, z], [bx, 5.38, z], [bx, by, z], [ax, ay, z]], STONE)
      }
      for (let j = 0; j < 3; j++) {
        const x = side * (16.3 + j * 3.7)
        trim.box(x, 8.15, 2.13, .83, 2.7, .16, SHALE)
        trim.arch(x, 10.85, 2.2, .41, .17, .12, 0, PI, 5, [limestone[2]])
      }
    }
    stone.arch(0, 0, 0, 11.7, 1.7, 4.4, 0, PI, 23, limestone, .003)
    // Spandrels fill the space between the semicircle and the level trough.
    for (let i = 0; i < 16; i++) {
      const a = i * PI / 16, b = (i + 1) * PI / 16
      const x1 = Math.cos(a) * 13.4, y1 = Math.sin(a) * 13.4
      const x2 = Math.cos(b) * 13.4, y2 = Math.sin(b) * 13.4
      for (const z of [-2.12, 2.12]) {
        const face: Point[] = [[x1, 13.48, z], [x2, 13.48, z], [x2, y2, z], [x1, y1, z]]
        stone.face(z < 0 ? face.reverse() : face, limestone[0])
      }
    }
    stone.box(0, 13.39, 0, 55, .56, 4.65, limestone[2])
    stone.box(0, 13.95, 0, 55, .09, 2.25, PATINA)
    for (const z of [-1.64, 1.64]) stone.box(0, 13.9, z, 55, .58, 1.05, STONE)
  }
  const lights = new PaintedFacets()
  const span = native ? 6.0 : 11.6
  for (const side of [-1, 1]) {
    const x = side * span
    trim.box(x, .6, 2.5, .68, 1.9, .7, ENDGRAIN)
    lights.drum(x, 1.12, 2.9, .41, .36, .76, 6, PAPER)
    trim.drum(x, 1.89, 2.9, .63, .13, .44, 6, COPPER)
  }
  const part = art.animated('Arch passage lanterns', lights, [0, 0, 0])
  art.motions.push((_t, p) => part.scale.set(1, 1 + p * .35, 1 + p * .16))
}

function chimes(art: SiteArt) {
  const reed = art.site.id === 'reed-belfry'
  const { stone, trim } = art
  headland(art, -1.8, -1, -7.1, 16.8, 8.6, !reed)
  if (reed) {
    windTree(trim, -13, -7, 1.6, 4.6)
    for (let i = 0; i < 12; i++) {
      const x = 10.5 + (i % 4) * .62, z = -3.9 + Math.floor(i / 4) * .9
      trim.beam([x, -7, z], [x + .64, -4.6 + Math.sin(i) * .63, z + .2], .12, .18, BRASS)
    }
  }
  for (const side of [-1, 1]) {
    const x = side * 8.9
    pile(art, x, 0, -6.6, 2.7)
    stone.drum(x, -6.6, 0, 1.8, 1.26, 9.8, reed ? 8 : 6, reed ? STONE : SHALE)
    stone.box(x, 2.8, 0, 2.8, .65, 3.24, reed ? OAK : STONE)
    stone.beam([x, -3.4, 0], [x - side * 4.0, 4.8, 0], .46, .56, reed ? OAK : BRASS)
  }
  stone.box(0, 4.5, 0, 20.8, .72, 1.14, OAK)
  if (reed) {
    pitchedRoof(stone, 0, 5.45, 0, 11.5, 3.3, 3.3, NAVY)
    for (const x of [-8.9, 8.9]) trim.box(x, 3.45, 0, .62, 2.15, .68, OAK)
  } else {
    for (let i = 0; i < 7; i++) {
      const x = -11 - i % 3 * 1.32, z = (i - 3) * .84
      stone.drum(x, -12, z, 1.1, .88, 11.2 + (i % 4) * 1.3, 6, i % 2 ? DARK : SHALE)
    }
  }
  for (let i = 0; i < 3; i++) {
    const x = i === 0 ? -6.8 : 4.9 + (i - 1) * 2.15
    const instrument = new PaintedFacets()
    const length = 2.4 + i * .81
    instrument.drum(0, -1.15, 0, .09, .09, 1.15, 5, ENDGRAIN)
    instrument.drum(0, -length - 1, 0, .47, .37, length, 8, BRASS)
    instrument.drum(0, -length - 1.30, 0, .66, .46, .31, 8, COPPER)
    instrument.drum(0, -length - 1.66, 0, .15, .18, .37, 6, DARK)
    const bell = art.animated('Tuned bronze tube', instrument, [x, 4.5, 0])
    art.motions.push((time, p, age) => {
      bell.rotation.z = .012 * Math.sin(time * 1.1 + i) + .41 * p * Math.sin(age * 8.7 - i * .62)
    })
  }
}

function updraft(art: SiteArt) {
  const native = art.site.id === 'sunheart-caldera'
  if (!native) {
    headland(art, -2, 0, -11.1, 12.3, 11.4)
    windTree(art.trim, -10, -11, 3.3, 3.7)
    pile(art, 0, 0, -11, 7.8)
    art.stone.drum(0, -11.4, 0, 7.9, 8.7, 1.38, 14, STONE)
    art.stone.drum(0, -10.01, 0, 7.55, 7.0, .35, 14, PATINA)
    for (let i = 0; i < 12; i++) {
      const a = i * 2 * PI / 12
      art.trim.beam([Math.cos(a) * 2.4, -9.65, Math.sin(a) * 2.4],
        [Math.cos(a + .43) * 6.65, -9.39, Math.sin(a + .43) * 6.65], .62, .26, BRASS)
    }
  }
  const feathers = new PaintedFacets()
  for (let j = 0; j < 3; j++) {
    const turn = j * 2 * PI / 3, inner = native ? 7.5 : 5.5
    for (let i = 0; i < 8; i++) {
      const a = turn + i * .13, b = a + .13
      const p = (angle: number, h: number): Point => [inner * Math.cos(angle), j * 1.65 + h, inner * Math.sin(angle)]
      feathers.face([p(a, i * .34), p(b, (i + 1) * .34), p(b, (i + 1) * .34 + .22), p(a, i * .34 + .22)],
        native ? FIRE : 0xc4dece)
    }
  }
  const plume = art.animated('Spiralling thermal streamers', feathers, [0, -8, 0])
  art.motions.push((t, p) => {
    plume.rotation.y = t * .49
    plume.position.y = -8 + 1.1 * Math.sin(t * 1.1) + p * 3.0
    plume.scale.y = 1 + p * .55
  })
}

function signal(art: SiteArt) {
  const { stone, trim } = art
  if (art.site.id === 'kiln-headland') {
    headland(art, 1.5, -2, -9, 22, 11, true)
    for (let i = 0; i < 3; i++) {
      const [x, z, h] = kilnChimneys[i]
      pile(art, x, z, -9, 3.8)
      stone.drum(x, -9, z, 3.7, 3.4, 3.2, 10, TILE)
      stone.drum(x, -5.8, z, 3.5, 1.4, 4.0, 10, TILE)
      stone.drum(x, -1.8, z, 1.38, .95, h, 9, COPPER)
      trim.drum(x, h - 1.9, z, 1.37, 1.37, .55, 9, DARK)
      const coal = new PaintedFacets()
      coal.drum(0, 0, 0, .72, .41, .7, 8, FIRE)
      coal.drum(0, .52, 0, .37, .03, .55, 7, PAPER)
      const fire = art.animated('Kiln chimney embers', coal, [x, h - 1.39, z])
      art.motions.push((t, p, age) => { fire.scale.y = .6 + Math.sin(t * 2.0 + i) * .12 + p * (1.4 + .6 * Math.sin(age * 5 - i)) })
    }
    return
  }
  const survey = art.site.id === 'chartmakers-quay'
  headland(art, survey ? 11 : 0, -1, -8.05, survey ? 8.0 : 16.6, survey ? 8.8 : 10.2)
  windTree(trim, survey ? 14 : -12.7, -8, -3.9, 4.1)
  const xs = survey ? [9.5] : [-10, 11]
  for (const x of xs) {
    pile(art, x, 0, -7.9, 3.45)
    stone.drum(x, -8.2, 0, 2.45, 1.66, 2.4, 8, STONE)
    stone.drum(x, -5.8, 0, .54, .28, 13.4, 8, OAK)
    trim.beam([x, -4.4, 0], [x - 2.3, 3.9, 0], .22, .27, BRASS)
    trim.box(x, 3.8, 0, 7.2, .36, .42, OAK)
    const vane = new PaintedFacets()
    if (survey) {
      stone.box(x, -6.0, -1.9, 6.7, 2.9, 4.5, OAK)
      pitchedRoof(trim, x, -3.1, -1.9, 4.0, 2.8, 1.65, PATINA)
      vane.arch(0, 0, 0, 2.1, .18, .22, 0, 2 * PI, 24, [BRASS])
      vane.beam([-3.6, 0, 0], [3.6, 0, 0], .16, .16, BRASS)
      vane.face([[2.5, .95, 0], [4.35, 0, 0], [2.5, -.82, 0]], PAPER)
    } else {
      pennant(vane, 5.5, 4.2, x < 0 ? NAVY : PATINA)
      vane.beam([0, 0, 0], [5.5, -.9, .12], .14, .14, BRASS)
    }
    const moving = art.animated('Wind instrument', vane, [x, survey ? 6.4 : 3.8, 0])
    art.motions.push((t, p, age) => {
      moving.rotation.y = (survey ? t * .12 : Math.sin(t * .95 + x) * .14) + p * (1.2 + .22 * Math.sin(age * 4))
      if (!survey) moving.scale.x = .66 + .34 * p
    })
  }
}

function observatory(art: SiteArt) {
  const { stone, trim } = art
  for (const side of [-1, 1]) {
    headland(art, side * 18.5, -1, -6.7, 6.4, 8.6)
    pile(art, side * 15.4, 0, -6.4, 3.5)
    stone.drum(side * 15.4, -6.7, 0, 2.45, 1.44, 7, 9, STONE)
    trim.beam([side * 14.2, .42, 0], [side * 17, .42, 0], 1.0, .77, BRASS)
  }
  stone.arch(0, 0, 0, 15.1, .7, .97, 0, 2 * PI, 48, [PATINA, 0x789d8c])
  const brass = new PaintedFacets()
  brass.arch(0, 0, 0, 14.1, .45, .4, 0, 2 * PI, 48, [BRASS])
  for (let i = 0; i < 24; i++) {
    const a = i * PI / 12
    brass.beam([Math.cos(a) * 14.49, Math.sin(a) * 14.49, 0],
      [Math.cos(a) * 15.18, Math.sin(a) * 15.18, 0], .12, .18, PAPER)
  }
  const wheel = art.animated('Meridian armillary', brass, [0, 0, 0])
  art.motions.push((time, pulse) => {
    wheel.rotation.x = .26 * (1 - pulse)
    wheel.rotation.z = .11 * Math.sin(time * .3) + .84 * pulse
  })
}

function buildSite(site: AirwaySite, material: MeshLambertMaterial) {
  const root = new Group()
  const detail = new Group()
  root.name = 'Airway_' + site.id
  root.position.set(site.position.x, site.position.y, site.position.z)
  root.rotation.y = site.yaw
  root.add(detail)
  const motions: Motion[] = []
  const animated: AnimatedPart = (name, facets, at) => {
    const part = new Mesh(facets.geometry(), material)
    part.name = name
    part.position.set(...at)
    root.add(part)
    return part
  }
  const art: SiteArt = { site, stone: new PaintedFacets(), trim: new PaintedFacets(), animated, motions }
  buildStructure[site.kind](art)
  for (const [facets, parent] of [[art.stone, root], [art.trim, detail]] as const) {
    const geometry = facets.geometry()
    if (geometry.getAttribute('position').count) parent.add(new Mesh(geometry, material))
    else geometry.dispose()
  }
  return { root, detail, motions }
}

const buildStructure = { harbor, arch: bridge, chimes, updraft, signal, observatory }
const kilnChimneys = [[-11, 0, 6.7], [10, 1, 8.8], [16, -3, 5.2]] as const

/** Solid piers and cliff feet use the existing swept-sphere exploration collision path. */
const pierPlacements: Partial<Record<AirwaySiteId, readonly [number, number, number, number][]>> = {
  'ribbon-viaduct': [[-14.1, -2, 0, 2.7], [14.1, -2, 0, 2.7], [-26.3, -2, 0, 2.5], [26.3, -2, 0, 2.5]],
  'basalt-organ': [[-8.9, -1, 0, 1.66], [8.9, -1, 0, 1.66]],
  'reed-belfry': [[-8.9, -1, 0, 1.66], [8.9, -1, 0, 1.66]],
  'meridian-dish': [[-15.4, -2, 0, 2], [15.4, -2, 0, 2]],
  'bluecloth-beacon': [[-10, -5, 0, 2.8], [11, -5, 0, 2.8]],
  'chartmakers-quay': [[9.5, -5.8, -1.7, 3.1]],
  'kiln-headland': [[-11, -4.6, 0, 3], [10, -4.6, 1, 3], [16, -4.6, -3, 3]],
  'swallow-lift': [[0, -13, 0, 6]],
}
export const AIRWAY_OBSTACLES: readonly SphereObstacle[] = AIRWAY_SITES.flatMap(site => {
  const placements = pierPlacements[site.id] ?? []
  const cosine = Math.cos(site.yaw)
  const sine = Math.sin(site.yaw)
  return placements.map(([x, y, z, radius], i) => ({
    id: `airway-${site.id}-${i}`,
    radius,
    center: {
      x: site.position.x + cosine * x + sine * z,
      y: site.position.y + y,
      z: site.position.z - sine * x + cosine * z,
    },
  }))
})

export function createAirwayLandmarks(scene: Scene, reducedMotion: () => boolean = () => false) {
  const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide, flatShading: true })
  const collection = new Group()
  collection.name = 'Airway landmarks'
  collection.visible = false
  scene.add(collection)
  const sites = new Map<AirwaySiteId, ReturnType<typeof buildSite>>()
  const reactions = new Map<AirwaySiteId, number>()
  let disposed = false
  function update(position: Vec3Value, seconds: number, visible: boolean, tier: RenderQualityTier) {
    if (disposed) return
    collection.visible = visible
    if (!visible) return
    const reduced = reducedMotion()
    const visibilityRadius = tier === 'low' ? 255 : 360
    const detailRadius = tier === 'low' ? 105 : 180
    for (const site of AIRWAY_SITES) {
      const dx = position.x - site.position.x
      const dy = position.y - site.position.y
      const dz = position.z - site.position.z
      const distanceSquared = dx * dx + dy * dy + dz * dz
      const near = distanceSquared < visibilityRadius * visibilityRadius
      let art = sites.get(site.id)
      if (!art && near) {
        art = buildSite(site, material)
        sites.set(site.id, art)
        collection.add(art.root)
      }
      if (!art) continue
      art.root.visible = near
      if (!near) continue
      art.detail.visible = distanceSquared < detailRadius * detailRadius
      const last = reactions.get(site.id)
      const age = last === undefined ? 0 : Math.max(0, seconds - last)
      const pulse = last === undefined || age > 4 ? 0 : Math.min(1, age * 6) * Math.exp(-age * .72)
      for (const motion of art.motions) motion(reduced ? 0 : seconds, pulse, reduced ? .24 : age)
    }
  }
  return {
    update,
    react(siteId: AirwaySiteId, seconds: number) {
      if (!disposed) reactions.set(siteId, seconds)
    },
    debugSnapshot() {
      const visibleSiteIds: AirwaySiteId[] = []
      if (collection.visible) {
        for (const [id, art] of sites) {
          if (art.root.visible) visibleSiteIds.push(id)
        }
      }
      return { visibleSiteIds, builtSiteCount: sites.size, disposed }
    },
    dispose() {
      if (disposed) return
      disposed = true
      collection.removeFromParent()
      collection.traverse(object => { if (object instanceof Mesh) object.geometry.dispose() })
      material.dispose()
      collection.clear()
      sites.clear()
      reactions.clear()
    },
  }
}
