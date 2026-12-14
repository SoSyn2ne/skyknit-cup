import { BufferGeometry, Color, Float32BufferAttribute, Vector3 } from 'three'

export type Point = [number, number, number]

/** Painted facets are baked into one draw for a building or one of its moving parts. */
export class PaintedFacets {
  private positions: number[] = []
  private colors: number[] = []
  private color = new Color()

  face(points: readonly Point[], tint: number, gain = 1) {
    this.color.setHex(tint).multiplyScalar(gain)
    const { r, g, b } = this.color
    for (let i = 1; i < points.length - 1; i++) {
      this.positions.push(...points[0], ...points[i], ...points[i + 1])
      this.colors.push(r, g, b, r, g, b, r, g, b)
    }
  }

  shell(bottom: Point[], top: Point[], tint: number) {
    this.face([...bottom].reverse(), tint, .82)
    this.face(top, tint, 1.06)
    for (let i = 0; i < bottom.length; i++) {
      const j = (i + 1) % bottom.length
      this.face([bottom[i], bottom[j], top[j], top[i]], tint, .94 + .06 * Math.cos(i * 2))
    }
  }

  drum(x: number, y: number, z: number, lower: number, upper: number,
    height: number, sides: number, tint: number, phase = 0) {
    const ring = (radius: number, h: number): Point[] => Array.from({ length: sides }, (_, i) => {
      const angle = phase - i * 2 * Math.PI / sides
      return [x + radius * Math.cos(angle), h, z + radius * Math.sin(angle)]
    })
    this.shell(ring(lower, y), ring(upper, y + height), tint)
  }

  box(x: number, y: number, z: number, width: number, height: number, depth: number, tint: number) {
    const corners = (h: number): Point[] => [[x - width / 2, h, z - depth / 2], [x - width / 2, h, z + depth / 2],
    [x + width / 2, h, z + depth / 2], [x + width / 2, h, z - depth / 2]]
    this.shell(corners(y), corners(y + height), tint)
  }

  beam(start: Point, end: Point, width: number, depth: number, tint: number) {
    const a = new Vector3(...start), b = new Vector3(...end)
    const axis = b.clone().sub(a).normalize()
    const u = axis.clone().cross(Math.abs(axis.y) > .96 ? new Vector3(0, 0, 1) : new Vector3(0, 1, 0)).normalize()
    const v = axis.clone().cross(u)
    const ring = (center: Vector3): Point[] => [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([su, sv]) =>
      center.clone().addScaledVector(u, width * su * .5).addScaledVector(v, depth * sv * .5).toArray() as Point)
    this.shell(ring(a), ring(b), tint)
  }

  /** An arc in the local XY elevation, with individual wedge-shaped voussoirs. */
  arch(x: number, y: number, z: number, radius: number, width: number, depth: number,
    from: number, to: number, count: number, tints: readonly number[], joints = 0) {
    for (let i = 0; i < count; i++) {
      const a = from + (to - from) * i / count + joints, b = from + (to - from) * (i + 1) / count - joints
      const course = (faceZ: number): Point[] => [
        [x + radius * Math.cos(a), y + radius * Math.sin(a), faceZ],
        [x + (radius + width) * Math.cos(a), y + (radius + width) * Math.sin(a), faceZ],
        [x + (radius + width) * Math.cos(b), y + (radius + width) * Math.sin(b), faceZ],
        [x + radius * Math.cos(b), y + radius * Math.sin(b), faceZ],
      ]
      this.shell(course(z - depth / 2), course(z + depth / 2), tints[i % tints.length])
    }
  }

  geometry(): BufferGeometry {
    const geometry = new BufferGeometry()
    geometry.setAttribute('position', new Float32BufferAttribute(this.positions, 3))
    geometry.setAttribute('color', new Float32BufferAttribute(this.colors, 3))
    geometry.computeVertexNormals()
    geometry.computeBoundingSphere()
    return geometry
  }
}
