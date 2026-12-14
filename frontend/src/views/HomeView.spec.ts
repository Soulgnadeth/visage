import { mount } from '@vue/test-utils'
import { createMemoryHistory, createRouter } from 'vue-router'
import { describe, expect, it } from 'vitest'
import HomeView from './HomeView.vue'

async function mountView() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/', component: HomeView },
      { path: '/analyze', component: { template: '<div />' } },
      { path: '/video', component: { template: '<div />' } },
      { path: '/camera', component: { template: '<div />' } },
      { path: '/people', component: { template: '<div />' } },
      { path: '/settings', component: { template: '<div />' } },
      { path: '/about', component: { template: '<div />' } },
    ],
  })
  await router.push('/')
  await router.isReady()
  return mount(HomeView, {
    global: { plugins: [router] },
  })
}

describe('HomeView', () => {
  it('shows a card for every menu with its link', async () => {
    const wrapper = await mountView()

    expect(wrapper.find('h1').text()).toBe('Visage')
    const cards = wrapper.findAll('.card-grid .card')
    expect(cards).toHaveLength(6)
    expect(cards.map((card) => card.attributes('href'))).toEqual([
      '/analyze',
      '/video',
      '/camera',
      '/people',
      '/settings',
      '/about',
    ])
    expect(wrapper.text()).toContain('ວິເຄາະ')
    expect(wrapper.text()).toContain('ວິດີໂອ')
    expect(wrapper.text()).toContain('ກ້ອງ')
    expect(wrapper.text()).toContain('ບຸກຄົນ')
    expect(wrapper.text()).toContain('ການຕັ້ງຄ່າ')
    expect(wrapper.text()).toContain('ກ່ຽວກັບ')
  })
})
