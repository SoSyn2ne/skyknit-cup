import { Mesh, MeshStandardMaterial, type Object3D } from 'three'

export function paintCanyonGround(scene: Object3D) {
  const ground = scene.getObjectByName('Continuous_canyon_valley')
  if (!(ground instanceof Mesh) || !(ground.material instanceof MeshStandardMaterial)) return
  // The exported vertex palette defines sod, shale and the limestone beds.
  // Give just this mesh a surface finish; the arch and buildings share its base material.
  const painted = ground.material.clone()
  ground.material = painted
  painted.onBeforeCompile = program => {
    program.vertexShader = program.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 canyonPosition;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\ncanyonPosition = position;')
    program.fragmentShader = program.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 canyonPosition;
        float fieldHash(vec2 cell) {
          vec3 v = fract(vec3(cell.xyx) * vec3(.1031,.11369,.13787));
          v += dot(v, v.yzx + 19.19);
          return fract((v.x + v.y) * v.z);
        }
        float fieldNoise(vec2 point) {
          vec2 cell = floor(point), f = fract(point);
          f = f * f * (3.0 - 2.0 * f);
          return mix(mix(fieldHash(cell), fieldHash(cell + vec2(1.,0.)), f.x),
                     mix(fieldHash(cell + vec2(0.,1.)), fieldHash(cell + vec2(1.)), f.x), f.y);
        }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 field = canyonPosition.xz;
        float sod = smoothstep(.016, .072, diffuseColor.g - max(diffuseColor.r, diffuseColor.b));
        float fieldCover = fieldNoise(field * vec2(.073,.12)) * .72
                    + fieldNoise(field * vec2(.28,.39)) * .28;
        vec3 meadow = mix(vec3(.70,.86,.90), vec3(1.28,1.10,.87), smoothstep(.22,.76,fieldCover));
        // Short sunward strokes follow the same wind direction as the physical grass.
        vec2 wind = vec2(.88*field.x+.47*field.y, -.47*field.x+.88*field.y);
        vec2 cell = wind * vec2(.83,1.68);
        float seed = fieldHash(floor(cell));
        vec2 uv = fract(cell) - vec2(.27 + .42*seed, .33 + .29*seed);
        float nib = length(vec2(uv.x*2.5, (uv.y - .38*uv.x)*8.)) - .43;
        float edge = max(.025, fwidth(nib));
        float stroke = (1.-smoothstep(-edge,edge,nib)) * smoothstep(.43,.74,fieldCover) * seed;
        meadow += stroke * vec3(.22,.16,.038);
        float cut = .32*canyonPosition.y + .105*field.x + .052*field.y + 1.8*fieldCover;
        float seam = abs(fract(cut) - .5);
        float stone = (1.-smoothstep(.012,.052+fwidth(cut),seam)) * smoothstep(.46,.76,fieldCover);
        vec3 shale = vec3(.89+.17*fieldCover) + stone * vec3(.12,.075,.060);
        diffuseColor.rgb *= mix(shale, meadow, sod);
      `)
  }
  return painted
}
