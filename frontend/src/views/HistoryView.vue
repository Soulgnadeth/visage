<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import { useAnalysesStore } from '../stores/analyses'

const PAGE_SIZE = 20

const analysesStore = useAnalysesStore()
const { analyses, total, loading, error } = storeToRefs(analysesStore)
const page = ref(1)

const pages = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)))

function load(): void {
  void analysesStore.load({ page: page.value, page_size: PAGE_SIZE })
}

function goTo(next: number): void {
  page.value = next
  load()
}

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

onMounted(load)
</script>

<template>
  <section class="page">
    <h1>ປະຫວັດ</h1>

    <p v-if="error" class="error">{{ error }}</p>
    <LoadingState v-if="loading" message="ກຳລັງໂຫຼດປະຫວັດ…" />
    <EmptyState
      v-else-if="analyses.length === 0"
      title="ຍັງບໍ່ມີການວິເຄາະ"
      message="ອັບໂຫຼດຮູບໃນໜ້າວິເຄາະ ເພື່ອເລີ່ມຕົ້ນ."
    />
    <ul v-else class="history">
      <li v-for="analysis in analyses" :key="analysis.id">
        <RouterLink :to="`/analyses/${analysis.id}`" class="item">
          <img
            v-if="analysis.thumb_url"
            :src="analysis.thumb_url"
            :alt="analysis.original_filename"
            class="thumb"
          />
          <span v-else class="thumb placeholder" aria-hidden="true" />
          <span class="meta">
            <span class="date">{{ formatDate(analysis.created_at) }}</span>
            <span class="count">{{ faceCount(analysis.face_count) }}</span>
          </span>
        </RouterLink>
      </li>
    </ul>

    <nav v-if="pages > 1" class="pagination" aria-label="ການແບ່ງໜ້າ">
      <button type="button" :disabled="page === 1" @click="goTo(page - 1)">
        ກ່ອນໜ້າ
      </button>
      <span>ໜ້າ {{ page }} ຈາກ {{ pages }}</span>
      <button
        type="button"
        :disabled="page === pages"
        @click="goTo(page + 1)"
      >
        ຕໍ່ໄປ
      </button>
    </nav>
  </section>
</template>

<style scoped>
.error {
  color: #b91c1c;
}

.history {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.75rem;
}

.item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
  color: inherit;
  text-decoration: none;
}

.item:hover {
  border-color: #2563eb;
}

.thumb {
  width: 6rem;
  height: 4.5rem;
  object-fit: cover;
  border-radius: 0.5rem;
  background: #f1f5f9;
}

.placeholder {
  display: block;
}

.meta {
  display: grid;
  gap: 0.2rem;
}

.date {
  font-weight: 600;
}

.count {
  color: #52606d;
  font-size: 0.9rem;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-top: 1.5rem;
}

.pagination button {
  padding: 0.4rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  background: #ffffff;
  font: inherit;
  cursor: pointer;
}

.pagination button:disabled {
  opacity: 0.5;
  cursor: default;
}
</style>
