import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getSettings, updateSettings } from '../api/settings'
import type { Settings } from '../types'

export const useSettingsStore = defineStore('settings', () => {
  const settings = ref<Settings | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function load(): Promise<void> {
    loading.value = true
    error.value = null
    try {
      settings.value = await getSettings()
    } catch (caught) {
      error.value =
        caught instanceof Error ? caught.message : 'ບໍ່ສາມາດໂຫຼດການຕັ້ງຄ່າໄດ້.'
    } finally {
      loading.value = false
    }
  }

  async function saveThreshold(threshold: number): Promise<void> {
    settings.value = await updateSettings(threshold)
  }

  return { settings, loading, error, load, saveThreshold }
})
