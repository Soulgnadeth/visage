import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { AnalysisSummary } from '../types'
import HistoryView from './HistoryView.vue'

const newer: AnalysisSummary = {
  id: 2,
  image_url: '/media/analyses/b.jpg',
  thumb_url: '/media/thumbs/b.jpg',
  original_filename: 'group.jpg',
  face_count: 2,
  category_used: null,
  created_at: '2026-12-10T12:00:00',
}

const older: AnalysisSummary = {
  id: 1,
  image_url: '/media/analyses/a.jpg',
  thumb_url: '/media/thumbs/a.jpg',
  original_filename: 'portrait.jpg',
  face_count: 1,
  category_used: null,
  created_at: '2026-12-09T09:30:00',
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
    routes: [
      { path: '/history', component: HistoryView },
      { path: '/analyses/:id', component: { template: '<div />' } },
    ],
  })
  await router.push('/history')
  await router.isReady()
  const wrapper = mount(HistoryView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return wrapper
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('HistoryView', () => {
  it('lists analyses newest first with thumbnail, date and face count', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ items: [newer, older], total: 2, page: 1, page_size: 20 }),
      ),
    )
    const wrapper = await mountView()

    const items = wrapper.findAll('.item')
    expect(items).toHaveLength(2)
    expect(items[0]?.attributes('href')).toBe('/analyses/2')
    expect(items[1]?.attributes('href')).toBe('/analyses/1')
    expect(items[0]?.find('img').attributes('src')).toBe(
      '/media/thumbs/b.jpg',
    )
    expect(items[0]?.text()).toContain('2 ໜ້າ')
    expect(items[1]?.text()).toContain('1 ໜ້າ')
    const expectedDate = new Intl.DateTimeFormat('lo-LA', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    }).format(new Date('2026-12-10T12:00:00Z'))
    expect(items[0]?.text()).toContain(expectedDate)
  })

  it('shows the empty state with no analyses', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ items: [], total: 0, page: 1, page_size: 20 }),
      ),
    )
    const wrapper = await mountView()

    expect(wrapper.text()).toContain('ຍັງບໍ່ມີການວິເຄາະ')
  })

  it('requests the next page', async () => {
    const fetchMock = vi.fn(async (path: string) => {
      const url = String(path)
      const page = url.includes('page=2') ? 2 : 1
      return respond({
        items: page === 2 ? [older] : [newer, older],
        total: 25,
        page,
        page_size: 20,
      })
    })
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = await mountView()

    expect(wrapper.text()).toContain('ໜ້າ 1 ຈາກ 2')
    await wrapper.find('.pagination button:last-child').trigger('click')
    await flushPromises()

    const urls = (fetchMock.mock.calls as unknown[][]).map((call) =>
      String(call[0]),
    )
    expect(urls.at(-1)).toContain('page=2')
    expect(wrapper.text()).toContain('ໜ້າ 2 ຈາກ 2')
  })
})
