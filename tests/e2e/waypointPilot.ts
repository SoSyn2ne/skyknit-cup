import type { CDPSession, Page } from '@playwright/test'

// The pilot reads flight instruments and drives the same keys or joystick as a player.
export function makePilot(page: Page, touch: boolean) {
  const held = new Set<string>()
  let finger: { client: CDPSession; x: number; y: number; radius: number } | undefined
  let fingerDown = false
  let boostDown = false
  let boostPoint: {id:number; x:number; y:number} | undefined
  async function keyboard(next: Set<string>) {
    for (const key of held) if (!next.has(key)) await page.keyboard.up(key)
    for (const key of next) if (!held.has(key)) await page.keyboard.down(key)
    held.clear()
    for (const key of next) held.add(key)
  }
  return {
    async command(yaw: number, pitch: number, brake: boolean, boost = false) {
      if (!touch) {
        const keys = new Set<string>()
        if (Math.abs(yaw) > .075) keys.add(yaw > 0 ? 'ArrowRight' : 'ArrowLeft')
        if (Math.abs(pitch) > .13) keys.add(pitch > 0 ? 'ArrowUp' : 'ArrowDown')
        if (brake) keys.add('KeyC')
        if (boost) keys.add('Shift')
        await keyboard(keys)
        return
      }
      if (!finger) {
        const pad = (await page.locator('[data-touch-role="joystick"]').boundingBox())!
        finger = {
          client: await page.context().newCDPSession(page), x: pad.x + pad.width / 2,
          y: pad.y + pad.height / 2, radius: Math.min(pad.width, pad.height) * .31
        }
      }
      const steering = { id:17, x:finger.x+yaw*finger.radius, y:finger.y-pitch*finger.radius }
      if (!fingerDown) {
        await finger.client.send('Input.dispatchTouchEvent',{type:'touchStart',touchPoints:[steering]})
      }
      if (boost && !boostPoint) {
        const rect = (await page.locator('[data-touch-role="boost"]').boundingBox())!
        boostPoint = {id:18, x:rect.x+rect.width/2, y:rect.y+rect.height/2}
      }
      const points = boost && boostPoint ? [steering,boostPoint] : [steering]
      const type = boostDown === boost ? 'touchMove' : boost ? 'touchStart' : 'touchEnd'
      await finger.client.send('Input.dispatchTouchEvent',{type,touchPoints:points})
      boostDown = boost
      fingerDown = true
    },
    async release() {
      await keyboard(new Set())
      if (finger && fingerDown) {
        await finger.client.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
        fingerDown = false
        boostDown = false
      }
    },
  }
}
