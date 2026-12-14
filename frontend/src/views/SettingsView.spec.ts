import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import SettingsView from './SettingsView.vue'

const settings = {
  match_threshold: 0.45,
  max_upload_mb: 10,
  max_faces: 50,
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function stubApi() {
  const fetchMock = vi.fn(async (path: string, init?: RequestInit) => {
    const url = String(path)
    if (url === '/api/v1/settings' && init?.method === 'PUT') {
      return respond(settings)
    }
    if (url === '/api/v1/settings') {
      return respond(settings)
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
    return respond(null, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

function lastRequest(fetchMock: ReturnType<typeof vi.fn>) {
  const calls = fetchMock.mock.calls as unknown[][]
  const request = calls.at(-1) ?? []
  return {
    path: String(request[0] ?? ''),
    init: (request[1] ?? {}) as RequestInit,
  }
}

async function mountView() {
  const wrapper = mount(SettingsView, {
    global: { plugins: [createPinia()] },
  })
  await flushPromises()
  return wrapper
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('SettingsView', () => {
  it('shows the current threshold and the trade-off explanation', async () => {
    stubApi()
    const wrapper = await mountView()

    const number = wrapper.find('input.number')
    expect((number.element as HTMLInputElement).value).toBe('0.45')
    expect(wrapper.text()).toContain('ຄ່າຕ່ຳຈະຕັ້ງຊື່ຫຼາຍຂຶ້ນ')
    expect(wrapper.text()).toContain('ການວິເຄາະເກົ່າຮັກສາ')
  })

  it('rejects a threshold outside 0..1 without saving', async () => {
    const fetchMock = stubApi()
    const wrapper = await mountView()

    await wrapper.find('input.number').setValue('1.5')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.text()).toContain(
      'ໃສ່ Threshold ລະຫວ່າງ 0.00 ຫາ 1.00.',
    )
    expect(
      (fetchMock.mock.calls as unknown[][]).some(
        (call) => (call[1] as RequestInit | undefined)?.method === 'PUT',
      ),
    ).toBe(false)
  })

  it('rejects an empty threshold without saving', async () => {
    const fetchMock = stubApi()
    const wrapper = await mountView()

    await wrapper.find('input.number').setValue('')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.text()).toContain(
      'ໃສ່ Threshold ລະຫວ່າງ 0.00 ຫາ 1.00.',
    )
    expect(
      (fetchMock.mock.calls as unknown[][]).some(
        (call) => (call[1] as RequestInit | undefined)?.method === 'PUT',
      ),
    ).toBe(false)
  })

  it('saves a valid threshold', async () => {
    const fetchMock = stubApi()
    const wrapper = await mountView()

    await wrapper.find('input.number').setValue('0.6')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/settings')
    expect(request.init.method).toBe('PUT')
    expect(JSON.parse(String(request.init.body))).toEqual({
      match_threshold: 0.6,
    })
  })

  it('lists the fixed limits', async () => {
    stubApi()
    const wrapper = await mountView()

    expect(wrapper.text()).toContain('10 MB')
    expect(wrapper.text()).toContain('50 (ຄົງທີ່ໃນເວີຊັນນີ້)')
  })

  it('shows the camera configuration section', async () => {
    stubApi()
    const wrapper = await mountView()

    expect(wrapper.find('#camera').exists()).toBe(true)
    expect(wrapper.text()).toContain('ການຕັ້ງຄ່າກ້ອງ')
    expect(
      (wrapper.find('#camera input').element as HTMLInputElement).value,
    ).toBe('10.0.0.5')
  })
})
