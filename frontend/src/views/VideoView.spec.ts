import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type {
  VideoAnalysis,
  VideoAnalysisSummary,
  VideoPerson,
} from '../types'
import VideoView from './VideoView.vue'

const summary: VideoAnalysisSummary = {
  id: 5,
  thumb_url: '/media/thumbs/va_x.jpg',
  original_filename: 'clip.mp4',
  duration_ms: 2000,
  category_used: null,
  created_at: '2026-12-11T10:00:00',
}

const matched: VideoPerson = {
  person: { id: 7, name: 'Ada Lovelace', category: 'artist' },
  frames_seen: 2,
  best_similarity: 0.9,
  first_seen_ms: 0,
  last_seen_ms: 1000,
  crop_url: '/media/thumbs/v_x.jpg',
}

const unknown: VideoPerson = {
  person: null,
  frames_seen: 1,
  best_similarity: null,
  first_seen_ms: 0,
  last_seen_ms: 0,
  crop_url: '/media/thumbs/v_y.jpg',
}

const analysis: VideoAnalysis = {
  ...summary,
  video_url: '/media/videos/x.mp4',
  sampled_fps: 1,
  frames_analyzed: 2,
  model_name: 'fake_engine',
  threshold_used: 0.4,
  inference_ms: 12,
  people: [matched, unknown],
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
    routes: [{ path: '/video', component: VideoView }],
  })
  await router.push('/video')
  await router.isReady()
  const wrapper = mount(VideoView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return wrapper
}

async function uploadClip(wrapper: ReturnType<typeof mount>): Promise<void> {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: [new File(['x'], 'clip.mp4', { type: 'video/mp4' })],
    configurable: true,
  })
  await input.trigger('change')
  await wrapper.find('button.submit').trigger('click')
  await flushPromises()
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('VideoView', () => {
  it('plays the uploaded video and lists people with scores', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string, init?: RequestInit) => {
        const url = String(path)
        if (
          url === '/api/v1/video-analyses' &&
          init?.method === 'POST'
        ) {
          return respond(analysis)
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        return respond({ items: [summary], total: 1, page: 1, page_size: 10 })
      }),
    )
    const wrapper = await mountView()

    expect(wrapper.findAll('.item')).toHaveLength(1)

    await uploadClip(wrapper)

    expect(wrapper.find('video').attributes('src')).toBe(
      '/media/videos/x.mp4',
    )
    const people = wrapper.findAll('.person')
    expect(people).toHaveLength(2)
    expect(people[0]?.text()).toContain('Ada Lovelace')
    expect(people[0]?.text()).toContain('2/2 frame')
    expect(people[0]?.text()).toContain('90%')
    expect(people[0]?.text()).toContain('0.0 s – 1.0 s')
    expect(people[0]?.find('img').attributes('src')).toBe(
      '/media/thumbs/v_x.jpg',
    )
    expect(people[1]?.text()).toContain('ບໍ່ຮູ້ຈັກ')
    expect(people[1]?.text()).toContain('—')
    expect(people[1]?.classes()).toContain('unknown')
  })

  it('shows the no-faces state for an empty result', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string, init?: RequestInit) => {
        const url = String(path)
        if (url === '/api/v1/video-analyses' && init?.method === 'POST') {
          return respond({ ...analysis, people: [] })
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        return respond({ items: [], total: 0, page: 1, page_size: 10 })
      }),
    )
    const wrapper = await mountView()

    await uploadClip(wrapper)

    expect(wrapper.text()).toContain('ບໍ່ພົບໜ້າ')
    expect(wrapper.findAll('.person')).toHaveLength(0)
  })

  it('sends the selected category scope with the video', async () => {
    const forms: FormData[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string, init?: RequestInit) => {
        const url = String(path)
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
        if (
          url === '/api/v1/video-analyses' &&
          init?.method === 'POST'
        ) {
          forms.push(init.body as FormData)
          return respond({
            ...analysis,
            category_used: 'football_player',
          })
        }
        return respond({ items: [], total: 0, page: 1, page_size: 10 })
      }),
    )
    const wrapper = await mountView()

    await wrapper.find('#video-scope').setValue('football_player')
    await uploadClip(wrapper)

    expect(forms[0]?.get('category')).toBe('football_player')
    expect(wrapper.text()).toContain('ຂອບເຂດ: ນັກກິລາບານເຕະ')
  })

  it('deletes the opened video after confirmation', async () => {
    const calls: string[] = []
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string, init?: RequestInit) => {
        const url = String(path)
        calls.push(`${init?.method ?? 'GET'} ${url}`)
        if (url === '/api/v1/video-analyses/5' && init?.method === 'DELETE') {
          return respond(undefined, 204)
        }
        if (url === '/api/v1/video-analyses/5') {
          return respond(analysis)
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        return respond({ items: [summary], total: 1, page: 1, page_size: 10 })
      }),
    )
    const wrapper = await mountView()

    await wrapper.find('.item').trigger('click')
    await flushPromises()
    expect(wrapper.find('video').exists()).toBe(true)

    await wrapper.find('.delete').trigger('click')
    expect(wrapper.find('.dialog').exists()).toBe(true)

    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    expect(calls).toContain('DELETE /api/v1/video-analyses/5')
    expect(wrapper.find('video').exists()).toBe(false)
  })

  it('opens a previous video from the list', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (path: string) => {
        const url = String(path)
        if (url === '/api/v1/video-analyses/5') {
          return respond(analysis)
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        return respond({ items: [summary], total: 1, page: 1, page_size: 10 })
      }),
    )
    const wrapper = await mountView()

    await wrapper.find('.item').trigger('click')
    await flushPromises()

    expect(wrapper.find('video').attributes('src')).toBe(
      '/media/videos/x.mp4',
    )
  })
})
