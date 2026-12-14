<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import {
  CAMERA_STREAM_URL,
  cameraExportUrl,
  continueCameraSession,
  deleteCameraSession,
  getCameraConfig,
  getCameraSession,
  getCameraStatus,
  listCameraSessions,
  sendPtz,
  startCameraSession,
  stopCameraSession,
} from '../api/camera'
import { ApiError } from '../api/http'
import CategoryScopeSelect from '../components/CategoryScopeSelect.vue'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import type {
  CameraConfig,
  CameraPerson,
  CameraSession,
  CameraSessionSummary,
  CameraSource,
  PtzDirection,
} from '../types'

const POLL_MS = 2000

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

const { success, error: toastError } = useToast()
const categoriesStore = useCategoriesStore()
const session = ref<CameraSession | null>(null)
const starting = ref(false)
const stopping = ref(false)
const continuing = ref(false)
const pressed = ref<PtzDirection | null>(null)
const error = ref<string | null>(null)
const sessionName = ref('')
const scope = ref<string | null>(null)
const source = ref<CameraSource>('reolink')
const streamNonce = ref(0)
const config = ref<CameraConfig | null>(null)
const configError = ref<string | null>(null)
const configReady = computed(
  () =>
    (config.value?.ip.trim() ?? '') !== '' &&
    (config.value?.user.trim() ?? '') !== '',
)
const isWebcam = computed(
  () => (session.value?.source ?? source.value) === 'webcam',
)
const canStart = computed(
  () => starting.value === false && (isWebcam.value || configReady.value),
)
const sessions = ref<CameraSessionSummary[]>([])
const historyLoading = ref(false)
const historyError = ref<string | null>(null)
const selected = ref<CameraSession | null>(null)
const deleteTarget = ref<{ id: number; name: string } | null>(null)
const deleting = ref(false)
let pollTimer: ReturnType<typeof setInterval> | undefined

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

async function loadHistory(): Promise<void> {
  historyLoading.value = true
  historyError.value = null
  try {
    const page = await listCameraSessions()
    sessions.value = page.items ?? []
  } catch (caught) {
    historyError.value = message(
      caught,
      'ບໍ່ສາມາດໂຫຼດປະຫວັດ session ໄດ້.',
    )
  } finally {
    historyLoading.value = false
  }
}

async function openHistory(item: CameraSessionSummary): Promise<void> {
  try {
    selected.value = await getCameraSession(item.id)
  } catch (caught) {
    toastError(
      message(caught, 'ບໍ່ສາມາດໂຫຼດລາຍລະອຽດ session ໄດ້.'),
    )
  }
}

async function start(): Promise<void> {
  if (starting.value) {
    return
  }
  starting.value = true
  error.value = null
  try {
    session.value = await startCameraSession(
      sessionName.value,
      scope.value,
      source.value,
    )
    sessionName.value = ''
    streamNonce.value += 1
    startPolling(session.value.id)
    success('ເລີ່ມ session ແລ້ວ.')
    await loadHistory()
  } catch (caught) {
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
  const id = session.value.id
  stopping.value = true
  try {
    await stopCameraSession(id)
    session.value = null
    selected.value = null
    stopPolling()
    success('ຢຸດ session ແລ້ວ.')
    await loadHistory()
  } catch (caught) {
    if (caught instanceof ApiError && caught.code === 'NOT_FOUND') {
      session.value = null
      stopPolling()
      await loadHistory()
    } else {
      toastError(message(caught, 'ບໍ່ສາມາດຢຸດ session ໄດ້.'))
    }
  } finally {
    stopping.value = false
  }
}

function askDelete(item: { id: number; name: string }): void {
  deleteTarget.value = item
}

async function confirmDelete(): Promise<void> {
  if (!deleteTarget.value || deleting.value) {
    return
  }
  const target = deleteTarget.value
  deleting.value = true
  try {
    await deleteCameraSession(target.id)
    sessions.value = sessions.value.filter(
      (item) => item.id !== target.id,
    )
    if (selected.value?.id === target.id) {
      selected.value = null
    }
    deleteTarget.value = null
    success('ລຶບ session ແລ້ວ.')
    await loadHistory()
  } catch (caught) {
    toastError(
      message(caught, 'ບໍ່ສາມາດລຶບ session ໄດ້.'),
    )
  } finally {
    deleting.value = false
  }
}

async function continueSession(item: { id: number }): Promise<void> {
  continuing.value = true
  try {
    const resumed = await continueCameraSession(item.id)
    session.value = resumed
    selected.value = null
    streamNonce.value += 1
    startPolling(resumed.id)
    success('ສືບຕໍ່ session ແລ້ວ.')
    await loadHistory()
  } catch (caught) {
    toastError(
      message(caught, 'ບໍ່ສາມາດສືບຕໍ່ session ໄດ້.'),
    )
  } finally {
    continuing.value = false
  }
}

async function press(direction: PtzDirection): Promise<void> {
  if (!session.value || isWebcam.value || pressed.value !== null) {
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
    isWebcam.value ||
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

function statusLabel(status: string): string {
  return status === 'active' ? 'ກຳລັງເຮັດວຽກ' : 'ຢຸດແລ້ວ'
}

function sourceLabel(value: CameraSource | undefined): string {
  return value === 'webcam'
    ? 'ກ້ອງຄອມພິວເຕີ'
    : 'ກ້ອງ IP (Reolink)'
}

function score(person: CameraPerson): string {
  return person.best_similarity === null
    ? '—'
    : `${Math.round(person.best_similarity * 100)}%`
}

function fullImageUrl(person: CameraPerson): string {
  return person.frame_url ?? person.crop_url ?? ''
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
  void loadHistory()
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
    }
  } catch {
    // The page still works: the user can try to start a session.
  }
})

onUnmounted(() => {
  stopPolling()
  void release()
  window.removeEventListener('keydown', onKeyDown)
  window.removeEventListener('keyup', onKeyUp)
  window.removeEventListener('blur', onWindowBlur)
})
</script>

<template>
  <section class="page">
    <h1>ກ້ອງ</h1>
    <p>
      ເບິ່ງວິດີໂອສົດຈາກກ້ອງ ແລະ ເບິ່ງວ່າໃຜຜ່ານມາ. ແຕ່ລະຄົນຖືກບັນທຶກໜຶ່ງແຖວຕໍ່ session
      ພ້ອມເວລາທີ່ເຫັນຄັ້ງທຳອິດ ແລະ ລ່າສຸດ.
    </p>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="!isWebcam && configError" class="error" role="alert">
      {{ configError }}
    </p>

    <div v-if="!session && !isWebcam" class="config-summary">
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
      </select>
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
        <img
          :key="streamUrl"
          class="live-video"
          :src="streamUrl"
          alt="ວິດີໂອສົດຈາກກ້ອງ"
        />
      </div>

      <div class="side">
        <div
          v-if="!isWebcam"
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
        <p v-if="!isWebcam" class="hint">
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

    <section class="history">
      <h2>ປະຫວັດ session</h2>

      <LoadingState
        v-if="historyLoading"
        message="ກຳລັງໂຫຼດປະຫວັດ…"
      />
      <p v-else-if="historyError" class="error" role="alert">
        {{ historyError }}
      </p>
      <EmptyState
        v-else-if="sessions.length === 0"
        title="ຍັງບໍ່ມີ session"
        message="ເລີ່ມ session ທຳອິດເພື່ອສ້າງປະຫວັດ."
      />
      <ul v-else class="sessions">
        <li v-for="item in sessions" :key="item.id" class="session-row">
          <button
            type="button"
            class="session-open"
            @click="openHistory(item)"
          >
            <strong>{{ item.name }}</strong>
            <span class="session-meta">
              {{ statusLabel(item.status) }} ·
              {{ formatDate(item.started_at) }}
              <template v-if="item.ended_at">
                – {{ formatDate(item.ended_at) }}
              </template>
              · {{ item.people_count }} ຄົນ · ແຫຼ່ງ:
              {{ sourceLabel(item.source) }} · ຂອບເຂດ:
              {{ categoriesStore.scopeLabel(item.category_used) }}
            </span>
          </button>
          <div class="session-actions">
            <button
              v-if="item.status === 'stopped'"
              type="button"
              class="continue"
              :disabled="continuing || !!session"
              @click="continueSession(item)"
            >
              ສືບຕໍ່
            </button>
            <button
              v-if="item.status === 'stopped'"
              type="button"
              class="delete-session"
              @click="askDelete(item)"
            >
              ລຶບ
            </button>
            <a
              class="export"
              :href="cameraExportUrl(item.id)"
              download
            >
              CSV
            </a>
          </div>
        </li>
      </ul>

      <div v-if="selected" class="history-detail">
        <div class="detail-head">
          <h3>{{ selected.name }}</h3>
          <button type="button" class="link" @click="selected = null">
            ປິດ
          </button>
        </div>
        <p class="session-meta">
          {{ statusLabel(selected.status) }} ·
          {{ formatDate(selected.started_at) }}
          <template v-if="selected.ended_at">
            – {{ formatDate(selected.ended_at) }}
          </template>
          · {{ selected.people.length }} ຄົນ · ແຫຼ່ງ:
          {{ sourceLabel(selected.source) }} · ຂອບເຂດ:
          {{ categoriesStore.scopeLabel(selected.category_used) }}
        </p>

        <p v-if="selected.people.length === 0" class="empty">
          ບໍ່ພົບບຸກຄົນ.
        </p>
        <ul v-else class="people">
          <li
            v-for="person in selected.people"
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

        <div class="detail-actions">
          <button
            v-if="selected.status === 'stopped'"
            type="button"
            class="continue"
            :disabled="continuing || !!session"
            @click="continueSession(selected)"
          >
            ສືບຕໍ່ session
          </button>
          <button
            v-if="selected.status === 'stopped'"
            type="button"
            class="delete-session"
            @click="askDelete(selected)"
          >
            ລຶບ session
          </button>
          <a
            class="export"
            :href="cameraExportUrl(selected.id)"
            download
          >
            ດາວໂຫຼດ CSV
          </a>
        </div>
      </div>
    </section>

    <ConfirmDialog
      :open="deleteTarget !== null"
      title="ລຶບ session?"
      :message="
        deleteTarget
          ? `ລຶບ session “${deleteTarget.name}” ພ້ອມລາຍຊື່ຜູ້ທີ່ພົບ. ບໍ່ສາມາດກູ້ຄືນໄດ້.`
          : ''
      "
      confirm-label="ລຶບ"
      @cancel="deleteTarget = null"
      @confirm="confirmDelete"
    />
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
.stop:disabled,
.continue:disabled {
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

.live-video {
  display: block;
  width: 100%;
  border-radius: 0.75rem;
  background: #0f172a;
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

.history {
  margin-top: 2.5rem;
}

.sessions {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.5rem;
}

.session-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
  justify-content: space-between;
  padding: 0.5rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.6rem;
  background: #ffffff;
}

.session-open {
  flex: 1 1 16rem;
  display: grid;
  gap: 0.2rem;
  padding: 0.25rem;
  border: none;
  background: transparent;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.session-meta {
  color: #52606d;
  font-size: 0.85rem;
}

.session-actions,
.detail-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
}

.continue {
  padding: 0.35rem 0.8rem;
  border: 1px solid #2563eb;
  border-radius: 0.45rem;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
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

.delete-session {
  padding: 0.35rem 0.8rem;
  border: 1px solid #b91c1c;
  border-radius: 0.45rem;
  background: #ffffff;
  color: #b91c1c;
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
}

.history-detail {
  margin-top: 1rem;
  padding: 1rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.75rem;
  background: #ffffff;
  display: grid;
  gap: 0.6rem;
}

.detail-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}

.detail-head h3 {
  margin: 0;
}

.link {
  border: none;
  background: transparent;
  color: #2563eb;
  font: inherit;
  cursor: pointer;
}

@media (max-width: 60rem) {
  .live {
    grid-template-columns: minmax(0, 1fr);
  }
}
</style>
