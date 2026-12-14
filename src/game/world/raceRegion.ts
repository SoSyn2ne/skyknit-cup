import { buildGates, SKYKNOT_COURSE_DEFINITION, type CourseDefinition } from './course'
import { ashGates, ashStart, ashGround } from './ashKingdom'
import { forestGates, forestStart, forestGround } from './elfForest'
import { frostGates, frostStart, frostGround } from './snowfield'

export const regions = {
  valley: '폭포 협곡',
  eldorado: '엘도라도',
  fjord: '바이킹 군도',
  frost: '서리 성채',
  forest: '엘프 숲',
  ash: '용암 왕국',
} as const
export type RaceRegion = keyof typeof regions
export type FantasyRegion = Exclude<RaceRegion, 'valley'>

export const courseHints: Record<FantasyRegion,string> = {
  eldorado:'정글 위에서 황금 도시로 내려가세요.',
  fjord:'돛을 지나 왼쪽 섬을 크게 돌아오세요.',
  frost:'아치 아래를 지난 뒤 성벽 위로 올라가세요.',
  forest:'거목을 오른쪽에 두고 나선형으로 비행하세요.',
  ash:'분화구 위로 올라가 폐허를 향해 하강하세요.',
}

export function raceRegion(value: string | null): RaceRegion {
  return value && Object.hasOwn(regions, value) ? value as RaceRegion : 'valley'
}

function route(id: FantasyRegion, y: number, gates: [number,number,number][]): CourseDefinition {
  const startAnchor = {position:{x:0,y,z:0},headingRadians:0}
  return {id:'skyknot',startAnchor,checkpoints:buildGates(
    gates.map(([x,y,z])=>({x,y,z})),startAnchor,id,
  )}
}

const courses: Record<RaceRegion,CourseDefinition> = {
  valley: SKYKNOT_COURSE_DEFINITION,
  eldorado:route('eldorado',69,[
    [0,58,-195],[126,36,-345],[326,32,-380],[510,45,-268],[710,72,-276],[892,40,-410],
  ]),
  fjord:route('fjord',10,[
    [0,12,-225],[-160,24,-407],[-410,53,-418],[-580,27,-275],[-621,11,-44],[-492,37,156],
  ]),
  frost:route('frost',frostStart,frostGates),
  forest:route('forest',forestStart,forestGates),
  ash:route('ash',ashStart,ashGates),
}

export function regionalCourse(region: RaceRegion): CourseDefinition {
  return courses[region]
}

// Coastlines are independent of the route. Each island has its own asymmetric
// headland and cliff face, with sheltered water between neighboring islands.
export const islands = [
  // center X/Z, two radii, height above sea
  [112,-191,73,68,69],[-144,-143,64,46,41],[-311,-184,142,133,118],
  [192,-485,85,115,117],[-72,-665,104,68,54],[-482,-683,131,143,130],
  [-746,-457,76,97,71],[-906,-114,165,102,131],[-360,81,68,92,78],
  [-225,365,134,126,90],[-726,310,91,115,70],[401,48,87,133,85],
  [282,-244,32,30,99],[-181,-185,22,19,60],[-741,-364,23,16,70],
]

function smooth(x: number) {
  const v = Math.min(1,Math.max(0,x))
  return v*v*(3-2*v)
}
export function islandHeight(x:number,z:number) {
  let y = -14
  for (const [cx,cz,w,d,h] of islands) {
    if (Math.abs(x-cx)>w*1.4 || Math.abs(z-cz)>d*1.4) continue
    const u = (x-cx)/w, v=(z-cz)/d
    const r = Math.hypot(u,v)+.06*Math.sin(13*u+4*v)+.07*Math.cos(8*v-3*u)+.025*Math.sin(x*.32+z*.16)
    const cliff = smooth((1.09-r)/.43)
    y = Math.max(y,-14+cliff*(9+h*(1-.53*r+.08*Math.sin(12*u)*Math.sin(v*11))))
  }
  return y
}

export function jungleHeight(x:number,z:number) {
  const hill = Math.sin(x*.016+z*.007)*Math.cos(z*.022)+.26*Math.cos(x*.056-z*.032)
  const plateau = smooth((Math.abs(z+245)-315)/175)
  return -5 + 4*hill + plateau*(46+39*hill)
}

export function fantasyGround(region: FantasyRegion,x:number,z:number): number {
  switch(region) {
    case 'forest': return forestGround(x,z)
    case 'ash': return ashGround(x,z)
    case 'frost': return frostGround(x,z)
    case 'fjord': return Math.max(-5,islandHeight(x,z))
    case 'eldorado': return jungleHeight(x,z)
  }
}
