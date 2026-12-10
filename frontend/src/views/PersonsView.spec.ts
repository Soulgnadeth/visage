import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { PersonSummary } from '../types'
import PersonsView from './PersonsView.vue'

const person: PersonSummary = {
  id: 1,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 3,
  thumb_url: '/media/thumbs/r_1.jpg',
  created_at: '2026-12-10T10:00:00',
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

async function mountView() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [{ path: '/people/:id', component: { template: '<div />' } }],
  })
  await router.push('/people')
  await router.isReady()
  const wrapper = mount(PersonsView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return wrapper
}

function pageBody(items: PersonSummary[]) {
  return { items, total: items.length, page: 1, page_size: 20 }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('PersonsView', () => {
  it('shows thumbnail, name, category and photo count', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(pageBody([person]))),
    )

    const wrapper = await mountView()

    expect(wrapper.text()).toContain('Ada Lovelace')
    expect(wrapper.text()).toContain('ສິລະປິນ')
    expect(wrapper.text()).toContain('3 ຮູບ')
    expect(wrapper.find('img.thumb').attributes('src')).toBe(
      '/media/thumbs/r_1.jpg',
    )
  })

  it('shows the empty state when nothing matches', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(pageBody([]))),
    )

    const wrapper = await mountView()

    expect(wrapper.text()).toContain('ບໍ່ພົບບຸກຄົນ')
  })

  it('sends the search term and category to the API', async () => {
    const fetchMock = vi.fn(async () => respond(pageBody([])))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = await mountView()

    await wrapper.find('input[type="search"]').setValue('ada')
    await wrapper.find('select').setValue('artist')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    const calls = fetchMock.mock.calls as unknown[][]
    const urls = calls.map((call) => String(call[0]))
    expect(
      urls.some(
        (url) => url.includes('query=ada') && url.includes('category=artist'),
      ),
    ).toBe(true)
  })
})
