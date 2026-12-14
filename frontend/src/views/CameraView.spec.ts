import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { CameraSession } from '../types'
import CameraView from './CameraView.vue'

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

const EMPTY_HISTORY = {
  items: [],
  total: 0,
  page: 1,
  page_size: 50,
}

const CAMERA_CONFIG = {
  ip: '10.0.0.5',
  user: 'admin',
  password_set: true,
}

function makeSession(
  overrides: Partial<CameraSession> = {},
): CameraSession {
  return {
    id: 1,
    name: 'Session #1',
    source: 'reolink',
    category_used: null,
    status: 'active',
    started_at: '2026-12-12T10:00:00',
    ended_at: null,
    connected: true,
    people: [],
    unknown_current: 0,
    unknown_sightings: 0,
    ...overrides,
  }
}

function mountCamera() {
  return mount(CameraView, {
    global: {
      plugins: [createPinia()],
      stubs: {
        RouterLink: {
          props: ['to'],
          template: '<a :href="to"><slot /></a>',
        },
      },
    },
  })
}

afterEach(() => {
  vi.unstubAllGlobals()
  vi.useRealTimers()
})

describe('camera view', () => {
  it('resumes an active session on mount', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        return respond(makeSession())
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()

    expect(wrapper.find('img.live-video').exists()).toBe(true)
    expect(wrapper.text()).toContain('ຢຸດ session')
    expect(wrapper.find('form.config-card').exists()).toBe(false)
    wrapper.unmount()
  })

  it('starts a session and shows live results', async () => {
    vi.useFakeTimers({ toFake: ['setInterval', 'clearInterval'] })
    const active = makeSession()
    const updated = makeSession({
      people: [
        {
          person_id: 7,
          name: 'Ada',
          first_seen: '2026-12-12T10:00:00',
          last_seen: '2026-12-12T10:01:00',
          sightings: 2,
          best_similarity: 0.9,
          crop_url: '/media/sessions/1/crop.jpg',
          frame_url: '/media/sessions/1/f_frame.jpg',
        },
      ],
      unknown_current: 1,
      unknown_sightings: 3,
    })
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (url === '/api/v1/camera/sessions' && init?.method === 'POST') {
          return respond(active, 201)
        }
        if (url === '/api/v1/camera/sessions/1') {
          return respond(updated)
        }
        return respond(undefined, 204)
      }),
    )

    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('button.start').trigger('click')
    await flushPromises()

    expect(wrapper.find('img.live-video').exists()).toBe(true)

    vi.advanceTimersByTime(2000)
    await flushPromises()

    expect(wrapper.text()).toContain('Ada')
    expect(wrapper.text()).toContain('ບໍ່ຮູ້ຈັກ')
    expect(wrapper.text()).toContain('3')
    expect(wrapper.find('img.crop').attributes('src')).toBe(
      '/media/sessions/1/crop.jpg',
    )
    const cropLink = wrapper.find('a.crop-link')
    expect(cropLink.attributes('href')).toBe(
      '/media/sessions/1/f_frame.jpg',
    )
    expect(cropLink.attributes('target')).toBe('_blank')
    expect(cropLink.attributes('rel')).toBe('noopener noreferrer')
    wrapper.unmount()
  })

  it('stops the session and hides the video', async () => {
    const active = makeSession()
    const stopped = makeSession({
      status: 'stopped',
      ended_at: '2026-12-12T10:05:00',
    })
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(active)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (
          url === '/api/v1/camera/sessions/1/stop' &&
          init?.method === 'POST'
        ) {
          return respond(stopped)
        }
        return respond(active)
      }),
    )

    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('button.stop').trigger('click')
    await flushPromises()

    expect(wrapper.find('img.live-video').exists()).toBe(false)
    expect(wrapper.text()).toContain('ເລີ່ມ session')
    wrapper.unmount()
  })

  it('sends PTZ start on hold and stop on release', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(makeSession())
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (url === '/api/v1/camera/ptz' && init?.method === 'POST') {
          return respond(undefined, 204)
        }
        return respond(makeSession())
      },
    )
    vi.stubGlobal('fetch', fetchMock)

    const wrapper = mountCamera()
    await flushPromises()

    const right = wrapper.find('button[data-dir="right"]')
    await right.trigger('pointerdown')
    await flushPromises()
    expect(right.classes()).toContain('active')
    const firstCall = fetchMock.mock.calls.find(
      ([url]) => String(url) === '/api/v1/camera/ptz',
    )
    expect(firstCall).toBeDefined()
    expect(JSON.parse(String(firstCall?.[1]?.body))).toEqual({
      direction: 'right',
      action: 'start',
    })

    await right.trigger('pointerup')
    await flushPromises()
    expect(right.classes()).not.toContain('active')
    const ptzCalls = fetchMock.mock.calls.filter(
      ([url]) => String(url) === '/api/v1/camera/ptz',
    )
    expect(ptzCalls).toHaveLength(2)
    expect(JSON.parse(String(ptzCalls[1]?.[1]?.body))).toEqual({
      direction: 'right',
      action: 'stop',
    })
    wrapper.unmount()
  })

  it('shows a Lao error when the camera is unavailable', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        return respond(
          {
            error: {
              code: 'CAMERA_UNAVAILABLE',
              message: 'ບໍ່ສາມາດເຊື່ອມຕໍ່ກັບກ້ອງໄດ້.',
            },
          },
          503,
        )
      }),
    )

    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('button.start').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain(
      'ບໍ່ສາມາດເຊື່ອມຕໍ່ກັບກ້ອງໄດ້.',
    )
    expect(wrapper.find('img.live-video').exists()).toBe(false)
  })

  it('sends the session name when starting', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (
          url === '/api/v1/camera/sessions' &&
          init?.method === 'POST'
        ) {
          return respond(makeSession({ name: 'Entrance' }), 201)
        }
        return respond(makeSession())
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('#session-name').setValue('Entrance')
    await wrapper.find('button.start').trigger('click')
    await flushPromises()

    const call = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/sessions' &&
        init?.method === 'POST',
    )
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({
      name: 'Entrance',
      category: null,
      source: 'reolink',
    })
    expect(wrapper.text()).toContain('Entrance')
    wrapper.unmount()
  })

  it('sends the selected category scope when starting', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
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
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (
          url === '/api/v1/camera/sessions' &&
          init?.method === 'POST'
        ) {
          return respond(
            makeSession({ category_used: 'football_player' }),
            201,
          )
        }
        return respond(makeSession())
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()

    await wrapper.find('#camera-scope').setValue('football_player')
    await wrapper.find('button.start').trigger('click')
    await flushPromises()

    const call = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/sessions' &&
        init?.method === 'POST',
    )
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({
      name: null,
      category: 'football_player',
      source: 'reolink',
    })
    expect(wrapper.text()).toContain('ຂອບເຂດ: ນັກກິລາບານເຕະ')
    wrapper.unmount()
  })

  it('shows history with continue and CSV actions', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond({
            items: [
              {
                id: 2,
                name: 'Gate',
                status: 'stopped',
                started_at: '2026-12-12T10:00:00',
                ended_at: '2026-12-12T10:05:00',
                people_count: 3,
              },
            ],
            total: 1,
            page: 1,
            page_size: 50,
          })
        }
        return respond(
          makeSession({ id: 2, name: 'Gate', status: 'stopped' }),
        )
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()

    expect(wrapper.text()).toContain('Gate')
    expect(wrapper.text()).toContain('3 ຄົນ')
    expect(wrapper.find('a.export').attributes('href')).toBe(
      '/api/v1/camera/sessions/2/export.csv',
    )
    expect(wrapper.find('button.continue').exists()).toBe(true)
  })

  it('continues a stopped session', async () => {
    const resumed = makeSession({ id: 2, name: 'Gate' })
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond({
            items: [
              {
                id: 2,
                name: 'Gate',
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
        if (
          url === '/api/v1/camera/sessions/2/continue' &&
          init?.method === 'POST'
        ) {
          return respond(resumed)
        }
        return respond(resumed)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('button.continue').trigger('click')
    await flushPromises()

    expect(
      fetchMock.mock.calls.some(
        ([url]) =>
          String(url) === '/api/v1/camera/sessions/2/continue',
      ),
    ).toBe(true)
    expect(wrapper.find('img.live-video').exists()).toBe(true)
    expect(wrapper.text()).toContain('Gate')
    wrapper.unmount()
  })

  it('requests a fresh stream after stop and continue', async () => {
    const active = makeSession()
    const stopped = makeSession({
      status: 'stopped',
      ended_at: '2026-12-12T10:05:00',
    })
    let current = active
    const history = {
      items: [
        {
          id: 1,
          name: 'Session #1',
          status: 'stopped',
          started_at: '2026-12-12T10:00:00',
          ended_at: '2026-12-12T10:05:00',
          people_count: 0,
        },
      ],
      total: 1,
      page: 1,
      page_size: 50,
    }
    vi.stubGlobal(
      'fetch',
      vi.fn(
        async (input: RequestInfo | URL, init?: RequestInit) => {
          const url = String(input)
          if (url === '/api/v1/camera/config') {
            return respond(CAMERA_CONFIG)
          }
          if (url === '/api/v1/camera/status') {
            return respond(null)
          }
          if (
            url === '/api/v1/camera/sessions' &&
            init?.method === 'POST'
          ) {
            return respond(active, 201)
          }
          if (
            url === '/api/v1/camera/sessions/1/stop' &&
            init?.method === 'POST'
          ) {
            current = stopped
            return respond(stopped)
          }
          if (
            url === '/api/v1/camera/sessions/1/continue' &&
            init?.method === 'POST'
          ) {
            current = active
            return respond(active)
          }
          if (url.startsWith('/api/v1/camera/sessions?')) {
            return respond(history)
          }
          if (url === '/api/v1/camera/sessions/1') {
            return respond(current)
          }
          return respond(EMPTY_HISTORY)
        },
      ),
    )
    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('button.start').trigger('click')
    await flushPromises()
    const first = wrapper.find('img.live-video').attributes('src')

    await wrapper.find('button.stop').trigger('click')
    await flushPromises()
    expect(wrapper.find('img.live-video').exists()).toBe(false)

    await wrapper.find('button.continue').trigger('click')
    await flushPromises()
    const second = wrapper.find('img.live-video').attributes('src')
    expect(second).not.toBe(first)
    expect(second).toContain('session=1')
    wrapper.unmount()
  })

  it('opens a past session detail with its people', async () => {
    const stopped = makeSession({
      id: 2,
      name: 'Gate',
      status: 'stopped',
      ended_at: '2026-12-12T10:05:00',
      people: [
        {
          person_id: 7,
          name: 'Ada',
          first_seen: '2026-12-12T10:00:00',
          last_seen: '2026-12-12T10:04:00',
          sightings: 4,
          best_similarity: 0.8,
          crop_url: '/media/sessions/2/crop.jpg',
          frame_url: '/media/sessions/2/f_frame.jpg',
        },
      ],
    })
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond({
            items: [
              {
                id: 2,
                name: 'Gate',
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
        if (url === '/api/v1/camera/sessions/2') {
          return respond(stopped)
        }
        return respond(stopped)
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()
    await wrapper.find('.session-open').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('Ada')
    expect(wrapper.find('img.crop').attributes('src')).toBe(
      '/media/sessions/2/crop.jpg',
    )
    const cropLink = wrapper.find('a.crop-link')
    expect(cropLink.attributes('href')).toBe(
      '/media/sessions/2/f_frame.jpg',
    )
    expect(cropLink.attributes('target')).toBe('_blank')
    expect(wrapper.text()).toContain('ດາວໂຫຼດ CSV')
  })

  it('moves PTZ with arrow keys and highlights the button', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(makeSession())
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (url === '/api/v1/camera/ptz' && init?.method === 'POST') {
          return respond(undefined, 204)
        }
        return respond(makeSession())
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()

    window.dispatchEvent(new KeyboardEvent('keydown', {
      key: 'ArrowRight',
    }))
    await flushPromises()
    expect(wrapper.find('button[data-dir="right"]').classes()).toContain(
      'active',
    )
    const startCall = fetchMock.mock.calls.find(
      ([url]) => String(url) === '/api/v1/camera/ptz',
    )
    expect(JSON.parse(String(startCall?.[1]?.body))).toEqual({
      direction: 'right',
      action: 'start',
    })

    window.dispatchEvent(new KeyboardEvent('keyup', {
      key: 'ArrowRight',
    }))
    await flushPromises()
    expect(wrapper.find('button[data-dir="right"]').classes()).not.toContain(
      'active',
    )
    const ptzCalls = fetchMock.mock.calls.filter(
      ([url]) => String(url) === '/api/v1/camera/ptz',
    )
    expect(ptzCalls).toHaveLength(2)
    expect(JSON.parse(String(ptzCalls[1]?.[1]?.body))).toEqual({
      direction: 'right',
      action: 'stop',
    })
    wrapper.unmount()
  })

  it('ignores arrow keys while typing in an input', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(makeSession())
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        return respond(makeSession())
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()

    const input = document.createElement('input')
    document.body.appendChild(input)
    input.dispatchEvent(new KeyboardEvent('keydown', {
      key: 'ArrowLeft',
      bubbles: true,
    }))
    await flushPromises()

    expect(
      fetchMock.mock.calls.some(
        ([url]) => String(url) === '/api/v1/camera/ptz',
      ),
    ).toBe(false)
    input.remove()
    wrapper.unmount()
  })

  it('deletes a stopped session after confirmation', async () => {
    let deleted = false
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (
          url === '/api/v1/camera/sessions/2' &&
          init?.method === 'DELETE'
        ) {
          deleted = true
          return respond(undefined, 204)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(
            deleted
              ? EMPTY_HISTORY
              : {
                  items: [
                    {
                      id: 2,
                      name: 'Gate',
                      status: 'stopped',
                      started_at: '2026-12-12T10:00:00',
                      ended_at: '2026-12-12T10:05:00',
                      people_count: 1,
                    },
                  ],
                  total: 1,
                  page: 1,
                  page_size: 50,
                },
          )
        }
        return respond(EMPTY_HISTORY)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()
    expect(wrapper.text()).toContain('Gate')

    await wrapper.find('button.delete-session').trigger('click')
    expect(wrapper.find('.dialog').exists()).toBe(true)
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    expect(
      fetchMock.mock.calls.some(
        ([url, init]) =>
          String(url) === '/api/v1/camera/sessions/2' &&
          init?.method === 'DELETE',
      ),
    ).toBe(true)
    expect(wrapper.text()).not.toContain('Gate')
  })

  it('keeps the session when deletion is cancelled', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (init?.method === 'DELETE') {
          return respond(undefined, 204)
        }
      if (url.startsWith('/api/v1/camera/sessions?')) {
        return respond({
          items: [
            {
              id: 2,
              name: 'Gate',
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
      return respond(EMPTY_HISTORY)
    })
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()

    await wrapper.find('button.delete-session').trigger('click')
    await wrapper.find('.dialog .secondary').trigger('click')
    await flushPromises()

    expect(wrapper.find('.dialog').exists()).toBe(false)
    expect(
      fetchMock.mock.calls.some(
        ([, init]) => init?.method === 'DELETE',
      ),
    ).toBe(false)
    expect(wrapper.text()).toContain('Gate')
  })

  it('does not offer delete for an active session', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(makeSession())
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond({
            items: [
              {
                id: 1,
                name: 'Session #1',
                status: 'active',
                started_at: '2026-12-12T10:00:00',
                ended_at: null,
                people_count: 0,
              },
            ],
            total: 1,
            page: 1,
            page_size: 50,
          })
        }
        return respond(makeSession())
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()

    expect(wrapper.find('button.delete-session').exists()).toBe(false)
    wrapper.unmount()
  })

  it('disables start until IP and user are set', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond({
            ip: '',
            user: '',
            password_set: false,
          })
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        return respond(EMPTY_HISTORY)
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()

    const start = wrapper.find('button.start')
    expect(start.attributes('disabled')).toBeDefined()
    expect(wrapper.text()).toContain('ຍັງບໍ່ໄດ້ຕັ້ງຄ່າກ້ອງ.')
    expect(wrapper.find('a.edit-config').attributes('href')).toBe(
      '/settings#camera',
    )
  })

  it('starts a webcam session without Reolink config and hides PTZ', async () => {
    const fetchMock = vi.fn(
      async (input: RequestInfo | URL, init?: RequestInit) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond({ ip: '', user: '', password_set: false })
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url === '/api/v1/categories') {
          return respond({ items: [] })
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond(EMPTY_HISTORY)
        }
        if (
          url === '/api/v1/camera/sessions' &&
          init?.method === 'POST'
        ) {
          return respond(
            makeSession({ source: 'webcam', name: 'Desk' }),
            201,
          )
        }
        if (url === '/api/v1/camera/ptz') {
          return respond(undefined, 204)
        }
        return respond(makeSession({ source: 'webcam' }))
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mountCamera()
    await flushPromises()

    expect(wrapper.find('button.start').attributes('disabled')).toBeDefined()
    expect(wrapper.find('a.edit-config').exists()).toBe(true)

    await wrapper.find('#camera-source').setValue('webcam')
    await flushPromises()
    expect(wrapper.find('.config-summary').exists()).toBe(false)
    expect(wrapper.find('button.start').attributes('disabled')).toBeUndefined()

    await wrapper.find('button.start').trigger('click')
    await flushPromises()

    const call = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/camera/sessions' &&
        init?.method === 'POST',
    )
    expect(JSON.parse(String(call?.[1]?.body))).toEqual({
      name: null,
      category: null,
      source: 'webcam',
    })
    expect(wrapper.find('img.live-video').exists()).toBe(true)
    expect(wrapper.find('.ptz').exists()).toBe(false)
    expect(wrapper.text()).toContain('ແຫຼ່ງ: ກ້ອງຄອມພິວເຕີ')

    window.dispatchEvent(new KeyboardEvent('keydown', { key: 'ArrowRight' }))
    await flushPromises()
    expect(
      fetchMock.mock.calls.map(([url]) => String(url)),
    ).not.toContain('/api/v1/camera/ptz')
    wrapper.unmount()
  })

  it('shows the source in history and session detail', async () => {
    const historyItem = {
      id: 2,
      name: 'Desk',
      source: 'webcam',
      status: 'stopped',
      started_at: '2026-12-12T10:00:00',
      ended_at: '2026-12-12T10:05:00',
      people_count: 1,
    }
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const url = String(input)
        if (url === '/api/v1/camera/config') {
          return respond(CAMERA_CONFIG)
        }
        if (url === '/api/v1/camera/status') {
          return respond(null)
        }
        if (url.startsWith('/api/v1/camera/sessions?')) {
          return respond({
            items: [historyItem],
            total: 1,
            page: 1,
            page_size: 50,
          })
        }
        return respond(
          makeSession({
            id: 2,
            name: 'Desk',
            source: 'webcam',
            status: 'stopped',
            ended_at: '2026-12-12T10:05:00',
          }),
        )
      }),
    )
    const wrapper = mountCamera()
    await flushPromises()

    expect(wrapper.find('.session-meta').text()).toContain(
      'ແຫຼ່ງ: ກ້ອງຄອມພິວເຕີ',
    )

    await wrapper.find('.session-open').trigger('click')
    await flushPromises()

    expect(wrapper.find('.history-detail .session-meta').text()).toContain(
      'ແຫຼ່ງ: ກ້ອງຄອມພິວເຕີ',
    )
  })
})
