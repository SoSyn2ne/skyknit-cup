import { describe, expect, it } from 'vitest'

import {
  createRaceHud,
  formatHazardAnnouncement,
  formatHazardWarning,
  formatLeagueMedal,
  formatLeaguePlacement,
  formatMissionGrade,
  formatMissionProgress,
  formatMusicVolumePercent,
  formatRaceTime,
  formatTransientNotice,
  getRaceOnboardingSteps,
  updateCachedDom,
  type RaceHudView,
} from './RaceHud'

class TestElement {
  readonly dataset: Record<string, string> = {}
  readonly style: Record<string, string> = {}
  readonly attributes = new Map<string, string>()
  readonly children: TestElement[] = []
  className = ''
  id = ''
  htmlFor = ''
  type = ''
  textContent = ''
  hidden = false
  value = ''
  valueAsNumber = 0
  min = ''
  max = ''
  step = ''
  title = ''
  disabled = false
  replaceChildrenCalls = 0
  focusCalls = 0
  parent: TestElement | null = null
  readonly listeners = new Map<string, (() => void)[]>()
  bounds = { left: 0, top: 0, width: 0, height: 0 }

  append(...elements: TestElement[]): void {
    for (const element of elements) {
      element.parent = this
      this.children.push(element)
    }
  }

  replaceChildren(...elements: TestElement[]): void {
    this.replaceChildrenCalls += 1
    this.children.splice(0)
    this.append(...elements)
  }

  setAttribute(name: string, value: string): void {
    this.attributes.set(name, value)
  }

  getAttribute(name: string): string | null {
    return this.attributes.get(name) ?? null
  }

  removeAttribute(name: string): void {
    this.attributes.delete(name)
  }

  addEventListener(type: string, listener: () => void): void {
    const listeners = this.listeners.get(type) ?? []
    listeners.push(listener)
    this.listeners.set(type, listeners)
  }

  dispatch(type: string): void {
    for (const listener of this.listeners.get(type) ?? []) listener()
  }

  focus(): void {
    this.focusCalls += 1
  }

  remove(): void {
    if (this.parent === null) return
    const index = this.parent.children.indexOf(this)
    if (index >= 0) this.parent.children.splice(index, 1)
    this.parent = null
  }

  querySelectorAll<T extends TestElement = TestElement>(selector: string): T[] {
    const match = selector.match(/^\[data-([a-z0-9-]+)="([^"]+)"\]$/i)
    if (match === null) return []
    const [, rawKey, value] = match
    const key = rawKey.replace(/-([a-z])/g, (_, char: string) => char.toUpperCase())
    const results: TestElement[] = []
    const visit = (node: TestElement): void => {
      if (node.dataset[key] === value) results.push(node)
      for (const child of node.children) visit(child)
    }
    visit(this)
    return results as T[]
  }

  getBoundingClientRect(): DOMRect {
    return {
      ...this.bounds,
      x: this.bounds.left,
      y: this.bounds.top,
      right: this.bounds.left + this.bounds.width,
      bottom: this.bounds.top + this.bounds.height,
      toJSON: () => ({}),
    } as DOMRect
  }
}

function findByClass(root: TestElement, className: string): TestElement {
  if (root.className.split(' ').includes(className)) return root
  for (const child of root.children) {
    try {
      return findByClass(child, className)
    } catch {
      // Continue searching sibling branches.
    }
  }
  throw new Error(`Missing test element .${className}`)
}

function findByText(root: TestElement, text: string): TestElement {
  if (root.textContent === text) return root
  for (const child of root.children) {
    try {
      return findByText(child, text)
    } catch {
      // Continue searching sibling branches.
    }
  }
  throw new Error(`Missing test element with text ${text}`)
}

function findByDataset(
  root: TestElement,
  key: string,
  value: string,
): TestElement {
  if (root.dataset[key] === value) return root
  for (const child of root.children) {
    try {
      return findByDataset(child, key, value)
    } catch {
      // Continue searching sibling branches.
    }
  }
  throw new Error(`Missing test element [data-${key}="${value}"]`)
}

function createFinishedRaceHudView(): RaceHudView {
  return {
    phase: 'finished',
    countdownRemainingMs: 0,
    elapsedMs: 80_000,
    nextCheckpointIndex: 6,
    checkpointCount: 6,
    finalElapsedMs: 80_000,
    bestTimeMs: 80_000,
    previousBestTimeMs: 90_000,
    gateIndicator: {
      show: false,
      left: 0,
      top: 0,
      angleRadians: 0,
      projectedDiameterCss: 80,
    },
    inputDevice: 'keyboard',
    muted: false,
    musicVolume: 0.35,
    quality: 'auto',
    resolvedQuality: 'high',
    mission: {
      selectedMissionId: 'time-trial',
      status: 'finished',
      attempt: {
        elapsedMs: 80_000,
        nextCheckpointIndex: 6,
        collisionCount: 0,
        respawnCount: 0,
        boostActivationCount: 4,
        finished: true,
      },
      result: { success: true, grade: 'gold', unmetCriteria: [] },
    },
    missionGrades: { 'time-trial': 'gold' },
    liveDeltaMs: null,
    leagueResult: {
      race: {
        rank: 1,
        medal: 'gold',
        isNewBest: true,
        inserted: true,
      },
      mission: {
        missionId: 'time-trial',
        rank: 1,
        medal: 'gold',
        isNewBest: true,
        inserted: true,
      },
    },
    skyLeague: {
      raceTop10Ms: [80_000, 90_000],
      coinTop10Ms: {},
      missionTop10: {
        'time-trial': [{ elapsedMs: 80_000, grade: 'gold' }],
      },
    },
    transientNotice: null,
  }
}

describe('race time formatting', () => {
  it('keeps a stable minute, second, and millisecond shape', () => {
    expect(formatRaceTime(0)).toBe('0:00.000')
    expect(formatRaceTime(123_456)).toBe('2:03.456')
  })

  it.each([-1, Number.NaN, Number.POSITIVE_INFINITY])(
    'falls back safely for invalid elapsed time %s',
    (value) => {
      expect(formatRaceTime(value)).toBe('0:00.000')
    },
  )
})

describe('mission HUD formatting', () => {
  const attempt = {
    elapsedMs: 91_250,
    nextCheckpointIndex: 4,
    collisionCount: 1,
    respawnCount: 2,
    boostActivationCount: 3,
    finished: false,
  }

  it.each([
    [null, '기록 없음'],
    ['bronze', '브론즈'],
    ['silver', '실버'],
    ['gold', '골드'],
  ] as const)('formats mission grade %s', (grade, label) => {
    expect(formatMissionGrade(grade)).toBe(label)
  })

  it.each([
    ['first-skyknot', '체크포인트 4/6 · 1:31.250'],
    ['boost-mastery', '체크포인트 4/6 · 부스트 3/2'],
    ['no-respawn', '체크포인트 4/6 · 부스트 3/2 · 복귀 2'],
    ['time-trial', '1:31.250 / 1:40.000 · 부스트 3/2 · 복귀 2'],
    [
      'clean-flight',
      '1:31.250 / 1:40.000 · 충돌 1 · 복귀 2 · 부스트 3/2',
    ],
    [
      'golden-knot',
      '1:31.250 / 1:30.000 · 충돌 1 · 복귀 2 · 부스트 3/4',
    ],
    [
      'heart-of-sun',
      '분화 탈출 · 남은 0:00.000 · 충돌 1 · 복귀 2 · 부스트 3/2',
    ],
  ] as const)('formats %s progress', (missionId, label) => {
    expect(formatMissionProgress(missionId, attempt, 6)).toBe(label)
  })

  it.each([
    [{ kind: 'off-course' }, '코스를 벗어났습니다'],
    [{ kind: 'collision' }, '충돌로 속도가 줄었습니다'],
    [{ kind: 'respawn' }, '체크포인트로 복귀했습니다'],
  ] as const)('formats transient notice %o', (notice, label) => {
    expect(formatTransientNotice(notice)).toBe(label)
  })
})

describe('volcanic hazard warning formatting', () => {
  it('keeps telegraphs timed and active hazards urgent', () => {
    expect(
      formatHazardWarning({
        kind: 'rockfall',
        phase: 'telegraph',
        eventKey: 'rockfall:1',
        remainingMs: 1_240,
      }),
    ).toBe('낙석 주의 · 1.2초')
    expect(
      formatHazardWarning({
        kind: 'lava-wave',
        phase: 'active',
        eventKey: 'lava-wave:1',
        remainingMs: 900,
      }),
    ).toBe('용암 파도 · 회피!')
    expect(
      formatHazardAnnouncement({
        kind: 'lava-wave',
        phase: 'telegraph',
        eventKey: 'lava-wave:1',
        remainingMs: 1_200,
      }),
    ).toBe('용암 파도 접근 주의')
  })

  it('separates the visual countdown from one concise alert message', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const finished = createFinishedRaceHudView()
      hud.update({
        ...finished,
        phase: 'racing',
        finalElapsedMs: null,
        leagueResult: null,
        mission: {
          ...finished.mission,
          status: 'active',
          result: null,
        },
        hazardWarning: {
          kind: 'rockfall',
          phase: 'telegraph',
          eventKey: 'rockfall:8',
          remainingMs: 1_200,
        },
      })

      const root = hud.element as unknown as TestElement
      const visual = findByDataset(root, 'hazardWarning', 'true')
      const announcement = findByDataset(
        root,
        'hazardAnnouncement',
        'true',
      )
      expect(visual.attributes.get('aria-hidden')).toBe('true')
      expect(visual.attributes.get('aria-live')).toBeUndefined()
      expect(announcement.attributes.get('role')).toBe('alert')
      expect(announcement.attributes.get('aria-live')).toBeUndefined()
      expect(announcement.textContent).toBe('낙석 접근 주의')
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })
})

describe('audio setting formatting', () => {
  it('formats a clamped BGM volume percentage', () => {
    expect(formatMusicVolumePercent(0.35)).toBe('35%')
    expect(formatMusicVolumePercent(1.4)).toBe('100%')
    expect(formatMusicVolumePercent(Number.NaN)).toBe('35%')
  })
})

describe('first flight onboarding', () => {
  it('keeps keyboard and touch control hints compact and input-specific', () => {
    expect(getRaceOnboardingSteps('keyboard')).toEqual([
      '방향키 / WASD 비행',
      'Space 부스트',
      'Esc 일시정지',
    ])
    expect(getRaceOnboardingSteps('touch')).toEqual([
      '왼쪽 스틱으로 비행',
      '오른쪽 버튼으로 부스트',
    ])
  })

  it('shows touch-ready basic controls before the first countdown', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const finished = createFinishedRaceHudView()
      hud.update({
        ...finished,
        phase: 'ready',
        inputDevice: 'touch',
        finalElapsedMs: null,
        mission: {
          ...finished.mission,
          status: 'idle',
          result: null,
        },
      })

      const onboarding = findByDataset(
        hud.element as unknown as TestElement,
        'raceOnboarding',
        'true',
      )

      expect(onboarding.attributes.get('aria-label')).toBe('기본 조작')
      expect(onboarding.children.map((child) => child.textContent)).toEqual([
        '왼쪽 스틱으로 비행',
        '오른쪽 버튼으로 부스트',
      ])
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })
})

describe('Sky League HUD formatting', () => {
  it('uses accessible Korean medal and placement labels', () => {
    expect(formatLeagueMedal('gold')).toBe('금메달')
    expect(formatLeagueMedal('silver')).toBe('은메달')
    expect(formatLeagueMedal('bronze')).toBe('동메달')
    expect(formatLeagueMedal(null)).toBe('메달 없음')

    expect(
      formatLeaguePlacement({
        rank: 1,
        medal: 'gold',
        isNewBest: true,
        inserted: true,
      }),
    ).toBe('1위 · 금메달 · 새 최고 기록')
    expect(
      formatLeaguePlacement({
        rank: 4,
        medal: null,
        isNewBest: false,
        inserted: true,
      }),
    ).toBe('4위 · 메달 없음')
    expect(
      formatLeaguePlacement({
        rank: null,
        medal: null,
        isNewBest: false,
        inserted: false,
      }),
    ).toBe('10위 밖')
  })

  it('only rebuilds cached result and leaderboard DOM for a new signature', () => {
    let signature: string | null = null
    let rebuildCount = 0
    const rebuild = (): void => {
      rebuildCount += 1
    }

    signature = updateCachedDom(signature, 'race:1', rebuild)
    signature = updateCachedDom(signature, 'race:1', rebuild)
    signature = updateCachedDom(signature, 'race:2', rebuild)

    expect(signature).toBe('race:2')
    expect(rebuildCount).toBe(2)
  })

  it('keeps finished result nodes and retry focus stable across frame updates', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const view = createFinishedRaceHudView()

      hud.update(view)
      const result = findByClass(
        hud.element as unknown as TestElement,
        'race-hud__result',
      )
      const leaderboard = findByClass(
        hud.element as unknown as TestElement,
        'race-hud__leaderboard',
      )
      const retry = findByText(
        hud.element as unknown as TestElement,
        '재도전',
      )
      const firstResultNode = result.children[0]

      expect(result.attributes.get('role')).toBeUndefined()
      expect(result.attributes.get('aria-live')).toBe('polite')

      hud.update({ ...view, elapsedMs: 81_000 })

      expect(result.replaceChildrenCalls).toBe(1)
      expect(result.children[0]).toBe(firstResultNode)
      expect(leaderboard.replaceChildrenCalls).toBe(1)
      expect(retry.focusCalls).toBe(1)

      hud.update({
        ...view,
        skyLeague: {
          ...view.skyLeague,
          raceTop10Ms: [79_000, 80_000, 90_000],
        },
      })

      expect(result.replaceChildrenCalls).toBe(1)
      expect(leaderboard.replaceChildrenCalls).toBe(2)
      expect(retry.focusCalls).toBe(1)
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('shows the same ordered lock state in ready and Escape pause selectors', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const finished = createFinishedRaceHudView()
      const ready: RaceHudView = {
        ...finished,
        phase: 'ready',
        finalElapsedMs: null,
        mission: {
          ...finished.mission,
          selectedMissionId: 'first-skyknot',
          status: 'idle',
          result: null,
        },
        missionGrades: {},
      }

      hud.update(ready)
      const picker = findByClass(
        hud.element as unknown as TestElement,
        'race-hud__mission-picker',
      )
      const select = findByDataset(
        hud.element as unknown as TestElement,
        'missionSelect',
        'true',
      )

      expect(picker.hidden).toBe(false)
      expect(select.children).toHaveLength(6)
      expect(select.children.map((option) => option.value)).toEqual([
        'first-skyknot',
        'no-respawn',
        'time-trial',
        'clean-flight',
        'golden-knot',
        'heart-of-sun',
      ])
      expect(select.children[0]?.disabled).toBe(false)
      expect(select.children[1]?.disabled).toBe(true)
      expect(select.children[1]?.textContent).toContain('브론즈')

      hud.update({
        ...ready,
        phase: 'paused',
        pausedFrom: undefined,
        mission: {
          ...ready.mission,
          status: 'active',
        },
        missionGrades: { 'first-skyknot': 'bronze' },
      } as RaceHudView)

      expect(picker.hidden).toBe(false)
      expect(select.children[1]?.disabled).toBe(false)
      expect(select.children[2]?.disabled).toBe(true)
      expect(select.children[2]?.textContent).toContain('브론즈')
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('offers the next mission only after a successful non-final result', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const firstSuccess: RaceHudView = {
        ...createFinishedRaceHudView(),
        mission: {
          ...createFinishedRaceHudView().mission,
          selectedMissionId: 'first-skyknot',
        },
        missionGrades: { 'first-skyknot': 'gold' },
      }

      hud.update(firstSuccess)
      const next = findByText(
        hud.element as unknown as TestElement,
        '다음 도전',
      )
      expect(next.hidden).toBe(false)

      hud.update({
        ...firstSuccess,
        mission: {
          ...firstSuccess.mission,
          selectedMissionId: 'heart-of-sun',
        },
        missionGrades: {
          'first-skyknot': 'gold',
          'boost-mastery': 'gold',
          'no-respawn': 'gold',
          'time-trial': 'gold',
          'clean-flight': 'gold',
          'golden-knot': 'gold',
          'heart-of-sun': 'gold',
        },
      })

      expect(next.hidden).toBe(true)
      expect(
        findByClass(
          hud.element as unknown as TestElement,
          'race-hud__detail',
        ).textContent,
      ).toContain('모든 도전')
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('shows an accessible character workshop opener in ready and pause only', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      let openCalls = 0
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: () => {
          openCalls += 1
        },
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const finished = createFinishedRaceHudView()
      const ready: RaceHudView = {
        ...finished,
        phase: 'ready',
        finalElapsedMs: null,
        mission: {
          ...finished.mission,
          selectedMissionId: 'first-skyknot',
          status: 'idle',
          result: null,
        },
        missionGrades: {},
      }

      hud.update(ready)
      const opener = findByDataset(
        hud.element as unknown as TestElement,
        'characterWorkshopOpen',
        'true',
      )
      expect(opener.textContent).toBe('캐릭터 선택')
      expect(opener.attributes.get('aria-label')).toBe('캐릭터 선택')
      expect(opener.className).toContain('race-hud__character-workshop')
      expect(opener.hidden).toBe(false)
      opener.dispatch('click')
      expect(openCalls).toBe(1)

      hud.update({
        ...ready,
        phase: 'paused',
        mission: { ...ready.mission, status: 'active' },
      } as RaceHudView)
      expect(opener.hidden).toBe(false)

      hud.update(finished)
      expect(opener.hidden).toBe(true)
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('offers the opening story in ready and pause without replacing the pause flow', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      let openCalls = 0
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: () => {
          openCalls += 1
        },
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const finished = createFinishedRaceHudView()
      const ready: RaceHudView = {
        ...finished,
        phase: 'ready',
        finalElapsedMs: null,
        mission: {
          ...finished.mission,
          selectedMissionId: 'first-skyknot',
          status: 'idle',
          result: null,
        },
        missionGrades: {},
      }

      hud.update(ready)
      const root = hud.element as unknown as TestElement
      const opener = findByDataset(root, 'storyPrologueOpen', 'true')
      const liveDelta = findByDataset(root, 'raceDelta', 'true')

      const toggle = findByDataset(root, 'settingsToggle', 'true')
      const settings = findByClass(root, 'race-hud__settings')
      expect(settings.hidden).toBe(true)
      toggle.dispatch('click')
      expect(settings.hidden).toBe(false)
      expect(toggle.attributes.get('aria-expanded')).toBe('true')
      expect(opener.textContent).toBe('프롤로그')
      expect(opener.attributes.get('aria-label')).toBe(
        '프롤로그',
      )
      expect(opener.hidden).toBe(false)
      expect(liveDelta.textContent).toBe('비교 기록 없음')
      expect(liveDelta.attributes.get('aria-label')).toBe(
        '최고 기록과의 차이',
      )
      opener.dispatch('click')
      expect(openCalls).toBe(1)

      hud.update({
        ...ready,
        phase: 'paused',
        mission: { ...ready.mission, status: 'active' },
      } as RaceHudView)
      expect(opener.hidden).toBe(false)
      expect(settings.hidden).toBe(true)
      expect(findByText(root, '계속하기').hidden).toBe(false)
      expect(findByText(root, '레이스 변경')).toBeDefined()

      hud.update(finished)
      expect(opener.hidden).toBe(true)
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('spells out ready controls and temporarily swaps mission progress for recovery notices', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const base = createFinishedRaceHudView()
      const ready: RaceHudView = {
        ...base,
        phase: 'ready',
        finalElapsedMs: null,
        inputDevice: 'keyboard',
        mission: {
          ...base.mission,
          selectedMissionId: 'first-skyknot',
          status: 'idle',
          result: null,
        },
        missionGrades: {},
      }

      hud.update(ready)
      const root = hud.element as unknown as TestElement
      const detail = findByClass(root, 'race-hud__detail')
      const tracker = findByDataset(root, 'missionTracker', 'true')
      const trackerProgress = tracker.children[1]

      expect(detail.hidden).toBe(true)

      hud.update({
        ...ready,
        inputDevice: 'touch',
      })
      expect(findByDataset(root, 'raceOnboarding', 'true').dataset.device).toBe('touch')

      const racing: RaceHudView = {
        ...ready,
        phase: 'racing',
        inputDevice: 'keyboard',
        nextCheckpointIndex: 4,
        mission: {
          ...ready.mission,
          status: 'active',
          attempt: {
            ...ready.mission.attempt,
            elapsedMs: 80_000,
            nextCheckpointIndex: 4,
          },
        },
      }
      hud.update({
        ...racing,
        transientNotice: { kind: 'respawn' },
      })
      expect(tracker.hidden).toBe(false)
      expect(trackerProgress.textContent).toBe('체크포인트로 복귀했습니다')

      hud.update(racing)
      expect(trackerProgress.textContent).toBe('체크포인트 4/6 · 1:20.000')
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })

  it('measures visible HUD and control occluders once per stable layout', () => {
    const previousDocument = Object.getOwnPropertyDescriptor(
      globalThis,
      'document',
    )
    Object.defineProperty(globalThis, 'document', {
      configurable: true,
      value: {
        createElement: () => new TestElement(),
      } as unknown as Document,
    })

    try {
      const host = new TestElement()
      const noop = (): void => {}
      const hud = createRaceHud(host as unknown as HTMLElement, {
        start: noop,
        startExplore: noop,
        selectMission: noop,
        returnToMissionSelection: noop,
        resume: noop,
        restart: noop,
        respawn: noop,
        retry: noop,
        nextMission: noop,
        openCharacterWorkshop: noop,
        openStoryPrologue: noop,
        toggleMute: noop,
        setMusicVolume: noop,
        setQuality: noop,
      })
      const base = createFinishedRaceHudView()
      const view: RaceHudView = {
        ...base,
        phase: 'racing',
        finalElapsedMs: null,
        leagueResult: null,
        mission: {
          ...base.mission,
          selectedMissionId: 'first-skyknot',
          status: 'active',
          result: null,
        },
        missionGrades: {},
      }
      hud.update(view)

      const root = hud.element as unknown as TestElement
      const status = findByClass(root, 'race-hud__status')
      const tracker = findByDataset(root, 'missionTracker', 'true')
      status.children[0]!.bounds = { left: 16, top: 16, width: 148, height: 54 }
      status.children[1]!.bounds = { left: 680, top: 16, width: 148, height: 54 }
      tracker.bounds = { left: 18, top: 92, width: 208, height: 52 }

      const boost = new TestElement()
      boost.className = 'boost-gauge'
      boost.bounds = { left: 710, top: 272, width: 112, height: 52 }
      const touchRoot = new TestElement()
      touchRoot.dataset.touchControls = 'true'
      const pause = new TestElement()
      pause.dataset.touchControl = 'true'
      pause.bounds = { left: 780, top: 78, width: 48, height: 48 }
      touchRoot.append(pause)

      const firstRects = hud.measureGateIndicatorAvoidanceRects(
        { width: 844, height: 390 },
        [boost as unknown as HTMLElement, touchRoot as unknown as HTMLElement],
      )

      expect(firstRects).toEqual([
        { left: 16, top: 16, width: 148, height: 54 },
        { left: 680, top: 16, width: 148, height: 54 },
        { left: 18, top: 92, width: 208, height: 52 },
        { left: 710, top: 272, width: 112, height: 52 },
        { left: 780, top: 78, width: 48, height: 48 },
      ])
      expect(
        hud.measureGateIndicatorAvoidanceRects(
          { width: 844, height: 390 },
          [boost as unknown as HTMLElement, touchRoot as unknown as HTMLElement],
        ),
      ).toBe(firstRects)

      hud.update({
        ...view,
        transientNotice: { kind: 'respawn' },
      })

      expect(
        hud.measureGateIndicatorAvoidanceRects(
          { width: 844, height: 390 },
          [boost as unknown as HTMLElement, touchRoot as unknown as HTMLElement],
        ),
      ).not.toBe(firstRects)
    } finally {
      if (previousDocument === undefined) {
        Reflect.deleteProperty(globalThis, 'document')
      } else {
        Object.defineProperty(globalThis, 'document', previousDocument)
      }
    }
  })
})
