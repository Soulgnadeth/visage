<script setup lang="ts">
import { onMounted, ref } from 'vue'
import {
  createCategory,
  deleteCategory,
  renameCategory,
} from '../api/categories'
import ConfirmDialog from './ConfirmDialog.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import type { CategoryRecord } from '../types'

const store = useCategoriesStore()
const { success, error: toastError } = useToast()
const newName = ref('')
const editingId = ref<number | null>(null)
const editName = ref('')
const saving = ref(false)
const error = ref<string | null>(null)
const deleteTarget = ref<CategoryRecord | null>(null)

function message(caught: unknown, fallback: string): string {
  return caught instanceof Error ? caught.message : fallback
}

onMounted(() => {
  void store.load()
})

async function add(): Promise<void> {
  const name = newName.value.trim()
  if (!name) {
    return
  }
  saving.value = true
  error.value = null
  try {
    await createCategory(name)
    newName.value = ''
    success('ເພີ່ມໝວດແລ້ວ.')
    await store.load(true)
  } catch (caught) {
    error.value = message(caught, 'ບໍ່ສາມາດເພີ່ມໝວດໄດ້.')
  } finally {
    saving.value = false
  }
}

function startRename(category: CategoryRecord): void {
  editingId.value = category.id
  editName.value = category.name
}

async function saveRename(): Promise<void> {
  if (editingId.value === null) {
    return
  }
  saving.value = true
  error.value = null
  try {
    await renameCategory(editingId.value, editName.value.trim())
    editingId.value = null
    success('ປ່ຽນຊື່ໝວດແລ້ວ.')
    await store.load(true)
  } catch (caught) {
    error.value = message(caught, 'ບໍ່ສາມາດປ່ຽນຊື່ໝວດໄດ້.')
  } finally {
    saving.value = false
  }
}

async function confirmDelete(): Promise<void> {
  if (!deleteTarget.value || saving.value) {
    return
  }
  saving.value = true
  error.value = null
  try {
    await deleteCategory(deleteTarget.value.id)
    deleteTarget.value = null
    success('ລຶບໝວດແລ້ວ.')
    await store.load(true)
  } catch (caught) {
    toastError(message(caught, 'ບໍ່ສາມາດລຶບໝວດໄດ້.'))
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="category-manager">
    <h2>ໝວດບຸກຄົນ</h2>
    <p class="explain">
      ໝວດທີ່ໃຊ້ໃນຟອມບຸກຄົນ. ປ່ຽນຊື່ສະແດງໄດ້; ລຶບໄດ້ສະເພາະໝວດທີ່ບໍ່ມີຄົນໃຊ້.
    </p>

    <form class="add" @submit.prevent="add">
      <input
        v-model="newName"
        type="text"
        maxlength="50"
        placeholder="ຊື່ໝວດໃໝ່"
        aria-label="ຊື່ໝວດໃໝ່"
      />
      <button type="submit" class="primary" :disabled="saving">
        ເພີ່ມໝວດ
      </button>
    </form>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <ul class="categories">
      <li
        v-for="category in store.categories"
        :key="category.id"
        class="category"
      >
        <template v-if="editingId === category.id">
          <input
            v-model="editName"
            type="text"
            maxlength="50"
            aria-label="ຊື່ໝວດ"
          />
          <button type="button" class="primary" @click="saveRename">
            ບັນທຶກ
          </button>
          <button
            type="button"
            class="secondary"
            @click="editingId = null"
          >
            ຍົກເລີກ
          </button>
        </template>
        <template v-else>
          <span class="name">{{ category.name }}</span>
          <span class="count">{{ category.person_count }} ຄົນ</span>
          <button
            type="button"
            class="secondary"
            @click="startRename(category)"
          >
            ປ່ຽນຊື່
          </button>
          <button
            type="button"
            class="danger"
            @click="deleteTarget = category"
          >
            ລຶບ
          </button>
        </template>
      </li>
    </ul>

    <ConfirmDialog
      :open="deleteTarget !== null"
      title="ລຶບໝວດ?"
      :message="
        deleteTarget
          ? `ລຶບໝວດ “${deleteTarget.name}”? ຖ້າຍັງມີຄົນໃຊ້ ຈະລຶບບໍ່ໄດ້.`
          : ''
      "
      confirm-label="ລຶບ"
      @cancel="deleteTarget = null"
      @confirm="confirmDelete"
    />
</section>
</template>

<style scoped>
.category-manager {
  display: grid;
  gap: 0.9rem;
  max-width: 44rem;
  margin-top: 1.5rem;
  padding: 1.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
}

.category-manager h2 {
  margin: 0;
  font-size: 1.15rem;
}

.explain {
  margin: 0;
  color: #52606d;
  line-height: 1.6;
}

.add {
  display: flex;
  gap: 0.75rem;
}

input {
  flex: 1;
  padding: 0.5rem 0.65rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.45rem;
  font: inherit;
}

.categories {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.5rem;
}

.category {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
  padding: 0.5rem 0.6rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.5rem;
}

.name {
  font-weight: 600;
}

.count {
  margin-right: auto;
  color: #52606d;
  font-size: 0.85rem;
}

button {
  padding: 0.35rem 0.8rem;
  border-radius: 0.45rem;
  border: 1px solid transparent;
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
}

.primary {
  background: #2563eb;
  color: #ffffff;
}

.secondary {
  background: #f1f5f9;
  color: #334155;
}

.danger {
  background: #ffffff;
  border-color: #b91c1c;
  color: #b91c1c;
}

button:disabled {
  opacity: 0.6;
  cursor: default;
}

.error {
  margin: 0;
  color: #b91c1c;
}
</style>
