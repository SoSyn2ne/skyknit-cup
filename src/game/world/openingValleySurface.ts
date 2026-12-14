import { openingExitDrop, openingGroundHeight, OPENING_WATER_Y } from './openingValleyTerrain'
import { openingBluffHeight } from './openingWaterfall'
import { MathUtils } from 'three'
import type { Vec3Value } from '../flight/flightModel'
import { fantasyGround, type RaceRegion } from './raceRegion'

/** Morning haze gives way to the cloud course beyond the lip of the valley. */
export function openingSkyWeight(z: number): number {
  return MathUtils.smoothstep(z, -350, -245)
}

/** Race and camera sample the same water, banks and waterfall cliff. */
export function openingSurfaceHeight(x: number, z: number, region: RaceRegion = 'valley'): number | null {
  if (region !== 'valley') return fantasyGround(region, x, z)
  if (z > 75 || z < -365 || Math.abs(x) > 148) return null
  return Math.max(
    Math.max(OPENING_WATER_Y, openingGroundHeight(x, z)) + openingExitDrop(x, z),
    openingBluffHeight(x, z) ?? -Infinity,
  )
}

export function openingSurfaceContact(previous: Vec3Value, next: Vec3Value, region: RaceRegion = 'valley'): Vec3Value | null {
  const surface = openingSurfaceHeight(next.x, next.z, region)
  if (surface === null || next.y > surface + 1.2 + .001) return null
  const floor = surface + 1.2
  const travel = Math.hypot(next.x - previous.x, next.z - previous.z)
  // Skim a gentle bank; a steep rock face stops forward penetration while the player climbs.
  if (floor - previous.y > travel * .85 + .03) {
    return { ...previous, y: Math.max(next.y, previous.y) }
  }
  return { ...next, y: floor }
}
