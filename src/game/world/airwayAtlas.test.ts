import { describe, expect, it } from 'vitest'
import { AIRWAY_SITES, getAirwaySite, sampleAirwayWind, stepAirwaySites } from './airwayAtlas'

describe('airway atlas', () => {
  it('locates thirteen different places in the four connected regions', () => {
    expect(new Set(AIRWAY_SITES.map(site => site.id)).size).toBe(13)
    expect(new Set(AIRWAY_SITES.map(site => site.regionId)).size).toBe(4)
    expect(getAirwaySite('windmill-village')?.position).toEqual({ x: 497, y: 25, z: -585 })
    expect(getAirwaySite('missing')).toBeNull()
    expect(getAirwaySite(null)).toBeNull()
  })
  it('records flying clean through an aperture between frames in either direction, once per pass', () => {
    const site = getAirwaySite('ribbon-viaduct')!
    const { x, y, z } = site.position
    const south = { x, y, z: z + 34 }, north = { x, y, z: z - 34 }
    expect(stepAirwaySites(south, north)).toContain(site)
    expect(stepAirwaySites(north, south)).toContain(site)
    expect(stepAirwaySites(south, site.position)).toContain(site)
    expect(stepAirwaySites(site.position, north)).not.toContain(site)
    expect(stepAirwaySites({ ...south, y: y + site.radius + 3 }, { ...north, y: y + site.radius + 3 })).not.toContain(site)
  })
  it('rings a bell once on entering, even for a full swept pass; standing inside never re-triggers it', () => {
    const site = getAirwaySite('reed-belfry')!
    const { x, y, z } = site.position
    expect(stepAirwaySites({ x: x - 40, y, z }, { x: x + 40, y, z })).toContain(site)
    expect(stepAirwaySites(site.position, { x: x + 1, y, z })).not.toContain(site)
    expect(stepAirwaySites(site.position, site.position)).toEqual([])
  })
  it('provides a smoothly fading thermal only at the new vent, leaving the native volcanic thermal to its own system', () => {
    const site = getAirwaySite('swallow-lift')!
    const p = site.position
    expect(sampleAirwayWind(p).y).toBeGreaterThan(4)
    expect(sampleAirwayWind({ ...p, x: p.x + site.radius * .8 }).y).toBeLessThan(sampleAirwayWind(p).y)
    expect(sampleAirwayWind({ ...p, x: p.x + site.radius }).y).toBe(0)
    expect(sampleAirwayWind(getAirwaySite('sunheart-caldera')!.position).y).toBe(0)
  })
})
