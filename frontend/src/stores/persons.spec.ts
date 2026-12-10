import { createPinia, setActivePinia } from 'pinia'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import type { PersonSummary } from '../types'
import { usePersonsStore } from './persons'

const person: PersonSummary = {
  id: 1,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 3,
  thumb_url: '/media/thumbs/r_1.jpg',
  created_at: '2026-12-10T10:00:00',
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

beforeEach(() => {
  setActivePinia(createPinia())
})

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('persons store', () => {
  it('loads a page and includes the filters in the request', async () => {
    const fetchMock = vi.fn(async () =>
      respond({ items: [person], total: 1, page: 2, page_size: 20 }),
    )
    vi.stubGlobal('fetch', fetchMock)
    const store = usePersonsStore()

    await store.load({
      query: 'ada',
      category: 'artist',
      page: 2,
      page_size: 20,
    })

    const calls = fetchMock.mock.calls as unknown[][]
    expect(String(calls[0]?.[0])).toBe(
      '/api/v1/persons?query=ada&category=artist&page=2&page_size=20',
    )
    expect(store.persons).toHaveLength(1)
    expect(store.total).toBe(1)
    expect(store.loading).toBe(false)
    expect(store.error).toBeNull()
  })

  it('records a friendly error when the request fails', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () => {
        throw new TypeError('offline')
      }),
    )
    const store = usePersonsStore()

    await store.load()

    expect(store.error).toBe('ບໍ່ສາມາດເຊື່ອມຕໍ່ເຊີບເວີໄດ້.')
    expect(store.persons).toEqual([])
  })
})
