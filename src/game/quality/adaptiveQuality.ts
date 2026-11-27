import type { QualityPreference } from '../persistence/records'
import type { RenderQualityBudget, RenderQualityTier } from './qualityPolicy'

export const ADAPTIVE_WARMUP_SECONDS = 3.0
export const ADAPTIVE_COOLDOWN_SECONDS = 5.0
export const ADAPTIVE_WINDOW_SECONDS = 1.0
export const ADAPTIVE_WINDOWS_REQUIRED = 3
export const ADAPTIVE_MAX_FRAME_DELTA_SECONDS = 0.25
export const ADAPTIVE_LOW_FPS_THRESHOLD = 32
export const ADAPTIVE_SEVERE_FPS_THRESHOLD = 24
export const ADAPTIVE_REDUCED_DPR_CAP = 0.85
export const ADAPTIVE_FLOOR_DPR_CAP = 0.75

export type AdaptiveQualityStep = 0 | 1 | 2

export interface AdaptiveQualityState {
  readonly step: AdaptiveQualityStep
  readonly warmupElapsedSeconds: number
  readonly cooldownRemainingSeconds: number
  readonly windowSeconds: number
  readonly windowFrames: number
  readonly consecutiveSlowWindows: number
  readonly lastMeasuredFps: number | null
}

export interface AdaptiveQualityInput {
  readonly frameDeltaSeconds: number
  readonly preference: QualityPreference
  readonly baseTier: RenderQualityTier
  readonly active: boolean
}

export interface AdaptiveQualityStepResult {
  readonly state: AdaptiveQualityState
  readonly changed: boolean
}

const LOW_TIER_OVERRIDES = {
  tier: 'low' as const,
  dprCap: 1.25,
  cloudCount: 24,
  boostRingCount: 1,
  shadows: false,
  shadowMapSize: 0,
  cloudWispCount: 12,
  cloudDeckCount: 0,
  speedStreakCount: 0,
}

export function createAdaptiveQualityState(): AdaptiveQualityState {
  return {
    step: 0,
    warmupElapsedSeconds: 0,
    cooldownRemainingSeconds: 0,
    windowSeconds: 0,
    windowFrames: 0,
    consecutiveSlowWindows: 0,
    lastMeasuredFps: null,
  }
}

export function stepAdaptiveQuality(
  state: AdaptiveQualityState,
  input: AdaptiveQualityInput,
): AdaptiveQualityStepResult {
  if (input.preference !== 'auto') {
    if (state.step !== 0) {
      return { state: createAdaptiveQualityState(), changed: true }
    }
    if (
      state.windowSeconds !== 0 ||
      state.windowFrames !== 0 ||
      state.consecutiveSlowWindows !== 0
    ) {
      return {
        state: {
          ...state,
          windowSeconds: 0,
          windowFrames: 0,
          consecutiveSlowWindows: 0,
        },
        changed: false,
      }
    }
    return { state, changed: false }
  }

  if (!input.active) {
    if (
      state.windowSeconds !== 0 ||
      state.windowFrames !== 0 ||
      state.consecutiveSlowWindows !== 0
    ) {
      return {
        state: {
          ...state,
          windowSeconds: 0,
          windowFrames: 0,
          consecutiveSlowWindows: 0,
        },
        changed: false,
      }
    }
    return { state, changed: false }
  }

  const dt = input.frameDeltaSeconds
  if (
    !Number.isFinite(dt) ||
    dt <= 0 ||
    dt > ADAPTIVE_MAX_FRAME_DELTA_SECONDS
  ) {
    return { state, changed: false }
  }

  if (state.warmupElapsedSeconds < ADAPTIVE_WARMUP_SECONDS) {
    return {
      state: {
        ...state,
        warmupElapsedSeconds: Math.min(
          ADAPTIVE_WARMUP_SECONDS,
          state.warmupElapsedSeconds + dt,
        ),
      },
      changed: false,
    }
  }

  if (state.cooldownRemainingSeconds > 0) {
    return {
      state: {
        ...state,
        cooldownRemainingSeconds: Math.max(
          0,
          state.cooldownRemainingSeconds - dt,
        ),
        windowSeconds: 0,
        windowFrames: 0,
        consecutiveSlowWindows: 0,
      },
      changed: false,
    }
  }

  if (state.step >= 2) {
    return { state, changed: false }
  }

  const windowSeconds = state.windowSeconds + dt
  const windowFrames = state.windowFrames + 1

  if (windowSeconds < ADAPTIVE_WINDOW_SECONDS) {
    return {
      state: {
        ...state,
        windowSeconds,
        windowFrames,
      },
      changed: false,
    }
  }

  const fps = windowFrames / windowSeconds
  const threshold =
    input.baseTier === 'high' && state.step === 0
      ? ADAPTIVE_LOW_FPS_THRESHOLD
      : ADAPTIVE_SEVERE_FPS_THRESHOLD

  if (fps < threshold) {
    const consecutiveSlowWindows = state.consecutiveSlowWindows + 1
    if (consecutiveSlowWindows >= ADAPTIVE_WINDOWS_REQUIRED) {
      const nextStep = Math.min(2, state.step + 1) as AdaptiveQualityStep
      return {
        state: {
          ...state,
          step: nextStep,
          cooldownRemainingSeconds: ADAPTIVE_COOLDOWN_SECONDS,
          windowSeconds: 0,
          windowFrames: 0,
          consecutiveSlowWindows: 0,
          lastMeasuredFps: fps,
        },
        changed: nextStep !== state.step,
      }
    }
    return {
      state: {
        ...state,
        windowSeconds: 0,
        windowFrames: 0,
        consecutiveSlowWindows,
        lastMeasuredFps: fps,
      },
      changed: false,
    }
  }

  return {
    state: {
      ...state,
      windowSeconds: 0,
      windowFrames: 0,
      consecutiveSlowWindows: 0,
      lastMeasuredFps: fps,
    },
    changed: false,
  }
}

export function applyAdaptiveQuality(
  baseBudget: RenderQualityBudget,
  step: AdaptiveQualityStep,
): RenderQualityBudget {
  if (step === 0) {
    return baseBudget
  }

  if (baseBudget.tier === 'high') {
    const dprCap =
      step === 1 ? LOW_TIER_OVERRIDES.dprCap : ADAPTIVE_REDUCED_DPR_CAP
    return {
      ...LOW_TIER_OVERRIDES,
      dprCap,
      pixelRatio: Math.min(baseBudget.pixelRatio, dprCap),
    }
  }

  const dprCap = Math.min(
    baseBudget.dprCap,
    step === 1 ? ADAPTIVE_REDUCED_DPR_CAP : ADAPTIVE_FLOOR_DPR_CAP,
  )
  return {
    ...baseBudget,
    dprCap,
    pixelRatio: Math.min(baseBudget.pixelRatio, dprCap),
  }
}
