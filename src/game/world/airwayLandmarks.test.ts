import { Mesh, Scene } from 'three'
import { describe, expect, it } from 'vitest'
import { AIRWAY_OBSTACLES, createAirwayLandmarks } from './airwayLandmarks'
import { AIRWAY_SITES, getAirwaySite } from './airwayAtlas'

describe('airway structures', () => {
  it('builds only nearby sites and keeps flight apertures clear of the structural colliders', () => {
    const scene = new Scene()
    const art = createAirwayLandmarks(scene)
    art.update({ x: 2500, y: 0, z: 2500 }, 0, true, 'low')
    expect(art.debugSnapshot().builtSiteCount).toBe(0)
    for (const site of AIRWAY_SITES) {
      art.update(site.position, 1, true, 'low')
      expect(art.debugSnapshot().visibleSiteIds).toContain(site.id)
      const root = scene.getObjectByName('Airway_' + site.id)!
      let tris = 0
      root.traverse(obj => {
        if (!(obj instanceof Mesh)) return
        tris += obj.geometry.getAttribute('position').count / 3
        expect(obj.geometry.boundingSphere.radius).toBeGreaterThan(0)
      })
      expect(tris).toBeGreaterThan(0)
      expect(tris).toBeLessThan(4000)
      for (const obstacle of AIRWAY_OBSTACLES) {
        const { x, y, z } = obstacle.center
        expect(Math.hypot(x - site.position.x, y - site.position.y, z - site.position.z) - obstacle.radius).toBeGreaterThan(1.5)
      }
    }
    art.update(AIRWAY_SITES[0].position, 2, false, 'high')
    expect(art.debugSnapshot().visibleSiteIds).toHaveLength(0)
    art.dispose()
    art.dispose()
    expect(scene.children).toHaveLength(0)
    expect(art.debugSnapshot().builtSiteCount).toBe(0)
  })
  it('rings a physical tube after a chime crossing and settles after the reaction', () => {
    const scene = new Scene()
    const art = createAirwayLandmarks(scene, () => true)
    const bell = getAirwaySite('reed-belfry')!
    art.update(bell.position, 1, true, 'high')
    const clapper = scene.getObjectByName('Airway_reed-belfry')!.getObjectByName('Tuned bronze tube')!
    const idle = clapper.rotation.z
    art.react(bell.id, 1)
    art.update(bell.position, 1.2, true, 'high')
    expect(Math.abs(clapper.rotation.z - idle)).toBeGreaterThan(.1)
    art.update(bell.position, 6, true, 'high')
    expect(clapper.rotation.z).toBeCloseTo(idle)
    art.dispose()
  })
})
