import { Group, LOD, Mesh, MeshLambertMaterial, Object3D } from 'three'
import { shrines, harbors } from './regionLandmarks'
import { PaintedFacets, type Point } from './airwayStonework'

const limestone = 0xd2a660, sand = 0xf3cf83, ochre = 0xaf6a31
const basalt = 0x354542, shade = 0x402a24, jade = 0x03988b, patina = 0x12665b
const gold = 0xffb52c, light = 0xffe282, copper = 0xba5b1e
const circle = Math.PI * 2

/** Chamfered masonry courses. The recessed bronze seam below each cap
 * keeps the stair-step profile legible in shadow from across the water. */
function terrace(p: PaintedFacets, y: number, half: number, height: number, tint: number) {
  const ring = (r: number, h: number): Point[] => {
    const s = r * .62
    return [[-s,h,-r], [-r,h,-s], [-r,h,s], [-s,h,r],
      [s,h,r], [r,h,s], [r,h,-s], [s,h,-r]]
  }
  const top = y + height
  p.shell(ring(half, y), ring(half - 1.25, top - .8), tint)
  p.shell(ring(half - 1.25, top - .8), ring(half - .25, top - .48), shade)
  p.shell(ring(half - .25, top - .48), ring(half - .25, top), gold)
}

function stela(p: PaintedFacets, x: number, y: number, z: number, h: number) {
  const w = h * .22
  p.box(x, y, z, w * 1.3, h * .1, w * 1.3, ochre)
  p.box(x, y + h * .1, z, w, h * .74, w, basalt)
  p.box(x, y + h * .21, z + w / 2, w * .53, h * .48, .2, gold)
  p.box(x, y + h * .25, z + w / 2 + .1, w * .27, h * .27, .2, jade)
  p.box(x, y + h * .8, z, w * 1.2, h * .08, w * 1.2, gold)
  p.drum(x, y + h * .88, z, w * .75, w * .09, h * .15, 4, light, Math.PI / 4)
}

function sunCrown(p: PaintedFacets, y: number, detailed: boolean) {
  // A hammered gold boss framed by a jade calendar and openwork rays.
  const polar = (a: number, r: number, z: number): Point =>
    [Math.cos(a) * r, y + Math.sin(a) * r, z]
  const n = detailed ? 32 : 16
  p.arch(0, y, 0, 5.4, 1.7, 1.4, 0, circle, n, [gold, light])
  p.arch(0, y, .75, 5.65, 1.05, .25, 0, circle, n, [jade, patina], .026)
  for (let i = 0; i < 16; i++) {
    const a = i * circle / 16
    const ray = i % 4 === 0 ? 12.2 : i % 2 === 0 ? 10.7 : 8.8
    const wedge = (z: number): Point[] =>
      [polar(a - .13, 6.85, z), polar(a, ray, z), polar(a + .13, 6.85, z)]
    p.shell(wedge(-.4), wedge(.4), gold)
    p.face([polar(a, 6.9, .86), polar(a, ray, .4), polar(a + .13, 6.85, .4)], light, 1.25)
    p.face([polar(a - .13, 6.85, .4), polar(a, ray, .4), polar(a, 6.9, .86)], copper)
    if (i % 2 === 0) p.beam(polar(a, 3, 0), polar(a, 5.6, 0), .65, .65, gold)
  }
  const rim = (r: number, z: number) => Array.from({length: n}, (_, i) => polar(i * circle / n, r, z))
  p.shell(rim(4, -.6), rim(4, .7), copper)
  p.shell(rim(4, .7), rim(3.2, 1.6), gold)
  p.shell(rim(3.2, 1.6), rim(1.35, 2.4), light)
}

function stairs(p: PaintedFacets, y: number, z: number, height: number, run: number, detailed: boolean) {
  const n = detailed ? 54 : 12
  for (let i = 0; i < n; i++) {
    p.box(0, y + i * height / n - 5, z - (i + .5) * run / n, 9, 5 + height / n, run / n + .04,
      i % 3 === 0 ? gold : limestone)
  }
  for (const x of [-5.2, 5.2]) {
    p.beam([x, y - 1, z], [x, y + height - 1, z - run], 1.9, 4, ochre)
    p.beam([x, y + 1, z], [x, y + height + 1, z - run], 2, .65, light)
    p.box(x, y, z, 2.6, 2.6, 3, jade)
    p.box(x, y + 2.6, z, 2.9, .65, 3.4, gold)
  }
}

function pyramid(detailed: boolean) {
  const p = new PaintedFacets()
  terrace(p, -25, 35, 31, basalt)
  for (let i = 0; i < 7; i++) {
    const r = 34 - i * 3.7, y = 6 + i * 5
    terrace(p, y, r, 5, i % 3 === 0 ? ochre : limestone)
    if (!detailed) continue
    for (const side of [-1, 1]) {
      for (let k = 7; k < r * .61; k += 2.7) {
        p.box(k * side, y + .4, r - .65, 1.95, 3.55, 1.3, k === 7 ? gold : sand)
        p.box(k * side, y + 1, r, 1, 2.1, .15, k === 7 ? jade : ochre)
      }
      for (let k = -r * .52; k < r * .56; k += 3.5) {
        p.box((r - .65) * side, y + .5, k, 1.35, 3.6, 2.4, i % 2 ? ochre : patina)
      }
    }
  }
  p.box(0, -10, 35, 15, 16, 8, basalt)
  stairs(p, 6, 37.8, 35, 26, detailed)
  p.box(0, 41, -1, 13, 7, 10, shade)
  for (const side of [-1, 1]) {
    for (const x of [3.1, 6.5]) {
      p.box(x * side, 41, 5, 2.1, 7.5, 3, gold)
      p.box(x * side, 42, 6.5, 1.1, 5, .25, patina)
    }
    stela(p, side * 16, 6, 30.8, 17)
    stela(p, side * 26, 6, 18.5, 12)
  }
  p.box(0, 48, 0, 18, 1.1, 14, gold)
  p.box(0, 49.1, 0, 15, 1.5, 12, jade)
  p.box(0, 50.6, 0, 16, .7, 13, light)
  p.box(0, 51.3, 0, 7, 3.5, 5, copper)
  sunCrown(p, 60, detailed)
  return p.geometry()
}

function quay(detailed: boolean) {
  const p = new PaintedFacets()
  terrace(p, -25, 27, 29, basalt)
  terrace(p, 4, 24, 5, ochre)
  stairs(p, -5, 34, 14, 10, detailed)
  for (const side of [-1, 1]) {
    stela(p, side * 10, 9, 20, 12)
    stela(p, side * 19, 9, 12, 8)
  }
  // A broken skyline of three connected porticoes, stepped back from the quay.
  for (const [x, z, half, h] of [[-10,-8,9,18], [11,-5,7,9], [0,9,8,3]]) {
    p.box(x, 9, z, half * 2, h, 12, limestone)
    p.box(x, 9 + h, z, half * 2 + 1, 1.3, 13, gold)
    p.box(x, 10.3 + h, z - 1, half * 2 - 1, 6, 8.5, shade)
    for (let i = -2; i <= 2; i++) {
      const u = x + i * (half - 1) / 2
      p.box(u, 10.3 + h, z + 5, 1.65, 6, 2, sand)
      if (detailed) {
        p.box(u, 14.8 + h, z + 5, 2, .9, 2.4, jade)
        p.box(u, 10.3 + h, z + 5, 2, .7, 2.4, copper)
        p.box(u, 9, z + 6, 1.5, h, .8, i % 2 ? ochre : patina)
      }
    }
    p.box(x, 16.3 + h, z, half * 2 + 2, .9, 14, light)
    p.box(x, 17.2 + h, z, half * 2, 2, 12, patina)
    p.box(x, 19.2 + h, z, half * 2 - 2, .7, 10, gold)
    if (h > 10) stela(p, x, h + 19.9, z, 10)
  }
  return p.geometry()
}

/** Reuse the two levels of masonry across districts. Each visible district
 * costs one draw, with fine relief and individual steps only at close range. */
export function addGoldTemples(root: Group): void {
  const masonry = new MeshLambertMaterial({vertexColors: true})
  const shrine = [pyramid(true), pyramid(false)]
  const harbor = [quay(true), quay(false)]
  function place(parts: typeof shrine, x: number, z: number, yaw: number, size: number) {
    const district = new LOD()
    district.name = parts === shrine ? 'SolarTemple' : 'TempleQuay'
    district.position.set(x, 0, z)
    district.rotation.y = yaw
    district.scale.setScalar(size)
    parts.forEach((geometry, i) => {
      const mesh = new Mesh(geometry, masonry)
      mesh.receiveShadow = true
      district.addLevel(mesh, i === 0 ? 0 : 265 * size, .1)
    })
    district.addLevel(new Object3D(), 880, .08)
    root.add(district)
  }
  for (const site of shrines) place(shrine, ...site)
  for (const site of harbors) place(harbor, ...site)
}
