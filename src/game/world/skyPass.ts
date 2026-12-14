import * as THREE from 'three'

// Each folded leaf has a sunlit face and a shaded underside. Keeping the gust
// in checkpoint coordinates lets it pass the camera without following the player.
function createLeaves() {
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.Float32BufferAttribute([
    -.53, 0, 0, .02, .27, -.09, .62, 0, 0,
    -.53, 0, 0, .62, 0, 0, -.08, -.27, -.11,
  ], 3))
  geometry.setAttribute('color', new THREE.Float32BufferAttribute([
    1, .62, .24, 1, .93, .58, 1, 1, .74,
    .52, .21, .04, 1, .73, .18, .92, .37, .05,
  ], 3))
  const leaves = new THREE.InstancedMesh(geometry, new THREE.MeshBasicMaterial({
    vertexColors: true, side: THREE.DoubleSide,
  }), 142)
  leaves.name = 'ValleyLeaves'
  leaves.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 51)
  leaves.instanceMatrix.setUsage(THREE.DynamicDrawUsage)
  const transform = new THREE.Object3D()
  function drift(seconds: number) {
    for (let i = 0; i < leaves.count; i++) {
      const seed = i * 2.399963
      const t = (i * .618034 + seconds * (.103 + .028 * Math.sin(seed))) % 1
      const curl = 6.283 * t + seed
      const side = i % 2 ? -1 : 1
      const span = i % 5 ? 15 + 4 * Math.cos(seed * 7) : 9 * Math.sin(seed * 17)
      transform.position.set(
        side * span + 3.9 * Math.cos(curl) + 2.7 * Math.sin(curl * 2),
        .9 + 6.5 * Math.cos(seed * 4) + 4 * Math.sin(curl) - 4.5 * t,
        39 * t - 17 + 4 * Math.sin(seed * 8),
      )
      transform.rotation.set(curl * 3, .8 * Math.sin(seed + curl), .65 * Math.cos(curl * 3))
      transform.scale.setScalar((.43 + .24 * Math.sin(seed)) * Math.sin(Math.PI * t))
      transform.updateMatrix()
      leaves.setMatrixAt(i, transform.matrix)
    }
    leaves.instanceMatrix.needsUpdate = true
  }
  return { leaves, drift }
}

// Open-ended wind strokes along the two margins of the route. High passes
// have no riverbanks, so the strokes there extend further above and below.
export function createSkyPass(group: THREE.Group, radius: number, river: boolean) {
  const vertices: number[] = []
  const colors: number[] = []
  const indices: number[] = []
  const steps = 36
  for (const side of [-1, 1]) {
    for (let strand = 0; strand < (river ? 2 : 4); strand++) {
      const first = vertices.length / 3
      for (let i = 0; i <= steps; i++) {
        const t = i / steps
        const sweep = t - .5
        const fade = Math.sin(Math.PI * t)
        const wave = Math.sin(t * 6.28 + strand * .44 + .5 * side)
        const x = side * (radius * (.86 - .045 * strand) + 2.4 * wave + 6 * sweep * sweep)
        const y = (river ? 13 : 32) * sweep + 1.14 * wave + strand * 1.32 - 1.6
        const z = sweep * (river ? 26 : 39) + 1.5 * strand
        const width = fade * (river ? .24 : 1.16) / (1 + strand)
        vertices.push(x - side * width, y + width, z, x + side * width, y - width, z)
        colors.push(1, .91, .5, fade, 1, .42, .052, fade * .72)
        if (i === 0) continue
        const a = first + 2 * i
        indices.push(a - 2, a - 1, a, a, a - 1, a + 1)
      }
    }
  }
  const geometry = new THREE.BufferGeometry()
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
  geometry.setAttribute('color', new THREE.Float32BufferAttribute(colors, 4))
  geometry.setIndex(indices)
  const material = new THREE.MeshBasicMaterial({
    vertexColors: true, transparent: true, depthWrite: false, side: THREE.DoubleSide,
    opacity: river ? .63 : 1,
  })
  material.forceSinglePass = true
  const clock = { value: 0 }
  material.onBeforeCompile = shader => {
    shader.uniforms.windTime = clock
    shader.vertexShader = 'uniform float windTime;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
        float ripple = position.z * .33 - windTime * 2.1 + sign(position.x);
        transformed.y += .62 * sin(ripple) + .19 * cos(ripple * 1.77);
        transformed.x += .55 * cos(ripple * .8);`,
    )
  }
  const gust = new THREE.Mesh(geometry, material)
  gust.name = 'OpenWindPass'
  group.add(gust)
  const foliage = river ? createLeaves() : null
  if (foliage) group.add(foliage.leaves)
  let lastTime = -1
  return {
    group,
    updateWind(seconds: number) {
      if (seconds === lastTime) return
      lastTime = seconds
      clock.value = seconds
      foliage?.drift(seconds)
    },
  }
}
