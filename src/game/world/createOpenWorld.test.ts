import * as THREE from 'three'
import { describe, expect, it, vi } from 'vitest'

import {
  createOpenWorld,
  type OpenWorldAssetLoader,
} from './createOpenWorld'
import { getWindmillVillageGroundHeight, WINDMILL_VILLAGE_PAD } from './windmillVillage'

interface Deferred<T> {
  readonly promise: Promise<T>
  resolve(value: T): void
  reject(reason: unknown): void
}

function deferred<T>(): Deferred<T> {
  let resolve!: (value: T) => void
  let reject!: (reason: unknown) => void
  const promise = new Promise<T>((onResolve, onReject) => {
    resolve = onResolve
    reject = onReject
  })
  return { promise, resolve, reject }
}

function createAsset(name: string): THREE.Group {
  const asset = new THREE.Group()
  asset.name = name
  const mesh = new THREE.Mesh(
    new THREE.BoxGeometry(1, 1, 1),
    new THREE.MeshStandardMaterial(),
  )
  mesh.name = `${name}_Mesh`
  asset.add(mesh)
  return asset
}

async function settleLoads(): Promise<void> {
  await Promise.resolve()
  await Promise.resolve()
}

describe('open-world region GLB streaming', () => {
  it('samples the two village terraces and leaves open sky outside the authored bank', () => {
    expect(getWindmillVillageGroundHeight(497, -585)).toBeCloseTo(14, 0)
    expect(getWindmillVillageGroundHeight(525.5, -582.5)).toBeGreaterThan(19)
    expect(getWindmillVillageGroundHeight(500, -780)).toBeNull()
    expect(getWindmillVillageGroundHeight(450, -575)).toBeNull()
    expect(getWindmillVillageGroundHeight(471.4, -568.9) ?? -100).toBeLessThan(WINDMILL_VILLAGE_PAD.position.y)
  })
  it('keeps a visible launch platform when both canyon asset requests fail', async () => {
    const scene = new THREE.Scene()
    const world = createOpenWorld(scene, { assetLoader: { load: () => Promise.reject(new Error('offline')) } })
    world.update(WINDMILL_VILLAGE_PAD.position, 0)
    await settleLoads()
    const plank = scene.getObjectByName('VillageLaunchFallback')
    expect(plank?.getWorldPosition(new THREE.Vector3()).toArray()).toEqual([471.4, 14.44, -568.9])
    expect(world.debugSnapshot().regionAssets).toEqual([{ id: 'wind-canyon', lod: 'high', status: 'fallback' }])
    world.dispose()
  })
  it('streams the windmill village with its canyon LOD and plays its authored animation', async () => {
    const scene = new THREE.Scene()
    const rotor = new THREE.Object3D()
    rotor.name = 'WindmillRotor'
    const village = createAsset('Eastbank_Village')
    village.add(rotor)
    village.animations = [new THREE.AnimationClip('WindmillRotor', 2, [
      new THREE.NumberKeyframeTrack('WindmillRotor.rotation[z]', [0, 2], [0, 2]),
    ])]
    const load = vi.fn(async (url: string) => url.endsWith('.gz') ? village : createAsset('Canyon'))
    const world = createOpenWorld(scene, { qualityTier: 'low', assetLoader: { load } })
    world.update({ x: 472, y: 16, z: -569 }, 0)
    await settleLoads()
    world.update({ x: 472, y: 16, z: -569 }, 1)
    expect(load).toHaveBeenCalledWith('/assets/models/world/windmill-village-low.glb.gz')
    expect(village.getWorldPosition(new THREE.Vector3()).toArray()).toEqual([500, 14, -582])
    expect(rotor.rotation.z).toBeCloseTo(1)
    world.clear()
    expect(scene.getObjectByName('Eastbank_Village')).toBeUndefined()
    world.dispose()
  })
  it('uses vertex-lit village art on low and retains the authored lighting on high', async () => {
    const scene = new THREE.Scene()
    const sky = new THREE.HemisphereLight(), key = new THREE.DirectionalLight(), rim = new THREE.DirectionalLight()
    sky.name = 'RC7_DawnFillLight'
    key.name = 'RC7_DawnKeyLight'
    rim.name = 'RC7_SkyRimLight'
    scene.add(sky, key, rim)
    const village = (url: string) => {
      const group = new THREE.Group()
      const mesh = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true }))
      mesh.name = url
      group.add(mesh)
      return group
    }
    const world = createOpenWorld(scene, { assetLoader: { load: async url => village(url) } })
    world.update(WINDMILL_VILLAGE_PAD.position, 0)
    await settleLoads()
    const villageMesh = (lod: string) =>
      scene.getObjectByName(`/assets/models/world/windmill-village-${lod}.glb.gz`) as THREE.Mesh
    const high = villageMesh('high')
    const disposeHigh = vi.spyOn(high.material as THREE.Material, 'dispose')
    expect(high.material).toBeInstanceOf(THREE.MeshStandardMaterial)
    world.setQuality('low')
    expect(high.parent).not.toBeNull()
    await settleLoads()
    expect(disposeHigh).toHaveBeenCalledOnce()
    expect(villageMesh('low').material).toBeInstanceOf(THREE.MeshBasicMaterial)
    const lowCanyon = scene.getObjectByName('/assets/models/world/wind-canyon-low.glb') as THREE.Mesh
    expect(lowCanyon.material).toBeInstanceOf(THREE.MeshStandardMaterial)
    world.dispose()
  })
  it.each(['high', 'low'] as const)('drives the %s waterfall from simulation time and respects reduced motion', async qualityTier => {
    const falls = new THREE.Mesh(new THREE.PlaneGeometry(2, 5), new THREE.MeshStandardMaterial())
    falls.name = 'Eastbank_falls'
    const village = new THREE.Group()
    village.add(falls)
    let reduced = false
    const world = createOpenWorld(new THREE.Scene(), {
      qualityTier, reducedMotion: () => reduced,
      assetLoader: { load: async url => url.endsWith('.gz') ? village : createAsset(url) },
    })
    world.update(WINDMILL_VILLAGE_PAD.position, 0)
    await settleLoads()
    const shader = { ...THREE.ShaderLib.standard, uniforms: THREE.UniformsUtils.clone(THREE.ShaderLib.standard.uniforms) } as Parameters<THREE.Material['onBeforeCompile']>[0]
    falls.material.onBeforeCompile(shader, {} as THREE.WebGLRenderer)
    world.update(WINDMILL_VILLAGE_PAD.position, 1.25)
    expect(shader.uniforms.riverSeconds.value).toBe(1.25)
    reduced = true
    world.update(WINDMILL_VILLAGE_PAD.position, 2)
    expect(shader.uniforms.riverSeconds.value).toBe(0)
    expect(falls.castShadow).toBe(false)
    world.dispose()
  })
  it('uses vertex-lit static festival materials with the dawn rig and owns replacements exactly once', async () => {
    const scene = new THREE.Scene()
    const hemisphere = new THREE.HemisphereLight(); hemisphere.name = 'RC7_DawnFillLight'
    const key = new THREE.DirectionalLight(); key.name = 'RC7_DawnKeyLight'
    const rim = new THREE.DirectionalLight(); rim.name = 'RC7_SkyRimLight'
    scene.add(hemisphere, key, rim)
    const source = new THREE.MeshStandardMaterial({ color: 0x56789a, vertexColors: true, side: THREE.DoubleSide })
    const sourceDispose = vi.spyOn(source, 'dispose')
    const geometry = new THREE.BoxGeometry()
    const geometryDispose = vi.spyOn(geometry, 'dispose')
    const first = new THREE.Mesh(geometry, source)
    const second = new THREE.Mesh(geometry, source)
    const asset = new THREE.Group(); asset.add(first, second)
    const world = createOpenWorld(scene, { assetLoader: { load: async () => asset } })
    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()
    expect(first.material).toBeInstanceOf(THREE.MeshBasicMaterial)
    expect(second.material).toBe(first.material)
    expect(first.material.color.getHex()).toBe(0x56789a)
    expect(first.material.side).toBe(THREE.DoubleSide)
    expect(first.geometry).toBe(geometry)
    expect(sourceDispose).toHaveBeenCalledOnce()
    const convertedDispose = vi.spyOn(first.material, 'dispose')
    world.dispose()
    expect(sourceDispose).toHaveBeenCalledOnce()
    expect(convertedDispose).toHaveBeenCalledOnce()
    expect(geometryDispose).toHaveBeenCalledOnce()
  })
  it('does not traverse loaded region objects during a steady-state update', async () => {
    const asset = createAsset('SteadyStateAsset')
    const beacon = new THREE.Object3D()
    beacon.userData.animate = 'beacon'
    const wind = new THREE.Object3D()
    wind.userData.animate = 'wind'
    const rune = new THREE.Object3D()
    rune.userData.animate = 'rune'
    asset.add(beacon, wind, rune)
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: async () => asset },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()

    const traverse = vi.spyOn(THREE.Object3D.prototype, 'traverse')
    world.update({ x: 0, y: 8, z: -40 }, 1)
    expect(world.getLoadedRegionIds()).toEqual(['festival-hub'])
    expect(beacon.rotation.y).toBe(0.75)
    expect(wind.rotation.z).toBe(0.45)
    expect(rune.rotation.z).toBe(-0.24)

    expect(traverse).not.toHaveBeenCalled()
    traverse.mockRestore()
    world.dispose()
  })

  it('does not traverse loaded region objects while reading a debug snapshot', async () => {
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: async () => createAsset('DebugSnapshotAsset') },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()

    const traverse = vi.spyOn(THREE.Object3D.prototype, 'traverse')
    expect(world.debugSnapshot().meshCount).toBe(1)

    expect(traverse).not.toHaveBeenCalled()
    traverse.mockRestore()
    world.dispose()
  })

  it('replaces the volcanic lava surface once and advances its shader time', async () => {
    const originalMaterial = new THREE.MeshStandardMaterial({ color: 0xff3b12 })
    const disposeOriginal = vi.spyOn(originalMaterial, 'dispose')
    const asset = new THREE.Group()
    const lava = new THREE.Mesh(
      new THREE.CircleGeometry(12, 24),
      originalMaterial,
    )
    lava.name = 'LavaSurface'
    asset.add(lava)
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: async () => asset },
    })

    world.update({ x: -240, y: 28, z: -820 }, 0)
    await settleLoads()

    expect(lava.material).toBeInstanceOf(THREE.ShaderMaterial)
    expect(disposeOriginal).toHaveBeenCalledOnce()
    if (!(lava.material instanceof THREE.ShaderMaterial)) {
      throw new Error('volcanic lava material was not installed')
    }
    const lavaMaterial = lava.material
    expect(lavaMaterial.uniforms.uTime.value).toBe(0)
    expect(lavaMaterial.uniforms.fogColor).toBeDefined()
    expect(lavaMaterial.uniforms.fogNear).toBeDefined()
    expect(lavaMaterial.uniforms.fogFar).toBeDefined()
    expect(lavaMaterial.fragmentShader).toContain('lavaColor *= vColor.rgb')
    expect(lavaMaterial.fragmentShader).not.toContain('lavaColor *= vColor;')
    expect(lavaMaterial.vertexShader).toContain('position.z * 0.13')
    expect(lavaMaterial.vertexShader).toContain('position.z * 0.27')
    expect(lavaMaterial.vertexShader).not.toContain('position.y * 0.13')
    expect(lavaMaterial.fragmentShader).not.toContain('sin(')
    expect(lavaMaterial.side).toBe(THREE.FrontSide)

    world.update({ x: -240, y: 28, z: -820 }, 2.5)
    expect(lavaMaterial.uniforms.uTime.value).toBe(2.5)

    world.dispose()
  })

  it('reuses lightweight authored volcanic materials without dynamic terrain shadows', async () => {
    const texture = new THREE.Texture()
    const source = new THREE.MeshStandardMaterial({
      color: 0x231b28,
      emissive: 0x2a0700,
      emissiveIntensity: 0.42,
      map: texture,
      opacity: 0.86,
      transparent: true,
      side: THREE.DoubleSide,
      vertexColors: true,
    })
    source.name = 'M_Volcanic_Basalt'
    const disposeSource = vi.spyOn(source, 'dispose')
    const asset = new THREE.Group()
    const caldera = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), source)
    caldera.name = 'VolcanoCaldera'
    const islands = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), source)
    islands.name = 'ObsidianIslands'
    const landingPad = new THREE.Mesh(
      new THREE.BoxGeometry(1, 1, 1),
      new THREE.MeshStandardMaterial(),
    )
    landingPad.name = 'LandingPad'
    asset.add(caldera, islands, landingPad)
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: async () => asset },
    })

    world.update({ x: -240, y: 28, z: -820 }, 0)
    await settleLoads()

    const convertedMaterial = caldera.material as THREE.Material
    expect(convertedMaterial).toBeInstanceOf(THREE.MeshLambertMaterial)
    expect(islands.material).toBe(caldera.material)
    expect(disposeSource).toHaveBeenCalledOnce()
    if (!(convertedMaterial instanceof THREE.MeshLambertMaterial)) {
      throw new Error('volcanic authored material was not converted')
    }
    const converted = convertedMaterial
    expect(converted.name).toBe('M_Volcanic_Basalt_Lambert')
    expect(converted.color.getHex()).toBe(0x231b28)
    expect(converted.emissive.getHex()).toBe(0x2a0700)
    expect(converted.emissiveIntensity).toBe(0.42)
    expect(converted.map).toBe(texture)
    expect(converted.opacity).toBe(0.86)
    expect(converted.transparent).toBe(true)
    expect(converted.side).toBe(THREE.FrontSide)
    expect(converted.vertexColors).toBe(true)
    expect(caldera.castShadow).toBe(false)
    expect(caldera.receiveShadow).toBe(false)
    expect(landingPad.castShadow).toBe(false)
    expect(landingPad.receiveShadow).toBe(true)

    world.dispose()
  })

  it('tints festival lanterns away from the collectible coin palette', async () => {
    const sharedGold = new THREE.MeshStandardMaterial({ color: 0xffd96a })
    const asset = new THREE.Group()
    const accent = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), sharedGold)
    accent.name = 'FestivalAccents__festival_hub_high_Mesh'
    const lanterns = new THREE.Mesh(
      new THREE.SphereGeometry(1),
      sharedGold,
    )
    lanterns.name = 'FestivalLanterns__festival_hub_high_Mesh'
    asset.add(accent, lanterns)
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: async () => asset },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()

    expect(lanterns.material).not.toBe(sharedGold)
    expect((lanterns.material as THREE.MeshStandardMaterial).color.getHex())
      .toBe(0xd85a43)
    expect(accent.material).toBe(sharedGold)

    world.dispose()
  })

  it('loads, retains, and removes the current quality asset by distance', async () => {
    const scene = new THREE.Scene()
    const load = vi.fn((url: string) =>
      Promise.resolve(createAsset(`Asset_${url}`)),
    )
    const world = createOpenWorld(scene, {
      qualityTier: 'high',
      assetLoader: { load },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    expect(world.debugSnapshot()).toMatchObject({
      loadedRegionIds: ['festival-hub'],
      regionGroupCount: 1,
      qualityTier: 'high',
      regionAssets: [
        { id: 'festival-hub', lod: 'high', status: 'loading' },
      ],
    })
    expect(load).toHaveBeenCalledWith(
      '/assets/models/world/festival-hub-high.glb',
    )

    await settleLoads()
    expect(scene.getObjectByName('RC5_Region_festival-hub')).toBeDefined()
    const highMesh = scene.getObjectByName(
      'Asset_/assets/models/world/festival-hub-high.glb_Mesh',
    ) as THREE.Mesh
    expect(highMesh.castShadow).toBe(true)
    expect(highMesh.receiveShadow).toBe(true)
    expect(world.debugSnapshot().regionAssets).toEqual([
      { id: 'festival-hub', lod: 'high', status: 'loaded' },
    ])

    world.update({ x: 0, y: 8, z: 440 }, 1)
    expect(world.debugSnapshot().loadedRegionIds).toEqual(['festival-hub'])

    world.update({ x: 500, y: 24, z: -680 }, 2)
    await settleLoads()
    expect(world.debugSnapshot().loadedRegionIds).toEqual(['wind-canyon'])
    expect(scene.getObjectByName('RC5_Region_festival-hub')).toBeUndefined()
    expect(scene.getObjectByName('RC5_Region_wind-canyon')).toBeDefined()

    world.dispose()
    expect(world.debugSnapshot().regionGroupCount).toBe(0)
  })

  it('clears loaded regions for a mode transition and can stream them again', async () => {
    const scene = new THREE.Scene()
    const load = vi.fn(async (url: string) => createAsset(url))
    const world = createOpenWorld(scene, {
      qualityTier: 'high',
      assetLoader: { load },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()
    expect(world.debugSnapshot().regionAssets).toEqual([
      { id: 'festival-hub', lod: 'high', status: 'loaded' },
    ])

    world.clear()
    expect(world.debugSnapshot().loadedRegionIds).toEqual([])
    expect(scene.getObjectByName('RC5_Region_festival-hub')).toBeUndefined()

    world.update({ x: 0, y: 8, z: -40 }, 1)
    await settleLoads()
    expect(load).toHaveBeenCalledTimes(2)
    expect(world.debugSnapshot().regionAssets).toEqual([
      { id: 'festival-hub', lod: 'high', status: 'loaded' },
    ])
  })

  it('replaces loaded region art when the quality tier changes', async () => {
    const scene = new THREE.Scene()
    const assets: THREE.Group[] = []
    const loader: OpenWorldAssetLoader = {
      load: async (url) => {
        const asset = createAsset(url)
        assets.push(asset)
        return asset
      },
    }
    const world = createOpenWorld(scene, {
      qualityTier: 'high',
      assetLoader: loader,
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()
    const highMesh = assets[0].getObjectByName(
      '/assets/models/world/festival-hub-high.glb_Mesh',
    ) as THREE.Mesh
    const disposeHigh = vi.spyOn(highMesh.geometry, 'dispose')

    world.setQuality('low')
    await settleLoads()

    expect(disposeHigh).toHaveBeenCalledOnce()
    expect(world.debugSnapshot()).toMatchObject({
      qualityTier: 'low',
      regionAssets: [
        { id: 'festival-hub', lod: 'low', status: 'loaded' },
      ],
    })
    expect(scene.getObjectByName(
      '/assets/models/world/festival-hub-low.glb',
    )).toBeDefined()
    const lowMesh = scene.getObjectByName(
      '/assets/models/world/festival-hub-low.glb_Mesh',
    ) as THREE.Mesh
    expect(lowMesh.castShadow).toBe(false)
    expect(lowMesh.receiveShadow).toBe(false)
  })

  it('uses low art for distant regions and restores high art when close', async () => {
    const load = vi.fn(async (url: string) => createAsset(url))
    const world = createOpenWorld(new THREE.Scene(), {
      qualityTier: 'high',
      assetLoader: { load },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-high.glb',
    )

    world.update({ x: 0, y: 8, z: 400 }, 1)
    expect(world.debugSnapshot().regionAssets).toEqual([
      { id: 'festival-hub', lod: 'low', status: 'loading' },
    ])
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-low.glb',
    )

    world.update({ x: 0, y: 8, z: -40 }, 2)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-high.glb',
    )
  })

  it('uses the 220 enter and 260 exit radii for a newly loaded region', async () => {
    const load = vi.fn(async (url: string) => createAsset(url))
    const world = createOpenWorld(new THREE.Scene(), {
      qualityTier: 'high',
      assetLoader: { load },
    })

    world.update({ x: 0, y: 8, z: 181 }, 0)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-low.glb',
    )

    world.update({ x: 0, y: 8, z: 179 }, 1)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-high.glb',
    )

    world.update({ x: 0, y: 8, z: 219 }, 2)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-high.glb',
    )

    world.update({ x: 0, y: 8, z: 221 }, 3)
    await settleLoads()
    expect(load).toHaveBeenLastCalledWith(
      '/assets/models/world/festival-hub-low.glb',
    )
  })

  it('disposes a stale asset that resolves after its region unloaded', async () => {
    const pending = deferred<THREE.Group>()
    const staleAsset = createAsset('StaleFestivalAsset')
    const staleMesh = staleAsset.getObjectByName(
      'StaleFestivalAsset_Mesh',
    ) as THREE.Mesh
    const disposeGeometry = vi.spyOn(staleMesh.geometry, 'dispose')
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: (url) => url.includes('festival-hub') ? pending.promise : Promise.resolve(createAsset(url)) },
    })

    world.update({ x: 0, y: 8, z: -40 }, 0)
    world.update({ x: 500, y: 24, z: -680 }, 1)
    pending.resolve(staleAsset)
    await settleLoads()

    expect(disposeGeometry).toHaveBeenCalledOnce()
    expect(world.debugSnapshot().loadedRegionIds).toEqual(['wind-canyon'])
  })

  it('installs a minimal landing-pad fallback when a GLB fails', async () => {
    const world = createOpenWorld(new THREE.Scene(), {
      assetLoader: { load: () => Promise.reject(new Error('offline')) },
    })

    world.update({ x: 430, y: 28, z: 190 }, 0)
    await settleLoads()

    expect(world.debugSnapshot()).toMatchObject({
      loadedRegionIds: ['cloud-ruins'],
      regionAssets: [
        { id: 'cloud-ruins', lod: 'high', status: 'fallback' },
      ],
    })
  })
})
