import { defineStore } from 'pinia'
import { ref } from 'vue'
import { listPersons } from '../api/persons'
import type { ListPersonsParams } from '../api/persons'
import type { PersonSummary } from '../types'

export const usePersonsStore = defineStore('persons', () => {
  const persons = ref<PersonSummary[]>([])
  const total = ref(0)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function load(params: ListPersonsParams = {}): Promise<void> {
    loading.value = true
    error.value = null
    try {
      const page = await listPersons(params)
      persons.value = page.items
      total.value = page.total
    } catch (caught) {
      error.value =
        caught instanceof Error ? caught.message : 'ບໍ່ສາມາດໂຫຼດບຸກຄົນໄດ້.'
    } finally {
      loading.value = false
    }
  }

  return { persons, total, loading, error, load }
})
