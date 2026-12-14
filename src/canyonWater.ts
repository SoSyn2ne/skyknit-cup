import { Mesh, MeshStandardMaterial, type Object3D } from 'three'

// Move a few brush-shaped patches of aerated water along the authored river
// coordinates. The rest of the curtain keeps its painted colours and shadows.
const flowingFoam = `
  varying vec2 vRiverFlow;
  uniform float riverSeconds;

  float riverSeed(vec2 cell) {
    vec3 p = fract(cell.xyx * vec3(.1031, .0927, .0873));
    p += dot(p, p.yzx + 19.19);
    return fract((p.x + p.y) * p.z);
  }

  float riverFoam(vec2 flow) {
    vec2 strokes = vec2(flow.x * 8.0, flow.y * 21.0 - riverSeconds * 1.86);
    strokes.x += .22 * sin(7.0 * flow.y + 2.5 * flow.x);
    strokes.y += .37 * sin(strokes.x * .83);
    vec2 cell = floor(strokes);
    vec2 local = fract(strokes);
    float a = riverSeed(cell), b = riverSeed(cell + 7.0);
    vec2 center = vec2(.22 + .46 * a, .32 + .36 * b);
    float tail = (local.y - center.y) / (.17 + .12 * a);
    float offset = local.x - center.x - (.06 + .04 * a) * tail - .018 * sin(5.0 * tail + a);
    float width = (.026 + .047 * b) * clamp(1.0 - .47 * tail, .4, 1.4);
    float edge = clamp(fwidth(strokes.x) * .65, .007, .12);
    float line = (1.0 - smoothstep(width-edge,width+edge,abs(offset)))
      * (1.0 - smoothstep(.32,1.0,abs(tail)));
    float thread = (1.0 - smoothstep(.021-edge,.021+edge,abs(offset-.13+.025*tail)))
      * (1.0 - smoothstep(.10,.56,abs(tail-.20))) * .57;
    return max(line, thread) * smoothstep(.28,.75,a);
  }
`

// Keep readable descending streaks on small screens with a single, repeating
// UV pattern. The underlying brushwork and river gradient come from Blender.
const simpleFoam = `
  varying vec2 vRiverFlow;
  uniform float riverSeconds;
  float riverFoam(vec2 flow) {
    vec2 uv = vec2(flow.x * 13.0, flow.y * 16.0 - riverSeconds * 1.45);
    float column = floor(uv.x);
    float offset = fract(column * .3819);
    vec2 local = abs(fract(vec2(uv.x, uv.y + offset)) - .5);
    float aa = clamp(fwidth(uv.x), .018, .13);
    return (1.0 - smoothstep(.052, .052 + aa, local.x))
      * (1.0 - smoothstep(.1, .32, local.y)) * (.42 + .55 * offset);
  }
`

export function createCanyonWater(scene: Object3D, quality: 'low' | 'high' = 'high') {
  const seconds = { value: 0 }
  const falls = scene.getObjectByName('Eastbank_falls')
  if (falls instanceof Mesh && falls.geometry.hasAttribute('uv') && falls.material instanceof MeshStandardMaterial) {
    falls.material.forceSinglePass = true
    falls.material.onBeforeCompile = shader => {
      shader.uniforms.riverSeconds = seconds
      shader.vertexShader = shader.vertexShader
        .replace('#include <common>', '#include <common>\nvarying vec2 vRiverFlow;')
        .replace('#include <uv_vertex>', '#include <uv_vertex>\nvRiverFlow = uv;')
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\n' + (quality === 'high' ? flowingFoam : simpleFoam))
        .replace('#include <color_fragment>', `
          #include <color_fragment>
          float foam = riverFoam(vRiverFlow);
          // Aerated water catches more light below the brink.
          float fall = smoothstep(.42, .52, vRiverFlow.y);
          diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.23, .51, .44), foam * (.18 + .34 * fall));
        `)
    }
  }
  return (time: number) => { seconds.value = time }
}
