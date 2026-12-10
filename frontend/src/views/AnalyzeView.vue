<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { listPersons } from '../api/persons'
import AssignFaceDialog from '../components/AssignFaceDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import FaceList from '../components/FaceList.vue'
import FaceOverlay from '../components/FaceOverlay.vue'
import ImageUploader from '../components/ImageUploader.vue'
import { useToast } from '../composables/useToast'
import { useSettingsStore } from '../stores/settings'
import type { Analysis, Face } from '../types'

const settingsStore = useSettingsStore()
const { success } = useToast()
const analysis = ref<Analysis | null>(null)
const hoveredId = ref<number | null>(null)
const selectedId = ref<number | null>(null)
const assignTargetId = ref<number | null>(null)
const galleryCount = ref<number | null>(null)

const activeFaceId = computed(() => hoveredId.value ?? selectedId.value)
const galleryEmpty = computed(() => galleryCount.value === 0)
const assignTarget = computed(
  () =>
    analysis.value?.faces.find((face) => face.id === assignTargetId.value) ??
    null,
)

function onAnalyzed(result: Analysis): void {
  analysis.value = result
  hoveredId.value = null
  selectedId.value = null
  assignTargetId.value = null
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
  void loadGalleryCount()
})
</script>

<template>
  <section class="page">
    <h1>ວິເຄາະ</h1>
    <p>ອັບໂຫຼດຮູບ ເພື່ອກວດພົບ ແລະ ຮູ້ຈັກໜ້າ.</p>

    <ImageUploader
      :max-upload-mb="settingsStore.settings?.max_upload_mb ?? 10"
      @analyzed="onAnalyzed"
    />

    <template v-if="analysis">
      <p class="summary">
        ວິເຄາະສຳເລັດ: ພົບ {{ analysis.face_count }} ໜ້າ.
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
  </section>
</template>

<style scoped>
.summary {
  margin: 1.5rem 0 1rem;
  color: #334155;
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

.result {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(14rem, 18rem);
  gap: 1.5rem;
  align-items: start;
}

@media (max-width: 48rem) {
  .result {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
