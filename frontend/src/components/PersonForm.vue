<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { ApiError } from '../api/http'
import { createPerson, updatePerson } from '../api/persons'
import { useCategoriesStore } from '../stores/categories'
import type { Category, PersonDetail, PersonSummary } from '../types'

const props = withDefaults(
  defineProps<{ person?: PersonDetail | null }>(),
  { person: null },
)

const emit = defineEmits<{
  saved: [person: PersonSummary]
  cancel: []
}>()

const categoriesStore = useCategoriesStore()
const name = ref(props.person?.name ?? '')
const category = ref<Category>(props.person?.category ?? '')
const notes = ref(props.person?.notes ?? '')
const error = ref<string | null>(null)
const saving = ref(false)

watch(
  () => categoriesStore.categories,
  (categories) => {
    if (!category.value && categories.length > 0) {
      category.value = categories[0].key
    }
  },
  { immediate: true },
)

onMounted(() => {
  void categoriesStore.load()
})

function validate(): string | null {
  if (!name.value.trim()) {
    return 'ຕ້ອງໃສ່ຊື່.'
  }
  if (!category.value) {
    return 'ເລືອກໝວດ.'
  }
  return null
}

async function submit(): Promise<void> {
  const validation = validate()
  if (validation) {
    error.value = validation
    return
  }
  saving.value = true
  error.value = null
  try {
    const payload = {
      name: name.value.trim(),
      category: category.value,
      notes: notes.value.trim() || null,
    }
    const saved = props.person
      ? await updatePerson(props.person.id, payload)
      : await createPerson(payload)
    emit('saved', saved)
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'DUPLICATE_NAME') {
      error.value = 'ມີຊື່ນີ້ແລ້ວ.'
    } else {
      error.value =
        caught instanceof Error
          ? caught.message
          : 'ບໍ່ສາມາດບັນທຶກບຸກຄົນໄດ້.'
    }
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <form class="person-form" @submit.prevent="submit">
    <h2>{{ person ? 'ແກ້ໄຂບຸກຄົນ' : 'ບຸກຄົນໃໝ່' }}</h2>

    <label>
      <span>ຊື່</span>
      <input
        v-model="name"
        type="text"
        name="name"
        maxlength="100"
        required
      />
    </label>

    <label>
      <span>ໝວດ</span>
      <select v-model="category" name="category">
        <option
          v-for="item in categoriesStore.categories"
          :key="item.id"
          :value="item.key"
        >
          {{ item.name }}
        </option>
      </select>
      <small v-if="categoriesStore.categories.length === 0">
        ຍັງບໍ່ມີໝວດ — ເພີ່ມໄດ້ທີ່ໜ້າການຕັ້ງຄ່າ.
      </small>
    </label>

    <label>
      <span>ໝາຍເຫດ (ບໍ່ບັງຄັບ)</span>
      <textarea v-model="notes" name="notes" rows="3"></textarea>
    </label>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <div class="actions">
      <button type="button" class="secondary" @click="emit('cancel')">
        ຍົກເລີກ
      </button>
      <button
        type="submit"
        class="primary"
        :disabled="saving || categoriesStore.categories.length === 0"
      >
        {{ saving ? 'ກຳລັງບັນທຶກ…' : 'ບັນທຶກ' }}
      </button>
    </div>
  </form>
</template>

<style scoped>
.person-form {
  display: grid;
  gap: 1rem;
  max-width: 28rem;
  margin-bottom: 1.5rem;
  padding: 1.5rem;
  border-radius: 0.75rem;
  border: 1px solid #e2e8f0;
  background: #ffffff;
}

.person-form h2 {
  margin: 0;
  font-size: 1.15rem;
}

label {
  display: grid;
  gap: 0.35rem;
  font-weight: 600;
  color: #334155;
}

input,
select,
textarea {
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  font: inherit;
  font-weight: 400;
}

.error {
  margin: 0;
  color: #b91c1c;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

button {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid transparent;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.secondary {
  background: #f1f5f9;
  color: #334155;
}

.primary {
  background: #2563eb;
  color: #ffffff;
}

.primary:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
