import type { ExplorationLandingPad } from '../exploration/explorationFlight'
import type { Vec3Value } from '../flight/flightModel'

export type AdventureRouteId = 'sheltered' | 'ridge'

export interface AdventureObjective {
  readonly id: string
  readonly label: string
  readonly description: string
  readonly position: Vec3Value
  readonly interactionRadius: number
  readonly actionLabel: string
}

/** Ground origin of the authored hub; spawn at the pad's landed height, not here. */
export const ADVENTURE_HOME = {
  position: { x: -82, y: 6, z: 30 },
  headingRadians: Math.atan2(8, 2),
} as const

export const ADVENTURE_LANDING_PAD: ExplorationLandingPad = {
  id: 'adventure-nest-pad',
  position: ADVENTURE_HOME.position,
  radius: 14,
}

export const ADVENTURE_GARDEN_PAD: ExplorationLandingPad = {
  id: 'adventure-secret-garden-pad', position: { x: -22, y: 14, z: 70 }, radius: 10,
}

export const ADVENTURE_POINTS: Readonly<Record<string, AdventureObjective>> = {
  keeper: {
    id: 'keeper', label: '누리와 이야기하기',
    description: '둥지 옆에 있는 누리를 찾으세요.',
    position: { x: -74, y: 7.2, z: 28 }, interactionRadius: 13, actionLabel: '이야기하기',
  },
  rescue: {
    id: 'rescue', label: '절벽에서 새 구하기',
    description: '북쪽 절벽의 바위턱에 새가 갇혔습니다.',
    position: { x: -135, y: 12, z: -120 }, interactionRadius: 16, actionLabel: '새 구하기',
  },
  'bird-return': {
    id: 'bird-return', label: '누리에게 돌아가기',
    description: '새가 따라오고 있습니다. 둥지로 돌아가세요.',
    position: { x: -74, y: 7.2, z: 28 }, interactionRadius: 13, actionLabel: '새 돌려주기',
  },
  'choose-route': {
    id: 'choose-route', label: '풍차 부품 찾기',
    description: '누리 옆에서 해안길과 능선길 중 하나를 고르세요.',
    position: { x: -74, y: 7.2, z: 28 }, interactionRadius: 13, actionLabel: '항로 선택',
  },
  'sheltered-inlet': {
    id: 'sheltered-inlet', label: '해안길 · 바람받이 열기',
    description: '축제섬 북쪽의 낮은 바위 아래로 내려가세요.',
    position: { x: -150, y: 20, z: -300 }, interactionRadius: 17, actionLabel: '바람받이 열기',
  },
  'sheltered-bell': {
    id: 'sheltered-bell', label: '해안길 · 화산섬 종 울리기',
    description: '화산섬 서쪽 바위턱에 종이 있습니다.',
    position: { x: -400, y: 34, z: -720 }, interactionRadius: 17, actionLabel: '종 울리기',
  },
  'sheltered-sluice': {
    id: 'sheltered-sluice', label: '해안길 · 북쪽 수문 열기',
    description: '화산섬과 협곡 사이로 날아가 수문을 여세요.',
    position: { x: 180, y: 32, z: -980 }, interactionRadius: 17, actionLabel: '수문 열기',
  },
  'sheltered-heart': {
    id: 'sheltered-heart', label: '해안길 · 풍차 부품 챙기기',
    description: '협곡 동쪽 받침대에 마지막 부품이 있습니다.',
    position: { x: 635, y: 35, z: -625 }, interactionRadius: 17, actionLabel: '풍차 부품 챙기기',
  },
  'ridge-vane': {
    id: 'ridge-vane', label: '능선길 · 풍향계 맞추기',
    description: '축제섬 동쪽의 높은 바위로 올라가세요.',
    position: { x: 120, y: 70, z: -270 }, interactionRadius: 17, actionLabel: '풍향계 맞추기',
  },
  'ridge-sail': {
    id: 'ridge-sail', label: '능선길 · 돛 펼치기',
    description: '협곡 남쪽 봉우리에 돛이 묶여 있습니다.',
    position: { x: 430, y: 132, z: -530 }, interactionRadius: 17, actionLabel: '돛 펼치기',
  },
  'ridge-chime': {
    id: 'ridge-chime', label: '능선길 · 종 울리기',
    description: '북동쪽 봉우리로 내려가세요.',
    position: { x: 600, y: 86, z: -820 }, interactionRadius: 17, actionLabel: '종 울리기',
  },
  'ridge-heart': {
    id: 'ridge-heart', label: '능선길 · 풍차 부품 챙기기',
    description: '협곡 동쪽의 낮은 받침대로 내려가세요.',
    position: { x: 635, y: 35, z: -625 }, interactionRadius: 17, actionLabel: '풍차 부품 챙기기',
  },
  'search-canyon': {
    id: 'search-canyon', label: '협곡 비석 조사',
    description: '협곡 남동쪽 비석 앞에서 유적 감지를 사용하세요.',
    position: { x: 760, y: 75, z: -350 }, interactionRadius: 24, actionLabel: '감지하기',
  },
  'search-cloud': {
    id: 'search-cloud', label: '구름 유적 조사',
    description: '남쪽 유적의 높은 석판 앞에서 유적 감지를 사용하세요.',
    position: { x: 580, y: 70, z: 0 }, interactionRadius: 24, actionLabel: '감지하기',
  },
  'search-garden': {
    id: 'search-garden', label: '정원 조사',
    description: '유적 남쪽 정원에서 유적 감지를 사용하세요.',
    position: { x: 380, y: 62, z: 300 }, interactionRadius: 24, actionLabel: '감지하기',
  },
  ruins: {
    id: 'ruins', label: '유적에서 밧줄 찾기',
    description: '숨은 유적에서 풍차를 고칠 밧줄을 가져오세요.',
    position: { x: 275, y: 44, z: 365 }, interactionRadius: 15, actionLabel: '밧줄 챙기기',
  },
  repair: {
    id: 'repair', label: '풍차 수리하기',
    description: '부품과 밧줄을 가지고 둥지로 돌아가세요.',
    position: { x: -101, y: 9, z: 18 }, interactionRadius: 16, actionLabel: '풍차 수리하기',
  },
  'secret-garden': {
    id: 'secret-garden', label: '비밀 정원 찾기',
    description: '풍차 옆 돌길을 따라가면 작은 정원이 나옵니다.',
    position: { x: -22, y: 16, z: 70 }, interactionRadius: 10, actionLabel: '정원 둘러보기',
  },
  complete: {
    id: 'complete', label: '풍차 수리 완료',
    description: '보상에서 둥지와 캐릭터의 장식을 바꿀 수 있습니다.',
    position: { x: -82, y: 8, z: 30 }, interactionRadius: 16, actionLabel: '모험 완료',
  },
}

export const ADVENTURE_SEARCH_POINT_IDS = ['search-canyon', 'search-cloud', 'search-garden'] as const

export const ADVENTURE_ROUTES = {
  sheltered: {
    id: 'sheltered', label: '해안길', description: '낮고 넓은 길',
    pointIds: ['sheltered-inlet', 'sheltered-bell', 'sheltered-sluice', 'sheltered-heart'],
  },
  ridge: {
    id: 'ridge', label: '능선길', description: '높고 짧은 길',
    pointIds: ['ridge-vane', 'ridge-sail', 'ridge-chime', 'ridge-heart'],
  },
} as const

/** Straight segments only: this is a lower-bound travel estimate, not a first-play claim. */
export function getAdventureTravelEstimate(route: AdventureRouteId) {
  const pointIds = ['keeper', 'rescue', 'bird-return', ...ADVENTURE_ROUTES[route].pointIds,
    ...ADVENTURE_SEARCH_POINT_IDS, 'ruins', 'repair']
  let distance = 0
  let previous: Vec3Value = ADVENTURE_HOME.position
  for (const id of pointIds) {
    const position = ADVENTURE_POINTS[id].position
    distance += Math.hypot(position.x - previous.x, position.y - previous.y, position.z - previous.z)
    previous = position
  }
  return { distance, cruiseSeconds: distance / 18, continuousBoostSeconds: distance / 30 }
}
