import { DoubleSide, Group, Mesh, MeshLambertMaterial } from 'three'
import type { SphereObstacle } from '../collision/obstacleCollision'
import { getAirwaySurfaceHeight } from './airwayLandscape'
import { PaintedFacets, type Point } from './airwayStonework'
import { REGIONAL_ACTIVITIES, type QuarterArt } from './regionalActivities'
import { placeVillageHome, villagePalette } from './villageHomes'

const lime = 0xd1cabb, pearl = 0xede0c2, shadow = 0x888e88, mortar = 0x767e7a
const slate = 0x516873, glaze = 0x779799, patina = 0x638980, copper = 0xb88259
const brass = 0xcbaa77, ink = 0x414f52, oak = 0x816956, pool = 0x659e9e, moss = 0x809072
const stoneCourse = [lime, 0xbcbcb1, 0xd8cfc1, 0xb7bbac]
const { PI, cos, sin } = Math
const surface = (x: number, z: number) => getAirwaySurfaceHeight(x,z) ?? -18
type Wing = 'west' | 'east' | 'reed' | 'meridian'
type Home = readonly [
  kind: 'cottage' | 'weaver' | 'bakery', x: number, z: number, yaw: number, scale: number
]
const homes: Record<Wing, readonly Home[]> = {
  west: [
    ['cottage',455.4,-78.8,.62,1.42], ['weaver',455.0,-89.4,1.24,1.48],
    ['weaver',428.2,-128.5,.38,1.58], ['cottage',438.2,-132.3,.55,1.48],
    ['bakery',448.8,-139.4,.70,1.54], ['cottage',476.8,-147,.15,1.38],
    ['weaver',468.8,-139.6,.32,1.38],
  ],
  east: [
    ['bakery',496.7,-79.6,-.60,1.54], ['cottage',496.9,-89.7,-1.2,1.48],
    ['weaver',505.7,-140.3,.21,1.58], ['cottage',516.4,-137.8,-.44,1.46],
    ['bakery',532.0,-115.9,-1.2,1.57], ['cottage',533.3,-105.8,-1.62,1.37],
    ['bakery',486.4,-146.6,-.51,1.52],
  ],
  reed: [
    ['weaver',222.4,86.4,.72,1.5], ['cottage',231.5,95.6,2.60,1.37],
    ['cottage',258.7,112.6,3.04,1.44],
  ],
  meridian: [
    ['bakery',521.8,182.1,-1.15,1.51], ['cottage',522.3,192.8,-1.68,1.37],
    ['weaver',496.6,198.9,1.72,1.45],
  ],
}
// On the steep southern bank the two house rows share the gallery's level.
// Residents enter from the public walks; the roadway between the sights stays open.
const bridgeStreets = {
  west:{x:455.6,z:-85,w:12.9,d:22.8,y:29.1},
  east:{x:497,z:-85,w:13.6,d:23.9,y:27.2},
}
const footbridges = [
  {a:[469.7,34,-60.2],b:[459.6,bridgeStreets.west.y,-74.15],w:2.75},
  {a:[482.2,34,-60.3],b:[492.2,bridgeStreets.east.y,-73.85],w:2.45},
] as const
const bridgeAxes=footbridges.map(({a,b,w})=>{
  const dx=b[0]-a[0], dz=b[2]-a[2], length=Math.hypot(dx,dz)
  return {a,b,w,dx:dx/length,dz:dz/length,length}
})
const galleryStairs = [
  [459.46,-91.8,459.46,-101.9,bridgeStreets.west.y,32.32],
  [492.53,-92.3,492.53,-104.5,bridgeStreets.east.y,32.32],
] as const
function approachStairs() {
  const steps:{x:number;y:number;z:number;w:number;d:number;hanging:boolean}[]=[]
  for(const [ax,az,bx,bz,from,to] of [
    [450.0,-96.2,434.8,-96.2,bridgeStreets.west.y,surface(441,-106)+3.2],
    [502.3,-96.5,517.9,-96.5,bridgeStreets.east.y,surface(508,-108)+3],
    ...galleryStairs,
  ]) {
    const dx=bx-ax, dz=bz-az, length=Math.hypot(dx,dz)
    const count=Math.max(Math.ceil(length/.77),Math.ceil(Math.abs(to-from)/.30))
    const tread=length/count+.012
    for(let i=0;i<count;i++) steps.push({x:ax+dx*(i+.5)/count,y:from+(to-from)*i/count,
      z:az+dz*(i+.5)/count,w:dx?tread:1.58,d:dz?tread:2.15,hanging:dz!==0})
  }
  return steps
}
function bridgeStreet(wing: Wing, z: number) {
  return (wing==='west' || wing==='east') && z>-99 ? bridgeStreets[wing] : undefined
}
function doorstep(wing:Wing,home:Home) {
  const [,x,z,yaw,scale]=home
  const w=(5.1*Math.abs(cos(yaw))+4.1*Math.abs(sin(yaw)))*scale+1.5
  const d=(4.1*Math.abs(cos(yaw))+5.1*Math.abs(sin(yaw)))*scale+1.5
  const bank=bridgeStreet(wing,z)
  const y=bank?.y ?? Math.max(surface(x,z),
    surface(x-w*.44,z-d*.44),surface(x+w*.44,z-d*.44),
    surface(x-w*.44,z+d*.44),surface(x+w*.44,z+d*.44))+.23
  return {x,z,w,d,y,bank}
}
type WaterGarden = readonly [x:number,z:number,w:number,d:number,lift:number,eastSample?:number]
const gardens: Record<Wing,readonly WaterGarden[]> = {
  west:[[441,-78,20,11,1.3,10]],
  east:[[512,-79,14,11,2.0]],
  reed:[[232,73,19,13,2.4],[283,65,13,9,1.7]],
  meridian:[[509,196,13.4,10,2]],
}
const domeSites = [[508,-108,9.7,3],[515,155,7.3,2.9]] as const
function gardenLevel([x,z,,,lift,east=0]:WaterGarden) {
  return Math.max(surface(x,z),surface(x+east,z))+lift
}

type Floor = readonly [west:number,east:number,north:number,south:number,y:number]
type Coast = 'quay' | 'reed' | 'meridian'
let surveyedFloors: Record<Coast,Floor[]> | undefined

function surveyFloors() {
  const floors: Record<Coast,Floor[]>={quay:[],reed:[],meridian:[]}
  function add(coast:Coast,x:number,y:number,z:number,w:number,d:number) {
    floors[coast].push([x-w/2,x+w/2,z-d/2,z+d/2,y])
  }
  for (const wing of Object.keys(homes) as Wing[]) {
    const coast=wing==='west' || wing==='east' ? 'quay' : wing
    for (const home of homes[wing]) {
      const {x,z,w,d,y,bank}=doorstep(wing,home)
      if (!bank) add(coast,x,y,z,w+.6,d+.6)
    }
    for (const plot of gardens[wing]) {
      const [x,z,w,d]=plot, y=gardenLevel(plot)
      // These four walls surround an actual pool. Leave its water surface open.
      for (const side of [-1,1]) {
        add(coast,x+side*(w/2-.65),y+.93,z,1.3,d)
        add(coast,x,y+.93,z+side*(d/2-.65),w-2,1.3)
      }
    }
  }
  for (const {x,z,w,d,y} of Object.values(bridgeStreets)) add('quay',x,y,z,w,d)
  for (const {x,z,w,d,y} of approachStairs()) add('quay',x,y,z,w,d)
  for(const [x,z,r,lift] of domeSites) add(z<0?'quay':'meridian',x,surface(x,z)+lift,z,2.6*r+.6,2.5*r+.6)
  add('quay',476,6,-55,16.4,14.1)
  add('quay',441,surface(441,-106)+3.2,-106,29.6,20.6)
  add('quay',455,surface(455,-157)+2.7,-157,13.6,12.6)
  add('quay',486.4,24.4,-110.1,17.1,10.6)
  add('quay',486.4,34.83,-109.2,16.8,8.4)
  for(const side of [-1,1]) {
    add('quay',476+side*14.1,32.32,-104,3.4,42)
    add('quay',476+side*2.08,32.69,-103,.32,79)
  }
  for(let j=0;j<10;j++) add('quay',495.1+j*.86,33.65-j*.64,-109.3,.9,3.6)
  return floors
}

function boardLevel(z:number,center:number,depth:number,height:number) {
  const pitch=depth/Math.ceil(depth/.9)
  const offset=(z-center+depth/2)%pitch
  return Math.min(offset,pitch-offset)<.0275 ? height-.17 : height
}

/** Only solid landing and walking surfaces participate; open sight lines and basin water do not. */
export function getRuinsQuarterGroundHeight(x:number,z:number):number|null {
  let coast: Coast
  if (z>=-165 && z<=-46 && x>=409 && x<=541) coast='quay'
  else if (z>=60 && z<=121 && x>=215 && x<=291) coast='reed'
  else if (z>=145 && z<=206 && x>=486 && x<=534) coast='meridian'
  else return null
  surveyedFloors ??= surveyFloors()
  let top: number | null=null
  if(coast==='quay' && Math.abs(x-476)<=6.5 && Math.abs(z+55)<=8.5) top=boardLevel(z,-55,17,34)
  if(coast==='quay' && z>=-76 && z<=-58) for(const {a,b,w,dx,dz,length} of bridgeAxes) {
    const rx=x-a[0], rz=z-a[2], along=rx*dx+rz*dz
    if(along>=0 && along<=length && Math.abs(rx*dz-rz*dx)<=w/2) {
      const y=a[1]+(b[1]-a[1])*along/length
      top=top===null?y:Math.max(top,y)
    }
  }
  if(coast==='meridian' && Math.abs(x-503)<=4.15 && Math.abs(z-174)<=14) top=boardLevel(z,174,28,2)
  for(const [west,east,north,south,y] of surveyedFloors[coast]) {
    if(x>=west && x<=east && z>=north && z<=south && (top===null || y>top)) top=y
  }
  return top
}

// Only masonry cores are solid. Both sight lines and the broken archive's reading room stay open.
function buildingCore(name:string,x:number,z:number,radius:number,height:()=>number): SphereObstacle {
  let center: {x:number;y:number;z:number} | undefined
  return {id:'ruins-quarter-'+name, radius,
    get center() { return center ??= {x,y:height(),z} },
  }
}
export const RUINS_QUARTER_OBSTACLES: readonly SphereObstacle[] = [
  buildingCore('slit-dome',508,-108,7.35,()=>surface(508,-108)+11),
  buildingCore('outer-observatory',515,155,5.7,()=>surface(515,155)+9),
  ...Object.entries(homes).flatMap(([wing,row]) => row.map((home,index)=>{
    const [,x,z,,scale]=home
    return buildingCore(wing+'-house-'+index,x,z,1.89*scale,()=>doorstep(wing as Wing,home).y+2.15*scale)
  })),
]

/** A retained terrace steps down into the hillside at each of its four corners. */
function terrace(p: PaintedFacets, x: number, y: number, z: number, w: number, d: number) {
  const corners = [[x-w/2,z-d/2],[x-w/2,z+d/2],[x+w/2,z+d/2],[x+w/2,z-d/2]]
  const top = corners.map(([px,pz]): Point => [px,y,pz])
  const foot = corners.map(([px,pz]): Point => [px,Math.min(surface(px,pz)-1,y-1),pz])
  p.shell(foot,top,mortar)
  p.box(x,y-.66,z,w+.6,.66,d+.6,lime)
  for (let i=0;i<4;i++) {
    const j=(i+1)%4, [ax,ay,az]=foot[i], [bx,by,bz]=foot[j]
    const nx=Math.sign((ax+bx)/2-x)*.035, nz=Math.sign((az+bz)/2-z)*.035
    for(const h of [y-2.3,y-5.5,y-9.1]) {
      if(Math.min(ay,by)>=h) continue
      const cut=ay===by?0:Math.max(0,Math.min(1,(h-ay)/(by-ay)))
      const a=ay<h?0:cut,b=by<h?1:cut
      const px=ax+(bx-ax)*a+nx,pz=az+(bz-az)*a+nz,qx=ax+(bx-ax)*b+nx,qz=az+(bz-az)*b+nz
      p.face([[px,h,pz],[qx,h,qz],[qx,h+.16,qz],[px,h+.16,pz]],shadow)
    }
    if (y-(ay+by)/2>6) {
      const mx=(ax+bx)/2, mz=(az+bz)/2, low=Math.min(y-1,surface(mx,mz)-.6)
      p.box(mx,low,mz,1.1,y-low-.8,1.1,shadow)
    }
  }
  for (const [px,pz] of corners) {
    const base = Math.min(y-1,surface(px,pz)-1)
    p.box(px,base,pz,1.2,y-base,1.2,shadow)
    p.box(px,y-.8,pz,1.5,.8,1.5,pearl)
  }
}

function column(p: PaintedFacets, x: number, y: number, z: number, r: number, h: number) {
  p.box(x,y,z,r*2.65,.55,r*2.65,shadow)
  p.drum(x,y+.55,z,r*1.14,r*1.14,.52,8,lime)
  p.drum(x,y+1.07,z,r,r*.86,h-2.05,10,lime,PI/10)
  p.drum(x,y+h-.98,z,r*.9,r*1.25,.55,8,pearl)
  p.box(x,y+h-.43,z,r*2.7,.43,r*2.7,lime)
}

/** Open arcade, including voussoirs and the masonry between adjacent arches. */
function arcade(p: PaintedFacets, x: number, y: number, z: number, bays: number, step: number, h: number) {
  const r = step/2-.55
  for (let i=0; i<=bays; i++) column(p,x+i*step,y,z,.84,h)
  for (let i=0; i<bays; i++) {
    const cx = x+(i+.5)*step
    p.arch(cx,y+h,z,r,.75,1.8,0,PI,9,stoneCourse,.007)
    for (const sign of [-1,1]) {
      p.face([[cx+sign*(r+.75),y+h,z+.88],[cx+sign*(r+.75),y+h+r+.68,z+.88],
        [cx,y+h+r+.68,z+.88],[cx+sign*r*.64,y+h+r*.77,z+.88]],shadow)
    }
  }
  p.box(x+step*bays/2,y+h+r+.71,z,step*bays+2,.5,2.3,pearl)
}

function desk(p: PaintedFacets, x: number, y: number, z: number) {
  for (const side of [-1,1]) p.box(x+side*1.9,y,z,.55,1.7,2,oak)
  p.box(x,y+1.7,z,5.2,.36,2.8,oak)
  p.box(x-.45,y+2.07,z,2.1,.06,1.5,pearl)
  for (const side of [-1,1]) p.beam([x-1.55,y+2.17,z+side*.75],[x+.67,y+2.17,z+side*.75],.17,.20,brass)
  p.box(x+1.4,y+2.07,z,.72,.31,.87,slate)
}

function court(p: PaintedFacets, x: number, y: number, z: number, w: number, d: number) {
  terrace(p,x,y,z,w,d)
  p.box(x,y+.16,z,w-1.2,.16,d-1.2,glaze)
  p.box(x,y+.34,z,w-2.8,.09,d-2.8,pool)
  for (const side of [-1,1]) {
    p.box(x+side*(w/2-.65),y+.18,z,1.3,.75,d,pearl)
    p.box(x,y+.18,z+side*(d/2-.65),w-2, .75,1.3,lime)
  }
  // Reeds emerge from the margins of the tide basins; leave the central reflection open.
  for (let i=0; i<13; i++) {
    const px=x-w*.32+sin(i*4.7)*w*.09, pz=z+cos(i*2.3)*d*.30
    const h=.8+1.9*(.5+.5*cos(i*2.6))
    p.beam([px,y+.38,pz],[px+.21,y+h,pz-.16],.13,.17,moss)
    if (i%3===0) p.drum(px+.21,y+h-.3,pz-.16,.15,.11,.65,5,oak)
  }
}

function street(p: PaintedFacets, route: readonly [number,number][], width: number) {
  for (let i=1;i<route.length;i++) {
    const [ax,az]=route[i-1], [bx,bz]=route[i]
    const dx=bx-ax, dz=bz-az, length=Math.hypot(dx,dz), steps=Math.ceil(length/2.3)
    const point=(t: number, side: number):Point => {
      const x=ax+t*dx-side*dz/length, z=az+t*dz+side*dx/length
      return [x,surface(x,z)+.31,z]
    }
    for (let j=0;j<steps;j++) {
      const a=j/steps,b=(j+.97)/steps
      p.face([point(a,-width/2),point(a,width/2),point(b,width/2),point(b,-width/2)],j%4===0?0xb2a58d:villagePalette.paving)
    }
  }
}

function cypress(p: PaintedFacets,x:number,z:number,h:number) {
  const y=surface(x,z)
  p.drum(x,y,z,.33,.20,h*.42,6,oak)
  p.drum(x,y+h*.23,z,.33,h*.17,h*.28,7,0x536a59,.4)
  p.drum(x,y+h*.51,z,h*.17,h*.12,h*.24,7,0x58765e,.4)
  p.drum(x,y+h*.75,z,h*.12,.07,h*.25,7,0x698168,.4)
}

function scriptorium(p: PaintedFacets, x: number, z: number) {
  const y = surface(x,z)+3.2
  terrace(p,x,y,z,29,20)
  arcade(p,x-11.4,y,z+8.4,3,7.6,4.7)
  arcade(p,x-11.4,y,z-8.2,2,7.6,6.4)
  p.box(x-12.5,y,z,2.2,6.3,16.7,lime)
  p.box(x-12.5,y+6.3,z-4,2.3,2.9,8.7,lime)
  p.box(x-12.5,y+9.2,z-6.2,2.3,2.1,4.3,lime)
  p.box(x-12.5,y+11.3,z-7.1,2.1,1.25,2.5,lime)
  p.box(x+12.1,y,z-4.6,2.3,4.9,7.5,lime)
  for (let row=0; row<3; row++) {
    const reach=6.7-row*1.35
    p.box(x+11.6,y+row*.55,z+6.4-row*.9,reach,.55,1.15,stoneCourse[row])
  }
  for (let i=0;i<3;i++) {
    desk(p,x-7.5+i*6.4,y,z-.9)
    p.box(x-7.5+i*6.4,y,z+2.2,3.3,1.02,.9,oak)
    p.box(x-8.8+i*6.4,y+.015,z+5,1.3,.10,2,glaze)
  }
  for (let i=0;i<4;i++) {
    const h=2.1+i*.8
    p.box(x-11.1,y+h,z-4.3, .69,.32,6.4,oak)
    for (let j=0;j<6;j++) p.box(x-10.95,y+h+.32,z-6.8+j*.86,.46,.5,.61,[mortar,slate,copper][(i+j)%3])
  }
}

/** A ribbed copper dome with an open shutter and the observer's projecting tube. */
function dome(p: PaintedFacets, x: number, y: number, z: number, r: number) {
  const sides=18
  const point=(longitude:number,latitude:number):Point => [
    x+r*cos(latitude)*sin(longitude), y+r*.83*sin(latitude), z+r*cos(latitude)*cos(longitude),
  ]
  for (let i=1; i<sides-1; i++) {
    const a=2*PI*i/sides, b=2*PI*(i+1)/sides
    for (let j=0;j<5;j++) {
      const low=PI*j/10, high=PI*(j+1)/10
      p.face([point(a,low),point(b,low),point(b,high),point(a,high)],
        [glaze,0x789693,patina,0x76938c][(i+Math.floor(j/2))%4])
      if (i%2 || i===sides-2) p.beam(point(a,low),point(a,high),.16,.18,copper)
    }
  }
  p.drum(x,y-.48,z,r*1.04,r*1.04,.48,18,copper)
  p.drum(x,y-1.12,z,r*.98,r*1.04,.65,18,slate)
  p.drum(x,y+.2,z,r*.16,r*.10,r*.23,8,ink)
  const tube=(t:number,radius:number):Point[] => Array.from({length:9},(_,i)=>{
    const a=i*2*PI/9
    return [x+cos(a)*radius,y+(.13+.51*t)*r+sin(a)*radius*.933,z+(-.12+1.32*t)*r-sin(a)*radius*.36]
  })
  p.shell(tube(0,r*.095),tube(.99,r*.13),brass)
  p.shell(tube(.41,r*.139),tube(.47,r*.139),patina)
  p.shell(tube(.84,r*.145),tube(1.015,r*.15),ink)
  p.face(tube(1.019,r*.107),0x6895a4)
  p.face(tube(1.022,r*.072),0x82a6a6)
}

function observatory(p: PaintedFacets, x: number, z: number, radius: number, floor: number) {
  terrace(p,x,floor,z,2.6*radius,2.5*radius)
  p.drum(x,floor,z,radius+.5,radius+.5,1.9,16,shadow)
  p.drum(x,floor+1.9,z,radius*.79,radius*.79,radius*.78,16,ink)
  for (let i=0;i<12;i++) {
    const a=i*PI/6
    column(p,x+sin(a)*radius*.91,floor+1.85,z+cos(a)*radius*.91,.7,radius*.79)
    if(i%2===0) {
      const b=a+PI/12
      const pane=(s:number,h:number):Point=>[x+sin(b)*radius*.80+cos(b)*s,floor+h,z+cos(b)*radius*.80-sin(b)*s]
      p.face([pane(-.8,3.2),pane(.8,3.2),pane(.8,6.2),pane(0,6.8),pane(-.8,6.2)],0x749299)
      p.beam(pane(0,3.2),pane(0,6.8),.12,.10,copper)
    }
  }
  dome(p,x,floor+3.2+radius*.8,z,radius)
  p.drum(x,floor+3.35+radius*1.63,z,.58,.46,1.0,7,brass)
}

function buildCourtyards(p:PaintedFacets,root:Group,wing:Wing) {
  for(const plot of gardens[wing]) {
    const [x,z,w,d]=plot
    court(p,x,gardenLevel(plot),z,w,d)
  }
  for(const home of homes[wing]) {
    const [kind,x,z,yaw,scale]=home
    const {w,d,y,bank}=doorstep(wing,home)
    if (!bank) {
      // Domestic thresholds have a single warm stone footing. The retaining
      // courses and corner buttresses belong to the old public buildings.
      const halfW=(w+.6)/2,halfD=(d+.6)/2
      const top:Point[]=[[x-halfW,y,z-halfD],[x-halfW,y,z+halfD],[x+halfW,y,z+halfD],[x+halfW,y,z-halfD]]
      const foot=top.map(([px,,pz]):Point=>[px,Math.min(y-.28,surface(px,pz)-.32),pz])
      for(let i=0;i<4;i++) {
        const j=(i+1)%4
        p.face([foot[i],foot[j],top[j],top[i]],villagePalette.stone,i%2===0?.93:1)
      }
      p.face(top,villagePalette.paving)
    }
    placeVillageHome(root,kind,x,y,z,yaw,scale)
  }
}

function buildDome(p:PaintedFacets,index:number) {
  const [x,z,r,lift]=domeSites[index]
  observatory(p,x,z,r,surface(x,z)+lift)
}

function houseBank(p:PaintedFacets, wing:'west'|'east') {
  const {x,z,w,d,y}=bridgeStreets[wing]
  // A flared rubble bank and open timber storey carry four homes on the same quay.
  const chamfer=1.8
  const outline=[[-w/2+chamfer,-d/2],[-w/2,-d/2+chamfer],[-w/2,d/2-chamfer],[-w/2+chamfer,d/2],
    [w/2-chamfer,d/2],[w/2,d/2-chamfer],[w/2,-d/2+chamfer],[w/2-chamfer,-d/2]]
  const shoulder=outline.map(([dx,dz]):Point=>[x+dx,y-5.6,z+dz])
  const foot=outline.map(([dx,dz]):Point=>{
    const px=x+dx*1.52,pz=z+dz*1.19
    return [px,Math.min(surface(px,pz)-.5,y-6.3),pz]
  })
  const bank=foot.map(([px,py,pz],i):Point=>[
    (px+shoulder[i][0])*.5,py+(shoulder[i][1]-py)*(.45+.085*sin(i*1.54)),(pz+shoulder[i][2])*.5,
  ])
  p.shell(foot,bank,0x788270)
  p.shell(bank,shoulder,villagePalette.stone)
  p.box(x,y-5.72,z,w+.35,.43,d+.35,shadow)
  for(const side of [-1,1]) {
    const px=x+side*(w/2-.7)
    for(let i=0;i<4;i++) {
      const zz=z-d/2+1.2+i*(d-2.4)/3
      p.box(px,y-5.30,zz,.78,4.78,.78,villagePalette.timber)
      p.beam([px,y-2.8,zz],[px,y-.58,zz+(i===3?-1:1)*2.1],.36,.46,villagePalette.timber)
    }
    p.beam([px,y-.52,z-d/2],[px,y-.52,z+d/2],.85,.65,oak)
  }
  p.box(x,y-.34,z,w,.34,d,villagePalette.paving)
  // The public edge is differentiated from the doorsteps by a narrow band of paving.
  const walkX=x+(wing==='west'?1:-1)*(w/2-1.0)
  for(let i=0;i<9;i++) p.box(walkX,y+.003,z-d/2+(i+.5)*d/9,1.6,.015,d/9-.13,i%3===0?0xaf9b7e:0xc7ae91)
}

function footbridge(p:PaintedFacets, bridge:(typeof bridgeAxes)[number]) {
  const {a,b,dx,dz,w,length}=bridge
  const point=(t:number,side:number,height:number):Point=>[
    a[0]+(b[0]-a[0])*t+dz*side,a[1]+(b[1]-a[1])*t+height,a[2]+(b[2]-a[2])*t-dx*side,
  ]
  const planks=Math.ceil(length/.82)
  p.face([point(0,-w/2,-.05),point(0,w/2,-.05),point(1,w/2,-.05),point(1,-w/2,-.05)],oak)
  for(let j=0;j<planks;j++) {
    const s=j/planks,e=(j+.965)/planks
    p.face([point(s,-w/2,0),point(s,w/2,0),point(e,w/2,0),point(e,-w/2,0)],
      j%3===0?villagePalette.timber:0xa18361)
  }
  for(const side of [-1,1]) {
    p.beam(point(0,side*w*.46,-.25),point(1,side*w*.46,-.25),.36,.50,oak)
    p.beam(point(0,side*w*.46,1.24),point(1,side*w*.46,1.24),.12,.13,villagePalette.timber)
    for(let j=0;j<=4;j++) p.beam(point(j/4,side*w*.46,-.35),point(j/4,side*w*.46,1.4),.20,.22,oak)
    const [px,py,pz]=point(.58,side*w*.41,-.36)
    const g=surface(px,pz)-.5
    p.drum(px,g,pz,.63,.41,py-g,7,villagePalette.stone)
  }
}

function quay(p: PaintedFacets, x: number, y: number, z: number, w: number, d: number) {
  p.box(x,y-.72,z,w,.55,d,oak)
  const planks=Math.ceil(d/.9)
  for (let i=0;i<planks;i++) p.box(x,y-.18,z-d/2+(i+.5)*d/planks,w,.18,d/planks-.055,i%4===0?0xa48b72:0x93806c)
  for (const side of [-1,1]) {
    const xx=x+side*(w/2-.65)
    for (let i=0;i<3;i++) {
      const zz=z+(i-1)*(d/2-.8), base=surface(xx,zz)-2
      p.drum(xx,base,zz,1.15,.75,Math.max(.5,y-base-.7),8,shadow)
      if (i%2===0) p.box(xx,y+.01,zz,.48,.87,.48,oak)
    }
    p.beam([xx,y-3.2,z-d*.47],[xx,y-3.2,z+d*.47],.65,.7,oak)
  }
}

function sightingFrame(p: PaintedFacets, center: {x:number; y:number; z:number}, index: number) {
  const {x,y,z}=center
  for (const side of [-1,1]) {
    const px=x+side*13.2
    const foot=surface(px,z)-1
    p.drum(px,foot,z,2.95,2.35,y-7-foot,8,shadow,PI/8)
    if(y-foot>16) {
      p.drum(px,y-12.7,z,2.74,2.74,.45,8,slate,PI/8)
      p.drum(px,y-13.2,z,2.74,2.74,.28,8,lime,PI/8)
    }
    p.box(px,y-7,z,4.65,.8,4.65,lime)
    p.drum(px,y-6.2,z,1.94,1.40,13.3,8,lime,PI/8)
    p.box(px,y+7.1,z,3.65,.65,3.85,pearl)
    p.drum(px,y+7.75,z,1.32,.82,2.62,8,glaze)
    p.drum(px,y+10.37,z,.85,.1,1.4,8,copper)
    p.beam([px,y-5,z+1.3],[px,y+5,z+1.3],.26,.26,copper)
    for (let j=-3;j<=3;j++) p.box(px-side*.5,y+j*1.05,z+1.78,j===0?1.7:.78,.18,.16,glaze)
    const ax=x+side*10.25
    p.beam([px,y-3.7,z],[ax,y-2.2,z],.42,.5,brass)
    p.beam([px,y+3.7,z],[ax,y+2.2,z],.42,.5,brass)
    p.beam([ax,y-2.3,z],[ax,y+2.3,z],.32,.46,copper)
  }
  if (index===0) {
    // A hanging plumb bob under the transit bridge identifies the vertical axis.
    for (const side of [-1,1]) {
      p.beam([x+side*13.2,y+7.7,z],[x+side*7,y+10.7,z],.70,1.18,patina)
      p.beam([x+side*7,y+10.7,z],[x,y+11.6,z],.65,.95,copper)
    }
    p.beam([x,y+11.5,z],[x,y+9.3,z],.12,.13,brass)
    p.drum(x,y+8.95,z,.05,.42,.58,6,pearl)
  } else {
    // The far sight is an upright mural quadrant with vernier divisions along its lower arc.
    p.arch(x,y+.1,z,10.25,.66,.73,PI,2*PI,24,[patina,glaze])
    for (let j=0;j<=16;j++) {
      const a=PI+j*PI/16
      p.beam([x+cos(a)*10.3,y+sin(a)*10.3,z+.42],[x+cos(a)*11.25,y+sin(a)*11.25,z+.42],.18,.19,brass)
    }
  }
}

function sightMirror(index:number) {
  const p=new PaintedFacets()
  const h=index===0?12.65:-11.3
  p.face([[-1.0,h,.12],[0,h+1.32,.28],[1,h,.12],[0,h-1.32,.28]],0xf4d48f)
  for (const side of [-1,1]) {
    const x=side*10.60
    p.face([[x+side*.8,2.32,.37],[x-side*1.03,0,.58],[x+side*.8,-2.32,.37]],0xffdaa1)
    p.face([[x+side*.8,2.32,.37],[x+side*.8,-2.32,.37],[x+side*1.24,0,.21]],0x8cb7a7)
  }
  return p
}

function calendarTower(p:PaintedFacets,x:number,z:number) {
  const y=surface(x,z)+2.7
  terrace(p,x,y,z,13,12)
  p.box(x,y,z,9,3.1,8.4,shadow)
  p.box(x,y+3.1,z,8.0,13.4,7.6,lime)
  p.box(x,y+16.5,z,8.9,.65,8.5,pearl)
  p.box(x,y+17.15,z,7.55,5.3,7.15,lime)
  p.arch(x,y+12,z+3.85,2.23,.36,.42,0,2*PI,16,[glaze,copper])
  for(let j=0;j<12;j++) {
    const a=j*PI/6
    p.beam([x+2.24*cos(a),y+12+2.24*sin(a),z+4.1],[x+1.86*cos(a),y+12+1.86*sin(a),z+4.1],.1,.13,slate)
  }
  p.beam([x-.62,y+10.5,z+4.13],[x+.97,y+13.9,z+4.13],.15,.20,copper)
  for(const side of [-1,1]) {
    column(p,x+side*2.8,y+22.45,z+2.4,.52,4.1)
    column(p,x+side*2.8,y+22.45,z-2.4,.52,4.1)
  }
  p.drum(x,y+26.55,z,5.6,2.9,2.25,4,slate,PI/4)
  p.drum(x,y+28.8,z,2.9,.2,1.6,4,patina,PI/4)
  p.drum(x,y+30.4,z,.37,.08,1.7,7,brass)
}

export function createRuinsQuarter(): QuarterArt {
  const root=new Group()
  root.name='Tidal astronomers quarter'
  const stone=new MeshLambertMaterial({vertexColors:true,side:DoubleSide,flatShading:true})
  function section(name: string, facets: PaintedFacets, material=stone) {
    const mesh=new Mesh(facets.geometry(),material)
    mesh.name=name
    root.add(mesh)
    return mesh
  }

  const pier=new PaintedFacets()
  quay(pier,476,34,-55,13,17)
  for (const bridge of bridgeAxes) footbridge(pier,bridge)
  const chartX=470.75,chartZ=-59.2
  pier.drum(chartX,34,chartZ,.33,.17,1.06,8,villagePalette.timber)
  pier.drum(chartX,35.06,chartZ,.58,.85,.19,12,brass)
  for(let j=0;j<8;j++) {
    const angle=PI*j/8
    pier.beam([chartX+.59*cos(angle),35.26,chartZ+.59*sin(angle)],
      [chartX+.77*cos(angle),35.26,chartZ+.77*sin(angle)],.048,.036,slate)
  }
  pier.face([[chartX,35.25,chartZ-.53],[chartX,35.25,chartZ+.25],[chartX,35.93,chartZ+.25]],patina)
  // The trestle rests on a two-tier harbour arcade facing the estuary.
  terrace(pier,476,6,-55,15.8,13.5)
  arcade(pier,470.8,6,-49.5,2,5.2,12.4)
  arcade(pier,470.8,6,-60.5,2,5.2,12.4)
  for (const px of [470.8,476,481.2]) for (const zz of [-60.5,-49.5]) {
    column(pier,px,21.8,zz,1.20,10.7)
  }
  pier.box(476,32.53,-55,13.4,.71,16.2,lime)
  for (const side of [-1,1]) {
    const xx=476+side*6.05
    pier.box(xx,34,-53, .65,.6,11.3,pearl)
    for (const zz of [-48.7,-57.2]) {
      pier.drum(xx,34.6,zz,.52,.37,1.2,7,copper)
      pier.drum(xx,35.8,zz,.51,.15,.48,7,patina)
    }
  }
  section('Open observation pier',pier)

  const gallery=new PaintedFacets()
  for(const {x,z,y,w,d,hanging} of approachStairs()) {
    const ground=hanging ? y-.42 : Math.min(y-.35,surface(x,z)-.2)
    const halfW=w/2,halfD=(d+.09)/2
    const top:Point[]=[[x-halfW,y,z-halfD],[x-halfW,y,z+halfD],[x+halfW,y,z+halfD],[x+halfW,y,z-halfD]]
    gallery.face(top,villagePalette.paving)
    for(let i=0;i<4;i++) {
      const j=(i+1)%4,a=top[i],b=top[j]
      const low=(i%2===0)===hanging ? ground : Math.max(ground,y-.33)
      gallery.face([[a[0],low,a[2]],[b[0],low,b[2]],b,a],villagePalette.stone)
    }
  }
  for (const [x,fromZ,,toZ,from,to] of galleryStairs) {
    for(const side of [-.56,.56]) gallery.beam([x+side,from-.52,fromZ],[x+side,to-.52,toZ],.37,.42,villagePalette.timber)
  }
  const frames=REGIONAL_ACTIVITIES.ruins.points
  const mirrors: Mesh[]=[]
  for (const [index,frame] of frames.entries()) {
    sightingFrame(gallery,frame,index)
    const mirror=section('Transit sight '+(index+1),sightMirror(index),stone.clone())
    mirror.position.set(frame.x,frame.y,frame.z+.2)
    mirrors.push(mirror)
  }
  // A brass measuring channel links both sights below the air passage. Its
  // northing divisions are visible even in a narrow portrait field of view.
  gallery.box(476,31.15,-103,4.9,.95,79,shadow)
  gallery.box(476,32.10,-103,4.9,.25,79,lime)
  gallery.box(476,32.35,-103,3.76,.08,79,0x629696)
  for (const side of [-1,1]) gallery.box(476+side*2.08,32.36,-103,.32,.33,79,brass)
  for(let j=0;j<17;j++) {
    const zz=-65-j*4.6
    gallery.box(474.6,32.45,zz,j%4===0?1.25:.70,.05,.18,pearl)
    if(j%3!==0) {
      const xx=476+cos(j*2.6)*.7
      gallery.face([[xx-.5,32.445,zz+.67],[xx+.71,32.445,zz+.58],[xx+.32,32.445,zz+.75]],0x8ab0aa)
    }
    if(j%3===0) {
      const g=surface(476,zz)-1
      gallery.drum(476,g,zz,1.9,1.45,31.15-g,7,mortar)
    }
  }
  // The old survey instrument occupies a natural shelf on the east bank.
  // A retaining arcade carries its projecting southern lip down to bedrock.
  terrace(gallery,486.4,24.4,-110.1,16.5,10)
  arcade(gallery,479.9,24.4,-105.6,2,6.45,5.95)
  gallery.box(486.4,33.75,-109.2,16.3,.63,8.0,shadow)
  gallery.box(486.4,34.38,-109.2,16.8,.45,8.4,lime)
  for(let j=0;j<10;j++) {
    const x=495.1+j*.86, y=33.65-j*.64
    const g=Math.min(y-.6,surface(x,-109.3)-.4)
    gallery.box(x,g,-109.3,.9,y-g,3.6,j%3===0?stoneCourse[1]:lime)
  }
  for (const side of [-1,1]) {
    const xx=476+side*14.1
    gallery.box(xx,31,-104,3.1,.85,42,shadow)
    gallery.box(xx,31.85,-104,3.4,.47,42,pearl)
    for (let k=0;k<5;k++) {
      const zz=-86-9*k, g=surface(xx,zz)-1
      gallery.drum(xx,g,zz,1.8,1.15,Math.max(.1,31-g),7,mortar)
      gallery.box(xx+side*1.20,32.32,zz,.6,1.6,.7,lime)
      if (k<4) gallery.beam([xx+side*1.20,33.7,zz],[xx+side*1.20,33.7,zz-9],.16,.2,copper)
    }
  }
  section('Meridian observation gallery',gallery)

  const west=new PaintedFacets()
  scriptorium(west,441,-106)
  houseBank(west,'west')
  buildCourtyards(west,root,'west')
  desk(west,457.4,bridgeStreets.west.y,-74.8)
  calendarTower(west,455,-157)
  street(west,[[427,-87],[446,-90],[457,-104],[451,-122],[455,-134],[464,-141],[474,-142]],3.9)
  street(west,[[419,-112],[427,-122],[439,-126],[451,-134]],3.2)
  for (const [x,z,h] of [[429,-76,8],[427,-82,10],[425,-108,7],[446,-127,6.4],[452,-149,7.4]]) cypress(west,x,z,h)
  section('Roofless scriptorium and water court',west)

  const east=new PaintedFacets()
  buildDome(east,0)
  houseBank(east,'east')
  buildCourtyards(east,root,'east')
  const shopFloor=bridgeStreets.east.y
  for (const [x,z] of [[494.1,-74.8],[495.6,-74.5],[494.8,-75.9]]) {
    east.drum(x,shopFloor,z,.47,.62,.86,8,villagePalette.timber)
    east.drum(x,shopFloor+.86,z,.62,.51,.43,8,villagePalette.timber)
    east.drum(x,shopFloor+.78,z,.64,.64,.12,8,ink)
  }
  arcade(east,505,gardenLevel(gardens.east[0]),-72.0,2,7,3.1)
  street(east,[[502,-67],[518,-71],[522,-88],[522,-111],[524,-126],[516,-131],[504,-132],[490,-138],[474,-142]],3.7)
  street(east,[[523,-112],[526,-108],[528,-100]],2.75)
  for (const [x,z,h] of [[506,-71,6],[519,-89,6],[522,-99,7],[526,-125,6.2]]) cypress(east,x,z,h)
  section('Copper observatory and chartmakers houses',east)

  const reed=new PaintedFacets()
  buildCourtyards(reed,root,'reed')
  arcade(reed,223,gardenLevel(gardens.reed[0]),65,2,8.6,3.25)
  street(reed,[[222,94],[236,92],[242,88],[249,101],[257,106]],3.5)
  for (const [x,z,h] of [[218,77,7],[220,74,9],[240,63,6],[245,104,7.5]]) cypress(reed,x,z,h)
  section('Reed belfry tidal cloister',reed)

  const meridian=new PaintedFacets()
  const jettyY=2
  quay(meridian,503,jettyY,174,8.3,28)
  buildDome(meridian,1)
  buildCourtyards(meridian,root,'meridian')
  street(meridian,[[508,165],[515,170],[520,178],[517,190],[496,192]],3.3)
  for (const [x,z,h] of [[523,166,7.2],[525,171,5.3],[519,198,8.4]]) cypress(meridian,x,z,h)
  section('Meridian island chart workshop and tidal landing',meridian)

  return {root,update(seconds,stage,celebrating) {
    for (const [i,mirror] of mirrors.entries()) {
      const active=stage===i, completed=stage>i || celebrating
      const material=mirror.material as MeshLambertMaterial
      material.color.setHex(completed?0xe7c394:active?0xffe9ac:0x5f7779)
      material.emissive.setHex(active?0x695425:completed?0x493514:0x172126)
      mirror.rotation.z=active?.023*sin(seconds*1.6):0
    }
  }}
}
