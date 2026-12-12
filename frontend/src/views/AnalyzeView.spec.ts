import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Analysis, Face } from '../types'
import AnalyzeView from './AnalyzeView.vue'

const analysis: Analysis = {
  id: 3,
  image_url: '/media/analyses/a.jpg',
  thumb_url: '/media/thumbs/a.jpg',
  original_filename: 'portrait.jpg',
  face_count: 1,
  category_used: null,
  width: 800,
  height: 600,
  model_name: 'buffalo_s',
  threshold_used: 0.45,
  inference_ms: 120,
  faces_skipped: 0,
  created_at: '2026-12-10T10:00:00',
  faces: [],
}

const unknownFace: Face = {
  id: 1,
  bbox: { x: 100, y: 50, w: 200, h: 100 },
  det_score: 0.9,
  person: null,
  similarity: null,
  label_status: 'auto_unknown',
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function stubApi(result: Analysis, galleryTotal: number) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (path: string, init?: RequestInit) => {
      const url = String(path)
      if (url === '/api/v1/settings') {
        return respond({ match_threshold: 0.45, max_upload_mb: 10, max_faces: 50 })
      }
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/persons')) {
        return respond({ items: [], total: galleryTotal, page: 1, page_size: 1 })
      }
      if (url === '/api/v1/analyses' && init?.method === 'POST') {
        return respond(result, 201)
      }
      if (url.startsWith('/api/v1/analyses')) {
        return respond({ items: [], total: 0, page: 1, page_size: 100 })
      }
      return respond(null, 404)
    }),
  )
}

async function mountView() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/people', component: { template: '<div />' } },
      { path: '/analyze', component: AnalyzeView },
    ],
  })
  await router.push('/analyze')
  await router.isReady()
  const wrapper = mount(AnalyzeView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return wrapper
}

async function upload(wrapper: ReturnType<typeof mount>) {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: [new File([new Uint8Array([1])], 'photo.jpg', { type: 'image/jpeg' })],
    configurable: true,
  })
  await input.trigger('change')
  await wrapper.find('button.analyze').trigger('click')
  await flushPromises()
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('AnalyzeView', () => {
  it('shows "No faces detected" when the photo has no faces', async () => {
    stubApi({ ...analysis, face_count: 0, faces: [] }, 3)
    const wrapper = await mountView()

    await upload(wrapper)

    expect(wrapper.text()).toContain('ບໍ່ພົບໜ້າ')
    expect(wrapper.find('.result').exists()).toBe(false)
  })

  it('hints to enroll people when the gallery is empty', async () => {
    stubApi(
      { ...analysis, faces: [unknownFace] },
      0,
    )
    const wrapper = await mountView()

    await upload(wrapper)

    expect(wrapper.text()).toContain('ເພີ່ມບຸກຄົນໃນຄັງຮູບ')
    expect(wrapper.find('.result').exists()).toBe(true)
    expect(wrapper.text()).toContain('ບໍ່ຮູ້ຈັກ')
  })

  it('does not show the gallery hint when people are enrolled', async () => {
    stubApi({ ...analysis, faces: [unknownFace] }, 5)
    const wrapper = await mountView()

    await upload(wrapper)

    expect(wrapper.text()).not.toContain('ເພີ່ມບຸກຄົນໃນຄັງຮູບ')
  })

  it('shows a notice when faces were skipped by the face cap', async () => {
    stubApi({ ...analysis, faces: [unknownFace], faces_skipped: 2 }, 3)
    const wrapper = await mountView()

    await upload(wrapper)

    const notice = wrapper.find('.truncated').text().replace(/\s+/g, ' ')
    expect(notice).toContain('ຂ້າມ 2 ໜ້າ')
    expect(notice).toContain('50 ໜ້າ')
  })

  it('updates the label immediately after assigning a face', async () => {
    const labeled: Face = {
      ...unknownFace,
      person: { id: 7, name: 'Ada Lovelace', category: 'artist' },
      label_status: 'manual_assigned',
    }
    const fetchMock = vi.fn(async (path: string, init?: RequestInit) => {
      const url = String(path)
      if (url === '/api/v1/settings') {
        return respond({ match_threshold: 0.45, max_upload_mb: 10, max_faces: 50 })
      }
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/persons')) {
        if (url.includes('page_size=1')) {
          return respond({ items: [], total: 1, page: 1, page_size: 1 })
        }
        return respond({
          items: [
            {
              id: 7,
              name: 'Ada Lovelace',
              category: 'artist',
              reference_count: 0,
              thumb_url: null,
              created_at: '2026-12-10T10:00:00',
            },
          ],
          total: 1,
          page: 1,
          page_size: 20,
        })
      }
      if (url === '/api/v1/analyses' && init?.method === 'POST') {
        return respond({ ...analysis, faces: [unknownFace] }, 201)
      }
      if (url.endsWith('/label') && init?.method === 'PUT') {
        return respond(labeled)
      }
      if (url.startsWith('/api/v1/analyses')) {
        return respond({ items: [], total: 0, page: 1, page_size: 100 })
      }
      return respond(null, 404)
    })
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = await mountView()

    await upload(wrapper)
    await wrapper.find('.assign').trigger('click')
    await flushPromises()
    await wrapper.find('.person').trigger('click')
    await wrapper.find('.dialog .primary').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('Ada Lovelace')
    const calls = fetchMock.mock.calls as unknown[][]
    const put = calls.find(
      (call) => (call[1] as RequestInit | undefined)?.method === 'PUT',
    )
    expect(String(put?.[0] ?? '')).toBe('/api/v1/analyses/3/faces/1/label')
    expect(
      JSON.parse(String((put?.[1] as RequestInit | undefined)?.body)),
    ).toEqual({ person_id: 7, add_as_reference: true })
  })

  it('sends the selected category scope with the upload', async () => {
    const forms: FormData[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string, init?: RequestInit) => {
        const url = String(path)
        if (url === '/api/v1/settings') {
          return respond({
            match_threshold: 0.45,
            max_upload_mb: 10,
            max_faces: 50,
          })
        }
        if (url === '/api/v1/categories') {
          return respond({
            items: [
              {
                id: 2,
                key: 'football_player',
                name: 'ນັກກິລາບານເຕະ',
                person_count: 1,
              },
            ],
          })
        }
        if (url.startsWith('/api/v1/persons')) {
          return respond({
            items: [],
            total: 1,
            page: 1,
            page_size: 1,
          })
        }
        if (url === '/api/v1/analyses' && init?.method === 'POST') {
          forms.push(init.body as FormData)
          return respond(
            { ...analysis, category_used: 'football_player' },
            201,
          )
        }
        if (url.startsWith('/api/v1/analyses')) {
          return respond({ items: [], total: 0, page: 1, page_size: 100 })
        }
        return respond(null, 404)
      }),
    )
    const wrapper = await mountView()

    await wrapper.find('#analyze-scope').setValue('football_player')
    await upload(wrapper)

    expect(forms[0]?.get('category')).toBe('football_player')
    expect(wrapper.text()).toContain('ຂອບເຂດ: ນັກກິລາບານເຕະ')
  })

  it('loads a previous analysis from the history list', async () => {
    const summary = {
      id: 9,
      image_url: '/media/analyses/p.jpg',
      thumb_url: '/media/thumbs/p.jpg',
      original_filename: 'portrait.jpg',
      face_count: 1,
      category_used: null,
      created_at: '2026-12-10T10:00:00',
    }
    const fetchMock = vi.fn(async (path: string, init?: RequestInit) => {
      const url = String(path)
      if (url === '/api/v1/settings') {
        return respond({ match_threshold: 0.45, max_upload_mb: 10, max_faces: 50 })
      }
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/persons')) {
        return respond({ items: [], total: 3, page: 1, page_size: 1 })
      }
      if (url === '/api/v1/analyses/9' && init?.method === 'DELETE') {
        return respond(null, 204)
      }
      if (url === '/api/v1/analyses/9') {
        return respond({ ...analysis, id: 9, faces: [unknownFace] })
      }
      if (url.startsWith('/api/v1/analyses')) {
        return respond({ items: [summary], total: 1, page: 1, page_size: 100 })
      }
      return respond(null, 404)
    })
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = await mountView()

    expect(wrapper.findAll('.history .item')).toHaveLength(1)
    expect(wrapper.find('.history').text()).toContain('1 ໜ້າ')

    await wrapper.find('.history .item').trigger('click')
    await flushPromises()

    expect(wrapper.find('.result').exists()).toBe(true)
    expect(wrapper.text()).toContain('ບໍ່ຮູ້ຈັກ')
    expect(wrapper.find('.detail-link').exists()).toBe(false)

    await wrapper.find('.delete').trigger('click')
    expect(wrapper.find('.dialog').exists()).toBe(true)
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    const calls = fetchMock.mock.calls as unknown[][]
    const deletion = calls.find(
      (call) => (call[1] as RequestInit | undefined)?.method === 'DELETE',
    )
    expect(String(deletion?.[0] ?? '')).toBe('/api/v1/analyses/9')
    expect(wrapper.find('.result').exists()).toBe(false)
  })
})
