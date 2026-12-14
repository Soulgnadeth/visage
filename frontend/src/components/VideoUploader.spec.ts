import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { VideoAnalysis } from '../types'
import VideoUploader from './VideoUploader.vue'

const analysis: VideoAnalysis = {
  id: 5,
  thumb_url: '/media/thumbs/va_x.jpg',
  original_filename: 'clip.mp4',
  duration_ms: 2000,
  category_used: null,
  created_at: '2026-12-11T10:00:00',
  video_url: '/media/videos/x.mp4',
  width: 160,
  height: 120,
  sampled_fps: 1,
  frames_analyzed: 2,
  model_name: 'fake_engine',
  threshold_used: 0.4,
  inference_ms: 12,
  people: [],
  frames: [],
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

async function selectFile(
  wrapper: ReturnType<typeof mount>,
  file: File,
): Promise<void> {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: [file],
    configurable: true,
  })
  await input.trigger('change')
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('VideoUploader', () => {
  it('rejects non-video files before uploading', async () => {
    const fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(VideoUploader)

    await selectFile(
      wrapper,
      new File(['x'], 'notes.txt', { type: 'text/plain' }),
    )
    expect(wrapper.text()).toContain('MP4')
    await wrapper.find('button.submit').trigger('click')

    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('uploads an mp4 and emits the analysis', async () => {
    const fetchMock = vi.fn(async () => respond(analysis))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(VideoUploader)

    await selectFile(
      wrapper,
      new File(['x'], 'clip.mp4', { type: 'video/mp4' }),
    )
    expect(wrapper.text()).toContain('clip.mp4')
    await wrapper.find('button.submit').trigger('click')
    await flushPromises()

    expect(fetchMock).toHaveBeenCalledWith(
      '/api/v1/video-analyses',
      expect.objectContaining({ method: 'POST' }),
    )
    expect(wrapper.emitted('analyzed')?.[0]?.[0]).toEqual(analysis)
  })

  it('shows the too-long message from the API', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond(
          { error: { code: 'VIDEO_TOO_LONG', message: 'too long' } },
          422,
        ),
      ),
    )
    const wrapper = mount(VideoUploader)

    await selectFile(
      wrapper,
      new File(['x'], 'clip.mp4', { type: 'video/mp4' }),
    )
    await wrapper.find('button.submit').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('ຍາວເກີນ')
    expect(wrapper.emitted('analyzed')).toBeUndefined()
  })
})
