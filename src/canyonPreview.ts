import './canyonPreview.css'
import {
  ACESFilmicToneMapping, AdditiveBlending, AnimationMixer, BackSide, CanvasTexture, Color, DirectionalLight,
  Fog, HemisphereLight, LoopOnce, MathUtils, Mesh, PCFShadowMap, PerspectiveCamera, PointLight,
  Scene, ShaderMaterial, SphereGeometry, Sprite, SpriteMaterial, Vector3, WebGLRenderer, type Object3D,
} from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { createCanyonLookout } from './canyonLookout'
import { paintCanyonGround } from './canyonGround'
import { createCanyonWater } from './canyonWater'

const duration = 10
const canvas = document.querySelector('canvas')!
const statusPanel = document.querySelector<HTMLElement>('.canyon-status')!
const toggle = document.querySelector<HTMLButtonElement>('#canyon-toggle')!
const icon = toggle.querySelector('path')!
const seek = document.querySelector<HTMLInputElement>('#canyon-time')!
const clock = document.querySelector<HTMLElement>('#canyon-clock')!
const retry = document.querySelector<HTMLButtonElement>('#canyon-retry')!
const player = document.querySelector<HTMLElement>('.canyon-player')!
const placeName = document.querySelector('h1')!
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)')
let status: 'loading' | 'ready' | 'error' = 'loading'

function makeSky() {
  const shader = new ShaderMaterial({
    side: BackSide, depthWrite: false, toneMapped: false,
    uniforms: {
      lower: { value: new Color(0x646684) }, horizon: { value: new Color(0xd59f9e) },
      zenith: { value: new Color(0x536792) }, light: { value: new Color(0xffc08c) },
    },
    vertexShader: `
      varying vec3 skyDirection;
      void main() {
        skyDirection = position;
        vec4 clip = projectionMatrix * modelViewMatrix * vec4(position, 1.);
        gl_Position = clip.xyww;
      }
    `,
    fragmentShader: `
      varying vec3 skyDirection;
      uniform vec3 lower, horizon, zenith, light;
      void main() {
        vec3 direction = normalize(skyDirection);
        vec3 sky = mix(lower, horizon, smoothstep(-.43, -.01, direction.y));
        sky = mix(sky, zenith, smoothstep(-.04, .35, direction.y));
        float cosine = dot(direction, normalize(vec3(-.45, .21, -.87)));
        sky = mix(sky, light, .38 * smoothstep(.80, 1., cosine));
        gl_FragColor = vec4(sky, 1.);
        #include <colorspace_fragment>
      }
    `,
  })
  const sky = new Mesh(new SphereGeometry(1, 32, 16), shader)
  sky.frustumCulled = false
  sky.renderOrder = -1
  return sky
}

function lightLanding(scene: Scene) {
  const halo = document.createElement('canvas')
  halo.width = halo.height = 64
  const ctx = halo.getContext('2d')!
  const radial = ctx.createRadialGradient(32, 32, 0, 32, 32, 32)
  radial.addColorStop(0, 'rgba(255,233,174,.89)')
  radial.addColorStop(.18, 'rgba(255,192,101,.48)')
  radial.addColorStop(.48, 'rgba(255,144,65,.12)')
  radial.addColorStop(1, 'rgba(255,131,55,0)')
  ctx.fillStyle = radial
  ctx.fillRect(0, 0, 64, 64)
  const map = new CanvasTexture(halo)
  const glow = new SpriteMaterial({ map, blending: AdditiveBlending, opacity: .76, depthWrite: false, toneMapped: false })
  function lightAt(name: string, size: number, power: number, outset: number) {
    const emitter = scene.getObjectByName(name)
    if (!emitter) return
    const spill = new PointLight(0xffaf65, power, 8)
    emitter.getWorldPosition(spill.position)
    spill.position.z += outset
    const bloom = new Sprite(glow)
    bloom.position.copy(spill.position)
    bloom.scale.setScalar(size)
    scene.add(spill, bloom)
  }
  lightAt('Eastbank_beacon_lens', 3.6, 17, .12)
  lightAt('Dispatch_oculus', 2.2, 4, .36)
  return () => { map.dispose(); glow.dispose() }
}

async function start() {
  const renderer = new WebGLRenderer({ canvas, antialias: true, powerPreference: 'low-power' })
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.0
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = PCFShadowMap
  const scene = new Scene()
  const sky = makeSky()
  const hemi = new HemisphereLight(0xafc2fb, 0xa27c9f, 1.02)
  const sun = new DirectionalLight(0xffb783, 1.87)
  const rim = new DirectionalLight(0x9bbdff, .52)
  rim.position.set(57, 43, -120)
  sun.target.position.set(9, 9, -91)
  sun.position.copy(sun.target.position).add(new Vector3(-92, 68, 37))
  sun.castShadow = true
  sun.shadow.mapSize.set(2048, 2048)
  Object.assign(sun.shadow.camera, { left: -102, right: 102, top: 84, bottom: -84, near: 1, far: 253 })
  sun.shadow.camera.updateProjectionMatrix()
  sun.shadow.normalBias = .085
  sun.shadow.bias = -.00025
  sun.shadow.radius = 2
  sun.shadow.intensity = .78
  // Only the fixed architecture, ground and vegetation are in the shadow map.
  sun.shadow.autoUpdate = false
  sun.shadow.needsUpdate = true
  scene.fog = new Fog(0x978ca9, 80, 325)
  scene.add(sky, hemi, sun, sun.target, rim)

  const gltf = await new GLTFLoader().loadAsync('/artifacts/art-v2/cloud-canyon.glb')
  const authoredCamera = gltf.scene.getObjectByName('CanyonCamera')
  const candidate = authoredCamera instanceof PerspectiveCamera ? authoredCamera : gltf.cameras[0]
  if (!(candidate instanceof PerspectiveCamera) || gltf.animations.length === 0) {
    throw new Error('Missing canyon flight camera or animation')
  }
  const camera = candidate
  scene.add(gltf.scene)
  const groundFinish = paintCanyonGround(gltf.scene)
  const updateWater = createCanyonWater(gltf.scene)
  const disposeLamps = lightLanding(scene)
  const gate = gltf.scene.getObjectByName('FlightGate')
  const dragon = gltf.scene.getObjectByName('DragonRoot')
  const flightMarkers = gltf.scene.children.filter(child =>
    child === dragon || /^(FlightGate|Wind_silk)/.test(child.name))
  gltf.scene.traverse(object => {
    if (!(object instanceof Mesh)) return
    const name = object.name || object.parent?.name || ''
    if (/^(High_cloud|Rolling_cloud|Eastbank_falls|Wind_silk|FlightGate)/.test(name)) return
    object.receiveShadow = true
    object.castShadow = !/^(Dragon_|WindmillRotor)/.test(name)
  })
  dragon?.traverse(object => { object.castShadow = false })
  const mixer = new AnimationMixer(gltf.scene)
  const actions = gltf.animations.map(clip => {
    const action = mixer.clipAction(clip).setLoop(LoopOnce, 1)
    action.clampWhenFinished = true
    return action.play()
  })
  const originalFov = camera.fov
  camera.far = Math.max(900, camera.far)
  let time = 0
  let playing = !reducedMotion.matches
  let frame = 0
  let lastTick: number | undefined
  let previousLabel = ''
  let resumeFlight = false
  let renderedCamera = camera
  const villageFeatures: Object3D[] = []
  gltf.scene.traverse(object => {
    if (/^Village_(house_\d+|square)$/.test(object.name)) villageFeatures.push(object)
  })
  const lookout = createCanyonLookout({
    flightCamera: camera, canvas, reducedMotion, landing: gltf.scene.getObjectByName('Mill_landing'),
    villageFeatures, heading: placeName,
    navigation: document.querySelector<HTMLElement>('.lookout-actions')!,
    marker: document.querySelector<HTMLButtonElement>('#canyon-lookout')!,
    back: document.querySelector<HTMLButtonElement>('#canyon-back')!,
    switchView: document.querySelector<HTMLButtonElement>('#canyon-view')!,
    invalidate: render,
    onInspectChange(active) {
      for (const object of flightMarkers) object.visible = !active
      if (active) {
        resumeFlight = playing
        playing = false
      } else {
        playing = resumeFlight && !reducedMotion.matches
      }
      player.hidden = active
      refreshPlayback()
    },
  })

  function render() {
    // A clip may finish before the camera. Re-enable it when seeking backwards.
    for (const action of actions) action.paused = false
    mixer.setTime(time)
    updateWater(reducedMotion.matches ? 0 : time)
    renderedCamera = lookout.update()
    renderedCamera.getWorldPosition(sky.position)
    renderer.render(scene, renderedCamera)
    seek.value = time.toFixed(2)
    seek.setAttribute('aria-valuetext', `${time.toFixed(1)}초 / 10초`)
    clock.textContent = `0:${Math.floor(time).toString().padStart(2, '0')} / 0:10`
    const label = playing ? '일시정지' : time === duration ? '다시 보기' : '재생'
    if (previousLabel !== label) {
      toggle.title = label
      toggle.setAttribute('aria-label', label)
      icon.setAttribute('d', playing ? 'M6 4h4v16H6zm8 0h4v16h-4z' : time === duration
        ? 'M12 4a8 8 0 1 1-7.6 10.5l2-.6A6 6 0 1 0 12 6H9.4l2.1 2.1L10 9.6 5.4 5 10 .4l1.5 1.5L9.4 4z'
        : 'M7 4l13 8-13 8z')
      previousLabel = label
    }
  }

  function tick(now: number) {
    frame = 0
    if (lastTick !== undefined) time = Math.min(duration, time + (now - lastTick) / 1000)
    lastTick = now
    if (time === duration) playing = false
    render()
    if (playing && !document.hidden) frame = requestAnimationFrame(tick)
  }

  function refreshPlayback() {
    cancelAnimationFrame(frame)
    frame = 0
    lastTick = undefined
    render()
    if (playing && !document.hidden) frame = requestAnimationFrame(tick)
  }

  function resize() {
    const width = canvas.clientWidth, height = canvas.clientHeight
    if (!width || !height) return
    camera.aspect = width / height
    const tanHalfFov = Math.tan(MathUtils.degToRad(originalFov * .5))
    // Preserve the ring diameter on short screens and keep both wing tips on portrait.
    const shortScreenScale = Math.min(1, height / 505)
    const portraitScale = Math.max(1, .64 / camera.aspect)
    camera.fov = MathUtils.radToDeg(2 * Math.atan(tanHalfFov * shortScreenScale * portraitScale))
    const shift = .61 * (1 - shortScreenScale) + (camera.aspect < 1 ? .03 : 0)
    camera.setViewOffset(width, height, 0, height * shift, width, height)
    camera.updateProjectionMatrix()
    renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5))
    renderer.setSize(width, height, false)
    render()
  }

  toggle.addEventListener('click', () => {
    if (time === duration) time = 0
    playing = !playing
    refreshPlayback()
  })
  seek.addEventListener('input', () => {
    playing = false
    time = MathUtils.clamp(seek.valueAsNumber, 0, duration)
    refreshPlayback()
  })
  reducedMotion.addEventListener('change', () => {
    if (reducedMotion.matches) { playing = false; refreshPlayback() }
  })
  document.addEventListener('visibilitychange', refreshPlayback)
  addEventListener('resize', resize)
  addEventListener('pagehide', event => {
    if (event.persisted) return
    cancelAnimationFrame(frame)
    lookout.dispose()
    disposeLamps()
    groundFinish?.dispose()
    mixer.stopAllAction()
    renderer.dispose()
  }, { once: true })
  toggle.disabled = false
  seek.disabled = false
  status = 'ready'
  statusPanel.hidden = true
  canvas.setAttribute('aria-busy', 'false')
  resize()
  if (new URLSearchParams(location.search).get('view') === 'village') lookout.openVillage()
  refreshPlayback()

  if (import.meta.env.DEV) {
    const point = new Vector3()
    const wings = ['Dragon_Wing_L', 'Dragon_Wing_R'].map(name => gltf.scene.getObjectByName(name))
    function project(object?: Object3D) {
      if (!object) return null
      let left = Infinity, right = -Infinity, top = Infinity, bottom = -Infinity
      object.traverseVisible(child => {
        if (!(child instanceof Mesh)) return
        const positions = child.geometry.getAttribute('position')
        for (let index = 0; index < positions.count; index++) {
          child.getVertexPosition(index, point).applyMatrix4(child.matrixWorld).project(renderedCamera)
          if (point.z < -1 || point.z > 1) continue
          const x = (point.x + 1) * .5, y = (1 - point.y) * .5
          left = Math.min(left, x); right = Math.max(right, x)
          top = Math.min(top, y); bottom = Math.max(bottom, y)
        }
      })
      if (!Number.isFinite(left)) return null
      return { center: { x: (left + right) / 2, y: (top + bottom) / 2 }, bounds: { left, right, top, bottom } }
    }
    Object.defineProperty(window, '__CANYON_PREVIEW_TEST__', { configurable: true, value: {
      snapshot: () => ({ status, time, duration, playing, triangles: renderer.info.render.triangles,
        gate: project(gate), dragon: project(dragon),
        wingFlex: wings.map(wing => wing instanceof Mesh ? [...(wing.morphTargetInfluences ?? [])] : []) }),
      villageBounds: () => villageFeatures.map(feature => ({ name: feature.name, bounds: project(feature)?.bounds })),
    } })
  }
}

void start().catch(() => {
  status = 'error'
  statusPanel.querySelector('span')!.textContent = '비행 장면을 열 수 없습니다.'
  canvas.setAttribute('aria-busy', 'false')
  retry.hidden = false
  retry.onclick = () => location.reload()
})
