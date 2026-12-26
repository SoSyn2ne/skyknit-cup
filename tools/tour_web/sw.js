/* global self, fetch, caches, Request, Response, URL, crypto */
'use strict'

// Paths are relative to this worker, even on a GitHub project subpath.
const { version, shell, binaries } = self.__TOUR_FILES__
const scope = self.registration.scope
const prefix = 'dragon-tour:' + scope
const release = prefix + 'shell:' + version
const content = prefix + 'data'
const index = new URL('index.html', scope).href
const files = new Set(shell.map(name => new URL(name, scope).href))
const artwork = [...files].filter(url => /\.(png|jpg)$/.test(url))
let artworkReady
const payloads = new Map(Object.entries(binaries).map(([name, sha]) => {
  const url = new URL(name, scope).href
  // Course names contain their hash. The Godot loader has a fixed Wasm URL.
  return [url, { sha, key: name === 'godot.wasm.bin' ? url + '?v=' + sha : url }]
}))

self.addEventListener('install', event => {
  // Get control before the first course starts downloading. A slow icon
  // must not hold up installation. Never replace the worker of an open game.
  const essential = [...files].filter(url => !artwork.includes(url))
  event.waitUntil(caches.open(release).then(cache =>
    cache.addAll(essential.map(url => new Request(url, { cache: 'no-cache' })))))
})

async function prepareArtwork() {
  const cache = await caches.open(release)
  const present = new Set((await cache.keys()).map(request => request.url))
  const missing = artwork.filter(url => !present.has(url))
  await Promise.allSettled(missing.map(url => cache.add(new Request(url, { cache: 'no-cache' }))))
}

self.addEventListener('activate', event => {
  event.waitUntil((async () => {
    await self.clients.claim()
    const old = (await caches.keys()).filter(key => key.startsWith(prefix + 'shell:') && key !== release)
    await Promise.all(old.map(key => caches.delete(key)))
    const cache = await caches.open(content)
    const keep = new Set([...payloads.values()].map(entry => entry.key))
    const obsolete = (await cache.keys()).filter(request => !keep.has(request.url))
    await Promise.all(obsolete.map(request => cache.delete(request)))
  })())
})

async function save(response, entry) {
  // A truncated HTTP 200 must never permanently break Retry. Verify the
  // original compressed bytes while the game consumes its own response.
  const bytes = await response.arrayBuffer()
  const hash = await crypto.subtle.digest('SHA-256', bytes)
  const hex = Array.from(new Uint8Array(hash), n => n.toString(16).padStart(2, '0')).join('')
  if (hex !== entry.sha) return
  const cache = await caches.open(content)
  await cache.put(entry.key, new Response(bytes, {
    headers: { 'Content-Type': 'application/octet-stream', 'Content-Length': String(bytes.byteLength) },
  }))
}

async function load(event, entry) {
  const stored = await caches.match(entry.key, { cacheName: content }).catch(() => null)
  if (stored) return stored
  const response = await fetch(event.request)
  if (response.status === 200) {
    // Quota limits and private browsing must not prevent online flight.
    event.waitUntil(save(response.clone(), entry).catch(() => {}))
  }
  return response
}

self.addEventListener('fetch', event => {
  const request = event.request
  if (request.method !== 'GET' || request.headers.has('range')) return
  const entry = payloads.get(request.url)
  if (entry) {
    // Download small previews alongside the engine, independently of gameplay.
    artworkReady ??= prepareArtwork().catch(() => {})
    event.waitUntil(artworkReady)
    event.respondWith(load(event, entry))
    return
  }
  const url = new URL(request.url)
  if (request.mode === 'navigate') url.search = ''
  const key = url.href === scope ? index : url.href
  if (!files.has(key)) return
  event.respondWith(caches.match(key, { cacheName: release }).catch(() => null)
    .then(stored => stored || fetch(request)))
})
