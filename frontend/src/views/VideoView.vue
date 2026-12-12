<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { deleteVideoAnalysis, getVideoAnalysis } from '../api/videos'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import VideoUploader from '../components/VideoUploader.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import { useVideosStore } from '../stores/videos'
import type {
  VideoAnalysis,
  VideoAnalysisSummary,
  VideoPerson,
} from '../types'

const store = useVideosStore()
const categoriesStore = useCategoriesStore()
const { success, error: toastError } = useToast()
const analysis = ref<VideoAnalysis | null>(null)
const detailLoading = ref(false)
const showDelete = ref(false)
const deleting = ref(false)
const scope = ref<string | null>(null)

function onAnalyzed(result: VideoAnalysis): void {
  analysis.value = result
  void store.load({ page: 1, page_size: 10 })
}

async function open(summary: VideoAnalysisSummary): Promise<void> {
  detailLoading.value = true
  try {
    analysis.value = await getVideoAnalysis(summary.id)
  } catch {
    analysis.value = null
  } finally {
    detailLoading.value = false
  }
}

async function confirmDelete(): Promise<void> {
  if (!analysis.value) {
    return
  }
  deleting.value = true
  try {
    await deleteVideoAnalysis(analysis.value.id)
    showDelete.value = false
    analysis.value = null
    success('ລຶບວິດີໂອແລ້ວ.')
    void store.load({ page: 1, page_size: 10 })
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດລຶບວິດີໂອໄດ້.',
    )
  } finally {
    deleting.value = false
  }
}

function seconds(ms: number): string {
  return `${(ms / 1000).toFixed(1)} s`
}

function score(person: VideoPerson): string {
  return person.best_similarity === null
    ? '—'
    : `${Math.round(person.best_similarity * 100)}%`
}

function timeRange(person: VideoPerson): string {
  return `${seconds(person.first_seen_ms)} – ${seconds(person.last_seen_ms)}`
}

function thresholdPercent(value: number): string {
  return `${Math.round(value * 100)}%`
}

function formatDate(value: string): string {
  const iso = /[zZ]|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`
  return new Intl.DateTimeFormat('lo-LA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(iso))
}

onMounted(() => {
  void store.load({ page: 1, page_size: 10 })
  void categoriesStore.load()
})
</script>

<template>
  <section class="page">
    <h1>ວິດີໂອ</h1>
    <p>ອັບໂຫຼດວິດີໂອສັ້ນ (ສູງສຸດ 30 ວິນາທີ) ເພື່ອເບິ່ງວ່າມີໃຜປາກົດ.</p>

    <CategoryScopeSelect v-model="scope" id="video-scope" />

    <VideoUploader :category="scope" @analyzed="onAnalyzed" />

    <LoadingState v-if="detailLoading" message="ກຳລັງໂຫຼດວິດີໂອ…" />

    <template v-if="analysis">
      <div class="result">
        <video
          class="player"
          :src="analysis.video_url"
          controls
          preload="metadata"
        />
        <div>
          <p class="summary">
            {{ seconds(analysis.duration_ms) }} · ວິເຄາະ
            {{ analysis.frames_analyzed }} frame · ຂີດຈຳກັດ
            {{ thresholdPercent(analysis.threshold_used) }} · ຂອບເຂດ:
            {{ categoriesStore.scopeLabel(analysis.category_used) }}
            <button
              type="button"
              class="delete"
              :disabled="deleting"
              @click="showDelete = true"
            >
              ລຶບວິດີໂອ
            </button>
          </p>

          <EmptyState
            v-if="analysis.people.length === 0"
            title="ບໍ່ພົບໜ້າ"
            message="ບໍ່ພົບໜ້າໃນ frame ທີ່ສຸ່ມ. ລອງວິດີໂອທີ່ຊັດເຈນກວ່າ."
          />

          <ul v-else class="people">
            <li
              v-for="(person, index) in analysis.people"
              :key="index"
              class="person"
              :class="{ unknown: person.person === null }"
            >
              <img
                v-if="person.crop_url"
                :src="person.crop_url"
                alt=""
                class="crop"
              />
              <div>
                <strong>{{ person.person?.name ?? 'ບໍ່ຮູ້ຈັກ' }}</strong>
                <p class="details">
                  ເຫັນ {{ person.frames_seen }}/{{ analysis.frames_analyzed }}
                  frame · ຄະແນນ {{ score(person) }} ·
                  {{ timeRange(person) }}
                </p>
              </div>
            </li>
          </ul>
        </div>
      </div>
    </template>

    <ConfirmDialog
      :open="showDelete"
      title="ລຶບວິດີໂອ?"
      message="ລຶບວິດີໂອ, ຜົນການວິເຄາະ ແລະ ໄຟລ໌ທັງໝົດ. ບໍ່ສາມາດກູ້ຄືນໄດ້."
      confirm-label="ລຶບ"
      @cancel="showDelete = false"
      @confirm="confirmDelete"
    />

    <section class="history">
      <h2>ວິດີໂອກ່ອນໜ້າ</h2>

      <LoadingState v-if="store.loading" message="ກຳລັງໂຫຼດລາຍການ…" />
      <p v-else-if="store.error" class="error" role="alert">
        {{ store.error }}
      </p>
      <EmptyState
        v-else-if="store.videos.length === 0"
        title="ຍັງບໍ່ມີວິດີໂອ"
        message="ອັບໂຫຼດວິດີໂອທຳອິດເພື່ອເລີ່ມ."
      />
      <ul v-else class="items">
        <li v-for="item in store.videos" :key="item.id">
          <button type="button" class="item" @click="open(item)">
            <img
              v-if="item.thumb_url"
              :src="item.thumb_url"
              alt=""
              class="thumb"
            />
            <span class="meta">
              <strong>{{ item.original_filename }}</strong>
              <span>
                {{ seconds(item.duration_ms) }} ·
                {{ formatDate(item.created_at) }} · ຂອບເຂດ:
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
.result {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(14rem, 18rem);
  gap: 1.5rem;
  align-items: start;
  margin-top: 1.5rem;
}

.player {
  width: 100%;
  border-radius: 0.75rem;
  background: #0f172a;
}

.summary {
  margin: 0 0 1rem;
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

.people {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.75rem;
}

.person {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  padding: 0.6rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.6rem;
}

.person.unknown {
  border-style: dashed;
  border-color: #fca5a5;
}

.crop {
  width: 3.5rem;
  height: 3.5rem;
  object-fit: cover;
  border-radius: 0.4rem;
}

.details {
  margin: 0.2rem 0 0;
  font-size: 0.85rem;
  color: #52606d;
}

.history {
  margin-top: 2.5rem;
}

.items {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.5rem;
}

.item {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  width: 100%;
  padding: 0.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.6rem;
  background: #ffffff;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.thumb {
  width: 4rem;
  height: 2.5rem;
  object-fit: cover;
  border-radius: 0.4rem;
}

.meta {
  display: grid;
  gap: 0.15rem;
  font-size: 0.85rem;
  color: #52606d;
}

.error {
  margin: 0;
  color: #b91c1c;
}

@media (max-width: 48rem) {
  .result {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
