import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listVideoAnalyses } from '../api/videos'
import type { ListVideosParams } from '../api/videos'
import type { VideoAnalysisSummary } from '../types'

export const useVideosStore = defineStore('videos', () => {
  const videos = ref<VideoAnalysisSummary[]>([])
  const total = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function load(params: ListVideosParams = {}): Promise<void> {
    loading.value = true
    error.value = null
    try {
      const page = await listVideoAnalyses(params)
      videos.value = page.items
      total.value = page.total
    } catch (caught) {
      error.value =
        caught instanceof Error
          ? caught.message
          : 'ບໍ່ສາມາດໂຫຼດວິດີໂອໄດ້.'
      videos.value = []
      total.value = 0
    } finally {
      loading.value = false
    }
  }

  return { videos, total, loading, error, load }
})
