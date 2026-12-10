import { flushPromises, mount } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { PersonDetail, PersonSummary } from '../types'
import PersonForm from './PersonForm.vue'

const savedPerson: PersonSummary = {
  id: 7,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 0,
  thumb_url: null,
  created_at: '2026-12-10T10:00:00',
}

const detail: PersonDetail = {
  ...savedPerson,
  notes: 'mathematician',
  references: [],
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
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

describe('PersonForm', () => {
  it('requires a name before submitting', async () => {
    const fetchMock = vi.fn(async () => respond(savedPerson))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(PersonForm)

    await wrapper.find('form').trigger('submit')

    expect(wrapper.text()).toContain('ຕ້ອງໃສ່ຊື່.')
    expect(fetchMock).not.toHaveBeenCalled()
  })

  it('creates a person and emits saved', async () => {
    const fetchMock = vi.fn(async () => respond(savedPerson, 201))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(PersonForm)

    await wrapper.find('input[name="name"]').setValue('Ada Lovelace')
    await wrapper.find('select[name="category"]').setValue('artist')
    await wrapper.find('textarea[name="notes"]').setValue('mathematician')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.emitted('saved')?.[0]).toEqual([savedPerson])
    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/persons')
    expect(request.init.method).toBe('POST')
    expect(JSON.parse(String(request.init.body))).toEqual({
      name: 'Ada Lovelace',
      category: 'artist',
      notes: 'mathematician',
    })
  })

  it('shows "Name already exists." for a duplicate name', async () => {
    vi.stubGlobal(
      'fetch',
      vi.fn(async () =>
        respond({ error: { code: 'DUPLICATE_NAME', message: 'dupe' } }, 409),
      ),
    )
    const wrapper = mount(PersonForm)

    await wrapper.find('input[name="name"]').setValue('ada lovelace')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    expect(wrapper.text()).toContain('ມີຊື່ນີ້ແລ້ວ.')
    expect(wrapper.emitted('saved')).toBeUndefined()
  })

  it('updates an existing person with PATCH', async () => {
    const fetchMock = vi.fn(async () => respond(savedPerson))
    vi.stubGlobal('fetch', fetchMock)
    const wrapper = mount(PersonForm, { props: { person: detail } })

    await wrapper.find('input[name="name"]').setValue('Ada King')
    await wrapper.find('form').trigger('submit')
    await flushPromises()

    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/persons/7')
    expect(request.init.method).toBe('PATCH')
    expect(JSON.parse(String(request.init.body))).toMatchObject({
      name: 'Ada King',
      notes: 'mathematician',
    })
    expect(wrapper.emitted('saved')?.[0]).toEqual([savedPerson])
  })
})
