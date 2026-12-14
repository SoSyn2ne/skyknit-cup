import { Mesh, Scene } from 'three'
import { describe, expect, it, vi } from 'vitest'
import { findSweptSphereCollision } from '../collision/obstacleCollision'
import { AIRWAY_SITES } from './airwayAtlas'
import { DISTRICTS } from './regionalActivities'
import { createRegionalQuarters, QUARTER_OBSTACLES } from './regionalQuarters'
import { getExplorationSurfaceHeight } from './explorationSurface'

describe('settlement scenery', () => {
  it('leaves the launch corridors and the original landmark approaches open', () => {
    for (const district of DISTRICTS) {
      let start = {...district.pad.position, y:district.points[0].y}
      const pad = district.pad.position
      expect(getExplorationSurfaceHeight(pad.x,pad.z),district.id).toBeCloseTo(pad.y,1)
      for (const target of district.points) {
        expect(getExplorationSurfaceHeight(target.x,target.z),district.id).toBeLessThan(target.y-1.2)
        expect(findSweptSphereCollision(start,target,1.2,QUARTER_OBSTACLES),district.id).toBeNull()
        start = target
      }
    }
    for (const site of AIRWAY_SITES) {
      for (const obstacle of QUARTER_OBSTACLES) {
        const {x,y,z} = obstacle.center
        expect(Math.hypot(x-site.position.x,y-site.position.y,z-site.position.z)-obstacle.radius,site.id).toBeGreaterThan(1.2)
      }
    }
  })

  it('keeps the original low approach from the aqueduct to the crown race clear of the dye works', () => {
    // Recorded approach through the market on the village-to-race flight.
    for (const offset of [-5, 0, 5]) {
      const start = { x: 289, y: 27, z: -293 + offset }
      const end = { x: 141, y: 27, z: -192 + offset }
      expect(findSweptSphereCollision(start, end, 1.2, QUARTER_OBSTACLES)).toBeNull()
      for (let step = 0; step <= 80; step++) {
        const x = start.x + (end.x - start.x) * step / 80
        const z = start.z + (end.z - start.z) * step / 80
        expect(getExplorationSurfaceHeight(x, z) ?? -Infinity).toBeLessThan(start.y - 1.2)
      }
    }
  })

  it('releases district geometry when leaving the world and restores it on return', () => {
    const scene = new Scene()
    const quarters = createRegionalQuarters(scene)
    const origin = DISTRICTS[0].pad.position
    quarters.update(origin,0,true,'high',null)
    const roots = [...scene.children]
    const mesh = scene.getObjectByProperty('isMesh',true) as Mesh
    const dispose = vi.spyOn(mesh.geometry,'dispose')
    quarters.update(origin,1,false,'high',null)
    expect(dispose).toHaveBeenCalledOnce()
    expect(scene.children).toHaveLength(0)
    quarters.update(origin,2,true,'low',null)
    expect(scene.children.length).toBeGreaterThan(0)
    expect(scene.children.some(root => roots.includes(root))).toBe(false)
    quarters.dispose()
    expect(scene.children).toHaveLength(0)
  })
})
