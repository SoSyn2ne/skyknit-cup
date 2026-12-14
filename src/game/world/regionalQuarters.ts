import { Mesh, type Scene, type Material, type BufferGeometry } from 'three'
import type { Vec3Value } from '../flight/flightModel'
import { AIRWAY_SITES } from './airwayAtlas'
import { DISTRICTS, type QuarterArt, type RegionalActivityId, type RegionalRun } from './regionalActivities'
import { createFestivalQuarter, FESTIVAL_QUARTER_OBSTACLES } from './festivalQuarter'
import { createRuinsQuarter, RUINS_QUARTER_OBSTACLES } from './ruinsQuarter'
import { createVolcanicQuarter, VOLCANIC_QUARTER_OBSTACLES } from './volcanicQuarter'
import type { RenderQualityTier } from '../quality/qualityPolicy'
import { createVillageHomeLibrary } from './villageHomes'

export const QUARTER_OBSTACLES = [...FESTIVAL_QUARTER_OBSTACLES, ...RUINS_QUARTER_OBSTACLES, ...VOLCANIC_QUARTER_OBSTACLES]
const builders = {festival:createFestivalQuarter, ruins:createRuinsQuarter, volcanic:createVolcanicQuarter}
const quarters = DISTRICTS.map(activity => {
  const region = AIRWAY_SITES.find(site => site.id === activity.site)!.regionId
  return {activity, locations:AIRWAY_SITES.filter(site => site.regionId === region)}
})

function release(art: QuarterArt) {
  const materials = new Set<Material>()
  const geometries = new Set<BufferGeometry>()
  art.root.removeFromParent()
  art.root.traverse(node => {
    if (!(node instanceof Mesh)) return
    geometries.add(node.geometry)
    for (const material of Array.isArray(node.material) ? node.material : [node.material]) materials.add(material)
  })
  for (const geometry of geometries) geometry.dispose()
  for (const material of materials) material.dispose()
}

export function createRegionalQuarters(scene: Scene) {
  const loaded = new Map<RegionalActivityId,QuarterArt>()
  const homes = createVillageHomeLibrary()
  return {
    update(position:Vec3Value, seconds:number, exploring:boolean, quality:RenderQualityTier, run:RegionalRun | null) {
      if (!exploring && loaded.size === 0) return
      for (const {activity,locations} of quarters) {
        let art = loaded.get(activity.id)
        let distance = Infinity
        for (const {position:site} of locations) distance = Math.min(distance,Math.hypot(site.x-position.x,site.z-position.z))
        if (!exploring || distance > 520) {
          if (art) {
            homes.detach(art.root)
            release(art)
            loaded.delete(activity.id)
          }
          continue
        }
        const visible = distance < (quality === 'low' ? 275 : 360)
        if (visible && !art) {
          art = builders[activity.id]()
          loaded.set(activity.id,art)
          scene.add(art.root)
          homes.attach(art.root)
        }
        if (!art) continue
        art.root.visible = visible
        if (!visible) continue
        const stage = run?.id === activity.id ? run.stage : 0
        art.update(seconds,stage,stage === activity.points.length)
      }
    },
    dispose() {
      homes.dispose()
      for (const art of loaded.values()) release(art)
      loaded.clear()
    },
  }
}
