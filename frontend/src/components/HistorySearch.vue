<script setup lang="ts">
import { ref, watch } from 'vue'

const props = withDefaults(
  defineProps<{ modelValue?: string; placeholder?: string }>(),
  {
    modelValue: '',
    placeholder: 'ຄົ້ນຫາ…',
  },
)

const emit = defineEmits<{
  submit: [value: string]
}>()

const text = ref(props.modelValue)

watch(
  () => props.modelValue,
  (value) => {
    text.value = value ?? ''
  },
)

function submit(): void {
  emit('submit', text.value.trim())
}
</script>

<template>
  <form class="history-search" role="search" @submit.prevent="submit">
    <input
      v-model="text"
      type="search"
      :placeholder="placeholder"
      aria-label="ຄົ້ນຫາ"
    />
    <button type="submit">ຄົ້ນຫາ</button>
  </form>
</template>

<style scoped>
.history-search {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin: 1rem 0;
}

.history-search input {
  flex: 1 1 14rem;
  padding: 0.5rem 0.7rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  font: inherit;
}

.history-search button {
  padding: 0.5rem 1rem;
  border: 1px solid #2563eb;
  border-radius: 0.5rem;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}
</style>
