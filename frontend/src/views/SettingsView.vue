<script setup lang="ts">
import { onMounted, ref, watch } from 'vue'
import { storeToRefs } from 'pinia'
import CameraConfigForm from '../components/CameraConfigForm.vue'
import CategoryManager from '../components/CategoryManager.vue'
import LoadingState from '../components/LoadingState.vue'
import { useToast } from '../composables/useToast'
import { useSettingsStore } from '../stores/settings'

const settingsStore = useSettingsStore()
const { settings, loading, error } = storeToRefs(settingsStore)
const { success, error: toastError } = useToast()

const threshold = ref<number | ''>(0.45)
const inputError = ref<string | null>(null)
const saving = ref(false)

watch(
  settings,
  (value) => {
    if (value) {
      threshold.value = value.match_threshold
    }
  },
  { immediate: true },
)

function validated(): number | null {
  const value = threshold.value
  if (
    typeof value !== 'number' ||
    !Number.isFinite(value) ||
    value < 0 ||
    value > 1
  ) {
    return null
  }
  return value
}

async function save(): Promise<void> {
  const value = validated()
  if (value === null) {
    inputError.value = 'ໃສ່ຂີດຈຳກັດລະຫວ່າງ 0.00 ຫາ 1.00.'
    return
  }
  saving.value = true
  inputError.value = null
  try {
    await settingsStore.saveThreshold(value)
    success('ບັນທຶກການຕັ້ງຄ່າແລ້ວ.')
  } catch (caught) {
    toastError(
      caught instanceof Error ? caught.message : 'ບໍ່ສາມາດບັນທຶກການຕັ້ງຄ່າໄດ້.',
    )
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  if (!settings.value) {
    void settingsStore.load()
  }
})
</script>

<template>
  <section class="page">
    <h1>ການຕັ້ງຄ່າ</h1>

    <LoadingState v-if="loading && !settings" message="ກຳລັງໂຫຼດການຕັ້ງຄ່າ…" />

    <template v-else>
      <p v-if="error" class="error">{{ error }}</p>

      <form class="card" novalidate @submit.prevent="save">
        <h2>ຂີດຈຳກັດການຈັບຄູ່</h2>
        <p class="explain">
          ໜ້າຈະຖືກຕັ້ງຊື່ກໍ່ຕໍ່ເມື່ອຄວາມຄ້າຍຄືກັບບຸກຄົນໃນຄັງຮູບຢ່າງໜ້ອຍເທົ່າກັບຄ່ານີ້. ຄ່າຕ່ຳຈະຕັ້ງຊື່ຫຼາຍຂຶ້ນ
          (ຜິດພາດຫຼາຍຂຶ້ນ); ຄ່າສູງຈະຕັ້ງຊື່ໜ້ອຍລົງ ແຕ່ພາດຫຼາຍຂຶ້ນ. ການປ່ຽນແປງໃຊ້ກັບການວິເຄາະໃໝ່ເທົ່ານັ້ນ —
          ການວິເຄາະເກົ່າຮັກສາຂີດຈຳກັດທີ່ບັນທຶກໄວ້.
        </p>

        <div class="controls">
          <input
            v-model.number="threshold"
            type="range"
            min="0"
            max="1"
            step="0.01"
            aria-label="ຂີດຈຳກັດການຈັບຄູ່"
          />
          <input
            v-model.number="threshold"
            type="number"
            min="0"
            max="1"
            step="0.01"
            class="number"
            aria-label="ຄ່າຂີດຈຳກັດການຈັບຄູ່"
          />
        </div>

        <p v-if="inputError" class="error" role="alert">{{ inputError }}</p>

        <div class="actions">
          <button type="submit" class="save" :disabled="saving">
            {{ saving ? 'ກຳລັງບັນທຶກ…' : 'ບັນທຶກ' }}
          </button>
        </div>
      </form>

      <dl v-if="settings" class="limits">
        <dt>ຂະໜາດອັບໂຫຼດສູງສຸດ</dt>
        <dd>{{ settings.max_upload_mb }} MB</dd>
        <dt>ຈຳນວນໜ້າສູງສຸດຕໍ່ການວິເຄາະ</dt>
        <dd>{{ settings.max_faces }} (ຄົງທີ່ໃນເວີຊັນນີ້)</dd>
      </dl>
    </template>

    <section id="camera" class="camera-section">
      <CameraConfigForm />
    </section>

    <CategoryManager />
  </section>
</template>

<style scoped>
.camera-section {
  margin-top: 1.5rem;
}

.card {
  display: grid;
  gap: 1rem;
  max-width: 32rem;
  padding: 1.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
}

.card h2 {
  margin: 0;
  font-size: 1.15rem;
}

.explain {
  margin: 0;
  color: #52606d;
  line-height: 1.6;
}

.controls {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.controls input[type='range'] {
  flex: 1;
}

.number {
  width: 5.5rem;
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  font: inherit;
}

.error {
  margin: 0;
  color: #b91c1c;
}

.actions {
  display: flex;
  justify-content: flex-end;
}

.save {
  padding: 0.5rem 1.25rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.save:disabled {
  opacity: 0.6;
  cursor: default;
}

.limits {
  display: grid;
  grid-template-columns: auto 1fr;
  gap: 0.4rem 1.5rem;
  max-width: 32rem;
  margin: 1.5rem 0 0;
}

.limits dt {
  font-weight: 600;
  color: #334155;
}

.limits dd {
  margin: 0;
  color: #52606d;
}
</style>
