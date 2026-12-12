<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { getCameraConfig, saveCameraConfig } from '../api/camera'
import { useToast } from '../composables/useToast'
import type { CameraConfig } from '../types'

const emit = defineEmits<{ saved: [config: CameraConfig] }>()
const { success } = useToast()
const config = ref<CameraConfig | null>(null)
const ip = ref('')
const user = ref('')
const password = ref('')
const loading = ref(false)
const saving = ref(false)
const error = ref<string | null>(null)

function message(caught: unknown, fallback: string): string {
  return caught instanceof Error ? caught.message : fallback
}

async function load(): Promise<void> {
  loading.value = true
  error.value = null
  try {
    config.value = await getCameraConfig()
    ip.value = config.value.ip ?? ''
    user.value = config.value.user ?? ''
  } catch (caught) {
    error.value = message(
      caught,
      'ບໍ່ສາມາດໂຫຼດການຕັ້ງຄ່າກ້ອງໄດ້.',
    )
  } finally {
    loading.value = false
  }
}

async function save(): Promise<void> {
  if (saving.value) {
    return
  }
  saving.value = true
  error.value = null
  try {
    config.value = await saveCameraConfig({
      ip: ip.value,
      user: user.value,
      password: password.value || null,
    })
    ip.value = config.value.ip
    user.value = config.value.user
    password.value = ''
    success('ບັນທຶກການຕັ້ງຄ່າກ້ອງແລ້ວ.')
    emit('saved', config.value)
  } catch (caught) {
    error.value = message(
      caught,
      'ບໍ່ສາມາດບັນທຶກການຕັ້ງຄ່າກ້ອງໄດ້.',
    )
  } finally {
    saving.value = false
  }
}

onMounted(() => {
  void load()
})
</script>

<template>
  <form class="camera-form" novalidate @submit.prevent="save">
    <h2>ການຕັ້ງຄ່າກ້ອງ</h2>
    <p class="explain">
      ທີ່ຢູ່ IP, ຊື່ຜູ້ໃຊ້ ແລະ ລະຫັດຜ່ານຂອງກ້ອງ. ລະຫັດຜ່ານຖືກເກັບໃນເຄື່ອງ
      ແລະ ບໍ່ຖືກສະແດງກັບ.
    </p>
    <div class="camera-grid">
      <label>
        IP
        <input
          v-model="ip"
          type="text"
          maxlength="100"
          :disabled="loading"
        />
      </label>
      <label>
        ຊື່ຜູ້ໃຊ້
        <input
          v-model="user"
          type="text"
          maxlength="100"
          :disabled="loading"
        />
      </label>
      <label>
        ລະຫັດຜ່ານ
        <input
          v-model="password"
          type="password"
          maxlength="200"
          autocomplete="new-password"
          placeholder="ປ່ອຍວ່າງ = ບໍ່ປ່ຽນ"
          :disabled="loading"
        />
      </label>
    </div>
    <p class="status">
      {{
        config?.password_set
          ? 'ມີລະຫັດຜ່ານແລ້ວ'
          : 'ຍັງບໍ່ມີລະຫັດຜ່ານ'
      }}
    </p>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <button type="submit" class="save" :disabled="saving || loading">
      {{ saving ? 'ກຳລັງບັນທຶກ…' : 'ບັນທຶກການຕັ້ງຄ່າກ້ອງ' }}
    </button>
  </form>
</template>

<style scoped>
.camera-form {
  display: grid;
  gap: 0.9rem;
  max-width: 44rem;
  padding: 1.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
}

.camera-form h2 {
  margin: 0;
  font-size: 1.15rem;
}

.explain {
  margin: 0;
  color: #52606d;
  line-height: 1.6;
}

.camera-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
}

.camera-grid label {
  display: grid;
  gap: 0.3rem;
  font-size: 0.9rem;
  font-weight: 600;
  color: #334155;
}

.camera-grid input {
  padding: 0.5rem 0.65rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.45rem;
  font: inherit;
}

.status {
  margin: 0;
  color: #52606d;
  font-size: 0.85rem;
}

.save {
  justify-self: start;
  padding: 0.5rem 1rem;
  border: 1px solid #2563eb;
  border-radius: 0.5rem;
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

.error {
  margin: 0;
  color: #b91c1c;
}

@media (max-width: 48rem) {
  .camera-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
