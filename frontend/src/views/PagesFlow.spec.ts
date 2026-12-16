import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Analysis, VideoAnalysis, VideoFrame } from '../types'
import { routes } from '../router'
import AnalysisDetailView from './AnalysisDetailView.vue'
import AnalyzeListView from './AnalyzeListView.vue'
import AnalyzeNewView from './AnalyzeNewView.vue'
import CameraDetailView from './CameraDetailView.vue'
import CameraListView from './CameraListView.vue'
import CameraNewView from './CameraNewView.vue'
import VideoDetailView from './VideoDetailView.vue'
import VideoListView from './VideoListView.vue'
import VideoNewView from './VideoNewView.vue'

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

const frames: VideoFrame[] = [
  {
    time_ms: 0,
    boxes: [
      {
        x: 20,
        y: 0,
        w: 120,
        h: 120,
        person_id: 7,
        similarity: 0.9,
      },
    ],
  },
]

const video: VideoAnalysis = {
  id: 5,
  thumb_url: '/media/thumbs/va_x.jpg',
  original_filename: 'clip.mp4',
  duration_ms: 2000,
  category_used: null,
  created_at: '2026-12-11T10:00:00',
  video_url: '/media/videos/x.mp4',
  width: 160,
  height: 120,
  sampled_fps: 3,
  frames_analyzed: 1,
  model_name: 'fake_engine',
  threshold_used: 0.4,
  inference_ms: 12,
  people: [
    {
      person: { id: 7, name: 'Ada Lovelace', category: 'artist' },
      frames_seen: 1,
      best_similarity: 0.9,
      first_seen_ms: 0,
      last_seen_ms: 0,
      crop_url: '/media/thumbs/v_x.jpg',
    },
  ],
  frames,
}

const cameraSession = {
  id: 2,
  name: 'Gate',
  source: 'reolink',
  category_used: null,
  status: 'stopped',
  started_at: '2026-12-12T10:00:00',
  ended_at: '2026-12-12T10:05:00',
  connected: false,
  people: [
    {
      person_id: 7,
      name: 'Ada',
      first_seen: '2026-12-12T10:00:00',
      last_seen: '2026-12-12T10:00:00',
      sightings: 1,
      best_similarity: 0.9,
      crop_url: '/media/sessions/2/crop.jpg',
      frame_url: '/media/sessions/2/f_frame.jpg',
    },
  ],
  unknown_current: 0,
  unknown_sightings: 0,
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

const EMPTY_PAGE = { items: [], total: 0, page: 1, page_size: 20 }

async function mountAt(
  path: string,
  component: object,
): Promise<{ wrapper: ReturnType<typeof mount>; router: ReturnType<typeof createRouter> }> {
  const router = createRouter({
    history: createMemoryHistory(),
    routes,
  })
  await router.push(path)
  await router.isReady()
  const wrapper = mount(component, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return { wrapper, router }
}

async function chooseImage(wrapper: ReturnType<typeof mount>) {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: [
      new File([new Uint8Array([1])], 'photo.jpg', {
        type: 'image/jpeg',
      }),
    ],
    configurable: true,
  })
  await input.trigger('change')
  await wrapper.find('button.analyze').trigger('click')
  await flushPromises()
}

async function chooseVideo(wrapper: ReturnType<typeof mount>) {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: [
      new File(['x'], 'clip.mp4', { type: 'video/mp4' }),
    ],
    configurable: true,
  })
  await input.trigger('change')
  await wrapper.find('button.submit').trigger('click')
  await flushPromises()
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('three-page navigation', () => {
  it('searches and opens analyses from the list page', async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input)
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/analyses?')) {
        return respond({
          items: [
            {
              id: 3,
              thumb_url: '/media/thumbs/a.jpg',
              original_filename: 'portrait.jpg',
              face_count: 1,
              category_used: null,
              created_at: '2026-12-10T10:00:00',
            },
          ],
          total: 1,
          page: 1,
          page_size: 100,
        })
      }
      return respond(EMPTY_PAGE)
    })
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt('/analyze', AnalyzeListView)

    expect(wrapper.find('a.new-button').attributes('href')).toBe(
      '/analyze/new',
    )
    await wrapper.find('input[type="search"]').setValue('portrait')
    await wrapper.find('form.history-search').trigger('submit')
    await flushPromises()

    expect(
      fetchMock.mock.calls.some(
        ([url]) =>
          String(url) ===
          '/api/v1/analyses?page=1&page_size=100&query=portrait',
      ),
    ).toBe(true)
    expect(router.currentRoute.value.query.q).toBe('portrait')

    await wrapper.find('button.item').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/analyses/3')
    expect(router.currentRoute.value.query.q).toBe('portrait')
    wrapper.unmount()
  })

  it('navigates to the new analysis detail after upload', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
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
        if (url === '/api/v1/analyses' && init?.method === 'POST') {
          return respond(analysis, 201)
        }
        return respond(EMPTY_PAGE)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/analyze/new',
      AnalyzeNewView,
    )
    await chooseImage(wrapper)

    expect(router.currentRoute.value.path).toBe('/analyses/3')
    wrapper.unmount()
  })

  it('keeps the search query on the analysis back link', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(analysis)),
    )
    const { wrapper } = await mountAt(
      '/analyses/3?q=portrait',
      AnalysisDetailView,
    )

    expect(wrapper.find('a.back-link').attributes('href')).toBe(
      '/analyze?q=portrait',
    )
    wrapper.unmount()
  })

  it('searches and opens videos from the list page', async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input)
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/video-analyses?')) {
        return respond({
          items: [
            {
              id: 5,
              thumb_url: '/media/thumbs/va_x.jpg',
              original_filename: 'clip.mp4',
              duration_ms: 2000,
              category_used: null,
              created_at: '2026-12-11T10:00:00',
            },
          ],
          total: 1,
          page: 1,
          page_size: 10,
        })
      }
      return respond(EMPTY_PAGE)
    })
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt('/video', VideoListView)

    expect(wrapper.find('a.new-button').attributes('href')).toBe(
      '/video/new',
    )
    await wrapper.find('input[type="search"]').setValue('clip')
    await wrapper.find('form.history-search').trigger('submit')
    await flushPromises()
    expect(
      fetchMock.mock.calls.some(
        ([url]) =>
          String(url) ===
          '/api/v1/video-analyses?page=1&page_size=10&query=clip',
      ),
    ).toBe(true)

    await wrapper.find('button.item').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/video/5')
    expect(router.currentRoute.value.query.q).toBe('clip')
    wrapper.unmount()
  })

  it('navigates to the video detail with autoplay after upload', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (
          url === '/api/v1/video-analyses' &&
          init?.method === 'POST'
        ) {
          return respond(video, 201)
        }
        return respond(EMPTY_PAGE)
      }),
    )
    const { wrapper, router } = await mountAt('/video/new', VideoNewView)
    await chooseVideo(wrapper)

    expect(router.currentRoute.value.path).toBe('/video/5')
    expect(router.currentRoute.value.query.autoplay).toBe('1')
    wrapper.unmount()
  })

  it('shows video detail with overlay, autoplay, delete and back', async () => {
    const play = vi
      .spyOn(HTMLMediaElement.prototype, 'play')
      .mockResolvedValue(undefined)
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (
          url === '/api/v1/video-analyses/5' &&
          init?.method === 'DELETE'
        ) {
          return respond(undefined, 204)
        }
        if (url === '/api/v1/video-analyses/5') {
          return respond(video)
        }
        return respond(EMPTY_PAGE)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/video/5?autoplay=1&q=clip',
      VideoDetailView,
    )

    expect(wrapper.find('svg.video-overlay').exists()).toBe(true)
    expect(wrapper.find('svg.video-overlay rect').attributes('x')).toBe(
      '20',
    )
    expect(play).toHaveBeenCalled()
    const videoEl = wrapper.find('video').element as HTMLVideoElement
    expect(videoEl.muted).toBe(true)
    expect(wrapper.find('a.back-link').attributes('href')).toBe(
      '/video?q=clip',
    )

    await wrapper.find('button.delete').trigger('click')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/video')
    expect(router.currentRoute.value.query.q).toBe('clip')
    wrapper.unmount()
  })

  it('searches and opens camera sessions from the list page', async () => {
    const fetchMock = vi.fn(async (input: RequestInfo | URL) => {
      const url = String(input)
      if (url === '/api/v1/categories') {
        return respond({ items: [] })
      }
      if (url.startsWith('/api/v1/camera/sessions?')) {
        return respond({
          items: [
            {
              id: 2,
              name: 'Gate',
              source: 'reolink',
              category_used: null,
              status: 'stopped',
              started_at: '2026-12-12T10:00:00',
              ended_at: '2026-12-12T10:05:00',
              people_count: 1,
            },
          ],
          total: 1,
          page: 1,
          page_size: 50,
        })
      }
      return respond(EMPTY_PAGE)
    })
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt('/camera', CameraListView)

    expect(wrapper.find('a.new-button').attributes('href')).toBe(
      '/camera/new',
    )
    await wrapper.find('input[type="search"]').setValue('gate')
    await wrapper.find('form.history-search').trigger('submit')
    await flushPromises()
    expect(
      fetchMock.mock.calls.some(
        ([url]) =>
          String(url) ===
          '/api/v1/camera/sessions?page=1&page_size=50&query=gate',
      ),
    ).toBe(true)

    await wrapper.find('button.session-open').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/camera/sessions/2')
    expect(router.currentRoute.value.query.q).toBe('gate')
    wrapper.unmount()
  })

  it('starts a camera session and goes to its detail after stop', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond({
            ip: '10.0.0.5',
            user: 'admin',
            password_set: true,
          })
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (
          url === '/api/v1/camera/sessions' &&
          init?.method === 'POST'
        ) {
          return respond(
            {
              ...cameraSession,
              status: 'active',
              ended_at: null,
              connected: true,
              people: [],
            },
            201,
          )
        }
        if (
          url === '/api/v1/camera/sessions/2/stop' &&
          init?.method === 'POST'
        ) {
          return respond(cameraSession)
        }
        if (url === '/api/v1/camera/sessions/2') {
          return respond(cameraSession)
        }
        return respond(cameraSession)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/camera/new',
      CameraNewView,
    )

    await wrapper.find('#session-name').setValue('Gate')
    await wrapper.find('button.start').trigger('click')
    await flushPromises()
    expect(wrapper.find('img.live-video').exists()).toBe(true)
    const post = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/sessions' &&
        init?.method === 'POST',
    )
    expect(JSON.parse(String(post?.[1]?.body))).toEqual({
      name: 'Gate',
      category: null,
      source: 'reolink',
    })

    await wrapper.find('button.stop').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/camera/sessions/2')
    wrapper.unmount()
  })

  it('shows camera session detail with CSV, continue and back', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (
          url === '/api/v1/camera/sessions/2/continue' &&
          init?.method === 'POST'
        ) {
          return respond({
            ...cameraSession,
            status: 'active',
            ended_at: null,
          })
        }
        if (url === '/api/v1/camera/sessions/2') {
          return respond(cameraSession)
        }
        return respond(EMPTY_PAGE)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/camera/sessions/2?q=gate',
      CameraDetailView,
    )

    expect(wrapper.text()).toContain('Ada')
    expect(wrapper.find('a.export').attributes('href')).toBe(
      '/api/v1/camera/sessions/2/export.csv',
    )
    expect(wrapper.find('a.back-link').attributes('href')).toBe(
      '/camera?q=gate',
    )

    await wrapper.find('button.continue').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/camera/new')
    wrapper.unmount()
  })

  it('deletes a stopped camera session and returns to the list', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (
          url === '/api/v1/camera/sessions/2' &&
          init?.method === 'DELETE'
        ) {
          return respond(undefined, 204)
        }
        if (url === '/api/v1/camera/sessions/2') {
          return respond(cameraSession)
        }
        return respond(EMPTY_PAGE)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/camera/sessions/2?q=gate',
      CameraDetailView,
    )

    await wrapper.find('button.delete-session').trigger('click')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.path).toBe('/camera')
    expect(router.currentRoute.value.query.q).toBe('gate')
    wrapper.unmount()
  })

  it('starts a browser camera session with live overlay boxes', async () => {
    const stopTrack = vi.fn()
    const fakeStream = {
      getTracks: () => [{ stop: stopTrack }],
    } as unknown as MediaStream
    const getUserMedia = vi.fn(async () => fakeStream)
    Object.defineProperty(navigator, 'mediaDevices', {
      configurable: true,
      value: { getUserMedia },
    })
    vi.spyOn(HTMLMediaElement.prototype, 'play').mockResolvedValue(
      undefined,
    )
    vi.spyOn(HTMLVideoElement.prototype, 'readyState', 'get').mockReturnValue(
      4,
    )
    vi.spyOn(HTMLVideoElement.prototype, 'videoWidth', 'get').mockReturnValue(
      640,
    )
    vi.spyOn(HTMLVideoElement.prototype, 'videoHeight', 'get').mockReturnValue(
      480,
    )
    vi.spyOn(HTMLCanvasElement.prototype, 'getContext').mockReturnValue({
      drawImage: vi.fn(),
    } as unknown as CanvasRenderingContext2D)
    vi.spyOn(HTMLCanvasElement.prototype, 'toBlob').mockImplementation(
      (callback) => {
        callback(new Blob(['frame'], { type: 'image/jpeg' }))
      },
    )
    const activeBrowser = {
      ...cameraSession,
      id: 7,
      name: 'Laptop',
      source: 'browser',
      status: 'active',
      ended_at: null,
      connected: true,
      people: [],
    }
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond({ ip: '', user: '', password_set: false })
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (
          url === '/api/v1/camera/sessions' &&
          init?.method === 'POST'
        ) {
          return respond(activeBrowser, 201)
        }
        if (
          url === '/api/v1/camera/sessions/7/frame' &&
          init?.method === 'POST'
        ) {
          return respond({
            width: 640,
            height: 480,
            boxes: [
              {
                x: 10,
                y: 20,
                w: 100,
                h: 120,
                label: 'Ada · 90%',
                known: true,
              },
            ],
          })
        }
        if (
          url === '/api/v1/camera/sessions/7/stop' &&
          init?.method === 'POST'
        ) {
          return respond({ ...activeBrowser, status: 'stopped' })
        }
        if (url === '/api/v1/camera/sessions/7') {
          return respond(activeBrowser)
        }
        return respond(cameraSession)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountAt(
      '/camera/new',
      CameraNewView,
    )

    await wrapper.find('#camera-source').setValue('browser')
    expect(wrapper.find('.browser-hint').exists()).toBe(true)
    await wrapper.find('button.start').trigger('click')
    await flushPromises()
    await flushPromises()

    expect(getUserMedia).toHaveBeenCalledWith({
      video: true,
      audio: false,
    })
    const post = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/sessions' &&
        init?.method === 'POST',
    )
    expect(JSON.parse(String(post?.[1]?.body))).toEqual({
      name: null,
      category: null,
      source: 'browser',
    })
    expect(wrapper.find('video.live-video').exists()).toBe(true)
    expect(wrapper.find('img.live-video').exists()).toBe(false)
    expect(wrapper.find('.ptz').exists()).toBe(false)
    expect(wrapper.text()).toContain('ກ້ອງບຣາວເຊີ')
    expect(wrapper.find('svg.live-overlay').exists()).toBe(true)
    expect(wrapper.find('svg.live-overlay text').text()).toBe(
      'Ada · 90%',
    )

    await wrapper.find('button.stop').trigger('click')
    await flushPromises()
    expect(stopTrack).toHaveBeenCalled()
    expect(router.currentRoute.value.path).toBe('/camera/sessions/7')
    wrapper.unmount()
    Reflect.deleteProperty(navigator, 'mediaDevices')
  })
})
