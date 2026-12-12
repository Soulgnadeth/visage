import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import CategoryManager from './CategoryManager.vue'

const CATEGORIES = {
  items: [
    {
      id: 1,
      key: 'artist',
      name: 'ສິລະປິນ',
      person_count: 2,
    },
    { id: 2, key: 'other', name: 'ອື່ນໆ', person_count: 0 },
  ],
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function stubApi(
  handler: (url: string, init?: RequestInit) => Response | null = () =>
    null,
) {
  const fetchMock = vi.fn(
    async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input)
      if (url === '/api/v1/categories' && !init?.method) {
        return respond(CATEGORIES)
      }
      return handler(url, init) ?? respond(CATEGORIES)
    },
  )
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

async function mountManager() {
  const wrapper = mount(CategoryManager, {
    global: { plugins: [createPinia()] },
  })
  await flushPromises()
  return wrapper
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('CategoryManager', () => {
  it('lists categories with person counts', async () => {
    stubApi()
    const wrapper = await mountManager()

    expect(wrapper.text()).toContain('ສິລະປິນ')
    expect(wrapper.text()).toContain('2 ຄົນ')
    expect(wrapper.text()).toContain('ອື່ນໆ')
  })

  it('creates a category', async () => {
    const fetchMock = stubApi((url, init) =>
      url === '/api/v1/categories' && init?.method === 'POST'
        ? respond(
            {
              id: 3,
              key: 'cat_music',
              name: 'Musician',
              person_count: 0,
            },
            201,
          )
        : null,
    )
    const wrapper = await mountManager()

    await wrapper.find('.add input').setValue('Musician')
    await wrapper.find('.add').trigger('submit')
    await flushPromises()

    const request = fetchMock.mock.calls.find(
      ([url, init]) =>
        String(url) === '/api/v1/categories' &&
        (init as RequestInit | undefined)?.method === 'POST',
    )
    expect(JSON.parse(String(request?.[1]?.body))).toEqual({
      name: 'Musician',
    })
  })

  it('deletes a category after confirmation', async () => {
    const fetchMock = stubApi((url, init) =>
      url === '/api/v1/categories/2' && init?.method === 'DELETE'
        ? respond(undefined, 204)
        : null,
    )
    const wrapper = await mountManager()

    await wrapper.findAll('.category .danger')[1]?.trigger('click')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    expect(
      fetchMock.mock.calls.some(
        ([url, init]) =>
          String(url) === '/api/v1/categories/2' &&
          (init as RequestInit | undefined)?.method === 'DELETE',
      ),
    ).toBe(true)
  })
})
