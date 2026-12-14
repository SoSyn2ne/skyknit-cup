import * as THREE from 'three'
import type { DragonVisual } from './createDragon'

// Both tip vortices share one strip buffer. Samples stay in world space for
// 1/6 second at 60 Hz, so faster flight naturally draws a longer wake.
const SAMPLES = 11

export function createWingWake() {
  const geometry = new THREE.BufferGeometry()
  const positions = new THREE.BufferAttribute(new Float32Array(SAMPLES * 2 * 3 * 3), 3)
  const colors = new THREE.BufferAttribute(new Float32Array(SAMPLES * 2 * 3 * 4), 4)
  geometry.setAttribute('position', positions.setUsage(THREE.DynamicDrawUsage))
  geometry.setAttribute('color', colors.setUsage(THREE.DynamicDrawUsage))
  const indices: number[] = []
  for (let wing = 0; wing < 2; wing++) {
    for (let j = 1; j < SAMPLES; j++) {
      const i = (wing * SAMPLES + j) * 3
      indices.push(i - 3, i - 2, i, i, i - 2, i + 1, i - 2, i - 1, i + 1, i + 1, i - 1, i + 2)
    }
  }
  geometry.setIndex(indices)
  const material = new THREE.MeshBasicMaterial({
    side: THREE.DoubleSide, vertexColors: true, depthWrite: false, transparent: true,
  })
  material.forceSinglePass = true
  const mesh = new THREE.Mesh(geometry, material)
  mesh.name = 'WingtipVortices'
  mesh.frustumCulled = false
  mesh.visible = false
  const left = new THREE.Vector3(), right = new THREE.Vector3()
  const tangent = new THREE.Vector3(), width = new THREE.Vector3()
  const trails = [left, right].map(() => Array.from({length:SAMPLES}, () => new THREE.Vector3()))
  let intensity = 0
  function reset() {
    mesh.visible = false
    intensity = 0
  }
  function update(dragon: DragonVisual, eye: THREE.Vector3, load: number, dt: number) {
    if (!dt) return
    intensity = THREE.MathUtils.damp(intensity, load, load > intensity ? 19 : 9, dt)
    if (intensity < .02 || !dragon.readWingTips(left, right)) return reset()
    for (let side = 0; side < 2; side++) {
      const tip = side === 0 ? left : right
      const points = trails[side]
      if (!mesh.visible || points[0].distanceToSquared(tip) > 9) {
        for (const point of points) point.copy(tip)
      }
      for (let j = SAMPLES - 1; j > 0; j--) points[j].copy(points[j - 1])
      points[0].copy(tip)
      for (let j = 0; j < SAMPLES; j++) {
        const p = points[j]
        const t = j / (SAMPLES - 1)
        const i = (side * SAMPLES + j) * 3
        tangent.subVectors(points[Math.min(j + 1, SAMPLES - 1)], points[Math.max(0, j - 1)])
        width.subVectors(eye, p).cross(tangent).normalize().multiplyScalar(.012 + .052 * t)
        positions.setXYZ(i, p.x - width.x, p.y - width.y, p.z - width.z)
        positions.setXYZ(i + 1, p.x, p.y, p.z)
        positions.setXYZ(i + 2, p.x + width.x, p.y + width.y, p.z + width.z)
        colors.setXYZW(i, .84, .96, 1, 0)
        colors.setXYZW(i + 1, 1, .97, .81, .67 * intensity * (1 - t) ** 1.4)
        colors.setXYZW(i + 2, .84, .96, 1, 0)
      }
    }
    positions.needsUpdate = colors.needsUpdate = true
    mesh.visible = true
  }
  return {mesh, reset, update}
}
