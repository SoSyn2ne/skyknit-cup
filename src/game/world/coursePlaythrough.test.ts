import { describe, expect, it } from 'vitest'

import {
  FLIGHT_TUNING,
  createInitialFlightState,
  stepFlight,
} from '../flight/flightModel'
import { progressCheckpoint } from '../race/courseProgress'
import { fantasyGround, regionalCourse, type RaceRegion } from './raceRegion'
import { regionObstacles } from './regionLandmarks'
import { findSweptSphereCollision } from '../collision/obstacleCollision'

const DT = 1 / 60

function clamp(value: number): number {
  return Math.min(1, Math.max(-1, value))
}

function wrapRadians(value: number): number {
  const fullTurn = Math.PI * 2
  return ((value + Math.PI) % fullTurn + fullTurn) % fullTurn - Math.PI
}

describe('Skyknot course playthrough', () => {
  it.each<RaceRegion>(['valley','eldorado','fjord','forest','frost','ash'])('flies %s without boost or terrain contact', region => {
    const {startAnchor,checkpoints} = regionalCourse(region)
    let flight = createInitialFlightState({
      position: startAnchor.position,
      headingRadians: startAnchor.headingRadians,
    })
    let nextCheckpointIndex = 0
    let completedAtSeconds: number | null = null

    for (let step = 0; step < 150 / DT; step += 1) {
      const checkpoint = checkpoints[nextCheckpointIndex]

      if (checkpoint === undefined) {
        completedAtSeconds = step * DT
        break
      }

      const offset = {
        x: checkpoint.center.x - flight.position.x,
        y: checkpoint.center.y - flight.position.y,
        z: checkpoint.center.z - flight.position.z,
      }
      const horizontalDistance = Math.hypot(offset.x, offset.z)
      const desiredHeading = Math.atan2(offset.x, -offset.z)
      const headingError = wrapRadians(
        desiredHeading - flight.headingRadians,
      )
      const desiredPitch = Math.atan2(offset.y, horizontalDistance)
      const previousPosition = flight.position

      flight = stepFlight(
        flight,
        {
          yaw: clamp(headingError * 3),
          pitch: clamp(
            desiredPitch / FLIGHT_TUNING.maxMovementPitchRadians,
          ),
          boost: false,
        },
        DT,
      )

      if (region !== 'valley') {
        const {x,y,z} = flight.position
        if (y-fantasyGround(region,x,z) < 1.2) throw Error('Ground contact at '+step)
        const hit = findSweptSphereCollision(previousPosition,flight.position,1.2,regionObstacles[region])
        if (hit) throw Error('Collision with '+hit.obstacleId)
      }
      const progress = progressCheckpoint(
        previousPosition,
        flight.position,
        nextCheckpointIndex,
        checkpoints,
        1.5,
      )
      nextCheckpointIndex = progress.nextCheckpointIndex
    }

    expect(nextCheckpointIndex).toBe(checkpoints.length)
    expect(completedAtSeconds).not.toBeNull()
    expect(completedAtSeconds ?? 0).toBeGreaterThanOrEqual(region==='valley'?60:45)
    expect(completedAtSeconds ?? Number.POSITIVE_INFINITY).toBeLessThanOrEqual(
      105,
    )
  })
})
