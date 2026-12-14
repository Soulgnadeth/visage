<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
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
  VideoBox,
  VideoFrame,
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
const videoEl = ref<HTMLVideoElement | null>(null)
const currentMs = ref(0)
const autoPlay = ref(false)
let rafId: number | undefined

const personNames = computed(() => {
  const names = new Map<number, string>()
  for (const row of analysis.value?.people ?? []) {
    if (row.person) {
      names.set(row.person.id, row.person.name)
    }
  }
  return names
})

const activeFrame = computed<VideoFrame | null>(() => {
  const frames = analysis.value?.frames ?? []
  let active: VideoFrame | null = null
  for (const frame of frames) {
    if (frame.time_ms <= currentMs.value) {
      active = frame
    } else {
      break
    }
  }
  return active
})

const overlaySize = computed(() => {
  const width = analysis.value?.width
  const height = analysis.value?.height
  if (width && height) {
    return { width, height }
  }
  const video = videoEl.value
  if (video && video.videoWidth && video.videoHeight) {
    return { width: video.videoWidth, height: video.videoHeight }
  }
  return null
})

const labelSize = computed(() =>
  Math.max(12, Math.round((overlaySize.value?.height ?? 360) / 30)),
)

function syncTime(): void {
  const video = videoEl.value
  if (video) {
    currentMs.value = Math.round(video.currentTime * 1000)
  }
}

function animationTick(): void {
  syncTime()
  rafId = requestAnimationFrame(animationTick)
}

function startAnimation(): void {
  if (rafId !== undefined) {
    return
  }
  syncTime()
  rafId = requestAnimationFrame(animationTick)
}

function stopAnimation(): void {
  if (rafId !== undefined) {
    cancelAnimationFrame(rafId)
    rafId = undefined
  }
}

function boxKnown(box: VideoBox): boolean {
  return box.person_id !== null && personNames.value.has(box.person_id)
}

function boxLabel(box: VideoBox): string {
  if (!boxKnown(box) || box.person_id === null) {
    return 'ບໍ່ຮູ້ຈັກ'
  }
  const name = personNames.value.get(box.person_id) ?? 'ບໍ່ຮູ້ຈັກ'
  return box.similarity === null
    ? name
    : `${name} · ${Math.round(box.similarity * 100)}%`
}

function labelY(box: VideoBox): number {
  const offset = labelSize.value + 4
  return box.y > offset ? box.y - 4 : box.y + offset
}

async function onAnalyzed(result: VideoAnalysis): Promise<void> {
  stopAnimation()
  autoPlay.value = true
  analysis.value = result
  currentMs.value = 0
  void store.load({ page: 1, page_size: 10 })
  await nextTick()
  const playback = videoEl.value?.play()
  if (playback && typeof playback.catch === 'function') {
    playback.catch(() => {
      // Autoplay may be blocked; the user can press play.
    })
  }
}

async function open(summary: VideoAnalysisSummary): Promise<void> {
  stopAnimation()
  autoPlay.value = false
  detailLoading.value = true
  currentMs.value = 0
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
    stopAnimation()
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

onUnmounted(() => {
  stopAnimation()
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
        <div class="player-wrap">
          <video
            ref="videoEl"
            class="player"
            :src="analysis.video_url"
            controls
            preload="metadata"
            :muted="autoPlay"
            :autoplay="autoPlay"
            @timeupdate="syncTime"
            @seeked="syncTime"
            @loadedmetadata="syncTime"
            @play="startAnimation"
            @pause="stopAnimation"
            @ended="stopAnimation"
          />
          <svg
            v-if="
              activeFrame &&
              activeFrame.boxes.length > 0 &&
              overlaySize
            "
            class="video-overlay"
            :viewBox="`0 0 ${overlaySize.width} ${overlaySize.height}`"
            preserveAspectRatio="xMidYMid meet"
            aria-hidden="true"
          >
            <g
              v-for="(box, index) in activeFrame.boxes"
              :key="index"
              class="overlay-box"
            >
              <rect
                :x="box.x"
                :y="box.y"
                :width="box.w"
                :height="box.h"
                :class="['box', boxKnown(box) ? 'known' : 'unknown']"
              />
              <text
                :x="box.x + 3"
                :y="labelY(box)"
                :font-size="labelSize"
                :class="['label', boxKnown(box) ? 'known' : 'unknown']"
              >
                {{ boxLabel(box) }}
              </text>
            </g>
          </svg>
        </div>
        <div>
          <p class="summary">
            {{ seconds(analysis.duration_ms) }} · ວິເຄາະ
            {{ analysis.frames_analyzed }} frame · Threshold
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

.player-wrap {
  position: relative;
}

.player {
  display: block;
  width: 100%;
  border-radius: 0.75rem;
  background: #0f172a;
}

.video-overlay {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.box {
  fill: none;
  stroke-width: 3;
  vector-effect: non-scaling-stroke;
}

.box.known {
  stroke: #22c55e;
}

.box.unknown {
  stroke: #ef4444;
  stroke-dasharray: 6 4;
}

.label {
  fill: #ffffff;
  stroke: rgba(15, 23, 42, 0.85);
  stroke-width: 3;
  paint-order: stroke;
  font-family: inherit;
  font-weight: 600;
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
