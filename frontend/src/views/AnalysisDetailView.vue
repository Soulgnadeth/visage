<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { deleteAnalysis, getAnalysis } from '../api/analyses'
import AssignFaceDialog from '../components/AssignFaceDialog.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import FaceList from '../components/FaceList.vue'
import FaceOverlay from '../components/FaceOverlay.vue'
import LoadingState from '../components/LoadingState.vue'
import { useToast } from '../composables/useToast'
import type { Analysis, Face } from '../types'

const route = useRoute()
const router = useRouter()
const { success, error: toastError } = useToast()

const analysis = ref<Analysis | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const hoveredId = ref<number | null>(null)
const selectedId = ref<number | null>(null)
const assignTargetId = ref<number | null>(null)
const showDelete = ref(false)
const deleting = ref(false)
const showBoxes = ref(false)

const analysisId = computed(() => Number(route.params.id))
const listLocation = computed(() => ({
  path: '/analyze',
  query: route.query.q ? { q: String(route.query.q) } : {},
}))
const activeFaceId = computed(() => hoveredId.value ?? selectedId.value)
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
}

async function load(): Promise<void> {
  if (!Number.isInteger(analysisId.value) || analysisId.value <= 0) {
    error.value = 'ບໍ່ພົບການວິເຄາະ.'
    loading.value = false
    return
  }
  loading.value = true
  error.value = null
  try {
    analysis.value = await getAnalysis(analysisId.value)
  } catch (caught) {
    error.value =
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດໂຫຼດການວິເຄາະໄດ້.'
  } finally {
    loading.value = false
  }
}

async function confirmDelete(): Promise<void> {
  if (!analysis.value) {
    return
  }
  deleting.value = true
  try {
    await deleteAnalysis(analysis.value.id)
    showDelete.value = false
    success('ລຶບການວິເຄາະແລ້ວ.')
    await router.push(listLocation.value)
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

onMounted(load)
</script>

<template>
  <section class="page">
    <p><RouterLink :to="listLocation" class="back-link">← ກັບໄປລາຍການ</RouterLink></p>

    <LoadingState v-if="loading" message="ກຳລັງໂຫຼດການວິເຄາະ…" />

    <template v-else-if="analysis">
      <div class="header">
        <div>
          <h1>{{ analysis.original_filename }}</h1>
          <p class="meta">
            {{ formatDate(analysis.created_at) }} ·
            {{ faceCount(analysis.face_count) }} · {{ analysis.model_name }}
          </p>
        </div>
        <button
          type="button"
          class="delete"
          @click="showDelete = true"
        >
          ລຶບການວິເຄາະ
        </button>
      </div>

      <p v-if="analysis.faces_skipped > 0" class="truncated" role="status">
        ຂ້າມ {{ analysis.faces_skipped }} ໜ້າ ເພາະຮອດຂີດຈຳກັດຈຳນວນໜ້າ.
      </p>

      <EmptyState
        v-if="analysis.face_count === 0"
        title="ບໍ່ພົບໜ້າ"
        message="ການວິເຄາະນີ້ບໍ່ມີໜ້າ."
      />

      <template v-else>
        <label class="boxes-toggle">
          <input v-model="showBoxes" type="checkbox" />
          ສະແດງກອບທັງໝົດ
        </label>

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

      <AssignFaceDialog
        v-if="assignTarget"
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
    </template>

    <EmptyState
      v-else
      title="ບໍ່ພົບການວິເຄາະ"
      :message="error ?? 'ບໍ່ມີການວິເຄາະນີ້.'"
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
  overflow-wrap: anywhere;
}

.meta {
  margin: 0.25rem 0 0;
  color: #52606d;
}

.delete {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid #dc2626;
  background: #ffffff;
  color: #dc2626;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.truncated {
  margin: 1rem 0 0;
  padding: 0.75rem 1rem;
  border-radius: 0.5rem;
  background: #fffbeb;
  border: 1px solid #fcd34d;
  color: #92400e;
}

.boxes-toggle {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  margin: 0;
  color: #334155;
  font-size: 0.9rem;
  cursor: pointer;
}

.result {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(14rem, 18rem);
  gap: 1.5rem;
  align-items: start;
  margin-top: 1.5rem;
}

@media (max-width: 48rem) {
  .result {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
