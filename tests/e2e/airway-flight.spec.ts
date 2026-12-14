import { expect, test, type Page } from '@playwright/test'
import { makePilot } from './waypointPilot'
import { mkdir, writeFile } from 'node:fs/promises'
import type { Vec3Value } from '../../src/game/flight/flightModel'
import { getAirwaySite } from '../../src/game/world/airwayAtlas'

const OUTPUT = 'artifacts/art-v2/browser/airway-flight'
const village = getAirwaySite('windmill-village')!
const viaduct = getAirwaySite('ribbon-viaduct')!
const raceArch = getAirwaySite('crown-race-arch')!
const clamp = (n: number) => Math.max(-1, Math.min(1, n))
const distance = (a: Vec3Value, b: Vec3Value) => Math.hypot(a.x - b.x, a.y - b.y, a.z - b.z)

async function observe(page: Page) {
  return page.evaluate(() => {
    const view = window.__DRAGON_RACE_TEST__!.snapshot()
    return {
      time: view.simulationSeconds, position: view.flight.position, heading: view.flight.headingRadians,
      mode: view.gameMode, movement: view.exploration.movement, visited: view.exploration.airway.visitedIds,
      phase: view.race.phase, lastHit: view.exploration.collision.lastObstacleId, input: view.activeInputDevice,
    }
  })
}

async function createFlightSampler(page: Page) {
  return page.evaluateHandle(() => {
    const gl = document.querySelector('canvas')!.getContext('webgl2')!
    const gpu = gl.getExtension('WEBGL_debug_renderer_info')
    const adapter = gpu ? gl.getParameter(gpu.UNMASKED_RENDERER_WEBGL) as string : null
    const intervals: number[] = []
    const samples: { time: number; drawCalls: number; triangles: number; qualityTier: string; pixelRatio: number }[] = []
    let previous: number | null = null
    let lastRenderSample = -Infinity
    let raf = 0
    function frame(time: number) {
      if (previous !== null) intervals.push(time - previous)
      previous = time
      if (time - lastRenderSample >= 1000) {
        const view = window.__DRAGON_RACE_TEST__!.snapshot()
        const { drawCalls, triangles, qualityTier, pixelRatio } = view.render
        samples.push({ time: view.simulationSeconds, drawCalls, triangles, qualityTier, pixelRatio })
        lastRenderSample = time
      }
      raf = requestAnimationFrame(frame)
    }
    return {
      start() {
        previous = null
        raf = requestAnimationFrame(frame)
      },
      stop() { cancelAnimationFrame(raf) },
      result() {
        const ordered = intervals.slice().sort((a, b) => a - b)
        const percentile = (fraction: number) => ordered[Math.ceil(fraction * ordered.length) - 1] ?? null
        const range = (values: number[]) => values.length ? [Math.min(...values), Math.max(...values)] : null
        return {
          adapter,
          viewport: [innerWidth, innerHeight],
          frames: intervals.length,
          measuredSeconds: intervals.reduce((total, dt) => total + dt, 0) / 1000,
          medianMs: percentile(.5),
          p95Ms: percentile(.95),
          triangles: range(samples.map(sample => sample.triangles)),
          drawCalls: range(samples.map(sample => sample.drawCalls)),
          samples,
        }
      },
    }
  })
}


test('flies from the village wharf through the aqueduct and returns from a physical race beacon', async ({ page }, info) => {
  test.skip(!['desktop', 'touch-portrait'].includes(info.project.name), 'Continuous journeys use native keyboard and portrait touch')
  test.setTimeout(200_000)
  const touch = info.project.name === 'touch-portrait'
  const pilot = makePilot(page, touch)
  const errors: string[] = []
  const log: { leg: string; state: Awaited<ReturnType<typeof observe>> }[] = []
  let sampler: Awaited<ReturnType<typeof createFlightSampler>> | undefined
  page.on('pageerror', e => errors.push(e.message))
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()) })
  await mkdir(OUTPUT, { recursive: true })
  async function fly(leg: string, point: Vec3Value, arrived: (state: Awaited<ReturnType<typeof observe>>) => boolean) {
    const started = Date.now()
    let lastLog = 0
    while (Date.now() - started < 70_000) {
      const state = await observe(page)
      if (Date.now() - lastLog > 1600) {
        log.push({ leg, state })
        lastLog = Date.now()
      }
      if (arrived(state)) {
        log.push({ leg, state })
        return state
      }
      const dx = point.x - state.position.x, dz = point.z - state.position.z
      const error = Math.atan2(dx, -dz) - state.heading
      const turn = Math.atan2(Math.sin(error), Math.cos(error))
      const pitch = Math.atan2(point.y - state.position.y, Math.max(9, Math.min(48, Math.hypot(dx, dz))))
      await pilot.command(clamp(turn * 1.5), clamp(pitch / .38), Math.abs(turn) > .96)
      await page.waitForTimeout(78)
    }
    throw Error('Flight stalled on ' + leg + ': ' + JSON.stringify(await observe(page)))
  }
  try {
    await page.goto('/?mode=explore&launch=windmill-village')
    const takeoff = page.getByRole('button', { name: '이륙', exact: true })
    await expect(takeoff).toBeVisible()
    await expect.poll(async () => (await observe(page)).movement).toBe('landed')
    expect((await observe(page)).visited).toEqual([])
    if (touch) await takeoff.tap()
    else { await page.locator('canvas').focus(); await page.keyboard.press('KeyE') }
    await expect.poll(async () => (await observe(page)).movement).toBe('airborne')
    sampler = await createFlightSampler(page)
    await sampler.evaluate(monitor => monitor.start())
    await fly('우물 광장', village.position, s => s.visited.includes(village.id))
    const terrace = { x: 545, y: 36, z: -596 }
    await fly('마을 동쪽 언덕', terrace, s => distance(s.position, terrace) < 9)
    await sampler.evaluate(monitor => monitor.stop())
    await pilot.command(0, 0, false)
    await page.screenshot({ path: OUTPUT + '/' + info.project.name + '-east-terrace.jpg', quality: 90 })
    await sampler.evaluate(monitor => monitor.start())
    const next = await fly('수로교', viaduct.position, s => s.visited.includes(viaduct.id))
    expect(next.input).toBe(touch ? 'touch' : 'keyboard')
    await pilot.release()
    if (touch) await sampler.evaluate(monitor => monitor.stop())
    if (!touch) {
      // Exit the masonry before banking back, then descend on the open north approach.
      for (const [name, point] of [
        ['수로교 동쪽', { x: 622, y: 41, z: -593 }],
        ['구름 항로', { x: 549, y: 58, z: -465 }],
        ['축제섬 북쪽', { x: 34, y: 26, z: -112 }],
      ] as const) await fly(name, point, s => distance(s.position, point) < 14)
      const beacon = await fly('왕관 아치', raceArch.position, s => s.visited.includes(raceArch.id))
      await sampler.evaluate(monitor => monitor.stop())
      await pilot.release()
      await page.keyboard.press('KeyE')
      await expect.poll(async () => (await observe(page)).mode).toBe('race')
      await expect.poll(async () => (await observe(page)).phase, { timeout: 12_000 }).toBe('racing')
      await page.keyboard.press('Escape')
      await expect.poll(async () => (await observe(page)).phase).toBe('paused')
      await page.getByRole('button', { name: '자유 비행으로' }).click()
      await expect.poll(async () => (await observe(page)).mode).toBe('explore')
      const returned = await observe(page)
      expect(distance(returned.position, beacon.position)).toBeLessThan(12)
      expect(returned.visited).toEqual(expect.arrayContaining([village.id, viaduct.id, raceArch.id]))
      log.push({ leg: '레이스에서 복귀', state: returned })
    }
    expect(errors).toEqual([])
  } finally {
    await pilot.release()
    const frames = await sampler?.evaluate(monitor => {
      monitor.stop()
      return monitor.result()
    })
    await sampler?.dispose()
    await writeFile(OUTPUT + '/' + info.project.name + '.json', JSON.stringify({ touch, log, errors, frames }, null, 2))
  }
})
