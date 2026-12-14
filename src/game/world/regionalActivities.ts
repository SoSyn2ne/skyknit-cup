import type { Group } from 'three'
import type { Vec3Value } from '../flight/flightModel'
import type { ExplorationLandingPad } from '../exploration/explorationFlight'
import type { AirwaySiteId } from './airwayAtlas'

export type RegionalActivityId = 'festival' | 'ruins' | 'volcanic'
export interface QuarterArt {
  root: Group
  update(seconds: number, stage: number, celebrating: boolean): void
}
interface RegionalActivity {
  id: RegionalActivityId
  site: AirwaySiteId
  name: string
  pad: ExplorationLandingPad
  points: readonly Vec3Value[]
  instructions: readonly string[]
  result: string
}
export const REGIONAL_ACTIVITIES = {
  festival: {
    id: 'festival', site: 'bluecloth-beacon', name: '깃발 세 개 통과',
    pad: { id: 'dyers-quay', position: {x:134, y:35, z:-232}, radius: 5 },
    points: [{x:165,y:45,z:-247}, {x:195,y:45,z:-260}, {x:212,y:45,z:-294}],
    instructions: ['남빛 천막 사이로 들어가세요', '황금빛 깃발 사이를 지나세요', '왼쪽으로 돌아 붉은 깃발 사이를 지나세요'],
    result: '세 빛깔 깃발이 모두 올랐어요',
  },
  ruins: {
    id: 'ruins', site: 'chartmakers-quay', name: '천문대 관측',
    pad: { id: 'astronomers-pier', position: {x:476,y:34,z:-55}, radius: 5 },
    points: [{x:476,y:44,z:-84}, {x:476,y:44,z:-123}],
    instructions: ['남쪽에서 두 조준환을 겹쳐 보세요', '같은 높이와 북쪽 방위를 유지하세요'],
    result: '천문대에 자오선이 새겨졌어요',
  },
  volcanic: {
    id: 'volcanic', site: 'kiln-headland', name: '도자기 굽기',
    pad: { id: 'potters-deck', position: {x:151,y:34,z:-750}, radius: 5 },
    points: [{x:119,y:44,z:-756}, {x:64,y:44,z:-767}],
    instructions: ['부스트를 써서 풀무 입구를 지나세요', '부스트를 끄고 푸른 수조 사이로 활공하세요'],
    result: '도자기가 완성됐습니다',
  },
} as const satisfies Record<RegionalActivityId, RegionalActivity>

export const DISTRICTS: readonly RegionalActivity[] = Object.values(REGIONAL_ACTIVITIES)
export interface RegionalRun { readonly id: RegionalActivityId; readonly stage: number }
export function isRegionalActivityId(value: unknown): value is RegionalActivityId {
  return value === 'festival' || value === 'ruins' || value === 'volcanic'
}
export function getDistrictForSite(site: string | null) {
  return DISTRICTS.find(activity => activity.site === site)
}
export function departureHeading(activity: RegionalActivity): number {
  const first = activity.points[0], origin = activity.pad.position
  return Math.atan2(first.x-origin.x, origin.z-first.z)
}

// An aperture must be crossed in the direction in which it faces. A close fly-by is insufficient.
function crossed(activity: RegionalActivity, stage: number, from: Vec3Value, to: Vec3Value): boolean {
  const goal = activity.points[stage]
  const origin = activity.points[stage-1] ?? activity.pad.position
  const dx = goal.x-origin.x, dz = goal.z-origin.z
  const start = (from.x-goal.x)*dx + (from.z-goal.z)*dz
  const end = (to.x-goal.x)*dx + (to.z-goal.z)*dz
  if (start >= 0 || end < 0) return false
  const t = start/(start-end)
  const x = from.x+(to.x-from.x)*t-goal.x
  const y = from.y+(to.y-from.y)*t-goal.y
  const z = from.z+(to.z-from.z)*t-goal.z
  return x*x+y*y+z*z <= 8*8
}

function aligned(from: Vec3Value, to: Vec3Value): boolean {
  const north = from.z-to.z
  return north > 0 && Math.abs(to.x-from.x) <= north*.45 && Math.abs(to.y-from.y) <= north*.36
}

export function stepRegionalActivity(run: RegionalRun | null, from: Vec3Value, to: Vec3Value, boosting: boolean): RegionalRun | null {
  if (from.x===to.x && from.y===to.y && from.z===to.z) return run
  for (const activity of DISTRICTS) {
    const entry = activity.points[0]
    if (Math.abs(to.x-entry.x)>125 || Math.abs(to.z-entry.z)>125 || Math.abs(to.y-entry.y)>52) continue
    const stage = run?.id === activity.id ? run.stage : 0
    if (stage === activity.points.length) {
      const entering = crossed(activity,0,from,to) && (activity.id !== 'volcanic' || boosting) &&
        (activity.id !== 'ruins' || aligned(from,to))
      return entering ? {id:activity.id,stage:1} : run
    }
    if (activity.id === 'ruins' && !aligned(from,to)) return null
    if (!crossed(activity,stage,from,to)) return run?.id === activity.id ? run : null
    if (activity.id === 'volcanic' && boosting !== (stage === 0)) return stage === 0 ? null : run
    return { id:activity.id, stage:stage+1 }
  }
  return null
}

export function getRegionalGuidance(position: Vec3Value, destination: AirwaySiteId | null, run: RegionalRun | null) {
  const activity = getDistrictForSite(destination) ?? (!destination && DISTRICTS.find(({points}) =>
    Math.hypot(position.x-points[0].x,position.z-points[0].z)<85 && Math.abs(position.y-points[0].y)<32))
  if (!activity) return null
  const stage = run?.id === activity.id ? run.stage : 0
  const finished = stage === activity.points.length
  let target: Vec3Value | null = finished ? null : activity.points[stage]
  let hint = finished ? activity.result : activity.instructions[stage]
  if (target) {
    // On a missed or reverse approach, point to open air ahead of the threshold
    // so that following the arrow brings the pilot around to the correct side.
    const previous = activity.points[stage-1] ?? activity.pad.position
    const dx = target.x-previous.x, dz = target.z-previous.z
    const span = Math.hypot(dx,dz)
    const past = ((position.x-target.x)*dx+(position.z-target.z)*dz)/span
    if (past>3) {
      target = {x:target.x-dx/span*24, y:target.y, z:target.z-dz/span*24}
      hint = activity.id === 'ruins' ? '첫 조준환 남쪽으로 돌아 북쪽을 보세요' : '화살표 쪽으로 돌아 입구를 다시 마주 보세요'
    }
  }
  return {
    name:activity.name,
    hint, target,
    stage, total:activity.points.length,
  }
}
