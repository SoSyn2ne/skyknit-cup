import type { Vec3Value } from '../flight/flightModel'
import { findSweptSphereCollision } from '../collision/obstacleCollision'
import { FESTIVAL_HUB_CHALLENGE_BEACON, FESTIVAL_HUB_PRIMARY_LANDING_PAD } from './festivalHubActivities'
import { VOLCANIC_ARCHIPELAGO_CHALLENGE_BEACON, VOLCANIC_ARCHIPELAGO_THERMAL_ZONES } from './volcanicArchipelagoActivities'
import type { OpenWorldRegionId } from './openWorldRegions'

export type AirwaySiteKind = 'harbor' | 'arch' | 'chimes' | 'updraft' | 'signal' | 'observatory'
type SiteDefinition = {
  id: string
  name: string
  regionId: OpenWorldRegionId
  position: Vec3Value
  kind: AirwaySiteKind
  radius: number
  /** Rotation about Y of the local frontage; a gate opens in local XY. */
  yaw: number
  hint: string
  reaction: string
}

export const AIRWAY_SITES = [
  {
    id: 'windmill-village', name: '풍차 마을', regionId: 'wind-canyon',
    position: { x: 497, y: 25, z: -585 }, kind: 'harbor', radius: 16, yaw: -.77,
    hint: '우물 광장 지붕 위를 지나세요', reaction: '우체국에 깃발이 올랐습니다'
  },
  {
    id: 'ribbon-viaduct', name: '돌다리', regionId: 'wind-canyon',
    position: { x: 596, y: 29, z: -607 }, kind: 'arch', radius: 10, yaw: -1.35,
    hint: '큰 돌 아치 아래를 가로지르세요', reaction: '다리에 불이 켜졌습니다'
  },
  {
    id: 'basalt-organ', name: '돌기둥 종탑', regionId: 'wind-canyon',
    position: { x: 317, y: 41, z: -466 }, kind: 'chimes', radius: 13, yaw: -.48,
    hint: '높이가 다른 세 종 사이를 스치세요', reaction: '종이 울립니다'
  },
  {
    id: 'swallow-lift', name: '온천', regionId: 'wind-canyon',
    position: { x: 468, y: 37, z: -381 }, kind: 'updraft', radius: 18, yaw: .3,
    hint: '온천 위에서 상승기류를 타세요', reaction: '상승기류에 진입했습니다'
  },
  {
    id: 'dawnwing-airfield', name: '해안 비행장', regionId: 'festival-hub',
    position: { ...FESTIVAL_HUB_PRIMARY_LANDING_PAD.position, y: 11 }, kind: 'harbor', radius: 17, yaw: .25,
    hint: '착륙장 위 흰 깃발을 스쳐 가세요', reaction: '비행장에 깃발이 올랐습니다'
  },
  {
    id: 'crown-race-arch', name: '축제섬 출발점', regionId: 'festival-hub',
    position: FESTIVAL_HUB_CHALLENGE_BEACON.position, kind: 'arch', radius: 7, yaw: 0,
    hint: '아치 아래에서 레이스를 시작하세요', reaction: '레이스 출발점에 도착했습니다'
  },
  {
    id: 'bluecloth-beacon', name: '돛대 신호소', regionId: 'festival-hub',
    position: { x: 192, y: 45, z: -274 }, kind: 'signal', radius: 15, yaw: -.8,
    hint: '두 돛대 사이를 지나세요', reaction: '돛이 펼쳐졌습니다'
  },
  {
    id: 'reed-belfry', name: '갈대숲 종루', regionId: 'cloud-ruins',
    position: { x: 257, y: 32, z: 83 }, kind: 'chimes', radius: 12, yaw: 1.05,
    hint: '처마 아래를 지나세요', reaction: '종이 울립니다'
  },
  {
    id: 'meridian-dish', name: '언덕 천문대', regionId: 'cloud-ruins',
    position: { x: 437, y: 44, z: 163 }, kind: 'observatory', radius: 13, yaw: -.24,
    hint: '황동 천구의 두 고리 사이를 통과하세요', reaction: '관측 준비가 끝났습니다'
  },
  {
    id: 'chartmakers-quay', name: '부두', regionId: 'cloud-ruins',
    position: { x: 476, y: 44, z: -116 }, kind: 'signal', radius: 15, yaw: .12,
    hint: '부두 끝의 측량기 옆을 지나세요', reaction: '측량기의 방위판이 돌아갔어요'
  },
  {
    id: 'kiln-headland', name: '가마터', regionId: 'volcanic-archipelago',
    position: { x: 90, y: 44, z: -762 }, kind: 'signal', radius: 15, yaw: 1.42,
    hint: '두 화구 사이를 지나세요', reaction: '가마의 잿불이 차례로 밝아졌어요'
  },
  {
    id: 'emberwatch-landing', name: '화산섬 출발점', regionId: 'volcanic-archipelago',
    position: VOLCANIC_ARCHIPELAGO_CHALLENGE_BEACON.position, kind: 'harbor', radius: 11, yaw: .46,
    hint: '신호탑에서 화산섬 레이스를 시작하세요', reaction: '레이스 출발점에 도착했습니다'
  },
  {
    id: 'sunheart-caldera', name: '분화구', regionId: 'volcanic-archipelago',
    position: VOLCANIC_ARCHIPELAGO_THERMAL_ZONES[0].center, kind: 'updraft', radius: 18, yaw: 0,
    hint: '분화구 중앙에서 상승하세요', reaction: '분화구의 열기둥에 진입했어요'
  },
] as const satisfies readonly SiteDefinition[]

export type AirwaySite = (typeof AIRWAY_SITES)[number]
export type AirwaySiteId = AirwaySite['id']

export function getAirwaySite(id: string | null): AirwaySite | null {
  return AIRWAY_SITES.find(site => site.id === id) ?? null
}

const triggers = AIRWAY_SITES.map(site => ({
  site,
  normal: site.kind === 'arch' || site.kind === 'observatory'
    ? { x: Math.sin(site.yaw), z: Math.cos(site.yaw) }
    : null,
  volume: [{ id: site.id, center: site.position, radius: site.radius }],
}))
const noVisits: readonly AirwaySite[] = []

/** A swept entry or an actual aperture crossing, including at boost speed. */
export function stepAirwaySites(previous: Vec3Value, current: Vec3Value): readonly AirwaySite[] {
  const travelX = current.x - previous.x
  const travelY = current.y - previous.y
  const travelZ = current.z - previous.z
  const travel = Math.hypot(travelX, travelY, travelZ)
  if (travel === 0 || !Number.isFinite(travel)) return noVisits

  let hits: { site: AirwaySite; t: number }[] | undefined
  for (const { site, normal, volume } of triggers) {
    const dx = previous.x - site.position.x
    const dy = previous.y - site.position.y
    const dz = previous.z - site.position.z
    const distanceSquared = dx * dx + dy * dy + dz * dz
    const reach = site.radius + travel
    if (distanceSquared > reach * reach) continue

    let t: number
    if (normal) {
      const from = dx * normal.x + dz * normal.z
      const to = (current.x - site.position.x) * normal.x + (current.z - site.position.z) * normal.z
      const crossedPlane = (from < 0 && to >= 0) || (from > 0 && to <= 0)
      if (!crossedPlane) continue
      t = from / (from - to)
      const x = dx + travelX * t
      const y = dy + travelY * t
      const z = dz + travelZ * t
      if (x * x + y * y + z * z > site.radius * site.radius) continue
    } else {
      if (distanceSquared <= site.radius * site.radius) continue
      const hit = findSweptSphereCollision(previous, current, 0, volume)
      if (!hit) continue
      t = hit.t
    }
    hits ??= []
    hits.push({ site, t })
  }
  return hits ? hits.sort((a, b) => a.t - b.t).map(hit => hit.site) : noVisits
}

const lift = AIRWAY_SITES.find(site => site.id === 'swallow-lift')!
const noWind = { x: 0, y: 0, z: 0 }

/** The solar caldera already supplies its own thermal via volcanicArchipelagoActivities. */
export function sampleAirwayWind(position: Vec3Value): Vec3Value {
  const dx = position.x - lift.position.x, dz = position.z - lift.position.z
  const horizontal = Math.hypot(dx, dz) / lift.radius
  const vertical = Math.abs(position.y - lift.position.y) / (lift.radius * 1.65)
  if (horizontal >= 1 || vertical >= 1) return noWind
  const strength = (1 - horizontal * horizontal) * (1 - vertical * vertical)
  return { x: -dz * .12 * strength, y: 9 * strength, z: dx * .12 * strength }
}
