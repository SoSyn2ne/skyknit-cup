/* global document, requestAnimationFrame, window, location */
// Run against the actual static distribution. Playwright always owns a new
// headless browser profile. Only the game canvas receives input.
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import { chromium } from 'playwright'

const url = new URL(process.argv[2] || 'http://127.0.0.1:8080/play/')
const out = path.resolve(process.env.TOUR_TEST_OUT || path.join('artifacts/godot-web',
  url.protocol === 'https:' ? 'published' : 'local'))
const names = ['eldorado', 'lava', 'frost', 'fjord', 'forest', 'falls', 'dunes', 'meadow', 'lantern', 'whale', 'coral', 'clockwork']
const errors = []
const report = {}
fs.mkdirSync(out, { recursive: true })

const browser = await chromium.launch({
  headless: true,
  args: ['--mute-audio', '--enable-gpu', '--disable-sync', '--disable-background-networking',
    ...(process.platform === 'win32' ? ['--use-angle=d3d11'] : [])],
})

async function open(size, touch = false, serviceWorkers = 'allow') {
  return observe(await browser.newPage({
    acceptDownloads: false, viewport: size, hasTouch: touch, isMobile: touch,
    serviceWorkers, deviceScaleFactor: touch ? 2 : 1,
  }))
}

function observe(page) {
  page.addInitScript(() => {
    window.addEventListener('unhandledrejection', event => console.error('Unhandled rejection', event.reason))
  })
  page.on('console', msg => {
    if (msg.type() === 'error' || /SCRIPT ERROR|Shader compilation failed/.test(msg.text())) errors.push(msg.text().slice(0, 280))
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

async function versions(page, offline = false) {
  const panel = page.locator('#settings-panel')
  const check = page.getByRole('button', { name: '업데이트 확인' })
  await page.locator('#settings').tap({ timeout: 5000 })
  const current = await panel.locator('#current-version').textContent()
  assert.match(current, /^[0-9a-f]{7}$/)
  const state = offline ? 'offline' : 'current'
  const wait = expected => page.locator('#settings-panel[data-state="' + expected + '"]').waitFor({ timeout: 12000 })
  const latest = panel.locator('#latest-version')
  await wait(state)
  assert.equal(await latest.textContent(), offline ? '—' : current)
  if (!offline && url.hostname === '127.0.0.1') {
    // Keep the running game and its saves intact while the server advertises a new release.
    const newer = current === 'abc1234' ? '0123456' : 'abc1234'
    for (const [version, expected] of [[newer, 'available'], ['invalid', 'error']]) {
      await page.route('**/version.json?*', route => route.fulfill({ json: { version } }), { times: 1 })
      await check.tap()
      await wait(expected)
      assert.equal(await latest.textContent(), expected === 'available' ? newer : '—')
      assert.equal(await panel.locator('#current-version').textContent(), current)
    }
  }
  const request = offline ? null : page.waitForResponse(r => new URL(r.url()).pathname === url.pathname + 'version.json')
  await check.tap()
  if (request) {
    const response = await request
    assert(!response.fromServiceWorker())
    assert.equal((await response.json()).version, current)
  }
  await wait(state)
  assert.equal(await latest.textContent(), offline ? '—' : current)
  if (!offline) assert.match(await panel.locator('#version-status').textContent(), /\d+:\d\d:\d\d/)
  await shot(page, offline ? 'version-offline' : 'version-current')
  await panel.getByRole('button', { name: '설정 닫기' }).tap()
  await panel.waitFor({ state: 'hidden' })
  return current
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
  const simulateDrop = url.hostname === '127.0.0.1'
  // Playwright route interception and service worker caching are separate tests.
  const page = await open({ width: 1280, height: 720 }, false, simulateDrop ? 'block' : 'allow')
  const downloads = []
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
  assert.deepEqual(await page.locator('#courses button').evaluateAll(list => list.map(b => b.value)), names)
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
  assert.equal(downloads.length, names.length + 2, 'Already mounted courses must not be downloaded again')
  await page.setViewportSize({ width: 1440, height: 900 })
  await page.waitForTimeout(450)
  report.wide = await motion(page)
  await shot(page, 'wide')
  await page.keyboard.press('Enter')
  await page.waitForTimeout(4200)
  assert(await page.evaluate(() => !document.fullscreenElement))
  await page.keyboard.down('Space')
  await page.waitForTimeout(400)
  await shot(page, 'boost')
  await page.keyboard.up('Space')
  assert(!await page.locator('#browse').isVisible())
  await page.keyboard.press('Escape')
  await page.locator('#settings').click()
  await page.locator('#settings-panel[data-state="current"]').waitFor({ timeout: 12000 })
  await page.keyboard.press('Escape')
  await page.locator('#settings-panel').waitFor({ state: 'hidden' })
  assert(await page.locator('#settings').isVisible())
  assert(await page.locator('#game:focus').count(), 'closing settings returns keyboard input to the game')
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
  await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())))
  await shot(page, 'touch-list')
  assert.equal(await page.locator('#courses button:enabled').count(), names.length)
  assert(await page.locator('#picker').evaluate(el => el.scrollHeight <= el.clientHeight + 1))
  await page.locator('#tour').tap({ timeout: 5000 })
  assert.deepEqual(await page.locator('#courses button:enabled').evaluateAll(list => list.map(b => b.value)), ['eldorado'])
  await page.locator('#courses button[value=eldorado]').tap()
  await ready(page, 'eldorado')
  assert.match(await page.locator('#browse').textContent(), /월드 투어/)
  assert.equal(await page.locator('#challenge span').count(), 3)
  assert.match(await page.locator('#challenge').textContent(), /완주.*지름길.*01:26.00/)
  await page.locator('#browse').tap()
  await page.locator('#free').tap()
  await page.locator('#one-lap').tap()
  await page.locator('#courses button[value=forest]').tap()
  await ready(page, 'forest')
  assert.match(await page.locator('#browse').textContent(), /1랩/)
  assert(!await page.locator('#challenge').isVisible())
  await page.locator('#browse').tap()
  await page.locator('#three-laps').tap()
  await page.locator('#close').tap()
  assert.match(await page.locator('#browse').textContent(), /1랩/, 'Cancel must not change laps')
  await page.locator('#settings').tap()
  const ghost = page.locator('#ghost')
  const previous = await ghost.isChecked()
  await page.locator('label[for=ghost]').tap()
  await page.locator('#settings-close').tap()
  await page.locator('#guardian').tap()
  await page.locator('#tour-menu').waitFor({state:'hidden'})
  for (const [x, y] of [[91,351], [770,357]]) {
    await page.touchscreen.tap(x, y)
    await page.waitForTimeout(300)
  }
  await page.locator('#settings').tap()
  assert.equal(await ghost.isChecked(), !previous)
  await page.locator('#settings-close').tap()
  await page.locator('#launch').tap()
  await page.waitForTimeout(3800)
  assert(!await page.locator('#browse').isVisible())
  assert(await page.evaluate(() => document.fullscreenElement === document.documentElement))
  report.touch = await motion(page)
  // Rotate the emulated device. Chromium cannot resize the host window in fullscreen.
  const cdp = await page.context().newCDPSession(page)
  for (const [width, height, dpr = 2] of [[844,390], [390,844], [320,568], [780,360,3], [844,390]]) {
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width, height, screenWidth: width, screenHeight: height, mobile: true, deviceScaleFactor: dpr,
    })
    await page.waitForFunction(([w, h]) => window.innerWidth === w && window.innerHeight === h, [width, height])
    assert(await page.evaluate(() => document.fullscreenElement === document.documentElement))
    await page.waitForTimeout(350)
    // page.screenshot() would restore Playwright's original landscape viewport.
    const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 94 })
    const size = await page.locator('canvas').evaluate(canvas => [canvas.width, canvas.height])
    assert.deepEqual(size, dpr === 3 ? [1920, 886] : [Math.max(width, height) * dpr, Math.min(width, height) * dpr])
    assert(!await page.locator('#settings').isVisible(), 'rotation must keep the race running')
    const name = 'touch-' + width + '-' + (report.rotated ? 'rotated' : 'flying')
    fs.writeFileSync(path.join(out, name + '.jpg'), Buffer.from(data, 'base64'))
    report.rotated = true
  }
  await page.touchscreen.tap(810, 35)
  await page.locator('#tour-menu[data-mode="paused"]').waitFor({ timeout: 5000 })
  await page.touchscreen.tap(775, 357)
  await page.waitForTimeout(600)
  report.resume = await motion(page)
  await page.close()
}

async function portrait() {
  const page = await open({ width: 390, height: 844 }, true)
  await page.addInitScript(() => {
    window.locks = []
    Object.defineProperty(window.screen.orientation, 'lock', { value: async direction => {
      window.locks.push({
        direction, fullscreen: !!document.fullscreenElement,
        landscapeSplash: !window.Engine && document.body.classList.contains('rotated'),
      })
      throw new Error('Orientation denied')
    } })
  })
  await page.goto(new URL('?course=forest', url).href)
  await ready(page, 'forest')
  await shot(page, 'portrait-open')
  const size = await page.locator('canvas').evaluate(c => [c.width, c.height])
  assert.deepEqual(size, [1688, 780], 'portrait phones must start in a landscape playfield')
  assert(await page.evaluate(() => window.locks.some(lock => lock.landscapeSplash && lock.direction === 'landscape')),
    'start in landscape while the engine is downloading')
  await page.locator('#browse').tap()
  await page.locator('#courses button[value=forest]').waitFor({ timeout: 4000 })
  await shot(page, 'portrait-courses')
  await page.locator('#close').tap()
  await versions(page)
  // Physical portrait coordinates for clockwise 844 x 390 game coordinates.
  const tap = (x, y) => page.touchscreen.tap(390 - y, x)
  await tap(780, 355)
  await page.waitForFunction(() => window.locks.some(lock => lock.fullscreen && lock.direction === 'landscape'),
    null, { timeout: 7000 })
  await page.waitForTimeout(4100)
  assert(!await page.locator('#tour-menu').isVisible())
  report.portrait = await motion(page)
  await shot(page, 'portrait-flying')
  await tap(810, 35)
  await page.locator('#tour-menu[data-mode="paused"]').waitFor({ timeout: 5000 })
  assert(!await page.locator('#install-home').isVisible())
  await tap(775, 357)
  await page.locator('#tour-menu').waitFor({ state: 'hidden', timeout: 4000 })
  await page.close()
}

async function pwa() {
  // Keep the browser storage across tabs, independent of the user's profile.
  const context = await browser.newContext({
    viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, acceptDownloads: false,
  })
  const first = observe(await context.newPage())
  // Exercise browser decisions deterministically without installing on the test host.
  await first.addInitScript(() => {
    Object.defineProperty(navigator, 'install', { value: undefined })
    window.addEventListener('beforeinstallprompt', event => {
      if (!event.isTrusted) return
      event.preventDefault()
      event.stopImmediatePropagation()
    }, { capture: true })
  })
  await first.goto(new URL('?course=forest', url).href)
  await ready(first, 'forest')
  assert(!await first.locator('#install-home').isVisible(), 'no install button without a browser prompt')
  const cdp = await context.newCDPSession(first)
  const { manifest, errors: manifestErrors } = await cdp.send('Page.getAppManifest')
  assert.deepEqual(manifestErrors, [])
  assert.equal(manifest.id, url.href)
  assert.equal(manifest.scope, url.href)
  assert.equal(manifest.startUrl, url.href)
  assert.equal(manifest.display, 'kFullscreen')
  const { installabilityErrors } = await cdp.send('Page.getInstallabilityErrors')
  assert.deepEqual(installabilityErrors, [])
  report.install = { id: manifest.id, display: manifest.display, icons: manifest.icons.length }
  report.version = await versions(first)
  assert.equal(await first.evaluate(() => navigator.serviceWorker.controller?.scriptURL), new URL('sw.js', url).href)
  assert.equal(await first.evaluate(async () => Boolean(await navigator.serviceWorker.getRegistration('../'))), false)
  const stored = async page => page.evaluate(async () => {
    const data = await window.caches.open('dragon-tour:' + new URL('./', location.href).href + 'data')
    return (await data.keys()).map(entry => new URL(entry.url).pathname.split('/').pop().split('-')[0]).sort()
  })
  const offer = outcome => first.evaluate(choice => {
    const request = new Event('beforeinstallprompt', { cancelable: true })
    request.prompt = () => {
      window.prompts ??= []
      window.prompts.push(navigator.userActivation.isActive)
    }
    request.userChoice = Promise.resolve({ outcome: choice })
    return !window.dispatchEvent(request)
  }, outcome)
  assert(await offer('dismissed'))
  await first.locator('#install-home').tap()
  assert.deepEqual(await first.evaluate(() => window.prompts), [true])
  assert(!await first.locator('#install-home').isVisible())
  assert(!await first.locator('#install-guide').isVisible())
  await first.locator('#browse').tap()
  await first.locator('[value=forest][data-saved]').waitFor()
  assert.deepEqual(await stored(first), ['core', 'forest', 'godot.wasm.bin'])
  assert(!await first.locator('#install').isVisible())
  await first.getByRole('button', { name: '설치 방법' }).tap()
  await first.locator('#install-help').waitFor()
  await shot(first, 'pwa-install')
  await first.locator('#install-close').tap()
  assert(await offer('accepted'))
  assert(!await first.locator('#install-how').isVisible())
  await first.locator('#install').tap()
  assert.deepEqual(await first.evaluate(() => window.prompts), [true, true])
  assert(!await first.locator('#install-guide').isVisible())
  assert(!await first.locator('#install').isVisible())
  await first.evaluate(() => window.dispatchEvent(new Event('appinstalled')))
  assert(!await first.locator('#install-how').isVisible())
  await first.locator('#close').tap()
  assert(!await first.locator('#install-home').isVisible())
  assert(await first.evaluate(() => !document.fullscreenElement))
  await first.touchscreen.tap(780, 355)
  await first.waitForFunction(() => document.fullscreenElement === document.documentElement, null, { timeout: 8000 })
  assert(!await first.locator('#settings').isVisible())
  await first.evaluate(() => document.exitFullscreen())
  // Denying a later request must not interrupt the race or reject outside the handler.
  await first.evaluate(() => {
    document.documentElement.requestFullscreen = async () => {
      window.denied = true
      throw new TypeError('Fullscreen denied')
    }
  })
  await first.keyboard.press('r')
  await first.waitForFunction(() => window.denied, null, { timeout: 8000 })
  await first.waitForTimeout(4100)
  assert(await first.evaluate(() => !document.fullscreenElement))
  report.windowedFlight = await motion(first)
  await first.close()

  await context.setOffline(true)
  const offline = observe(await context.newPage())
  // Mimic a fullscreen home-screen launch without the original course query.
  await offline.addInitScript(() => {
    const query = window.matchMedia.bind(window)
    window.matchMedia = media => query(media === '(display-mode: fullscreen)' ? 'all' : media)
  })
  await offline.goto(url.href)
  await ready(offline, 'forest')
  assert(!await offline.locator('#install-home').isVisible())
  report.offline = await motion(offline)
  assert.equal(await versions(offline, true), report.version)
  await offline.locator('#browse').tap()
  assert(!await offline.locator('#install').isVisible())
  assert(!await offline.locator('#install-how').isVisible())
  await offline.locator('[value=lava]:disabled').waitFor()
  assert.equal(await offline.locator('#courses button:enabled').count(), 1)
  await shot(offline, 'pwa-offline')
  await offline.locator('#close').tap()
  // An uncached first tour course is disabled in the list. Keyboard shortcuts
  // still take the download path, whose failure must remain recoverable.
  await offline.locator('#browse').tap()
  await offline.locator('#tour').tap()
  assert.equal(await offline.locator('#courses button:enabled').count(), 0)
  await offline.locator('#close').tap()
  assert(await offline.locator('#game:focus').count(), 'closing the picker returns the first key to the game')
  await offline.keyboard.press('t')
  await offline.locator('#back').tap()
  await ready(offline, 'forest')
  await context.setOffline(false)
  await offline.locator('#browse').tap()
  await offline.locator('[value=lava]').tap()
  await ready(offline, 'lava')
  await offline.locator('#browse').tap()
  await offline.locator('[value=lava][data-saved]').waitFor()
  assert.match(await offline.locator('[value=lava]').getAttribute('aria-label'), /오프라인 저장됨/)
  assert.match(await offline.locator('[value=lava]').evaluate(el => window.getComputedStyle(el, '::before').content), /✓/)
  assert.deepEqual(await stored(offline), ['core', 'forest', 'godot.wasm.bin', 'lava'])
  await context.setOffline(true)
  await offline.locator('[value=forest]').tap()
  await ready(offline, 'forest')
  await offline.touchscreen.tap(780, 355)
  await offline.waitForTimeout(4200)
  assert(!await offline.locator('#browse').isVisible())
  assert(await offline.evaluate(() => !document.fullscreenElement))
  report.offlineFlight = await motion(offline)
  await shot(offline, 'pwa-flight')
  await context.close()
}

async function lap() {
  const page = await open({ width: 1280, height: 720 })
  const course = new URL('?course=eldorado', url).href
  await page.goto(course)
  await ready(page, 'eldorado')
  await page.keyboard.press('t')
  await page.waitForTimeout(300)
  // Let the browser compile the flight shaders before timing the replay.
  await page.keyboard.press('Enter')
  await page.waitForTimeout(6500)
  await page.evaluate(() => {
    window.framesMs = []
    window.lapTicks = 0
    window.addEventListener('keydown', () => {
      let previous = performance.now()
      function sample(t) {
        const ms = Math.max(0, t - previous)
        window.framesMs.push(ms)
        // Godot runs at 60 Hz with at most eight physics steps per frame.
        window.lapTicks += Math.min(ms * .06, 8)
        previous = t
        requestAnimationFrame(sample)
      }
      requestAnimationFrame(sample)
    }, { once: true })
  })
  // Seven steering pulses from Restart, including the countdown. No game-side
  // driver or injected save. This also crosses the first shortcut.
  const until = tick => page.waitForFunction(target => window.lapTicks >= target, tick)
  await page.keyboard.press('r')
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
    return { ticks: Math.round(window.lapTicks), fps: times.length * 1000 / times.reduce((a,b) => a+b),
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
  if (process.argv.includes('--mobile')) await mobile()
  else if (process.argv.includes('--portrait')) await portrait()
  else if (process.argv.includes('--pwa')) await pwa()
  else if (process.argv.includes('--lap')) await lap()
  else {
    await desktop()
    await mobile()
  }
  assert.deepEqual(errors, [])
  console.log('PASS', url.href, report.lap || report.offlineFlight || report.portrait || report.touch)
} finally {
  fs.writeFileSync(path.join(out, process.argv.includes('--pwa') ? 'pwa.json' : process.argv.includes('--portrait') ? 'portrait.json' : report.lap ? 'lap.json' : 'check.json'),
    JSON.stringify({ url: url.href, report, errors: errors.slice(0, 10) }, null, 2))
  await browser.close()
}
