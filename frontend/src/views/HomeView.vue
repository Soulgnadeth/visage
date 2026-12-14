<script setup lang="ts">
import { RouterLink } from 'vue-router'

const cards = [
  {
    to: '/analyze',
    title: 'ວິເຄາະ',
    description: 'ອັບໂຫຼດຮູບ ແລະ ເບິ່ງປະຫວັດການວິເຄາະ.',
  },
  {
    to: '/video',
    title: 'ວິດີໂອ',
    description: 'ວິເຄາະວິດີໂອສັ້ນ ແລະ ເບິ່ງກອບອ້ອມເທິງຕົວຫຼິ້ນ.',
  },
  {
    to: '/camera',
    title: 'ກ້ອງ',
    description: 'session ກັບກ້ອງ IP ຫຼື ກ້ອງຄອມພິວເຕີ ແລະ ປະຫວັດ.',
  },
  {
    to: '/people',
    title: 'ບຸກຄົນ',
    description: 'ຈັດການຄັງຮູບ ແລະ ຮູບອ້າງອິງ.',
  },
  {
    to: '/settings',
    title: 'ການຕັ້ງຄ່າ',
    description: 'Threshold, ໝວດ ແລະ ການຕັ້ງຄ່າກ້ອງ.',
  },
  {
    to: '/about',
    title: 'ກ່ຽວກັບ',
    description: 'ຂໍ້ມູນໂຄງການ, ຜູ້ຈັດທຳ ແລະ ຈັນຍາບັນ.',
  },
]
</script>

<template>
  <section class="page home">
    <h1>Visage</h1>
    <p class="lead">ເລືອກເມນູທີ່ຕ້ອງການ.</p>

    <ul class="card-grid">
      <li v-for="card in cards" :key="card.to">
        <RouterLink :to="card.to" class="card">
          <strong>{{ card.title }}</strong>
          <span>{{ card.description }}</span>
        </RouterLink>
      </li>
    </ul>
  </section>
</template>

<style scoped>
.lead {
  font-size: 1rem;
  color: #52606d;
}

.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(14rem, 1fr));
  gap: 1rem;
  margin: 1.5rem 0 0;
  padding: 0;
  list-style: none;
}

.card {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  height: 100%;
  box-sizing: border-box;
  padding: 1.25rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.75rem;
  background: #ffffff;
  color: #0f172a;
  text-decoration: none;
}

.card:hover,
.card:focus-visible {
  border-color: #2563eb;
  box-shadow: 0 3px 10px rgba(37, 99, 235, 0.12);
}

.card strong {
  font-size: 1.15rem;
  color: #1d4ed8;
}

.card span {
  font-size: 0.9rem;
  line-height: 1.5;
  color: #52606d;
}
</style>
