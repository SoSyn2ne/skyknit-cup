import {canonicalizeSkyLeagueRecords} from '../competition/skyLeagueRecords'
import type {RaceRegion} from '../world/raceRegion'
import {canonicalizeSkyLeagueGhosts, saveSettings, SETTINGS_KEY, type GameSettings, type RecordStorage} from './records'

type Times = Pick<GameSettings,'skyLeague'|'ghosts'>

// Mission unlocks, coin flights and the standalone volcano challenge are global.
// Only the six-gate time trials and their matching ghosts depend on the region.
function combine(common: GameSettings, times: Times): GameSettings {
  const missionTop10 = {...times.skyLeague.missionTop10}
  const mission = {...times.ghosts.mission}
  delete missionTop10['heart-of-sun']
  delete mission['heart-of-sun']
  const board = common.skyLeague.missionTop10['heart-of-sun']
  const ghost = common.ghosts.mission['heart-of-sun']
  if (board) missionTop10['heart-of-sun'] = board
  if (ghost) mission['heart-of-sun'] = ghost
  return {
    ...common,
    bestTimeMs: times.skyLeague.raceTop10Ms[0] ?? null,
    skyLeague: {...common.skyLeague,raceTop10Ms:times.skyLeague.raceTop10Ms,missionTop10},
    ghosts: {...common.ghosts,race:times.ghosts.race,mission},
  }
}

export function regionRecords(storage: RecordStorage | null, valley: GameSettings) {
  const cache = new Map<RaceRegion,Times>([['valley',valley]])
  const key = (region: RaceRegion) => SETTINGS_KEY + ':course:' + region
  return {
    read(region: RaceRegion, common: GameSettings) {
      let times = cache.get(region)
      if (!times) {
        let raw
        try {
          raw = JSON.parse(storage?.getItem(key(region)) ?? 'null')
        } catch {
          raw = null
        }
        times = {skyLeague:canonicalizeSkyLeagueRecords(raw?.skyLeague),ghosts:canonicalizeSkyLeagueGhosts(raw?.ghosts)}
        cache.set(region,times)
      }
      return combine(common,times)
    },
    save(region: RaceRegion, current: GameSettings) {
      cache.set(region,{skyLeague:current.skyLeague,ghosts:current.ghosts})
      if (!storage) return
      saveSettings(storage,region === 'valley' ? current : combine(current,cache.get('valley')!))
      if (region === 'valley') return
      try {
        const {skyLeague,ghosts} = current
        storage.setItem(key(region),JSON.stringify({
          skyLeague:{raceTop10Ms:skyLeague.raceTop10Ms,missionTop10:skyLeague.missionTop10},
          ghosts:{race:ghosts.race,mission:ghosts.mission},
        }))
      } catch {
        // Keep this session's board when browser storage is unavailable.
      }
    },
  }
}
