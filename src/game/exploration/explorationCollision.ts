import {
  resolveEscapeAwareObstacleMovement,
  type SphereObstacle,
} from '../collision/obstacleCollision'
import type { Vec3Value } from '../flight/flightModel'
import type { ExplorationFlightState } from './explorationFlight'

export interface ExplorationObstacleResolution {
  readonly state: ExplorationFlightState
  readonly obstacleId: string | null
}

export function resolveGroundClearance(
  state: ExplorationFlightState,
  previous: Vec3Value,
  clearance: number,
  heightAt: (x: number, z: number) => number | null,
): ExplorationFlightState {
  const next = state.flight.position
  const ground = heightAt(next.x, next.z)
  if (state.movement !== 'airborne' || ground === null || next.y >= ground + clearance) return state
  const floor = ground + clearance
  const travel = Math.hypot(next.x - previous.x, next.z - previous.z)
  // Glide over a gentle grade. At a cliff the dragon can turn or climb in place.
  const blocked = floor - previous.y > travel * .85 + .03
  const position = blocked
    ? { x: previous.x, z: previous.z, y: Math.max(next.y, previous.y, (heightAt(previous.x, previous.z) ?? -Infinity) + clearance) }
    : { ...next, y: floor }
  return { ...state, flight: { ...state.flight, position, isBoosting: false } }
}

export function resolveExplorationObstacleCollision(
  state: ExplorationFlightState,
  previousPosition: Vec3Value,
  movingRadius: number,
  obstacles: readonly SphereObstacle[],
): ExplorationObstacleResolution {
  if (state.movement !== 'airborne') {
    return { state, obstacleId: null }
  }

  const resolved = resolveEscapeAwareObstacleMovement(
    previousPosition,
    state.flight.position,
    movingRadius,
    obstacles,
  )
  if (resolved.hit === null) {
    return { state, obstacleId: null }
  }

  return {
    state: {
      ...state,
      flight: {
        ...state.flight,
        position: { ...resolved.position },
        isBoosting: false,
      },
    },
    obstacleId: resolved.hit.obstacleId,
  }
}
