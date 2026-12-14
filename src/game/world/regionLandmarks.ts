import type { SphereObstacle } from '../collision/obstacleCollision'
import type { FantasyRegion } from './raceRegion'
import { forestObstacles } from './elfForest'
import { ashObstacles } from './ashKingdom'
import { frostObstacles } from './snowfield'

type Site = [x: number, z: number, yaw: number, scale: number]
export const shrines: Site[] = [
  [105,-217,-.48,1.64],[-97,-331,.8,1.27],[162,-495,0,1.74],[310,-277,-2.55,1.16],
  [492,-403,-1.15,1.4],[680,-147,-2.24,2.02],[970,-528,-.79,2.2],
]
export const harbors: Site[] = [
  [-82,-126,.74,1.22],[182,-145,-.6,.82],[21,-392,.22,1.08],
  [97,-459,.41,.83],[221,-302,-1.97,.95],[303,-483,.3,1.2],
  [421,-228,-2.2,.96],[546,-350,-1.15,.85],[601,-207,-2.5,.82],
  [790,-440,-.65,1.3],[920,-300,-2.21,1.05],[1081,-415,-1.32,1.24],
]
export const halls: Site[] = [
  [67,-125,-.6,1.27],[-202,-302,2,1.22],[-746,-352,.08,1.4],[-443,62,-1.5,1.25],
]
export const wharves: Site[] = [
  [-82,-119,.91,.93],[108,-93,-.08,1.15],[-488,-320,-2.17,1.25],[-750,207,2.92,1.25],
]
export const ships: Site[] = [
  [-26,-58,-.31,1.09],[32,-95,.28,1.22],[52,-185,-.68,.83],
  [-66,-259,.81,1.28],[39,-368,-.5,.95],[-241,-475,-1.28,1.5],
  [-568,-404,-1.64,1.1],[-634,-224,1.68,1.06],[-542,-78,2.92,.75],
  [-628,105,2.6,1.16],[-368,208,-2.5,1.18],
]

function sphere(id: string, x: number, y: number, z: number, radius: number): SphereObstacle {
  return {id, center: {x,y,z}, radius}
}

// Cover solid cores, keeping the air above decks and below the bridge open.
export const regionObstacles: Record<FantasyRegion, SphereObstacle[]> = {
  eldorado: [
    ...shrines.flatMap(([x,z,,s],i) => [
      sphere('temple-'+i,x,10*s,z,29*s), sphere('sanctum-'+i,x,40*s,z,13*s),
    ]),
    ...harbors.map(([x,z,,s],i) => sphere('quay-'+i,x,6*s,z,14*s)),
  ],
  fjord: [
    ...[...halls,...wharves].map(([x,z,,s],i) => sphere('port-'+i,x,6*s,z,14*s)),
    ...ships.map(([x,z,,s],i) => sphere('sail-'+i,x,-5+10*s,z,5*s)),
  ],
  frost:frostObstacles,
  forest:forestObstacles,
  ash:ashObstacles,
}
