<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import EmptyState from '../components/EmptyState.vue'
import HistorySearch from '../components/HistorySearch.vue'
import LoadingState from '../components/LoadingState.vue'
import { useCategoriesStore } from '../stores/categories'
import { useVideosStore } from '../stores/videos'
import type { VideoAnalysisSummary } from '../types'

const route = useRoute()
const router = useRouter()
const store = useVideosStore()
const categoriesStore = useCategoriesStore()
const query = ref('')

const listQuery = computed(() =>
  route.query.q ? String(route.query.q) : '',
)

function seconds(ms: number): string {
  return `${(ms / 1000).toFixed(1)} s`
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

function load(): void {
  void store.load({
    page: 1,
    page_size: 10,
    query: listQuery.value || undefined,
  })
}

async function submitSearch(value: string): Promise<void> {
  query.value = value
  await router.replace({
    path: '/video',
    query: value ? { q: value } : {},
  })
  load()
}

function open(item: VideoAnalysisSummary): void {
  void router.push({
    path: `/video/${item.id}`,
    query: listQuery.value ? { q: listQuery.value } : {},
  })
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
        <h1>ວິດີໂອ</h1>
        <p>ປະຫວັດການວິເຄາະວິດີໂອ. ເລືອກ "ໃໝ່" ເພື່ອອັບໂຫຼດວິດີໂອໃໝ່.</p>
      </div>
      <RouterLink to="/video/new" class="new-button">ໃໝ່</RouterLink>
    </div>

    <HistorySearch
      :model-value="query"
      placeholder="ຄົ້ນຫາຕາມຊື່ໄຟລ້ອມ…"
      @submit="submitSearch"
    />

    <LoadingState v-if="store.loading" message="ກຳລັງໂຫຼດລາຍການ…" />
    <p v-else-if="store.error" class="error" role="alert">
      {{ store.error }}
    </p>
    <EmptyState
      v-else-if="store.videos.length === 0"
      :title="listQuery ? 'ບໍ່ພົບລາຍການ' : 'ຍັງບໍ່ມີວິດີໂອ'"
      :message="
        listQuery
          ? 'ບໍ່ພົບຜົນຕາມຄຳຄົ້ນຫາ.'
          : 'ກົດ “ໃໝ່” ເພື່ອອັບໂຫຼດວິດີໂອ.'
      "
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

.meta strong {
  color: #0f172a;
}

.error {
  color: #b91c1c;
}
</style>
