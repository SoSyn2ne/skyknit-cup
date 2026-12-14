export interface StoryPrologueActions {
  readonly close: () => void
}

export interface StoryPrologue {
  readonly element: HTMLElement
  open(opener: HTMLElement): void
  dispose(): void
}

let storyPrologueInstanceCount = 0

export function createStoryPrologue(
  host: HTMLElement,
  actions: StoryPrologueActions,
): StoryPrologue {
  storyPrologueInstanceCount += 1
  const idPrefix = `story-prologue-${storyPrologueInstanceCount}`

  const root = document.createElement('div')
  root.className = 'story-prologue'
  root.hidden = true

  const dialog = document.createElement('section')
  dialog.className = 'story-prologue__dialog'
  dialog.setAttribute('role', 'dialog')
  dialog.setAttribute('aria-modal', 'true')
  dialog.setAttribute('aria-label', '프롤로그')
  dialog.setAttribute('aria-describedby', `${idPrefix}-story`)

  const eyebrow = document.createElement('p')
  eyebrow.className = 'story-prologue__eyebrow'
  eyebrow.textContent = '프롤로그'

  const title = document.createElement('h2')
  title.id = `${idPrefix}-title`
  title.textContent = '폭포 협곡의 아침'

  const story = document.createElement('div')
  story.id = `${idPrefix}-story`
  story.className = 'story-prologue__story'

  for (const copy of [
    '밤새 내린 비가 그치자 강 위에 옅은 안개가 깔렸다. 멀리서 폭포 소리가 들린다.',
    '매년 이맘때면 드래곤과 봉황, 백호가 강가에 모인다. 낙엽이 흩날리는 굽이가 첫 체크포인트다.',
    '두 번째 비행부터는 낯익은 그림자가 나란히 난다. 이 협곡에서 내 최고 기록을 세운 날의 나다.',
  ]) {
    const paragraph = document.createElement('p')
    paragraph.textContent = copy
    story.append(paragraph)
  }

  const volcanicChapter = document.createElement('section')
  volcanicChapter.className = 'story-prologue__chapter'
  volcanicChapter.setAttribute(
    'aria-labelledby',
    `${idPrefix}-volcanic-title`,
  )

  const volcanicTitle = document.createElement('h3')
  volcanicTitle.id = `${idPrefix}-volcanic-title`
  volcanicTitle.textContent = '화산섬'
  volcanicChapter.append(volcanicTitle)

  for (const copy of [
    '협곡 너머 화산섬에서는 검은 연기가 피어오른다. 멀리서도 뜨거운 바람이 느껴진다.',
    '분화가 시작되기 전에 섬을 빠져나가려면 세 곳의 냉각 장치를 차례로 작동시켜야 한다.',
  ]) {
    const paragraph = document.createElement('p')
    paragraph.textContent = copy
    volcanicChapter.append(paragraph)
  }

  story.append(volcanicChapter)

  const closeButton = document.createElement('button')
  closeButton.type = 'button'
  closeButton.textContent = '닫기'

  dialog.append(eyebrow, title, story, closeButton)
  root.append(dialog)
  host.append(root)

  let openerElement: HTMLElement | null = null

  const close = (): void => {
    if (root.hidden) return
    root.hidden = true
    actions.close()
    const opener = openerElement
    openerElement = null
    opener?.focus({ preventScroll: true })
  }

  closeButton.addEventListener('click', close)
  dialog.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') {
      event.preventDefault()
      event.stopPropagation()
      close()
      return
    }

    if (event.key === 'Tab') {
      event.preventDefault()
      closeButton.focus({ preventScroll: true })
    }
  })

  return {
    element: root,
    open: (opener) => {
      openerElement = opener
      root.hidden = false
      story.scrollTop = 0
      closeButton.focus({ preventScroll: true })
    },
    dispose: () => root.remove(),
  }
}
