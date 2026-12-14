import { describe, expect, it } from 'vitest'

import {
  createDragonPoseState,
  didWingDownstrokeStart,
  stepDragonPose,
} from './dragonPose'

describe('procedural dragon pose', () => {
  it.each([-1, 1])('commits the torso to a turn and unwinds behind the shoulders (%i)', sign => {
    const input = {
      activeFlight: true, bankRadians: sign * Math.PI / 6, pitchRadians: 0,
      isBoosting: false, collisionFeedbackSeconds: 0, animationSeconds: 3,
    }
    let pose = createDragonPoseState()
    for (let i = 0; i < 12; i++) pose = stepDragonPose(pose, input, 1 / 60)
    expect(sign * pose.shoulderBankRadians).toBeGreaterThan(.95)
    expect(sign * pose.bodyBankRadians).toBeGreaterThan(.78)
    expect(sign * pose.bodyBankRadians).toBeLessThan(sign * pose.shoulderBankRadians)
    expect(sign * pose.headYawRadians).toBeGreaterThan(.07)
    const released = stepDragonPose(pose, {...input, bankRadians: 0}, 1 / 60)
    expect(released.shoulderBankRadians).toBe(0)
    expect(sign * released.bodyBankRadians).toBeGreaterThan(.5)
    const calm = stepDragonPose(pose, {...input, reducedMotion: true}, 1 / 60)
    expect(Math.abs(calm.shoulderBankRadians)).toBeLessThan(.65)
  })

  it('alternates three strong working strokes with a sustained quiet glide', () => {
    let state = createDragonPoseState()
    let strokes = 0, peak = 0, quietMotion = 0, flex = 0, tailMotion = 0
    for (let frame = 1; frame <= 324; frame++) {
      const seconds = frame / 60
      const next = stepDragonPose(state, {
        bankRadians: 0, pitchRadians: 0, isBoosting: false, collisionFeedbackSeconds: 0,
        activeFlight: true, animationSeconds: seconds,
      }, 1 / 60)
      if (didWingDownstrokeStart(state.wingFlapRadians, next.wingFlapRadians)) strokes++
      peak = Math.max(peak, next.wingFlapRadians)
      flex = Math.max(flex, Math.abs(next.flightArticulation?.wristFlex ?? 0))
      if (seconds > 2.35 && seconds < 4.25) {
        quietMotion = Math.max(quietMotion, Math.abs(next.wingFlapRadians + .075))
        tailMotion = Math.max(tailMotion, Math.abs(next.tailYawRadians[4]))
      }
      state = next
    }
    expect(strokes).toBe(3)
    expect(peak).toBeGreaterThan(.88)
    expect(flex).toBeGreaterThan(.55)
    expect(quietMotion).toBeGreaterThan(.025)
    expect(quietMotion).toBeLessThan(.06)
    expect(tailMotion).toBeGreaterThan(.02)
  })

  it('lets the shoulders lead while body and tail follow progressively later', () => {
    const pose = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0.5,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0,
      },
      1 / 60,
    )

    expect(pose.shoulderBankRadians).toBe(0.5)
    expect(pose.bodyBankRadians).toBeGreaterThan(0)
    expect(pose.bodyBankRadians).toBeLessThan(0.5)
    expect(Math.abs(pose.tailYawRadians[0] ?? 0)).toBeGreaterThan(
      Math.abs(pose.tailYawRadians[4] ?? 0),
    )
  })

  it('folds the wings farther during boost than normal flight', () => {
    const normal = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0,
      },
      0.1,
    )
    const boostStart = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0,
      },
      0.1,
    )
    const boosting = stepDragonPose(
      boostStart,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: true,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0.1,
      },
      0.1,
    )

    expect(boosting.wingFoldRadians).toBeGreaterThan(
      normal.wingFoldRadians,
    )
    const boostPulse = stepDragonPose(
      boosting,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: true,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0.116,
      },
      0.016,
    )

    expect(boosting.wingMode).toBe('boost')
    expect(boostPulse.boostLaunchRadians).toBeGreaterThan(0)
  })

  it('resolves climb, dive, cruise, and glide without changing flight physics', () => {
    const input = {
      bankRadians: 0,
      pitchRadians: 0,
      isBoosting: false,
      collisionFeedbackSeconds: 0,
      animationSeconds: 0,
    }

    expect(stepDragonPose(createDragonPoseState(), input, 1 / 60).wingMode).toBe(
      'glide',
    )
    expect(
      stepDragonPose(
        createDragonPoseState(),
        { ...input, bankRadians: 0.2 },
        1 / 60,
      ).wingMode,
    ).toBe('cruise')
    expect(
      stepDragonPose(
        createDragonPoseState(),
        { ...input, pitchRadians: 0.2 },
        1 / 60,
      ).wingMode,
    ).toBe('climb')
    expect(
      stepDragonPose(
        createDragonPoseState(),
        { ...input, pitchRadians: -0.2 },
        1 / 60,
      ).wingMode,
    ).toBe('dive')
  })

  it('keeps the body and tail behind a sudden pitch change', () => {
    const pose = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0.6,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0,
      },
      1 / 60,
    )

    expect(pose.bodyPitchRadians ?? 0).toBeGreaterThan(0)
    expect(pose.headPitchRadians).toBeGreaterThan(pose.bodyPitchRadians ?? 0)
    expect(Math.abs(pose.tailPitchRadians?.[0] ?? 0)).toBeGreaterThan(
      Math.abs(pose.tailPitchRadians?.[4] ?? 0),
    )
  })

  it('gives each motion profile a distinct flap rhythm', () => {
    const input = {
      bankRadians: 0,
      pitchRadians: 0,
      isBoosting: false,
      collisionFeedbackSeconds: 0,
      animationSeconds: 0.19,
    }
    const values = new Set(
      (['dragon', 'avian', 'feline'] as const).map(
        (motionProfile) =>
          stepDragonPose(
            createDragonPoseState(),
            { ...input, motionProfile },
            1 / 60,
          ).wingFlapRadians,
      ),
    )

    expect(values.size).toBe(3)
  })

  it('labels glide, cruise, climb, dive, and boost wing states from visual flight input', () => {
    const glide = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )
    const cruise = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0.2,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )
    const climb = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0.2,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )
    const dive = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: -0.2,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )
    const boost = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: true,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )

    expect(glide.wingMode).toBe('glide')
    expect(cruise.wingMode).toBe('cruise')
    expect(climb.wingMode).toBe('climb')
    expect(dive.wingMode).toBe('dive')
    expect(boost.wingMode).toBe('boost')
  })

  it('adds one bounded boost downstroke without restarting it while boost is held', () => {
    let pose = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: true,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0,
      },
      1 / 60,
    )

    expect(pose.boostLaunchRadians).toBeGreaterThan(0)
    for (let index = 1; index <= 20; index += 1) {
      pose = stepDragonPose(
        pose,
        {
          bankRadians: 0,
          pitchRadians: 0,
          isBoosting: true,
          collisionFeedbackSeconds: 0,
          animationSeconds: index / 60,
        },
        1 / 60,
      )
    }

    expect(pose.boostLaunchRadians).toBe(0)
    expect(pose.wingMode).toBe('boost')
  })

  it('gives each guardian a deterministic but visibly distinct motion rhythm', () => {
    const input = {
      bankRadians: 0.34,
      pitchRadians: 0.24,
      isBoosting: false,
      collisionFeedbackSeconds: 0,
      animationSeconds: 0.31,
    }
    const dragon = stepDragonPose(
      createDragonPoseState(),
      { ...input, motionProfile: 'dragon' },
      1 / 60,
    )
    const phoenix = stepDragonPose(
      createDragonPoseState(),
      { ...input, motionProfile: 'avian' },
      1 / 60,
    )
    const tiger = stepDragonPose(
      createDragonPoseState(),
      { ...input, motionProfile: 'feline' },
      1 / 60,
    )
    const repeatPhoenix = stepDragonPose(
      createDragonPoseState(),
      { ...input, motionProfile: 'avian' },
      1 / 60,
    )

    expect(phoenix.wingFlapRadians).not.toBeCloseTo(
      dragon.wingFlapRadians,
      6,
    )
    expect(tiger.tailYawRadians[0]).not.toBeCloseTo(
      dragon.tailYawRadians[0] ?? 0,
      6,
    )
    expect(phoenix.bodyPitchRadians).not.toBeCloseTo(
      tiger.bodyPitchRadians,
      6,
    )
    expect(repeatPhoenix).toEqual(phoenix)
  })

  it('keeps the same guardian pose across host frame cadences when simulation steps match', () => {
    const simulate = (hostDeltas: readonly number[]) => {
      const fixedDt = 1 / 60
      let accumulator = 0
      let animationSeconds = 0
      let stepCount = 0
      let hostIndex = 0
      let pose = createDragonPoseState()

      while (stepCount < 180) {
        accumulator += hostDeltas[hostIndex % hostDeltas.length] ?? fixedDt
        hostIndex += 1
        while (accumulator >= fixedDt && stepCount < 180) {
          animationSeconds += fixedDt
          pose = stepDragonPose(
            pose,
            {
              bankRadians: stepCount < 60 ? 0.32 : -0.24,
              pitchRadians: stepCount < 120 ? 0.2 : -0.18,
              isBoosting: stepCount >= 60 && stepCount < 96,
              collisionFeedbackSeconds:
                stepCount >= 130 && stepCount < 145 ? 0.25 : 0,
              animationSeconds,
              motionProfile: 'avian',
            },
            fixedDt,
          )
          accumulator -= fixedDt
          stepCount += 1
        }
      }

      return pose
    }

    const baseline = simulate([1 / 60])

    expect(simulate([1 / 30])).toEqual(baseline)
    expect(simulate([1 / 120])).toEqual(baseline)
    expect(simulate([1 / 20, 1 / 120, 1 / 45, 1 / 90])).toEqual(baseline)
  })

  it('reports one downstroke when the rendered wing crosses downward', () => {
    const before = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0.44,
      },
      1 / 60,
    )
    const after = stepDragonPose(
      before,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 0.46,
      },
      1 / 60,
    )

    expect(before.wingFlapRadians).toBeLessThanOrEqual(0)
    expect(after.wingFlapRadians).toBeGreaterThan(0)
    expect(
      didWingDownstrokeStart(
        before.wingFlapRadians,
        after.wingFlapRadians,
      ),
    ).toBe(true)
    expect(
      didWingDownstrokeStart(
        after.wingFlapRadians,
        after.wingFlapRadians,
      ),
    ).toBe(false)
  })

  it('adds a short recoil posture while collision feedback is active', () => {
    const hit = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0.25,
        animationSeconds: 0,
      },
      1 / 60,
    )
    const recovered = stepDragonPose(
      hit,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1,
    )

    expect(hit.recoilRadians).toBeLessThan(0)
    expect(Math.abs(recovered.recoilRadians)).toBeLessThan(
      Math.abs(hit.recoilRadians),
    )
  })

  it('adds bounded breathing and a deterministic short blink', () => {
    const neutral = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )
    const blinking = stepDragonPose(
      neutral,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 3.76,
      },
      1 / 60,
    )

    expect(neutral.breathScale).toBeGreaterThanOrEqual(0.99)
    expect(neutral.breathScale).toBeLessThanOrEqual(1.01)
    expect(neutral.blinkAmount).toBe(0)
    expect(blinking.blinkAmount).toBeGreaterThan(0.9)
  })

  it('opens the jaw during boost and squints on collision', () => {
    const boosting = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0.2,
        isBoosting: true,
        collisionFeedbackSeconds: 0,
        animationSeconds: 2,
      },
      0.25,
    )
    const hit = stepDragonPose(
      boosting,
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0.25,
        animationSeconds: 2.25,
      },
      0.1,
    )

    expect(boosting.jawOpenRadians).toBeGreaterThan(0.04)
    expect(boosting.blinkAmount).toBeGreaterThan(0)
    expect(hit.blinkAmount).toBeGreaterThan(0.9)
  })

  it('does not advance character expression when paused', () => {
    const state = stepDragonPose(
      createDragonPoseState(),
      {
        bankRadians: 0,
        pitchRadians: 0,
        isBoosting: false,
        collisionFeedbackSeconds: 0,
        animationSeconds: 1,
      },
      1 / 60,
    )

    expect(
      stepDragonPose(
        state,
        {
          bankRadians: 0,
          pitchRadians: 0,
          isBoosting: false,
          collisionFeedbackSeconds: 0,
          animationSeconds: 3.76,
        },
        0,
      ),
    ).toBe(state)
  })
})
