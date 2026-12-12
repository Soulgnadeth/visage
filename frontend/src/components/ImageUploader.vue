<script setup lang="ts">
import { ref } from 'vue'
import { analyzeImage } from '../api/analyses'
import { ApiError } from '../api/http'
import type { Analysis } from '../types'
import LoadingState from './LoadingState.vue'

const ACCEPTED_TYPES = ['image/jpeg', 'image/png']

const props = withDefaults(
  defineProps<{ maxUploadMb?: number; category?: string | null }>(),
  {
    maxUploadMb: 10,
    category: null,
  },
)

const emit = defineEmits<{
  analyzed: [analysis: Analysis]
}>()

const fileInput = ref<HTMLInputElement | null>(null)
const file = ref<File | null>(null)
const dragging = ref(false)
const uploading = ref(false)
const error = ref<string | null>(null)

function validate(candidate: File): string | null {
  if (!ACCEPTED_TYPES.includes(candidate.type)) {
    return 'ຮອງຮັບສະເພາະຮູບ JPEG ແລະ PNG.'
  }
  if (candidate.size > props.maxUploadMb * 1024 * 1024) {
    return `ຮູບໃຫຍ່ເກີນຂີດຈຳກັດ ${props.maxUploadMb} MB.`
  }
  return null
}

function choose(candidate: File | undefined): void {
  if (!candidate) {
    return
  }
  const problem = validate(candidate)
  error.value = problem
  file.value = problem ? null : candidate
}

function onFiles(event: Event): void {
  const input = event.target as HTMLInputElement
  choose(input.files?.[0])
}

function onDrop(event: DragEvent): void {
  dragging.value = false
  choose(event.dataTransfer?.files?.[0])
}

function formatSize(bytes: number): string {
  const mb = bytes / (1024 * 1024)
  return mb >= 1
    ? `${mb.toFixed(1)} MB`
    : `${Math.max(1, Math.round(bytes / 1024))} KB`
}

async function analyze(): Promise<void> {
  if (!file.value || uploading.value) {
    return
  }
  uploading.value = true
  error.value = null
  try {
    emit('analyzed', await analyzeImage(file.value, props.category))
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'UNSUPPORTED_MEDIA') {
      error.value = 'ຮູບບໍ່ຮອງຮັບ ຫຼື ເສຍຫາຍ.'
    } else {
      error.value =
        caught instanceof Error
          ? caught.message
          : 'ບໍ່ສາມາດວິເຄາະຮູບໄດ້.'
    }
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <div class="uploader">
    <div
      class="dropzone"
      :class="{ dragging, disabled: uploading }"
      @dragover.prevent
      @dragenter.prevent="dragging = true"
      @dragleave.prevent="dragging = false"
      @drop.prevent="onDrop"
    >
      <p class="hint">ລາກ ແລະ ວາງຮູບ JPEG ຫຼື PNG ທີ່ນີ້, ຫຼື</p>
      <button
        type="button"
        class="choose"
        :disabled="uploading"
        @click="fileInput?.click()"
      >
        ເລືອກຮູບ
      </button>
      <input
        ref="fileInput"
        type="file"
        class="hidden-input"
        accept="image/jpeg,image/png"
        aria-label="ຮູບທີ່ຈະວິເຄາະ"
        :disabled="uploading"
        @change="onFiles"
      />
    </div>

    <p v-if="file" class="selected">
      ເລືອກແລ້ວ: {{ file.name }} ({{ formatSize(file.size) }})
    </p>
    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <LoadingState v-if="uploading" message="ກຳລັງວິເຄາະຮູບ…" />

    <button
      type="button"
      class="analyze"
      :disabled="!file || uploading"
      @click="analyze"
    >
      ວິເຄາະຮູບ
    </button>
  </div>
</template>

<style scoped>
.uploader {
  display: grid;
  gap: 1rem;
  max-width: 34rem;
}

.dropzone {
  display: grid;
  justify-items: center;
  gap: 0.75rem;
  padding: 2rem;
  border: 2px dashed #cbd5e1;
  border-radius: 0.75rem;
  background: #f8fafc;
  text-align: center;
}

.dropzone.dragging {
  border-color: #2563eb;
  background: #eff6ff;
}

.dropzone.disabled {
  opacity: 0.6;
}

.hint {
  margin: 0;
  color: #52606d;
}

.choose {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #ffffff;
  color: #2563eb;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.hidden-input {
  display: none;
}

.selected {
  margin: 0;
  color: #334155;
}

.error {
  margin: 0;
  color: #b91c1c;
}

.analyze {
  justify-self: start;
  padding: 0.6rem 1.25rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.analyze:disabled {
  opacity: 0.6;
  cursor: default;
}
</style>
