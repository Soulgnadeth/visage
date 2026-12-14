<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import VideoUploader from '../components/VideoUploader.vue'
import { useCategoriesStore } from '../stores/categories'
import type { VideoAnalysis } from '../types'

const router = useRouter()
const categoriesStore = useCategoriesStore()
const scope = ref<string | null>(null)

function onAnalyzed(result: VideoAnalysis): void {
  void router.push({
    path: `/video/${result.id}`,
    query: { autoplay: '1' },
  })
}

onMounted(() => {
  void categoriesStore.load()
})
</script>

<template>
  <section class="page">
    <p>
      <RouterLink to="/video" class="back-link">← ກັບໄປລາຍການ</RouterLink>
    </p>
    <h1>ວິເຄາະວິດີໂອໃໝ່</h1>
    <p>ອັບໂຫຼດວິດີໂອສັ້ນ (ສູງສຸດ 30 ວິນາທີ) ເພື່ອເບິ່ງວ່າມີໃຜປາກົດ.</p>

    <CategoryScopeSelect v-model="scope" id="video-scope" />
    <VideoUploader :category="scope" @analyzed="onAnalyzed" />
  </section>
</template>
