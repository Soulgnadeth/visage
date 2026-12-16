<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import {
  CAMERA_STREAM_URL,
  cameraExportUrl,
  getCameraConfig,
  getCameraSession,
  getCameraStatus,
  sendPtz,
  startCameraSession,
  stopCameraSession,
  uploadBrowserFrame,
} from '../api/camera'
import { ApiError } from '../api/http'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import type {
  CameraConfig,
  CameraFrameBox,
  CameraPerson,
  CameraSession,
  CameraSource,
  PtzDirection,
} from '../types'

const POLL_MS = 2000
const FRAME_INTERVAL_MS = 400
const MAX_FRAME_WIDTH = 640

const KEY_DIRECTIONS: Record<string, PtzDirection> = {
  ArrowUp: 'up',
  ArrowDown: 'down',
  ArrowLeft: 'left',
  ArrowRight: 'right',
}

const DIRECTIONS: {
  key: PtzDirection
  label: string
  symbol: string
}[] = [
  { key: 'up', label: 'ເຄື່ອນຂຶ້ນ', symbol: '▲' },
  { key: 'left', label: 'ເຄື່ອນຊ້າຍ', symbol: '◀' },
  { key: 'right', label: 'ເຄື່ອນຂວາ', symbol: '▶' },
  { key: 'down', label: 'ເຄື່ອນລົງ', symbol: '▼' },
]

const router = useRouter()
const { success, error: toastError } = useToast()
const categoriesStore = useCategoriesStore()
const session = ref<CameraSession | null>(null)
const starting = ref(false)
const stopping = ref(false)
const pressed = ref<PtzDirection | null>(null)
const error = ref<string | null>(null)
const sessionName = ref('')
const scope = ref<string | null>(null)
const source = ref<CameraSource>('reolink')
const streamNonce = ref(0)
const config = ref<CameraConfig | null>(null)
const configError = ref<string | null>(null)
const videoEl = ref<HTMLVideoElement | null>(null)
const overlayBoxes = ref<CameraFrameBox[]>([])
const overlaySize = ref<{ width: number; height: number } | null>(null)
const configReady = computed(
  () =>
    (config.value?.ip.trim() ?? '') !== '' &&
    (config.value?.user.trim() ?? '') !== '',
)
const sessionSource = computed(() => session.value?.source ?? source.value)
const isReolink = computed(() => sessionSource.value === 'reolink')
const isBrowser = computed(() => sessionSource.value === 'browser')
const canStart = computed(
  () => starting.value === false && (!isReolink.value || configReady.value),
)
const labelSize = computed(() =>
  Math.max(12, Math.round((overlaySize.value?.height ?? 360) / 30)),
)
let pollTimer: ReturnType<typeof setInterval> | undefined
let frameTimer: ReturnType<typeof setInterval> | undefined
let activeStream: MediaStream | null = null
let sendingFrame = false

const streamUrl = computed(
  () =>
    `${CAMERA_STREAM_URL}?session=${session.value?.id ?? 0}` +
    `&v=${streamNonce.value}`,
)

function stopPolling(): void {
  if (pollTimer !== undefined) {
    clearInterval(pollTimer)
    pollTimer = undefined
  }
}

function startPolling(id: number): void {
  stopPolling()
  pollTimer = setInterval(() => {
    void refresh(id)
  }, POLL_MS)
}

async function refresh(id: number): Promise<void> {
  try {
    session.value = await getCameraSession(id)
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'NOT_FOUND') {
      session.value = null
      stopPolling()
    }
  }
}

function message(caught: unknown, fallback: string): string {
  return caught instanceof Error ? caught.message : fallback
}

function stopTracks(stream: MediaStream): void {
  for (const track of stream.getTracks()) {
    track.stop()
  }
}

function browserCameraError(caught: unknown): string {
  if (
    !(caught instanceof Error) ||
    caught.message === 'mediaDevices-unavailable'
  ) {
    return 'ບໍ່ສາມາດເຂົ້າເຖິງກ້ອງຂອງບຣາວເຊີໄດ້. ຕ້ອງໃຊ້ https ຫຼື localhost ຫຼື ເພີ່ມ origin ນີ້ໃນ flag ຂອງບຣາວເຊີ.'
  }
  if (
    caught.name === 'NotAllowedError' ||
    caught.name === 'SecurityError'
  ) {
    return 'ບໍ່ໄດ້ຮັບອະນຸຍາດໃຊ້ກ້ອງຂອງບຣາວເຊີ.'
  }
  if (
    caught.name === 'NotFoundError' ||
    caught.name === 'OverconstrainedError'
  ) {
    return 'ບໍ່ພົບກ້ອງຂອງບຣາວເຊີ.'
  }
  return 'ບໍ່ສາມາດເປີດກ້ອງຂອງບຣາວເຊີໄດ້.'
}

async function openBrowserCamera(): Promise<MediaStream> {
  if (!navigator.mediaDevices?.getUserMedia) {
    throw new Error('mediaDevices-unavailable')
  }
  return navigator.mediaDevices.getUserMedia({
    video: true,
    audio: false,
  })
}

function stopFrameLoop(): void {
  if (frameTimer !== undefined) {
    clearInterval(frameTimer)
    frameTimer = undefined
  }
}

function stopBrowserStream(): void {
  stopFrameLoop()
  sendingFrame = false
  if (activeStream) {
    stopTracks(activeStream)
    activeStream = null
  }
  if (videoEl.value) {
    videoEl.value.srcObject = null
  }
  overlayBoxes.value = []
  overlaySize.value = null
}

async function attachBrowserStream(stream: MediaStream): Promise<void> {
  stopBrowserStream()
  activeStream = stream
  await nextTick()
  const video = videoEl.value
  if (video) {
    video.srcObject = stream
    try {
      await video.play()
    } catch {
      // Muted autoplay is allowed in most browsers; the user can play it.
    }
  }
}

function labelY(box: CameraFrameBox): number {
  const offset = labelSize.value + 4
  return box.y > offset ? box.y - 4 : box.y + offset
}

async function sendFrame(sessionId: number): Promise<void> {
  if (sendingFrame) {
    return
  }
  const video = videoEl.value
  if (
    !video ||
    video.readyState < 2 ||
    !video.videoWidth ||
    !video.videoHeight
  ) {
    return
  }
  sendingFrame = true
  try {
    const scale = Math.min(1, MAX_FRAME_WIDTH / video.videoWidth)
    const width = Math.max(1, Math.round(video.videoWidth * scale))
    const height = Math.max(1, Math.round(video.videoHeight * scale))
    const canvas = document.createElement('canvas')
    canvas.width = width
    canvas.height = height
    const context = canvas.getContext('2d')
    if (!context) {
      return
    }
    context.drawImage(video, 0, 0, width, height)
    const blob = await new Promise<Blob | null>((resolve) =>
      canvas.toBlob(resolve, 'image/jpeg', 0.8),
    )
    if (!blob) {
      return
    }
    const result = await uploadBrowserFrame(sessionId, blob)
    if (session.value?.id === sessionId) {
      overlayBoxes.value = result.boxes
      overlaySize.value = {
        width: result.width,
        height: result.height,
      }
    }
  } catch (caught) {
    if (
      caught instanceof ApiError &&
      (caught.code === 'NOT_FOUND' || caught.code === 'BAD_REQUEST')
    ) {
      stopFrameLoop()
    }
  } finally {
    sendingFrame = false
  }
}

function startFrameLoop(sessionId: number): void {
  stopFrameLoop()
  frameTimer = setInterval(() => {
    void sendFrame(sessionId)
  }, FRAME_INTERVAL_MS)
  void sendFrame(sessionId)
}

async function resumeBrowserSession(sessionId: number): Promise<void> {
  try {
    const stream = await openBrowserCamera()
    if (session.value?.id !== sessionId) {
      stopTracks(stream)
      return
    }
    await attachBrowserStream(stream)
    startFrameLoop(sessionId)
  } catch (caught) {
    error.value = browserCameraError(caught)
  }
}

async function loadConfig(): Promise<void> {
  configError.value = null
  try {
    config.value = await getCameraConfig()
  } catch (caught) {
    configError.value = message(
      caught,
      'ບໍ່ສາມາດໂຫຼດການຕັ້ງຄ່າກ້ອງໄດ້.',
    )
  }
}

async function start(): Promise<void> {
  if (starting.value) {
    return
  }
  starting.value = true
  error.value = null
  const wantsBrowser = source.value === 'browser'
  let stream: MediaStream | null = null
  if (wantsBrowser) {
    try {
      stream = await openBrowserCamera()
    } catch (caught) {
      error.value = browserCameraError(caught)
      starting.value = false
      return
    }
  }
  try {
    const created = await startCameraSession(
      sessionName.value,
      scope.value,
      source.value,
    )
    session.value = created
    sessionName.value = ''
    streamNonce.value += 1
    startPolling(created.id)
    if (created.source === 'browser' && stream) {
      const browserStream = stream
      stream = null
      await attachBrowserStream(browserStream)
      startFrameLoop(created.id)
    } else if (stream) {
      stopTracks(stream)
      stream = null
    }
    success('ເລີ່ມ session ແລ້ວ.')
  } catch (caught) {
    if (stream) {
      stopTracks(stream)
    }
    error.value = message(caught, 'ບໍ່ສາມາດເລີ່ມ session ໄດ້.')
  } finally {
    starting.value = false
  }
}

async function stop(): Promise<void> {
  if (!session.value) {
    return
  }
  void release()
  stopBrowserStream()
  const id = session.value.id
  stopping.value = true
  try {
    await stopCameraSession(id)
    session.value = null
    stopPolling()
    success('ຢຸດ session ແລ້ວ.')
    await router.push(`/camera/sessions/${id}`)
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'NOT_FOUND') {
      session.value = null
      stopPolling()
      await router.push(`/camera/sessions/${id}`)
    } else {
      toastError(message(caught, 'ບໍ່ສາມາດຢຸດ session ໄດ້.'))
    }
  } finally {
    stopping.value = false
  }
}

async function press(direction: PtzDirection): Promise<void> {
  if (!session.value || !isReolink.value || pressed.value !== null) {
    return
  }
  pressed.value = direction
  try {
    await sendPtz({ direction, action: 'start' })
  } catch (caught) {
    pressed.value = null
    toastError(message(caught, 'ບໍ່ສາມາດຄວບຄຸມກ້ອງໄດ້.'))
  }
}

async function release(): Promise<void> {
  const direction = pressed.value
  pressed.value = null
  if (direction === null) {
    return
  }
  try {
    await sendPtz({ direction, action: 'stop' })
  } catch {
    // Best effort: the backend also stops PTZ when the session stops.
  }
}

function isTypingTarget(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) {
    return false
  }
  const tag = target.tagName
  return (
    tag === 'INPUT' ||
    tag === 'TEXTAREA' ||
    tag === 'SELECT' ||
    target.isContentEditable
  )
}

function onKeyDown(event: KeyboardEvent): void {
  if (
    !session.value ||
    !isReolink.value ||
    event.ctrlKey ||
    event.metaKey ||
    event.altKey
  ) {
    return
  }
  if (isTypingTarget(event.target)) {
    return
  }
  const direction = KEY_DIRECTIONS[event.key]
  if (!direction) {
    return
  }
  event.preventDefault()
  void press(direction)
}

function onKeyUp(event: KeyboardEvent): void {
  if (!KEY_DIRECTIONS[event.key]) {
    return
  }
  event.preventDefault()
  void release()
}

function onWindowBlur(): void {
  void release()
}

function score(person: CameraPerson): string {
  return person.best_similarity === null
    ? '—'
    : `${Math.round(person.best_similarity * 100)}%`
}

function fullImageUrl(person: CameraPerson): string {
  return person.frame_url ?? person.crop_url ?? ''
}

function sourceLabel(value: CameraSource | undefined): string {
  if (value === 'webcam') {
    return 'ກ້ອງຄອມພິວເຕີ'
  }
  if (value === 'browser') {
    return 'ກ້ອງບຣາວເຊີ'
  }
  return 'ກ້ອງ IP (Reolink)'
}

function formatDate(value: string): string {
  const iso = /[zZ]|[+-]\d\d:\d\d$/.test(value) ? value : `${value}Z`
  return new Intl.DateTimeFormat('lo-LA', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(iso))
}

onMounted(async () => {
  void loadConfig()
  void categoriesStore.load()
  window.addEventListener('keydown', onKeyDown)
  window.addEventListener('keyup', onKeyUp)
  window.addEventListener('blur', onWindowBlur)
  try {
    const active = await getCameraStatus()
    if (active) {
      session.value = active
      streamNonce.value += 1
      startPolling(active.id)
      if (active.source === 'browser') {
        void resumeBrowserSession(active.id)
      }
    }
  } catch {
    // The page still works: the user can try to start a session.
  }
})

onUnmounted(() => {
  stopPolling()
  stopBrowserStream()
  void release()
  window.removeEventListener('keydown', onKeyDown)
  window.removeEventListener('keyup', onKeyUp)
  window.removeEventListener('blur', onWindowBlur)
})
</script>

<template>
  <section class="page">
    <p>
      <RouterLink to="/camera" class="back-link">← ກັບໄປລາຍການ</RouterLink>
    </p>
    <h1>ກ້ອງ — session ໃໝ່</h1>
    <p>
      ເລີ່ມ session ກັບກ້ອງ IP ຫຼື ກ້ອງຄອມພິວເຕີ ແລະ ເບິ່ງວ່າໃຜຜ່ານມາ.
    </p>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="isReolink && configError" class="error" role="alert">
      {{ configError }}
    </p>

    <div v-if="!session && isReolink" class="config-summary">
      <span v-if="configReady" class="config-status">
        ກ້ອງ: {{ config?.ip }} · {{ config?.user }} ·
        {{ config?.password_set ? 'ມີລະຫັດຜ່ານ' : 'ບໍ່ມີລະຫັດຜ່ານ' }}
      </span>
      <span v-else class="config-status">
        ຍັງບໍ່ໄດ້ຕັ້ງຄ່າກ້ອງ.
      </span>
      <RouterLink to="/settings#camera" class="edit-config">
        ແກ້ໄຂການຕັ້ງຄ່າກ້ອງ
      </RouterLink>
    </div>

    <form v-if="!session" class="start-card" @submit.prevent="start">
      <label for="camera-source">ແຫຼ່ງກ້ອງ</label>
      <select
        id="camera-source"
        v-model="source"
        class="source-select"
        :disabled="starting"
      >
        <option value="reolink">ກ້ອງ IP (Reolink)</option>
        <option value="webcam">ກ້ອງຄອມພິວເຕີ</option>
        <option value="browser">ກ້ອງບຣາວເຊີ (ຄອມພິວເຕີທີ່ເປີດເວັບນີ້)</option>
      </select>
      <p v-if="source === 'browser'" class="hint browser-hint">
        ຕ້ອງເປີດເວັບຜ່ານ https ຫຼື localhost; ຖ້າໃຊ້ LAN HTTP ໃຫ້ເພີ່ມ
        origin ນີ້ໃນ flag --unsafely-treat-insecure-origin-as-secure ຂອງ
        Chrome/Edge.
      </p>
      <CategoryScopeSelect
        v-model="scope"
        id="camera-scope"
        :disabled="starting"
      />
      <label for="session-name">ຊື່ session (ບໍ່ບັງຄັບ)</label>
      <div class="start-row">
        <input
          id="session-name"
          v-model="sessionName"
          type="text"
          maxlength="100"
          placeholder="ເຊັ່ນ: ທາງເຂົ້າ"
          :disabled="starting"
        />
        <button
          type="submit"
          class="start"
          :disabled="!canStart"
          @click="start"
        >
          {{ starting ? 'ກຳລັງເລີ່ມ…' : 'ເລີ່ມ session' }}
        </button>
      </div>
    </form>

    <div v-else class="controls">
      <strong class="session-name">{{ session.name }}</strong>
      <span class="badge" :class="{ offline: !session.connected }">
        {{ session.connected ? 'ເຊື່ອມຕໍ່ແລ້ວ' : 'ກຳລັງເຊື່ອມຕໍ່…' }}
      </span>
      <span class="started">
        ເລີ່ມ {{ formatDate(session.started_at) }}
      </span>
      <span class="badge source-badge">
        ແຫຼ່ງ: {{ sourceLabel(session.source) }}
      </span>
      <span class="badge scope-badge">
        ຂອບເຂດ: {{ categoriesStore.scopeLabel(session.category_used) }}
      </span>
      <button
        type="button"
        class="stop"
        :disabled="stopping"
        @click="stop"
      >
        {{ stopping ? 'ກຳລັງຢຸດ…' : 'ຢຸດ session' }}
      </button>
    </div>

    <div v-if="session" class="live">
      <div class="video-wrap">
        <template v-if="isBrowser">
          <video
            ref="videoEl"
            class="live-video"
            autoplay
            playsinline
            muted
            aria-label="ວິດີໂອສົດຈາກກ້ອງບຣາວເຊີ"
          ></video>
          <svg
            v-if="overlaySize && overlayBoxes.length > 0"
            class="live-overlay"
            :viewBox="`0 0 ${overlaySize.width} ${overlaySize.height}`"
            preserveAspectRatio="xMidYMid meet"
            aria-hidden="true"
          >
            <g v-for="(box, index) in overlayBoxes" :key="index">
              <rect
                :x="box.x"
                :y="box.y"
                :width="box.w"
                :height="box.h"
                :class="['box', box.known ? 'known' : 'unknown']"
              />
              <text
                :x="box.x + 3"
                :y="labelY(box)"
                :font-size="labelSize"
                :class="['label', box.known ? 'known' : 'unknown']"
              >
                {{ box.label }}
              </text>
            </g>
          </svg>
        </template>
        <img
          v-else
          :key="streamUrl"
          class="live-video"
          :src="streamUrl"
          alt="ວິດີໂອສົດຈາກກ້ອງ"
        />
      </div>

      <div class="side">
        <div
          v-if="isReolink"
          class="ptz"
          role="group"
          aria-label="ຄວບຄຸມ pan/tilt"
        >
          <button
            v-for="direction in DIRECTIONS"
            :key="direction.key"
            type="button"
            class="ptz-button"
            :class="[
              direction.key,
              { active: pressed === direction.key },
            ]"
            :data-dir="direction.key"
            :aria-label="direction.label"
            @pointerdown.prevent="press(direction.key)"
            @pointerup="release"
            @pointerleave="release"
            @pointercancel="release"
            @blur="release"
            @keydown.space.prevent="press(direction.key)"
            @keyup.space="release"
            @keydown.enter.prevent="press(direction.key)"
            @keyup.enter="release"
          >
            {{ direction.symbol }}
          </button>
          <button
            type="button"
            class="ptz-button stop-move"
            data-dir="stop"
            aria-label="ຢຸດການເຄື່ອນ"
            @click="release"
          >
            ■
          </button>
        </div>
        <p v-if="isReolink" class="hint">
          ກົດຄ້າງປຸ່ມ ຫຼື ຄີ ← ↑ → ↓ ເພື່ອເຄື່ອນ; ປ່ອຍເພື່ອຢຸດ.
        </p>

        <h2>ຜູ້ທີ່ພົບໃນ session</h2>
        <p v-if="session.people.length === 0" class="empty">
          ຍັງບໍ່ພົບບຸກຄົນ.
        </p>
        <ul v-else class="people">
          <li
            v-for="person in session.people"
            :key="person.person_id ?? person.name ?? 'unknown'"
          >
            <a
              v-if="person.crop_url"
              :href="fullImageUrl(person)"
              target="_blank"
              rel="noopener noreferrer"
              class="crop-link"
              :aria-label="`ເປີດ frame ເຕັມຂອງ ${person.name ?? 'ບໍ່ຮູ້ຈັກ'}`"
            >
              <img :src="person.crop_url" alt="" class="crop" />
            </a>
            <div>
              <strong>{{ person.name ?? 'ບໍ່ຮູ້ຈັກ' }}</strong>
              <p class="details">
                ເຫັນ {{ person.sightings }} ຄັ້ງ · ຄະແນນ
                {{ score(person) }}<br />
                {{ formatDate(person.first_seen) }} –
                {{ formatDate(person.last_seen) }}
              </p>
            </div>
          </li>
        </ul>

        <p v-if="session.unknown_current > 0" class="unknown">
          ບໍ່ຮູ້ຈັກ {{ session.unknown_current }} ໃບໜ້າໃນ frame ຫຼ້າສຸດ
          (ເຫັນທັງໝົດ {{ session.unknown_sightings }} ຄັ້ງ)
        </p>

        <a class="export" :href="cameraExportUrl(session.id)" download>
          ດາວໂຫຼດ CSV
        </a>
      </div>
    </div>
  </section>
</template>

<style scoped>
.start-card {
  margin: 1.25rem 0;
  padding: 1rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
}

.config-summary {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 0.75rem;
  align-items: center;
  margin: 1.25rem 0 0;
}

.config-status {
  margin: 0;
  color: #52606d;
  font-size: 0.85rem;
}

.edit-config {
  color: #2563eb;
  font-size: 0.85rem;
  font-weight: 600;
}

.start-card label {
  display: block;
  margin-bottom: 0.4rem;
  font-weight: 600;
  color: #334155;
}

.start-card select {
  display: block;
  width: 100%;
  margin-bottom: 0.9rem;
  padding: 0.5rem 0.7rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  font: inherit;
  background: #ffffff;
}

.start-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.start-row input {
  flex: 1 1 14rem;
  padding: 0.5rem 0.7rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  font: inherit;
}

.controls {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
  align-items: center;
  margin: 1.25rem 0;
}

.session-name {
  font-size: 1.1rem;
  color: #0f172a;
}

.start,
.stop {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.start {
  border: 1px solid #2563eb;
  background: #2563eb;
  color: #ffffff;
}

.stop {
  border: 1px solid #b91c1c;
  background: #ffffff;
  color: #b91c1c;
}

.start:disabled,
.stop:disabled {
  opacity: 0.6;
  cursor: default;
}

.badge {
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  background: #dcfce7;
  color: #166534;
  font-size: 0.85rem;
  font-weight: 600;
}

.badge.offline {
  background: #fef3c7;
  color: #92400e;
}

.started {
  color: #52606d;
  font-size: 0.9rem;
}

.live {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(16rem, 20rem);
  gap: 1.5rem;
  align-items: start;
}

.video-wrap {
  position: relative;
}

.live-video {
  display: block;
  width: 100%;
  border-radius: 0.75rem;
  background: #0f172a;
}

.live-overlay {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.live-overlay .box {
  fill: none;
  stroke-width: 3;
  vector-effect: non-scaling-stroke;
}

.live-overlay .box.known {
  stroke: #22c55e;
}

.live-overlay .box.unknown {
  stroke: #ef4444;
  stroke-dasharray: 6 4;
}

.live-overlay .label {
  fill: #ffffff;
  stroke: rgba(15, 23, 42, 0.85);
  stroke-width: 3;
  paint-order: stroke;
  font-weight: 600;
}

.browser-hint {
  margin: -0.5rem 0 0.9rem;
}

.side {
  display: grid;
  gap: 0.75rem;
}

.ptz {
  display: grid;
  grid-template-columns: repeat(3, 2.75rem);
  grid-template-rows: repeat(3, 2.75rem);
  gap: 0.4rem;
  justify-content: start;
}

.ptz-button {
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  background: #ffffff;
  color: #1f2933;
  font: inherit;
  font-size: 1.1rem;
  cursor: pointer;
  touch-action: none;
  user-select: none;
}

.ptz-button:active,
.ptz-button.active {
  background: #dbeafe;
  border-color: #2563eb;
  color: #1d4ed8;
}

.up {
  grid-area: 1 / 2;
}

.left {
  grid-area: 2 / 1;
}

.stop-move {
  grid-area: 2 / 2;
}

.right {
  grid-area: 2 / 3;
}

.down {
  grid-area: 3 / 2;
}

.hint {
  margin: 0;
  color: #52606d;
  font-size: 0.85rem;
}

.people {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.5rem;
}

.people li {
  display: flex;
  gap: 0.75rem;
  align-items: center;
  padding: 0.6rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.6rem;
}

.crop-link {
  display: inline-flex;
  flex: 0 0 auto;
}

.crop {
  width: 3.5rem;
  height: 3.5rem;
  flex: 0 0 auto;
  object-fit: cover;
  border-radius: 0.4rem;
}

.details {
  margin: 0.2rem 0 0;
  font-size: 0.85rem;
  color: #52606d;
}

.empty {
  color: #52606d;
}

.unknown {
  margin: 0;
  padding: 0.5rem 0.6rem;
  border: 1px dashed #fca5a5;
  border-radius: 0.6rem;
  color: #b91c1c;
  font-size: 0.9rem;
}

.error {
  color: #b91c1c;
}

.export {
  display: inline-block;
  padding: 0.35rem 0.8rem;
  border: 1px solid #0f766e;
  border-radius: 0.45rem;
  color: #0f766e;
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
}

@media (max-width: 60rem) {
  .live {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
