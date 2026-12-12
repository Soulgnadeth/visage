<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { RouterLink } from 'vue-router'
import { deleteAnalysis, getAnalysis } from '../api/analyses'
import { listPersons } from '../api/persons'
import AssignFaceDialog from '../components/AssignFaceDialog.vue'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import FaceList from '../components/FaceList.vue'
import FaceOverlay from '../components/FaceOverlay.vue'
import ImageUploader from '../components/ImageUploader.vue'
import LoadingState from '../components/LoadingState.vue'
import { useToast } from '../composables/useToast'
import { useAnalysesStore } from '../stores/analyses'
import { useCategoriesStore } from '../stores/categories'
import { useSettingsStore } from '../stores/settings'
import type { Analysis, AnalysisSummary, Face } from '../types'

const HISTORY_PAGE_SIZE = 100

const settingsStore = useSettingsStore()
const analysesStore = useAnalysesStore()
const categoriesStore = useCategoriesStore()
const {
  analyses,
  loading: historyLoading,
  error: historyError,
} = storeToRefs(analysesStore)
const { success, error: toastError } = useToast()
const analysis = ref<Analysis | null>(null)
const hoveredId = ref<number | null>(null)
const selectedId = ref<number | null>(null)
const assignTargetId = ref<number | null>(null)
const galleryCount = ref<number | null>(null)
const openingId = ref<number | null>(null)
const showDelete = ref(false)
const deleting = ref(false)
const showBoxes = ref(false)
const scope = ref<string | null>(null)

const activeFaceId = computed(() => hoveredId.value ?? selectedId.value)
const galleryEmpty = computed(() => galleryCount.value === 0)
const assignTarget = computed(
  () =>
    analysis.value?.faces.find((face) => face.id === assignTargetId.value) ??
    null,
)

function formatDate(value: string): string {
  const iso = value.endsWith('Z') ? value : `${value}Z`
  return new Intl.DateTimeFormat('lo-LA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(iso))
}

function faceCount(count: number): string {
  return `${count} ໜ້າ`
}

function onAnalyzed(result: Analysis): void {
  analysis.value = result
  hoveredId.value = null
  selectedId.value = null
  assignTargetId.value = null
  void loadHistory()
}

function onLabeled(face: Face): void {
  if (analysis.value) {
    analysis.value = {
      ...analysis.value,
      faces: analysis.value.faces.map((item) =>
        item.id === face.id ? face : item,
      ),
    }
  }
  assignTargetId.value = null
  success('ອັບເດດປ້າຍຊື່ແລ້ວ.')
  void loadGalleryCount()
}

async function openAnalysis(summary: AnalysisSummary): Promise<void> {
  openingId.value = summary.id
  try {
    analysis.value = await getAnalysis(summary.id)
    hoveredId.value = null
    selectedId.value = null
    assignTargetId.value = null
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດໂຫຼດການວິເຄາະໄດ້.',
    )
  } finally {
    openingId.value = null
  }
}

function loadHistory(): void {
  void analysesStore.load({ page: 1, page_size: HISTORY_PAGE_SIZE })
}

async function confirmDelete(): Promise<void> {
  if (!analysis.value) {
    return
  }
  deleting.value = true
  try {
    await deleteAnalysis(analysis.value.id)
    showDelete.value = false
    analysis.value = null
    success('ລຶບການວິເຄາະແລ້ວ.')
    loadHistory()
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດລຶບການວິເຄາະໄດ້.',
    )
  } finally {
    deleting.value = false
  }
}

async function loadGalleryCount(): Promise<void> {
  try {
    const page = await listPersons({ page: 1, page_size: 1 })
    galleryCount.value = page.total
  } catch {
    galleryCount.value = null
  }
}

onMounted(() => {
  if (!settingsStore.settings) {
    void settingsStore.load()
  }
  void categoriesStore.load()
  void loadGalleryCount()
  loadHistory()
})
</script>

<template>
  <section class="page">
    <h1>ວິເຄາະ</h1>
    <p>ອັບໂຫຼດຮູບ ເພື່ອກວດພົບ ແລະ ຮູ້ຈັກໜ້າ.</p>

    <CategoryScopeSelect v-model="scope" id="analyze-scope" />

    <ImageUploader
      :max-upload-mb="settingsStore.settings?.max_upload_mb ?? 10"
      :category="scope"
      @analyzed="onAnalyzed"
    />

    <template v-if="analysis">
      <p class="summary">
        ວິເຄາະສຳເລັດ: ພົບ {{ analysis.face_count }} ໜ້າ · ຂອບເຂດ:
        {{ categoriesStore.scopeLabel(analysis.category_used) }}.
        <button
          type="button"
          class="delete"
          :disabled="deleting"
          @click="showDelete = true"
        >
          ລຶບການວິເຄາະ
        </button>
      </p>

      <p v-if="analysis.faces_skipped > 0" class="truncated" role="status">
        ຂ້າມ {{ analysis.faces_skipped }} ໜ້າ ເພາະຮອດຂີດຈຳກັດ
        {{ settingsStore.settings?.max_faces ?? 50 }} ໜ້າ.
      </p>

      <EmptyState
        v-if="analysis.face_count === 0"
        title="ບໍ່ພົບໜ້າ"
        message="ບັນທຶກການວິເຄາະແລ້ວ ແຕ່ບໍ່ພົບໜ້າ. ລອງໃຊ້ຮູບທີ່ຊັດເຈນ ແລະ ເຫັນໜ້າຊັດ."
      />

      <template v-else>
        <label class="boxes-toggle">
          <input v-model="showBoxes" type="checkbox" />
          ສະແດງກອບທັງໝົດ
        </label>

        <p v-if="galleryEmpty" class="gallery-hint">
          ທຸກໜ້າເປັນ “ບໍ່ຮູ້ຈັກ”.
          <RouterLink to="/people">ເພີ່ມບຸກຄົນໃນຄັງຮູບ</RouterLink>
          ເພື່ອໃຫ້ຮູ້ຈັກໄດ້.
        </p>

        <div class="result">
          <FaceOverlay
            :image-url="analysis.image_url"
            :width="analysis.width"
            :height="analysis.height"
            :faces="analysis.faces"
            :alt="analysis.original_filename"
            :active-face-id="activeFaceId"
            :show-all="showBoxes"
            @hover="hoveredId = $event"
            @select="selectedId = $event"
          />
          <FaceList
            :faces="analysis.faces"
            :active-face-id="activeFaceId"
            @hover="hoveredId = $event"
            @select="selectedId = $event"
            @assign="assignTargetId = $event"
          />
        </div>
      </template>
    </template>

    <AssignFaceDialog
      v-if="analysis && assignTarget"
      :analysis-id="analysis.id"
      :face="assignTarget"
      @close="assignTargetId = null"
      @labeled="onLabeled"
    />

    <ConfirmDialog
      :open="showDelete"
      title="ລຶບການວິເຄາະ?"
      message="ລຶບການວິເຄາະ, ໜ້າ ແລະ ໄຟລ໌ທັງໝົດ. ບໍ່ສາມາດກູ້ຄືນໄດ້."
      confirm-label="ລຶບ"
      @cancel="showDelete = false"
      @confirm="confirmDelete"
    />

    <section class="history">
      <h2>ປະຫວັດການວິເຄາະ</h2>

      <p v-if="historyError" class="error" role="alert">
        {{ historyError }}
      </p>
      <LoadingState v-if="historyLoading" message="ກຳລັງໂຫຼດປະຫວັດ…" />
      <EmptyState
        v-else-if="analyses.length === 0"
        title="ຍັງບໍ່ມີການວິເຄາະ"
        message="ອັບໂຫຼດຮູບຂ້າງເທິງ ເພື່ອເລີ່ມຕົ້ນ."
      />
      <ul v-else class="items">
        <li v-for="item in analyses" :key="item.id">
          <button
            type="button"
            class="item"
            :disabled="openingId === item.id"
            @click="openAnalysis(item)"
          >
            <img
              v-if="item.thumb_url"
              :src="item.thumb_url"
              :alt="item.original_filename"
              class="thumb"
            />
            <span v-else class="thumb placeholder" aria-hidden="true" />
            <span class="meta">
              <strong>{{ formatDate(item.created_at) }}</strong>
              <span>{{ faceCount(item.face_count) }}</span>
              <span>
                ຂອບເຂດ:
                {{ categoriesStore.scopeLabel(item.category_used) }}
              </span>
            </span>
          </button>
        </li>
      </ul>
    </section>
  </section>
</template>

<style scoped>
.summary {
  margin: 1.5rem 0 1rem;
  color: #334155;
}

.delete {
  margin-left: 0.5rem;
  padding: 0.25rem 0.6rem;
  border: 1px solid #b91c1c;
  border-radius: 0.4rem;
  background: #ffffff;
  color: #b91c1c;
  font: inherit;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}

.delete:disabled {
  opacity: 0.6;
  cursor: default;
}

.truncated {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  background: #fffbeb;
  border: 1px solid #fcd34d;
  color: #92400e;
}

.gallery-hint {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  background: #fffbeb;
  border: 1px solid #fcd34d;
  color: #92400e;
}

.gallery-hint a {
  color: #92400e;
  font-weight: 600;
}

.boxes-toggle {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  margin: 0 0 1rem;
  color: #334155;
  font-size: 0.9rem;
  cursor: pointer;
}

.result {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(14rem, 18rem);
  gap: 1.5rem;
  align-items: start;
}

.history {
  margin-top: 2.5rem;
}

.error {
  margin: 0 0 1rem;
  color: #b91c1c;
}

.items {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.75rem;
}

.item {
  display: flex;
  align-items: center;
  gap: 1rem;
  width: 100%;
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
  color: inherit;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.item:hover {
  border-color: #2563eb;
}

.item:disabled {
  opacity: 0.6;
  cursor: default;
}

.thumb {
  width: 6rem;
  height: 4.5rem;
  object-fit: cover;
  border-radius: 0.5rem;
  background: #f1f5f9;
}

.placeholder {
  display: block;
}

.meta {
  display: grid;
  gap: 0.2rem;
  color: #52606d;
  font-size: 0.9rem;
}

.meta strong {
  color: #334155;
}

@media (max-width: 48rem) {
  .result {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
