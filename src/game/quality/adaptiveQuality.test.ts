import { describe, expect, it } from 'vitest'

import {
  ADAPTIVE_COOLDOWN_SECONDS,
  ADAPTIVE_LOW_FPS_THRESHOLD,
  ADAPTIVE_SEVERE_FPS_THRESHOLD,
  ADAPTIVE_WARMUP_SECONDS,
  ADAPTIVE_WINDOW_SECONDS,
  ADAPTIVE_WINDOWS_REQUIRED,
  applyAdaptiveQuality,
  createAdaptiveQualityState,
  stepAdaptiveQuality,
  type AdaptiveQualityState,
} from './adaptiveQuality'
import { resolveRenderQuality } from './qualityPolicy'

function advanceFrames(
  initial: AdaptiveQualityState,
  seconds: number,
  fps: number,
  options: {
    preference?: 'auto' | 'high' | 'low'
    baseTier?: 'high' | 'low'
    active?: boolean
  } = {},
): AdaptiveQualityState {
  const preference = options.preference ?? 'auto'
  const baseTier = options.baseTier ?? 'high'
  const active = options.active ?? true
  const dt = 1 / fps
  const totalFrames = Math.ceil(seconds * fps)
  let state = initial
  for (let i = 0; i < totalFrames; i += 1) {
    state = stepAdaptiveQuality(state, {
      frameDeltaSeconds: dt,
      preference,
      baseTier,
      active,
    }).state
  }
  return state
}

describe('adaptive runtime quality policy', () => {
  it('stays at step 0 during warmup even when frame rate is low', () => {
    const initial = createAdaptiveQualityState()
    const duringWarmup = advanceFrames(initial, ADAPTIVE_WARMUP_SECONDS - 0.1, 15, {
      baseTier: 'high',
    })

    expect(duringWarmup.step).toBe(0)
  })

  it('never downgrades when user manually pinned high or low quality', () => {
    const initial = createAdaptiveQualityState()
    const pinnedHigh = advanceFrames(initial, 12, 18, {
      preference: 'high',
      baseTier: 'high',
    })
    const pinnedLow = advanceFrames(initial, 12, 12, {
      preference: 'low',
      baseTier: 'low',
    })

    expect(pinnedHigh.step).toBe(0)
    expect(pinnedLow.step).toBe(0)
  })

  it('ignores inactive frames and large tab-switch delta spikes', () => {
    let state = advanceFrames(createAdaptiveQualityState(), ADAPTIVE_WARMUP_SECONDS + 0.2, 60)

    // Paused / hidden frames must not trigger downgrade.
    state = advanceFrames(state, 6, 10, { active: false })
    expect(state.step).toBe(0)

    // Tab-switch / GC spike (> 0.25s) must be skipped instead of poisoning FPS.
    for (let i = 0; i < 10; i += 1) {
      state = stepAdaptiveQuality(state, {
        frameDeltaSeconds: 0.6,
        preference: 'auto',
        baseTier: 'high',
        active: true,
      }).state
    }
    expect(state.step).toBe(0)
  })

  it('downgrades auto high to step 1 (low tier) after sustained low FPS past warmup', () => {
    let state = advanceFrames(createAdaptiveQualityState(), ADAPTIVE_WARMUP_SECONDS + 0.1, 60, {
      baseTier: 'high',
    })
    expect(state.step).toBe(0)

    // A brief 1-window dip must not downgrade yet.
    state = advanceFrames(state, ADAPTIVE_WINDOW_SECONDS + 0.05, ADAPTIVE_LOW_FPS_THRESHOLD - 6, {
      baseTier: 'high',
    })
    expect(state.step).toBe(0)

    // Recovery resets the consecutive slow counter.
    state = advanceFrames(state, ADAPTIVE_WINDOW_SECONDS + 0.05, 55, {
      baseTier: 'high',
    })
    expect(state.consecutiveSlowWindows).toBe(0)

    // Sustained low FPS across required windows triggers step 1.
    state = advanceFrames(
      state,
      ADAPTIVE_WINDOW_SECONDS * ADAPTIVE_WINDOWS_REQUIRED + 0.15,
      ADAPTIVE_LOW_FPS_THRESHOLD - 8,
      { baseTier: 'high' },
    )
    expect(state.step).toBe(1)
  })

  it('respects cooldown and steps down to DPR scaling (step 2) when low tier remains severely slow', () => {
    // Start already on mobile auto-low (baseTier: 'low')
    let state = advanceFrames(createAdaptiveQualityState(), ADAPTIVE_WARMUP_SECONDS + 0.1, 35, {
      baseTier: 'low',
    })
    expect(state.step).toBe(0)

    // Sustained severe FPS drop on mobile low triggers step 1 (DPR reduction to 0.85)
    state = advanceFrames(
      state,
      ADAPTIVE_WINDOW_SECONDS * ADAPTIVE_WINDOWS_REQUIRED + 0.15,
      ADAPTIVE_SEVERE_FPS_THRESHOLD - 6,
      { baseTier: 'low' },
    )
    expect(state.step).toBe(1)

    // During cooldown, no second downgrade happens yet.
    const duringCooldown = advanceFrames(state, ADAPTIVE_COOLDOWN_SECONDS - 0.5, 14, {
      baseTier: 'low',
    })
    expect(duringCooldown.step).toBe(1)

    // After cooldown + sustained severe low FPS, steps down to step 2 (DPR floor 0.75).
    const afterCooldown = advanceFrames(
      duringCooldown,
      0.6 + ADAPTIVE_WINDOW_SECONDS * ADAPTIVE_WINDOWS_REQUIRED + 0.2,
      14,
      { baseTier: 'low' },
    )
    expect(afterCooldown.step).toBe(2)
  })

  it('applies adaptive steps cleanly to RenderQualityBudget without breaking static defaults', () => {
    const desktopHigh = resolveRenderQuality({
      preference: 'auto',
      coarsePointer: false,
      viewportWidth: 1_440,
      devicePixelRatio: 2,
      deviceMemoryGb: 8,
      hardwareConcurrency: 8,
    })
    const mobileLow = resolveRenderQuality({
      preference: 'auto',
      coarsePointer: true,
      viewportWidth: 390,
      devicePixelRatio: 2,
      deviceMemoryGb: 4,
      hardwareConcurrency: 4,
    })

    // Step 0 leaves budgets untouched.
    expect(applyAdaptiveQuality(desktopHigh, 0)).toEqual(desktopHigh)
    expect(applyAdaptiveQuality(mobileLow, 0)).toEqual(mobileLow)

    // Desktop high -> step 1 drops to low tier (shadows off, dpr capped at 1.25).
    const desktopStep1 = applyAdaptiveQuality(desktopHigh, 1)
    expect(desktopStep1.tier).toBe('low')
    expect(desktopStep1.shadows).toBe(false)
    expect(desktopStep1.shadowMapSize).toBe(0)
    expect(desktopStep1.cloudDeckCount).toBe(0)
    expect(desktopStep1.speedStreakCount).toBe(0)
    expect(desktopStep1.pixelRatio).toBeLessThanOrEqual(1.25)

    // Desktop high -> step 2 drops further to low tier with reduced DPR (<= 0.85).
    const desktopStep2 = applyAdaptiveQuality(desktopHigh, 2)
    expect(desktopStep2.tier).toBe('low')
    expect(desktopStep2.pixelRatio).toBeLessThanOrEqual(0.85)

    // Mobile low -> step 1 lowers pixelRatio to <= 0.85; step 2 lowers to 0.75 floor.
    const mobileStep1 = applyAdaptiveQuality(mobileLow, 1)
    expect(mobileStep1.tier).toBe('low')
    expect(mobileStep1.pixelRatio).toBeCloseTo(0.85)

    const mobileStep2 = applyAdaptiveQuality(mobileLow, 2)
    expect(mobileStep2.tier).toBe('low')
    expect(mobileStep2.pixelRatio).toBeCloseTo(0.75)

    // Never upscales a device whose native pixelRatio is already below the step cap.
    const lowDprMobile = resolveRenderQuality({
      preference: 'auto',
      coarsePointer: true,
      viewportWidth: 390,
      devicePixelRatio: 0.7,
    })
    expect(applyAdaptiveQuality(lowDprMobile, 2).pixelRatio).toBeCloseTo(0.7)
  })
})
