import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import CameraConfigForm from './CameraConfigForm.vue'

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

describe('CameraConfigForm', () => {
  it('loads and saves the camera configuration', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config' && init?.method === 'PUT') {
          return respond({
            ip: '10.0.0.9',
            user: 'operator',
            password_set: true,
          })
        }
        if (url === '/api/v1/camera/config') {
          return respond({
            ip: '10.0.0.5',
            user: 'admin',
            password_set: false,
          })
        }
        return respond(null, 404)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(CameraConfigForm)
    await flushPromises()

    const inputs = wrapper.findAll('.camera-grid input')
    expect((inputs[0].element as HTMLInputElement).value).toBe('10.0.0.5')
    expect((inputs[1].element as HTMLInputElement).value).toBe('admin')
    expect(wrapper.text()).toContain('ຍັງບໍ່ມີລະຫັດຜ່ານ')

    await inputs[0].setValue('10.0.0.9')
    await inputs[1].setValue('operator')
    await inputs[2].setValue('new-secret')
    await wrapper.find('form.camera-form').trigger('submit')
    await flushPromises()

    const call = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/config' &&
        init?.method === 'PUT',
    )
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({
      ip: '10.0.0.9',
      user: 'operator',
      password: 'new-secret',
    })
    expect(wrapper.text()).toContain('ມີລະຫັດຜ່ານແລ້ວ')
  })

  it('shows the active-session error', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config' && init?.method === 'PUT') {
          return respond(
            {
              error: {
                code: 'SESSION_ACTIVE',
                message: 'ມີ session ກ້ອງກຳລັງເຮັດວຽກຢູ່ແລ້ວ.',
              },
            },
            409,
          )
        }
        return respond({
          ip: '10.0.0.5',
          user: 'admin',
          password_set: true,
        })
      }),
    )
    const wrapper = mount(CameraConfigForm)
    await flushPromises()

    const inputs = wrapper.findAll('.camera-grid input')
    await inputs[0].setValue('10.0.0.9')
    await wrapper.find('form.camera-form').trigger('submit')
    await flushPromises()

    expect(wrapper.text()).toContain(
      'ມີ session ກ້ອງກຳລັງເຮັດວຽກຢູ່ແລ້ວ.',
    )
  })
})
