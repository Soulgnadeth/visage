<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import PersonForm from '../components/PersonForm.vue'
import ReferenceUploader from '../components/ReferenceUploader.vue'
import {
  deletePerson,
  deleteReference,
  getPerson,
} from '../api/persons'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import type {
  PersonDetail,
  Reference,
  ReferencesUploadResult,
} from '../types'

const categoriesStore = useCategoriesStore()

const route = useRoute()
const router = useRouter()
const { success, error: toastError } = useToast()

const person = ref<PersonDetail | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const editing = ref(false)
const showDeletePerson = ref(false)
const referenceToDelete = ref<Reference | null>(null)
const deleting = ref(false)

const personId = computed(() => Number(route.params.id))

async function load(): Promise<void> {
  if (!Number.isInteger(personId.value) || personId.value <= 0) {
    error.value = 'ບໍ່ພົບບຸກຄົນ.'
    loading.value = false
    return
  }
  // Keep the page mounted when refreshing after an edit/upload so the
  // uploader's per-file results stay visible.
  if (!person.value) {
    loading.value = true
  }
  error.value = null
  try {
    person.value = await getPerson(personId.value)
  } catch (caught) {
    error.value =
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດໂຫຼດບຸກຄົນໄດ້.'
  } finally {
    loading.value = false
  }
}

function onSaved(): void {
  editing.value = false
  success('ອັບເດດບຸກຄົນແລ້ວ.')
  void load()
}

function onUploaded(result: ReferencesUploadResult): void {
  const count = result.accepted.length
  success(`ເພີ່ມ ${count} ຮູບອ້າງອິງແລ້ວ.`)
  void load()
}

async function confirmDeletePerson(): Promise<void> {
  if (!person.value) {
    return
  }
  deleting.value = true
  try {
    await deletePerson(person.value.id)
    showDeletePerson.value = false
    success('ລຶບບຸກຄົນແລ້ວ.')
    await router.push('/people')
  } catch (caught) {
    toastError(
      caught instanceof Error ? caught.message : 'ບໍ່ສາມາດລຶບບຸກຄົນໄດ້.',
    )
  } finally {
    deleting.value = false
  }
}

async function confirmDeleteReference(): Promise<void> {
  if (!person.value || !referenceToDelete.value) {
    return
  }
  deleting.value = true
  try {
    await deleteReference(person.value.id, referenceToDelete.value.id)
    referenceToDelete.value = null
    success('ລຶບຮູບອ້າງອິງແລ້ວ.')
    void load()
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດລຶບຮູບອ້າງອິງໄດ້.',
    )
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  void categoriesStore.load()
  load()
})
</script>

<template>
  <section class="page">
    <p><RouterLink to="/people">← ທຸກບຸກຄົນ</RouterLink></p>

    <LoadingState v-if="loading" message="ກຳລັງໂຫຼດບຸກຄົນ…" />

    <template v-else-if="person">
      <div class="header">
        <div>
          <h1>{{ person.name }}</h1>
          <p class="meta">
            {{ categoriesStore.nameOf(person.category) }} ·
            {{ person.reference_count }} ຮູບອ້າງອິງ
          </p>
        </div>
        <div class="actions">
          <button type="button" class="button" @click="editing = !editing">
            {{ editing ? 'ປິດ' : 'ແກ້ໄຂ' }}
          </button>
          <button
            type="button"
            class="button danger"
            @click="showDeletePerson = true"
          >
            ລຶບບຸກຄົນ
          </button>
        </div>
      </div>

      <p v-if="person.notes" class="notes">{{ person.notes }}</p>

      <PersonForm
        v-if="editing"
        :person="person"
        @saved="onSaved"
        @cancel="editing = false"
      />

      <h2>ຮູບອ້າງອິງ</h2>
      <p class="hint">
        ຮູບດຽວກໍ່ພຽງພໍ; ແນະນຳ 3–5 ຮູບທີ່ຫຼາກຫຼາຍ (ມຸມ ແລະ ແສງຕ່າງກັນ)
        ເພື່ອຄວາມແມ່ນຍຳທີ່ດີຂຶ້ນ.
      </p>
      <EmptyState
        v-if="person.references.length === 0"
        title="ຍັງບໍ່ມີຮູບອ້າງອິງ"
        message="ເພີ່ມຮູບໃນໜ້ານີ້ ເພື່ອໃຫ້ຮູ້ຈັກບຸກຄົນນີ້."
      />
      <ul v-else class="references">
        <li
          v-for="reference in person.references"
          :key="reference.id"
          class="reference"
        >
          <a :href="reference.image_url" target="_blank" rel="noopener">
            <img
              :src="reference.thumb_url"
              :alt="`ຮູບອ້າງອິງຂອງ ${person.name}`"
              class="thumb"
            />
          </a>
          <button
            type="button"
            class="remove"
            @click="referenceToDelete = reference"
          >
            ລຶບອອກ
          </button>
        </li>
      </ul>

      <ReferenceUploader :person-id="person.id" @uploaded="onUploaded" />

      <ConfirmDialog
        :open="showDeletePerson"
        title="ລຶບບຸກຄົນ?"
        :message="`ລຶບ ${person.name} ແລະ ຮູບອ້າງອິງທັງໝົດ. ການວິເຄາະທີ່ອ້າງເຖິງຈະສະແດງ “ບໍ່ຮູ້ຈັກ”.`"
        confirm-label="ລຶບ"
        @cancel="showDeletePerson = false"
        @confirm="confirmDeletePerson"
      />
      <ConfirmDialog
        :open="referenceToDelete !== null"
        title="ລຶບຮູບອ້າງອິງ?"
        message="ການຮູ້ຈັກຈະບໍ່ໃຊ້ຮູບນີ້ອີກ."
        confirm-label="ລຶບອອກ"
        @cancel="referenceToDelete = null"
        @confirm="confirmDeleteReference"
      />
    </template>

    <EmptyState
      v-else
      title="ບໍ່ພົບບຸກຄົນ"
      :message="error ?? 'ບໍ່ມີບຸກຄົນນີ້.'"
    />
  </section>
</template>

<style scoped>
.header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.header h1 {
  margin: 0;
}

.meta {
  margin: 0.25rem 0 0;
  color: #52606d;
}

.notes {
  color: #334155;
  line-height: 1.6;
}

.hint {
  margin: 0.25rem 0 0.75rem;
  color: #64748b;
  font-size: 0.9rem;
}

.actions {
  display: flex;
  gap: 0.5rem;
}

.button {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #ffffff;
  color: #2563eb;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.button.danger {
  border-color: #dc2626;
  color: #dc2626;
}

.reference {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.remove {
  padding: 0.25rem 0.5rem;
  border-radius: 0.375rem;
  border: 1px solid #cbd5e1;
  background: #ffffff;
  color: #b91c1c;
  font: inherit;
  font-size: 0.85rem;
  cursor: pointer;
}

.references {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.75rem;
  grid-template-columns: repeat(auto-fill, minmax(8rem, 1fr));
}

.references a {
  display: block;
}

.thumb {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border-radius: 0.5rem;
  border: 1px solid #e2e8f0;
  background: #f1f5f9;
}
</style>
