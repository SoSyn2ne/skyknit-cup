import { describe, expect, it } from 'vitest'
import { openingGroundHeight, OPENING_WATER_Y, openingRiverX } from './openingValleyTerrain'
import { openingSurfaceContact, openingSurfaceHeight } from './openingValleySurface'
import { SKYKNOT_COURSE, START_ANCHOR } from './course'

describe('first race valley', () => {
  it('keeps a diving dragon above the free water surface and lets it climb clear', () => {
    const previous = {x:0, y:-3.7, z:-10}
    const next = {x:0, y:-4, z:-10.4}
    const contact = openingSurfaceContact(previous, next)
    expect(contact).toEqual({...next, y:OPENING_WATER_Y + 1.2})
    expect(openingSurfaceContact(next, {...next,y:1})).toBeNull()
  })
  it('leaves the original straight line and the whole river bend clear at launch altitude', () => {
    const gate = SKYKNOT_COURSE[0].center
    expect(gate.z - START_ANCHOR.position.z).toBe(-220)
    for (let z = 0; z >= gate.z; z -= 2) {
      expect(openingSurfaceHeight(0, z)).toBeLessThan(START_ANCHOR.position.y - 2)
      expect(openingSurfaceHeight(openingRiverX(z), z)).toBe(OPENING_WATER_Y)
    }
  })
  it('keeps the waterfall spur outside the arch at the height of the gate', () => {
    const { center, radius } = SKYKNOT_COURSE[0]
    for (let z = center.z + 10; z >= center.z - 4; z--) {
      for (let x = radius - 2; x <= radius + 2; x++) {
        expect(openingSurfaceHeight(x, z)).toBeLessThan(center.y)
      }
    }
  })
  it('returns the rendered bank or free water surface and releases later course segments', () => {
    expect(openingSurfaceHeight(-55,-105)).toBe(openingGroundHeight(-55,-105))
    expect(openingSurfaceHeight(38,-189)).toBe(OPENING_WATER_Y)
    expect(openingSurfaceHeight(39,-206)).toBeGreaterThan(48)
    expect(openingSurfaceHeight(25,-338)).toBeLessThan(-12)
    expect(openingSurfaceHeight(50,-460)).toBeNull()
    expect(openingSurfaceHeight(380,0)).toBeNull()
  })
})
