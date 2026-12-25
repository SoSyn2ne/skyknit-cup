/* global document, requestAnimationFrame, window */
// Run against the actual static distribution. Playwright always owns a new
// headless browser profile. Only the game canvas receives input.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { chromium } from 'playwright'

const url = new URL(process.argv[2] || 'http://127.0.0.1:8080/play/')
const out = path.resolve('artifacts/godot-web', url.protocol === 'https:' ? 'published' : 'local')
const names = ['eldorado', 'lava', 'frost', 'fjord', 'forest', 'falls', 'dunes', 'meadow', 'lantern', 'whale']
const errors = []
const report = {}
fs.mkdirSync(out, { recursive: true })

const browser = await chromium.launch({
  headless: true,
  args: ['--mute-audio', '--enable-gpu', '--disable-sync', '--disable-background-networking',
    ...(process.platform === 'win32' ? ['--use-angle=d3d11'] : [])],
})

async function open(size, touch = false) {
  const page = await browser.newPage({
    acceptDownloads: false, viewport: size, hasTouch: touch, isMobile: touch,
    deviceScaleFactor: touch ? 2 : 1,
  })
  page.on('console', msg => {
    if (msg.type() === 'error') errors.push(msg.text().slice(0, 280))
  })
  page.on('pageerror', err => errors.push(err.message))
  page.on('crash', () => errors.push('Browser tab crashed'))
  page.setDefaultTimeout(120000)
  return page
}

async function ready(page, id) {
  await page.waitForFunction(key => document.querySelector('main')?.hidden &&
    document.querySelector('canvas')?.dataset.course === key, id)
  assert.equal(new URL(page.url()).searchParams.get('course') || 'lava', id)
  await page.waitForTimeout(400)
}

async function shot(page, name) {
  await page.screenshot({ path: path.join(out, name + '.jpg'), type: 'jpeg', quality: 94 })
}

async function motion(page) {
  const sample = await page.evaluate(async () => {
    const canvas = document.querySelector('canvas')
    const probe = document.createElement('canvas')
    probe.width = 112
    probe.height = 63
    const ctx = probe.getContext('2d', { willReadFrequently: true })
    async function frame() {
      await new Promise(requestAnimationFrame)
      ctx.drawImage(canvas, 0, 0, 112, 63)
      return ctx.getImageData(0, 0, 112, 63).data
    }
    const a = await frame()
    await new Promise(resolve => setTimeout(resolve, 350))
    const b = await frame()
    let lit = 0
    let changed = 0
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] + a[i+1] + a[i+2] > 68) lit++
      if (Math.abs(a[i]-b[i]) + Math.abs(a[i+1]-b[i+1]) + Math.abs(a[i+2]-b[i+2]) > 18) changed++
    }
    return { lit, changed }
  })
  assert(sample.lit > 1200 && sample.changed > 20, JSON.stringify(sample))
  return sample
}

async function desktop() {
  const page = await open({ width: 1280, height: 720 })
  const downloads = []
  const simulateDrop = url.hostname === '127.0.0.1'
  const truncate = route => route.fulfill({ status: 200, body: 'short read' })
  if (simulateDrop) {
    await page.route('**/core-*.bin', truncate, { times: 1 })
    await page.goto(url.href)
    await page.locator('#retry').waitFor()
    await page.waitForLoadState('networkidle')
    assert.equal(await page.locator('#percent').textContent(), '')
    assert(!await page.locator('#back').isVisible())
    await shot(page, 'recovery-first')
  }
  page.on('response', response => {
    if (response.url().endsWith('.bin')) downloads.push(path.basename(response.url()))
  })
  if (simulateDrop) await page.locator('#retry').click()
  else await page.goto(url.href)
  await ready(page, 'lava')
  assert.deepEqual(downloads.map(n => n.split('-')[0]).sort(), ['core', 'godot.wasm.bin', 'lava'])
  report.startFiles = downloads.slice()
  if (simulateDrop) {
    // A failed tour switch must leave free flight and the old map active.
    await page.route('**/eldorado-*.bin', truncate, { times: 1 })
    await page.keyboard.press('t')
    await page.locator('#back').click()
    await ready(page, 'lava')
    await page.locator('#browse').waitFor()
    assert.match(downloads.pop(), /^eldorado-/)
    assert.equal(downloads.length, 3)
    report.recovered = true
  }
  await page.locator('#browse').click()
  assert.equal(await page.locator('#courses button').count(), 10)
  await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())))
  await shot(page, 'courses')
  await page.keyboard.press('Escape')
  for (const id of ['lava', ...names.filter(k => k !== 'lava'), 'lava']) {
    if (report.lava) {
      await page.locator('#browse').click()
      await page.locator('button[value="' + id + '"]').click()
      await ready(page, id)
    }
    const index = names.indexOf(id)
    report[id] = await motion(page)
    await shot(page, 'm' + index + '-' + id)
    console.log(id, JSON.stringify(report[id]))
  }
  assert.equal(downloads.length, 12, 'Already mounted courses must not be downloaded again')
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.waitForTimeout(450)
  report.wide = await motion(page)
  await shot(page, 'wide')
  await page.keyboard.press('Enter')
  await page.waitForTimeout(4200)
  await page.keyboard.down('Space')
  await page.waitForTimeout(400)
  await shot(page, 'boost')
  await page.keyboard.up('Space')
  assert(!await page.locator('#browse').isVisible())
  await page.keyboard.press('Escape')
  await page.keyboard.press('Backspace')
  await page.locator('#browse').waitFor()
  await page.close()
}

async function mobile() {
  const landscape = { width: 844, height: 390 }
  const page = await open(landscape, true)
  await page.goto(new URL('?course=forest', url).href)
  await ready(page, 'forest')
  await page.locator('#browse').tap()
  await shot(page, 'touch-list')
  await page.locator('#close').tap()
  for (const [x, y] of [[165,34], [91,351], [770,357], [179,355], [779,353]]) {
    await page.touchscreen.tap(x, y)
    await page.waitForTimeout(300)
  }
  await page.waitForTimeout(3800)
  assert(!await page.locator('#browse').isVisible())
  report.touch = await motion(page)
  for (const [width, height] of [[844,390], [390,844], [320,568], [844,390]]) {
    await page.setViewportSize({ width, height })
    await page.waitForTimeout(350)
    await shot(page, 'touch-' + width + '-' + (report.rotated ? 'paused' : 'flying'))
    report.rotated = true
  }
  await page.touchscreen.tap(775, 357)
  await page.waitForTimeout(600)
  report.resume = await motion(page)
  await page.close()
}

async function lap() {
  const page = await open({ width: 1280, height: 720 })
  const course = new URL('?course=eldorado', url).href
  await page.goto(course)
  await ready(page, 'eldorado')
  await page.keyboard.press('t')
  await page.waitForTimeout(300)
  await page.evaluate(() => {
    window.framesMs = []
    let previous = performance.now()
    function sample(t) {
      window.framesMs.push(t - previous)
      previous = t
      requestAnimationFrame(sample)
    }
    requestAnimationFrame(sample)
  })
  // Seven steering pulses measured from Enter (60 ticks/s, countdown included).
  // No game-side driver or injected save. This also crosses the first shortcut.
  const start = performance.now()
  const until = tick => page.waitForTimeout(Math.max(0, start + tick * 1000 / 60 - performance.now()))
  await page.keyboard.press('Enter')
  for (const [key, down, up] of [['d',431,458], ['a',650,702], ['d',2110,2152], ['d',2690,2730],
    ['d',4760,4803], ['d',5270,5309], ['d',5470,5518]]) {
    await until(down)
    await page.keyboard.down(key)
    await until(up)
    await page.keyboard.up(key)
  }
  await until(6000)
  await shot(page, 'finish')
  report.lap = await page.evaluate(() => {
    const times = window.framesMs.slice(1).sort((a,b) => a-b)
    return { fps: times.length * 1000 / times.reduce((a,b) => a+b),
      p95Ms: times[Math.floor(times.length * .95)], worstMs: times.at(-1) }
  })
  await page.reload()
  await ready(page, 'eldorado')
  await page.keyboard.press('t')
  await ready(page, 'lava')
  await shot(page, 'resumed-tour')
  await page.close()
}

try {
  if (process.argv.includes('--lap')) await lap()
  else {
    await desktop()
    await mobile()
  }
  assert.deepEqual(errors, [])
  console.log('PASS', url.href, report.lap || report.touch)
} finally {
  fs.writeFileSync(path.join(out, report.lap ? 'lap.json' : 'check.json'),
    JSON.stringify({ url: url.href, report, errors: errors.slice(0, 10) }, null, 2))
  await browser.close()
}
