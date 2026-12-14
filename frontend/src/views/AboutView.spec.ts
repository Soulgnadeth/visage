import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import AboutView from './AboutView.vue'

const LOGO_ALT = 'ໂລໂກ້ມະຫາວິທະຍາໄລແຫ່ງຊາດ (NUOL)'

describe('AboutView', () => {
  it('shows the university, faculty, department, course and project', () => {
    const wrapper = mount(AboutView)
    const text = wrapper.text()

    expect(wrapper.find('h1').text()).toBe('ກ່ຽວກັບໂຄງການ')
    expect(text).toContain('ມະຫາວິທະຍາໄລແຫ່ງຊາດ')
    expect(text).toContain('ຄະນະວິທະຍາສາດທຳມະຊາດ')
    expect(text).toContain('ພາກວິຊາວິທະຍາສາດຄອມພິວເຕີ້')
    expect(text).toContain('Computer Vision')
    expect(text).toContain('Face Recognition & Detection')
    expect(text).toContain('ຮສ.ປອ ລັດສະໝີ ຈິດຕະວົງ')
  })

  it('lists the three students', () => {
    const wrapper = mount(AboutView)
    const students = wrapper.findAll('.students li')

    expect(students).toHaveLength(3)
    expect(students[0]?.text()).toBe('ທ້າວ ສຸລິຍະເດດ ລ່ຽມພຣະຈັນ')
    expect(students[1]?.text()).toBe('ທ. ສຸພາເທບ ວິໄລສານ')
    expect(students[2]?.text()).toBe('ອັນດາມັນ ດອກມະນີຈັນ')
  })

  it('shows the ethics notice', () => {
    const wrapper = mount(AboutView)

    const ethics = wrapper.find('.ethics')
    expect(ethics.exists()).toBe(true)
    expect(ethics.text()).toContain('ເພື່ອການສຶກສາເທົ່ານັ້ນ.')
    expect(ethics.text()).toContain('ບໍ່ເຄີຍດຶງຮູບຈາກເວັບໄຊ')
  })

  it('renders the NUOL logo with alt text', () => {
    const wrapper = mount(AboutView)
    const logo = wrapper.find('img.logo')

    expect(logo.exists()).toBe(true)
    expect(logo.attributes('src')).toBe('/nuol-logo.png')
    expect(logo.attributes('alt')).toBe(LOGO_ALT)
  })

  it('keeps rendering with a neutral placeholder when the logo is missing', async () => {
    const wrapper = mount(AboutView)

    await wrapper.find('img.logo').trigger('error')

    expect(wrapper.find('img.logo').exists()).toBe(false)
    const placeholder = wrapper.find('.logo-placeholder')
    expect(placeholder.exists()).toBe(true)
    expect(placeholder.text()).toBe('NUOL')
    expect(placeholder.attributes('aria-label')).toBe(LOGO_ALT)
    expect(wrapper.text()).toContain('ມະຫາວິທະຍາໄລແຫ່ງຊາດ')
  })
})
