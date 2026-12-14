import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'

import { QA_MODE } from '../../qaMode'

import {
  CHARACTER_ACCESSORIES,
  CHARACTER_CATALOG,
  CHARACTER_PALETTES,
  normalizeCharacterLoadout,
  type CharacterAccessoryDefinition,
  type CharacterId,
  type CharacterLoadout,
  type CharacterMotionProfile,
  type CharacterPaletteDefinition,
} from '../customization/characterCatalog'
import {
  getVisualPitchRadians,
  type FlightState,
} from '../flight/flightModel'
import type { DragonPoseState } from './dragonPose'

export interface DragonPalette {
  readonly ink: string
  readonly dragonEmber: string
  readonly wingGold: string
  readonly collisionCoral: string
}

export type DragonAppearance = 'player' | 'ghost'
export type GhostDragonDetail = 'asset' | 'echo'

export interface CreateDragonOptions {
  readonly appearance?: DragonAppearance
  readonly ghostDetail?: GhostDragonDetail
  readonly loadout?: CharacterLoadout
}

export const GHOST_DRAGON_VISUAL_SPEC = Object.freeze({
  teal: '#62e9df',
  opacity: 0.32,
  emissiveIntensity: 0.72,
  renderOrder: 4,
})

export interface DragonDebugSnapshot {
  readonly appearance: DragonAppearance
  readonly ghostDetail: GhostDragonDetail
  readonly loadout: CharacterLoadout
  readonly source: 'fallback' | 'glb'
  readonly meshCount: number
  readonly tailSegmentCount: number
  readonly expressionNodeCount: number
  readonly breathScale: number
  readonly blinkAmount: number
  readonly jawOpenRadians: number
  readonly shadowsEnabled: boolean
  readonly volcanicReactionIntensity: number
  readonly volcanicReactionRole: VolcanicReactionRole
}

export type VolcanicReactionRole = 'body' | 'membrane'

export interface DragonVisual {
  readonly movementRoot: THREE.Group
  readonly ready: Promise<'fallback' | 'glb'>
  readWingTips(left: THREE.Vector3, right: THREE.Vector3): boolean
  update(
    flight: FlightState,
    pose: DragonPoseState,
  ): void
  setShadows(enabled: boolean): void
  setGhostOpacity(opacity: number): void
  setVolcanicReaction(intensity: number): void
  debugSnapshot(): DragonDebugSnapshot
  dispose(): void
}

interface RigParts {
  readonly bodyRoot: THREE.Object3D
  readonly leftWing: THREE.Object3D
  readonly rightWing: THREE.Object3D
  readonly head: THREE.Object3D
  readonly tail: readonly THREE.Object3D[]
  readonly jaw: THREE.Object3D | null
  readonly eyes: readonly THREE.Object3D[]
  readonly flexibleWings: readonly [readonly THREE.Mesh[], readonly THREE.Mesh[]]
  readonly hindLegs: readonly THREE.Object3D[]
  readonly foreLegs: readonly THREE.Object3D[]
  readonly materialStates: readonly MaterialState[]
}

interface MaterialState {
  readonly material: THREE.MeshStandardMaterial
  readonly emissive: THREE.Color
  readonly emissiveIntensity: number
  readonly role: CharacterMaterialRole | null
}

interface VolcanicReactionSpec {
  readonly role: VolcanicReactionRole
  readonly color: THREE.ColorRepresentation
  readonly strengths: Readonly<Record<CharacterMaterialRole, number>>
}

const VOLCANIC_REACTION_SPECS: Readonly<
  Record<CharacterId, VolcanicReactionSpec>
> = Object.freeze({
  'sunrise-dragon': Object.freeze({
    role: 'body',
    color: '#ffb35c',
    strengths: Object.freeze({ body: 1, membrane: 0.3, glow: 0.75 }),
  }),
  'ember-phoenix': Object.freeze({
    role: 'body',
    color: '#ff6a2e',
    strengths: Object.freeze({ body: 1, membrane: 0.62, glow: 0.9 }),
  }),
  'storm-white-tiger': Object.freeze({
    role: 'membrane',
    color: '#63f3ef',
    strengths: Object.freeze({ body: 0.2, membrane: 1, glow: 0.82 }),
  }),
})

interface GuardianMotionProfile {
  readonly wingFlapScale: number
  readonly wingFoldScale: number
  readonly wingSpreadScale: number
  readonly headPitchScale: number
  readonly headYawScale: number
  readonly tailYawScale: number
  readonly tailPitchScale: number
  readonly jawScale: number
  readonly bodyBobScale: number
  readonly bodyPitchScale: number
  readonly breathScale: number
  readonly bankScale: number
}

const GUARDIAN_MOTION_PROFILES: Readonly<
  Record<CharacterMotionProfile, GuardianMotionProfile>
> = Object.freeze({
  dragon: Object.freeze({
    wingFlapScale: 1,
    wingFoldScale: 1,
    wingSpreadScale: 1,
    headPitchScale: 1,
    headYawScale: 1,
    tailYawScale: 1,
    tailPitchScale: 1,
    jawScale: 1,
    bodyBobScale: 1,
    bodyPitchScale: 1,
    breathScale: 1,
    bankScale: 1,
  }),
  avian: Object.freeze({
    wingFlapScale: 1.18,
    wingFoldScale: 0.82,
    wingSpreadScale: 1.16,
    headPitchScale: 0.8,
    headYawScale: 0.78,
    tailYawScale: 1.25,
    tailPitchScale: 0.85,
    jawScale: 0.65,
    bodyBobScale: 0.45,
    bodyPitchScale: 0.82,
    breathScale: 0.78,
    bankScale: 0.9,
  }),
  feline: Object.freeze({
    wingFlapScale: 0.92,
    wingFoldScale: 0.9,
    wingSpreadScale: 0.74,
    headPitchScale: 0.6,
    headYawScale: 1.12,
    tailYawScale: 0.9,
    tailPitchScale: 1.2,
    jawScale: 0.8,
    bodyBobScale: 0.18,
    bodyPitchScale: 1.12,
    breathScale: 0.4,
    bankScale: 0.45,
  }),
})

function captureMaterialStates(
  root: THREE.Object3D,
): readonly MaterialState[] {
  const states = new Map<THREE.MeshStandardMaterial, MaterialState>()
  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    for (const material of materials) {
      if (!(material instanceof THREE.MeshStandardMaterial)) continue
      const role = getCharacterMaterialRole(object, material)
      const existing = states.get(material)
      if (existing !== undefined && (existing.role !== null || role === null)) {
        continue
      }
      states.set(material, {
        material,
        emissive: material.emissive.clone(),
        emissiveIntensity: material.emissiveIntensity,
        role,
      })
    }
  })
  return [...states.values()]
}

type CharacterMaterialRole = 'body' | 'membrane' | 'glow'

function getCharacterMaterialRoleForName(
  roleName: string,
): CharacterMaterialRole | null {
  if (/glow|rune|emissive/i.test(roleName)) return 'glow'
  if (/membrane|wing|feather|fin|gold/i.test(roleName)) {
    return 'membrane'
  }
  if (/body|ember|hide|fur|scale|plumage/i.test(roleName)) return 'body'
  return null
}

function getCharacterMaterialRole(
  object: THREE.Object3D,
  material: THREE.Material,
): CharacterMaterialRole | null {
  return getCharacterMaterialRoleForName(`${object.name} ${material.name}`)
}

function setTintableMaterialColor(
  material: THREE.Material,
  color: THREE.ColorRepresentation,
  strength = 1,
): void {
  if (
    material instanceof THREE.MeshStandardMaterial ||
    material instanceof THREE.MeshBasicMaterial ||
    material instanceof THREE.MeshLambertMaterial ||
    material instanceof THREE.MeshPhongMaterial ||
    material instanceof THREE.MeshToonMaterial ||
    material instanceof THREE.MeshMatcapMaterial
  ) {
    material.color.lerp(new THREE.Color(color), strength)
  }
}

function applyCharacterPalette(
  root: THREE.Object3D,
  palette: CharacterPaletteDefinition,
  bodyTintStrength: number,
): void {
  const replacements = new Map<
    THREE.Material,
    Map<CharacterMaterialRole, THREE.Material>
  >()

  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return

    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    const tintedMaterials = materials.map((source) => {
      const role = getCharacterMaterialRole(object, source)
      if (role === null) return source

      let roleReplacements = replacements.get(source)
      if (roleReplacements === undefined) {
        roleReplacements = new Map()
        replacements.set(source, roleReplacements)
      }
      const existing = roleReplacements.get(role)
      if (existing !== undefined) return existing

      const replacement = source.clone()
      replacement.name = source.name
      const color = palette[role]
      setTintableMaterialColor(
        replacement,
        color,
        role === 'body' ? bodyTintStrength : 1,
      )
      if (
        role === 'glow' &&
        (replacement instanceof THREE.MeshStandardMaterial ||
          replacement instanceof THREE.MeshLambertMaterial ||
          replacement instanceof THREE.MeshPhongMaterial ||
          replacement instanceof THREE.MeshToonMaterial)
      ) {
        replacement.emissive.set(color)
        replacement.emissiveIntensity = Math.max(
          replacement.emissiveIntensity,
          0.72,
        )
      }
      replacement.needsUpdate = true
      roleReplacements.set(role, replacement)
      return replacement
    })

    object.material = Array.isArray(object.material)
      ? tintedMaterials
      : (tintedMaterials[0] ?? object.material)
  })

  const attachedMaterials = new Set<THREE.Material>()
  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    for (const material of materials) attachedMaterials.add(material)
  })
  for (const source of replacements.keys()) {
    if (!attachedMaterials.has(source)) source.dispose()
  }
}

function resolveAssetUrl(modelPath: string): string {
  const baseUrl = import.meta.env.BASE_URL.endsWith('/')
    ? import.meta.env.BASE_URL
    : `${import.meta.env.BASE_URL}/`
  return `${baseUrl}${modelPath.replace(/^\/+/, '')}`
}

function attachAccessory(
  characterRoot: THREE.Object3D,
  accessoryRoot: THREE.Object3D,
  accessory: CharacterAccessoryDefinition,
): boolean {
  const anchor =
    accessory.anchor === 'head'
      ? characterRoot.getObjectByName('AccessorySocket_Head') ??
        characterRoot.getObjectByName('HeadRig')
      : accessory.anchor === 'tail'
        ? characterRoot.getObjectByName('AccessorySocket_Tail') ??
          characterRoot.getObjectByName('TailRig_5')
        : undefined
  if (anchor === undefined) return false

  accessoryRoot.name =
    accessory.id === 'wind-goggles'
      ? 'M37_WindGogglesAsset'
      : 'M37_FestivalRibbonAsset'
  anchor.add(accessoryRoot)
  return true
}

function ghostUsesGold(
  object: THREE.Object3D,
  material: THREE.Material,
): boolean {
  return /wing|gold|membrane|horn|crest|claw|eye/i.test(
    `${object.name} ${material.name}`,
  )
}

function createGhostMaterial(
  source: THREE.Material,
  color: THREE.ColorRepresentation,
  detail: GhostDragonDetail,
): THREE.Material {
  if (detail === 'echo') {
    const material = new THREE.MeshBasicMaterial({
      name: `M33_Echo_${source.name || source.type}`,
      color,
      transparent: true,
      opacity: GHOST_DRAGON_VISUAL_SPEC.opacity,
      depthWrite: false,
      blending: THREE.NormalBlending,
      side: source.side,
      fog: true,
      wireframe: false,
    })
    material.toneMapped = false
    material.userData.skyLeagueGhost = true
    return material
  }

  const material = source.clone()
  material.name = `M33_Ghost_${source.name || source.type}`
  material.transparent = true
  material.opacity = GHOST_DRAGON_VISUAL_SPEC.opacity
  material.depthWrite = false
  material.blending = THREE.NormalBlending
  material.dithering = true
  material.userData.skyLeagueGhost = true

  if (
    material instanceof THREE.MeshStandardMaterial ||
    material instanceof THREE.MeshBasicMaterial ||
    material instanceof THREE.MeshLambertMaterial ||
    material instanceof THREE.MeshPhongMaterial ||
    material instanceof THREE.MeshToonMaterial ||
    material instanceof THREE.MeshMatcapMaterial
  ) {
    material.color.set(color)
    material.vertexColors = false
  }
  if (
    material instanceof THREE.MeshStandardMaterial ||
    material instanceof THREE.MeshLambertMaterial ||
    material instanceof THREE.MeshPhongMaterial ||
    material instanceof THREE.MeshToonMaterial
  ) {
    material.emissive.set(color)
    material.emissiveIntensity =
      GHOST_DRAGON_VISUAL_SPEC.emissiveIntensity
  }
  if (material instanceof THREE.MeshStandardMaterial) {
    material.roughness = Math.min(material.roughness, 0.48)
  }
  material.needsUpdate = true
  return material
}

function applyGhostAppearance(
  root: THREE.Object3D,
  palette: DragonPalette,
  detail: GhostDragonDetail = 'asset',
): void {
  const replacements = new Map<string, THREE.Material>()
  const sourceMaterials = new Set<THREE.Material>()

  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return

    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    const ghostMaterials = materials.map((material) => {
      sourceMaterials.add(material)
      const usesGold = ghostUsesGold(object, material)
      const color = usesGold
        ? palette.wingGold
        : GHOST_DRAGON_VISUAL_SPEC.teal
      const replacementKey = detail === 'echo'
        ? `${detail}:${color}:${material.side}`
        : `${material.uuid}:${color}`
      const existing = replacements.get(replacementKey)
      if (existing !== undefined) return existing

      const replacement = createGhostMaterial(
        material,
        color,
        detail,
      )
      replacements.set(replacementKey, replacement)
      return replacement
    })

    object.material = Array.isArray(object.material)
      ? ghostMaterials
      : (ghostMaterials[0] ?? object.material)
    object.castShadow = false
    object.receiveShadow = false
    object.renderOrder = GHOST_DRAGON_VISUAL_SPEC.renderOrder
    object.userData.skyLeagueGhost = true
  })

  for (const material of sourceMaterials) material.dispose()
}

function setGhostMaterialOpacity(
  root: THREE.Object3D,
  opacity: number,
): void {
  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) return
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    for (const material of materials) {
      if (material.userData.skyLeagueGhost !== true) continue
      material.opacity = opacity
    }
  })
}

function createWingGeometry(side: -1 | 1): THREE.BufferGeometry {
  const geometry = new THREE.BufferGeometry()
  const positions = new Float32Array([
    0, 0, 0,
    side * 2.2, 0.12, 0.18,
    side * 1.62, -0.08, 1.12,
    0, 0, 0,
    side * 1.62, -0.08, 1.12,
    side * 0.38, -0.16, 0.78,
  ])
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3))
  geometry.computeVertexNormals()
  return geometry
}

function createFallbackDragon(
  palette: DragonPalette,
  appearance: DragonAppearance,
  ghostDetail: GhostDragonDetail,
): { readonly root: THREE.Group; readonly rig: RigParts } {
  const ember = new THREE.MeshStandardMaterial({
    color: palette.dragonEmber,
    roughness: 0.66,
    flatShading: true,
  })
  const emberDark = new THREE.MeshStandardMaterial({
    color: 0x6f1f24,
    roughness: 0.72,
    flatShading: true,
  })
  const gold = new THREE.MeshStandardMaterial({
    color: palette.wingGold,
    roughness: 0.56,
    side: THREE.DoubleSide,
    flatShading: true,
  })
  ember.name = 'Dragon_Ember'
  emberDark.name = 'Dragon_EmberDark'
  gold.name = 'Dragon_WingGold'
  const root = new THREE.Group()
  root.name =
    appearance === 'ghost'
      ? 'M33_SkyLeagueGhostDragonFallback'
      : 'M3_DragonFallback'
  const bodyRoot = new THREE.Group()
  root.add(bodyRoot)

  const body = new THREE.Mesh(
    new THREE.CylinderGeometry(0.34, 0.5, 2.05, 6, 1),
    ember,
  )
  body.rotation.x = Math.PI / 2
  bodyRoot.add(body)

  const head = new THREE.Mesh(new THREE.OctahedronGeometry(0.38), ember)
  head.position.set(0, 0.18, -1.48)
  head.scale.set(0.92, 0.82, 1.16)
  bodyRoot.add(head)

  const tailMesh = new THREE.Mesh(
    new THREE.ConeGeometry(0.27, 2.25, 6),
    emberDark,
  )
  tailMesh.position.set(0, -0.05, 1.75)
  tailMesh.rotation.x = -Math.PI / 2
  bodyRoot.add(tailMesh)

  const leftWing = new THREE.Group()
  leftWing.position.set(-0.24, 0.18, -0.25)
  const wingGeometry = createWingGeometry(-1)
  leftWing.add(new THREE.Mesh(wingGeometry, gold))
  bodyRoot.add(leftWing)
  const rightWing = new THREE.Group()
  rightWing.position.set(0.24, 0.18, -0.25)
  const rightWingMesh = new THREE.Mesh(wingGeometry, gold)
  rightWingMesh.scale.x = -1
  rightWing.add(rightWingMesh)
  bodyRoot.add(rightWing)

  if (appearance === 'ghost') {
    applyGhostAppearance(root, palette, ghostDetail)
  }

  return {
    root,
    rig: {
      bodyRoot,
      leftWing,
      rightWing,
      head,
      tail: [tailMesh],
      jaw: null,
      eyes: [],
      flexibleWings: [[], []],
      hindLegs: [],
      foreLegs: [],
      materialStates: captureMaterialStates(root),
    },
  }
}

/** The Blender membrane and its finger spars share a rigid shoulder pivot.
 * A relative shape bends the outer span without opening seams between them. */
function prepareWingFlex(wing: THREE.Object3D, side: number): THREE.Mesh[] {
  const meshes: THREE.Mesh[] = []
  wing.traverse(object => {
    if (object instanceof THREE.Mesh && !object.geometry.morphAttributes.position) meshes.push(object)
  })
  let span = 0
  for (const { geometry } of meshes) {
    geometry.computeBoundingBox()
    const box = geometry.boundingBox
    if (box) span = Math.max(span, side < 0 ? -box.min.x : box.max.x)
  }
  if (span < .5) return []
  for (const mesh of meshes) {
    const geometry = mesh.geometry
    const position = geometry.getAttribute('position')
    const normal = geometry.getAttribute('normal')
    const offsets = new Float32Array(position.count * 3)
    const normals = normal ? new Float32Array(position.count * 3) : null
    const bent = new THREE.Vector3()
    for (let i = 0; i < position.count; i++) {
      const t = THREE.MathUtils.clamp((side * position.getX(i) / span - .30) / .70, 0, 1)
      offsets[i * 3 + 1] = span * .19 * t * t
      offsets[i * 3 + 2] = span * .055 * t * t
      if (normal && normals) {
        bent.fromBufferAttribute(normal, i)
        bent.x -= side * t / .70 * (.38 * bent.y + .11 * bent.z)
        bent.normalize()
        normals[i * 3] = bent.x - normal.getX(i)
        normals[i * 3 + 1] = bent.y - normal.getY(i)
        normals[i * 3 + 2] = bent.z - normal.getZ(i)
      }
    }
    geometry.morphTargetsRelative = true
    geometry.morphAttributes.position = [new THREE.BufferAttribute(offsets, 3)]
    if (normals) geometry.morphAttributes.normal = [new THREE.BufferAttribute(normals, 3)]
    mesh.updateMorphTargets()
    geometry.computeBoundingSphere()
    if (geometry.boundingSphere) geometry.boundingSphere.radius += span * .19
  }
  return meshes
}

// Find the outermost vertex once. Mesh.getVertexPosition then samples the
// current membrane flex before we transform that vertex into world space.
function wingTip(meshes: readonly THREE.Mesh[], side: number) {
  let best: THREE.Mesh | undefined
  let index = 0, span = 0
  for (const mesh of meshes) {
    const positions = mesh.geometry.getAttribute('position')
    for (let i = 0; i < positions.count; i++) {
      const x = side * positions.getX(i)
      if (x <= span) continue
      span = x
      index = i
      best = mesh
    }
  }
  if (!best) return null
  const tip = best
  return (point: THREE.Vector3) => {
    tip.getVertexPosition(index, point)
    tip.localToWorld(point)
  }
}

function collectRig(scene: THREE.Object3D, articulate: boolean): RigParts | null {
  const bodyRoot = scene.getObjectByName('DragonRoot')
  const leftWing = scene.getObjectByName('WingRig_L')
  const rightWing = scene.getObjectByName('WingRig_R')
  const head = scene.getObjectByName('HeadRig')
  const jaw = scene.getObjectByName('JawRig') ?? null
  const eyes = ['EyeRig_L', 'EyeRig_R']
    .map((name) => scene.getObjectByName(name))
    .filter((part): part is THREE.Object3D => part !== undefined)
  const tail = [1, 2, 3, 4, 5]
    .map((index) => scene.getObjectByName(`TailRig_${index}`))
    .filter((part): part is THREE.Object3D => part !== undefined)

  if (
    bodyRoot === undefined ||
    leftWing === undefined ||
    rightWing === undefined ||
    head === undefined ||
    tail.length !== 5
  ) {
    return null
  }

  scene.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) {
      return
    }

    object.castShadow = false
  })

  return {
    bodyRoot,
    leftWing,
    rightWing,
    head,
    tail,
    jaw,
    eyes,
    flexibleWings: articulate ? [prepareWingFlex(leftWing, -1), prepareWingFlex(rightWing, 1)] : [[], []],
    foreLegs: articulate ? collectLegs(scene, 'Fore') : [],
    hindLegs: articulate ? collectLegs(scene, 'Hind') : [],
    materialStates: captureMaterialStates(scene),
  }
}

function collectLegs(root: THREE.Object3D, pair: string): THREE.Object3D[] {
  return ['L', 'R'].flatMap(side => {
    const rig = root.getObjectByName(`LegRig_${pair}_${side}`)
    return rig ? [rig] : []
  })
}

function disposeObject(root: THREE.Object3D): void {
  const disposedGeometries = new Set<THREE.BufferGeometry>()
  const disposedMaterials = new Set<THREE.Material>()
  const disposedTextures = new Set<THREE.Texture>()
  root.traverse((object) => {
    if (!(object instanceof THREE.Mesh)) {
      return
    }
    if (!disposedGeometries.has(object.geometry)) {
      object.geometry.dispose()
      disposedGeometries.add(object.geometry)
    }
    const materials = Array.isArray(object.material)
      ? object.material
      : [object.material]
    for (const material of materials) {
      if (disposedMaterials.has(material)) continue
      for (const value of Object.values(material)) {
        if (
          value instanceof THREE.Texture &&
          !disposedTextures.has(value)
        ) {
          value.dispose()
          disposedTextures.add(value)
        }
      }
      material.dispose()
      disposedMaterials.add(material)
    }
  })
  root.removeFromParent()
}

function setObjectShadows(root: THREE.Object3D, enabled: boolean): void {
  root.traverse((object) => {
    if (object instanceof THREE.Mesh) {
      object.castShadow = enabled
      object.receiveShadow = false
    }
  })
}

export function createDragon(
  palette: DragonPalette,
  options: CreateDragonOptions = {},
): DragonVisual {
  const appearance = options.appearance ?? 'player'
  const ghostDetail =
    appearance === 'ghost' ? (options.ghostDetail ?? 'asset') : 'asset'
  const loadout = normalizeCharacterLoadout(options.loadout)
  const character =
    CHARACTER_CATALOG.find((entry) => entry.id === loadout.characterId) ??
    CHARACTER_CATALOG[0]
  const characterPalette =
    CHARACTER_PALETTES.find((entry) => entry.id === loadout.paletteId) ??
    CHARACTER_PALETTES[0]
  const accessory =
    CHARACTER_ACCESSORIES.find((entry) => entry.id === loadout.accessoryId) ??
    CHARACTER_ACCESSORIES[0]
  const motionProfile = GUARDIAN_MOTION_PROFILES[character.motionProfile]
  const volcanicReactionSpec = VOLCANIC_REACTION_SPECS[character.id]
  const volcanicReactionColor = new THREE.Color(volcanicReactionSpec.color)
  const isGhost = appearance === 'ghost'
  let ghostOpacity: number = GHOST_DRAGON_VISUAL_SPEC.opacity
  const movementRoot = new THREE.Group()
  movementRoot.name = isGhost
    ? 'M33_SkyLeagueGhostDragonMovementRoot'
    : 'M3_DragonMovementRoot'
  movementRoot.userData.skyLeagueGhost = isGhost
  const poseRoot = new THREE.Group()
  poseRoot.name = isGhost
    ? 'M33_SkyLeagueGhostDragonPoseRoot'
    : 'M3_DragonPoseRoot'
  movementRoot.add(poseRoot)
  const fallback = createFallbackDragon(palette, appearance, ghostDetail)
  poseRoot.add(fallback.root)

  let rig = fallback.rig
  let source: 'fallback' | 'glb' = 'fallback'
  let meshCount = 4
  let disposed = false
  let breathScale = 1
  let blinkAmount = 0
  let jawOpenRadians = 0
  let shadowsEnabled = false
  let volcanicReactionIntensity = 0
  let loadedAsset: THREE.Object3D | null = null
  let leftTip: ReturnType<typeof wingTip> = null
  let rightTip: ReturnType<typeof wingTip> = null
  let fallbackDisposed = false
  const disposeFallback = (): void => {
    if (fallbackDisposed) return
    fallbackDisposed = true
    disposeObject(fallback.root)
  }
  const hitColor = new THREE.Color(palette.collisionCoral)
  const forceFallback =
    QA_MODE &&
    new URLSearchParams(window.location.search).get('forceDragonFailure') ===
      '1'
  const loader = new GLTFLoader()
  const ready = (async (): Promise<'fallback' | 'glb'> => {
    if (forceFallback || ghostDetail === 'echo') return 'fallback'

    let characterAsset: THREE.Object3D | null = null
    let accessoryAsset: THREE.Object3D | null = null
    try {
      const gltf = await loader.loadAsync(resolveAssetUrl(character.modelPath))
      characterAsset = gltf.scene
      if (disposed) {
        disposeObject(characterAsset)
        return 'fallback'
      }

      applyCharacterPalette(
        characterAsset,
        characterPalette,
        character.bodyTintStrength,
      )

      if (accessory.modelPath !== null) {
        const accessoryGltf = await loader.loadAsync(
          resolveAssetUrl(accessory.modelPath),
        )
        accessoryAsset = accessoryGltf.scene
        if (disposed) {
          disposeObject(characterAsset)
          disposeObject(accessoryAsset)
          return 'fallback'
        }
        if (!attachAccessory(characterAsset, accessoryAsset, accessory)) {
          disposeObject(characterAsset)
          disposeObject(accessoryAsset)
          return 'fallback'
        }
      }

      if (isGhost) {
        applyGhostAppearance(characterAsset, palette)
        setGhostMaterialOpacity(characterAsset, ghostOpacity)
      }
      const loadedRig = collectRig(characterAsset, !isGhost && character.motionProfile === 'dragon')
      if (loadedRig === null) {
        disposeObject(characterAsset)
        return 'fallback'
      }

      characterAsset.name = isGhost
        ? 'M33_SkyLeagueGhostDragonAsset'
        : loadout.characterId === 'sunrise-dragon'
          ? 'M3_SkyknotDragonAsset'
          : `M37_${loadout.characterId}_Asset`
      characterAsset.scale.setScalar(0.34)
      characterAsset.position.set(0, -1.32, 0.08)
      setObjectShadows(characterAsset, shadowsEnabled)
      poseRoot.add(characterAsset)
      loadedAsset = characterAsset
      fallback.root.visible = false
      rig = loadedRig
      leftTip = wingTip(rig.flexibleWings[0], -1)
      rightTip = wingTip(rig.flexibleWings[1], 1)
      source = 'glb'
      meshCount = 0
      characterAsset.traverse((object) => {
        if (object instanceof THREE.Mesh) meshCount += 1
      })
      disposeFallback()
      return source
    } catch {
      if (characterAsset !== null && characterAsset !== loadedAsset) {
        disposeObject(characterAsset)
      }
      if (accessoryAsset !== null && accessoryAsset.parent === null) {
        disposeObject(accessoryAsset)
      }
      return 'fallback'
    }
  })()

  return {
    movementRoot,
    ready,
    readWingTips(left, right) {
      if (!leftTip || !rightTip || disposed) return false
      leftTip(left)
      rightTip(right)
      return true
    },
    update: (flight, pose) => {
      if (disposed) return
      const articulation = !isGhost && character.motionProfile === 'dragon' ? pose.flightArticulation : undefined
      breathScale = pose.breathScale
      blinkAmount = pose.blinkAmount
      jawOpenRadians = pose.jawOpenRadians
      movementRoot.position.set(
        flight.position.x,
        flight.position.y,
        flight.position.z,
      )
      movementRoot.rotation.y = -flight.headingRadians
      poseRoot.rotation.x = getVisualPitchRadians(flight) + pose.recoilRadians
      poseRoot.position.y = articulation?.heave ??
        pose.wingFlapRadians * 0.08 * motionProfile.bodyBobScale
      // Bank around the chest, not the ground-level origin of the asset.
      const lead = pose.shoulderBankRadians - pose.bodyBankRadians
      const bank = articulation ? pose.bodyBankRadians + .38 * lead : pose.shoulderBankRadians
      poseRoot.rotation.z = bank * motionProfile.bankScale
      poseRoot.scale.set(
        1,
        1 + (pose.breathScale - 1) * motionProfile.breathScale,
        1,
      )
      rig.bodyRoot.rotation.z = articulation ? 0 : -lead * motionProfile.bankScale
      rig.bodyRoot.rotation.x =
        pose.bodyPitchRadians * motionProfile.bodyPitchScale + (articulation?.delayedStroke ?? 0) * .14
      rig.head.rotation.x =
        pose.headPitchRadians * motionProfile.headPitchScale
      rig.head.rotation.y = pose.headYawRadians * motionProfile.headYawScale
      if (!isGhost && character.motionProfile === 'dragon') {
        rig.head.rotation.z = articulation ? -.44 * bank : 0
      }
      if (rig.jaw !== null) {
        rig.jaw.rotation.x = pose.jawOpenRadians * motionProfile.jawScale
      }
      for (const eye of rig.eyes) {
        eye.scale.y = Math.max(0.08, 1 - pose.blinkAmount * 0.92)
      }

      const wingRotation =
        pose.wingFlapRadians * motionProfile.wingFlapScale +
        pose.wingFoldRadians * motionProfile.wingFoldScale +
        pose.boostLaunchRadians * motionProfile.wingFlapScale + (articulation ? .13 : 0)
      const wingSpread = pose.wingSpreadRadians * motionProfile.wingSpreadScale
      const trim = articulation?.rollTrim ?? 0
      const turnLoad = articulation ? Math.abs(bank) : 0
      const stroke = wingRotation * (1 - .54 * turnLoad)
      const roll = articulation ? trim + .52 * lead : 0
      rig.leftWing.rotation.z = stroke + roll
      rig.rightWing.rotation.z = -stroke + roll
      rig.leftWing.rotation.x = wingSpread
      rig.rightWing.rotation.x = wingSpread
      if (!isGhost && character.motionProfile === 'dragon') {
        const sweep = articulation?.sweep ?? 0
        rig.leftWing.rotation.y = sweep + (bank > 0 ? .25 * turnLoad : 0)
        rig.rightWing.rotation.y = -sweep - (bank < 0 ? .25 * turnLoad : 0)
        for (const [wingIndex, meshes] of rig.flexibleWings.entries()) {
          const flex = THREE.MathUtils.clamp((articulation?.wristFlex ?? 0) + (wingIndex ? -trim : trim), -1, 1)
          for (const mesh of meshes) {
            if (mesh.morphTargetInfluences) mesh.morphTargetInfluences[0] = flex
          }
        }
        for (const leg of rig.hindLegs) leg.rotation.x = articulation?.hipPitch ?? 0
        for (const leg of rig.foreLegs) leg.rotation.x = (articulation?.hipPitch ?? 0) * .44
      }

      for (const [index, tail] of rig.tail.entries()) {
        tail.rotation.y =
          (pose.tailYawRadians[index] ?? 0) * motionProfile.tailYawScale
        tail.rotation.x =
          (pose.tailPitchRadians[index] ?? 0) * motionProfile.tailPitchScale
      }

      const feedbackActive = pose.recoilRadians < -0.01
      for (const state of rig.materialStates) {
        const reactionStrength =
          state.role === null
            ? 0
            : volcanicReactionSpec.strengths[state.role] *
              volcanicReactionIntensity
        state.material.userData.volcanicReactionRole = state.role
        if (feedbackActive) {
          state.material.emissive.copy(hitColor)
          state.material.emissiveIntensity = 0.45
          continue
        }
        state.material.emissive
          .copy(state.emissive)
          .lerp(volcanicReactionColor, reactionStrength)
        state.material.emissiveIntensity =
          state.emissiveIntensity + reactionStrength * 0.92
      }
    },
    setShadows: (enabled) => {
      if (disposed) return
      shadowsEnabled = !isGhost && enabled
      if (!fallbackDisposed) setObjectShadows(fallback.root, shadowsEnabled)
      if (source === 'glb') {
        if (loadedAsset !== null) {
          setObjectShadows(loadedAsset, shadowsEnabled)
        }
      }
    },
    setGhostOpacity: (opacity) => {
      if (disposed || !isGhost || !Number.isFinite(opacity)) return
      ghostOpacity = Math.min(1, Math.max(0, opacity))
      if (!fallbackDisposed) {
        setGhostMaterialOpacity(fallback.root, ghostOpacity)
      }
      if (loadedAsset !== null) {
        setGhostMaterialOpacity(loadedAsset, ghostOpacity)
      }
    },
    setVolcanicReaction: (intensity) => {
      if (disposed || !Number.isFinite(intensity)) return
      volcanicReactionIntensity = Math.min(1, Math.max(0, intensity))
    },
    debugSnapshot: () => ({
      appearance,
      ghostDetail,
      loadout: { ...loadout },
      source,
      meshCount,
      tailSegmentCount: rig.tail.length,
      expressionNodeCount: rig.eyes.length + (rig.jaw === null ? 0 : 1),
      breathScale,
      blinkAmount,
      jawOpenRadians,
      shadowsEnabled,
      volcanicReactionIntensity,
      volcanicReactionRole: volcanicReactionSpec.role,
    }),
    dispose: () => {
      if (disposed) return
      disposed = true
      disposeFallback()
      if (loadedAsset !== null) {
        disposeObject(loadedAsset)
        loadedAsset = null
      }
      poseRoot.removeFromParent()
    },
  }
}
