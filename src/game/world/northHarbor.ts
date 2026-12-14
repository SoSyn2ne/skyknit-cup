import { DoubleSide, Group, LOD, Mesh, MeshLambertMaterial } from 'three'
import { PaintedFacets, type Point } from './airwayStonework'
import { halls, wharves, ships } from './regionLandmarks'

const tar = 0x362622, oak = 0x95532d, cedar = 0x6d3525, brass = 0xe1a345
const cloth = 0xf6e0af, madder = 0xb22b23, turf = 0x747932, slate = 0x315354
const sides = [-1, 1]

// All elevations are relative to the tide line. Detail batches can drop out
// independently while the dark rooflines and sail colours stay on the horizon.
function quay(base: PaintedFacets, trim: PaintedFacets, x: number, z: number, w: number, d: number) {
  base.box(x, 2, z, w, .6, d, tar)
  for (let i = 0; i < d; i++) {
    trim.box(x, 2.6, z - d / 2 + i + .5, w, .12, .96, i % 3 ? oak : 0x814627)
  }
  for (const side of sides) {
    const count = Math.ceil(d / 5)
    for (let i = 0; i <= count; i++) {
      const px = x + (w / 2 - .36) * side, pz = z + (i / count - .5) * d
      base.drum(px, -6, pz, .41, .32, 9.4, 6, tar)
      trim.drum(px, 2.9, pz, .37, .37, .2, 6, 0xc39562)
    }
  }
}

function beacon(base: PaintedFacets, trim: PaintedFacets, x: number, z: number) {
  base.drum(x, 2.5, z, .34, .2, 3.9, 7, tar)
  base.drum(x, 6, z, .31, .83, .68, 8, brass)
  base.drum(x, 6.66, z, .6, .03, 1.85, 6, 0xff8024)
  trim.drum(x, 6.7, z, .68, .12, .89, 7, 0xffdf71)
}

/** Swept eaves, paired carved bargeboards and a hooked ridge end. */
function gable(base: PaintedFacets, trim: PaintedFacets, x: number, y: number, z: number,
  half: number, rise: number, length: number, tile: number) {
  const ridge = y + rise
  const roof = (side: number, t: number, end: number): Point =>
    [x + side * half * t, y + rise * (1 - t) ** 1.42, z + length * end]
  for (const end of sides) {
    const front = z + end * length
    for (const side of sides) {
      for (let i = 0; i < 4; i++) {
        const a = i / 4, b = (i + 1) / 4
        const p = roof(side, a, end), q = roof(side, b, end)
        base.face([[x, y, front], p, q], cedar)
        if (end === 1) {
          base.face([p, q, roof(side, b, -1), roof(side, a, -1)], tile, .85 + i * .08)
          for (let row = 0; row < 3; row++) {
            const t = a + row / 12
            trim.beam(roof(side, t, -1), roof(side, t, 1), .09, .13, tile === turf ? 0x63632c : 0x203638)
          }
        }
        base.beam(p, q, .54, .48, tar)
        trim.beam([p[0], p[1], front + end * .29], [q[0], q[1], front + end * .29], .11, .16, brass)
      }
      const apex: Point = [x, ridge, front]
      const tip: Point = [x + side * half * .19, ridge + rise * .22, front]
      base.beam(apex, tip, .41, .44, oak)
      trim.beam(tip, [tip[0], tip[1] + .77, front], .38, .38, brass)
      trim.beam([x, y, front], [x + side * half * .36, y + rise * .51, front], .25, .29, oak)
    }
    base.beam([x, ridge, front], [x, ridge + 1, front + end * 1.45], .58, .55, brass)
  }
  base.beam([x, ridge, z - length], [x, ridge, z + length], .54, .54, oak)
}

function lodge(base: PaintedFacets, trim: PaintedFacets, x: number, z: number, scale: number, tile: number) {
  const w = 4 * scale, depth = 6 * scale, floor = 3.2
  base.box(x, floor, z, 2 * w, w, 2 * depth, cedar)
  gable(base, trim, x, floor + w, z, w * 1.31, w * 1.45, depth + .83, tile)
  base.box(x, floor, z + depth, w * .58, w * .85, .35, tar)
  for (const s of sides) {
    for (let j = -2; j <= 2; j++) {
      const pz = z + j * depth / 2
      trim.box(x + s * w, floor, pz, .44, w, .36, tar)
      if (j < 2) base.box(x + s * w, floor + w * .42, pz + depth / 4, .14, .86, .77, 0xffb444)
    }
    trim.box(x + s * w * .59, floor + w * .39, z + depth, .79, 1, .12, 0xffc258)
  }
}

function tradingHall(base: PaintedFacets, trim: PaintedFacets) {
  base.drum(0, -6, -1, 28, 23, 8, 11, 0x4e4541)
  base.box(0, 1, 0, 39, 2.2, 36, 0x807368)
  quay(base, trim, 0, 21, 39, 8)
  for (const s of sides) {
    quay(base, trim, 15 * s, 31, 4, 14)
    beacon(base, trim, s * 15, 37)
    lodge(base, trim, s * 14, 10, .97, turf)
    lodge(base, trim, s * 15, -6, .84, slate)
    base.box(s * 7, 3, 15, .85, 12, .8, tar)
    base.box(s * 7, 6, 15.5, 2.2, 7.6, .17, madder)
    trim.arch(s * 7, 10.6, 15.65, .58, .17, .07, 0, 2 * Math.PI, 10, [brass])
    trim.beam([s * 7, 8.2, 15.7], [s * 7, 12.7, 15.7], .09, .19, brass)
    for (let i = 0; i < 8; i++) {
      const pz = -14 + i * 4
      base.box(s * 9, 3, pz, .8, 8, .8, tar)
      trim.beam([s * 10, 3, pz], [s * 9, 8, pz], .5, .62, oak)
      base.box(s * 8.85, 6, pz + 1.8, .14, 2.5, 1.2, 0xffad43)
    }
  }
  base.box(0, 3, -1, 17.7, 8, 29, cedar)
  gable(base, trim, 0, 10, -1, 12, 12, 16, slate)
  base.box(0, 13, -3, 13.5, 9, 19, tar)
  for (const s of sides) {
    for (let i = -3; i <= 3; i++) {
      base.box(s * 6.78, 17.7, i * 2.3 - 3, .3, 3, 1.18, 0xffb74d)
      trim.box(s * 6.93, 17.7, i * 2.3 - 3, .24, 3, .16, oak)
    }
  }
  gable(base, trim, 0, 21, -3, 9.4, 10, 11.5, slate)
  base.box(0, 23, -4, 7, 8, 8, cedar)
  gable(base, trim, 0, 30, -4, 5.8, 8.3, 5.6, slate)
  base.box(0, 3.2, 14, 8, 6, 9, tar)
  gable(base, trim, 0, 9, 14, 5.3, 7, 5.4, slate)
  for (const s of sides) {
    base.box(s * 3.4, 3, 19, .7, 6, .7, oak)
    beacon(base, trim, s * 4.5, 21)
  }
  trim.arch(0, 12, 19.52, .91, .26, .16, 0, Math.PI * 2, 14, [brass])
  for (let i = 0; i < 4; i++) trim.box(0, 2.72, 20 - i * .46, 6, .15 * (i + 1), .48, oak)
}

function fishingVillage(base: PaintedFacets, trim: PaintedFacets) {
  base.drum(0, -6, -1, 26, 20, 9.2, 10, 0x504943)
  quay(base, trim, 0, 13, 36, 7)
  for (const s of sides) {
    lodge(base, trim, s * 12, 3, s < 0 ? 1.1 : .86, s < 0 ? slate : turf)
    quay(base, trim, s * 9, 21, 4, 11)
    beacon(base, trim, s * 9, 26)
  }
  lodge(base, trim, -1, -3, 1.52, turf)
  lodge(base, trim, 10, -10, .89, 0x92432a)
}

function longship(base: PaintedFacets, trim: PaintedFacets) {
  // Clinker hull sections curve up and narrow towards either stem.
  const station = (i: number, s: number, rail: number): Point => {
    const u = i / 8
    return [s * (.15 + (1 - u * u) * (1.4 + rail * 1.28)), -.81 + rail * 3 + u ** 6 * 2.66, u * 12]
  }
  for (const s of sides) {
    for (let i = -8; i < 8; i++) {
      const a = station(i, s, 1), b = station(i + 1, s, 1)
      base.face([station(i, s, 0), station(i + 1, s, 0), b, a], cedar, .93 + .08 * Math.sin(i))
      base.face([a, b, station(i + 1, 0, 1), station(i, 0, 1)], oak)
      base.beam(a, b, .19, .23, brass)
      if (Math.abs(i) < 6) {
        const [x, y, z] = a
        const shield: Point[] = []
        for (let j = 0; j < 10; j++) {
          const angle = j * Math.PI / 5
          shield.push([x + s * .16, y - .5 + .63 * Math.sin(angle), z + .63 * Math.cos(angle)])
        }
        trim.face(shield, i % 2 ? madder : cloth)
        trim.beam([x, y - .5, z], [x + s * .31, y - .5, z], .3, .3, tar)
      }
    }
    base.beam([0, 1.5, 11.45 * s], [0, 6.3, 13 * s], .65, .73, oak)
    base.beam([0, 6.3, 13 * s], [0, 7.2, 12.5 * s], .6, .69, brass)
    base.beam([0, 7.2, 12.5 * s], [0, 7.5, 13.95 * s], .64, .57, brass)
    trim.beam([0, 18, 0], [0, 4.6, 11.8 * s], .094, .094, tar)
    trim.beam([0, 18, 0], [s * 7, 15.6, 0], .082, .082, tar)
  }
  base.drum(0, 1.9, 0, .3, .13, 16.7, 7, tar)
  base.beam([-8, 15.65, 0], [8, 15.65, 0], .25, .25, oak)
  base.face([[0, 18.42, 0], [4.4, 17.81, .48], [0, 17.34, 0]], madder)
  const sail = (u: number, v: number): Point => [
    u * (7.62 - .8 * v), 15.6 - v * (10.85 + 1.32 * u * u),
    .25 + Math.sin(v * Math.PI) * (2.84 - u * u) + .8 * v,
  ]
  for (let i = 0; i < 9; i++) {
    const a = i * 2 / 9 - 1, b = a + 2 / 9
    for (let j = 0; j < 8; j++) {
      const t = j / 8, u = (j + 1) / 8
      base.face([sail(a, t), sail(b, t), sail(b, u), sail(a, u)], i % 2 ? cloth : madder, .86 + .14 * Math.cos(t * Math.PI))
    }
  }
}

export function addNorthHarbor(root: Group): void {
  const material = new MeshLambertMaterial({ vertexColors: true, side: DoubleSide })
  function fleet(name: string, build: (base: PaintedFacets, trim: PaintedFacets) => void,
    placements: [x: number, z: number, yaw: number, size: number][]) {
    const base = new PaintedFacets(), trim = new PaintedFacets()
    build(base, trim)
    const shell = base.geometry(), detail = trim.geometry()
    for (const [x, z, yaw, size] of placements) {
      const group = new Group()
      group.name = name
      group.position.set(x, -5, z)
      group.rotation.y = yaw
      group.scale.setScalar(size)
      const lod = new LOD()
      lod.addLevel(new Mesh(detail, material), 0)
      lod.addLevel(new Group(), 240 * size, .09)
      group.add(new Mesh(shell, material), lod)
      root.add(group)
    }
  }
  fleet('Fjord_StaveHall', tradingHall, halls)
  fleet('Fjord_Wharf', fishingVillage, wharves)
  fleet('Fjord_TradingLongship', longship, ships)
}
