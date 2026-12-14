import { expect, it } from 'vitest'
import { getCourseDistance, getRespawnAnchor, SKYKNOT_COURSE_DEFINITION } from './course'
import { fantasyGround, raceRegion, regions, regionalCourse } from './raceRegion'
import { findSweptSphereCollision } from '../collision/obstacleCollision'
import { regionObstacles } from './regionLandmarks'

it('accepts only selectable locations and defaults to the original course', () => {
  expect(raceRegion(null)).toBe('valley')
  expect(raceRegion('volcano')).toBe('valley')
  for (const id of Object.keys(regions)) expect(raceRegion(id)).toBe(id)
})

it('assigns unique routes with clear gates, approach lines and respawn points', () => {
  expect(regionalCourse('valley')).toBe(SKYKNOT_COURSE_DEFINITION)
  const layouts = new Set<string>()
  for (const region of ['eldorado', 'fjord', 'frost','forest','ash'] as const) {
    const course = regionalCourse(region)
    let from = course.startAnchor.position
    expect(course.checkpoints).toHaveLength(6)
    expect(getCourseDistance(course.checkpoints,from)).toBeGreaterThan(1100)
    layouts.add(JSON.stringify(course.checkpoints.map(gate=>gate.center)))
    for (const [index,{ center }] of course.checkpoints.entries()) {
      const anchor = getRespawnAnchor(course,index).position
      expect(anchor.y-fantasyGround(region,anchor.x,anchor.z)).toBeGreaterThan(5)
      expect(findSweptSphereCollision(from,center,5,regionObstacles[region])).toBeNull()
      for (let step = 0; step <= 20; step++) {
        const x = from.x + (center.x - from.x) * step / 20
        const z = from.z + (center.z - from.z) * step / 20
        const y = from.y + (center.y - from.y)*step/20
        expect(y - fantasyGround(region,x,z),region+' leg '+index).toBeGreaterThan(5)
      }
      from = center
    }
  }
  expect(layouts.size).toBe(5)
})

it('leaves the central arch open but stops flight into its parapet', () => {
  const cross = (y: number) => findSweptSphereCollision(
    {x:0,y,z:-129}, {x:0,y,z:-165}, 1.2, regionObstacles.frost,
  )
  expect(cross(22)).toBeNull()
  expect(cross(61)).not.toBeNull()
})
