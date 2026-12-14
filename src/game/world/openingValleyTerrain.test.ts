import { WORLD_ISLANDS } from './worldLayout'
import { Mesh, Vector3 } from 'three'
import { describe, expect, it } from 'vitest'
import { SKYKNOT_COURSE } from './course'
import { createOpeningValleyPlanting } from './openingValleyPlanting'
import {
  openingGroundHeight, openingRenderedGroundHeight, openingRiverX, OPENING_WATER_Y,
} from './openingValleyTerrain'

describe('race landscape', () => {
  it('opens the first reach into a broad pool, then leaves the high lake route clear', () => {
    for (const z of [0, -30, -56, -95, -120]) {
      for (const side of [-1, 1]) {
        expect(openingGroundHeight(openingRiverX(z) + side * 19, z)).toBeLessThan(OPENING_WATER_Y)
      }
    }
    for (const [i, gate] of SKYKNOT_COURSE.entries()) {
      if (i < 2) continue
      const prev = SKYKNOT_COURSE[i - 1].center
      for (let t = 0; t <= 1; t += .05) {
        const x = prev.x + (gate.center.x - prev.x) * t
        const z = prev.z + (gate.center.z - prev.z) * t
        const altitude = prev.y + (gate.center.y - prev.y) * t
        const crossesRock = WORLD_ISLANDS.some(({center, radius}) =>
          Math.hypot(x - center.x, z - center.z) < radius * 1.7)
        // A few of the original obstacles sit directly below the racing line.
        const ground = openingRenderedGroundHeight(x, z)
        expect(ground, 'clearance at ' + x + ', ' + z).toBeLessThan(crossesRock ? altitude - 5 : -18)
      }
    }
    expect(openingRenderedGroundHeight(520, -1200)).toBeGreaterThan(65)
  })

  it('grounds the lake obstacles in the terrain without hiding their collision bounds', () => {
    for (const { center, collisionRadius } of WORLD_ISLANDS) {
      if (!collisionRadius || center.z > -300) continue
      const summit = openingRenderedGroundHeight(center.x, center.z)
      expect(summit).toBeGreaterThanOrEqual(center.y + collisionRadius - 4)
      expect(summit).toBeLessThan(center.y + collisionRadius + 4)
    }
  })

  it('uses simpler woodland in the distance and restores nearby detail on return', () => {
    const forest = createOpeningValleyPlanting()
    const triangles = (z: number, tier: 'high' | 'low') => {
      forest.update(new Vector3(0, 10, z), tier)
      let count = 0
      forest.root.traverseVisible(node => {
        if (!(node instanceof Mesh)) return
        // Measure the same woodland at both positions. The second camera
        // is now beside another dense forest on the north shore.
        if (!node.geometry.boundingSphere) node.geometry.computeBoundingSphere()
        if (node.geometry.boundingSphere.center.z < -250) return
        count += (node.geometry.index?.count ?? node.geometry.getAttribute('position').count) / 3
      })
      return count
    }
    const close = triangles(0, 'high')
    const distant = triangles(-650, 'high')
    expect(distant).toBeGreaterThan(0)
    expect(distant).toBeLessThan(close * .5)
    expect(triangles(0, 'low')).toBeLessThan(close)
    expect(triangles(0, 'high')).toBe(close)
  })
})
