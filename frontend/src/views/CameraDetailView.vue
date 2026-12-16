<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import {
  cameraExportUrl,
  continueCameraSession,
  deleteCameraSession,
  getCameraSession,
} from '../api/camera'
import ConfirmDialog from '../components/ConfirmDialog.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import type { CameraPerson, CameraSession, CameraSource } from '../types'

const route = useRoute()
const router = useRouter()
const categoriesStore = useCategoriesStore()
const { error: toastError } = useToast()
const session = ref<CameraSession | null>(null)
const loading = ref(true)
const error = ref<string | null>(null)
const continuing = ref(false)
const deleting = ref(false)
const showDelete = ref(false)

const sessionId = computed(() => Number(route.params.id))
const listLocation = computed(() => ({
  path: '/camera',
  query: route.query.q ? { q: String(route.query.q) } : {},
}))

function statusLabel(status: string): string {
  return status === 'active' ? 'ກຳລັງເຮັດວຽກ' : 'ຢຸດແລ້ວ'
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

async function load(): Promise<void> {
  if (!Number.isInteger(sessionId.value) || sessionId.value <= 0) {
    error.value = 'ບໍ່ພົບ session ກ້ອງ.'
    loading.value = false
    return
  }
  loading.value = true
  error.value = null
  try {
    session.value = await getCameraSession(sessionId.value)
  } catch (caught) {
    error.value =
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດໂຫຼດ session ໄດ້.'
  } finally {
    loading.value = false
  }
}

async function continueSession(): Promise<void> {
  if (!session.value || continuing.value) {
    return
  }
  continuing.value = true
  try {
    await continueCameraSession(session.value.id)
    await router.push('/camera/new')
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດສືບຕໍ່ session ໄດ້.',
    )
  } finally {
    continuing.value = false
  }
}

async function confirmDelete(): Promise<void> {
  if (!session.value || deleting.value) {
    return
  }
  deleting.value = true
  try {
    await deleteCameraSession(session.value.id)
    showDelete.value = false
    session.value = null
    await router.push(listLocation.value)
  } catch (caught) {
    toastError(
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດລຶບ session ໄດ້.',
    )
  } finally {
    deleting.value = false
  }
}

onMounted(() => {
  void categoriesStore.load()
  void load()
})
</script>

<template>
  <section class="page">
    <p>
      <RouterLink :to="listLocation" class="back-link">
        ← ກັບໄປລາຍການ
      </RouterLink>
    </p>
    <h1 class="title">{{ session?.name ?? 'session ກ້ອງ' }}</h1>

    <LoadingState v-if="loading" message="ກຳລັງໂຫຼດ session…" />

    <template v-else-if="session">
      <p class="session-meta">
        {{ statusLabel(session.status) }} ·
        {{ formatDate(session.started_at) }}
        <template v-if="session.ended_at">
          – {{ formatDate(session.ended_at) }}
        </template>
        · {{ session.people.length }} ຄົນ · ແຫຼ່ງ:
        {{ sourceLabel(session.source) }} · ຂອບເຂດ:
        {{ categoriesStore.scopeLabel(session.category_used) }}
      </p>

      <p v-if="session.people.length === 0" class="empty">
        ບໍ່ພົບບຸກຄົນ.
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

      <div class="actions">
        <RouterLink
          v-if="session.status === 'active'"
          to="/camera/new"
          class="continue-link"
        >
          ໄປໜ້າ session ສົດ
        </RouterLink>
        <button
          v-if="session.status === 'stopped'"
          type="button"
          class="continue"
          :disabled="continuing"
          @click="continueSession"
        >
          ສືບຕໍ່ session
        </button>
        <button
          v-if="session.status === 'stopped'"
          type="button"
          class="delete-session"
          @click="showDelete = true"
        >
          ລຶບ session
        </button>
        <a class="export" :href="cameraExportUrl(session.id)" download>
          ດາວໂຫຼດ CSV
        </a>
      </div>
    </template>

    <EmptyState
      v-else
      title="ບໍ່ພົບ session"
      :message="error ?? 'ບໍ່ມີ session ນີ້.'"
    />

    <ConfirmDialog
      :open="showDelete"
      title="ລຶບ session?"
      :message="
        session
          ? `ລຶບ session “${session.name}” ພ້ອມລາຍຊື່ຜູ້ທີ່ພົບ. ບໍ່ສາມາດກູ້ຄືນໄດ້.`
          : ''
      "
      confirm-label="ລຶບ"
      @cancel="showDelete = false"
      @confirm="confirmDelete"
    />
  </section>
</template>

<style scoped>
.title {
  overflow-wrap: anywhere;
}

.session-meta {
  color: #52606d;
  font-size: 0.85rem;
}

.people {
  margin: 1rem 0;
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

.actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  align-items: center;
  margin-top: 1rem;
}

.continue,
.continue-link {
  padding: 0.35rem 0.8rem;
  border: 1px solid #2563eb;
  border-radius: 0.45rem;
  background: #2563eb;
  color: #ffffff;
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
}

.continue:disabled {
  opacity: 0.6;
  cursor: default;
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
</style>
