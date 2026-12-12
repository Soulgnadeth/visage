import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listCategories } from '../api/categories'
import type { CategoryRecord } from '../types'

export const useCategoriesStore = defineStore('categories', () => {
  const categories = ref<CategoryRecord[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function load(force = false): Promise<void> {
    if (categories.value.length > 0 && !force) {
      return
    }
    loading.value = true
    error.value = null
    try {
      const body = await listCategories()
      categories.value = body.items ?? []
    } catch (caught) {
      error.value =
        caught instanceof Error ? caught.message : 'ບໍ່ສາມາດໂຫຼດໝວດໄດ້.'
    } finally {
      loading.value = false
    }
  }

  function nameOf(key: string): string {
    return (
      categories.value.find((category) => category.key === key)?.name ??
      key
    )
  }

  function scopeLabel(key: string | null): string {
    return key ? nameOf(key) : 'ໝວດທັງໝົດ'
  }

  return { categories, loading, error, load, nameOf, scopeLabel }
})
