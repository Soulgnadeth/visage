import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Analysis, Face } from '../types'
import AnalysisDetailView from './AnalysisDetailView.vue'

const matched: Face = {
  id: 1,
  bbox: { x: 100, y: 50, w: 200, h: 100 },
  det_score: 0.9,
  person: { id: 1, name: 'Ada Lovelace', category: 'artist' },
  similarity: 0.7346,
  label_status: 'auto_matched',
}

const unknown: Face = {
  id: 2,
  bbox: { x: 600, y: 200, w: 100, h: 100 },
  det_score: 0.8,
  person: null,
  similarity: null,
  label_status: 'auto_unknown',
}

const analysis: Analysis = {
  id: 3,
  image_url: '/media/analyses/a.jpg',
  thumb_url: '/media/thumbs/a.jpg',
  original_filename: 'group.jpg',
  face_count: 2,
  category_used: null,
  faces_skipped: 0,
  width: 1000,
  height: 500,
  model_name: 'buffalo_s',
  threshold_used: 0.45,
  inference_ms: 120,
  created_at: '2026-12-10T10:00:00',
  faces: [matched, unknown],
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

async function mountView(id = '3') {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/analyze', component: { template: '<div>Analyze</div>' } },
      { path: '/analyses/:id', component: AnalysisDetailView },
    ],
  })
  await router.push(`/analyses/${id}`)
  await router.isReady()
  const wrapper = mount(AnalysisDetailView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return { wrapper, router }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('AnalysisDetailView', () => {
  it('shows the saved boxes, labels and list', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string) =>
        String(path) === '/api/v1/analyses/3'
          ? respond(analysis)
          : respond(null, 404),
      ),
    )
    const { wrapper } = await mountView()

    expect(wrapper.find('img').attributes('src')).toBe(
      '/media/analyses/a.jpg',
    )
    expect(wrapper.findAll('rect')).toHaveLength(2)
    expect(wrapper.text()).not.toContain('Ada Lovelace · 73%')
    await wrapper.find('.boxes-toggle input').setValue(true)
    expect(wrapper.text()).toContain('Ada Lovelace · 73%')
    expect(wrapper.text()).toContain('ບໍ່ຮູ້ຈັກ')
    expect(wrapper.findAll('.row')).toHaveLength(2)
    const expectedDate = new Intl.DateTimeFormat('lo-LA', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    }).format(new Date('2026-12-10T10:00:00Z'))
    expect(wrapper.text()).toContain(expectedDate)
    expect(wrapper.text()).toContain('2 ໜ້າ')
  })

  it('deletes the analysis after confirmation and returns to analyze', async () => {
    const fetchMock = vi.fn(async (_path: string, init?: RequestInit) =>
      init?.method === 'DELETE' ? respond(null, 204) : respond(analysis),
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountView()

    await wrapper.find('.delete').trigger('click')
    expect(wrapper.text()).toContain('ລຶບການວິເຄາະ?')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    const calls = fetchMock.mock.calls as unknown[][]
    const deletion = calls.find(
      (call) => (call[1] as RequestInit | undefined)?.method === 'DELETE',
    )
    expect(String(deletion?.[0] ?? '')).toBe('/api/v1/analyses/3')
    expect(router.currentRoute.value.path).toBe('/analyze')
  })

  it('cancelling the dialog keeps the analysis', async () => {
    const fetchMock = vi.fn(async () => respond(analysis))
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper } = await mountView()

    await wrapper.find('.delete').trigger('click')
    await wrapper.find('.dialog .secondary').trigger('click')

    const calls = fetchMock.mock.calls as unknown[][]
    expect(
      calls.some(
        (call) => (call[1] as RequestInit | undefined)?.method === 'DELETE',
      ),
    ).toBe(false)
    expect(wrapper.text()).toContain('group.jpg')
  })

  it('shows a not-found state for a missing analysis', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ error: { code: 'NOT_FOUND', message: 'missing' } }, 404),
      ),
    )
    const { wrapper } = await mountView('9')

    expect(wrapper.text()).toContain('ບໍ່ພົບການວິເຄາະ')
  })

  it('shows the no-faces state for an analysis without faces', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ ...analysis, face_count: 0, faces: [] }),
      ),
    )
    const { wrapper } = await mountView()

    expect(wrapper.text()).toContain('ບໍ່ພົບໜ້າ')
    expect(wrapper.find('.result').exists()).toBe(false)
  })
})
