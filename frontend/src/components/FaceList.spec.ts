import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import type { Face } from '../types'
import FaceList from './FaceList.vue'

const matched: Face = {
  id: 1,
  bbox: { x: 100, y: 50, w: 200, h: 100 },
  det_score: 0.9,
  person: { id: 1, name: 'Ada Lovelace', category: 'artist' },
  similarity: 0.7346,
  label_status: 'auto_matched',
}

const unknown: Face = {
  id: 2,
  bbox: { x: 600, y: 200, w: 100, h: 100 },
  det_score: 0.8,
  person: null,
  similarity: null,
  label_status: 'auto_unknown',
}

function mountList(faces: Face[], activeFaceId: number | null = null) {
  return mount(FaceList, { props: { faces, activeFaceId } })
}

describe('FaceList', () => {
  it('shows each label with its score', () => {
    const wrapper = mountList([matched, unknown])

    const rows = wrapper.findAll('.row')
    expect(rows).toHaveLength(2)
    expect(rows[0]?.text()).toContain('Ada Lovelace')
    expect(rows[0]?.text()).toContain('73%')
    expect(rows[1]?.text()).toContain('ບໍ່ຮູ້ຈັກ')
    expect(rows[1]?.text()).toContain('—')
  })

  it('styles unknown faces distinctly', () => {
    const wrapper = mountList([matched, unknown])

    const rows = wrapper.findAll('.row')
    expect(rows[0]?.classes()).not.toContain('unknown')
    expect(rows[1]?.classes()).toContain('unknown')
  })

  it('emits hover on enter and leave', async () => {
    const wrapper = mountList([matched, unknown])
    const row = wrapper.findAll('.row')[1]

    await row.trigger('mouseenter')
    await row.trigger('mouseleave')

    expect(wrapper.emitted('hover')?.[0]).toEqual([2])
    expect(wrapper.emitted('hover')?.[1]).toEqual([null])
  })

  it('emits select on click', async () => {
    const wrapper = mountList([matched, unknown])

    await wrapper.findAll('.row')[0]?.trigger('click')

    expect(wrapper.emitted('select')?.[0]).toEqual([1])
  })

  it('marks the active row', () => {
    const wrapper = mountList([matched, unknown], 2)

    const rows = wrapper.findAll('.row')
    expect(rows[0]?.classes()).not.toContain('active')
    expect(rows[1]?.classes()).toContain('active')
  })

  it('emits assign from the Assign button', async () => {
    const wrapper = mountList([matched, unknown])

    await wrapper.findAll('.assign')[1]?.trigger('click')

    expect(wrapper.emitted('assign')?.[0]).toEqual([2])
  })
})
