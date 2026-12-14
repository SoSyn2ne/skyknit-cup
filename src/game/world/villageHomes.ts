import { Group, InstancedMesh, Matrix4, Mesh, type Material, type Object3D } from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import homesUrl from './models/village-homes.glb?url'

type HomeKind = 'cottage' | 'weaver' | 'bakery'

// sRGB equivalents of the windmill village's Blender vertex colors.
export const villagePalette = {
  plaster: 0xdac4a2, timber: 0x886a4d, stone: 0x979683, paving: 0xc9b998,
  slate: 0x677d7d, tile: 0xba6e4e, sage: 0x538c82,
} as const

type HouseRow = { kind: HomeKind; matrices: Matrix4[] }
const layouts = new WeakMap<Object3D, Map<string, HouseRow>>()

/** Local metres. The front door faces +Z and its threshold sits just above groundY. */
export function placeVillageHome(parent: Group, kind: HomeKind, x: number, groundY: number, z: number, yaw = 0, scale = 1) {
  let layout = layouts.get(parent)
  if (!layout) {
    layout = new Map()
    layouts.set(parent, layout)
  }
  // Separate faraway hamlets for frustum culling, with one draw per design in each cluster.
  const key = `${kind}/${Math.round(x / 100)}/${Math.round(z / 100)}`
  let row = layout.get(key)
  if (!row) {
    row = { kind, matrices: [] }
    layout.set(key, row)
  }
  const transform = new Matrix4().makeRotationY(yaw).multiply(new Matrix4().makeScale(scale, scale, scale))
  row.matrices.push(transform.setPosition(x, groundY, z))
}

function disposeModels(models: Group) {
  const materials = new Set<Material>()
  models.traverse(object => {
    if (!(object instanceof Mesh)) return
    object.geometry.dispose()
    for (const material of Array.isArray(object.material) ? object.material : [object.material]) materials.add(material)
  })
  for (const material of materials) material.dispose()
}

function buildStreets(root: Group, models: Group) {
  const instances: InstancedMesh[] = []
  root.traverse(parent => {
    for (const { kind, matrices } of layouts.get(parent)?.values() ?? []) {
      const house = models.getObjectByName(kind)
      if (!(house instanceof Mesh)) continue
      const street = new InstancedMesh(house.geometry, house.material, matrices.length)
      street.name = `Village homes · ${kind}`
      matrices.forEach((matrix, index) => street.setMatrixAt(index, matrix))
      street.instanceMatrix.needsUpdate = true
      street.computeBoundingSphere()
      parent.add(street)
      instances.push(street)
    }
  })
  return instances
}

/** Districts own their instance buffers. The world owns the three shared Blender meshes. */
export function createVillageHomeLibrary(load = async () => (await new GLTFLoader().loadAsync(homesUrl)).scene) {
  const streets = new Map<Group, InstancedMesh[]>()
  let models: Group | undefined
  let pending = false
  let disposed = false
  let retry: ReturnType<typeof setTimeout> | undefined

  function requestModels(canRetry: boolean) {
    if (pending || models || disposed || streets.size === 0) return
    pending = true
    void load().then(result => {
      if (disposed) { disposeModels(result); return }
      models = result
      for (const root of streets.keys()) streets.set(root, buildStreets(root, models))
    }).catch(() => {
      if (canRetry && !disposed && streets.size) retry = setTimeout(() => requestModels(false), 2000)
    }).finally(() => { pending = false })
  }

  function detach(root: Group) {
    for (const street of streets.get(root) ?? []) {
      street.removeFromParent()
      street.dispose()
    }
    streets.delete(root)
  }

  return {
    attach(root: Group) {
      if (disposed || streets.has(root)) return
      streets.set(root, models ? buildStreets(root, models) : [])
      requestModels(true)
    },
    detach,
    dispose() {
      disposed = true
      clearTimeout(retry)
      for (const root of streets.keys()) detach(root)
      if (models) { disposeModels(models); models = undefined }
    },
  }
}
