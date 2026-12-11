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
      { path: '/people', component: { template: '<div />' } },
    ],
  })
  await router.push('/')
  await router.isReady()
  return mount(HomeView, {
    global: { plugins: [router] },
  })
}

describe('HomeView', () => {
  it('explains the app in Lao', async () => {
    const wrapper = await mountView()

    expect(wrapper.find('h1').text()).toContain('Visage')
    expect(wrapper.text()).toContain('ກ່ຽວກັບແອັບພລິເຄຊັນ')
    expect(wrapper.text()).toContain('ປິດຊຸດ')
    expect(wrapper.text()).toContain('ບໍ່ຮູ້ຈັກ')
  })

  it('lists the features and the how-to steps', async () => {
    const wrapper = await mountView()

    expect(wrapper.text()).toContain('ຄຸນສົມບັດຫຼັກ')
    expect(wrapper.text()).toContain('ວິທີໃຊ້')
    expect(wrapper.findAll('.features li')).toHaveLength(7)
    expect(wrapper.findAll('.steps li')).toHaveLength(5)
  })

  it('links to the analyze and people pages', async () => {
    const wrapper = await mountView()

    const links = wrapper.findAll('.actions a')
    expect(links).toHaveLength(2)
    expect(links[0]?.attributes('href')).toBe('/analyze')
    expect(links[1]?.attributes('href')).toBe('/people')
  })
})
