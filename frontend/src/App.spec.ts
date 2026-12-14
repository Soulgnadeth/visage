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
  '/analyze/new',
  '/video',
  '/video/new',
  '/video/5',
  '/camera',
  '/camera/new',
  '/camera/sessions/2',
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
          if (/^\/api\/v1\/video-analyses\/\d+$/.test(url)) {
            return respond({
              id: 5,
              thumb_url: null,
              original_filename: 'clip.mp4',
              duration_ms: 1000,
              category_used: null,
              created_at: '2026-12-11T10:00:00',
              video_url: '/media/videos/x.mp4',
              width: 160,
              height: 120,
              sampled_fps: 3,
              frames_analyzed: 0,
              model_name: 'buffalo_s',
              threshold_used: 0.4,
              inference_ms: 1,
              people: [],
              frames: [],
            })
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
          if (/^\/api\/v1\/camera\/sessions\/\d+$/.test(url)) {
            return respond({
              id: 2,
              name: 'Gate',
              source: 'reolink',
              category_used: null,
              status: 'stopped',
              started_at: '2026-12-12T10:00:00',
              ended_at: '2026-12-12T10:05:00',
              connected: false,
              people: [],
              unknown_current: 0,
              unknown_sightings: 0,
            })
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
      expect(wrapper.find('footer .license').exists()).toBe(true)
      expect(wrapper.text()).toContain('MIT License')
      expect(wrapper.find('footer a').attributes('href')).toBe('/LICENSE')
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

  it('shows the ethics notice on the About page', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ items: [], total: 0, page: 1, page_size: 20 }),
      ),
    )
    const router = createRouter({
      history: createMemoryHistory(),
      routes,
    })
    await router.push('/about')
    await router.isReady()
    const wrapper = mount(App, {
      global: { plugins: [router, createPinia()] },
    })
    await flushPromises()

    expect(wrapper.text()).toContain('ເພື່ອການສຶກສາເທົ່ານັ້ນ.')
    expect(wrapper.text()).toContain('ບໍ່ເຄີຍດຶງຮູບຈາກເວັບໄຊ')
    wrapper.unmount()
  })

  it('keeps the section nav link active on subpages', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/settings') {
          return respond({
            match_threshold: 0.4,
            max_upload_mb: 10,
            max_faces: 50,
          })
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (url.startsWith('/api/v1/video-analyses')) {
          return respond({
            id: 5,
            thumb_url: null,
            original_filename: 'clip.mp4',
            duration_ms: 1000,
            category_used: null,
            created_at: '2026-12-11T10:00:00',
            video_url: '/media/videos/x.mp4',
            width: 160,
            height: 120,
            sampled_fps: 3,
            frames_analyzed: 0,
            model_name: 'buffalo_s',
            threshold_used: 0.4,
            inference_ms: 1,
            people: [],
            frames: [],
          })
        }
        if (url === '/api/v1/camera/config') {
          return respond({
            ip: '10.0.0.5',
            user: 'admin',
            password_set: true,
          })
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions')) {
          return respond({
            id: 2,
            name: 'Gate',
            source: 'reolink',
            category_used: null,
            status: 'stopped',
            started_at: '2026-12-12T10:00:00',
            ended_at: '2026-12-12T10:05:00',
            connected: false,
            people: [],
            unknown_current: 0,
            unknown_sightings: 0,
          })
        }
        if (/^\/api\/v1\/analyses\/\d+$/.test(url)) {
          return respond(analysis)
        }
        if (url.startsWith('/api/v1/analyses')) {
          return respond({ items: [], total: 0, page: 1, page_size: 20 })
        }
        return respond({ items: [], total: 0, page: 1, page_size: 20 })
      }),
    )
    const cases: [string, number][] = [
      ['/analyze/new', 1],
      ['/analyses/3', 1],
      ['/video/new', 2],
      ['/video/5', 2],
      ['/camera/new', 3],
      ['/camera/sessions/2', 3],
    ]
    for (const [path, index] of cases) {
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
      const links = wrapper.findAll('nav a')
      expect(links[index]?.classes(), path).toContain('router-link-active')
      wrapper.unmount()
    }
  })
})
