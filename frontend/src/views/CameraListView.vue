<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { listCameraSessions } from '../api/camera'
import EmptyState from '../components/EmptyState.vue'
import HistorySearch from '../components/HistorySearch.vue'
import LoadingState from '../components/LoadingState.vue'
import { useCategoriesStore } from '../stores/categories'
import type { CameraSessionSummary, CameraSource } from '../types'

const route = useRoute()
const router = useRouter()
const categoriesStore = useCategoriesStore()
const sessions = ref<CameraSessionSummary[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const query = ref('')

const listQuery = computed(() =>
  route.query.q ? String(route.query.q) : '',
)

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
  loading.value = true
  error.value = null
  try {
    const page = await listCameraSessions(
      1,
      50,
      listQuery.value || undefined,
    )
    sessions.value = page.items ?? []
  } catch (caught) {
    error.value =
      caught instanceof Error
        ? caught.message
        : 'ບໍ່ສາມາດໂຫຼດປະຫວັດ session ໄດ້.'
  } finally {
    loading.value = false
  }
}

async function submitSearch(value: string): Promise<void> {
  query.value = value
  await router.replace({
    path: '/camera',
    query: value ? { q: value } : {},
  })
  await load()
}

function open(item: CameraSessionSummary): void {
  void router.push({
    path: `/camera/sessions/${item.id}`,
    query: listQuery.value ? { q: listQuery.value } : {},
  })
}

onMounted(() => {
  query.value = listQuery.value
  void categoriesStore.load()
  void load()
})
</script>

<template>
  <section class="page">
    <div class="toolbar">
      <div>
        <h1>ກ້ອງ</h1>
        <p>ປະຫວັດ session ກ້ອງ. ເລືອກ "ໃໝ່" ເພື່ອເລີ່ມ session ສົດ.</p>
      </div>
      <RouterLink to="/camera/new" class="new-button">ໃໝ່</RouterLink>
    </div>

    <HistorySearch
      :model-value="query"
      placeholder="ຄົ້ນຫາຕາມຊື່ session…"
      @submit="submitSearch"
    />

    <LoadingState
      v-if="loading"
      message="ກຳລັງໂຫຼດປະຫວັດ…"
    />
    <p v-else-if="error" class="error" role="alert">{{ error }}</p>
    <EmptyState
      v-else-if="sessions.length === 0"
      :title="listQuery ? 'ບໍ່ພົບລາຍການ' : 'ຍັງບໍ່ມີ session'"
      :message="
        listQuery
          ? 'ບໍ່ພົບຜົນຕາມຄຳຄົ້ນຫາ.'
          : 'ກົດ “ໃໝ່” ເພື່ອເລີ່ມ session ທຳອິດ.'
      "
    />
    <ul v-else class="sessions">
      <li v-for="item in sessions" :key="item.id">
        <button type="button" class="session-open" @click="open(item)">
          <strong>{{ item.name }}</strong>
          <span class="session-meta">
            {{ statusLabel(item.status) }} ·
            {{ formatDate(item.started_at) }}
            <template v-if="item.ended_at">
              – {{ formatDate(item.ended_at) }}
            </template>
            · {{ item.people_count }} ຄົນ · {{ sourceLabel(item.source) }}
            · ຂອບເຂດ:
            {{ categoriesStore.scopeLabel(item.category_used) }}
          </span>
        </button>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.new-button {
  padding: 0.5rem 1rem;
  border: 1px solid #2563eb;
  border-radius: 0.5rem;
  background: #2563eb;
  color: #ffffff;
  font-weight: 600;
  text-decoration: none;
}

.sessions {
  margin: 0;
  padding: 0;
  list-style: none;
  display: grid;
  gap: 0.5rem;
}

.session-open {
  display: grid;
  gap: 0.2rem;
  width: 100%;
  padding: 0.6rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.6rem;
  background: #ffffff;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.session-meta {
  color: #52606d;
  font-size: 0.85rem;
}

.error {
  color: #b91c1c;
}
</style>
