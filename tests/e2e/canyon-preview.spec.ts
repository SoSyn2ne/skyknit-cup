import { existsSync } from 'node:fs'
import { expect, test, type Page } from '@playwright/test'

type Bounds = { left: number; right: number; top: number; bottom: number }
type Projected = { center: { x: number; y: number }; bounds: Bounds }
type Snapshot = {
  status: string; time: number; duration: number; playing: boolean; triangles: number
  gate: Projected | null; dragon: Projected | null
  wingFlex: number[][]
}
declare global {
  interface Window {
    __CANYON_PREVIEW_TEST__?: {
      snapshot: () => Snapshot
      villageBounds: () => Array<{ name: string; bounds?: Bounds }>
    }
  }
}

test.skip(process.env.M6_PRODUCTION === '1', 'Independent development preview')
test.skip(!existsSync('artifacts/art-v2/cloud-canyon.glb'), 'Generate the Blender canyon GLB to run its preview checks')

const snapshot = (page: Page) => page.evaluate(() => window.__CANYON_PREVIEW_TEST__!.snapshot())

async function flightFrame(page: Page, time: number) {
  return page.evaluate(time => {
    // Read the same WebGL frame that the normal timeline input draws.
    const input = document.querySelector<HTMLInputElement>('#canyon-time')!
    input.value = String(time)
    input.dispatchEvent(new Event('input', { bubbles: true }))
    const state = window.__CANYON_PREVIEW_TEST__!.snapshot()
    const gl = document.querySelector('canvas')!.getContext('webgl2')!
    const width = gl.drawingBufferWidth, height = gl.drawingBufferHeight
    const bytes = new Uint8Array(width * height * 4)
    gl.readPixels(0, 0, width, height, gl.RGBA, gl.UNSIGNED_BYTE, bytes)
    const offset = (x: number, y: number) =>
      4 * ((height - 1 - Math.round(y * (height - 1))) * width + Math.round(x * (width - 1)))

    const pixels: number[] = []
    for (let y = 1; y <= 20; y++) for (let x = 1; x <= 36; x++) {
      const i = offset(x / 37, y / 21)
      pixels.push(Math.round((bytes[i] + bytes[i + 1] + bytes[i + 2]) / 3))
    }
    const gate = state.gate!
    let goldSectors = 0
    for (let i = 0; i < 24; i++) {
      const angle = 2 * Math.PI * i / 24
      const dx = Math.cos(angle) * (gate.bounds.right - gate.bounds.left)
      const dy = Math.sin(angle) * (gate.bounds.bottom - gate.bounds.top)
      for (let radius = .42; radius <= .51; radius += .01) {
        const p = offset(gate.center.x + radius * dx, gate.center.y + radius * dy)
        if (bytes[p] > 165 && bytes[p + 1] > 125 && bytes[p + 1] - bytes[p + 2] > 34) {
          goldSectors++
          break
        }
      }
    }
    return { state, pixels, goldSectors }
  }, time)
}

test('frames the dragon and visible gold gate through the canyon flight', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()) })
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/canyon-preview.html')
  await expect(page.getByRole('button', { name: '재생', exact: true })).toBeEnabled()
  expect(await snapshot(page)).toMatchObject({ playing: false, time: 0, duration: 10 })
  const { width, height } = page.viewportSize()!
  const controls = await page.locator('.canyon-player').boundingBox()
  expect(controls).toBeTruthy()
  for (const control of [page.locator('#canyon-toggle'), page.getByRole('slider')]) {
    const box = await control.boundingBox()
    expect(box).toBeTruthy()
    expect(box!.width).toBeGreaterThanOrEqual(44)
    expect(box!.height).toBeGreaterThanOrEqual(44)
    expect(box!.x).toBeGreaterThanOrEqual(0)
    expect(box!.x + box!.width).toBeLessThanOrEqual(width)
    expect(box!.y + box!.height).toBeLessThanOrEqual(height)
  }
  let last: number[] = []
  for (const time of [0, 2, 4, 5, 7.5, 9, 10]) {
    const { state, pixels, goldSectors } = await flightFrame(page, time)
    expect(state.time).toBe(time)
    expect(state.triangles).toBeGreaterThan(1000)
    for (const object of [state.dragon, state.gate]) {
      expect(object).toBeTruthy()
      const b = object!.bounds
      expect(b.left).toBeGreaterThan(0)
      expect(b.top).toBeGreaterThan(0)
      expect(b.right).toBeLessThan(1)
      expect(b.bottom).toBeLessThan(1)
      expect(b.bottom * height < controls!.y || b.left * width > controls!.x + controls!.width
        || b.right * width < controls!.x || b.top * height > controls!.y + controls!.height).toBeTruthy()
    }
    expect((state.gate!.bounds.right - state.gate!.bounds.left) * width).toBeGreaterThanOrEqual(48)
    expect(goldSectors).toBeGreaterThanOrEqual(16)
    expect(Math.max(...pixels) - Math.min(...pixels)).toBeGreaterThan(45)
    if (time % 5 === 0) {
      if (last.length) expect(pixels.filter((value, i) => Math.abs(value - last[i]) > 8).length).toBeGreaterThan(pixels.length * .06)
      last = pixels
      await page.screenshot({ path: `artifacts/art-v2/browser/canyon-${info.project.name}-${time}.png` })
    }
  }
  const toggle = page.locator('#canyon-toggle'), slider = page.getByRole('slider')
  await expect(toggle).toHaveAccessibleName('다시 보기')
  if (info.project.use.hasTouch) {
    await toggle.tap()
    await expect(toggle).toHaveAccessibleName('일시정지')
    await toggle.tap()
    await slider.tap({ position: { x: (await slider.boundingBox())!.width * .6, y: 20 } })
    expect((await snapshot(page)).time).toBeGreaterThan(4)
  } else {
    await toggle.press('Enter')
    await expect(toggle).toHaveAccessibleName('일시정지')
    await toggle.press('Space')
    await slider.press('Home')
    await slider.press('ArrowRight')
    expect((await snapshot(page)).time).toBeCloseTo(.01)
  }
  expect((await snapshot(page)).playing).toBe(false)
  expect(errors).toEqual([])
})

test('seeking replays both wings flexing during the stroke', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop', 'All viewports share the authored wing animation')
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/canyon-preview.html')
  const timeline = page.getByRole('slider')
  await expect(timeline).toBeEnabled()
  async function sample(seconds: number) {
    await timeline.fill(String(seconds))
    return (await snapshot(page)).wingFlex
  }
  const poses = []
  for (const seconds of [0.25, 0.75, 1.25, 2, 3.25, 5, 6.25, 7.5, 9]) poses.push(await sample(seconds))
  for (const side of [0, 1]) {
    const weights = poses.map(pose => pose[side])
    expect(weights[0].length).toBeGreaterThan(0)
    expect(weights[0].some((_, channel) => {
      const values = weights.map(weight => weight[channel])
      return Math.max(...values) - Math.min(...values) > .35
    })).toBe(true)
  }
  expect(await sample(1.25)).toEqual(poses[2])
})

test('opens the mill from the flight and returns to the same position', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()) })
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/canyon-preview.html')
  const marker = page.getByRole('button', { name: '풍차 선착장 둘러보기' })
  const back = page.getByRole('button', { name: '비행으로 돌아가기' })
  await expect(marker).toBeVisible()
  await flightFrame(page, 5)
  if (info.project.use.hasTouch) await marker.tap()
  else await marker.press('Enter')
  await expect(page.getByRole('heading', { name: '풍차 선착장' })).toBeVisible()
  await expect(back).toBeFocused()
  await expect(page.getByRole('slider')).toBeHidden()
  await page.screenshot({ path: `artifacts/art-v2/browser/landing-${info.project.name}.png` })
  const wide = page.getByRole('button', { name: '마을 전경' })
  if (info.project.use.hasTouch) await wide.tap()
  else await wide.press('Enter')
  await expect(page.getByRole('heading', { name: '풍차 마을' })).toBeVisible()
  await expect(page).toHaveURL(/[?&]view=village/)
  const village = await page.evaluate(() => window.__CANYON_PREVIEW_TEST__!.villageBounds())
  expect(village.filter(item => item.name.startsWith('Village_house_')).length).toBeGreaterThanOrEqual(9)
  expect(village.some(item => item.name === 'Village_square')).toBe(true)
  for (const { name, bounds } of village) {
    expect(bounds, name).toBeDefined()
    expect(Math.min(bounds!.left, bounds!.top), name).toBeGreaterThan(0)
    expect(Math.max(bounds!.right, bounds!.bottom), name).toBeLessThan(1)
  }
  await page.screenshot({ path: `artifacts/art-v2/browser/village-${info.project.name}.png` })
  const near = page.getByRole('button', { name: '선착장 가까이' })
  const nearBox = (await near.boundingBox())!, backBox = (await back.boundingBox())!
  expect(nearBox.x).toBeGreaterThanOrEqual(backBox.x + backBox.width)
  expect(nearBox.x + nearBox.width).toBeLessThanOrEqual(page.viewportSize()!.width)
  if (info.project.use.hasTouch) await near.tap()
  else await near.press('Space')
  await expect(page.getByRole('heading', { name: '풍차 선착장' })).toBeVisible()
  if (info.project.use.hasTouch) await back.tap()
  else await page.keyboard.press('Escape')
  await expect(marker).toBeFocused()
  await expect(page.getByRole('heading', { name: '구름 협곡' })).toBeVisible()
  expect(await snapshot(page)).toMatchObject({ time: 5, playing: false })
  const race = page.getByRole('link', { name: /드래곤 레이스/ })
  await expect(race).toHaveAttribute('href', '/?mode=race')
  if (info.project.name === 'desktop' || info.project.name === 'touch-portrait') {
    await race.click()
    await expect(page.locator('[data-mission-start="true"]')).toBeVisible()
    await page.locator('[data-mission-start="true"]').click()
    await expect(page.locator('[data-mission-tracker="true"]')).toBeVisible({ timeout: 15_000 })
  }
  expect(errors).toEqual([])
})

test('opens the village directly from its shareable URL', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop', 'Shared URL handling')
  await page.goto('/canyon-preview.html?view=village')
  await expect(page.getByRole('heading', { name: '풍차 마을' })).toBeVisible()
  expect(await snapshot(page)).toMatchObject({ playing: false, time: 0 })
  await page.getByRole('button', { name: '비행으로 돌아가기' }).click()
  await expect(page.getByRole('button', { name: '풍차 선착장 둘러보기' })).toBeFocused()
  expect(new URL(page.url()).searchParams.has('view')).toBe(false)
})

test('elapsed time remains ten seconds across skipped animation frames and holds at the end', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop', 'Shared animation clock')
  await page.clock.install({ time: new Date('2026-01-01T00:00:00Z') })
  await page.clock.pauseAt(new Date('2026-01-01T00:01:00Z'))
  await page.goto('/canyon-preview.html')
  await expect(page.locator('canvas')).toHaveAttribute('aria-busy', 'false')
  expect((await snapshot(page)).playing).toBe(true)
  await page.clock.runFor(16)
  await page.clock.fastForward(5000)
  expect((await snapshot(page)).time).toBeCloseTo(5, 1)
  await page.clock.fastForward(5050)
  expect(await snapshot(page)).toMatchObject({ time: 10, playing: false })
  await page.clock.fastForward(1000)
  expect(await snapshot(page)).toMatchObject({ time: 10, playing: false })
})

test('recovers when the canyon asset becomes available after a load error', async ({ page }, info) => {
  test.skip(info.project.name !== 'desktop', 'Shared load failure handling')
  const model = '**/artifacts/art-v2/cloud-canyon.glb'
  await page.route(model, route => route.abort())
  await page.goto('/canyon-preview.html')
  await expect(page.getByRole('status')).toContainText('비행 장면을 열 수 없습니다.')
  await page.unroute(model)
  await page.getByRole('button', { name: '다시 불러오기' }).click()
  await expect(page.locator('canvas')).toHaveAttribute('aria-busy', 'false')
  expect((await snapshot(page)).status).toBe('ready')
})
