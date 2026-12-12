import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { createMemoryHistory, createRouter } from 'vue-router'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { PersonDetail } from '../types'
import PersonDetailView from './PersonDetailView.vue'

const CATEGORIES = {
  items: [
    { id: 1, key: 'artist', name: 'ສິລະປິນ', person_count: 0 },
    {
      id: 2,
      key: 'football_player',
      name: 'ນັກກິລາບານເຕະ',
      person_count: 0,
    },
    { id: 3, key: 'other', name: 'ອື່ນໆ', person_count: 0 },
  ],
}

const person: PersonDetail = {
  id: 7,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 2,
  thumb_url: '/media/thumbs/r_2.jpg',
  created_at: '2026-12-10T10:00:00',
  notes: 'Mathematician',
  references: [
    {
      id: 1,
      image_url: '/media/references/7/a.jpg',
      thumb_url: '/media/thumbs/r_a.jpg',
      created_at: '2026-12-10T10:00:00',
    },
    {
      id: 2,
      image_url: '/media/references/7/b.jpg',
      thumb_url: '/media/thumbs/r_b.jpg',
      created_at: '2026-12-10T10:01:00',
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

async function mountView(id = '7') {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      {
        path: '/people',
        component: { template: '<div>People list</div>' },
      },
      { path: '/people/:id', component: PersonDetailView },
    ],
  })
  await router.push(`/people/${id}`)
  await router.isReady()
  const wrapper = mount(PersonDetailView, {
    global: { plugins: [createPinia(), router] },
  })
  await flushPromises()
  return { wrapper, router }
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

describe('PersonDetailView', () => {
  it('shows the name, category, notes and reference thumbnails', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) =>
        String(input) === '/api/v1/categories'
          ? respond(CATEGORIES)
          : respond(person),
      ),
    )

    const { wrapper } = await mountView()

    expect(wrapper.text()).toContain('Ada Lovelace')
    expect(wrapper.text()).toContain('ສິລະປິນ')
    expect(wrapper.text()).toContain('Mathematician')
    expect(wrapper.text()).toContain('2 ຮູບອ້າງອິງ')
    const thumbnails = wrapper.findAll('img.thumb')
    expect(thumbnails).toHaveLength(2)
    expect(thumbnails[0]?.attributes('src')).toBe('/media/thumbs/r_a.jpg')
    expect(thumbnails[1]?.attributes('src')).toBe('/media/thumbs/r_b.jpg')
  })

  it('shows an empty state without references', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ ...person, reference_count: 0, references: [] }),
      ),
    )

    const { wrapper } = await mountView()

    expect(wrapper.text()).toContain('ຍັງບໍ່ມີຮູບອ້າງອິງ')
    expect(wrapper.findAll('img.thumb')).toHaveLength(0)
  })

  it('recommends 3–5 varied photos near the reference section', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(person)),
    )

    const { wrapper } = await mountView()

    const hint = wrapper.find('p.hint')
    expect(hint.exists()).toBe(true)
    expect(hint.text()).toContain('3–5 ຮູບທີ່ຫຼາກຫຼາຍ')
  })

  it('opens the edit form prefilled with the current values', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => respond(person)),
    )
    const { wrapper } = await mountView()

    await wrapper.find('button.button').trigger('click')

    const name = wrapper.find('input[name="name"]')
    expect((name.element as HTMLInputElement).value).toBe('Ada Lovelace')
    expect(wrapper.text()).toContain('ແກ້ໄຂບຸກຄົນ')
  })

  it('cancel closes the delete dialog without deleting', async () => {
    const fetchMock = vi.fn(async () => respond(person))
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper } = await mountView()

    await wrapper.find('button.button.danger').trigger('click')
    expect(wrapper.text()).toContain('ລຶບບຸກຄົນ?')
    await wrapper.find('.dialog .secondary').trigger('click')
    await flushPromises()

    expect(wrapper.text()).not.toContain('ລຶບບຸກຄົນ?')
    expect(wrapper.text()).toContain('Ada Lovelace')
    const calls = fetchMock.mock.calls as unknown[][]
    expect(
      calls.some(
        (call) => (call[1] as RequestInit | undefined)?.method === 'DELETE',
      ),
    ).toBe(false)
  })

  it('confirm deletes the person and returns to the list', async () => {
    const fetchMock = vi.fn(
      async (_path: string, init?: RequestInit) => {
        if (init?.method === 'DELETE') {
          return respond(null, 204)
        }
        return respond(person)
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper, router } = await mountView()

    await wrapper.find('button.button.danger').trigger('click')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/persons/7')
    expect(request.init.method).toBe('DELETE')
    expect(router.currentRoute.value.path).toBe('/people')
  })

  it('confirm removes one reference photo and refreshes the grid', async () => {
    let deleted = false
    const fetchMock = vi.fn(
      async (_path: string, init?: RequestInit) => {
        if (init?.method === 'DELETE') {
          deleted = true
          return respond(null, 204)
        }
        return respond(
          deleted
            ? {
                ...person,
                reference_count: 1,
                references: [person.references[1]],
              }
            : person,
        )
      },
    )
    vi.stubGlobal('fetch', fetchMock)
    const { wrapper } = await mountView()

    await wrapper.find('.reference .remove').trigger('click')
    expect(wrapper.text()).toContain('ລຶບຮູບອ້າງອິງ?')
    await wrapper.find('.dialog .danger').trigger('click')
    await flushPromises()

    const calls = fetchMock.mock.calls as unknown[][]
    const deleteCall = calls.find(
      (call) => (call[1] as RequestInit | undefined)?.method === 'DELETE',
    )
    expect(String(deleteCall?.[0] ?? '')).toBe(
      '/api/v1/persons/7/references/1',
    )
    expect(wrapper.findAll('img.thumb')).toHaveLength(1)
    expect(wrapper.text()).toContain('1 ຮູບອ້າງອິງ')
  })
})
