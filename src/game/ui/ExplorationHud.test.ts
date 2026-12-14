import { describe, expect, it } from 'vitest'

import {
  formatCoinLeagueResult,
  formatCoinRunTime,
  formatExplorationMapProgress,
  formatExploreDistance,
  formatExploreJourneyLine,
  formatFestivalDiscoveryNotice,
  formatFestivalJourneyLine,
  formatFestivalMapProgress,
  getAirwayApproachHint,
  getExploreCollectibleLabel,
  getExploreContextLabel,
  resolveCoinLeagueRegionId,
} from './ExplorationHud'
import type { FestivalJourneyObjectiveId } from '../world/festivalHubActivities'
import { getAirwaySite } from '../world/airwayAtlas'

describe('exploration HUD formatting', () => {
  it('shows the climb over the village and the arch approach beyond the east crest', () => {
    const village = getAirwaySite('windmill-village')!
    const bridge = getAirwaySite('ribbon-viaduct')!
    const guidanceAt = (x: number, notice: string | null) => {
      const position = { x, y: 36, z: -596 }
      const distance = Math.hypot(bridge.position.x-x,bridge.position.z-position.z)
      return getAirwayApproachHint(bridge,{ position, notice },distance)
    }
    expect(guidanceAt(497,village.reaction)).toBe('광장에서 고도를 높여 동쪽 절벽을 넘으세요')
    expect(guidanceAt(547,null)).toBe('광장에서 고도를 높여 동쪽 절벽을 넘으세요')
    expect(guidanceAt(548,village.reaction)).toBe(bridge.hint)
    expect(guidanceAt(596,bridge.reaction)).toBe(bridge.reaction)
    expect(guidanceAt(350,null)).toBe('')
  })

  it('formats short and long destination distances compactly', () => {
    expect(formatExploreDistance(87.8)).toBe('88 m')
    expect(formatExploreDistance(1_420)).toBe('1.4 km')
    expect(formatExploreDistance(Number.NaN)).toBe('—')
  })

  it('prioritizes challenge, then takeoff, then landing actions', () => {
    expect(getExploreContextLabel(true, 'airborne', true)).toBe('레이스 도전')
    expect(
      getExploreContextLabel(
        true,
        'airborne',
        true,
        'volcanic-archipelago',
      ),
    ).toBe('화산섬 레이스')
    expect(getExploreContextLabel(false, 'landed', true)).toBe('이륙')
    expect(getExploreContextLabel(false, 'airborne', true)).toBe('착륙')
    expect(getExploreContextLabel(false, 'airborne', false)).toBeNull()
  })

  it('labels an active volcanic pickup route as cooling crystals', () => {
    expect(
      getExploreCollectibleLabel(
        'volcanic-archipelago',
        'festival-hub',
      ),
    ).toBe('냉각 수정')
    expect(
      getExploreCollectibleLabel(null, 'volcanic-archipelago'),
    ).toBe('냉각 수정')
    expect(getExploreCollectibleLabel('festival-hub', 'volcanic-archipelago')).toBe(
      '동전',
    )
  })

  it('formats the coin run clock with a stable compact width', () => {
    expect(formatCoinRunTime(0)).toBe('0:00.000')
    expect(formatCoinRunTime(65_432)).toBe('1:05.432')
    expect(formatCoinRunTime(Number.NaN)).toBe('0:00.000')
  })

  it('summarizes a completed regional Sky League run without a live countdown', () => {
    expect(
      formatCoinLeagueResult({
        rank: 2,
        medal: 'silver',
        isNewBest: false,
        inserted: true,
      }),
    ).toBe('지역 2위 · 은메달 · 잠시 후 재도전 가능')
    expect(
      formatCoinLeagueResult({
        rank: null,
        medal: null,
        isNewBest: false,
        inserted: false,
      }),
    ).toBe('지역 10위 밖 · 잠시 후 재도전 가능')
  })

  it('keeps the current-region board available while idle and pins an active course', () => {
    expect(resolveCoinLeagueRegionId(null, 'cloud-ruins')).toBe('cloud-ruins')
    expect(
      resolveCoinLeagueRegionId('festival-hub', 'cloud-ruins'),
    ).toBe('festival-hub')
    expect(resolveCoinLeagueRegionId(null, null)).toBeNull()
  })

  it.each([
    ['landmarks', 1, 2, '축제섬 1/5 · 명소 2/4'],
    ['wind-zones', 2, 1, '축제섬 2/5 · 상승기류 1/3'],
    ['secret', 2, 3, '축제섬 2/5 · 숨은 장소 찾기'],
    ['coin-run', 3, 3, '축제섬 3/5 · 동전 모으기 완주'],
    ['race-mission', 4, 3, '축제섬 4/5 · 레이스 완주'],
    [null, 5, 3, '축제섬 5/5 · 모든 목표 달성'],
  ] as const)(
    'formats the %s festival objective compactly',
    (nextObjectiveId, completedSteps, windZoneCount, expected) => {
      expect(
        formatFestivalJourneyLine({
          completedSteps,
          totalSteps: 5,
          nextObjectiveId: nextObjectiveId as FestivalJourneyObjectiveId | null,
          isComplete: nextObjectiveId === null,
          publicLandmarkCount: 2,
          windZoneCount,
          secretDiscovered: false,
        }),
      ).toBe(expected)
    },
  )

  it('does not count an early secret as a public landmark', () => {
    expect(
      formatFestivalJourneyLine({
        completedSteps: 1,
        totalSteps: 5,
        nextObjectiveId: 'landmarks',
        isComplete: false,
        publicLandmarkCount: 0,
        windZoneCount: 0,
        secretDiscovered: true,
      }),
    ).toBe('축제섬 1/5 · 명소 0/4')
  })

  it('replaces the festival journey objective with volcanic seal guidance', () => {
    const journey = {
      completedSteps: 4,
      totalSteps: 5,
      nextObjectiveId: 'race-mission',
      isComplete: false,
      publicLandmarkCount: 4,
      windZoneCount: 3,
      secretDiscovered: true,
    } as const

    expect(formatExploreJourneyLine('volcanic-archipelago', journey)).toBe(
      '화산섬 · 냉각 장치 세 곳을 지나 탈출하세요',
    )
    expect(formatExploreJourneyLine('festival-hub', journey)).toBe(
      '축제섬 4/5 · 레이스 완주',
    )
  })

  it('summarizes Festival Hub progress and records inside the map', () => {
    expect(
      formatFestivalMapProgress(
        {
          completedSteps: 2,
          totalSteps: 5,
          nextObjectiveId: 'wind-zones',
          isComplete: false,
          publicLandmarkCount: 3,
          windZoneCount: 1,
          secretDiscovered: true,
        },
        65_432,
        'golden-knot',
      ),
    ).toBe(
      '축제섬 · 명소 3/4 · 상승기류 1/3 · 숨은 장소 발견 · 동전 1:05.432 · 타임 어택 · 축제섬 출발점',
    )
    expect(
      formatFestivalMapProgress(
        {
          completedSteps: 0,
          totalSteps: 5,
          nextObjectiveId: 'landmarks',
          isComplete: false,
          publicLandmarkCount: 0,
          windZoneCount: 0,
          secretDiscovered: false,
        },
        undefined,
        'first-skyknot',
      ),
    ).toContain(
      '숨은 장소 미발견 · 동전 기록 없음 · 기본 레이스 · 축제섬 출발점',
    )
  })

  it('adds the selected golden-knot mission and Crown Race Arch guidance to map progress', () => {
    const progress = formatFestivalMapProgress(
      {
        completedSteps: 4,
        totalSteps: 5,
        nextObjectiveId: 'race-mission',
        isComplete: false,
        publicLandmarkCount: 4,
        windZoneCount: 3,
        secretDiscovered: true,
      },
      65_432,
      'golden-knot',
    )

    expect(progress).toContain('타임 어택')
    expect(progress).toContain('축제섬 출발점')
  })

  it('adds the volcanic crystal record and selected mission to map progress', () => {
    const progress = formatExplorationMapProgress(
      {
        completedSteps: 5,
        totalSteps: 5,
        nextObjectiveId: null,
        isComplete: true,
        publicLandmarkCount: 4,
        windZoneCount: 3,
        secretDiscovered: true,
      },
      {
        'festival-hub': 65_432,
        'volcanic-archipelago': 42_345,
      },
      'heart-of-sun',
    )

    expect(progress).toContain('축제섬 · 명소 4/4')
    expect(progress).toContain('화산섬 · 냉각 수정 0:42.345')
    expect(progress).toContain('화산섬 탈출')
    expect(progress).toContain('화산섬 출발점')
  })

  it.each([
    [
      { newLandmarkIds: ['dawnwing-airfield'], newWindZoneIds: [] },
      '명소 발견 · 해안 비행장',
    ],
    [
      { newLandmarkIds: ['whispering-grotto'], newWindZoneIds: [] },
      '비밀 장소 발견 · 속삭임 동굴',
    ],
    [
      { newLandmarkIds: [], newWindZoneIds: ['harbor-lift'] },
      '상승기류 발견 · 항구 상승류',
    ],
    [
      {
        newLandmarkIds: ['dawnwing-airfield'],
        newWindZoneIds: ['harbor-lift'],
      },
      '새 발견 2개 · 해안 비행장, 항구 상승류',
    ],
    [{ newLandmarkIds: [], newWindZoneIds: [] }, null],
  ] as const)('formats festival discovery notice %#', (step, expected) => {
    expect(formatFestivalDiscoveryNotice(step)).toBe(expected)
  })
})
