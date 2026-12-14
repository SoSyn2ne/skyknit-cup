import './airwayAtlas.css'
import { AIRWAY_SITES, getAirwaySite, type AirwaySiteId, type AirwaySiteKind } from '../world/airwayAtlas'
import { OPEN_WORLD_REGIONS, type OpenWorldRegionId } from '../world/openWorldRegions'
import type { Vec3Value } from '../flight/flightModel'
import coastlines from './airwayCoastlines.json'
import { getDistrictForSite, type getRegionalGuidance, type RegionalActivityId } from '../world/regionalActivities'

export interface AirwayHudView {
  readonly position: Vec3Value
  readonly headingRadians: number
  readonly destinationId: AirwaySiteId | null
  readonly visitedIds: readonly AirwaySiteId[]
  readonly notice: string | null
  readonly completedActivities?: readonly RegionalActivityId[]
  readonly activity?: ReturnType<typeof getRegionalGuidance>
}

const symbols: Record<AirwaySiteKind, string> = {
  harbor: 'M3 15h14M5 13V7l5-4 5 4v6M8 13V9h4v4',
  arch: 'M3 16V9a7 7 0 0 1 14 0v7h-3V9a4 4 0 0 0-8 0v7z',
  chimes: 'M3 5l14-2M6 5v7m4-8v11m4-12v8',
  updraft: 'M4 15c5 0 9-2 9-5s-6-3-6 0 8 2 8-4V3m-3 3 3-3 3 3',
  signal: 'M5 17V3l11 2-4 3 3 2-10-1',
  observatory: 'M3 16h14M9 15l2-5m-5 0 7-7 3 3-7 7z',
}

function svg<K extends keyof SVGElementTagNameMap>(tag: K, attributes: Record<string, string | number>) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', tag)
  for (const [key,value] of Object.entries(attributes)) node.setAttribute(key, String(value))
  return node
}

function label(text: string, x: number, y: number, className: string) {
  const el = svg('text', { x, y, class: className })
  el.textContent = text
  return el
}

export function createAirwayAtlas(
  regionButtons: ReadonlyMap<OpenWorldRegionId, HTMLButtonElement>,
  select: (id: AirwaySiteId) => void,
) {
  const body = document.createElement('div')
  body.className = 'airway-atlas__body'
  body.dataset.airwayAtlas = ''
  const chart = document.createElement('figure')
  chart.className = 'airway-atlas__chart'
  const map = svg('svg', { role:'img', 'aria-label':'지도 위 삼각형은 내 위치와 비행 방향을 나타냅니다.' })
  const geography = svg('g',{})
  const definitions = svg('defs', {})
  const grid = svg('pattern', { id: 'airway-grid', patternUnits: 'userSpaceOnUse', width: 100, height: 100 })
  grid.append(svg('path', { d: 'M100 0H0V100', class: 'airway-atlas__grid' }))
  definitions.append(grid)
  map.append(definitions,geography)
  geography.append(svg('path',{ d:coastlines.estuary, class:'airway-atlas__estuary', 'fill-rule':'evenodd' }),
    svg('path',{ d:coastlines.highlands, class:'airway-atlas__highlands', 'fill-rule':'evenodd' }))
  geography.append(svg('rect', { x:-5000, y:-5000, width:10000, height:10000, fill:'url(#airway-grid)' }))
  for (const region of OPEN_WORLD_REGIONS) {
    const layer = svg('g', { transform: `translate(${region.center.x} ${region.center.z})` })
    layer.append(svg('path', { d: coastlines[region.id], class:'airway-atlas__coast', 'fill-rule':'evenodd' }))
    geography.append(layer)
  }
  const course = svg('line', { class:'airway-atlas__course' })
  geography.append(course)
  const pins = new Map<AirwaySiteId, SVGCircleElement>()
  for (const site of AIRWAY_SITES) {
    const pin = svg('circle', { cx:site.position.x, cy:site.position.z, r:10, class:'airway-atlas__pin' })
    pins.set(site.id,pin)
    geography.append(pin)
  }
  const names = OPEN_WORLD_REGIONS.map(region => {
    const text = label(region.name,0,0,'airway-atlas__region-name')
    map.append(text)
    return { text,region }
  })
  const player = svg('path', { d:'M0 -8 5 5 0 3 -5 5Z', class:'airway-atlas__player' })
  const focus = svg('circle', { r:24, class:'airway-atlas__ring', visibility:'hidden' })
  geography.append(focus,player)
  const scaleBar = svg('path',{ class:'airway-atlas__scale' })
  const scaleLabel = label('200 m',0,0,'airway-atlas__scale-label')
  map.append(scaleBar,scaleLabel)
  const north = document.createElement('span')
  north.className = 'airway-atlas__north'
  north.setAttribute('aria-hidden','true')
  north.textContent = '↑ N'
  const caption = document.createElement('figcaption')
  const location = document.createElement('span')
  location.textContent = '내 위치'
  location.className = 'airway-atlas__position-key'
  const count = document.createElement('span')
  caption.append(location,count)
  chart.append(map,north,caption)

  const list = document.createElement('div')
  list.className = 'airway-atlas__directory'
  list.setAttribute('aria-label','지역별 비행 목적지')
  const options = new Map<AirwaySiteId, HTMLButtonElement>()
  const activityLabels = new Map<AirwaySiteId, HTMLElement>()
  const sections = new Map<OpenWorldRegionId, HTMLElement>()
  let selection: AirwaySiteId | null = null
  let peek: AirwaySiteId | null = null
  function highlight() {
    const site = getAirwaySite(peek ?? selection)
    focus.setAttribute('visibility',site ? 'visible' : 'hidden')
    if (!site) return
    focus.setAttribute('cx',String(site.position.x))
    focus.setAttribute('cy',String(site.position.z))
  }
  for (const region of OPEN_WORLD_REGIONS) {
    const section = document.createElement('section')
    section.setAttribute('aria-label',region.name)
    sections.set(region.id,section)
    const heading = regionButtons.get(region.id)!
    section.append(heading)
    for (const site of AIRWAY_SITES.filter(entry => entry.regionId === region.id)) {
      const button = document.createElement('button')
      button.type = 'button'
      button.className = 'airway-atlas__site'
      button.dataset.airwaySite = site.id
      button.setAttribute('aria-description',site.hint)
      button.title = site.hint
      const icon = svg('svg', { viewBox:'0 0 20 20', 'aria-hidden':'true' })
      icon.append(svg('path',{ d:symbols[site.kind] }))
      const title = document.createElement('span')
      title.textContent = site.name
      const activity = getDistrictForSite(site.id)
      if (activity) {
        const subtitle = document.createElement('small')
        subtitle.className = 'airway-atlas__activity'
        subtitle.textContent = activity.name
        title.append(subtitle)
        activityLabels.set(site.id,subtitle)
      }
      const mark = document.createElement('span')
      mark.className = 'airway-atlas__mark'
      mark.setAttribute('aria-hidden','true')
      button.append(icon,title,mark)
      button.onclick = () => select(site.id)
      button.onfocus = button.onpointerenter = () => { peek = site.id; highlight() }
      button.onblur = button.onpointerleave = () => { peek = null; highlight() }
      options.set(site.id,button)
      section.append(button)
    }
    list.append(section)
  }
  body.append(chart,list)
  let signature = ''
  let current: AirwayHudView | undefined
  function drawChart() {
    const width = map.clientWidth, height = map.clientHeight
    if (!width || !height || !current) return
    // In wide, shallow charts north points right, allowing labels to keep their screen size.
    const sideways = width > 1.35*height
    const { x,z } = current.position
    const left = Math.min(-390,x-40), right = Math.max(667,x+40)
    const top = Math.min(-937,z-40), bottom = Math.max(300,z+40)
    const w = right-left, h = bottom-top
    const scale = Math.min((width-48)/(sideways ? h : w), (height-52)/(sideways ? w : h))
    if (scale <= 0) return
    const a = sideways ? 0 : scale, b = sideways ? scale : 0
    const tx = width/2 - a*(left+right)/2 + b*(top+bottom)/2
    const ty = height/2 - 7 - b*(left+right)/2 - a*(top+bottom)/2
    map.setAttribute('viewBox',`0 0 ${width} ${height}`)
    geography.setAttribute('transform',`matrix(${a} ${b} ${-b} ${a} ${tx} ${ty})`)
    for (const {text,region} of names) {
      const px = a*region.center.x - b*region.center.z + tx
      const py = b*region.center.x + a*region.center.z + ty
      text.setAttribute('x',String(Math.min(width-28,Math.max(28,px))))
      text.setAttribute('y',String(Math.min(height-19,py+Math.max(12,80*scale))))
    }
    for (const pin of pins.values()) pin.setAttribute('r',String(3/scale))
    focus.setAttribute('r',String(7.5/scale))
    player.setAttribute('transform',`translate(${x} ${z}) rotate(${current.headingRadians*180/Math.PI}) scale(${1/scale})`)
    north.textContent = sideways ? 'N →' : '↑ N'
    scaleBar.setAttribute('d',`M14 ${height-31}v3h${200*scale}v-3`)
    scaleLabel.setAttribute('x','14')
    scaleLabel.setAttribute('y',String(height-32))
  }
  const observer = new ResizeObserver(drawChart)
  observer.observe(map)
  function update(view: AirwayHudView, opening: boolean) {
    current = view
    if (opening) {
      const distance = (site: (typeof AIRWAY_SITES)[number]) =>
        Math.hypot(site.position.x-view.position.x,site.position.z-view.position.z)
      const nearest = getAirwaySite(view.destinationId) ??
        AIRWAY_SITES.reduce((closest,site) => distance(site) < distance(closest) ? site : closest)
      list.prepend(sections.get(nearest.regionId)!)
      list.scrollTop = 0
    }
    const next = [view.position.x,view.position.z,view.headingRadians,view.destinationId,...view.visitedIds,...(view.completedActivities ?? [])].join(',')
    if (next === signature) return
    signature = next
    selection = view.destinationId
    const target = getAirwaySite(selection)
    course.setAttribute('visibility',target ? 'visible' : 'hidden')
    if (target) {
      const waypoint = view.activity?.target ?? target.position
      course.setAttribute('x1',String(view.position.x)); course.setAttribute('y1',String(view.position.z))
      course.setAttribute('x2',String(waypoint.x)); course.setAttribute('y2',String(waypoint.z))
    }
    drawChart()
    count.textContent = `발견 ${view.visitedIds.length} / ${AIRWAY_SITES.length}`
    for (const [id,button] of options) {
      const visited = view.visitedIds.includes(id)
      button.setAttribute('aria-pressed',String(id === selection))
      button.dataset.visited = String(visited)
      const site = getAirwaySite(id)!
      const activity = getDistrictForSite(id)
      const subtitle = activityLabels.get(id)
      if (activity && subtitle) {
        const done = view.completedActivities?.includes(activity.id)
        subtitle.textContent = done ? `${activity.name} · 완료` : activity.name
      }
      button.setAttribute('aria-description',`${visited ? '발견함. ' : ''}${site.hint}`)
      pins.get(id)!.dataset.visited = String(visited)
    }
    highlight()
  }
  return { element:body, update, dispose:() => observer.disconnect() }
}
