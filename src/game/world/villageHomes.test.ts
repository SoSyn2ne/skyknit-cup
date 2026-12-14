import { Group, Matrix4, Mesh, InstancedMesh, Vector3 } from 'three'
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js'
import { describe, expect, it, vi } from 'vitest'
import { createVillageHomeLibrary, placeVillageHome } from './villageHomes'

async function loadHomes() {
  const { readFile } = await vi.importActual<{ readFile(path: string): Promise<Uint8Array> }>('node:fs/promises')
  const bytes = await readFile('src/game/world/models/village-homes.glb')
  const buffer = Uint8Array.from(bytes).buffer
  return (await new GLTFLoader().parseAsync(buffer, '')).scene
}

describe('windmill houses on regional streets', () => {
  it('loads the actual colored Blender houses once and keeps their buffers alive across district unloads', async () => {
    const models = await loadHomes()
    for (const kind of ['cottage', 'weaver', 'bakery']) {
      const home = models.getObjectByName(kind) as Mesh
      expect(home.isMesh).toBe(true)
      expect(home.geometry.getAttribute('color').count).toBe(home.geometry.getAttribute('position').count)
      expect(home.geometry.boundingBox!.min.y).toBeCloseTo(-1.5)
    }
    const cottage = models.getObjectByName('cottage') as Mesh
    const releaseGeometry = vi.spyOn(cottage.geometry, 'dispose')
    const load = vi.fn(async () => models)
    const library = createVillageHomeLibrary(load)
    const first = new Group(), second = new Group()
    placeVillageHome(first, 'cottage', 0, 3, 0, 0, 1.5)
    placeVillageHome(first, 'cottage', 9, 4, 2, Math.PI, 1)
    placeVillageHome(second, 'cottage', 0, 10, 12)
    library.attach(first)
    library.attach(second)
    await vi.waitFor(() => expect(second.children).toHaveLength(1))
    expect(load).toHaveBeenCalledOnce()
    const row = first.children[0] as InstancedMesh
    expect(row.count).toBe(2)
    const matrix = new Matrix4()
    row.getMatrixAt(1, matrix)
    expect(new Vector3().setFromMatrixPosition(matrix).toArray()).toEqual([9, 4, 2])
    expect(new Vector3(0, 0, 1).transformDirection(matrix).z).toBeCloseTo(-1)
    expect((second.children[0] as InstancedMesh).geometry).toBe(row.geometry)
    const releaseInstances = vi.spyOn(row, 'dispose')
    library.detach(first)
    expect(releaseInstances).toHaveBeenCalledOnce()
    expect(releaseGeometry).not.toHaveBeenCalled()
    library.dispose()
    expect(second.children).toHaveLength(0)
    expect(releaseGeometry).toHaveBeenCalledOnce()
  })

  it('cannot attach houses to a district that unloaded during the model download', async () => {
    const models = await loadHomes()
    const release = vi.spyOn((models.getObjectByName('bakery') as Mesh).geometry, 'dispose')
    let finish!: (result: Group) => void
    const library = createVillageHomeLibrary(() => new Promise(resolve => { finish = resolve }))
    const root = new Group()
    placeVillageHome(root, 'bakery', 1, 2, 3)
    library.attach(root)
    library.dispose()
    finish(models)
    await vi.waitFor(() => expect(release).toHaveBeenCalledOnce())
    expect(root.children).toHaveLength(0)
  })
})
