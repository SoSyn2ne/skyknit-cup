import * as THREE from 'three'
import { Reflector } from 'three/addons/objects/Reflector.js'
import { PaintedFacets, type Point } from './airwayStonework'
import { addGoldTemples } from './goldTemples'
import { addNorthHarbor } from './northHarbor'
import { addSnowfield } from './snowfield'
import { addElfForest } from './elfForest'
import { addAshKingdom, updateAsh } from './ashKingdom'
import { jungleHeight, islandHeight, type FantasyRegion } from './raceRegion'
import { OPENING_WATER_Y } from './openingValleyTerrain'

export const atmosphere = {
  eldorado: { sky:0x0c839c, horizon:0xffde92, mist:0xc5dba5, light:0xffdf97, fill:0xffefc4, sun:3.4, density:.00195, build:addGoldTemples },
  fjord: { sky:0x192348, horizon:0xfd9771, mist:0x9d8399, light:0xffbc7a, fill:0xb4c9fd, sun:3.3, density:.00162, build:addNorthHarbor },
  frost: { sky:0x3963a4, horizon:0xffdcdf, mist:0xadc5e1, light:0xffeadc, fill:0xc7ddff, sun:2.7, density:.0016, build:addSnowfield },
  forest: { sky:0x21476a, horizon:0xffd991, mist:0x87b6ac, light:0xffdc95, fill:0xbaf8ee, sun:3.1, density:.0035, build:addElfForest },
  ash: { sky:0x332440, horizon:0xff9252, mist:0x92565c, light:0xffbf86, fill:0xcab3d8, sun:2.7, density:.0015, build:addAshKingdom },
}

type Biome = 'eldorado' | 'fjord'

function terrain(region: Biome) {
  const tropical = region==='eldorado'
  const height = tropical ? jungleHeight : islandHeight
  const grass = new THREE.Color(tropical?0x346742:0x768157)
  const cliff = new THREE.Color(tropical?0x6b663f:0x414251)
  const tint = new THREE.Color()
  const positions = [], colors = [], indices = []
  const step = tropical?9:5, columns = tropical?212:342, rows = tropical?158:304
  for (let j = 0; j <= rows; j++) {
    for (let i = 0; i <= columns; i++) {
      const x = i*step - (tropical?450:1110) + 1.6*Math.sin(i*38+j*21)
      const z = j*step - 920 + 1.6*Math.sin(i*7+j*73)
      const y = height(x,z)
      positions.push(x,y,z)
      const gradient = Math.hypot(y-height(x+2,z),y-height(x,z+2))
      tint.copy(grass).lerp(cliff,THREE.MathUtils.smoothstep(gradient,.55,2.5))
      if (!tropical && y<0) tint.lerp(cliff,.81)
      tint.multiplyScalar((.8+.12*Math.sin(z*.244+x*.09)+.1*Math.sin(x*.42))*(tropical?1:.55+.45*THREE.MathUtils.smoothstep(y,-6,17)))
      colors.push(tint.r,tint.g,tint.b)
      if (!i || !j) continue
      const a = j*(columns+1)+i, b = a-columns-1
      if (tropical || Math.max(y,positions[3*(a-1)+1],positions[3*b+1],positions[3*(b-1)+1])>-5)
        indices.push(b-1,a-1,b,b,a-1,a)
    }
  }
  const geo = new THREE.BufferGeometry()
  geo.setAttribute('position',new THREE.Float32BufferAttribute(positions,3))
  geo.setAttribute('color',new THREE.Float32BufferAttribute(colors,3))
  geo.setIndex(indices)
  geo.computeVertexNormals()
  const mesh = new THREE.Mesh(geo,new THREE.MeshLambertMaterial({vertexColors:true,flatShading:!tropical}))
  mesh.receiveShadow = true
  return mesh
}

function tree(region: Biome, far: boolean) {
  const trunk = new PaintedFacets()
  if (region === 'eldorado') {
    trunk.beam([0,-2,0],[1,10,0],.61,.6,0x715430)
    for (let i=0; i<(far?6:13); i++) {
      const a = i*2.4, length = 4.7 + 1.25*Math.cos(i*3.17)
      const leaf = (r:number,h:number,w=0): Point => [
        1 + length*r*Math.cos(a)-w*Math.sin(a), 10+h, length*r*Math.sin(a)+w*Math.cos(a),
      ]
      const h = i%3, green = [0x458329,0x75a638,0x226239][h]
      const base = leaf(0,0), tip = leaf(1,h*1.4-2.6), spine = leaf(.43,1.1+h*.62)
      for (const side of [-1,1]) {
        const edge = leaf(.51,.45+h*.56,side*1.04)
        trunk.face([base,spine,edge],green,.88+side*.12)
        trunk.face([edge,spine,tip],green)
      }
    }
  } else {
    if (!far) trunk.drum(0,-2,0,.43,.19,7,5,0x46362b)

    if (far) {
      trunk.drum(0,-1,0,2.4,.1,8,5,0x204235)
      trunk.drum(0,3.5,0,1.85,.04,8.5,5,0x295243,.5)
    }
    else for (let i=0; i<6; i++) {
      const r = 2.5-i*.32, y = .55+i*1.51
      const rim: Point[] = []
      for (let j=0; j<14; j++) {
        const angle = -j*Math.PI/7+i
        const reach = r * (j%2 ? .67 : 1+.15*Math.sin(j*2+i))
        rim.push([reach*Math.cos(angle),y+(j%2?.58:0)+.4*Math.sin(j*8+i),reach*Math.sin(angle)])
      }
      for (let j=0; j<14; j++) {
        const shade = (j%2 ? 0x255148 : 0x1d4135)
        trunk.face([rim[j],rim[(j+1)%14],[0,y+3.9,0]],shade,.69+i*.074)
      }
    }
  }
  return trunk.geometry()
}



function plant(root:THREE.Group, region:Biome) {
  const tropical = region==='eldorado'
  const material = new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.DoubleSide})
  const near = tree(region,false), far = tree(region,true)
  const canopy = new THREE.DodecahedronGeometry(1)
  const leaves = new THREE.MeshLambertMaterial({flatShading:true})
  const pose = new THREE.Object3D()
  let seed = 984
  const random = () => ((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296)
  const patches: THREE.LOD[] = []
  const clearings = root.children.filter(o=>o.position.x && !o.name.includes('Longship'))
  for (let x0=tropical?-280:-980; x0<=(tropical?1260:420); x0+=175) {
    for (let z0=-710; z0<=(tropical?180:440); z0+=175) {
      const transforms: THREE.Matrix4[] = []
      const crowns: THREE.Matrix4[] = []
      for (let i=0; i<(tropical?460:700); i++) {
        const x = x0+175*(random()-.5), z = z0+175*(random()-.5)
        const y = tropical?jungleHeight(x,z):islandHeight(x,z)
        if (!tropical && (y<0 || Math.abs(islandHeight(x+2,z)-y)>2)) continue
        if (clearings.some(b=>Math.hypot(x-b.position.x,z-b.position.z)<(b.name==='SolarTemple'?44:23)*b.scale.x)) continue
        const height = tropical ? 8+9*random()+3*Math.sin(x*.042+z*.085) : 8+random()*9
        pose.position.set(x-x0,y-.6,z-z0)
        pose.rotation.set(0,random()*6.28,(random()-.5)*(tropical?.43:.12))
        pose.scale.setScalar(height/11)
        if (!tropical || i%4===0) {
          pose.updateMatrix()
          transforms.push(pose.matrix.clone())
        } else {
          pose.position.y += height*.46
          pose.scale.set(height*.56,height*.7,height*.51)
          pose.updateMatrix()
          crowns.push(pose.matrix.clone())
        }
      }
      if (!transforms.length) continue
      const lod = new THREE.LOD()
      lod.position.set(x0,0,z0)
      function batch(geometry:THREE.BufferGeometry, matrices:THREE.Matrix4[], n:number) {
        const treetops = geometry === canopy
        const trees = new THREE.InstancedMesh(geometry,treetops?leaves:material,n)
        for (let i=0;i<n;i++) {
          trees.setMatrixAt(i,matrices[i])
          trees.setColorAt(i,treetops ? new THREE.Color().setHSL(.26+random()*.12,.39+random()*.25,.17+random()*.17) : new THREE.Color().setScalar(.58+random()*.63))
        }
        geometry.addEventListener('dispose',()=>trees.dispose())
        return trees
      }
      for (const distant of [false,true]) {
        const grove = batch(distant?far:near,transforms,Math.ceil(transforms.length*(distant?.56:1)))
        if (crowns.length) grove.add(batch(canopy,crowns,Math.ceil(crowns.length*(distant?.74:1))))
        lod.addLevel(grove,distant?240:0,.1)
      }
      lod.addLevel(new THREE.Group(),790,.1)
      patches.push(lod)
    }
  }
  root.add(...patches)
  return patches
}

function tide() {
  const surface = new Reflector(new THREE.PlaneGeometry(3400,3400),{
    color:0x15384e, textureWidth:512,textureHeight:320,multisample:0,clipBias:.001,
  })
  surface.position.set(-280,OPENING_WATER_Y,-210)
  surface.rotation.x = -Math.PI/2
  const mat = surface.material as THREE.ShaderMaterial
  const clock = {value:0}
  mat.uniforms.clock = clock
  mat.vertexShader = mat.vertexShader.replace('void main()', 'varying vec3 world; void main()')
    .replace('vUv =','world = (modelMatrix * vec4(position,1.)).xyz; vUv =')
  mat.fragmentShader = `
    uniform sampler2D tDiffuse;
    uniform float clock;
    uniform vec3 color;
    varying vec4 vUv;
    varying vec3 world;
    void main(){
      vec2 p=world.xz;
      float wave=sin(p.y*3.+clock+sin(p.x*1.2))+.4*sin(p.y*7.+p.x*2.-clock*1.4);
      vec2 uv=vUv.xy/vUv.w;
      vec3 mirrored=texture2D(tDiffuse,uv+vec2(.0015,.004)*wave).rgb;
      float angle=abs(normalize(cameraPosition-world).y);
      float light=smoothstep(1.18,1.42,wave)*(.33+.25*sin(p.x*.54+p.y*.25));
      vec3 water=color*(.92+.08*sin(p.x*.3+p.y*.09));
      vec3 waves = mix(water,mirrored,.25+.39*exp(-angle*6.))+light*.16;
      gl_FragColor=vec4(mix(waves,vec3(.60,.34,.32),smoothstep(280.,850.,distance(cameraPosition,world))),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`
  mat.addEventListener('dispose',()=>surface.getRenderTarget().dispose())
  return {surface,clock}
}



export function fantasyLandscape(region: FantasyRegion) {
  const root = new THREE.Group()
  root.name = region
  atmosphere[region].build(root)
  const sea = region==='fjord'?tide():null
  const patches = region==='eldorado'||region==='fjord'?plant(root,region):[]
  if (sea) root.add(sea.surface)
  if (region==='eldorado'||region==='fjord') root.add(terrain(region))
  let lastTier = ''
  return {
    root,
    update(time:number,tier:string) {
      if (region==='ash') updateAsh(root,time)
      if (sea) sea.clock.value = time
      if (tier === lastTier) return
      lastTier = tier
      for (const patch of patches) patch.levels[1].distance = tier==='high'?265:tier==='low'?185:210
      sea?.surface.getRenderTarget().setSize(tier==='high'?512:320,tier==='high'?320:192)
    },
  }
}
