import type { SphereObstacle } from '../collision/obstacleCollision'
import type { ExplorationLandingPad } from '../exploration/explorationFlight'
import profile from './windmillVillageGround.json'

// The kit origin is the ground at Blender (46, 85, 11.985). +Y north becomes -Z in Three.
export const WINDMILL_VILLAGE_ORIGIN = { x: 500, y: 14, z: -582 } as const
export const WINDMILL_VILLAGE_PAD: ExplorationLandingPad = {
  id: 'windmill-village-wharf',
  position: { x: 471.4, y: 14.60, z: -568.9 },
  radius: 3,
}
export const WINDMILL_VILLAGE_HEADING = Math.atan2(497 - 471.4, 585 - 568.9)

// Building cores stop a low approach without blocking the alleys or the launch apron.
const buildings = [
  ['windmill', 484, 18.5, -577, 3.15],
  ['granary', 479.5, 16.6, -585, 2.5],
  ['packing-house', 489, 16.8, -570, 3.05],
  ['posthouse', 501.6, 17.5, -572, 2.85],
  ['well', 497, 17.2, -585, 2.15],
  ['cottage-west', 487.8, 16.35, -588.8, 2.5],
  ['bakery-west', 490.7, 16.6, -579.5, 2.45],
  ['weaver-south', 504.6, 17.5, -579.2, 2.65],
  ['cottage-east', 508.5, 16.5, -588.2, 2.7],
  ['bakery-north', 497.3, 16.7, -594.3, 2.85],
  ['cottage-north', 508.6, 15.8, -598, 2.35],
  ['weaver-east', 518, 17.3, -594.7, 2.6],
  ['cottage-upper', 520.8, 21.8, -574, 2.65],
  ['weaver-upper', 525.5, 24.4, -582.5, 2.8],
] as const

export const WINDMILL_VILLAGE_COLLIDERS: readonly SphereObstacle[] = buildings.map(
  ([name, x, y, z, radius]) => ({ id: `windmill-village-${name}`, center: { x, y, z }, radius }),
)

export function getWindmillVillageGroundHeight(x: number, z: number): number | null {
  const u = (x - profile.minX) / profile.spacing
  const v = (z - profile.minZ) / profile.spacing
  const col = Math.floor(u), row = Math.floor(v)
  if (col < 0 || row < 0 || col + 1 >= profile.width || row + 1 >= profile.rows) return null
  const i = row * profile.width + col
  const a = profile.heights[i], b = profile.heights[i + 1]
  const c = profile.heights[i + profile.width], d = profile.heights[i + profile.width + 1]
  if (a == null || b == null || c == null || d == null) return null
  const tx = u - col, tz = v - row
  return ((a + (b - a) * tx) * (1 - tz) + (c + (d - c) * tx) * tz) / 10
}
