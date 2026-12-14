import {
  BoxGeometry, Color, ConeGeometry, CylinderGeometry, ExtrudeGeometry,
  Group, InstancedMesh, Matrix4, Mesh, MeshBasicMaterial, MeshStandardMaterial,
  Object3D, Shape, type BufferGeometry,
} from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'

const granite = 0x596479, masonry = 0x9199a8, limestone = 0xb9c1c8
const shadow = 0x29364c, slate = 0x27456a, snow = 0xe1eef5
const brass = 0xd29a48, wine = 0xaa193a

export const castles: [number, number, number][] = [
  [119, -241, 1.12], [-442, -442, .74], [-67, -688, 1.28],
  [224, -808, .73], [388, -1009, .96],
]
const crossing = -150
export const curtain = -540
const wallCenter = -190
const buttresses = Array.from({length: 12}, (_, i) => wallCenter + (i-5.5)*84)

function sphere(id: string, x: number, y: number, z: number, radius: number): SphereObstacle {
  return {id, center: {x,y,z}, radius}
}

// Linked stone cores leave the central arch open. The long wall is wide
// enough for two overlapping courses of collision volumes.
export const frostObstacles: SphereObstacle[] = [
  ...castles.flatMap(([x,z,s],i) => [
    sphere('keep-'+i,x,17*s,z,34*s), sphere('spire-'+i,x,54*s,z,18*s),
    sphere('belfry-'+i,x+6*s,84*s,z-8*s,14*s),
  ]),
  ...[-112,-52,52,112].flatMap(x => Array.from({length:6},(_,i) =>
    sphere('tower-'+x+'-'+i,x,5+i*12,crossing,9))),
  ...Array.from({length:39},(_,i) => sphere('bridge-'+i,(i-19)*6,61,crossing,4.6)),
  ...buttresses.map(x => sphere('bastion-'+x,x,30,curtain,12)),
  ...[6,21].flatMap(y => Array.from({length:67},(_,i) =>
    sphere('rampart-'+y+'-'+i,wallCenter+(i-33)*14,y,curtain,10))),
]

/** Batch each ward separately so the far side can leave the frustum. */
export function addFrostCitadel(root: Group): void {
  const stone = new MeshStandardMaterial({ roughness: .88, flatShading: true })
  const candle = new MeshBasicMaterial({ color: 0xffc167 })
  const cube = new BoxGeometry()
  const lantern = new BoxGeometry()
  const shaft = new CylinderGeometry(1, 1, 1, 10)
  const footing = new CylinderGeometry(.78, 1, 1, 10)
  const spire = new ConeGeometry(1, 1, 10)
  const peak = new ConeGeometry(1, 1, 4).rotateY(Math.PI / 4)
  const transform = new Object3D()
  const batches = new Map<BufferGeometry, { matrix: Matrix4; color: number }[]>()

  function place(geometry: BufferGeometry, color: number, x: number, y: number, z: number,
    w: number, h: number, depth: number, yaw = 0, tilt = 0) {
    transform.position.set(x, y, z)
    transform.scale.set(w, h, depth)
    transform.rotation.set(0, yaw, tilt, 'YXZ')
    transform.updateMatrix()
    let batch = batches.get(geometry)
    if (!batch) batches.set(geometry, batch = [])
    batch.push({ matrix: transform.matrix.clone(), color })
  }

  function flush(name: string) {
    const district = new Group()
    district.name = name
    const tint = new Color()
    for (const [geometry, parts] of batches) {
      const mesh = new InstancedMesh(geometry, geometry === lantern ? candle : stone, parts.length)
      parts.forEach(({ matrix, color }, i) => {
        mesh.setMatrixAt(i, matrix)
        if (geometry !== lantern) mesh.setColorAt(i, tint.setHex(color))
      })
      mesh.receiveShadow = geometry !== lantern
      geometry.addEventListener('dispose', () => mesh.dispose())
      district.add(mesh)
    }
    root.add(district)
    batches.clear()
  }

  function pennant(x: number, y: number, z: number, size: number) {
    place(cube, brass, x, y + size * .39, z, .23, size, .23)
    place(cube, wine, x + size * .47, y + size * .61, z, size, size * .47, .2, .08, .12)
    place(cube, brass, x + size * .29, y + size * .59, z + .12, .16 * size, .16 * size, .12, 0, .785)
  }

  function tower(x: number, z: number, radius: number, eave: number, roof: number, base = -10) {
    const height = eave - base
    const band = (color: number, y: number, r: number, h: number) =>
      place(shaft, color, x, y, z, r, h, r)
    band(masonry, base + height / 2, radius, height)
    place(footing, granite, x, base + height * .21, z, radius * 1.32, height * .42, radius * 1.32)
    band(granite, eave - radius * 1.4, radius * 1.06, .95)
    band(eave > 54 ? shadow : granite, eave - .85, radius * 1.12, 1.5)
    band(snow, eave, radius * 1.16, .46)
    for (let i = 0; i < 10; i++) {
      const yaw = (i + .5) * Math.PI / 5
      const dx = Math.sin(yaw), dz = Math.cos(yaw)
      const w = radius * .23, h = radius * .89
      const y = eave - 1.7 - h * .54
      const lit = (Math.round(x + z) + i) % 4 !== 0
      place(cube, shadow, x + dx * radius * .95, y, z + dz * radius * .95, w * 1.4, h, .28, yaw)
      if (lit) place(lantern, 0, x + dx * radius * .965, y, z + dz * radius * .965, w * .75, h * .84, .3, yaw)
      if (i % 2 === 0 && height > 24) {
        const angle = yaw - Math.PI / 10
        place(cube, limestone, x + radius * Math.sin(angle), base + height * .44, z + radius * Math.cos(angle),
          radius * .23, height * .88, radius * .26, angle)
      }
    }
    // Bell-shaped skirt and a snow line on the windward face of the spire.
    place(spire, shadow, x, eave + roof * .26, z, radius * 1.28, roof * .52, radius * 1.28)
    place(spire, slate, x, eave + roof * .5, z, radius * .97, roof, radius * .97)
    place(spire, snow, x - radius * .065, eave + roof * .67, z, radius * .66, roof * .69, radius * .66)
    band(brass, eave + roof * .82, radius * .22, .74)
    if (roof >= 20) pennant(x, eave + roof, z, 7)
  }

  function castle(x: number, z: number, s: number) {
    const floor = 24 * s
    for (const [offset, depth, r, h] of [[0, 0, 51, 23], [-14, 23, 30, 16], [27, 17, 27, 12]]) {
      const top = h * s
      place(footing, granite, x + offset * s, (top - 10) / 2, z + depth * s, r * s, top + 10, r * s)
      place(shaft, snow, x + offset * s, top, z + depth * s, r * s * .8, s, r * s * .8)
    }
    // The great hall runs across the inner ward, with a steep hipped roof.
    place(cube, limestone, x, floor + 11 * s, z, 57 * s, 31 * s, 29 * s)
    place(peak, slate, x, 59 * s, z, 43 * s, 18 * s, 24 * s)
    place(peak, snow, x, 62 * s, z, 32 * s, 14 * s, 18 * s)
    for (let i = -4; i <= 4; i++) {
      const ax = x + i * 5.8 * s
      place(cube, shadow, ax, 41 * s, z + 14.5 * s, 3.1 * s, 11 * s, .5)
      place(lantern, 0, ax, 41 * s, z + 14.8 * s, 1.65 * s, 9 * s, .3)
      place(cube, masonry, ax + 2.9 * s, 30 * s, z + 17 * s, 1.8 * s, 36 * s, 6 * s)
    }
    for (const [dx, dz, radius, eave, roof] of [
      [6,-8,13,98,38], [-13,-10,8,80,27], [19,-16,6,90,24],
      [-31,0,7,64,30], [31,4,8,56,24], [2,18,6,72,22],
      [-27,25,6,44,18], [26,26,5,39,20], [13,34,4,31,13],
      [-42,4,5,35,15], [44,-6,6,33,19],
    ]) tower(x + dx * s, z + dz * s, radius * s, eave * s, roof * s)
    for (const side of [-1, 1]) {
      for (let i = 0; i < 3; i++) {
        tower(x + (6 + side * 11) * s, z + (i * 7 - 15) * s, 2.8 * s, (96 - i * 8) * s, 15 * s, 60 * s)
      }
    }
  }

  // The lower edge stays above y=47 across the 68 m flight corridor.
  // A pointed arch spans it with smaller galleries at each end.
  function span(cx: number, z: number, radius: number, spring: number, rise: number, top: number) {
    const shape = new Shape()
    shape.moveTo(-radius, top)
    shape.lineTo(-radius, spring)
    shape.quadraticCurveTo(-radius * .92, spring + rise * .66, 0, spring + rise)
    shape.quadraticCurveTo(radius * .92, spring + rise * .66, radius, spring)
    shape.lineTo(radius, top)
    shape.closePath()
    const arch = new Mesh(new ExtrudeGeometry(shape, { depth: 8, bevelEnabled: false, curveSegments: 14 }),
      new MeshStandardMaterial({ color: masonry, roughness: .92 }))
    arch.position.set(cx, 0, z - 4)
    root.add(arch)
    for (const side of [-1, 1]) {
      for (let i = 0; i < 14; i++) {
        const t = (i + .5) / 14
        const dx = radius * (.16 + 1.68 * t), dy = rise * (1.32 - .64 * t)
        const x = cx + side * radius * (1 - t * (.16 + .84 * t))
        const y = spring + rise * t * (1.32 - .32 * t)
        place(cube, i % 2 ? limestone : granite, x, y, z,
          Math.hypot(dx, dy) / 14 + .05, 2.2, 9.6, 0, -side * Math.atan2(dy, dx))
      }
    }
  }

  span(0, crossing, 46, 38, 20, 63)
  for (const side of [-1, 1]) {
    span(82 * side, crossing, 23, 23, 23, 63)
    const x = side * 52
    place(cube, granite, x, 26.5, crossing, 14, 73, 16)
    place(cube, granite, side * 116, 26.5, crossing, 22, 73, 12)
    tower(x, crossing, 9.8, 69, side < 0 ? 18 : 23)
    tower(side * 112, crossing, 9, 64, 19)
    place(cube, wine, x, 39, crossing + 10.6, 7, 26, .45)
    place(cube, brass, x, 42, crossing + 10.9, 4.5, 4.5, .35, 0, .785)
    place(cube, wine, x, 42, crossing + 11.1, 2.65, 2.65, .35, 0, .785)
    place(cube, brass, x, 34, crossing + 11.1, .65, 10, .4)
    place(cube, brass, x, 52, crossing + 10.6, 9, .8, .8)
    // Open gallery between the outer watchtowers.
    for (let i = 0; i < 7; i++) {
      place(cube, shadow, side * (64 + i * 6), 54, crossing, 3.5, 8, 8.3)
    }
  }
  place(cube, granite, 0, 63, crossing, 250, 2, 11)
  place(cube, snow, 0, 64.3, crossing, 250, .85, 11.5)
  for (let i = -24; i <= 24; i++) {
    place(cube, masonry, i * 5, 65.3, crossing, 2.6, 1.6, 9)
    place(cube, snow, i * 5, 66.2, crossing, 2.8, .45, 9.2)
  }
  castle(...castles[0])
  flush('Citadel · Crown bridge')

  // A second line of defence crosses the plain from east to west.
  // The centre saddle sits 35 metres below the racing line.
  for (let i=0; i<buttresses.length; i++) {
    const x = buttresses[i]
    const eave = i===5 || i===6 ? 43 : 32 + 5*Math.sin(i*9)
    tower(x, curtain, 12, eave, 17)
    if (i === buttresses.length-1) break
    place(cube, granite, x+42, 8, curtain, 84, 36, 19)
    place(cube, masonry, x+42, 21, curtain, 84, 13, 19.5)
    place(cube, shadow, x+42, 26.8, curtain, 84, .7, 20)
    place(cube, snow, x+42, 28, curtain, 84, 1, 21)
    for (let k=0; k<13; k++) {
      const cx = x+12+k*5
      place(cube, limestone, cx, 29.8, curtain, 2.7, 3.5, 18)
      place(cube, snow, cx, 31.7, curtain, 3.1, .65, 18.5)
      if (k%3) {
        place(cube, shadow, cx, 22, curtain+9.8, 1.3, 4, .15)
        continue
      }
      place(footing, granite, cx, 5, curtain+9, 3.8, 30, 3.8)
      place(cube, wine, cx, 21, curtain+11.5, 4, 13, .45)
      place(cube, brass, cx, 23, curtain+11.8, 2, 2, .35, 0, .785)
    }
    if (i===4) flush('Citadel · Western curtain')
  }
  flush('Citadel · Eastern curtain')

  castle(...castles[1])
  flush('Citadel · West keep')
  castle(...castles[2])
  flush('Citadel · Upper watch')

  castle(...castles[3])
  castle(...castles[4])
  flush('Citadel · East ward')
}
