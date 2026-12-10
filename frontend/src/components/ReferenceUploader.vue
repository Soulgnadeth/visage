<script setup lang="ts">
import { ref } from 'vue'
import { ERROR_MESSAGES } from '../api/http'
import { uploadReferences } from '../api/persons'
import type { ReferencesUploadResult, RejectedFile } from '../types'

const MAX_FILES = 10

const props = defineProps<{ personId: number }>()

const emit = defineEmits<{
  uploaded: [result: ReferencesUploadResult]
}>()

const files = ref<File[]>([])
const uploading = ref(false)
const error = ref<string | null>(null)
const result = ref<ReferencesUploadResult | null>(null)

function onFiles(event: Event): void {
  const input = event.target as HTMLInputElement
  files.value = Array.from(input.files ?? [])
  result.value = null
  error.value =
    files.value.length > MAX_FILES
      ? `ສູງສຸດ ${MAX_FILES} ໄຟລ໌ຕໍ່ຄັ້ງ.`
      : null
}

function rejectionReason(item: RejectedFile): string {
  return ERROR_MESSAGES[item.code] ?? item.message
}

async function upload(): Promise<void> {
  if (files.value.length === 0) {
    error.value = 'ເລືອກຢ່າງໜ້ອຍໜຶ່ງຮູບ.'
    return
  }
  if (files.value.length > MAX_FILES) {
    error.value = `ສູງສຸດ ${MAX_FILES} ໄຟລ໌ຕໍ່ຄັ້ງ.`
    return
  }
  uploading.value = true
  error.value = null
  result.value = null
  try {
    result.value = await uploadReferences(props.personId, files.value)
    if (result.value.accepted.length > 0) {
      emit('uploaded', result.value)
    }
  } catch (caught) {
    error.value =
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດອັບໂຫຼດໄຟລ໌ໄດ້.'
  } finally {
    uploading.value = false
  }
}
</script>

<template>
  <div class="uploader">
    <h2>ເພີ່ມຮູບອ້າງອິງ</h2>
    <p class="hint">
      JPEG ຫຼື PNG, ສູງສຸດ {{ MAX_FILES }} ໄຟລ໌. ແຕ່ລະຮູບຕ້ອງມີໜ້າພຽງໜຶ່ງໜ້າ.
    </p>

    <div class="row">
      <input
        type="file"
        accept="image/jpeg,image/png"
        multiple
        aria-label="ຮູບອ້າງອິງ"
        @change="onFiles"
      />
      <button
        type="button"
        class="primary"
        :disabled="
          uploading || files.length === 0 || files.length > MAX_FILES
        "
        @click="upload"
      >
        {{ uploading ? 'ກຳລັງອັບໂຫຼດ…' : 'ອັບໂຫຼດ' }}
      </button>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>

    <ul v-if="result" class="results">
      <li
        v-for="item in result.accepted"
        :key="`ok-${item.filename}`"
        class="accepted"
      >
        ✓ {{ item.filename }} — ເພີ່ມແລ້ວ
      </li>
      <li
        v-for="item in result.rejected"
        :key="`no-${item.filename}`"
        class="rejected"
      >
        ✗ {{ item.filename }} — {{ rejectionReason(item) }}
      </li>
    </ul>
  </div>
</template>

<style scoped>
.uploader {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid #e2e8f0;
}

.uploader h2 {
  margin: 0 0 0.5rem;
  font-size: 1.15rem;
}

.hint {
  margin: 0 0 1rem;
  color: #52606d;
}

.row {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  flex-wrap: wrap;
}

.primary {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.primary:disabled {
  opacity: 0.6;
  cursor: default;
}

.error {
  color: #b91c1c;
}

.results {
  list-style: none;
  margin: 1rem 0 0;
  padding: 0;
  display: grid;
  gap: 0.35rem;
}

.accepted {
  color: #166534;
}

.rejected {
  color: #b91c1c;
}
</style>
