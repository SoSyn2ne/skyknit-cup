import { BufferGeometry, Float32BufferAttribute, Mesh, ShaderMaterial } from 'three'

// Angular terrain beyond the modeled valley. Each silhouette shares the sky's
// azimuth so banking, climbing and looking back all preserve the horizon.
export const openingSky = /* glsl */ `
float summitHash(vec2 p) {
  vec3 q = fract(vec3(p.xyx) * vec3(.1031,.1030,.0973));
  q += dot(q, q.yzx + 33.33);
  return fract((q.x + q.y) * q.z);
}

float alpineNoise(vec2 p) {
  vec2 a = floor(p);
  vec2 u = fract(p);
  u = u*u*(3.-2.*u);
  return mix(mix(summitHash(a), summitHash(a + vec2(1,0)), u.x),
             mix(summitHash(a + vec2(0,1)), summitHash(a + vec2(1)), u.x), u.y);
}

float brokenRock(vec2 p) {
  return .53 * alpineNoise(p) + .26 * alpineNoise(p*2.13 + 7.)
       + .14 * alpineNoise(p*4.37) + .07 * alpineNoise(p*9.05);
}

float alpineCrest(float x) {
  // The pass falls away just right of the racing line.
  float summit = max(.352 - abs(x + .139)*.82, .32 - abs(x-.364)*.75);
  float base = .18 + .035*sin(12.*x);
  float relief = brokenRock(vec2(x*27.,1.8)) - .5;
  return max(base,summit) + relief*.075 + .005*(alpineNoise(vec2(x*448.,3.))-.5);
}

vec3 valleyPanorama(vec3 ray) {
  float x = atan(ray.x,-ray.z);
  float h = ray.y;
  float light = length(vec2(x+.37, h-.295));
  vec3 sky = mix(vec3(1.,.68,.40),vec3(.095,.32,.57),smoothstep(.10,.47,h));
  vec2 p = vec2(x*3.2, h*16.) + vec2(0.,.6*sin(x*5.));
  float cloud = brokenRock(p+alpineNoise(p*.7));
  sky = mix(sky,vec3(.99,.72,.51),smoothstep(.48,.75,cloud)*.85);
  sky += vec3(.99,.46,.12) * (.33*exp(-light*6.)+.85*exp(-light*30.));
  sky = mix(sky,vec3(1.,.98,.86),1.-smoothstep(.029,.032,light));

  float crest = alpineCrest(x);
  if (h < crest) {
    // Sloping rock ribs, warm snowfields and cool shaded gullies.
    float depth = crest-h;
    vec2 slope = vec2(x + .38*h + .033*alpineNoise(vec2(21.*x,24.*h)), h);
    float gullies = brokenRock(slope*vec2(92.,34.));
    float face = smoothstep(-.012,.018, alpineCrest(x+.009) - alpineCrest(x-.009)
                            + (gullies-.5)*.125);
    float snow = smoothstep(.225,.25,h + .048*(gullies-.5) + .016*face
                             + .022*(alpineNoise(slope*268.)-.5) - .23*depth);
    vec3 stone = mix(vec3(.14,.19,.31),vec3(.57,.35,.24),face);
    vec3 ice = mix(vec3(.46,.57,.70),vec3(1.,.88,.68),face);
    sky = mix(stone, ice, snow);
    sky = mix(sky,vec3(.84,.56,.42),.12+.65*smoothstep(.02,.21,depth));
  }
  float flank = brokenRock(vec2(x*12.,9.4));
  float saddle = .135 + .051*sin(8.*x-.95) + .096*(flank-.5);
  if (h < saddle) {
    float fold = brokenRock(vec2(37.*x+29.*h,10.*h));
    vec3 shade = mix(vec3(.084,.14,.22),vec3(.31,.30,.30),fold);
    sky = mix(shade, vec3(.81,.53,.38), .16+.54*smoothstep(0.,.13,saddle-h));
  }
  float foothill = .052 + .048*sin(7.*x+2.52) + .056*(brokenRock(vec2(21.*x,1.))-.5);
  if (h < foothill) {
    sky = mix(vec3(.12,.18,.22),vec3(.47,.41,.40),smoothstep(.0,.18,.075-h));
  }
  float lowPass = .024+.041*sin(12.*x-.75)+.064*(flank-.5);
  if (h < lowPass) {
    float fold = brokenRock(vec2(34.*x+21.*h,12.*h));
    vec3 rocks = mix(vec3(.044,.084,.126),vec3(.12,.18,.21),fold);
    sky = mix(rocks,vec3(.48,.51,.54),smoothstep(-.01,.16,-h));
  }
  return sky + vec3(.24,.107,.036)*exp(-light*5.);
}
`

// Sunlit pockets of air between the stands. Depth testing lets the nearest
// branches break the shafts up. Each pocket fades before the camera enters it.
export function createValleyLight() {
  const vertices: number[] = []
  for (const z of [-38, -95, -157, -252]) {
    vertices.push(-112, -6, z, 92, -6, z, 92, 74, z, -112, -6, z, 92, 74, z, -112, 74, z)
  }
  const geometry = new BufferGeometry()
  geometry.setAttribute('position', new Float32BufferAttribute(vertices, 3))
  const material = new ShaderMaterial({
    transparent: true, depthWrite: false,
    vertexShader: /* glsl */ `
      varying vec3 point;
      void main() {
        point = position;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.);
      }`,
    fragmentShader: /* glsl */ `
      varying vec3 point;
      void main() {
        vec3 ray = normalize(point-cameraPosition);
        float sun = max(0., dot(ray,normalize(vec3(-36.,31.,-91.))));
        float u = point.x + point.y*1.16 + point.z*.015;
        float gaps = .5 + .3*sin(u*.43+point.z) + .2*cos(u*.92);
        float beams = exp(-abs(u+7.)*.084)*(.23+.77*gaps)
                    + .4*exp(-abs(u-16.)*.27);
        float veil = pow(sun, 14.)*(.12 + .32*beams) + .052*exp(-abs(point.y-6.)*.095);
        float fade = smoothstep(9.,45.,cameraPosition.z-point.z)
                   * smoothstep(-5.,8.,point.y) * (1.-smoothstep(28.,70.,point.y))
                   * (1.-smoothstep(52.,92.,abs(point.x)));
        vec3 light = mix(vec3(.40,.48,.50),vec3(1.,.63,.27),pow(sun,9.));
        gl_FragColor=vec4(light,fade*veil);
        #include <colorspace_fragment>
      }`,
  })
  const mist = new Mesh(geometry, material)
  mist.name = 'Light between river slopes'
  return mist
}
