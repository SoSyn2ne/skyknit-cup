/* global Engine, document, window, location, navigator, history, URL, requestAnimationFrame, matchMedia, DecompressionStream, Blob, Response, fetch, AbortSignal, URLSearchParams, console */
'use strict'

const { packs, wasm, engine: engineHash, version } = JSON.parse(document.getElementById('manifest').textContent)
const params = new URLSearchParams(location.search)
const course = params.get('course')
const requested = course !== 'core' && Object.hasOwn(packs, course)
let first = requested ? course : 'lava'
const canvas = document.getElementById('game')
const cover = document.getElementById('cover')
const progress = document.querySelector('progress')
const statusLine = document.getElementById('status')
const percent = document.getElementById('percent')
const actions = document.getElementById('actions')
const retry = document.getElementById('retry')
const back = document.getElementById('back')
const menu = document.getElementById('tour-menu')
const settings = document.getElementById('settings-panel')
const browse = document.getElementById('browse')
const picker = document.getElementById('picker')
const courses = document.getElementById('courses')
const offline = document.getElementById('offline')
const phone = navigator.maxTouchPoints > 0 && matchMedia('(pointer: coarse)').matches
let engine
let transition = 0

const afterPaint = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))

function preparing(message) {
  statusLine.textContent = message
  cover.classList.add('preparing')
  progress.value = 100
  percent.textContent = ''
}

function show(id, message) {
  transition++
  cover.style.setProperty('--map', 'url("' + id + '.jpg")')
  cover.classList.remove('preparing')
  actions.hidden = true
  cover.hidden = progress.hidden = false
  statusLine.textContent = message
  update(0, 1)
}

function update(bytes, total) {
  progress.value = Math.min(100, 100 * bytes / total)
  percent.textContent = Math.floor(progress.value) + '%'
}

function failure(message, again = () => location.reload(), cancel) {
  transition++
  statusLine.textContent = message
  cover.classList.remove('preparing')
  progress.hidden = true
  percent.textContent = ''
  cover.hidden = actions.hidden = false
  retry.onclick = again
  back.hidden = !cancel
  back.onclick = cancel || null
  retry.focus({ preventScroll: true })
}

const lobby = menu.querySelector('.lobby')
const ghost = document.getElementById('ghost')
const challenge = document.getElementById('challenge')
const mounted = new Set()
let names
let state

function displayLobby() {
  const name = names[state.id]
  const mode = state.tour ? '월드 투어' : '자유 비행 · ' + state.laps + '랩'
  document.getElementById('current-title').textContent = name
  document.getElementById('current-mode').textContent = mode + (state.best ? '　최고 ' + state.best : '')
  browse.setAttribute('aria-label', '코스 선택, ' + name + ', ' + mode)
  document.getElementById('star-total').textContent = '★ ' + state.total + ' / ' + state.stars.length * 3
  document.getElementById('ending').hidden = !state.replay
  document.getElementById('save-error').hidden = state.saved
  challenge.hidden = !state.tour
  if (state.tour) {
    const stars = state.stars[Object.keys(names).indexOf(state.id)]
    challenge.replaceChildren(...['완주', state.objective, state.target + ' 이내'].map((goal, i) => {
      const item = document.createElement('span')
      const earned = Boolean(stars & (1 << i))
      item.classList.toggle('earned', earned)
      item.textContent = (earned ? '★ ' : '☆ ') + goal
      item.setAttribute('aria-label', goal + (earned ? ' 달성' : ' 미달성'))
      return item
    }))
  }
  lobby.querySelectorAll('kbd').forEach((key, i) => { key.textContent = state.keys[i] })
}

function showChoices() {
  const { tour, laps } = window.DragonTour
  const options = { free: !tour, tour, 'one-lap': laps === 1, 'three-laps': laps === 3 }
  for (const [id, enabled] of Object.entries(options)) {
    document.getElementById(id).setAttribute('aria-pressed', String(enabled))
  }
  document.getElementById('laps').hidden = tour
  const progress = document.getElementById('tour-progress')
  progress.hidden = !tour
  progress.textContent = (state.opened + 1) + ' / ' + courses.children.length + ' 열림'
  offline.hidden = navigator.onLine
  for (const [i, button] of Array.from(courses.children).entries()) {
    const id = button.value
    const locked = tour && i > state.opened
    const saved = button.hasAttribute('data-saved')
    const missing = !navigator.onLine && !saved && !mounted.has(id)
    const stars = tour ? [1, 2, 4].filter(bit => state.stars[i] & bit).length : 0
    const label = locked ? '앞 코스 완주 후 열림' : missing ? '연결 필요' : stars ? '★ ' + stars : ''
    button.disabled = locked || missing
    button.toggleAttribute('data-locked', locked)
    button.lastElementChild.textContent = locked ? '' : label
    button.title = [names[id], label, saved ? '오프라인 저장됨' : ''].filter(Boolean).join(', ')
    button.setAttribute('aria-label', button.title)
    if (id === state.id && !locked) button.setAttribute('aria-current', 'true')
    else button.removeAttribute('aria-current')
  }
}

async function markCourses() {
  if (!picker.open) return
  const saved = await window.tourApp.savedCourses(packs, engineHash)
  for (const button of courses.children) button.toggleAttribute('data-saved', saved.includes(button.value))
  if (picker.open) showChoices()
}

async function download(id, notify) {
  if (id !== 'core' && !navigator.onLine && !(await window.tourApp.savedCourses(packs, engineHash)).includes(id)) {
    throw Error('Course not saved')
  }
  const file = packs[id]
  const response = await fetch(file.url, { signal: AbortSignal.timeout(180000) })
  if (response.status !== 200) throw Error('HTTP ' + response.status)
  const reader = response.body.getReader()
  const bytes = new Uint8Array(file.bytes)
  let offset = 0
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    bytes.set(value, offset)
    offset += value.byteLength
    notify(offset)
  }
  if (offset !== bytes.length) throw Error('Incomplete download')
  const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))
  const data = await new Response(stream).arrayBuffer()
  if (data.byteLength !== file.size) throw Error('Incomplete course')
  return new Uint8Array(data)
}

function hide() {
  cover.hidden = true
  canvas.focus({ preventScroll: true })
}

// The first pack is already in the engine's in-memory filesystem when the
// game starts. The engine mounts each later course exactly once, after the
// complete file has arrived. Do not put course downloads in the save store.
window.DragonTour = {
  rotated: false,
  waiting: false,
  cancelled: false,
  choice: '',
  intent: '',
  get dialogOpen() { return picker.open || settings.open },
  reducedMotion: matchMedia('(prefers-reduced-motion: reduce)').matches,
  requestFullscreen: window.tourApp.requestFullscreen,
  setup(json) {
    window.tourApp.setupUpdates(settings, version)
    names = JSON.parse(json)
    for (const [id, name] of Object.entries(names)) {
      const button = document.createElement('button')
      button.value = id
      button.dataset.number = String(courses.children.length + 1).padStart(2, '0')
      button.textContent = name
      const photo = document.createElement('img')
      photo.alt = ''
      photo.src = id + '.jpg'
      button.append(photo, document.createElement('span'))
      button.onclick = () => {
        picker.close()
        this.choice = id
        this.intent = 'pick'
      }
      courses.append(button)
    }
    browse.onclick = () => {
      this.tour = state.tour
      this.laps = state.laps
      showChoices()
      // close() restores the previous focus before the asynchronous close event.
      canvas.focus({ preventScroll: true })
      picker.showModal()
      markCourses()
      const current = courses.querySelector('[aria-current]:enabled') || courses.querySelector('button:enabled')
      current?.focus({ preventScroll: true })
    }
    for (const id of ['free', 'tour', 'one-lap', 'three-laps']) {
      document.getElementById(id).onclick = () => {
        if (id === 'tour' || id === 'free') this.tour = id === 'tour'
        else this.laps = id === 'one-lap' ? 1 : 3
        showChoices()
      }
    }
    for (const id of ['guardian', 'launch', 'ending']) {
      document.getElementById(id).onclick = () => {
        canvas.focus({ preventScroll: true })
        this.intent = id
      }
    }
    ghost.onchange = () => { this.intent = 'ghost' }
    document.getElementById('close').onclick = () => picker.close()
    window.addEventListener('online', markCourses)
    window.addEventListener('offline', markCourses)
  },
  offer(mode, json) {
    state = JSON.parse(json)
    ghost.checked = state.ghost
    menu.dataset.mode = mode
    menu.hidden = !mode
    lobby.hidden = mode !== 'courses'
    if (!lobby.hidden) displayLobby()
    if (menu.hidden && settings.open) settings.close()
    if (lobby.hidden && picker.open) picker.close()
    if (menu.hidden) this.intent = ''
  },
  request(id, title) {
    if (id === first) return
    this.waiting = true
    this.cancelled = false
    const start = async () => {
      show(id, title + ' 불러오는 중')
      try {
        const bytes = await download(id, n => update(n, packs[id].bytes))
        engine.copyToFS('/' + id + '.pck', bytes)
        preparing(title + ' 비행 준비 중')
        await afterPaint()
        this.waiting = false
      } catch (err) {
        console.warn('Course unavailable', err.message)
        const message = navigator.onLine ? '코스를 받지 못했어요. 연결을 확인해 주세요.' : '아직 저장하지 않은 코스예요. 인터넷에 연결해 주세요.'
        failure(message, start, () => {
          this.cancelled = true
          this.waiting = false
          hide()
        })
      }
    }
    start()
  },
  entered(id) {
    mounted.add(id)
    this.current = id
    canvas.dataset.course = id
    const link = new URL(location.href)
    if (id === 'lava') link.searchParams.delete('course')
    else link.searchParams.set('course', id)
    history.replaceState(null, '', link)
    // A second course may already be downloading when the previous frame lands.
    const version = transition
    afterPaint().then(() => {
      if (version === transition) hide()
    })
  },
  invalid() {
    failure('코스 파일을 열 수 없어요. 새로 불러와 주세요.')
  },
}

async function startGame() {
  // Lay out the loading screen immediately, even on a cold engine download.
  await new Promise(resolve => document.addEventListener('DOMContentLoaded', resolve, { once: true }))
  if (!window.Engine) throw Error('Engine unavailable')
  if (Engine.getMissingFeatures({ threads: false }).length || !window.DecompressionStream) {
    failure('이 게임에는 WebGL 2와 최신 브라우저가 필요해요. 하드웨어 가속을 확인해 주세요.')
    return
  }
  await window.tourApp.ready
  if (!requested && !navigator.onLine) {
    const saved = await window.tourApp.savedCourses(packs, engineHash)
    if (saved.length && !saved.includes(first)) {
      first = saved[0]
      show(first, '저장된 코스를 여는 중')
    }
  }
  const total = packs.core.bytes + packs[first].bytes + wasm
  let initialized = false
  const received = { core: 0, map: 0, wasm: 0 }
  const count = key => bytes => {
    // A parallel request can finish after another one has already failed.
    if (initialized || progress.hidden) return
    received[key] = bytes
    update(received.core + received.map + received.wasm, total)
  }
  engine = new Engine({
    canvas, executable: 'godot', canvasResizePolicy: phone ? 0 : 2, focusCanvas: true,
    fileSizes: { 'godot.wasm': wasm }, onProgress: count('wasm'),
    onExit: () => failure('비행을 마쳤습니다.'),
  })
  const [core, map] = await Promise.all([
    download('core', count('core')), download(first, count('map')),
    // Surface fetch failures as well as failures during engine initialization.
    Engine.load('godot', wasm).then(() => engine.init('godot')),
  ])
  engine.copyToFS('/core.pck', core)
  engine.copyToFS('/' + first + '.pck', map)
  initialized = true
  preparing('비행 준비 중')
  await afterPaint()
  const args = ['--main-pack', '/core.pck', '--', '--course', first]
  if (phone) args.push('--phone')
  await engine.start({ args })
}

// The engine's full-window resize policy always uses the physical axes.
// Give it the same landscape dimensions as the page, even before the first tap.
function fitPhone() {
  const { innerWidth, innerHeight, devicePixelRatio } = window
  if (!innerWidth || !innerHeight) return
  const rotated = innerWidth < innerHeight
  const width = Math.max(innerWidth, innerHeight)
  // Keep room for both hands on near-square foldable screens.
  const height = Math.min(innerWidth, innerHeight, Math.floor(width * .75))
  // Keep the full 1344px 3D pass. Bound the larger HUD/composite surface on dense phones.
  const scale = Math.max(Math.min(devicePixelRatio, 1920 / width), 448 / width, 268 / height)
  window.DragonTour.rotated = rotated
  document.body.classList.toggle('rotated', rotated)
  document.body.style.width = width + 'px'
  document.body.style.height = height + 'px'
  const w = Math.round(width * scale)
  const h = Math.round(height * scale)
  if (canvas.width !== w) canvas.width = w
  if (canvas.height !== h) canvas.height = h
}

if (phone) {
  document.body.classList.add('phone')
  fitPhone()
  window.addEventListener('resize', fitPhone)
  window.addEventListener('pageshow', fitPhone)
  window.tourApp.lockLandscape()
}

canvas.addEventListener('webglcontextlost', () => failure('그래픽 연결이 끊겼어요. 게임을 다시 열어 주세요.'))
show(first, '하늘길을 여는 중')
startGame().catch(async err => {
  console.warn('Start failed', err.message)
  const saved = await window.tourApp.savedCourses(packs, engineHash)
  const other = saved.find(id => id !== first)
  if (other && !saved.includes(first)) {
    back.textContent = '저장된 코스 열기'
    failure('이 코스를 받으려면 인터넷에 연결해 주세요.', undefined, () => {
      location.replace('?course=' + other)
    })
  } else {
    failure('게임을 불러오지 못했어요. 연결을 확인하고 다시 시도해 주세요.')
  }
})
