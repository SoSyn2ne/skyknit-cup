import {
  BufferGeometry, Color, DataTexture, DoubleSide, Float32BufferAttribute, Group, LinearFilter,
  LinearMipmapLinearFilter, Matrix4, Mesh, MeshBasicMaterial, RepeatWrapping,
  Scene, ShaderMaterial, Vector3, type Texture,
} from 'three'
import { Reflector } from 'three/addons/objects/Reflector.js'
import { SKYKNOT_COURSE } from './course'
import { WORLD_ISLANDS } from './worldLayout'

export const OPENING_WATER_Y = -5
const LAKE_Y = -47

// Downstream distance (the race looks along -Z), thalweg X and half-width.
const channel = [
  [-100, -17, 35], [-36, 8, 28], [0, 1, 26], [34, -5, 30], [65, -12, 22],
  [91, -2, 25], [123, 15, 29], [151, 12, 23], [175, 6, 24],
  [202, 1, 19], [220, 0, 19], [268, 14, 26], [305, 10, 31],
  [365, 33, 27], [442, 47, 30], [540, 64, 35],
] as const

function smooth(a: number, b: number, value: number): number {
  const t = Math.max(0, Math.min(1, (value-a)/(b-a)))
  return t*t*(3-2*t)
}

function riverAt(z: number, property: 1 | 2): number {
  const distance = -z
  for (let i=1; i<channel.length; i++) {
    const a = channel[i-1], b = channel[i]
    if (distance <= b[0]) {
      const blend = smooth(a[0], b[0], distance)
      return a[property]+(b[property]-a[property])*blend
    }
  }
  return channel[channel.length-1][property]
}

export const openingRiverX = (z: number): number => riverAt(z, 1)

/** The opening river flows out beneath the cloud sea on the way to gate two. */
export function openingExitDrop(x: number, z: number): number {
  if (z >= -245) return 0
  const channelDistance = Math.abs(x-openingRiverX(z))
  const corridor = 1-smooth(53,140,channelDistance)
  return (LAKE_Y - OPENING_WATER_Y - 1)*smooth(245,365,-z)*corridor
}

// A short broad-headed side stream turns into the main river under the falls.
const inlet = [[38,-197,8.8],[37,-191,9],[27,-184,7.3],[18,-180,5.8],[9,-172,5.4]] as const

function shoreDistance(x: number, z: number): number {
  const dx = x-openingRiverX(z)
  const width = riverAt(z,2)
  const edge = width + (dx<0 ? 1.4*Math.sin(z*.064) : 1.2*Math.cos(z*.051+.8))
  let d = Math.abs(dx)-edge
  if (z > -157 || z < -214 || x < 0 || x > 59) return d
  for (let i=1; i<inlet.length; i++) {
    const [ax,az,ar] = inlet[i-1], [bx,bz,br] = inlet[i]
    const vx=bx-ax, vz=bz-az
    const t = Math.max(0,Math.min(1,((x-ax)*vx+(z-az)*vz)/(vx*vx+vz*vz)))
    d = Math.min(d, Math.hypot(x-ax-t*vx,z-az-t*vz)-(ar+(br-ar)*t))
  }
  return d
}

// Grounded spurs run obliquely to the channel. Each high has a lower saddle.
// The two nearest headlands grow over the collision cores of the old islands.
const hills = [
  [-76,-32,40,45,11,.30], [-66,-103,35,41,18,-.24], [-126,-142,47,67,26,.31],
  [-149,-78,60,43,19,-.19], [-95,-225,43,70,31,-.20], [-186,-266,66,64,47,.47],
  [72,-170,34,31,19,.10], [112,-52,53,42,15,-.38], [160,-95,59,49,21,-.24],
  [151,-229,62,57,32,.35], [212,-353,65,67,52,.28],
  [-170,-355,64,70,60,-.42], [-91,-435,48,72,58,-.36],
  [-267,-400,69,73,76,.32], [155,-472,62,78,56,.42], [280,-423,57,72,76,.45],
] as const

function ellipse(x: number, z: number, rx: number, rz: number): number {
  return Math.exp(-x*x/(rx*rx)-z*z/(rz*rz))
}

function groundAt(x: number, z: number, d: number): number {
  if (d <= 0) return OPENING_WATER_Y-3.6+3.6*smooth(-13,0,d)
  const bluff = smooth(9,43,d)
  const folds = 1.4*Math.sin(x*.087+z*.034)+1.9*Math.cos(x*.036-z*.052)
  let rise = 5.3*smooth(0,23,d) + (4.4+folds)*bluff
  for (const [px,pz,rx,rz,height,tilt] of hills) {
    rise += height*ellipse(x-px+tilt*(z-pz),z-pz,rx,rz)*bluff
  }
  // The east shoulder drops more steeply into the feeder stream than the main
  // river's grazing meadows. This lower shelf wraps the existing rock core.
  rise += 12.5*ellipse(x-60,z+169,23,23)*smooth(1,10,d)
  // Weathered ledges disappear into turf between the three western outcrops.
  for (const [cx,cz] of ledges) {
    const lateral = Math.abs((x-cx)+(z-cz)*.22)
    rise += 3.2*(1-smooth(6,17,lateral))*(1-smooth(5,24,Math.abs(z-cz)))*bluff
  }
  return OPENING_WATER_Y+rise
}

const ledges = [[-35,-33],[-48,-80],[-48,-148]] as const

const spring = [
  [208,38.5,50.2,6.5],[215.8,41.2,50.6,6.2],[222,44,50.9,5.8],
  [229,51,51.4,5.1],[237,63,52.2,4.1],[247,72,53.3,3.8],
  [256,77,54.3,5.3],[263,80,54.7,3.0],[268,83,55.2,0],[280,87,56.5,0],
] as const

function springAt(z: number): { x: number; y: number; width: number } {
  const distance = -z
  for (let i=1; i<spring.length; i++) {
    const a = spring[i-1], b = spring[i]
    if (distance <= b[0]) {
      const t = Math.max(0,(distance-a[0])/(b[0]-a[0]))
      return {x:a[1]+(b[1]-a[1])*t, y:a[2]+(b[2]-a[2])*t, width:a[3]+(b[3]-a[3])*t}
    }
  }
  return {x:87,y:56.5,width:0}
}

// A shallow hanging valley feeds the lip, with the harder western gneiss
// rising steeply and a much broader eastern moor blending into the highlands.
function springGround(x: number, z: number, base: number): number {
  if (z < -280 || z > -208 || x < 16 || x > 149) return base
  const stream = springAt(z), offset = x-stream.x, d = Math.abs(offset)-stream.width
  const edge = offset < 0 ? 1-smooth(4,15,d) : 1-smooth(6,52,d)
  // The gate's east pillar and its outer approach sit directly beside the
  // western toe of the hanging valley. Keep that shoulder beyond the aperture.
  const along = smooth(208,215,-z)*(1-smooth(268,280,-z))*smooth(24,35,x)
  const berm = smooth(-2,4,d)*(3+1.3*Math.cos(z*.18+x*.13))
  const shelf = stream.y-1.5+berm+smooth(264,269,-z)*2
  return base+Math.max(0,shelf-base)*edge*along
}

/** Riverbed and land in metres. The free surface sits above the submerged bed. */
export function openingGroundHeight(x: number, z: number): number {
  return springGround(x,z,groundAt(x,z,shoreDistance(x,z)))
}

interface Surface {
  xyz: number[]
  rgb: number[]
  faces: number[]
}

const surface = (): Surface => ({xyz: [], rgb: [], faces: []})

function point(s: Surface, x: number, y: number, z: number, color: Color): number {
  s.xyz.push(x,y,z)
  s.rgb.push(color.r,color.g,color.b)
  return s.xyz.length/3-1
}

function mesh(name: string, data: Surface, material: MeshBasicMaterial): Mesh {
  const geometry = new BufferGeometry()
  geometry.setAttribute('position',new Float32BufferAttribute(data.xyz,3))
  geometry.setAttribute('color',new Float32BufferAttribute(data.rgb,3))
  geometry.setIndex(data.faces)
  geometry.computeBoundingSphere()
  const result = new Mesh(geometry,material)
  result.name = name
  return result
}

const grass = new Color(0x777747), wheat = new Color(0xc49a55), dryGrass = new Color(0xa87546)
const granite = new Color(0x66655e), gravel = new Color(0xa3977e), wetStone = new Color(0x546c68)
const farStone = new Color(0x8c9ba9), distantStone = new Color(0xb9aebb)
const deep = new Color(0x184549), shallows = new Color(0x497a6d), reflectedSky = new Color(0x6e908c)
const pineReflection = new Color(0x1c403d)

// A small, repeatable linear-data swatch. Mipmaps filter the grass grain out
// towards the pass rather than letting individual blades sparkle in flight.
function groundSwatch(): DataTexture {
  const size=128, pixels=new Uint8Array(size*size*4)
  function field(x: number, y: number, freqX: number, freqY: number, seed: number): number {
    const u=x*freqX, v=y*freqY, ix=Math.floor(u), iy=Math.floor(v)
    const tx=smooth(0,1,u-ix), ty=smooth(0,1,v-iy)
    const sample = (i: number, j: number): number => {
      let bits = Math.imul((i%freqX)+seed,0x27d4eb2d)^Math.imul((j%freqY)+97,0x165667b1)
      bits = Math.imul(bits^(bits>>>15),0x85ebca6b)
      return ((bits^(bits>>>13))>>>0)/4294967295
    }
    const a=sample(ix,iy), b=sample(ix+1,iy), c=sample(ix,iy+1), d=sample(ix+1,iy+1)
    return (a+(b-a)*tx)*(1-ty)+(c+(d-c)*tx)*ty
  }
  for (let y=0; y<size; y++) for (let x=0; x<size; x++) {
    const u=x/size, v=y/size, i=(y*size+x)*4
    pixels[i]=255*(.56*field(u,v,4,5,7)+.29*field(u,v,11,9,12)+.15*field(u,v,27,23,61))
    pixels[i+1]=255*(.64*field(u,v,33,10,16)+.36*field(u,v,64,24,9))
    pixels[i+2]=255*(.65*field(u,v,9,13,43)+.35*field(u,v,39,44,23))
    pixels[i+3]=70
  }
  // The fourth channel is a seamless underwater cobble bed. Each hand-sized
  // stone has a dark lee and a smaller, off-centre catching edge.
  for (let n=0;n<135;n++) {
    const cx=random(n*8+3)*size, cy=random(n*8+4)*size
    const rx=1.8+random(n*8+7)*5.1, ry=rx*(.54+.44*random(n*8+8))
    for(let py=Math.floor(cy-ry);py<=cy+ry;py++) for(let px=Math.floor(cx-rx);px<=cx+rx;px++) {
      const dx=(px-cx)/rx, dy=(py-cy)/ry, r=dx*dx+dy*dy
      if(r>1) continue
      const offset=(((py+size)%size)*size+(px+size)%size)*4+3
      pixels[offset]=Math.round(46+91*(1-r)+42*(1-dx)*.5+19*(1-dy)*.5)
    }
  }
  const texture = new DataTexture(pixels,size,size)
  texture.name = 'OpeningValley_GrassEarthAndMineralGrain'
  texture.wrapS=texture.wrapT=RepeatWrapping
  texture.minFilter=LinearMipmapLinearFilter
  texture.magFilter=LinearFilter
  texture.generateMipmaps=true
  texture.needsUpdate=true
  return texture
}

interface RiverMirror {
  image: {value: Texture | null}
  projection: {value: Matrix4}
}

function surfaceMaterial(swatch: DataTexture, clock: {value: number}, mirror?: RiverMirror): MeshBasicMaterial {
  const material = new MeshBasicMaterial({vertexColors:true})
  material.customProgramCacheKey = () => mirror ? 'alpine-river-reflections' : 'alpine-valley-meadows'
  material.onBeforeCompile = shader => {
    shader.uniforms.uValleySwatch = {value:swatch}
    shader.uniforms.uValleyTime = clock
    if (mirror) {
      shader.uniforms.uRiverImage = mirror.image
      shader.uniforms.uRiverProjection = mirror.projection
    }
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vValleyPosition;'+
        (mirror ? '\nuniform mat4 uRiverProjection; attribute float riverBed; varying float vRiverBed; varying vec4 vRiverUV;' : ''))
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvValleyPosition=position;'+
        (mirror ? '\nvRiverUV=uRiverProjection*vec4(position,1.0); vRiverBed=riverBed;' : ''))
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vValleyPosition;
        uniform sampler2D uValleySwatch;
        uniform float uValleyTime;`+(mirror ? '\nuniform sampler2D uRiverImage; varying float vRiverBed; varying vec4 vRiverUV;' : ''))
      .replace('#include <color_fragment>', mirror ? `#include <color_fragment>
        vec2 p = vValleyPosition.xz;
        float time = max(0.0,uValleyTime);
        vec3 eye=normalize(cameraPosition-vValleyPosition);
        float nearby=1.0-smoothstep(95.0,260.0,distance(cameraPosition,vValleyPosition));
        float swell=texture2D(uValleySwatch,p*vec2(.016,.022)+time*vec2(.0009,-.0013)).r;
        vec2 washUV=vec2(p.x*.026+p.y*.009,p.y*.17)+vec2(swell*.12,-time*.009);
        vec2 ripples=texture2D(uValleySwatch,washUV).bg-.5;
        float crosswind=texture2D(uValleySwatch,vec2(p.x*.034-p.y*.013,p.y*.31)+time*vec2(-.002,.012)).g-.5;
        vec2 bend=vec2(ripples.x*.014,(ripples.y*.045+crosswind*.019))*(.58+.42*nearby);
        vec2 uv=clamp(vRiverUV.xy/vRiverUV.w+bend,.003,.997);
        vec3 reflection=texture2D(uRiverImage,uv).rgb;
        float shadow=1.0-smoothstep(.025,.22,dot(reflection,vec3(.24,.65,.11)));
        float fresnel=.30+.42*pow(1.0-clamp(eye.y+crosswind*.085,0.0,1.0),2.0);
        float sun=smoothstep(.1,.78,dot(normalize(vec2(-.66,-.75)),-eye.xz));
        // The blue-green body remains visible under an open sky. The warm sun
        // grazes moving wave crests, while the true dark trees mirror at the banks.
        vec3 image=reflection*vec3(.42,.58,.65);
        diffuseColor.rgb*= (.84+.28*swell)*(1.0-.32*shadow);
        float cobbles=texture2D(uValleySwatch,p/12.0+vec2(ripples.x,crosswind)*.014).a;
        float bed=vRiverBed*nearby*(.58+.42*smoothstep(.28,.66,swell));
        vec3 stonyBed=mix(vec3(.044,.092,.078),vec3(.25,.28,.19),smoothstep(.25,.73,cobbles));
        diffuseColor.rgb=mix(diffuseColor.rgb,stonyBed,bed*.69);
        diffuseColor.rgb=mix(diffuseColor.rgb,image,fresnel);
        float cap=smoothstep(.13,.39,ripples.y+crosswind*.48)
          *smoothstep(.33,.64,swell)*(.34+.66*nearby);
        diffuseColor.rgb+=vec3(.13,.16,.14)*cap*(.32+.68*sun);
        vec3 facet=normalize(vec3(ripples.x*.14,1.0,ripples.y*.16+crosswind*.08));
        float skyGlint=dot(reflect(-eye,facet),normalize(vec3(-.36,.31,-.91)));
        float sunset=smoothstep(.938,.998,skyGlint)*(1.0-shadow);
        diffuseColor.rgb+=vec3(.31,.16,.068)*sunset*(.12+.88*cap);
      ` : `#include <color_fragment>
        vec2 p = vValleyPosition.xz;
        float fold=texture2D(uValleySwatch,p/84.0).r;
        float pasture=texture2D(uValleySwatch,p/44.0+vec2(fold*.33,.14)).r;
        vec2 grainUV=vec2(p.x*.046+p.y*.023,p.y*.071-p.x*.028+vValleyPosition.y*.017);
        float ridgeShade = smoothstep(245.,420.,length(vec2(p.x*.75, min(0.,p.y+140.))));
        float strata = texture2D(uValleySwatch,vec2((p.x+p.y)*.028,vValleyPosition.y*.13+fold*.33)).g;
        diffuseColor.rgb *= 1.0 + ridgeShade * (strata-.5)*.43;
        vec3 grain=texture2D(uValleySwatch,grainUV+fold*.2).rgb;
        float nearby=1.0-smoothstep(90.0,240.0,distance(cameraPosition,vValleyPosition));
        vec3 soils=mix(vec3(.65,.70,.62),vec3(1.18,1.04,.80),smoothstep(.35,.65,pasture));
        diffuseColor.rgb *= mix(vec3(1.0),soils,.48+.52*nearby);
        diffuseColor.rgb *= 1.0 + nearby*((grain.g-.5)*.13+(grain.b-.5)*.13);
      `)
      // Mist settles on the lake, while sunlit peaks above it keep their relief
      // even at distances where the scene fog has reached full opacity.
      .replace('#include <fog_fragment>', `
        vec3 rockLight = gl_FragColor.rgb;
        #include <fog_fragment>
        float range = distance(cameraPosition,vValleyPosition);
        float ridge = smoothstep(290.,850.,range)*smoothstep(5.,85.,vValleyPosition.y);
        vec3 haze = linearToOutputTexel(vec4(.104,.156,.238,1.)).rgb;
        gl_FragColor.rgb = mix(gl_FragColor.rgb, mix(haze,rockLight,.48), .70*ridge);
        float hollow = smoothstep(300., 800., range)
          * (1. - smoothstep(-35., 45., vValleyPosition.y));
        vec3 valleyMist = linearToOutputTexel(vec4(.34, .37, .43, 1.)).rgb;
        gl_FragColor.rgb = mix(gl_FragColor.rgb, valleyMist, hollow);`)
  }
  return material
}

function landColor(out: Color, x: number, z: number, y: number, d: number, gx: number, gz: number): void {
  const slope = Math.hypot(gx,gz)
  const pasture = .50+.26*Math.sin(x*.047+z*.023)+.20*Math.cos(z*.045-x*.025)
  out.copy(grass).lerp(wheat,pasture).lerp(dryGrass,smooth(14,35,y)*.55)
  const exposed = smooth(.44,1.14,slope)
  out.lerp(granite,exposed*.86).lerp(gravel,1-smooth(.1,3.8,d))
  if (d<0) out.lerp(wetStone,smooth(0,3,-d))
  // The rising sun sits to the left of the far pass. Wide planes retain a shared
  // value across many triangles; dark cool slopes separate consecutive ridges.
  const distance = Math.hypot(x*.75,Math.min(0,z+140))
  out.lerp(farStone,smooth(68,265,distance)*smooth(6,35,y)*.91)
  out.lerp(distantStone,smooth(166,370,distance)*.46)
  if (distance > 245) {
    const shelf = smooth(245,455,distance)
    const graniteBand = smooth(15,90,y)
    const snow = smooth(110,150,y + 9*Math.sin(x*.05+z*.04)) * (1-smooth(.64,1.45,slope))
    out.lerp(pineReflection, shelf*.58).lerp(gravel, shelf*(1-smooth(LAKE_Y,LAKE_Y+9,y)))
    out.lerp(granite, shelf*Math.max(exposed,graniteBand)).lerp(farStone,shelf*graniteBand*.58)
    out.lerp(grass, shelf * (1-exposed) * (1-smooth(24,61,y)) * .48)
    out.lerp(ice,shelf*snow)
  }
  const light = (gx*.80+gz*.29+.54)/Math.sqrt(1+slope*slope)
  const lee = 1-smooth(-.07,.58,light)
  // A single graze from the upper-left warms exposed grass, while the rounded
  // shoulders and the mouths of the two western gullies carry a cool core shadow.
  const gully = .22*ellipse(x+35+.43*(z+29),z+29,11,28)
    +.21*ellipse(x+44+.48*(z+96),z+96,12,31)
  const close=1-smooth(195,365,distance)
  out.multiplyScalar(.71+.45*Math.max(-.45,Math.min(1,light)))
  out.r*=1+close*(.12*(1-lee)-lee*.10-gully)
  out.g*=1-close*(lee*.07+gully*.63)
  out.b*=1+close*(lee*.085-.08*(1-lee))
}

// The denser inner section follows each bend. The wide outer steps resolve only
// the larger ridgelines, where a fine mesh would add cost without visible detail.
const ice = new Color(0xeee1cf)
const offsets = [0,5,10,13,16,19,22,26,30,35,40,46,53,61,71,82,96,112,130,151,175,203]
offsets.unshift(...offsets.slice(1).reverse().map(v => -v))
for (let x=225; x<1400; x+=x<1000?22:52) offsets.unshift(-x)
for (let x=225; x<=2250; x+=x<920?8:x<1150?22:52) offsets.push(x)

function landRows(): number[] {
  const rows: number[] = []
  for (let z=-1950; z<1350;) {
    rows.push(z)
    z += z < -970 || z > 240 ? 48 : z < -352 || z > 100 ? 8 : z < -246 ? 7 : z < -156 && z > -211 ? 2.5 : 4.5
  }
  return rows
}

const rows = landRows()
let bankHeights: Float32Array | undefined

// The ridge follows the outside of the bend. The corridor remains below the
// lake even where the grid gets coarser near the end of the course.
export function lakeRouteDistance(x: number, z: number): number {
  let distance = Infinity
  for (let i=1; i<SKYKNOT_COURSE.length; i++) {
    const a=SKYKNOT_COURSE[i-1].center, b=SKYKNOT_COURSE[i].center
    const dx=b.x-a.x, dz=b.z-a.z
    const t=Math.min(1,Math.max(0,((x-a.x)*dx+(z-a.z)*dz)/(dx*dx+dz*dz)))
    distance=Math.min(distance,Math.hypot(x-a.x-t*dx,z-a.z-t*dz))
  }
  return distance
}

function lakeBed(x: number, z: number): number {
  const distance = lakeRouteDistance(x,z)
  const fold = .5+.24*Math.sin(.021*x+.013*z)+.26*Math.sin(.012*x-.023*z)
  const spurs = 14*Math.sin(x*.031-z*.024)+6*Math.sin(x*.042+z*.055)+4*Math.sin(x*.104+z*.062)
  const shore = distance + spurs + 36*fold
  let y = LAKE_Y - 24 + (47+32*fold+spurs)*smooth(65,225,shore)
  y += (91+73*fold+spurs*.7)*smooth(250,560,shore)
  return y
}

// The old race obstacles keep their original hit volumes. Sculpt their crowns
// and lower talus slopes directly into the lake bed so they never hover.
function graniteOutcrops(x: number, z: number, ground: number): number {
  for (const { center, collisionRadius: radius } of WORLD_ISLANDS) {
    if (!radius || center.z > -300) continue
    const dx = x - center.x, dz = z - center.z
    if (Math.abs(dx) > 4 * radius || Math.abs(dz) > 4 * radius) continue
    const r = Math.hypot(dx + dz*.14, dz) / radius
    const crest = center.y + radius
    const ledge = crest - 4 * r * r - 31 * smooth(.64, 1.4, r)
    const apron = LAKE_Y + (crest - LAKE_Y - 25) * (1 - smooth(.8, 2.6, r))
    const cleft = (Math.sin(x * .41) + Math.sin(z * .29)) * Math.min(1, r) * 2.6
    ground = Math.max(ground, ledge + cleft, apron + cleft - 4)
  }
  return ground
}

function bankField(): Float32Array {
  if (!bankHeights) {
    bankHeights = new Float32Array(rows.length*offsets.length)
    for (let r=0; r<rows.length; r++) {
      const z=rows[r], axis=openingRiverX(z)
      for (let c=0; c<offsets.length; c++) {
        const x = axis+offsets[c]
        const mix = Math.max(smooth(300,515,Math.abs(x)), smooth(345,570,-z), smooth(76,195,z))
        const bank = mix===1 ? 0 : groundAt(x,z,shoreDistance(x,z))+openingExitDrop(x,z)
        const land = bank*(1-mix)+(mix>0 ? lakeBed(x,z)*mix : 0)
        bankHeights[r*offsets.length+c] = z < -258 ? graniteOutcrops(x, z, land) : land
      }
    }
  }
  return bankHeights
}

function cellFor(positions: readonly number[], value: number): number {
  let low=0, high=positions.length-1
  while (high-low>1) {
    const mid = (low+high)>>>1
    if (positions[mid] <= value) low=mid
    else high=mid
  }
  return low
}

/** The actual triangulated banks, for draping ground detail over undulating slopes. */
export function openingRenderedGroundHeight(x: number, z: number): number {
  const r = cellFor(rows,z), stride = offsets.length
  const tz = Math.min(1,Math.max(0,(z-rows[r])/(rows[r+1]-rows[r])))
  const axis = openingRiverX(rows[r])*(1-tz)+openingRiverX(rows[r+1])*tz
  const distance = x-axis, c = cellFor(offsets,distance)
  const tx = Math.min(1,Math.max(0,(distance-offsets[c])/(offsets[c+1]-offsets[c])))
  const field = bankField(), i = r*stride+c
  const a=field[i], b=field[i+1], e=field[i+stride], f=field[i+stride+1]
  return tx+tz<=1 ? a+(b-a)*tx+(e-a)*tz : f+(b-f)*(1-tz)+(e-f)*(1-tx)
}

function valleyLand(material: MeshBasicMaterial, rows: number[]): Mesh {
  const data = surface(), tint = new Color()
  const distances: number[] = []
  const field = bankField()
  for (const z of rows) {
    const axis = openingRiverX(z)
    for (const offset of offsets) {
      const x = axis+offset, d = shoreDistance(x,z)
      data.xyz.push(x,field[distances.length],z)
      distances.push(d)
    }
  }
  const stride = offsets.length
  for (let row=0; row<rows.length; row++) for (let col=0; col<stride; col++) {
    const i = row*stride+col
    const a = 3*(i-(col>0?1:0)), b = 3*(i+(col+1<stride?1:0))
    const c = 3*(i-(row>0?stride:0)), e = 3*(i+(row+1<rows.length?stride:0))
    const gx = (data.xyz[b+1]-data.xyz[a+1])/(data.xyz[b]-data.xyz[a])
    // Adjacent rows slide sideways with the river axis.
    const gz = (data.xyz[e+1]-data.xyz[c+1]-gx*(data.xyz[e]-data.xyz[c]))/(data.xyz[e+2]-data.xyz[c+2])
    landColor(tint,data.xyz[3*i],data.xyz[3*i+2],data.xyz[3*i+1],distances[i],gx,gz)
    data.rgb.push(tint.r,tint.g,tint.b)
    if (col+1<stride && row+1<rows.length) {
      data.faces.push(i,i+stride,i+1,i+1,i+stride,i+stride+1)
    }
  }
  return mesh('OpeningValley_ConnectedBanksAndGraniteRanges',data,material)
}

// A separate low-frequency surface below the falls avoids a second reflection pass.
function mountainLake(material: MeshBasicMaterial): Mesh {
  const s=surface(), tint=new Color(), light=new Color(0x7ba9ac)
  const stride=61
  for (let row=0; row<46; row++) for (let col=0; col<stride; col++) {
    const x=-880+col*44, z=-1480+row*36
    const glint = .47+.06*Math.cos(z*.43+x*.008)+.11*Math.sin(z*.046+x*.018)
    tint.copy(deep).lerp(light,glint)
    const i=point(s,x,LAKE_Y,z,tint)
    if (row && col) s.faces.push(i-stride-1,i-1,i-stride,i-stride,i-1,i)
  }
  const lake = mesh('Alpine lake', s, material)
  lake.geometry.setAttribute('riverBed', new Float32BufferAttribute(new Float32Array(stride * 46), 1))
  return lake
}

function valleyWater(material: MeshBasicMaterial, rows: number[]): Mesh {
  const s = surface(), tint = new Color()
  const bed: number[]=[]
  const waterOffsets = [-40,-25,-18,-14,-9,-4,1,6,12,16,20,26,33,40,48,56]
  for (let row=0; row<rows.length; row++) {
    const z = rows[row], axis = openingRiverX(z)
    for (let col=0; col<waterOffsets.length; col++) {
      const x = axis+waterOffsets[col], d = shoreDistance(x,z)
      const shallow = smooth(-7,.3,d)
      const silver = ellipse(x-axis+6,z+103,7,48)+ellipse(x-axis+8,z+183,6,42)
      const sky = .10+.045*Math.sin(z*.051+x*.038)+.04*Math.cos(z*.025-x*.102)+.16*silver
      const woods = x<axis ? ellipse(0,z+37,1,32)+.86*ellipse(0,z+85,1,28)
        : .74*ellipse(0,z+46,1,20)+.45*ellipse(0,z+145,1,21)
      tint.copy(deep).lerp(shallows,shallow*.79).lerp(reflectedSky,sky)
      tint.lerp(pineReflection,Math.min(.72,woods*smooth(-12,-3,d)*.59))
      bed.push(shallow)
      const i = point(s,x,OPENING_WATER_Y+openingExitDrop(x,z),z,tint), stride = waterOffsets.length
      if (col+1<stride && row+1<rows.length) s.faces.push(i,i+stride,i+1,i+1,i+stride,i+stride+1)
    }
  }
  // The crest channel meets the waterfall mesh exactly at its upstream seam.
  const banks = [-1,-.65,0,.65,1]
  const headwater = [215.8,218,222,225.5,229,233,237,242,247,251.5,256,259,263,265,268].reverse()
  for (let r=0; r<headwater.length; r++) {
    const z = -headwater[r], stream = springAt(z)
    for (let b=0; b<banks.length; b++) {
      const lateral = banks[b]
      tint.copy(deep).lerp(shallows,.34+.49*lateral*lateral)
      const x = stream.x+lateral*stream.width
      bed.push(.29+.5*lateral*lateral)
      const i = point(s,x,stream.y+openingExitDrop(x,z),z,tint)
      if (b+1<banks.length && r+1<headwater.length) {
        s.faces.push(i,i+banks.length,i+1,i+1,i+banks.length,i+banks.length+1)
      }
    }
  }
  const river=mesh('OpeningValley_MeanderingRiverAndFallsPool',s,material)
  river.geometry.setAttribute('riverBed',new Float32BufferAttribute(bed,1))
  return river
}

function headwaterLand(material: MeshBasicMaterial): Mesh {
  const s = surface(), tint = new Color()
  const sides = [-18,-13,-9,-5,-2,0,.6,1,1.4,2.2,3,6,11,18,27,39,53,58]
  for (let z=-280; z<=-208; z+=2) {
    const stream = springAt(z)
    for (let b=0; b<sides.length; b++) {
      // The middle four samples follow the exact shore as the stream narrows.
      const x = stream.x+(b<6 ? sides[b]-stream.width : b<8 ? -stream.width+2*stream.width*(b-5)/3
        : b===8 ? stream.width : stream.width+sides[b]-1.4)
      const y = openingGroundHeight(x,z)
      const gx = (openingGroundHeight(x+.5,z)-openingGroundHeight(x-.5,z))
      const gz = (openingGroundHeight(x,z+.5)-openingGroundHeight(x,z-.5))
      const d = Math.abs(x-stream.x)-stream.width
      landColor(tint,x,z,y,d,gx,gz)
      tint.lerp(granite,smooth(3,12,d)*.23)
      // Tuck the perimeter underneath the wider terrain at the blend-out.
      const base = groundAt(x,z,shoreDistance(x,z))
      const sink = 1-smooth(0,2,y-base)
      const i = point(s,x,y+openingExitDrop(x,z)-sink*1.8,z,tint), stride = sides.length
      if (b+1<stride && z< -208) s.faces.push(i,i+stride,i+1,i+1,i+stride,i+stride+1)
    }
  }
  return mesh('OpeningValley_HangingHeadwaterAndSpring',s,material)
}

function random(seed: number): number {
  const v = Math.sin(seed*91.733+18.123)*43758.5453
  return v-Math.floor(v)
}

// Oblique, fractured stone shelves occur in groups on outside bends. The quiet
// inner bends instead collect light gravel in shallow crescent beaches.
const slabs = [
  [-1,-13,4.4,2.9,6.3,-.27,.95],[-1,-21,2.1,2.6,4.6,.09,.68],
  [1,-42,3.3,3.5,6.8,-.36,1.35],[1,-51,1.1,3.1,4.4,-.28,.78],
  [-1,-74,4.5,4.4,9.3,-.18,1.75],[-1,-86,1.0,3.5,5.1,.12,.9],
  [1,-105,4.4,3.5,7.8,.34,1.5],[1,-115,1.1,2.8,5.3,.25,.74],
  [-1,-141,3.8,4.2,8.0,-.31,1.55],[-1,-151,1.6,3.2,4.7,-.27,.85],
  [1,-162,4.0,3.5,5.7,.32,.92],[-1,-204,2.4,4.6,6.3,.23,.89],
] as const
const outline = [[-.8,-1],[-1,-.32],[-.78,.65],[-.29,1],[.67,.85],[1,.24],[.81,-.68],[.21,-1]] as const
const stoneCap = new Color(0x858074), stoneShade = new Color(0x3b514f), stoneFace = new Color(0x5c6667)
const sand = new Color(0x918572), silt = new Color(0x62736a)

// A dark fissure follows two adjacent faces of an outcrop, narrowing at its
// outer ends. Interpolating face points keeps the feature seated on the stone.
function fissure(s: Surface, peak: number, rim: number[], width: number, seed: number): void {
  const edge = Math.floor(random(seed+84)*rim.length), a=3*rim[edge], b=3*rim[(edge+1)%rim.length]
  const top=3*peak, darkness=stoneShade.clone().multiplyScalar(.68)
  const coords=(r: number,t: number) => [
    s.xyz[top]*(1-r)+(s.xyz[a]*(1-t)+s.xyz[b]*t)*r,
    s.xyz[top+1]*(1-r)+(s.xyz[a+1]*(1-t)+s.xyz[b+1]*t)*r+.022,
    s.xyz[top+2]*(1-r)+(s.xyz[a+2]*(1-t)+s.xyz[b+2]*t)*r,
  ]
  let previous=-1
  for (const [r,t,w] of [[.12,.48,0],[.38,.62,1],[.65,.46,.68],[.88,.52,0]]) {
    const left=coords(r,t-w*width), right=coords(r,t+w*width)
    const i=point(s,left[0],left[1],left[2],darkness)
    point(s,right[0],right[1],right[2],darkness)
    if (previous>=0) s.faces.push(previous,i,previous+1,previous+1,i,i+1)
    previous=i
  }
}

function depositRock(s: Surface, x: number, z: number, side: number, w: number, l: number,
  yaw: number, height: number, seed: number): void {
  const tint=new Color(), sin=Math.sin(yaw), cos=Math.cos(yaw)
  const crown: number[] = [], wet: number[] = [], toe: number[] = []
  const summitY=openingRenderedGroundHeight(x,z)+height*.89
  const crownTone=stoneCap.clone().lerp(stoneFace,.18+.32*random(seed))
  const peak=point(s,x-w*.23*side,summitY,z+l*(random(seed+69)-.5)*.43,crownTone)
  for (let i=0; i<outline.length; i++) {
    const [u,v]=outline[i], cut=.76+.39*random(seed+i*3)
    const dx=(w*u*cos+l*v*sin)*cut, dz=(l*v*cos-w*u*sin)*cut
    const gx=x+dx, gz=z+dz, floor=openingRenderedGroundHeight(gx,gz)
    const buried=smooth(-.35,.83,dx*side/w)
    // The uphill side disappears under the turf; the river-facing edge is the
    // fractured face. Every toe is explicitly below the local bed or dry bank.
    const top=floor+height*(.54-buried*.98+(random(seed+i+42)-.5)*.30)
    const bottom=Math.min(floor-.75,OPENING_WATER_Y-.78)
    const wetLine=Math.min(top-.025,Math.max(bottom+.04,OPENING_WATER_Y+.23+.17*random(seed+i+81)))
    tint.copy(crownTone).lerp(stoneFace,.14+.40*random(seed+i+99))
    tint.lerp(stoneShade,.67*(1-smooth(OPENING_WATER_Y+.05,OPENING_WATER_Y+.65,top)))
    crown.push(point(s,gx,top,gz,tint))
    tint.copy(stoneFace).lerp(stoneShade,.20+.52*(1-smooth(OPENING_WATER_Y+.15,OPENING_WATER_Y+.7,wetLine)))
    wet.push(point(s,gx+dx*.025,wetLine,gz+dz*.025,tint))
    toe.push(point(s,gx+dx*.08,bottom,gz+dz*.08,stoneShade))
  }
  for (let i=0; i<crown.length; i++) {
    const j=(i+1)%crown.length
    s.faces.push(peak,crown[i],crown[j],crown[i],wet[i],crown[j],crown[j],wet[i],wet[j],
      wet[i],toe[i],wet[j],wet[j],toe[i],toe[j])
  }
  if(w>2) fissure(s,peak,crown,.035,seed)
}

// Resistant seams run diagonally through groups of ledges, reappearing across
// turf gaps. Each downstream toe and both ends blend into the sampled hillside.
const exposures = [
  [-1,-28,17,28,.32,1.6],[-1,-60,12,19,.22,1.1],[-1,-79,24,23,.47,1.9],
  [1,-28,20,20,.34,1.2],[1,-63,16,31,-.42,1.8],[1,-80,27,22,-.32,1.3],
  [-1,-112,19,29,.39,1.7],[-1,-151,15,34,.43,1.3],
  [1,-132,22,26,-.21,1.8],[1,-175,29,16,-.43,1.35],
] as const

function graniteSeams(s: Surface): void {
  const bands = [-2.8,-2.25,-1.64,-.67,1.1,3.1]
  const relief = [-.41,.07,.54,.88,.67,-.43]
  const faces = [0x645e53,0x64645b,0x797368,0x8c816d,0x908367]
  const tint=new Color()
  for (let i=0;i<exposures.length;i++) {
    const [side,cz,offset,extent,slant,h]=exposures[i]
    for(let band=0;band<bands.length-1;band++) {
      let previous = -1
      for(let j=0;j<=14;j++) {
        const t=j/14, z=cz+(t-.5)*extent*.74
        const envelope=Math.pow(Math.sin(Math.PI*t),.85)
        const crack = .5+.5*Math.cos(t*14.6+i*.76)
        const burial = .36+.51*Math.pow(crack,3)+(1-envelope)*.75
        const spread=.8+.19*Math.sin(j*.82+i)+.19*random(i*85+j)
        const center=openingRiverX(z)+side*(riverAt(z,2)+offset+(t-.5)*extent*slant+
          Math.sin(t*5+i)*1.25)
        const brightness=.89+.17*Math.sin(t*3.7+i)+.09*random(j+i*21)
        tint.setHex(faces[band]).multiplyScalar(brightness*(side<0?.86:1.10))
        const first=s.xyz.length/3
        for (let k=band;k<=band+1;k++) {
          const x=center+side*bands[k]*spread*(.48+.52*envelope)
          const y=openingRenderedGroundHeight(x,z)-burial+envelope*h*relief[k]*spread
          point(s,x,y,z,tint)
        }
        if (previous >= 0) {
          if (side>0) s.faces.push(previous,first,previous+1,previous+1,first,first+1)
          else s.faces.push(previous,previous+1,first,previous+1,first+1,first)
        }
        previous=first
      }
    }
  }
}

function shingleAndGranite(material: MeshBasicMaterial): Mesh {
  const s = surface(), tint = new Color()
  graniteSeams(s)
  for (let i=0;i<slabs.length;i++) {
    const [side,z,bankOffset,w,l,yaw,height]=slabs[i]
    const center = openingRiverX(z)+side*(riverAt(z,2)+bankOffset*.60)
    const seed=i*137+21
    depositRock(s,center,z,side,w*.95,l*.79,yaw,height,seed)
    // A split runs obliquely inland. A few worn fragments collect near its foot.
    depositRock(s,center+w*.63*side,z+l*.38,side,w*.69,l*.55,yaw+.33,height*.74,seed+36)
    for(let j=0;j<3+i%3;j++) {
      const pebbleSeed=seed+j*16, size=.34+random(pebbleSeed+18)*.77
      const px=center-side*w*(.42+random(pebbleSeed)), pz=z+l*(random(pebbleSeed+41)*2-.67)
      depositRock(s,px,pz,side,size,size*(1.05+random(pebbleSeed+15)),yaw+j*.81,size*.68,pebbleSeed+64)
    }
  }
  for (const [side,z0,span,width] of [[1,7,19,3.4],[-1,-43,21,3.6],[1,-78,15,2.9],
    [-1,-117,22,4.4],[1,-147,16,3.5],[-1,-179,19,3.2]] as const) {
    for (let j=0; j<=12; j++) {
      const t=j/12, z=z0+(t-.5)*span, axis=openingRiverX(z)
      const edge=riverAt(z,2)+(side<0?1.4*Math.sin(z*.064):1.2*Math.cos(z*.051+.8))
      const taper=Math.sin(Math.PI*t), cross=[-width*taper,0,2.0*taper,4.3*taper]
      for (let c=0; c<cross.length; c++) {
        const x=axis+side*(edge+cross[c])
        const y=Math.max(openingRenderedGroundHeight(x,z)+.055,OPENING_WATER_Y+taper*[.04,.30,.48,.20][c])
        tint.copy(silt).lerp(sand,c===0?.22:c===1?.72:.87)
        const i=point(s,x,y,z,tint), n=cross.length
        if(c+1<n && j<12) {
          if(side>0) s.faces.push(i,i+n,i+1,i+1,i+n,i+n+1)
          else s.faces.push(i,i+1,i+n,i+1,i+n+1,i+n)
        }
      }
    }
  }
  return mesh('OpeningValley_ShingleBeachesAndSplitGranite',s,material)
}

// Sedge grows in shallow scoops around bars rather than in continuous borders.
// On the dry backs of those same bars, taller straw seedheads lean downriver.
const sedgePatches=[
  [-1,-5,12,3.2],[-1,-22,18,5.1],[1,-13,14,2.6],[1,-42,19,4.1],
  [-1,-56,23,3.4],[1,-75,11,2.8],[-1,-90,19,5.4],[1,-106,24,4.3],
  [-1,-119,16,3.8],[-1,-141,19,4.9],[1,-156,13,5.0],[-1,-181,16,2.9],
] as const

function riverGrass(clock: {value:number}): Mesh {
  const s=surface(), sway:number[]=[]
  const moss=new Color(0x686f4a), sedge=new Color(0x9c884f), straw=new Color(0xd8b775)
  const sunTip=straw.clone(), shade=moss.clone()
  for(let index=0;index<sedgePatches.length;index++) {
    const [side,cz,reach,depth]=sedgePatches[index]
    for(let tuft=0;tuft<38;tuft++) {
      const seed=index*900+tuft*21, t=random(seed+9)
      const z=cz+(t-.5)*reach, bulge=Math.sin(t*Math.PI)
      const offset=1.45+depth*(.42*Math.sin(t*7.9+index)+random(seed+18)*bulge)
      const x=openingRiverX(z)+side*(riverAt(z,2)+offset)
      if (shoreDistance(x,z)<.65) continue
      const hue=random(seed+31), height=(.32+.48*hue)*(.56+.44*bulge)
      shade.copy(moss).lerp(sedge,hue*.7)
      sunTip.copy(sedge).lerp(straw,.38+hue*.59)
      for(let blade=0;blade<7;blade++) {
        const b=seed+blade*23, angle=6.283*random(b+37)
        const px=x+(random(b+67)-.5)*.57, pz=z+(random(b+74)-.5)*.53
        const y=openingRenderedGroundHeight(px,pz)-.045
        const h=height*(.61+.58*random(b+54)), w=.029+.049*random(b+43)
        const dx=w*Math.cos(angle), dz=w*Math.sin(angle)
        const leanX=.12+h*.43*Math.sin(angle), leanZ=.12+h*.39*Math.cos(angle)
        const i=point(s,px-dx,y,pz-dz,shade)
        point(s,px+dx,y,pz+dz,shade)
        point(s,px+leanX*.34+dx*.48,y+h*.64,pz+leanZ*.34+dz*.48,sunTip)
        point(s,px+leanX,y+h,pz+leanZ,sunTip)
        s.faces.push(i,i+1,i+2,i,i+2,i+3)
        sway.push(0,0,.29,h)
      }
    }
  }
  const mat=new MeshBasicMaterial({vertexColors:true,side:DoubleSide})
  mat.onBeforeCompile=shader=>{
    shader.uniforms.uSedgeTime=clock
    shader.vertexShader=shader.vertexShader
      .replace('#include <common>','#include <common>\nuniform float uSedgeTime; attribute float tipSway;')
      .replace('#include <begin_vertex>',`#include <begin_vertex>
        float wind=sin(uSedgeTime*1.6+position.z*.46+position.x*.2);
        transformed.x+=wind*.09*tipSway*step(.0,uSedgeTime);`)
  }
  const reeds=mesh('OpeningValley_SedgeAndOatgrassBars',s,mat)
  reeds.geometry.setAttribute('tipSway',new Float32BufferAttribute(sway,1))
  return reeds
}

// Reflect the actual trees, headlands and waterfall in a small unlit pass.
// It shares their geometry and skips the dragon, HUD, particles and distant game
// islands. Reprojecting the last capture keeps it stable as the camera advances.
function reflectBanks(water: Mesh, lake: Mesh, terrain: Group, mirror: RiverMirror): void {
  const plane = new Reflector(new BufferGeometry(),{
    textureWidth:320,textureHeight:192,multisample:0,clipBias:.001,
  })
  plane.rotation.x=-Math.PI/2
  plane.position.y=OPENING_WATER_Y
  plane.updateMatrixWorld()
  const inversePlane=plane.matrixWorld.clone().invert()
  const mirrorMatrix=(plane.material as ShaderMaterial).uniforms.textureMatrix.value as Matrix4
  const scene=new Scene()
  scene.background=new Color(0x75989c)
  const painted=new MeshBasicMaterial({vertexColors:true})
  const unpainted=new MeshBasicMaterial({color:0x64615c})
  mirror.image.value=plane.getRenderTarget().texture
  let paintedWorld=false, lastRefresh=-Infinity
  const lastPosition=new Vector3(Infinity,Infinity,Infinity)
  // Share one reflection capture between the river and lower lake.
  lake.onBeforeRender=water.onBeforeRender=(renderer,world,camera,geometry,material,group)=>{
    if (!terrain.parent) return
    const level = OPENING_WATER_Y + (LAKE_Y - OPENING_WATER_Y) * smooth(238, 362, -camera.position.z)
    if (camera.position.y <= level + .04) return
    const now=performance.now()
    if (now-lastRefresh<85 && lastPosition.distanceToSquared(camera.position)<12) return
    if (level !== plane.position.y) {
      plane.position.y = level
      plane.updateMatrixWorld()
      inversePlane.copy(plane.matrixWorld).invert()
    }
    if (!paintedWorld) {
      // The other art is attached to the opening as sibling groups at scene setup.
      for (const sibling of terrain.parent.children) {
        sibling.traverseVisible(source=>{
          if (!(source instanceof Mesh) || source===water || source===lake || Array.isArray(source.material)
            || source.material.transparent || !source.geometry.getAttribute('position')) return
          const copy=source.clone(false)
          // The evergreen and larch canopy silhouettes live in a cutout atlas.
          // Their original cheap unlit material retains both the holes and dark needles.
          copy.material=source.material instanceof MeshBasicMaterial && source.material.map
            ? source.material : source.geometry.getAttribute('color') ? painted : unpainted
          copy.onBeforeRender=()=>{}
          copy.matrixAutoUpdate=false
          copy.matrix.copy(source.matrixWorld)
          scene.add(copy)
        })
      }
      paintedWorld=true
    }
    scene.fog=world.fog
    plane.onBeforeRender(renderer,scene,camera,geometry,material,group)
    // The mesh holds world-space river positions, whereas Reflector expects
    // a local XY plane. Remove that plane's transform from its projection.
    mirror.projection.value.copy(mirrorMatrix).multiply(inversePlane)
    lastRefresh=now
    lastPosition.copy(camera.position)
  }
  const waterMaterial=water.material as MeshBasicMaterial
  waterMaterial.addEventListener('dispose',()=>{
    plane.dispose()
    plane.geometry.dispose()
    painted.dispose()
    unpainted.dispose()
    scene.clear()
  })
}

export function updateOpeningRiver(terrain: Group, seconds: number, reducedMotion: boolean): void {
  terrain.userData.riverClock.value = reducedMotion ? -1 : seconds
}

export function createOpeningValleyTerrain(): Group {
  const root = new Group(), clock = {value:-1}
  const mirror: RiverMirror = {image:{value:null},projection:{value:new Matrix4()}}
  const swatch=groundSwatch(), land=surfaceMaterial(swatch,clock)
  const river=valleyWater(surfaceMaterial(swatch,clock,mirror),rows.filter(z=>z>=-390&&z<=100))
  const lake = mountainLake(river.material as MeshBasicMaterial)
  land.addEventListener('dispose',()=>swatch.dispose())
  root.userData.riverClock = clock
  root.name = 'OpeningValley_Terrain'
  root.add(valleyLand(land,rows),lake,headwaterLand(land),river,shingleAndGranite(land),riverGrass(clock))
  reflectBanks(river,lake,root,mirror)
  return root
}
