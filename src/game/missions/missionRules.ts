import type { RaceCourseId } from '../world/course'

export const MISSION_IDS = [
  'first-skyknot',
  'boost-mastery',
  'no-respawn',
  'time-trial',
  'clean-flight',
  'golden-knot',
  'heart-of-sun',
] as const

export type MissionId = (typeof MISSION_IDS)[number]
export type MissionGrade = 'failed' | 'bronze' | 'silver' | 'gold'
export type AwardedMissionGrade = Exclude<MissionGrade, 'failed'>
export type MissionCriterionId =
  | 'finish'
  | 'valid-stats'
  | 'time-limit'
  | 'collision-limit'
  | 'respawn-limit'
  | 'boost-count'

export interface MissionDefinition {
  readonly id: MissionId
  readonly courseId: RaceCourseId
  readonly name: string
  readonly objective: string
}

export interface MissionAttemptStats {
  readonly elapsedMs: number
  readonly nextCheckpointIndex: number
  readonly collisionCount: number
  readonly respawnCount: number
  readonly boostActivationCount: number
  readonly finished: boolean
}

export interface MissionResult {
  readonly success: boolean
  readonly grade: MissionGrade
  readonly unmetCriteria: readonly MissionCriterionId[]
}

export const MISSION_CATALOG: readonly MissionDefinition[] = [
  {
    id: 'first-skyknot',
    courseId: 'skyknot',
    name: '기본 레이스',
    objective: '강을 따라 체크포인트 6곳을 순서대로 통과하세요.',
  },
  {
    id: 'boost-mastery',
    courseId: 'skyknot',
    name: '부스트 연습',
    objective: '부스트를 두 번 써서 완주하세요.',
  },
  {
    id: 'no-respawn',
    courseId: 'skyknot',
    name: '한 번에 완주',
    objective: '부스트를 두 번 쓰고 체크포인트 복귀 없이 완주하세요.',
  },
  {
    id: 'time-trial',
    courseId: 'skyknot',
    name: '시간 도전',
    objective: '1분 40초 안에 완주하세요. 부스트 2회 이상, 복귀 금지.',
  },
  {
    id: 'clean-flight',
    courseId: 'skyknot',
    name: '무충돌 비행',
    objective: '1분 40초 안에 부스트를 2회 이상 쓰고 충돌이나 복귀 없이 완주하세요.',
  },
  {
    id: 'golden-knot',
    courseId: 'skyknot',
    name: '타임 어택',
    objective: '1분 30초 안에 부스트를 4회 이상 쓰고 충돌이나 복귀 없이 완주하세요.',
  },
  {
    id: 'heart-of-sun',
    courseId: 'volcanic-archipelago',
    name: '화산섬 탈출',
    objective: '냉각 장치 3개를 켜고 1분 15초 안에 화산섬을 빠져나가세요.',
  },
]

export const PLAYABLE_MISSION_IDS: readonly MissionId[] = [
  'first-skyknot',
  'no-respawn',
  'time-trial',
  'clean-flight',
  'golden-knot',
  'heart-of-sun',
] as const

const PLAYABLE_MISSION_SET = new Set<MissionId>(PLAYABLE_MISSION_IDS)

export const PLAYABLE_MISSION_CATALOG: readonly MissionDefinition[] =
  MISSION_CATALOG.filter((mission) => PLAYABLE_MISSION_SET.has(mission.id))

function getPlayableMissionProgressIndex(missionId: MissionId): number {
  if (missionId === 'boost-mastery') {
    return 0
  }

  return PLAYABLE_MISSION_IDS.indexOf(missionId)
}

interface MissionThreshold {
  readonly maxElapsedMs?: number
  readonly maxCollisionCount?: number
  readonly maxRespawnCount?: number
  readonly minBoostActivationCount?: number
}

interface MissionGradeThresholds {
  readonly bronze: MissionThreshold
  readonly silver: MissionThreshold
  readonly gold: MissionThreshold
}

const MISSION_GRADE_THRESHOLDS: Readonly<
  Record<MissionId, MissionGradeThresholds>
> = {
  'first-skyknot': {
    bronze: {},
    silver: { maxElapsedMs: 100_000 },
    gold: { maxElapsedMs: 90_000 },
  },
  'boost-mastery': {
    bronze: { minBoostActivationCount: 2 },
    silver: { minBoostActivationCount: 4 },
    gold: { minBoostActivationCount: 5 },
  },
  'no-respawn': {
    bronze: { maxRespawnCount: 0, minBoostActivationCount: 2 },
    silver: {
      maxElapsedMs: 100_000,
      maxRespawnCount: 0,
      minBoostActivationCount: 4,
    },
    gold: {
      maxElapsedMs: 90_000,
      maxRespawnCount: 0,
      minBoostActivationCount: 5,
    },
  },
  'time-trial': {
    bronze: {
      maxElapsedMs: 100_000,
      maxRespawnCount: 0,
      minBoostActivationCount: 2,
    },
    silver: {
      maxElapsedMs: 85_000,
      maxRespawnCount: 0,
      minBoostActivationCount: 4,
    },
    gold: {
      maxElapsedMs: 75_000,
      maxRespawnCount: 0,
      minBoostActivationCount: 5,
    },
  },
  'clean-flight': {
    bronze: {
      maxElapsedMs: 100_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 2,
    },
    silver: {
      maxElapsedMs: 85_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 4,
    },
    gold: {
      maxElapsedMs: 75_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 5,
    },
  },
  'golden-knot': {
    bronze: {
      maxElapsedMs: 90_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 4,
    },
    silver: {
      maxElapsedMs: 85_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 5,
    },
    gold: {
      maxElapsedMs: 75_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 6,
    },
  },
  'heart-of-sun': {
    bronze: { maxElapsedMs: 75_000 },
    silver: {
      maxElapsedMs: 60_000,
      maxCollisionCount: 2,
      maxRespawnCount: 1,
    },
    gold: {
      maxElapsedMs: 45_000,
      maxCollisionCount: 0,
      maxRespawnCount: 0,
      minBoostActivationCount: 2,
    },
  },
}

const GRADE_RANK: Readonly<Record<MissionGrade, number>> = {
  failed: 0,
  bronze: 1,
  silver: 2,
  gold: 3,
}

function isNonNegativeInteger(value: number): boolean {
  return Number.isInteger(value) && value >= 0
}

function hasValidStats(stats: MissionAttemptStats): boolean {
  return (
    Number.isFinite(stats.elapsedMs) &&
    stats.elapsedMs >= 0 &&
    isNonNegativeInteger(stats.nextCheckpointIndex) &&
    isNonNegativeInteger(stats.collisionCount) &&
    isNonNegativeInteger(stats.respawnCount) &&
    isNonNegativeInteger(stats.boostActivationCount)
  )
}

function result(
  grade: MissionGrade,
  unmetCriteria: readonly MissionCriterionId[] = [],
): MissionResult {
  return { success: grade !== 'failed', grade, unmetCriteria }
}

function collectUnmetCriteria(
  stats: MissionAttemptStats,
  threshold: MissionThreshold,
): MissionCriterionId[] {
  const unmet: MissionCriterionId[] = []
  if (
    threshold.maxElapsedMs !== undefined &&
    stats.elapsedMs > threshold.maxElapsedMs
  ) {
    unmet.push('time-limit')
  }
  if (
    threshold.maxCollisionCount !== undefined &&
    stats.collisionCount > threshold.maxCollisionCount
  ) {
    unmet.push('collision-limit')
  }
  if (
    threshold.maxRespawnCount !== undefined &&
    stats.respawnCount > threshold.maxRespawnCount
  ) {
    unmet.push('respawn-limit')
  }
  if (
    threshold.minBoostActivationCount !== undefined &&
    stats.boostActivationCount < threshold.minBoostActivationCount
  ) {
    unmet.push('boost-count')
  }
  return unmet
}

function meetsThreshold(
  stats: MissionAttemptStats,
  threshold: MissionThreshold,
): boolean {
  return collectUnmetCriteria(stats, threshold).length === 0
}

function evaluateThresholds(
  stats: MissionAttemptStats,
  thresholds: MissionGradeThresholds,
): MissionResult {
  const unmetBronzeCriteria = collectUnmetCriteria(stats, thresholds.bronze)
  if (unmetBronzeCriteria.length > 0) {
    return result('failed', unmetBronzeCriteria)
  }
  if (meetsThreshold(stats, thresholds.gold)) {
    return result('gold')
  }
  if (meetsThreshold(stats, thresholds.silver)) {
    return result('silver')
  }
  return result('bronze')
}

export function evaluateMission(
  missionId: MissionId,
  stats: MissionAttemptStats,
): MissionResult {
  if (!hasValidStats(stats)) {
    return result('failed', ['valid-stats'])
  }
  if (!stats.finished) {
    return result('failed', ['finish'])
  }

  return evaluateThresholds(stats, MISSION_GRADE_THRESHOLDS[missionId])
}

export function getMissionDefinition(
  missionId: MissionId,
): MissionDefinition {
  return MISSION_CATALOG[MISSION_IDS.indexOf(missionId)]
}

export function deriveUnlockedMissionIds(
  grades: Readonly<Record<string, unknown>>,
): readonly MissionId[] {
  let highestAwardedMissionIndex = -1

  MISSION_IDS.forEach((missionId) => {
    if (isAwardedMissionGrade(grades[missionId])) {
      highestAwardedMissionIndex = Math.max(
        highestAwardedMissionIndex,
        getPlayableMissionProgressIndex(missionId),
      )
    }
  })

  const unlockedCount = Math.min(
    PLAYABLE_MISSION_IDS.length,
    Math.max(1, highestAwardedMissionIndex + 2),
  )
  return PLAYABLE_MISSION_IDS.slice(0, unlockedCount)
}

export function getNextMissionId(missionId: MissionId): MissionId | null {
  if (missionId === 'boost-mastery') {
    return 'no-respawn'
  }

  const nextMissionIndex = getPlayableMissionProgressIndex(missionId) + 1
  return PLAYABLE_MISSION_IDS[nextMissionIndex] ?? null
}

export function getMissionLockRequirement(
  missionId: MissionId,
): string | null {
  const missionIndex = getPlayableMissionProgressIndex(missionId)
  if (missionIndex <= 0) {
    return null
  }

  return `${PLAYABLE_MISSION_CATALOG[missionIndex - 1].name} 브론즈 달성 필요`
}

export function mergeBestGrade(
  previous: AwardedMissionGrade | null,
  candidate: MissionGrade,
): AwardedMissionGrade | null {
  if (candidate === 'failed') {
    return previous
  }
  return previous === null || GRADE_RANK[candidate] > GRADE_RANK[previous]
    ? candidate
    : previous
}

export function isMissionId(value: unknown): value is MissionId {
  return typeof value === 'string' && MISSION_IDS.includes(value as MissionId)
}

export function isAwardedMissionGrade(
  value: unknown,
): value is AwardedMissionGrade {
  return value === 'bronze' || value === 'silver' || value === 'gold'
}
