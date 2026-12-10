import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ConfirmDialog from './ConfirmDialog.vue'

function mountDialog(open: boolean) {
  return mount(ConfirmDialog, {
    props: {
      open,
      title: 'Delete person?',
      message: 'This cannot be undone.',
    },
  })
}

describe('ConfirmDialog', () => {
  it('renders nothing while closed', () => {
    const wrapper = mountDialog(false)

    expect(wrapper.find('[role="alertdialog"]').exists()).toBe(false)
  })

  it('renders the title and message while open', () => {
    const wrapper = mountDialog(true)

    expect(wrapper.text()).toContain('Delete person?')
    expect(wrapper.text()).toContain('This cannot be undone.')
  })

  it('emits confirm and cancel from the buttons', async () => {
    const wrapper = mountDialog(true)

    await wrapper.find('.danger').trigger('click')
    await wrapper.find('.secondary').trigger('click')

    expect(wrapper.emitted('confirm')).toHaveLength(1)
    expect(wrapper.emitted('cancel')).toHaveLength(1)
  })

  it('treats a backdrop click as cancel', async () => {
    const wrapper = mountDialog(true)

    await wrapper.find('.backdrop').trigger('click')

    expect(wrapper.emitted('cancel')).toHaveLength(1)
  })
})
