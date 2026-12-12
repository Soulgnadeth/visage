<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { storeToRefs } from 'pinia'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import PersonForm from '../components/PersonForm.vue'
import { useToast } from '../composables/useToast'
import { useCategoriesStore } from '../stores/categories'
import { usePersonsStore } from '../stores/persons'
import type { PersonSummary } from '../types'

const PAGE_SIZE = 20

const personsStore = usePersonsStore()
const categoriesStore = useCategoriesStore()
const { persons, total, loading, error } = storeToRefs(personsStore)

const query = ref('')
const category = ref('')
const page = ref(1)
const showForm = ref(false)
const { success } = useToast()

const pages = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)))

function load(): void {
  void personsStore.load({
    query: query.value.trim() || undefined,
    category: category.value || undefined,
    page: page.value,
    page_size: PAGE_SIZE,
  })
}

function search(): void {
  page.value = 1
  load()
}

function goTo(next: number): void {
  page.value = next
  load()
}

function photoCount(personCount: number): string {
  return `${personCount} ຮູບ`
}

function onSaved(person: PersonSummary): void {
  showForm.value = false
  success(`ເພີ່ມ ${person.name} ແລ້ວ.`)
  load()
}

onMounted(() => {
  void categoriesStore.load()
  load()
})
</script>

<template>
  <section class="page">
    <div class="header">
      <h1>ບຸກຄົນ</h1>
      <button type="button" class="add" @click="showForm = !showForm">
        {{ showForm ? 'ປິດ' : 'ເພີ່ມບຸກຄົນ' }}
      </button>
    </div>

    <PersonForm
      v-if="showForm"
      @saved="onSaved"
      @cancel="showForm = false"
    />

    <form class="filters" @submit.prevent="search">
      <input
        v-model="query"
        type="search"
        placeholder="ຄົ້ນຫາດ້ວຍຊື່"
        aria-label="ຄົ້ນຫາດ້ວຍຊື່"
      />
      <select
        v-model="category"
        aria-label="ກັ່ນຕອງຕາມໝວດ"
        @change="search"
      >
        <option value="">ທຸກໝວດ</option>
        <option
          v-for="item in categoriesStore.categories"
          :key="item.id"
          :value="item.key"
        >
          {{ item.name }}
        </option>
      </select>
      <button type="submit">ຄົ້ນຫາ</button>
    </form>

    <p v-if="error" class="error">{{ error }}</p>
    <LoadingState v-if="loading" message="ກຳລັງໂຫຼດບຸກຄົນ…" />
    <EmptyState
      v-else-if="persons.length === 0"
      title="ບໍ່ພົບບຸກຄົນ"
      message="ເພີ່ມບຸກຄົນດ້ວຍຮູບອ້າງອິງ ເພື່ອໃຫ້ຮູ້ຈັກໄດ້."
    />
    <ul v-else class="grid">
      <li v-for="person in persons" :key="person.id" class="card">
        <RouterLink :to="`/people/${person.id}`" class="card-link">
          <img
            v-if="person.thumb_url"
            :src="person.thumb_url"
            :alt="person.name"
            class="thumb"
          />
          <span v-else class="thumb placeholder" aria-hidden="true">
            {{ person.name.charAt(0).toUpperCase() }}
          </span>
          <span class="name">{{ person.name }}</span>
          <span class="meta">
            {{ categoriesStore.nameOf(person.category) }} ·
            {{ photoCount(person.reference_count) }}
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
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  margin-bottom: 1rem;
}

.header h1 {
  margin: 0;
}

.add {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid #2563eb;
  background: #ffffff;
  color: #2563eb;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.filters {
  display: flex;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.filters input,
.filters select,
.filters button {
  padding: 0.5rem 0.75rem;
  border-radius: 0.5rem;
  border: 1px solid #cbd5e1;
  font: inherit;
}

.filters input {
  flex: 1;
  max-width: 22rem;
}

.filters button {
  background: #2563eb;
  border-color: #2563eb;
  color: #ffffff;
  font-weight: 600;
  cursor: pointer;
}

.error {
  color: #b91c1c;
}

.grid {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 1rem;
  grid-template-columns: repeat(auto-fill, minmax(13rem, 1fr));
}

.card-link {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  padding: 1rem;
  border-radius: 0.75rem;
  border: 1px solid #e2e8f0;
  background: #ffffff;
  color: inherit;
  text-decoration: none;
}

.card-link:hover {
  border-color: #2563eb;
}

.thumb {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border-radius: 0.5rem;
  background: #f1f5f9;
}

.placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 2rem;
  font-weight: 700;
  color: #94a3b8;
}

.name {
  font-weight: 600;
}

.meta {
  font-size: 0.9rem;
  color: #52606d;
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
