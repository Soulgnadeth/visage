import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'
import { useToast } from '../composables/useToast'
import ToastHost from './ToastHost.vue'

describe('ToastHost', () => {
  it('shows a toast and dismisses it', async () => {
    vi.useFakeTimers()
    try {
      const wrapper = mount(ToastHost)
      const { success } = useToast()

      success('Person saved')
      await wrapper.vm.$nextTick()

      expect(wrapper.text()).toContain('Person saved')
      await wrapper.find('button[aria-label="ປິດ"]').trigger('click')
      expect(wrapper.text()).not.toContain('Person saved')
    } finally {
      vi.useRealTimers()
    }
  })
})
