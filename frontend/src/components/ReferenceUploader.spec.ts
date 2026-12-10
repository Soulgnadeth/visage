import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { ReferencesUploadResult } from '../types'
import ReferenceUploader from './ReferenceUploader.vue'

const mixedResult: ReferencesUploadResult = {
  accepted: [
    {
      filename: 'ada.png',
      id: 1,
      image_url: '/media/references/7/a.jpg',
      thumb_url: '/media/thumbs/r_a.jpg',
      created_at: '2026-12-10T10:00:00',
    },
  ],
  rejected: [
    {
      filename: 'group.png',
      code: 'MULTIPLE_FACES',
      message: 'backend detail',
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

function makeFile(name: string): File {
  return new File([new Uint8Array([1, 2, 3])], name, {
    type: 'image/jpeg',
  })
}

async function selectFiles(
  wrapper: ReturnType<typeof mount>,
  files: File[],
): Promise<void> {
  const input = wrapper.find('input[type="file"]')
  Object.defineProperty(input.element, 'files', {
    value: files,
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

describe('ReferenceUploader', () => {
  it('shows accepted and rejected files of a mixed batch', async () => {
    const fetchMock = vi.fn(async () => respond(mixedResult))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(ReferenceUploader, {
      props: { personId: 7 },
    })

    await selectFiles(wrapper, [makeFile('ada.png'), makeFile('group.png')])
    await wrapper.find('button.primary').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('✓ ada.png — ເພີ່ມແລ້ວ')
    expect(wrapper.text()).toContain(
      '✗ group.png — ຮູບມີຫຼາຍກວ່າໜຶ່ງໜ້າ.',
    )
    expect(wrapper.emitted('uploaded')?.[0]).toEqual([mixedResult])
    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/persons/7/references')
    expect(request.init.method).toBe('POST')
    expect(request.init.body).toBeInstanceOf(FormData)
  })

  it('does not emit when every file is rejected', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ accepted: [], rejected: mixedResult.rejected }),
      ),
    )
    const wrapper = mount(ReferenceUploader, {
      props: { personId: 7 },
    })

    await selectFiles(wrapper, [makeFile('group.png')])
    await wrapper.find('button.primary').trigger('click')
    await flushPromises()

    expect(wrapper.emitted('uploaded')).toBeUndefined()
    expect(wrapper.text()).toContain('✗ group.png')
    expect(wrapper.text()).toContain('ຮູບມີຫຼາຍກວ່າໜຶ່ງໜ້າ.')
  })

  it('rejects more than ten files before uploading', async () => {
    const fetchMock = vi.fn(async () => respond(mixedResult))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(ReferenceUploader, {
      props: { personId: 7 },
    })

    const files = Array.from({ length: 11 }, (_, index) =>
      makeFile(`photo-${index}.png`),
    )
    await selectFiles(wrapper, files)

    expect(wrapper.text()).toContain('ສູງສຸດ 10 ໄຟລ໌ຕໍ່ຄັ້ງ.')
    expect(wrapper.find('button.primary').attributes('disabled')).toBeDefined()
    expect(fetchMock).not.toHaveBeenCalled()
  })
})
