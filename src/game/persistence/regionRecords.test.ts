import { expect, it } from 'vitest'
import { DEFAULT_SETTINGS, readSettings, saveSettings } from './records'
import { regionRecords } from './regionRecords'

it('keeps the previous course best and shares quality and progress across routes', () => {
  const map = new Map<string,string>()
  const storage = {getItem:(key:string)=>map.get(key)??null,setItem:(key:string,value:string)=>{map.set(key,value)}}
  const base = {...DEFAULT_SETTINGS,bestTimeMs:64000,skyLeague:{...DEFAULT_SETTINGS.skyLeague,raceTop10Ms:[64000]}}
  saveSettings(storage,base)
  const records = regionRecords(storage,base)
  const north = records.read('fjord',base)
  expect(north.bestTimeMs).toBeNull()
  records.save('fjord',{...north,muted:true,bestTimeMs:51000,skyLeague:{...north.skyLeague,raceTop10Ms:[51000]}})
  const reloaded = readSettings(storage)
  expect(reloaded.bestTimeMs).toBe(64000)
  expect(reloaded.muted).toBe(true)
  const restored = regionRecords(storage,reloaded)
  expect(restored.read('fjord',reloaded).bestTimeMs).toBe(51000)
  expect(restored.read('ash',reloaded).bestTimeMs).toBeNull()
})
