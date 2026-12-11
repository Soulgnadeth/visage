import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import type { Face } from '../types'
import FaceOverlay from './FaceOverlay.vue'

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

function mountOverlay(
  faces: Face[],
  width = 1000,
  height = 500,
  activeFaceId: number | null = null,
  showAll = false,
) {
  return mount(FaceOverlay, {
    props: {
      imageUrl: '/media/analyses/a.jpg',
      width,
      height,
      faces,
      alt: 'Group photo',
      activeFaceId,
      showAll,
    },
  })
}

describe('FaceOverlay', () => {
  it('shows the image and one hidden box per face', () => {
    const wrapper = mountOverlay([matched, unknown])

    expect(wrapper.find('img').attributes('src')).toBe(
      '/media/analyses/a.jpg',
    )
    expect(wrapper.find('img').attributes('alt')).toBe('Group photo')
    const rects = wrapper.findAll('rect')
    expect(rects).toHaveLength(2)
    expect(rects[0]?.attributes('x')).toBe('100')
    expect(rects[0]?.attributes('y')).toBe('50')
    expect(rects[0]?.attributes('width')).toBe('200')
    expect(rects[0]?.attributes('height')).toBe('100')
    expect(rects[0]?.classes()).not.toContain('visible')
    expect(wrapper.findAll('.label')).toHaveLength(0)
  })

  it('keeps boxes in original-image pixels so they scale with the image', () => {
    const wrapper = mountOverlay([matched], 1000, 500)

    const svg = wrapper.find('svg')
    expect(svg.attributes('viewBox')).toBe('0 0 1000 500')
    expect(svg.attributes('preserveAspectRatio')).toBe('xMidYMid meet')
    expect(wrapper.find('rect').attributes('style')).toBeUndefined()
  })

  it('labels only the active face by default', () => {
    const wrapper = mountOverlay([matched, unknown], 1000, 500, 1)

    const labels = wrapper.findAll('.label')
    expect(labels).toHaveLength(1)
    expect(labels[0]?.text()).toBe('Ada Lovelace · 73%')
    expect(wrapper.findAll('.box')[0]?.classes()).toContain('visible')
    expect(wrapper.findAll('.box')[1]?.classes()).not.toContain('visible')
  })

  it('shows every box and label when showAll is on', () => {
    const wrapper = mountOverlay([matched, unknown], 1000, 500, null, true)

    const labels = wrapper.findAll('.label')
    expect(labels).toHaveLength(2)
    expect(labels[0]?.text()).toBe('Ada Lovelace · 73%')
    expect(labels[1]?.text()).toBe('ບໍ່ຮູ້ຈັກ')
    expect(labels[1]?.classes()).toContain('unknown')
    expect(wrapper.findAll('.box')[1]?.classes()).toContain('unknown')
    expect(wrapper.findAll('.box')[1]?.classes()).toContain('visible')
  })

  it('renders no boxes without faces', () => {
    const wrapper = mountOverlay([])

    expect(wrapper.findAll('rect')).toHaveLength(0)
    expect(wrapper.findAll('.label')).toHaveLength(0)
  })

  it('emits hover and select from boxes', async () => {
    const wrapper = mountOverlay([matched, unknown])
    const box = wrapper.findAll('rect')[0]

    await box?.trigger('mouseenter')
    expect(wrapper.emitted('hover')?.[0]).toEqual([1])
    await box?.trigger('mouseleave')
    expect(wrapper.emitted('hover')?.[1]).toEqual([null])
    await box?.trigger('click')
    expect(wrapper.emitted('select')?.[0]).toEqual([1])
  })

  it('highlights the active face', () => {
    const wrapper = mountOverlay([matched, unknown], 1000, 500, 2)

    const boxes = wrapper.findAll('rect')
    expect(boxes[0]?.classes()).not.toContain('active')
    expect(boxes[1]?.classes()).toContain('active')
    expect(boxes[1]?.classes()).toContain('visible')
    const labels = wrapper.findAll('.label')
    expect(labels).toHaveLength(1)
    expect(labels[0]?.text()).toBe('ບໍ່ຮູ້ຈັກ')
    expect(labels[0]?.classes()).toContain('active')
  })
})
