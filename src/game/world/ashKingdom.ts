import {
  BufferGeometry, Color, DoubleSide, Float32BufferAttribute, Group, LOD, Mesh,
  MeshBasicMaterial, MeshLambertMaterial, Points, ShaderMaterial,
} from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'
import { PaintedFacets, type Point } from './airwayStonework'

export const ashStart = 36
export const ashGates: Point[] = [
  [0, 42, -205], [-146, 81, -380], [-366, 42, -412],
  [-538, 25, -256], [-570, 57, -33], [-430, 32, 142],
]

const { sin, cos, hypot, min, max, PI } = Math
const ramp = (t: number) => min(1, max(0, t))
const summit = [141, -463, 254, 179] as const
const cones = [summit, [-146, -380, 150, 52], [-855, -100, 218, 127],
  [-510, -786, 245, 94], [-273, 431, 232, 117]] as const

// A radial rim, a sunken vent and fluted slopes share the same elevation
// function for the rendered basalt and the dragon's ground clearance.
export function ashGround(x: number, z: number): number {
  const rubble = .78*sin(x*.13+z*.081) + .63*cos(z*.225-x*.05)
  const folds = 3.8*cos(x*.033)*sin(z*.024) + 4.7*sin(x*.014+z*.023)
  let height = -10 + folds + rubble
  for (const [cx,cz,width,rise] of cones) {
    const u = (x-cx)/width, v = (z-cz)/width
    const d = hypot(u,v)
    if (d>1.25) continue
    const angle = Math.atan2(v,u)
    const rib = sin(angle*15+d*3)*.035 + cos(angle*29-d*5)*.022 + sin(angle*7)*.052
    const lip = .228 + .012*sin(angle*6) + .01*cos(angle*11)
    const flank = ramp((1.12-d)/(1.12-lip))
    const wall = ramp((d-lip+.085)/.085)
    height += rise * ((1-wall)*.55 + wall*(flank**1.65 + rib*flank))
  }
  return height
}

const strongholds: [x:number,z:number,scale:number,yaw:number][] = [
  [83,-133,.93,-.58], [-123,-157,1.18,.61], [-374,-267,.88,-1.5],
  [-422,-537,1.37,.42], [-696,-188,1.16,1.11], [-410,-50,1.23,-2.04],
  [-651,126,.96,1.8], [-284,191,1.41,-1.52],
]
const towers: [x:number,z:number,height:number,radius:number][] = [
  [0,0,72,13], [-26,7,37,8], [29,4,49,9], [9,-23,55,8],
]
export const ashObstacles: SphereObstacle[] = []
for (const [x,z,s,yaw] of strongholds) {
  for (const [tx,tz,h,r] of towers) {
    for (let y = r; y <= h; y += r*1.6) {
      ashObstacles.push({
        id:'ash-tower-'+ashObstacles.length,
        center:{x:x+s*(tx*cos(yaw)+tz*sin(yaw)),y:y*s-8,z:z+s*(tz*cos(yaw)-tx*sin(yaw))},
        radius:r*s,
      })
    }
  }
}

function caldera(root: Group, time: {value:number}) {
  const material = new MeshBasicMaterial({vertexColors:true})
  material.onBeforeCompile = shader => {
    shader.uniforms.ashTime = time
    shader.vertexShader = 'varying vec3 ashPoint;\n' + shader.vertexShader.replace(
      '#include <begin_vertex>', '#include <begin_vertex>\n ashPoint=position;',
    )
    shader.fragmentShader = `
      varying vec3 ashPoint;
      uniform float ashTime;
      float cinder(vec2 uv) {
        vec3 p=fract(vec3(uv.xyx)*.1031);
        p+=dot(p,p.yzx+33.33);
        return fract((p.x+p.y)*p.z);
      }
      float clinker(vec2 p) {
        vec2 a=floor(p),f=fract(p);
        f=f*f*(3.-2.*f);
        return mix(mix(cinder(a),cinder(a+vec2(1,0)),f.x),
                   mix(cinder(a+vec2(0,1)),cinder(a+vec2(1)),f.x),f.y);
      }
      float vent(vec2 p,float radius){
        float angle=atan(p.x,p.y);
        float r=length(p)/radius;
        float flow=abs(sin(angle*7.+.31*sin(r*12.)+.2*sin(angle*18.)));
        return min((r-.18)*radius,(flow-.129)*r*radius*.143+max(0.,r-.8)*20.);
      }
    `+shader.fragmentShader.replace('#include <color_fragment>',`
      #include <color_fragment>
      vec2 p=ashPoint.xz;
      float rough=clinker(p*.25)+.43*clinker(p*.77)+.23*clinker(p*2.1)-.82;
      float z=p.y+170.;
      float a=abs(p.x-19.-.13*z-26.*sin(z*.017)-8.*sin(z*.057)) - 10.;
      float b=abs(p.y+346.+.44*p.x-34.*sin(p.x*.025)-11.*sin(p.x*.048))-8.;
      float c=abs(p.x+522.-.42*z-23.*sin(z*.024)-6.*cos(z*.081))-6.;
      float dist=min(a,min(b,c)) + max(0.,ashPoint.y)*.74;
      dist=min(dist,vent(p-vec2(141.,-463.),254.));
      dist=min(dist,vent(p-vec2(-146.,-380.),150.));
      dist=min(dist,vent(p-vec2(-855.,-100.),218.));
      dist+=rough*1.9;
      float crust=clinker(p*.34+vec2(0.,ashTime*.15))+.48*rough;
      float molten=1.-smoothstep(-1.,1.,dist);
      vec3 heat=mix(vec3(.44,.012,.004),vec3(1.65,.13,.004),smoothstep(.14,.46,crust));
      heat=mix(heat,vec3(2.2,.83,.084),smoothstep(.69,.91,crust));
      diffuseColor.rgb*=.88+rough*.42+.26*clinker(p*.063);
      diffuseColor.rgb+=vec3(.38,.043,.003)*exp(-max(0.,dist)*.28);
      diffuseColor.rgb=mix(diffuseColor.rgb,heat,molten);
    `)
  }
  // Square patches allow normal frustum culling from either side of the loop.
  const tint = new Color()
  for (let tz=-3;tz<2;tz++) for (let tx=-4;tx<3;tx++) {
    const positions:number[]=[], colors:number[]=[], indices:number[]=[]
    const n = 56
    for (let j=0;j<=n;j++) for (let i=0;i<=n;i++) {
      const a=tx*n+i,b=tz*n+j
      const x=a*6+1.84*sin(a*43+b*37), z=b*6+1.69*cos(b*23-a*11)
      const y=ashGround(x,z)
      positions.push(x,y,z)
      const slope=ashGround(x-4,z+2)-y
      tint.setHex(0x53404c).multiplyScalar(max(.29,.83-.15*slope+.14*sin(x*.13-z*.12)))
      colors.push(tint.r,tint.g,tint.b)
      if (!i||!j) continue
      const v=j*(n+1)+i
      indices.push(v-n-2,v-1,v-n-1,v-n-1,v-1,v)
    }
    const geo=new BufferGeometry()
    geo.setAttribute('position',new Float32BufferAttribute(positions,3))
    geo.setAttribute('color',new Float32BufferAttribute(colors,3))
    geo.setIndex(indices)
    root.add(new Mesh(geo,material))
  }
}

function citadels(root: Group) {
  const rock=new PaintedFacets(), glow=new PaintedFacets(), trim=new PaintedFacets()
  const slate=0x38303c,iron=0x211e2b,copper=0xbb6433,flame=0xff9029
  for (const [x,z,h,r] of towers) {
    const at=(a:number,y:number,d:number):Point=>[x+d*cos(a),y,z+d*sin(a)]
    rock.drum(x,-21,z,r*1.46,r,h+21,10,slate)
    rock.drum(x,h-9,z,r,r*1.14,4,10,iron)
    rock.drum(x,h-5,z,r*1.14,r*1.14,1.2,10,copper)
    rock.drum(x,h-4,z,r*1.14,r*1.13,4,10,slate)
    glow.drum(x,h,z,r*.88,r*.78,.35,10,flame)
    for (let k=0;k<10;k++) {
      const a=k*PI/5, scale=.55+.37*cos(k*2+h)
      const [bx,,bz]=at(a,0,r*1.04)
      rock.beam(at(a,-9,r*1.75),at(a,h-6,r),r*.25,r*.23,iron)
      rock.drum(bx,h-2,bz,r*.24,r*.21,6+scale*8,5,slate)
      rock.drum(bx,h+4+scale*8,bz,r*.22,.06,r*scale,5,iron)
      const mid=a+PI/10
      const [wx,,wz]=at(mid,0,r*1.09)
      glow.beam([wx,h-23,wz],[wx,h-11,wz],r*.16,r*.14,flame)
      trim.beam(at(a,h-3,r*1.23),at(a,h+2,r*1.23),.7,.7,copper)
      for (let i=0;i<3;i++) {
        const y=h-31-i*4
        trim.beam(at(mid-.08,y,r*1.14),at(mid+.08,y,r*1.14),.71,.71,copper)
      }
    }
  }
  // The keep is hollow at its crown with two splintered lancets still standing.
  for (const side of [-1,1]) {
    const y=side>0?101:90
    rock.beam([side*9,70,-3],[side*7,y,-5],4,6,iron)
    rock.beam([side*7,y,-5],[side*2,y+6,-5],2,4,copper)
    glow.beam([side*7,74,-1],[side*5,y,-3],.7,.9,flame)
    rock.box(side*17,2,-2,19,25,12,slate)
    for (let k=0;k<7;k++) {
      trim.box(side*(11+k*2),26,-2,1.3,1+k%3,12,iron)
    }
  }
  const stone=new MeshLambertMaterial({vertexColors:true,side:DoubleSide})
  const windows=new MeshBasicMaterial({vertexColors:true,side:DoubleSide})
  const base=rock.geometry(), lights=glow.geometry(), relief=trim.geometry()
  for (const [x,z,s,yaw] of strongholds) {
    const district = new Group(), lod=new LOD()
    district.position.set(x,-8,z)
    district.scale.setScalar(s)
    district.rotation.y=yaw
    lod.addLevel(new Mesh(relief,stone),0)
    lod.addLevel(new Group(),280,.09)
    district.add(new Mesh(base,stone),new Mesh(lights,windows),lod)
    root.add(district)
  }
}

function plume(root: Group, time: {value:number}) {
  const seeds:number[]=[]
  for (let i=0;i<86;i++) seeds.push(i/86,sin(i*5.38),cos(i*4.58))
  const geo=new BufferGeometry()
  geo.setAttribute('position',new Float32BufferAttribute(seeds,3))
  const mat=new ShaderMaterial({
    depthWrite:false,transparent:true,uniforms:{clock:time},
    vertexShader:`
      uniform float clock;
      varying float age;
      void main(){
        age=fract(position.x+clock*.044);
        vec3 p=vec3(age*age*135.+position.y*(17.+age*26.),age*155.,position.z*29.);
        vec4 mv=modelViewMatrix*vec4(p,1.);
        gl_Position=projectionMatrix*mv;
        gl_PointSize=clamp((60.+100.*age)*630./max(1.,-mv.z),2.,256.);
      }`,
    fragmentShader:`
      varying float age;
      void main(){
        float r=length(gl_PointCoord-.5);
        vec3 color=mix(vec3(1.,.22,.045),vec3(.116,.078,.105),smoothstep(.02,.27,age));
        gl_FragColor=vec4(color,(1.-smoothstep(.17,.5,r))*.35*(1.-age));
        #include <colorspace_fragment>
      }`,
  })
  const smoke = new Points(geo,mat)
  smoke.frustumCulled=false
  smoke.position.set(summit[0],155,summit[1])
  root.add(smoke)
}

const clocks = new WeakMap<Group,{value:number}>()
export function addAshKingdom(root: Group): void {
  const time = {value:0}
  clocks.set(root,time)
  caldera(root,time)
  citadels(root)
  plume(root,time)
}

export function updateAsh(root: Group, time: number): void {
  const clock = clocks.get(root)
  if (clock) clock.value = time
}
