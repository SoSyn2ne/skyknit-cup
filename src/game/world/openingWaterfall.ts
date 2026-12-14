import {
  BufferGeometry, DoubleSide, Float32BufferAttribute, Group, Mesh, MeshBasicMaterial,
  ShaderMaterial, UniformsLib, UniformsUtils,
} from 'three'
import { PaintedFacets, type Point } from './airwayStonework'

// The upper notch carries the stream south out of the highlands. The western spur
// tapers away before it reaches the first gate at x = 0, z = -220.
const crest = [
  [16.7, -213, 2], [21, -207, 18], [24, -204, 31], [27.5, -202, 40],
  [30.3, -200.3, 49.8], [33.9, -201.1, 49.1], [39, -200.7, 49.1],
  [44, -201.5, 49.1], [47.5, -201.8, 49.7], [51.2, -201.2, 53.3],
  [56, -204.2, 55.2], [62.7, -210.8, 59.0], [68, -209.5, 55.7],
  [75.5, -211.2, 43], [81.8, -216, 28], [89, -223, 9],
] as const

const layers = [
  // fraction of height, horizontal setback from the lip, exposed stone tone
  [0, 9.9, 0x4b5758], [.16, 8.3, 0x525a5a], [.31, 7.3, 0x666b66],
  [.34, 4.7, 0x535853], [.52, 4.35, 0x636461], [.57, 2.6, 0x555e5d],
  [.76, 2.0, 0x70716a], [.81, 1.4, 0x666761], [1, 0, 0x777563],
] as const

function makeBluffGeometry() {
  const stone = new PaintedFacets()
  const foot = -9
  const rows = layers.map(([fraction, setback], row) => crest.map(([x,z,height], i): Point => {
    const notch = i >= 4 && i <= 8
    const fold = Math.sin(i*1.81 + row*.29)*Math.sin(fraction*Math.PI)
    // Beds run into the hillside at different heights instead of following its silhouette.
    const bedHeight = foot + (58-foot)*fraction + fold*2.9 + Math.sin(i*.55)*fraction*1.9
    const elevation = fraction===1 ? height : Math.min(height-1.1+fraction,bedHeight)
    const outcrop = notch ? 0 : Math.sin(i*.9+row*.44)*1.35 + 1.8*Math.cos(i*2.5)*Math.sin(fraction*Math.PI)
    return [x + fold * (notch ? .22 : 1.5), elevation,
      z + setback + fold*(notch ? .35 : 1.35) + outcrop*Math.sin(fraction*Math.PI)]
  }))
  for (let row=1; row<rows.length; row++) {
    for (let i=0; i<crest.length-1; i++) {
      const a=rows[row-1][i], b=rows[row-1][i+1], c=rows[row][i+1], d=rows[row][i]
      const shelf = row===3 || row===5 || row===7
      const notch = i>=4 && i<=7
      const gain = .98 + .16*Math.sin(i*1.9 + row*.37)
      const lichen = shelf && Math.sin(i*.81+row*.53)>.18
      const color = notch && !shelf ? 0x485859 : lichen ? 0x797969 : layers[row-1][2]
      stone.face([a,b,d],color,gain)
      stone.face([b,c,d],color,gain*.94)
    }
  }

  const rim = rows[rows.length-1]
  const back = rim.map(([x,y,z],i):Point => [x+1.5, y+(i>=4 && i<=8 ? .28 : 2.4*Math.sin(i)), z-13.5])
  const slope = back.map(([x,y,z],i):Point => [x+2, Math.max(2,y*.68), z-14-Math.cos(i)*1.8])
  const base = slope.map(([x,,z]):Point => [x+3,foot,z-11])
  for (let i=0; i<rim.length-1; i++) {
    stone.face([rim[i],rim[i+1],back[i+1],back[i]], i>=4 && i<=7 ? 0x595f56 : 0x70745a)
    stone.face([back[i],back[i+1],slope[i+1],slope[i]], 0x696f54, 1+.075*Math.sin(i))
    stone.face([slope[i],slope[i+1],base[i+1],base[i]],0x69715a)
  }
  for (const i of [0,rim.length-1]) {
    stone.face([...rows.map(row=>row[i]),back[i],slope[i],base[i]],0x5a5d55)
  }

  function boulder(x:number, y:number, z:number, rx:number, h:number, rz:number, tone:number, tilt:number) {
    const ring = (level:number, radius:number):Point[] => Array.from({length:7},(_,i) => {
      const angle = tilt - i*2*Math.PI/7
      const scale = radius*(1+.18*Math.sin(i*2.3+tilt))
      return [x + rx*scale*Math.cos(angle) + level*rx*.17,
        y + h*(level + level*.1*Math.cos(angle)), z + rz*scale*Math.sin(angle)]
    })
    const bottom=ring(0,.85), seam=ring(.69,1), top=ring(1,.71)
    stone.shell(bottom,seam,tone)
    stone.shell(seam,top,tone)
  }
  // Long tilted plates share a joint direction but break at different heights.
  // Each has its own split end, an exposed front plane and a thin eroded lip.
  function flake(x:number, y:number, z:number, width:number, height:number, depth:number, turn:number, seed:number) {
    const plan = [[-.54,-.16],[-.28,-.52],[.36,-.43],[.56,-.06],[.31,.39],[-.33,.53]]
    const cosine=Math.cos(turn), sine=Math.sin(turn)
    const ring = (level:number, spread:number, retreat:number):Point[] => plan.map(([px,pz],i) => {
      const ragged=1+.27*Math.sin(i*7.8+seed)
      const heel=1+.21*(1-level)*Math.cos(i*2.9+seed)
      const dx=px*width*spread*ragged*heel+width*level*(.10+.13*Math.cos(seed)), dz=pz*depth*spread+retreat
      const tilt=(px*(1.0+.86*Math.cos(seed))+pz*.8+ .48*Math.sin(seed+i*4.3))*Math.min(height*.26,3.4)
      return [x+dx*cosine-dz*sine,y+height*level+level*tilt,
        z+dx*sine+dz*cosine]
    })
    const low=ring(0,1.25,-.38), wall=ring(.68,.99,.18), lip=ring(.87,.94,.05), top=ring(1,.66+.13*Math.sin(seed),-.42)
    for(let i=0;i<plan.length;i++) {
      const next=(i+1)%plan.length, lit=.87+.17*Math.sin(seed*.6+i*1.8)
      stone.face([low[i],low[next],wall[i]],0x505b5f,lit)
      stone.face([low[next],wall[next],wall[i]],0x4d5657,lit)
      stone.face([wall[i],wall[next],lip[next],lip[i]],0x484d4c,lit)
      stone.face([lip[i],lip[next],top[next],top[i]],0x6c706d,lit)
    }
    stone.face(top,0x77796b,.99+.13*Math.sin(seed*2))
  }
  // Two gullies meet at a deep, stepped plunge shelf.
  flake(39.4,9,-194.2,8.2,15.3,6,-.24,2)
  flake(42.5,13,-196.1,6.3,10.8,5.2,-.35,6)
  flake(30.5,16.9,-195.4,9.1,10.1,5.8,-.34,9)
  flake(27.7,10,-194.6,6.5,10,4.8,-.25,3)
  flake(49.8,7.7,-195.7,9.5,10.6,5.5,-.41,5)
  flake(49.9,28.1,-198.4,4.6,10.7,3.2,-.28,12)
  // Fractured ribs are embedded into the bank, with overlapping ledges left bare
  // where the strongest water has stripped off the grass.
  for (const [x,y,z,w,h,d,n] of [
    [21,-7,-204.3,9.9,19,7.2,0],[23.3,3,-203.2,6.1,17,7.5,2],[23.1,11,-204,6.5,11,5,3],
    [24,14,-205.9,6.5,12,5.6,5],[25.2,19,-205.4,5,14,5.8,6],[26.6,25,-205.6,5.3,15.3,4.8,8],
    [27.9,32.7,-204.5,4.9,12.2,5.7,9],[30.6,38,-204.9,4.5,12.2,6.4,10],
    [49.8,38,-204,4.6,14.5,7.2,17],[52,35,-201.6,5.8,17.5,7,14],
    [54.5,40,-202.6,6.5,15.6,7.8,16],[58.4,37,-206.2,7.7,21.2,6.4,15],
    [63.4,46.7,-211.7,7.5,14.6,9,18],[68.7,41.2,-213.5,8.6,17.3,9,19],
    [52.6,6,-195.9,8.6,16.3,7,20],[56.4,14,-200,9.2,17.6,8.8,21],
    [61.7,18,-200.8,11.1,18.7,8.8,22],[69.1,10.7,-205.9,14.2,15.7,8.8,23],
    [74.2,7,-209,13.8,11.1,8.1,24],
  ]) flake(x,y,z,w,h,d,-.24-.46*Math.sin(n*1.2),n)
  // Scour rocks and talus run into the channel rather than ending at a single toe.
  for(const [x,y,z,w,h,d,n] of [
    [27,-7,-190,2.7,5.4,2.3,1],[24.8,-6.5,-193.3,4,4.8,3.3,2],[22.6,-5.8,-195.2,2.6,3.1,2,3],
    [21.1,-6.3,-192.7,1.7,2.6,1.3,5],[41.7,-6.3,-187.1,1.4,2.5,1.1,7],
    [47.6,-6.9,-190.5,2.6,3.1,2,8],[50.7,-6.1,-191.1,4.8,4.5,4.1,9],
    [53.6,-5.9,-190.8,2.8,3.7,3.3,10],[57,-5.5,-194.3,3.4,3.6,3.1,11],
    [23.8,-4.9,-195.5,2.8,5.1,3.1,12],[21.3,-4.4,-198.1,3.1,5.3,3.4,13],
    [28,-4.8,-194.2,2,4.4,2.1,14],[47.7,-5.1,-192.5,3.4,4.1,3.4,15],
  ]) boulder(x,y,z,w,h,d,0x636966,n*.61)
  // Narrow the western toe towards the falls, retaining the lip and the pool.
  // Both the height index and the reflected bluff use these same vertices.
  const geometry = stone.geometry()
  const positions = geometry.getAttribute('position')
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i)
    const inland = Math.min(1, Math.max(0, (-positions.getZ(i) - 191) / 11))
    if (x < 31) positions.setX(i, x + (31 - x) * .69 * inland)
  }
  geometry.computeVertexNormals()
  geometry.computeBoundingSphere()
  return geometry
}

type BluffTriangle = { x:number; z:number; y:number; bx:number; bz:number; by:number;
  cx:number; cz:number; cy:number; inverseArea:number }

const cellSize = 8
const cellKey = (x:number,z:number) => Math.floor(x/cellSize)*100 + Math.floor(z/cellSize)
let groundCells:Map<number,BluffTriangle[]> | undefined

function indexGround(geometry:BufferGeometry) {
  const cells = new Map<number,BluffTriangle[]>()
  const pos = geometry.getAttribute('position')
  for(let i=0; i<pos.count; i+=3) {
    const x=pos.getX(i), z=pos.getZ(i), y=pos.getY(i)
    const x1=pos.getX(i+1), z1=pos.getZ(i+1), x2=pos.getX(i+2), z2=pos.getZ(i+2)
    const bx=x1-x, bz=z1-z, cx=x2-x, cz=z2-z, area=bx*cz-bz*cx
    if(Math.abs(area)<1e-5) continue
    const tri = {x,z,y,bx,bz,by:pos.getY(i+1)-y,cx,cz,cy:pos.getY(i+2)-y,inverseArea:1/area}
    const left=Math.floor(Math.min(x,x1,x2)/cellSize), right=Math.floor(Math.max(x,x1,x2)/cellSize)
    const north=Math.floor(Math.min(z,z1,z2)/cellSize), south=Math.floor(Math.max(z,z1,z2)/cellSize)
    for(let column=left; column<=right; column++) for(let row=north; row<=south; row++) {
      const key=column*100+row
      if(!cells.has(key)) cells.set(key,[])
      cells.get(key)!.push(tri)
    }
  }
  return cells
}

/** Uppermost solid rock face, including isolated boulders. The stream and spray are permeable. */
export function openingBluffHeight(x:number,z:number):number|null {
  if(x<14 || x>98 || z< -267 || z> -184) return null
  if(!groundCells) {
    const geometry=makeBluffGeometry()
    groundCells=indexGround(geometry)
    geometry.dispose()
  }
  const faces=groundCells.get(cellKey(x,z))
  if(!faces) return null
  let height=-Infinity
  for(const f of faces) {
    const dx=x-f.x, dz=z-f.z
    const u=(dx*f.cz-dz*f.cx)*f.inverseArea, v=(f.bx*dz-f.bz*dx)*f.inverseArea
    if(u>=-1e-6 && v>=-1e-6 && u+v<=1.000001) height=Math.max(height,f.y+u*f.by+v*f.cy)
  }
  return Number.isFinite(height) ? height : null
}

// The largest chute pitches diagonally onto a shelf, then flares into a shallow
// fan. Narrow hanging falls have their own lips, direction and landing elevations.
type WaterSection = [x:number, y:number, z:number, width:number]
const headwater:WaterSection[] = [
  [41.2,50.6,-216,12.4],[40.4,50.55,-212.5,13.7],[38.8,50.37,-207.3,17.7],
  [38.4,50.26,-203.3,18.5],[38.6,50.09,-200.5,18.1],
]
const upperChute:WaterSection[] = [
  [35.9,50.07,-201,11.7],[35.5,49.78,-199.6,11.3],[35.2,48.75,-198.1,10.8],
  [35,44.7,-197.1,9.8],[34.8,38.1,-196.35,9.2],[34.3,31.3,-195.4,8.2],
  [33.8,27.5,-194.3,8.9],[33.2,25.6,-193.5,9.1],[32.7,24.5,-192.4,9.8],
]
const lowerFan:WaterSection[] = [
  [33.4,25.1,-193.7,8.6],[32.5,24.5,-191.9,10.8],[32,23.7,-190.8,11.5],
  [32.1,22.1,-190,10.6],[32.5,18.1,-189.3,9.5],[33.2,13,-188.8,10.3],
  [33.9,6.9,-188,11.9],[34.8,1.8,-186.9,13.5],[35,-4.9,-185.8,15.5],
]
const hangingVeil:WaterSection[] = [
  [45.25,50.07,-201.4,5.1],[45.7,49.8,-200,4.8],[46,48.9,-199.1,4.15],
  [46.1,43.5,-198.2,3.45],[46,34.2,-197.4,3],[45.4,26,-196.2,2.7],
  [44.9,22.6,-195.1,3.25],[44.4,21.1,-194.35,4.15],[44,20.5,-193.3,4.55],
]
const lowerVeil:WaterSection[] = [
  [44.5,21.0,-194,4.1],[44.5,20.25,-192.7,4.9],[44.3,17.7,-191.9,4.1],
  [43.85,9.9,-191.2,3.2],[43.9,1.7,-189.9,4.3],[44.45,-5,-188.8,5.7],
]
const westernSpill:WaterSection[] = [
  [31.2,25.9,-194.4,3.7],[28.7,25.35,-193.4,2.1],[27.6,24.3,-192.7,2],
  [27.2,20.7,-191.75,1.75],[26.6,14.5,-191,1.45],[26.1,8.9,-190.2,1.7],
  [25.9,7.5,-189.3,2.6],[26.2,5.6,-188.5,2.4],[26.7,-4.9,-187,3.4],
]
const hangingLace:WaterSection[] = [
  [41.4,49.9,-200.5,1.3],[41.6,48.7,-198.7,1.2],[41.3,45,-198.1,1],
  [40.85,36.5,-197.1,.78],[40.2,29.2,-196.2,.93],[39.8,24.2,-195,1.8],
]

// Stable procedural texture in water-distance coordinates. Anisotropic eddies
// turn into foam over the lips and stretch down the falls without a repeating tile.
const noiseShader = /* glsl */ `
  float noiseHash(vec2 p) {
    vec3 p3=fract(vec3(p.xyx)*.1031);
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z);
  }
  float valleyNoise(vec2 p) {
    vec2 i=floor(p), f=fract(p);
    f=f*f*(3.-2.*f);
    return mix(mix(noiseHash(i),noiseHash(i+vec2(1.,0.)),f.x),
               mix(noiseHash(i+vec2(0.,1.)),noiseHash(i+vec2(1.,1.)),f.x),f.y);
  }`
const flowVertex = /* glsl */`
  #include <fog_pars_vertex>
  uniform float elapsed;
  attribute vec2 aeration;
  varying vec2 vWater;
  varying vec2 vAeration;
  void main(){
    vAeration=aeration;
    vWater=uv;
    vec3 pos=position;
    // A little movement along open edges makes separate jets visible from the bank.
    float freeEdge=pow(abs(aeration.y*2.-1.),5.);
    pos.x+=freeEdge*.16*sin(uv.y*.54-elapsed*2.7+uv.x);
    pos.z+=.09*sin(uv.x*1.3-uv.y*.31+elapsed*2.6);
    vec4 mvPosition=modelViewMatrix*vec4(pos,1.);
    gl_Position=projectionMatrix*mvPosition;
    #include <fog_vertex>
  }`

const flowFragment = /* glsl */`
  #include <fog_pars_fragment>
  uniform float elapsed;
  varying vec2 vWater;
  varying vec2 vAeration;
  ${noiseShader}
  void main(){
    vec2 flow=vec2(vWater.x, vWater.y-elapsed*8.5);
    float warp=valleyNoise(flow*vec2(.27,.075));
    float braid=valleyNoise(vec2(flow.x*1.4+warp*2.1,flow.y*.17));
    float froth=valleyNoise(flow*vec2(.78,.48)+vec2(warp,braid)*1.9);
    float thread=valleyNoise(flow*vec2(3.5,.32)+warp*2.);
    float edge=min(vAeration.y,1.-vAeration.y);
    if(edge<.044 && froth+edge*8.<.45) discard;
    float seam=valleyNoise(vec2(flow.x*.59+warp*.56,flow.y*.065));
    float aerated=clamp(vAeration.x+.48*(braid-.5)+.44*(froth-.48)+.14*(thread-.48)+.25*(seam-.55),0.,1.);
    vec3 water=mix(vec3(.065,.21,.26),vec3(.48,.71,.74),smoothstep(.06,.58,aerated));
    water=mix(water,vec3(1.15,1.22,1.17),smoothstep(.44,.95,aerated));
    float filament=smoothstep(.62,.82,braid)*smoothstep(.29,.62,thread);
    water+=vec3(.10,.11,.10)*filament;
    gl_FragColor=vec4(water,1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    #include <fog_fragment>
  }`

function makeFlow() {
  const positions:number[]=[], uv:number[]=[], aeration:number[]=[], indices:number[]=[]
  function chute(path:WaterSection[],seed:number,baseFoam:number) {
    const columns=Math.max(3,Math.ceil(Math.max(...path.map(p=>p[3]))/.68))
    const first=positions.length/3
    let row=0, distance=0
    function crossSection(x:number,y:number,z:number,width:number,foam:number) {
      const turbulence=path===headwater ? .35 : 1
      for(let col=0;col<=columns;col++) {
        const u=col/columns, side=u-.5
        const crest=(Math.sin(u*12+seed)+.57*Math.sin(u*26+.38*seed))*.35
        const edgeCurl=side*Math.sin(distance*.41+u*3+seed)+.55*Math.cos(distance*.17+seed+u*4)
        const dx=edgeCurl*Math.pow(Math.abs(side*2),2.2)*turbulence
        const outward=(1-4*side*side)*.65+crest
        positions.push(x+side*width+dx,y+crest*turbulence*.65,z+outward*turbulence)
        uv.push(x+side*width+seed*2,distance+crest*.5+seed*11)
        aeration.push(foam+.07*Math.sin(u*12+seed),u)
        if(row>0 && col>0) {
          const d=first+row*(columns+1)+col,c=d-1,b=d-columns-1,a=b-1
          indices.push(a,c,b,b,c,d)
        }
      }
      row++
    }
    const [x0,y0,z0,width0]=path[0]
    crossSection(x0,y0,z0,width0,baseFoam)
    for(let i=1;i<path.length;i++) {
      const [x,y,z,w]=path[i], [px,py,pz,pw]=path[i-1]
      const length=Math.hypot(x-px,y-py,z-pz),steps=Math.max(1,Math.ceil(length/1.5))
      for(let j=1;j<=steps;j++) {
        const t=j/steps, h=py+(y-py)*t
        distance+=length/steps
        const rolling=path===headwater ? .18+t*.14 : .34*Math.exp(-Math.abs(h-24)*.17)+.29*Math.exp(-Math.abs(h-49)*.28)+.27*Math.max(0,(8-h)/13)
        crossSection(px+(x-px)*t,h,pz+(z-pz)*t,pw+(w-pw)*t,baseFoam+rolling)
      }
    }
  }
  chute(headwater,1,.54)
  chute(upperChute,2,.59)
  chute(lowerFan,4,.68)
  chute(hangingVeil,8,.41)
  chute(lowerVeil,6,.54)
  chute(westernSpill,7,.73)
  chute(hangingLace,9,.53)
  const geom=new BufferGeometry()
  geom.setAttribute('position',new Float32BufferAttribute(positions,3))
  geom.setAttribute('uv',new Float32BufferAttribute(uv,2))
  geom.setAttribute('aeration',new Float32BufferAttribute(aeration,2))
  geom.setIndex(indices)
  const mat=new ShaderMaterial({uniforms:UniformsUtils.merge([UniformsLib.fog,{elapsed:{value:0}}]),
    vertexShader:flowVertex,fragmentShader:flowFragment,fog:true,side:DoubleSide})
  const mesh=new Mesh(geom,mat)
  mesh.name='WaterfallSplitCurtain'
  return mesh
}

function makeBluffMaterial() {
  return new ShaderMaterial({
    uniforms:UniformsUtils.merge([UniformsLib.fog]),vertexColors:true,side:DoubleSide,fog:true,
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      varying vec3 vRock, vSlope, vPosition;
      void main() {
        vRock=color; vSlope=normal; vPosition=position;
        vec4 mvPosition=modelViewMatrix*vec4(position,1.);
        gl_Position=projectionMatrix*mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      varying vec3 vRock,vSlope,vPosition;
      ${noiseShader}
      void main() {
        vec3 n=normalize(vSlope)*(gl_FrontFacing?1.:-1.);
        vec2 outcrop=vec2(vPosition.x+vPosition.z*.37,vPosition.y-vPosition.x*.12);
        float broad=valleyNoise(outcrop*vec2(.24,.35));
        float grain=valleyNoise(outcrop*vec2(1.9,2.7));
        float bed=outcrop.y*.77+1.12*sin(outcrop.x*.27)+broad*.8;
        float joint=(1.-smoothstep(.015,.13,abs(fract(bed)-.47)))*smoothstep(.21,.68,broad);
        float leftLight=max(0.,dot(n,normalize(vec3(-.62,.69,.37))));
        float sky=clamp(n.y*.62+.45,0.,1.);
        vec3 light=mix(vec3(.54,.66,.69),vec3(1.65,1.45,1.13),leftLight);
        vec3 rock=vRock*light*(.82+.23*sky+.19*broad+.13*grain-joint*.12);
        float moss=smoothstep(.53,.86,n.y)*smoothstep(.30,.78,broad);
        rock=mix(rock,vec3(.184,.188,.091)*(.76+.4*grain),moss*.53);
        gl_FragColor=vec4(rock,1.);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`,
  })
}

function makeFoam() {
  const foam=new PaintedFacets()
  // Shock fronts gather below each distinct drop, then turn toward the outflow.
  for(const [cx,cy,cz,rx,rz,turn] of [
    [33.9,-4.80,-185.8,7.5,2.65,-.23],[42.7,-4.75,-188.2,4.5,2.15,-.43],
    [26.8,-4.85,-186.9,2.5,1.65,.11],[32.5,24.4,-192.0,4.6,1.6,-.20],[44.1,20.62,-193.65,2.65,.9,.23],
  ]) {
    const point=(a:number,rad:number,y:number):Point=>{
      const ripple=.95+.065*Math.cos(a*5+turn)+.034*Math.sin(a*11)
      const x=Math.cos(a)*rx*rad*ripple, z=Math.sin(a)*rz*rad*ripple
      return [cx+x*Math.cos(turn)-z*Math.sin(turn),cy+y,cz+x*Math.sin(turn)+z*Math.cos(turn)]
    }
    for(let i=0;i<25;i++) {
      const a=i*Math.PI*2/25,b=(i+1)*Math.PI*2/25,jag=.41+.14*Math.sin(i*2.6)
      foam.face([point(a,jag,.23),point(a,.87,.06),point(b,.87,.06),point(b,jag,.18)],0xc9d9d1,.94+.06*Math.cos(i*2.7))
      if(i%4!==0) foam.face([point(a,1.08,.046),point(a,1.19,.04),point(b,1.18,.04),point(b,1.07,.047)],0xaec9c2)
    }
  }
  // Crescent-shaped trails of bubbles stretch west into the moving river.
  for(let i=0;i<22;i++) {
    const x=19+(i*5.76)%24,z=-186+Math.sin(i*1.63)*2.2+(43-x)*.34
    const len=1.3+(i*1.69)%3.3,y=-4.91+i*.0009
    foam.face([[x,y,z],[x-len*.4,y,z+.39],[x-len,y,z+.39],[x-len*.51,y,z+.20]],0xabc5b7)
  }
  const mesh=new Mesh(foam.geometry(),new MeshBasicMaterial({vertexColors:true,side:DoubleSide}))
  mesh.name='WaterfallImpactFoam'
  return mesh
}

function makeSpray() {
  const positions:number[]=[],uv:number[]=[],indices:number[]=[],spray:number[]=[]
  function puff(x:number,y:number,z:number,width:number,height:number,drift:number,seed:number) {
    const n=positions.length/3
    for(const [u,v] of [[0,0],[1,0],[1,1],[0,1]]) {
      positions.push(x,y,z);uv.push(u,v);spray.push(width,height,drift,seed)
    }
    indices.push(n,n+1,n+2,n,n+2,n+3)
  }
  // Heavy rebound at the plunge, a low downwind bank, and airborne spray thrown off two lips.
  for(let i=0;i<12;i++)
    puff(26.5+i*1.55,-3.3+.8*Math.sin(i*2.15),-186+.68*Math.cos(i*1.8),5.9+(i%3)*.7,5+(i%3)*1.1,1.25,i*.618+1)
  for(let i=0;i<7;i++)
    puff(25+i*2,-3.05+(i%3)*.56,-184.7+(i%4)*.53,9.0+(i%3),3.8+(i%3)*.7,2.6,17+i*.721)
  for(let i=0;i<6;i++)
    puff(29.2+i*2.9,24.5-(i>3?3.9:0),-192.8,3.3+(i%2),2.7+(i%3)*.55,.65,43+i*.817)
  for(let i=0;i<4;i++)
    puff(32+i*3.7,49.5,-199,2.7,1.6,.39,60+i*.871)
  const geom=new BufferGeometry()
  geom.setAttribute('position',new Float32BufferAttribute(positions,3))
  geom.setAttribute('uv',new Float32BufferAttribute(uv,2))
  geom.setAttribute('spray',new Float32BufferAttribute(spray,4))
  geom.setIndex(indices);geom.computeBoundingSphere()
  if(geom.boundingSphere) geom.boundingSphere.radius+=22
  const mat=new ShaderMaterial({depthWrite:false,transparent:true,fog:true,
    uniforms:UniformsUtils.merge([UniformsLib.fog,{elapsed:{value:0}}]),
    vertexShader: /* glsl */ `
      #include <fog_pars_vertex>
      uniform float elapsed;
      attribute vec4 spray;
      varying vec2 vUv;
      varying float vAge,vSeed;
      void main() {
        vAge=fract(spray.w+elapsed*(.18+.035*fract(spray.w*2.7)));
        vSeed=spray.w;
        vUv=uv;
        vec3 p=position+vec3(-vAge*2.7*spray.z,vAge*(1.6+spray.z*.71),vAge*1.48*spray.z);
        vec4 mvPosition=modelViewMatrix*vec4(p,1.);
        mvPosition.xy+=(uv-.5)*spray.xy*(.78+vAge*.68);
        gl_Position=projectionMatrix*mvPosition;
        #include <fog_vertex>
      }`,
    fragmentShader: /* glsl */ `
      #include <fog_pars_fragment>
      varying vec2 vUv;
      varying float vAge,vSeed;
      ${noiseShader}
      void main() {
        vec2 q=(vUv-.5)*2.;
        vec2 p=q*1.5+vec2(vSeed*7.3,-vAge*.8);
        float billow=.69*valleyNoise(p*2.1)+.31*valleyNoise(p*5.1);
        float body=1.-smoothstep(.15,1.,dot(q,q)+(.48-billow)*.96);
        float alpha=body*smoothstep(0.,.19,vAge)*(1.-smoothstep(.59,1.,vAge))*.48;
        vec3 tint=mix(vec3(.48,.66,.69),vec3(1.02,1.11,1.05),smoothstep(.28,.74,billow)+q.y*.1);
        gl_FragColor=vec4(tint,alpha);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        #include <fog_fragment>
      }`})
  const mesh=new Mesh(geom,mat)
  mesh.name='WaterfallFootMist'
  return mesh
}

export function createOpeningWaterfall() {
  const root = new Group()
  root.name = 'OpeningWaterfall'
  const geometry=makeBluffGeometry()
  groundCells ??= indexGround(geometry)
  const bluff = new Mesh(geometry,makeBluffMaterial())
  bluff.name = 'WaterfallStratifiedBluff'
  const flow = makeFlow(), spray = makeSpray()
  root.add(bluff,flow,makeFoam(),spray)
  return {root, update(seconds:number,reducedMotion=false) {
    flow.material.uniforms.elapsed.value = reducedMotion ? 0 : seconds
    spray.material.uniforms.elapsed.value = reducedMotion ? 0 : seconds
  }}
}
