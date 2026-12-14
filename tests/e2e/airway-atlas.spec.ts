import { expect, test } from '@playwright/test'

function overlap(a: {x:number;y:number;width:number;height:number}, b: typeof a) {
  return Math.min(
    Math.min(a.x+a.width,b.x+b.width)-Math.max(a.x,b.x),
    Math.min(a.y+a.height,b.y+b.height)-Math.max(a.y,b.y),
  )
}

test('launches from the village and selects a destination on the flight chart', async ({ page }, info) => {
  const errors: string[] = []
  page.on('pageerror',error => errors.push(error.message))
  page.on('console',message => { if (message.type() === 'error') errors.push(message.text()) })
  await page.goto('/canyon-preview.html?view=village')
  const launch = page.getByRole('link',{ name:'마을에서 이륙' })
  await expect(launch).toHaveAttribute('href','/?mode=explore&launch=windmill-village')
  await expect(page.getByRole('heading',{ name:'풍차 마을' })).toBeVisible()
  const headingBox = (await page.locator('h1').boundingBox())!
  expect((await launch.boundingBox())!.x).toBeGreaterThan(headingBox.x+headingBox.width)
  if (info.project.use.hasTouch) await launch.tap()
  else await launch.click()
  const opener = page.getByRole('button',{ name:'지도 열기' })
  await expect(opener).toBeVisible({ timeout: 30_000 })
  if (info.project.use.hasTouch) await opener.tap()
  else await page.keyboard.press('m')
  const map = page.getByRole('dialog',{ name:'지도' })
  await expect(map).toBeVisible()
  await expect(map.locator('[data-airway-site]')).toHaveCount(13)
  await expect(map.locator('.airway-atlas__estuary')).toHaveAttribute('d',/^M.*Z$/)
  await expect(map.getByRole('button',{ name:'지도 닫기' })).toBeFocused()
  const bounds = (await map.boundingBox())!
  const viewport = page.viewportSize()!
  expect(bounds.x).toBeGreaterThanOrEqual(0)
  expect(bounds.y).toBeGreaterThanOrEqual(0)
  expect(bounds.x+bounds.width).toBeLessThanOrEqual(viewport.width+1)
  expect(bounds.y+bounds.height).toBeLessThanOrEqual(viewport.height+1)
  await page.screenshot({ path:`artifacts/art-v2/browser/airway-atlas-${info.project.name}.png` })
  const bridge = map.locator('button[data-airway-site="ribbon-viaduct"]')
  if (info.project.use.hasTouch) await bridge.tap()
  else await bridge.press('Enter')
  await expect(map).toBeHidden()
  await expect(page.locator('[data-airway-guidance]')).toContainText('돌다리')
  await expect(page.locator('.airway-guidance__hint')).toHaveText('광장에서 고도를 높여 동쪽 절벽을 넘으세요')
  await page.screenshot({ path:`artifacts/art-v2/browser/airway-departure-${info.project.name}.png` })
  await opener.click()
  await expect(map.locator('button[data-airway-site="ribbon-viaduct"]')).toHaveAttribute('aria-pressed','true')
  await map.locator('button[data-airway-site="windmill-village"]').click()
  await expect(page.locator('.airway-guidance__hint')).toBeVisible()
  await expect(page.locator('[data-explore-journey]')).toBeHidden()
  const guide = (await page.locator('[data-airway-guidance]').boundingBox())!
  expect(guide.x).toBeGreaterThanOrEqual(0)
  expect(guide.x + guide.width).toBeLessThanOrEqual(viewport.width+1)
  expect(guide.y).toBeGreaterThanOrEqual(0)
  expect(guide.y + guide.height).toBeLessThanOrEqual(viewport.height+1)
  for (const element of await page.locator('[data-explore-region]:visible, [data-explore-context]:visible, .exploration-hud__controls:visible').all()) {
    const rect = (await element.boundingBox())!
    expect(overlap(rect,guide)).toBeLessThanOrEqual(1)
    for (const touch of await page.locator('[data-touch-role]:visible').all()) {
      expect(overlap(rect,(await touch.boundingBox())!)).toBeLessThanOrEqual(1)
    }
  }
  await page.screenshot({ path:`artifacts/art-v2/browser/airway-guidance-${info.project.name}.png` })
  await opener.click()
  await map.getByRole('button',{ name:'목적지 해제' }).click()
  await expect(map).toBeHidden()
  await expect(page.locator('[data-airway-guidance]')).toHaveCount(0)
  await opener.click()
  if (info.project.use.hasTouch) await map.getByRole('button',{ name:'지도 닫기' }).tap()
  else await page.keyboard.press('Escape')
  await expect(map).toBeHidden()
  await expect(page.getByText('일시정지',{ exact:true })).toBeHidden()
  await expect(opener).toBeFocused()
  expect(errors).toEqual([])
})
