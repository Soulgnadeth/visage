<script setup lang="ts">
import { onMounted } from 'vue'
import { useCategoriesStore } from '../stores/categories'

withDefaults(
  defineProps<{
    modelValue: string | null
    disabled?: boolean
    id?: string
  }>(),
  { disabled: false, id: 'category-scope' },
)

const emit = defineEmits<{
  'update:modelValue': [value: string | null]
}>()

const store = useCategoriesStore()

function onChange(event: Event): void {
  const value = (event.target as HTMLSelectElement).value
  emit('update:modelValue', value || null)
}

onMounted(() => {
  void store.load()
})
</script>

<template>
  <label class="scope" :for="id">
    <span class="label">ຂອບເຂດໝວດ</span>
    <select
      :id="id"
      :value="modelValue ?? ''"
      :disabled="disabled"
      @change="onChange"
    >
      <option value="">ໝວດທັງໝົດ</option>
      <option
        v-for="category in store.categories"
        :key="category.key"
        :value="category.key"
      >
        {{ category.name }}
      </option>
    </select>
  </label>
</template>

<style scoped>
.scope {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  margin: 0 0 1rem;
}

.label {
  color: #334155;
  font-size: 0.9rem;
  font-weight: 600;
}

select {
  padding: 0.4rem 0.6rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  background: #ffffff;
  color: #334155;
  font: inherit;
  font-size: 0.9rem;
}

select:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
