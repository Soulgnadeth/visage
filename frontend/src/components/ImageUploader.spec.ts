import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Analysis } from '../types'
import ImageUploader from './ImageUploader.vue'

const analysis: Analysis = {
  id: 3,
  image_url: '/media/analyses/a.jpg',
  thumb_url: '/media/thumbs/a.jpg',
  original_filename: 'portrait.jpg',
  face_count: 2,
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

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function makeFile(name: string, type: string): File {
  return new File([new Uint8Array([1, 2, 3])], name, { type })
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

function lastRequest(fetchMock: ReturnType<typeof vi.fn>) {
  const calls = fetchMock.mock.calls as unknown[][]
  const request = calls.at(-1) ?? []
  return {
    path: String(request[0] ?? ''),
    init: (request[1] ?? {}) as RequestInit,
  }
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('ImageUploader', () => {
  it('uploads the image and shows a loading state', async () => {
    let resolveResponse: (response: Response) => void = () => {}
    const fetchMock = vi.fn(
      () =>
        new Promise<Response>((resolve) => {
          resolveResponse = resolve
        }),
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(ImageUploader)

    await selectFile(wrapper, makeFile('portrait.jpg', 'image/jpeg'))
    expect(wrapper.text()).toContain('ເລືອກແລ້ວ: portrait.jpg')
    await wrapper.find('button.analyze').trigger('click')

    expect(wrapper.text()).toContain('ກຳລັງວິເຄາະຮູບ…')
    expect(wrapper.find('button.analyze').attributes('disabled')).toBeDefined()

    resolveResponse(respond(analysis, 201))
    await flushPromises()

    expect(wrapper.emitted('analyzed')?.[0]).toEqual([analysis])
    expect(wrapper.text()).not.toContain('ກຳລັງວິເຄາະຮູບ…')
    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/analyses')
    expect(request.init.method).toBe('POST')
    const form = request.init.body as FormData
    expect(form).toBeInstanceOf(FormData)
    const sent = form.get('image')
    expect(sent).toBeInstanceOf(File)
    expect((sent as File).name).toBe('portrait.jpg')
  })

  it('rejects a non-image file before uploading', async () => {
    const fetchMock = vi.fn(async () => respond(analysis))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(ImageUploader)

    await selectFile(wrapper, makeFile('notes.txt', 'text/plain'))

    expect(wrapper.text()).toContain('ຮອງຮັບສະເພາະຮູບ JPEG ແລະ PNG.')
    expect(wrapper.find('button.analyze').attributes('disabled')).toBeDefined()
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('rejects a file over the size limit before uploading', async () => {
    const fetchMock = vi.fn(async () => respond(analysis))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(ImageUploader, { props: { maxUploadMb: 10 } })
    const big = makeFile('huge.jpg', 'image/jpeg')
    Object.defineProperty(big, 'size', { value: 11 * 1024 * 1024 })

    await selectFile(wrapper, big)

    expect(wrapper.text()).toContain('ຮູບໃຫຍ່ເກີນຂີດຈຳກັດ 10 MB.')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('shows a clear message when the server rejects a corrupted image', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond(
          { error: { code: 'UNSUPPORTED_MEDIA', message: 'bad' } },
          415,
        ),
      ),
    )
    const wrapper = mount(ImageUploader)

    await selectFile(wrapper, makeFile('fake.jpg', 'image/jpeg'))
    await wrapper.find('button.analyze').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('ຮູບບໍ່ຮອງຮັບ ຫຼື ເສຍຫາຍ.')
    expect(wrapper.emitted('analyzed')).toBeUndefined()
  })

  it('accepts an image dropped on the zone', async () => {
    const wrapper = mount(ImageUploader)

    await wrapper.find('.dropzone').trigger('drop', {
      dataTransfer: { files: [makeFile('drop.png', 'image/png')] },
    })

    expect(wrapper.text()).toContain('ເລືອກແລ້ວ: drop.png')
  })
})
