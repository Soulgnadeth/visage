import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { afterEach, describe, expect, it, vi } from 'vitest'
import CategoryScopeSelect from './CategoryScopeSelect.vue'

function respond(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response
}

function stubCategories() {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (path: string) => {
      if (String(path) === '/api/v1/categories') {
        return respond({
          items: [
            {
              id: 1,
              key: 'artist',
              name: 'ສິລະປິນ',
              person_count: 2,
            },
            {
              id: 2,
              key: 'football_player',
              name: 'ນັກກິລາບານເຕະ',
              person_count: 1,
            },
          ],
        })
      }
      return respond({ items: [] })
    }),
  )
}

async function mountSelect(modelValue: string | null = null) {
  const pinia = createPinia()
  setActivePinia(pinia)
  const wrapper = mount(CategoryScopeSelect, {
    props: { modelValue },
    global: { plugins: [pinia] },
  })
  await flushPromises()
  return wrapper
}

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('CategoryScopeSelect', () => {
  it('lists all categories plus the default option', async () => {
    stubCategories()
    const wrapper = await mountSelect()

    const options = wrapper.findAll('option')
    expect(options.map((option) => option.text())).toEqual([
      'ໝວດທັງໝົດ',
      'ສິລະປິນ',
      'ນັກກິລາບານເຕະ',
    ])
  })

  it('emits the selected key', async () => {
    stubCategories()
    const wrapper = await mountSelect()

    await wrapper.find('select').setValue('football_player')

    expect(wrapper.emitted('update:modelValue')).toEqual([
      ['football_player'],
    ])
  })

  it('emits null for the all-categories option', async () => {
    stubCategories()
    const wrapper = await mountSelect('artist')

    await wrapper.find('select').setValue('')

    expect(wrapper.emitted('update:modelValue')).toEqual([[null]])
  })

  it('disables the select when asked', async () => {
    stubCategories()
    const pinia = createPinia()
    setActivePinia(pinia)
    const wrapper = mount(CategoryScopeSelect, {
      props: { modelValue: null, disabled: true },
      global: { plugins: [pinia] },
    })
    await flushPromises()

    expect(wrapper.find('select').attributes('disabled')).toBeDefined()
  })
})
