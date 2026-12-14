import { Box3, MathUtils, PerspectiveCamera, Vector3, type Object3D } from 'three'

type View = 'flight' | 'landing' | 'village'

type LookoutOptions = {
  flightCamera: PerspectiveCamera
  canvas: HTMLCanvasElement
  landing?: Object3D
  villageFeatures: Object3D[]
  marker: HTMLButtonElement
  navigation: HTMLElement
  back: HTMLButtonElement
  switchView: HTMLButtonElement
  heading: HTMLElement
  reducedMotion: MediaQueryList
  onInspectChange: (active: boolean) => void
  invalidate: () => void
}

export function createCanyonLookout({
  flightCamera, canvas, landing, villageFeatures, marker, navigation, back, switchView, heading,
  reducedMotion, onInspectChange, invalidate,
}: LookoutOptions) {
  const anchor = new Vector3(20, 12.8, -77)
  landing?.getWorldPosition(anchor)
  const target = anchor.clone().add(new Vector3(11.8, 2.4, -2.5))
  const framedTarget = new Vector3()
  const markerPoint = anchor.clone().add(new Vector3(0, 5, 0))
  // Keep the nearest wharf and the last hillside roof inside the composition.
  const corners = [anchor.clone().add(new Vector3(-5.5, 3.4, 0))]
  for (const feature of villageFeatures) {
    const { min, max } = new Box3().setFromObject(feature)
    if (!Number.isFinite(min.x)) continue
    for (const x of [min.x, max.x]) for (const y of [min.y, max.y]) for (const z of [min.z, max.z]) {
      corners.push(new Vector3(x, y, z))
    }
  }
  const villageTarget = new Box3().setFromPoints(corners).getCenter(new Vector3())
  const villageEye = new Vector3(), direction = new Vector3(), right = new Vector3(), up = new Vector3()
  const relativeCorners = corners.map(corner => corner.sub(villageTarget))
  const projected = new Vector3()
  const lookoutCamera = new PerspectiveCamera(38, 1, flightCamera.near, flightCamera.far)
  const movingCamera = new PerspectiveCamera()
  let active = false
  let destination: View = 'flight'
  let blend = 0
  let wide = 0
  let frame = 0

  function update() {
    flightCamera.updateWorldMatrix(true, false)
    if (!active) {
      // A clipped landing stays reachable as an edge marker on portrait screens.
      const width = canvas.clientWidth, height = canvas.clientHeight
      projected.copy(markerPoint).project(flightCamera)
      const x = (1 + projected.x) * width / 2
      const y = (1 - projected.y) * height / 2
      marker.style.left = `${MathUtils.clamp(x, 28, width - 28)}px`
      marker.style.top = `${MathUtils.clamp(y, 66, height - 84)}px`
      marker.dataset.edge = x < 28 ? 'left' : x > width - 28 ? 'right' : ''
      marker.hidden = false
      return flightCamera
    }

    lookoutCamera.aspect = flightCamera.aspect
    // Frame the expanded landing from the front so the workshop and postal
    // counter have separate silhouettes, including on portrait screens.
    const portrait = MathUtils.clamp((1 - lookoutCamera.aspect) * 2, 0, 1)
    // Widen the portrait panorama lens before backing the camera into distant haze.
    lookoutCamera.fov = 38 + 22 * portrait * wide
    const distanceScale = Math.max(1, 1.15 / lookoutCamera.aspect)
    framedTarget.copy(target)
    framedTarget.x += 5.2 * portrait
    framedTarget.z += 1.8 * portrait
    lookoutCamera.position.set(-23 + 8 * portrait, 20, 41).multiplyScalar(distanceScale).add(framedTarget)
    if (wide > 0) {
      // Looking farther along the main street keeps its two terraces legible on a narrow screen.
      direction.set(-.72 - .53 * portrait, .88, 1 - .25 * portrait).normalize()
      right.set(direction.z, 0, -direction.x).normalize()
      up.crossVectors(direction, right)
      const tangent = Math.tan(MathUtils.degToRad(lookoutCamera.fov * .5))
      let distance = 12
      for (const corner of relativeCorners) {
        const width = Math.abs(corner.dot(right)) / (.88 * lookoutCamera.aspect)
        const height = Math.abs(corner.dot(up)) / .78
        distance = Math.max(distance, corner.dot(direction) + Math.max(width, height) / tangent)
      }
      villageEye.copy(villageTarget).addScaledVector(direction, distance)
      lookoutCamera.position.lerp(villageEye, wide)
      framedTarget.lerp(villageTarget, wide)
    }
    lookoutCamera.lookAt(framedTarget)
    lookoutCamera.updateProjectionMatrix()
    if (blend === 1) return lookoutCamera

    flightCamera.getWorldPosition(movingCamera.position)
    flightCamera.getWorldQuaternion(movingCamera.quaternion)
    movingCamera.position.lerp(lookoutCamera.position, blend)
    movingCamera.position.y += 4 * Math.sin(Math.PI * blend)
    movingCamera.quaternion.slerp(lookoutCamera.quaternion, blend)
    // The flight has a viewport-dependent lens shift. Ease that shift away
    // with the lens, so the frame does not jump as the camera first detaches.
    const from = flightCamera.projectionMatrix.elements, to = lookoutCamera.projectionMatrix.elements
    for (let i = 0; i < from.length; i++) {
      movingCamera.projectionMatrix.elements[i] = MathUtils.lerp(from[i], to[i], blend)
    }
    movingCamera.projectionMatrixInverse.copy(movingCamera.projectionMatrix).invert()
    return movingCamera
  }

  function settle() {
    blend = destination === 'flight' ? 0 : 1
    wide = destination === 'village' ? 1 : 0
    if (destination !== 'flight') {
      invalidate()
    } else {
      active = false
      navigation.hidden = true
      onInspectChange(false)
      marker.focus({ preventScroll: true })
    }
  }

  function transition(view: View, immediate = false) {
    if (destination === view) return
    destination = view
    cancelAnimationFrame(frame)
    frame = 0
    heading.textContent = view === 'village' ? '풍차 마을' : view === 'landing' ? '풍차 선착장' : '구름 협곡'
    canvas.setAttribute('aria-label', view === 'village' ? '풍차 마을과 절벽 선착장 전경'
      : view === 'landing' ? '풍차 선착장과 드래곤 우편소' : '드래곤을 따라 구름 협곡을 통과하는 비행 장면')
    switchView.textContent = view === 'village' ? '선착장 가까이' : '마을 전경'
    const url = new URL(location.href)
    if (view === 'village') url.searchParams.set('view', 'village')
    else url.searchParams.delete('view')
    if (url.href !== location.href) history.replaceState(history.state, '', url)
    if (view !== 'flight' && !active) {
      active = true
      marker.hidden = true
      navigation.hidden = false
      onInspectChange(true)
      if (!immediate) back.focus({ preventScroll: true })
    }
    const start = blend, finish = view === 'flight' ? 0 : 1
    const fromWide = wide, toWide = view === 'village' ? 1 : 0
    const duration = Math.max(1100 * Math.abs(finish - start), 600 * Math.abs(toWide - fromWide))
    if (immediate || !duration || reducedMotion.matches) {
      settle()
      return
    }
    const began = performance.now()
    function advance(now: number) {
      const t = MathUtils.clamp((now - began) / duration, 0, 1)
      if (t === 1) {
        frame = 0
        settle()
      } else {
        const eased = t * t * (3 - 2 * t)
        blend = MathUtils.lerp(start, finish, eased)
        wide = MathUtils.lerp(fromWide, toWide, eased)
        invalidate()
        frame = requestAnimationFrame(advance)
      }
    }
    frame = requestAnimationFrame(advance)
  }

  const enter = () => transition('landing')
  const leave = () => transition('flight')
  const toggleView = () => transition(destination === 'village' ? 'landing' : 'village')
  function onKey(event: KeyboardEvent) {
    if (active && event.key === 'Escape') {
      event.preventDefault()
      leave()
    }
  }
  function onMotionChange() {
    if (reducedMotion.matches && frame) {
      cancelAnimationFrame(frame)
      frame = 0
      settle()
    }
  }
  marker.addEventListener('click', enter)
  back.addEventListener('click', leave)
  switchView.addEventListener('click', toggleView)
  window.addEventListener('keydown', onKey)
  reducedMotion.addEventListener('change', onMotionChange)

  function dispose() {
    cancelAnimationFrame(frame)
    marker.removeEventListener('click', enter)
    back.removeEventListener('click', leave)
    switchView.removeEventListener('click', toggleView)
    window.removeEventListener('keydown', onKey)
    reducedMotion.removeEventListener('change', onMotionChange)
  }
  return { update, dispose, openVillage: () => transition('village', true) }
}
