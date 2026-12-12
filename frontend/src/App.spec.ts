import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Analysis, PersonDetail } from './types'
import App from './App.vue'
import { routes } from './router'

const person: PersonDetail = {
  id: 7,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 0,
  thumb_url: null,
  created_at: '2026-12-10T10:00:00',
  notes: null,
  references: [],
}

const analysis: Analysis = {
  id: 3,
  image_url: '/media/analyses/a.jpg',
  thumb_url: '/media/thumbs/a.jpg',
  original_filename: 'group.jpg',
  face_count: 1,
  category_used: null,
  faces_skipped: 0,
  width: 800,
  height: 600,
  model_name: 'buffalo_s',
  threshold_used: 0.45,
  inference_ms: 120,
  created_at: '2026-12-10T10:00:00',
  faces: [
    {
      id: 1,
      bbox: { x: 100, y: 50, w: 200, h: 100 },
      det_score: 0.9,
      person: null,
      similarity: null,
      label_status: 'auto_unknown',
    },
  ],
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

afterEach(() => {
  vi.unstubAllGlobals()
})

const PATHS = [
  '/',
  '/about',
  '/analyze',
  '/video',
  '/camera',
  '/people',
  '/people/7',
  '/analyses/3',
  '/settings',
]

describe('app layout', () => {
  for (const path of PATHS) {
    it(`renders a placeholder at ${path}`, async () => {
      vi.stubGlobal(
        'fetch',
        vi.fn(async (path: string) => {
          const url = String(path)
          if (/^\/api\/v1\/persons\/\d+/.test(url)) {
            return respond(person)
          }
          if (url.startsWith('/api/v1/persons')) {
            return respond({ items: [], total: 0, page: 1, page_size: 20 })
          }
          if (url.startsWith('/api/v1/video-analyses')) {
            return respond({ items: [], total: 0, page: 1, page_size: 10 })
          }
          if (url === '/api/v1/camera/config') {
            return respond({
              ip: '10.0.0.5',
              user: 'admin',
              password_set: true,
            })
          }
          if (url === '/api/v1/categories') {
            return respond({
              items: [
                {
                  id: 1,
                  key: 'artist',
                  name: 'ສິລະປິນ',
                  person_count: 0,
                },
              ],
            })
          }
          if (url === '/api/v1/camera/status') {
            return respond(null)
          }
          if (url.startsWith('/api/v1/camera/sessions')) {
            return respond({
              items: [],
              total: 0,
              page: 1,
              page_size: 50,
            })
          }
          if (/^\/api\/v1\/analyses\/\d+$/.test(url)) {
            return respond(analysis)
          }
          if (url.startsWith('/api/v1/analyses')) {
            return respond({ items: [], total: 0, page: 1, page_size: 20 })
          }
          if (url === '/api/v1/settings') {
            return respond({
              match_threshold: 0.45,
              max_upload_mb: 10,
              max_faces: 50,
            })
          }
          return respond(person)
        }),
      )
      const router = createRouter({
        history: createMemoryHistory(),
        routes,
      })
      await router.push(path)
      await router.isReady()

      const wrapper = mount(App, {
        global: { plugins: [router, createPinia()] },
      })
      await flushPromises()

      expect(wrapper.find('h1').exists()).toBe(true)
      expect(wrapper.findAll('nav a')).toHaveLength(7)
      expect(wrapper.text()).toContain('ເພື່ອການສຶກສາເທົ່ານັ້ນ.')
      expect(wrapper.text()).toContain('ບໍ່ເຄີຍດຶງຮູບຈາກເວັບໄຊ')
    })
  }

  it('highlights only the current nav link', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond({ items: [], total: 0, page: 1, page_size: 20 })),
    )
    const router = createRouter({
      history: createMemoryHistory(),
      routes,
    })
    await router.push('/analyze')
    await router.isReady()

    const wrapper = mount(App, {
      global: { plugins: [router, createPinia()] },
    })
    await flushPromises()

    const links = wrapper.findAll('nav a')
    const homeLink = links[0]
    const analyzeLink = links[1]
    expect(homeLink?.classes()).not.toContain('router-link-active')
    expect(analyzeLink?.classes()).toContain('router-link-active')
  })
})
