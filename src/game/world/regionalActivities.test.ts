import { describe, expect, it } from 'vitest'
import { getRegionalGuidance, stepRegionalActivity, REGIONAL_ACTIVITIES as activities, type RegionalRun } from './regionalActivities'
import type { Vec3Value } from '../flight/flightModel'

const fly = (run: RegionalRun | null, from: Vec3Value, to: Vec3Value, boosting = false) =>
  stepRegionalActivity(run, from, to, boosting)

describe('working districts', () => {
  it('raises the three market pennants in order and never double counts an aperture', () => {
    const [blue, gold, red] = activities.festival.points
    expect(fly(null, gold, red)).toBeNull()
    const first = fly(null, activities.festival.pad.position, blue)
    expect(first?.stage).toBe(1)
    expect(fly(first, blue, blue)).toBe(first)
    const second = fly(first, blue, gold)
    expect(fly(second, gold, red)).toMatchObject({id:'festival',stage:3})
  })

  it('requires a sustained straight northbound sightline through the two lenses', () => {
    const [entry, end] = activities.ruins.points
    expect(fly(null, {...entry,x:entry.x-20}, entry)).toBeNull()
    const start = fly(null, {...entry,z:entry.z+18},entry)
    expect(start?.stage).toBe(1)
    expect(fly(start, entry, {...entry,x:entry.x+12,z:entry.z-12})).toBeNull()
    expect(fly(start, entry, end)).toMatchObject({id:'ruins',stage:2})
  })

  it('fires the kiln with a boost and quenches it with the boost released', () => {
    const [intake, trough] = activities.volcanic.points
    const approach = {...intake,x:intake.x+20}
    expect(fly(null, approach, intake)).toBeNull()
    const hot = fly(null, approach, intake, true)
    expect(hot?.stage).toBe(1)
    expect(fly(hot, intake, trough, true)?.stage).not.toBe(2)
    expect(fly(hot, intake, trough)).toMatchObject({id:'volcanic',stage:2})
    expect(fly(hot,intake,{x:270,y:44,z:-600})).toBeNull()
  })
  it('leads an approaching pilot around to the front and allows another observation after completion', () => {
    const [entry,end] = activities.ruins.points
    const behind = {...entry,z:entry.z-12}
    expect(getRegionalGuidance(behind,activities.ruins.site,null)?.target?.z).toBeGreaterThan(entry.z)
    const finished = {id:'ruins',stage:2} as const
    expect(fly(finished,end,{...end,x:end.x+5})).toBe(finished)
    expect(fly(finished,{...entry,z:entry.z+2},entry)).toMatchObject({id:'ruins',stage:1})
  })
})
