import { expect, test } from '@playwright/test'
import { mkdir, writeFile } from 'node:fs/promises'
import { DISTRICTS } from '../../src/game/world/regionalActivities'
import { makePilot } from './waypointPilot'

const evidence = 'artifacts/art-v2/browser/quarters/flights'
for (const district of DISTRICTS) {
  test(`flies the ${district.id} district activity and keeps its result in the atlas`, async ({page},info) => {
    const errors: string[] = []
    page.on('pageerror', error => errors.push(error.message))
    page.on('console', message => { if (message.type()==='error') errors.push(message.text()) })
    const touch = !!info.project.use.hasTouch
    const pilot = makePilot(page,touch)
    const stem = `${evidence}/${district.id}-${info.project.name}`
    const stages: number[] = []
    await mkdir(evidence,{recursive:true})
    const housingModel = page.waitForResponse(response => {
      const url = new URL(response.url())
      return url.pathname.includes('/village-homes') && url.pathname.endsWith('.glb') && !url.searchParams.has('url')
    })
    await page.goto('/?mode=explore&launch='+district.site)
    const takeoff = page.getByRole('button',{name:'이륙',exact:true})
    await expect(takeoff).toBeVisible()
    const model = await housingModel
    expect(model.ok()).toBe(true)
    expect((await model.body()).toString('ascii', 0, 4)).toBe('glTF')
    const hint = page.locator('.airway-guidance__hint')
    await expect(hint).toHaveText(district.instructions[0])
    await expect(hint).toBeInViewport()
    await page.screenshot({path:stem+'-start.jpg',type:'jpeg',quality:88})
    const telemetry = () => page.evaluate(() => {
      const snapshot = window.__DRAGON_RACE_TEST__!.snapshot()
      return {
        position:snapshot.flight.position, heading:snapshot.flight.headingRadians,
        stage:snapshot.exploration.airway.regionalRun?.stage ?? 0,
        completed:snapshot.exploration.airway.completedActivities, movement:snapshot.exploration.movement,
        hit:snapshot.exploration.collision.lastObstacleId, render:snapshot.render,
      }
    })
    if (touch) await takeoff.tap()
    else { await page.locator('canvas.game-canvas').focus(); await page.keyboard.press('KeyE') }
    try {
      await expect.poll(async () => (await telemetry()).movement).toBe('airborne')
      const deadline = Date.now()+15000
      let last = await telemetry()
      while (!last.completed.includes(district.id) && Date.now()<deadline) {
        if (stages.at(-1)!==last.stage) stages.push(last.stage)
        const goal = district.points[last.stage]
        const dx=goal.x-last.position.x, dz=goal.z-last.position.z
        const error=Math.atan2(dx,-dz)-last.heading
        const turn=Math.atan2(Math.sin(error),Math.cos(error))
        const pitch=Math.atan2(goal.y-last.position.y,Math.max(9,Math.hypot(dx,dz)))
        await pilot.command(Math.max(-1,Math.min(1,turn*1.6)),Math.max(-1,Math.min(1,pitch/.38)),false,
          district.id==='volcanic' && last.stage===0)
        await page.waitForTimeout(48)
        last=await telemetry()
      }
      await pilot.release()
      await writeFile(stem+'.json',JSON.stringify({stages,last,errors},null,2))
      expect(last.completed,JSON.stringify(last)).toContain(district.id)
      expect(stages).toEqual(district.points.map((_,index)=>index))
      await expect(hint).toHaveText(district.result)
      await page.screenshot({path:stem+'-finish.jpg',type:'jpeg',quality:88})
      await page.reload()
      await expect(takeoff).toBeVisible()
      await page.getByRole('button',{name:'지도 열기'}).click()
      await expect(page.locator(`[data-airway-site="${district.site}"]`)).toContainText('완료')
      expect(errors).toEqual([])
    } finally { await pilot.release() }
  })
}
