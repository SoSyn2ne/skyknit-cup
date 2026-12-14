import { getAirwaySurfaceHeight } from './airwayLandscape'
import { getFestivalQuarterGroundHeight } from './festivalQuarter'
import { getRuinsQuarterGroundHeight } from './ruinsQuarter'
import { getVolcanicQuarterGroundHeight } from './volcanicQuarter'

/** The camera and the dragon share the same floor, including raised quays and stair treads. */
export function getExplorationSurfaceHeight(x:number, z:number):number | null {
  const ground = Math.max(
    getAirwaySurfaceHeight(x,z) ?? -Infinity,
    getFestivalQuarterGroundHeight(x,z) ?? -Infinity,
    getRuinsQuarterGroundHeight(x,z) ?? -Infinity,
    getVolcanicQuarterGroundHeight(x,z) ?? -Infinity,
  )
  return Number.isFinite(ground) ? ground : null
}
