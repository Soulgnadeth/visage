import { flushPromises, mount } from '@vue/test-utils'
import { createPinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { Face, PersonSummary } from '../types'
import AssignFaceDialog from './AssignFaceDialog.vue'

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

const unknownFace: Face = {
  id: 1,
  bbox: { x: 100, y: 50, w: 200, h: 100 },
  det_score: 0.9,
  person: null,
  similarity: null,
  label_status: 'auto_unknown',
}

const ada: PersonSummary = {
  id: 7,
  name: 'Ada Lovelace',
  category: 'artist',
  reference_count: 2,
  thumb_url: null,
  created_at: '2026-12-10T10:00:00',
}

const labeledFace: Face = {
  ...unknownFace,
  person: { id: 7, name: 'Ada Lovelace', category: 'artist' },
  label_status: 'manual_assigned',
}

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function stubApi(put: Response, persons: PersonSummary[] = [ada]) {
  const fetchMock = vi.fn(async (path: string, init?: RequestInit) => {
    const url = String(path)
    if (url === '/api/v1/categories') {
      return respond(CATEGORIES)
    }
    if (url.startsWith('/api/v1/persons')) {
      return respond({ items: persons, total: persons.length, page: 1, page_size: 20 })
    }
    if (url.endsWith('/label') && init?.method === 'PUT') {
      return put
    }
    return respond(null, 404)
  })
  vi.stubGlobal('fetch', fetchMock)
  return fetchMock
}

async function mountDialog() {
  const wrapper = mount(AssignFaceDialog, {
    props: { analysisId: 3, face: unknownFace },
    global: { plugins: [createPinia()] },
  })
  await flushPromises()
  return wrapper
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

describe('AssignFaceDialog', () => {
  it('assigns an existing person with the reference option on by default', async () => {
    const fetchMock = stubApi(respond(labeledFace))
    const wrapper = await mountDialog()

    expect(wrapper.text()).toContain('Ada Lovelace')
    await wrapper.find('.person').trigger('click')
    await wrapper.find('.primary').trigger('click')
    await flushPromises()

    const request = lastRequest(fetchMock)
    expect(request.path).toBe('/api/v1/analyses/3/faces/1/label')
    expect(request.init.method).toBe('PUT')
    expect(JSON.parse(String(request.init.body))).toEqual({
      person_id: 7,
      add_as_reference: true,
    })
    expect(wrapper.emitted('labeled')?.[0]).toEqual([labeledFace])
  })

  it('sends add_as_reference false when unchecked', async () => {
    const fetchMock = stubApi(respond(labeledFace))
    const wrapper = await mountDialog()

    await wrapper.find('.person').trigger('click')
    await wrapper.find('input[type="checkbox"]').setValue(false)
    await wrapper.find('.primary').trigger('click')
    await flushPromises()

    expect(JSON.parse(String(lastRequest(fetchMock).init.body))).toEqual({
      person_id: 7,
      add_as_reference: false,
    })
  })

  it('creates a new person and assigns the face', async () => {
    const fetchMock = stubApi(respond(labeledFace))
    const wrapper = await mountDialog()

    await wrapper.findAll('input[type="radio"]')[1]?.setValue(true)
    await wrapper.find('input[type="text"]').setValue('Bob')
    await wrapper.find('select').setValue('other')
    await wrapper.find('.primary').trigger('click')
    await flushPromises()

    expect(JSON.parse(String(lastRequest(fetchMock).init.body))).toEqual({
      new_person: { name: 'Bob', category: 'other' },
      add_as_reference: true,
    })
    expect(wrapper.emitted('labeled')?.[0]).toEqual([labeledFace])
  })

  it('marks the face as Unknown with an empty payload', async () => {
    const unknownResult: Face = {
      ...unknownFace,
      label_status: 'manual_unknown',
    }
    const fetchMock = stubApi(respond(unknownResult))
    const wrapper = await mountDialog()

    await wrapper.find('.unknown').trigger('click')
    await flushPromises()

    expect(JSON.parse(String(lastRequest(fetchMock).init.body))).toEqual({})
    expect(wrapper.emitted('labeled')?.[0]).toEqual([unknownResult])
  })

  it('shows the duplicate-name message and stays open', async () => {
    stubApi(
      respond({ error: { code: 'DUPLICATE_NAME', message: 'dupe' } }, 409),
    )
    const wrapper = await mountDialog()

    await wrapper.findAll('input[type="radio"]')[1]?.setValue(true)
    await wrapper.find('input[type="text"]').setValue('ada lovelace')
    await wrapper.find('.primary').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('ມີຊື່ນີ້ແລ້ວ.')
    expect(wrapper.emitted('labeled')).toBeUndefined()
  })

  it('requires a selected person', async () => {
    const fetchMock = stubApi(respond(labeledFace))
    const wrapper = await mountDialog()

    await wrapper.find('.primary').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('ເລືອກບຸກຄົນ.')
    expect(
      fetchMock.mock.calls.filter(([url]) =>
        String(url).startsWith('/api/v1/persons'),
      ),
    ).toHaveLength(1)
  })
})
