/* global document, window */
import { chromium } from 'playwright'
import fs from 'node:fs'
import path from 'node:path'
import { pathToFileURL, fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../artifacts/grand-prix/world-tour')
const out = path.join(root, 'qa/album')
const log = path.join(out,'check.log')
const target = path.join(root, '세계여행.html')
const url = pathToFileURL(target).href

function result(message){
  fs.appendFileSync(log, String(message)+'\n')
}
async function check(){
  fs.mkdirSync(out,{recursive:true})
  fs.writeFileSync(log,'')
  const browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args:['--mute-audio','--disable-gpu','--disable-background-networking','--disable-sync','--no-first-run','--disable-extensions']})
  const alerts = []
  try{
    const page=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:false})
    page.setDefaultTimeout(8000)
    page.on('console', e=>{ if(['warning','error'].includes(e.type())) alerts.push(e.text()) })
    page.on('pageerror', e=>alerts.push(e.message))
    await page.route('**/*', r=>{
      if(!r.request().url().startsWith(pathToFileURL(root+'/').href)) {
        alerts.push('Outside album '+r.request().url())
        return r.abort()
      }
      return r.continue()
    })
    await page.goto(url,{waitUntil:'load'})
    const clips=page.locator('#courses button')
    const courses=JSON.parse(fs.readFileSync(path.join(root,'tests/course-data.json'),'utf8').replace(/^\uFEFF/,''))
    assert.equal(await clips.count(),courses.length)
    const pictures=async()=>page.evaluate(async()=>{
      await Promise.all([...document.images].filter(i=>i.getAttribute("src")).map(i=>i.decode()))
    })
    const checkSize=async (w,h,variant)=>{
      await page.setViewportSize({width:w,height:h})
      await pictures()
      const dims=await page.evaluate(()=>({
        name:document.querySelector('#name').textContent,
        width:document.documentElement.scrollWidth,
        height:document.documentElement.scrollHeight,
        still:document.querySelector('.stage').getBoundingClientRect().width,
        small:[...document.querySelectorAll('a,button')].filter(b=>b.getClientRects().length&&b.getBoundingClientRect().height<43).length,
        links:[...document.querySelectorAll('a[href]')].map(a=>a.href)
      }))
      assert.ok(dims.width<=w+1,JSON.stringify(dims))
      assert.ok(dims.still>w*.56)
      assert.equal(dims.small,0)
      for(const link of dims.links)assert.ok(fs.existsSync(fileURLToPath(link)),link)
      await page.evaluate(()=>window.scrollTo(0,0))
      await page.screenshot({path:path.join(out,variant+'-'+w+'.png'),fullPage:true})
      result('VIEW '+variant+' '+w+'x'+h+' '+dims.name+' document '+dims.width+'x'+dims.height)
    }
    for(const [w,h] of [[1440,900],[1280,720],[844,390],[390,844],[320,568]]){
      await checkSize(w,h,'flight')
    }
    for(const [i,course] of courses.entries()){
      await clips.nth(i).click()
      await page.locator('[data-view=clip]').click()
      assert.ok(await page.locator('[aria-current=true]').count()===1)
      const facts=await page.locator('#film').evaluate(async v=>{
        if(!v.muted||!v.paused)throw Error('Playback should begin muted and paused')
        await v.play()
        await new Promise((resolve,reject)=>{
          const timer=setTimeout(()=>reject(Error('Video did not advance')),6000)
          function frame(){
            if(v.currentTime>.2){clearTimeout(timer);resolve()}
            else v.requestVideoFrameCallback(frame)
          }
          v.requestVideoFrameCallback(frame)
        })
        v.pause()
        return [v.videoWidth,v.videoHeight,v.duration,v.src]
      })
      assert.ok(facts[0]>=1280&&facts[1]>=720&&facts[2]>60,JSON.stringify(facts))
      assert.equal(path.basename(fileURLToPath(facts[3])),course.id+'.mp4')
      assert.equal(await page.locator('#name').textContent(),course.name)
      assert.equal(await page.locator('[data-view=concept]').isVisible(),i>=2)
      for(const kind of (i>=2?['shot','concept','chart']:['shot','chart'])){
        await page.locator('[data-view='+kind+']').click()
        await pictures()
        assert.ok(await page.locator('#still').isVisible())
      }
      result('PLAY '+(i+1)+' '+facts.slice(0,3).join(' ')+' '+path.basename(facts[3]))
    }
    await checkSize(390,844,'map')
    await checkSize(1440,900,'map')
    for(const name of ['maps','cast','wardrobe']){
      await page.locator('[data-board='+name+']').click()
      await pictures()
      assert.ok(await page.locator('#gallery').isVisible())
      await page.screenshot({path:path.join(out,name+'.png')})
      await page.locator('#close').click()
      assert.ok(!await page.locator('#gallery').isVisible())
    }
    assert.deepEqual(alerts,[])
    const n=courses.length
    result(`PASS ${n} videos, ${n} actual photographs, ${n-2} concepts, ${n} charts, comparison sheets, local links, 5 sizes and clean console`)
  }finally{
    await browser.close()
  }
}
check().catch(err=>{result(err.stack);process.exitCode=1})
