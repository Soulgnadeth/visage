<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import ImageUploader from '../components/ImageUploader.vue'
import { useCategoriesStore } from '../stores/categories'
import { useSettingsStore } from '../stores/settings'
import type { Analysis } from '../types'

const router = useRouter()
const settingsStore = useSettingsStore()
const categoriesStore = useCategoriesStore()
const scope = ref<string | null>(null)

function onAnalyzed(result: Analysis): void {
  void router.push(`/analyses/${result.id}`)
}

onMounted(() => {
  if (!settingsStore.settings) {
    void settingsStore.load()
  }
  void categoriesStore.load()
})
</script>

<template>
  <section class="page">
    <p>
      <RouterLink to="/analyze" class="back-link">← ກັບໄປລາຍການ</RouterLink>
    </p>
    <h1>ວິເຄາະຮູບໃໝ່</h1>
    <p>ອັບໂຫຼດຮູບ ເພື່ອກວດພົບ ແລະ ຮູ້ຈັກໜ້າ.</p>

    <CategoryScopeSelect v-model="scope" id="analyze-scope" />

    <ImageUploader
      :max-upload-mb="settingsStore.settings?.max_upload_mb ?? 10"
      :category="scope"
      @analyzed="onAnalyzed"
    />
  </section>
</template>
