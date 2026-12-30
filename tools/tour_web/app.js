/* global navigator, window, document, location, URL, matchMedia, setTimeout, fetch, AbortSignal */
'use strict'

window.tourApp = (() => {
  const install = document.getElementById('install')
  const installHome = document.getElementById('install-home')
  const how = document.getElementById('install-how')
  const guide = document.getElementById('install-guide')
  const help = document.getElementById('install-help')
  const fullscreen = matchMedia('(display-mode: fullscreen)')
  const apple = /iPhone|iPad|iPod/.test(navigator.userAgent) ||
    (/Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints > 1)
  let prompt
  let installing = false
  let webInstall = window.top === window && typeof navigator.install === 'function'
  // Only the launch mode identifies an app. A browser tab can go fullscreen mid-race.
  let installed = Boolean(navigator.standalone) || matchMedia('(display-mode: standalone)').matches || fullscreen.matches

  function refresh() {
    const available = window.isSecureContext && !installed && !installing
    const direct = Boolean(prompt) || webInstall
    installHome.hidden = install.hidden = !available || !direct
    how.hidden = !available || direct
    if (installed && guide.open) guide.close()
  }

  window.addEventListener('beforeinstallprompt', event => {
    if (installed || typeof event.prompt !== 'function') return
    event.preventDefault()
    prompt = event
    refresh()
  })
  window.addEventListener('appinstalled', () => {
    installed = true
    prompt = null
    refresh()
  })
  refresh()

  async function lockLandscape() {
    try {
      await window.screen.orientation?.lock?.('landscape')
    } catch {
      // A portrait viewport already has a rotated playfield, including on Safari.
    }
  }

  async function requestFullscreen() {
    if (!fullscreen.matches && !document.fullscreenElement && document.fullscreenEnabled &&
        navigator.userActivation?.isActive !== false) {
      try {
        await document.documentElement.requestFullscreen({ navigationUI: 'hide' })
      } catch {
        // Keep the course picker, controls and race usable in a browser tab.
      }
    }
    await lockLandscape()
  }

  async function installApp() {
    if (installing || installed || (!prompt && !webInstall)) return
    // Each event is single-use. Invoke the native UI in this exact tap.
    const request = prompt
    prompt = null
    installing = true
    refresh()
    try {
      if (request) {
        await request.prompt()
        if ((await request.userChoice).outcome === 'accepted') installed = true
      } else {
        await navigator.install()
        installed = true
      }
    } catch (err) {
      // A withdrawn prompt cannot be reused. Manual help is a separate action.
      if (!request && err?.name !== 'AbortError') webInstall = false
    } finally {
      installing = false
      refresh()
    }
  }
  installHome.onclick = install.onclick = installApp
  how.onclick = () => {
    if (apple) {
      help.textContent = 'Safari에서 공유 → 홈 화면에 추가를 누르세요. 웹 앱으로 열기가 보이면 켠 뒤 추가를 누르세요.'
    } else if (/Android/.test(navigator.userAgent)) {
      help.textContent = 'Chrome 메뉴(⋮)에서 홈 화면에 추가 → 설치를 선택하세요.'
    } else {
      help.textContent = 'Chrome이나 Edge 주소창의 설치 아이콘을 누르세요. 바탕 화면 바로 가기 옵션이 보이면 선택하세요.'
    }
    guide.showModal()
  }
  document.getElementById('install-close').onclick = () => guide.close()

  const scope = new URL('./', location.href).href

  async function updateWorker() {
    const registration = await navigator.serviceWorker?.getRegistration(scope)
    // Leave the waiting worker in place until all open games have closed.
    if (registration?.scope === scope) await registration.update()
  }

  function setupUpdates(panel, current) {
    const latest = document.getElementById('latest-version')
    const status = document.getElementById('version-status')
    const button = document.getElementById('check-update')
    document.getElementById('current-version').textContent = current
    let sequence = 0

    function display(state, message, version = '—') {
      panel.dataset.state = state
      latest.textContent = version
      status.textContent = message
      button.disabled = state === 'checking'
    }

    async function check() {
      if (!panel.open) return
      const request = ++sequence
      if (!navigator.onLine) {
        display('offline', '오프라인이에요. 인터넷에 연결하면 다시 확인할게요.')
        return
      }
      display('checking', '최신 버전을 확인하고 있어요.')
      try {
        // Read the deployed release directly, even when the running game is cached.
        const response = await fetch('version.json?t=' + Date.now(), {
          cache: 'no-store', signal: AbortSignal.timeout(8000),
        })
        if (!response.ok) throw Error('Version unavailable')
        const { version } = await response.json()
        if (typeof version !== 'string' || !/^[0-9a-f]{7}$/.test(version)) throw Error('Invalid version')
        if (request !== sequence) return
        if (version === current) {
          const time = new Date().toTimeString().slice(0, 8)
          display('current', '최신 버전 사용 중 · ' + time + ' 확인', version)
        } else {
          display('available', '새 버전이 있어요. 게임 앱과 탭을 모두 닫고 다시 열어 주세요.', version)
          updateWorker().catch(() => {
            if (request === sequence) display('available', '새 버전이 있어요. 연결을 확인하고 다시 시도해 주세요.', version)
          })
        }
      } catch {
        if (request === sequence) display('error', '확인에 실패했어요. 잠시 후 다시 시도해 주세요.')
      }
    }

    document.getElementById('settings').onclick = () => {
      // A dialog restores its previous focus before the queued close event fires.
      document.getElementById('game').focus({ preventScroll: true })
      panel.showModal()
      check()
    }
    button.onclick = check
    document.getElementById('settings-close').onclick = () => panel.close()
    panel.onclose = () => { sequence++ }
    window.addEventListener('online', check)
    window.addEventListener('offline', check)
  }

  async function register() {
    const workers = navigator.serviceWorker
    if (!workers) return
    const registration = await workers.register('sw.js', { scope, updateViaCache: 'none' })
    if (!registration || workers.controller) return
    // On the very first visit, let the worker take control before Engine.load.
    await workers.ready
    if (!workers.controller) {
      await new Promise(resolve => workers.addEventListener('controllerchange', resolve, { once: true }))
    }
  }

  // Blocked storage or a slow worker must not prevent a normal online start.
  const ready = Promise.race([
    register().catch(() => {}),
    new Promise(resolve => setTimeout(resolve, 5000)),
  ])

  async function savedCourses(packs, engineHash) {
    try {
      if (!navigator.serviceWorker?.controller) return []
      const cache = await window.caches.open('dragon-tour:' + scope + 'data')
      const keys = new Set((await cache.keys()).map(request => request.url))
      if (!keys.has(scope + packs.core.url) || !keys.has(scope + 'godot.wasm.bin?v=' + engineHash)) return []
      return Object.keys(packs).filter(id => id !== 'core' && keys.has(scope + packs[id].url))
    } catch {
      return []
    }
  }

  return { ready, savedCourses, lockLandscape, requestFullscreen, setupUpdates }
})()
