import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { createStoryPrologue } from './StoryPrologue'

class TestEvent {
  readonly key: string
  readonly shiftKey: boolean
  defaultPrevented = false
  propagationStopped = false

  constructor(options: { key?: string; shiftKey?: boolean } = {}) {
    this.key = options.key ?? ''
    this.shiftKey = options.shiftKey ?? false
  }

  preventDefault(): void {
    this.defaultPrevented = true
  }

  stopPropagation(): void {
    this.propagationStopped = true
  }
}

type TestListener = (event: TestEvent) => void

class TestDocument {
  activeElement: TestElement | null = null

  createElement(tagName: string): TestElement {
    return new TestElement(this, tagName)
  }
}

class TestElement {
  readonly attributes = new Map<string, string>()
  readonly children: TestElement[] = []
  readonly listeners = new Map<string, TestListener[]>()
  readonly tagName: string
  className = ''
  id = ''
  textContent = ''
  type = ''
  hidden = false
  parent: TestElement | null = null

  constructor(
    private readonly ownerDocument: TestDocument,
    tagName: string,
  ) {
    this.tagName = tagName.toUpperCase()
  }

  append(...elements: TestElement[]): void {
    for (const element of elements) {
      element.parent = this
      this.children.push(element)
    }
  }

  setAttribute(name: string, value: string): void {
    this.attributes.set(name, value)
  }

  addEventListener(type: string, listener: TestListener): void {
    const listeners = this.listeners.get(type) ?? []
    listeners.push(listener)
    this.listeners.set(type, listeners)
  }

  dispatch(type: string, event = new TestEvent()): TestEvent {
    for (const listener of this.listeners.get(type) ?? []) listener(event)
    return event
  }

  focus(): void {
    this.ownerDocument.activeElement = this
  }

  remove(): void {
    if (this.parent === null) return
    const index = this.parent.children.indexOf(this)
    if (index >= 0) this.parent.children.splice(index, 1)
    this.parent = null
  }
}

function findByText(root: TestElement, text: string): TestElement {
  if (root.textContent === text) return root
  for (const child of root.children) {
    try {
      return findByText(child, text)
    } catch {
      // Continue searching sibling branches.
    }
  }
  throw new Error(`Missing test element with text ${text}`)
}

function findByAttribute(
  root: TestElement,
  name: string,
  value: string,
): TestElement {
  if (root.attributes.get(name) === value) return root
  for (const child of root.children) {
    try {
      return findByAttribute(child, name, value)
    } catch {
      // Continue searching sibling branches.
    }
  }
  throw new Error(`Missing test element [${name}="${value}"]`)
}

let fakeDocument: TestDocument
let previousDocument: PropertyDescriptor | undefined

beforeEach(() => {
  previousDocument = Object.getOwnPropertyDescriptor(globalThis, 'document')
  fakeDocument = new TestDocument()
  Object.defineProperty(globalThis, 'document', {
    configurable: true,
    value: fakeDocument as unknown as Document,
  })
})

afterEach(() => {
  if (previousDocument === undefined) {
    Reflect.deleteProperty(globalThis, 'document')
  } else {
    Object.defineProperty(globalThis, 'document', previousDocument)
  }
})

function createFixture() {
  const host = fakeDocument.createElement('main')
  const opener = fakeDocument.createElement('button')
  const close = vi.fn<() => void>()
  const prologue = createStoryPrologue(
    host as unknown as HTMLElement,
    { close },
  )

  return { host, opener, close, prologue }
}

describe('story prologue', () => {
  it('renders the complete opening story in an accessible modal', () => {
    const { prologue, opener } = createFixture()
    prologue.open(opener as unknown as HTMLElement)
    const root = prologue.element as unknown as TestElement
    const dialog = findByAttribute(root, 'role', 'dialog')

    expect(dialog.attributes.get('aria-modal')).toBe('true')
    expect(dialog.attributes.get('aria-label')).toBe('프롤로그')
    expect(dialog.attributes.get('aria-labelledby')).toBeUndefined()
    expect(findByText(root, '폭포 협곡의 아침')).toBeDefined()
    expect(findByText(
      root,
      '밤새 내린 비가 그치자 강 위에 옅은 안개가 깔렸다. 멀리서 폭포 소리가 들린다.',
    )).toBeDefined()
    expect(findByText(
      root,
      '매년 이맘때면 드래곤과 봉황, 백호가 강가에 모인다. 낙엽이 흩날리는 굽이가 첫 체크포인트다.',
    )).toBeDefined()
    expect(findByText(
      root,
      '두 번째 비행부터는 낯익은 그림자가 나란히 난다. 이 협곡에서 내 최고 기록을 세운 날의 나다.',
    )).toBeDefined()
    expect(findByText(root, '닫기').type).toBe('button')
  })

  it('continues the story with the volcanic archipelago chapter', () => {
    const { prologue, opener } = createFixture()
    prologue.open(opener as unknown as HTMLElement)
    const root = prologue.element as unknown as TestElement
    const chapterTitle = findByText(
      root,
      '화산섬',
    )
    const chapter = chapterTitle.parent

    expect(chapterTitle.tagName).toBe('H3')
    expect(chapter?.tagName).toBe('SECTION')
    expect(chapter?.attributes.get('aria-labelledby')).toBe(chapterTitle.id)
    expect(findByText(
      root,
      '협곡 너머 화산섬에서는 검은 연기가 피어오른다. 멀리서도 뜨거운 바람이 느껴진다.',
    )).toBeDefined()
    expect(findByText(
      root,
      '분화가 시작되기 전에 섬을 빠져나가려면 세 곳의 냉각 장치를 차례로 작동시켜야 한다.',
    )).toBeDefined()
  })

  it('focuses the close action, contains Tab, and restores the opener', () => {
    const { prologue, opener, close } = createFixture()
    prologue.open(opener as unknown as HTMLElement)
    const root = prologue.element as unknown as TestElement
    const dialog = findByAttribute(root, 'role', 'dialog')
    const closeButton = findByText(root, '닫기')

    expect(fakeDocument.activeElement).toBe(closeButton)

    const tab = dialog.dispatch('keydown', new TestEvent({ key: 'Tab' }))
    expect(tab.defaultPrevented).toBe(true)
    expect(fakeDocument.activeElement).toBe(closeButton)

    closeButton.dispatch('click')
    expect(close).toHaveBeenCalledOnce()
    expect(root.hidden).toBe(true)
    expect(fakeDocument.activeElement).toBe(opener)
  })

  it('stops Escape before the race pause handler and closes only the story', () => {
    const { prologue, opener, close } = createFixture()
    prologue.open(opener as unknown as HTMLElement)
    const root = prologue.element as unknown as TestElement
    const dialog = findByAttribute(root, 'role', 'dialog')

    const escape = dialog.dispatch(
      'keydown',
      new TestEvent({ key: 'Escape' }),
    )

    expect(escape.defaultPrevented).toBe(true)
    expect(escape.propagationStopped).toBe(true)
    expect(close).toHaveBeenCalledOnce()
    expect(root.hidden).toBe(true)
    expect(fakeDocument.activeElement).toBe(opener)
  })
})
