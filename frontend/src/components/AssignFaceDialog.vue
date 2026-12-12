<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { labelFace } from '../api/analyses'
import { ApiError } from '../api/http'
import { listPersons } from '../api/persons'
import { useCategoriesStore } from '../stores/categories'
import type {
  Category,
  Face,
  FaceLabelUpdate,
  PersonSummary,
} from '../types'
import LoadingState from './LoadingState.vue'

const props = defineProps<{ analysisId: number; face: Face }>()

const emit = defineEmits<{
  close: []
  labeled: [face: Face]
}>()

const mode = ref<'existing' | 'new'>('existing')
const query = ref('')
const persons = ref<PersonSummary[]>([])
const searching = ref(false)
const searchError = ref<string | null>(null)
const selectedPersonId = ref<number | null>(null)
const newName = ref('')
const newCategory = ref<Category>('')
const addAsReference = ref(true)
const saving = ref(false)
const error = ref<string | null>(null)
const categoriesStore = useCategoriesStore()

watch(
  () => categoriesStore.categories,
  (categories) => {
    if (!newCategory.value && categories.length > 0) {
      newCategory.value = categories[0].key
    }
  },
  { immediate: true },
)

async function search(): Promise<void> {
  searching.value = true
  searchError.value = null
  try {
    const page = await listPersons({
      query: query.value.trim() || undefined,
      page_size: 20,
    })
    persons.value = page.items
  } catch (caught) {
    searchError.value =
      caught instanceof Error ? caught.message : 'ບໍ່ສາມາດຄົ້ນຫາບຸກຄົນໄດ້.'
  } finally {
    searching.value = false
  }
}

async function send(update: FaceLabelUpdate): Promise<void> {
  saving.value = true
  error.value = null
  try {
    emit('labeled', await labelFace(props.analysisId, props.face.id, update))
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'DUPLICATE_NAME') {
      error.value = 'ມີຊື່ນີ້ແລ້ວ.'
    } else {
      error.value =
        caught instanceof Error
          ? caught.message
          : 'ບໍ່ສາມາດອັບເດດປ້າຍຊື່ໄດ້.'
    }
  } finally {
    saving.value = false
  }
}

async function save(): Promise<void> {
  if (mode.value === 'existing') {
    const personId = selectedPersonId.value
    if (personId === null) {
      error.value = 'ເລືອກບຸກຄົນ.'
      return
    }
    await send({ person_id: personId, add_as_reference: addAsReference.value })
    return
  }
  const name = newName.value.trim()
  if (!name) {
    error.value = 'ຕ້ອງໃສ່ຊື່.'
    return
  }
  await send({
    new_person: { name, category: newCategory.value },
    add_as_reference: addAsReference.value,
  })
}

async function markUnknown(): Promise<void> {
  await send({})
}

onMounted(() => {
  void search()
  void categoriesStore.load()
})
</script>

<template>
  <div class="backdrop" role="presentation" @click.self="emit('close')">
    <div
      class="dialog"
      role="dialog"
      aria-modal="true"
      aria-label="ກຳນົດໜ້າ"
    >
      <h2>
        {{ face.person ? `ປ່ຽນປ້າຍຊື່ຂອງ ${face.person.name}` : 'ກຳນົດໜ້າທີ່ບໍ່ຮູ້ຈັກ' }}
      </h2>

      <div class="modes">
        <label>
          <input v-model="mode" type="radio" value="existing" />
          ບຸກຄົນທີ່ມີຢູ່
        </label>
        <label>
          <input v-model="mode" type="radio" value="new" />
          ບຸກຄົນໃໝ່
        </label>
      </div>

      <template v-if="mode === 'existing'">
        <form class="search" @submit.prevent="search">
          <input
            v-model="query"
            type="search"
            placeholder="ຄົ້ນຫາບຸກຄົນ"
            aria-label="ຄົ້ນຫາບຸກຄົນ"
          />
          <button type="submit">ຄົ້ນຫາ</button>
        </form>

        <LoadingState v-if="searching" message="ກຳລັງຄົ້ນຫາ…" />
        <p v-else-if="searchError" class="error" role="alert">
          {{ searchError }}
        </p>
        <p v-else-if="persons.length === 0" class="hint">ບໍ່ພົບບຸກຄົນ.</p>
        <ul v-else class="people">
          <li v-for="person in persons" :key="person.id">
            <button
              type="button"
              class="person"
              :class="{ selected: person.id === selectedPersonId }"
              @click="selectedPersonId = person.id"
            >
              <span>{{ person.name }}</span>
              <span class="category">{{
                categoriesStore.nameOf(person.category)
              }}</span>
            </button>
          </li>
        </ul>
      </template>

      <template v-else>
        <label class="field">
          <span>ຊື່</span>
          <input v-model="newName" type="text" maxlength="100" />
        </label>
        <label class="field">
          <span>ໝວດ</span>
          <select v-model="newCategory">
            <option
              v-for="item in categoriesStore.categories"
              :key="item.id"
              :value="item.key"
            >
              {{ item.name }}
            </option>
          </select>
        </label>
      </template>

      <label class="reference">
        <input v-model="addAsReference" type="checkbox" />
        ເພີ່ມໜ້ານີ້ເປັນຮູບອ້າງອິງ
      </label>

      <p v-if="error" class="error" role="alert">{{ error }}</p>

      <div class="actions">
        <button type="button" class="secondary" @click="emit('close')">
          ຍົກເລີກ
        </button>
        <button
          type="button"
          class="unknown"
          :disabled="saving"
          @click="markUnknown"
        >
          ໝາຍວ່າບໍ່ຮູ້ຈັກ
        </button>
        <button type="button" class="primary" :disabled="saving" @click="save">
          {{ saving ? 'ກຳລັງບັນທຶກ…' : 'ກຳນົດ' }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.backdrop {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: rgb(15 23 42 / 45%);
  z-index: 20;
}

.dialog {
  width: min(30rem, 100%);
  max-height: 90vh;
  overflow: auto;
  padding: 1.5rem;
  border-radius: 0.75rem;
  background: #ffffff;
  box-shadow: 0 20px 50px rgb(15 23 42 / 25%);
  display: grid;
  gap: 1rem;
}

.dialog h2 {
  margin: 0;
  font-size: 1.15rem;
}

.modes {
  display: flex;
  gap: 1.25rem;
}

.modes label,
.reference {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  color: #334155;
}

.search {
  display: flex;
  gap: 0.5rem;
}

.search input {
  flex: 1;
}

input[type='search'],
input[type='text'],
select {
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  font: inherit;
}

.search button {
  padding: 0.5rem 0.9rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  background: #ffffff;
  font: inherit;
  cursor: pointer;
}

.people {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.35rem;
  max-height: 12rem;
  overflow: auto;
}

.person {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  width: 100%;
  padding: 0.5rem 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.5rem;
  background: #ffffff;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.person.selected {
  border-color: #2563eb;
  background: #eff6ff;
}

.category {
  color: #52606d;
}

.field {
  display: grid;
  gap: 0.35rem;
  font-weight: 600;
  color: #334155;
}

.hint {
  margin: 0;
  color: #52606d;
}

.error {
  margin: 0;
  color: #b91c1c;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.actions button {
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

.unknown {
  background: #ffffff;
  border-color: #dc2626;
  color: #dc2626;
}

.primary {
  background: #2563eb;
  color: #ffffff;
}

.primary:disabled,
.unknown:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
