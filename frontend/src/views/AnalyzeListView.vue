<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import EmptyState from '../components/EmptyState.vue'
import HistorySearch from '../components/HistorySearch.vue'
import LoadingState from '../components/LoadingState.vue'
import { useAnalysesStore } from '../stores/analyses'
import { useCategoriesStore } from '../stores/categories'
import type { AnalysisSummary } from '../types'

const route = useRoute()
const router = useRouter()
const analysesStore = useAnalysesStore()
const categoriesStore = useCategoriesStore()
const {
  analyses,
  loading: historyLoading,
  error: historyError,
} = storeToRefs(analysesStore)
const query = ref('')
const openingId = ref<number | null>(null)

const listQuery = computed(() =>
  route.query.q ? String(route.query.q) : '',
)

function formatDate(value: string): string {
  const iso = value.endsWith('Z') ? value : `${value}Z`
  return new Intl.DateTimeFormat('lo-LA', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(new Date(iso))
}

function faceCount(count: number): string {
  return `${count} ໜ້າ`
}

function load(): void {
  void analysesStore.load({
    page: 1,
    page_size: 100,
    query: listQuery.value || undefined,
  })
}

async function submitSearch(value: string): Promise<void> {
  query.value = value
  await router.replace({
    path: '/analyze',
    query: value ? { q: value } : {},
  })
  load()
}

async function openAnalysis(item: AnalysisSummary): Promise<void> {
  openingId.value = item.id
  try {
    await router.push({
      path: `/analyses/${item.id}`,
      query: listQuery.value ? { q: listQuery.value } : {},
    })
  } finally {
    openingId.value = null
  }
}

onMounted(() => {
  query.value = listQuery.value
  void categoriesStore.load()
  load()
})
</script>

<template>
  <section class="page">
    <div class="toolbar">
      <div>
        <h1>ວິເຄະ</h1>
        <p>ປະຫວັດການວິເຄາະຮູບ. ເລືອກ "ໃໝ່" ເພື່ອອັບໂຫຼດ ແລະ ວິເຄາະຮູບໃໝ່.</p>
      </div>
      <RouterLink to="/analyze/new" class="new-button">
        ໃໝ່
      </RouterLink>
    </div>

    <HistorySearch
      :model-value="query"
      placeholder="ຄົ້ນຫາຕາມຊື່ໄຟລ້ອມ…"
      @submit="submitSearch"
    />

    <p v-if="historyError" class="error" role="alert">
      {{ historyError }}
    </p>
    <LoadingState
      v-if="historyLoading"
      message="ກຳລັງໂຫຼດປະຫວັດ…"
    />
    <EmptyState
      v-else-if="analyses.length === 0"
      :title="listQuery ? 'ບໍ່ພົບລາຍການ' : 'ຍັງບໍ່ມີການວິເຄາະ'"
      :message="
        listQuery
          ? 'ບໍ່ພົບຜົນຕາມຄຳຄົ້ນຫາ.'
          : 'ກົດ “ໃໝ່” ເພື່ອອັບໂຫຼດຮູບ ແລະ ເລີ່ມຕົ້ນ.'
      "
    />
    <ul v-else class="items">
      <li v-for="item in analyses" :key="item.id">
        <button
          type="button"
          class="item"
          :disabled="openingId === item.id"
          @click="openAnalysis(item)"
        >
          <img
            v-if="item.thumb_url"
            :src="item.thumb_url"
            :alt="item.original_filename"
            class="thumb"
          />
          <span v-else class="thumb placeholder" aria-hidden="true" />
          <span class="meta">
            <strong>{{ item.original_filename }}</strong>
            <span>{{ formatDate(item.created_at) }}</span>
            <span>
              {{ faceCount(item.face_count) }} · ຂອບເຂດ:
              {{ categoriesStore.scopeLabel(item.category_used) }}
            </span>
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
  height: 3rem;
  object-fit: cover;
  border-radius: 0.4rem;
  flex: 0 0 auto;
}

.placeholder {
  background: #e2e8f0;
}

.meta {
  display: grid;
  gap: 0.15rem;
  font-size: 0.85rem;
  color: #52606d;
}

.meta strong {
  color: #0f172a;
}

.error {
  color: #b91c1c;
}
</style>
