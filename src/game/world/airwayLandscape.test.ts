import { Mesh, Raycaster, Vector3 } from 'three'
import { describe, expect, it } from 'vitest'
import { AIRWAY_SITES } from './airwayAtlas'
import { createAirwayLandscape, getAirwaySurfaceHeight } from './airwayLandscape'
import { OPEN_WORLD_REGIONS } from './openWorldRegions'

describe('continuous exploration terrain', () => {
  it('uses the visible triangles and water level for low flight', () => {
    const world = createAirwayLandscape()
    world.updateMatrixWorld(true)
    const surfaces = world.children.filter(child => child.name.startsWith('EstuaryTile-') || child.name === 'Tidal inlets')
    const ray = new Raycaster(new Vector3(), new Vector3(0, -1, 0))
    for (const [x,z] of [[598,-606],[154,-279],[-340,-661],[51,109],[630,-570]]) {
      ray.ray.origin.set(x,240,z)
      const [hit] = ray.intersectObjects(surfaces, false)
      expect(hit).toBeDefined()
      expect(getAirwaySurfaceHeight(x,z)).toBeCloseTo(hit.point.y, 3)
    }
    expect(getAirwaySurfaceHeight(596,-607)).toBeCloseTo(-18)
    expect(getAirwaySurfaceHeight(9000,-600)).toBeNull()
    const materials = new Set(world.children.flatMap(child => child instanceof Mesh ? child.material : []))
    world.traverse(child => { if (child instanceof Mesh) child.geometry.dispose() })
    materials.forEach(material => material.dispose())
  })

  it('keeps every flight target and original landing approach above the landscape', () => {
    for (const {id,position} of AIRWAY_SITES) {
      expect(getAirwaySurfaceHeight(position.x,position.z),id).toBeLessThan(position.y - 2)
    }
    for (const {landingPad} of OPEN_WORLD_REGIONS) {
      const {x,y,z}=landingPad.position
      expect(getAirwaySurfaceHeight(x,z),landingPad.id).toBeLessThan(y)
    }
  })
})
