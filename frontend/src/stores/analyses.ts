import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listAnalyses } from '../api/analyses'
import type { ListAnalysesParams } from '../api/analyses'
import type { AnalysisSummary } from '../types'

export const useAnalysesStore = defineStore('analyses', () => {
  const analyses = ref<AnalysisSummary[]>([])
  const total = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function load(params: ListAnalysesParams = {}): Promise<void> {
    loading.value = true
    error.value = null
    try {
      const page = await listAnalyses(params)
      analyses.value = page.items
      total.value = page.total
    } catch (caught) {
      error.value =
        caught instanceof Error ? caught.message : 'ບໍ່ສາມາດໂຫຼດປະຫວັດໄດ້.'
    } finally {
      loading.value = false
    }
  }

  return { analyses, total, loading, error, load }
})
