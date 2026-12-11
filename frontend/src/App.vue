<script setup lang="ts">
import { RouterLink, RouterView } from 'vue-router'
import ToastHost from './components/ToastHost.vue'
</script>

<template>
  <div class="app">
    <header class="topbar">
      <RouterLink to="/" class="brand">Visage</RouterLink>
      <nav class="nav" aria-label="ຫຼັກ">
        <RouterLink
          to="/"
          active-class="nav-home"
          exact-active-class="router-link-active"
        >
          ໜ້າຫຼັກ
        </RouterLink>
        <RouterLink to="/analyze">ວິເຄາະ</RouterLink>
        <RouterLink to="/video">ວິດີໂອ</RouterLink>
        <RouterLink to="/people">ບຸກຄົນ</RouterLink>
        <RouterLink to="/history">ປະຫວັດ</RouterLink>
        <RouterLink to="/settings">ການຕັ້ງຄ່າ</RouterLink>
        <RouterLink to="/about">ກ່ຽວກັບ</RouterLink>
      </nav>
    </header>
    <main class="content">
      <RouterView />
    </main>
    <footer class="footer">
      <p class="notice">
        <strong>ເພື່ອການສຶກສາເທົ່ານັ້ນ.</strong> Visage ຮູ້ຈັກສະເພາະຜູ້ທີ່ທ່ານໄດ້ເພີ່ມຮູບອ້າງອິງໃນຄັງຮູບຂອງທ່ານເທົ່ານັ້ນ; ຄົນອື່ນຈະສະແດງເປັນ “ບໍ່ຮູ້ຈັກ”. ຮູບອ້າງອິງຕ້ອງໄດ້ມາຢ່າງຖືກກົດໝາຍ ແລະ ໃຊ້ໂດຍມີການຍິນຍອມຈາກບຸກຄົນໃນຮູບ. ບໍ່ມີຖານຂໍ້ມູນດາລາສຳເລັດຮູບ ແລະ ແອັບບໍ່ເຄີຍດຶງຮູບຈາກເວັບໄຊ. ຮູບ ແລະ ເອັມເບດດິງທັງໝົດຢູ່ໃນເຄື່ອງນີ້.
      </p>
    </footer>
    <ToastHost />
  </div>
</template>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.topbar {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  row-gap: 0.5rem;
  column-gap: 2rem;
  padding: 0.9rem 2rem;
  background: #ffffff;
  border-bottom: 1px solid #e2e8f0;
}

.brand {
  font-size: 1.25rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #0f172a;
  text-decoration: none;
}

.nav {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 1.25rem;
}

.nav a {
  color: #52606d;
  text-decoration: none;
  font-weight: 600;
  padding: 0.25rem 0;
  border-bottom: 2px solid transparent;
}

.nav a.router-link-active {
  color: #2563eb;
  border-bottom-color: #2563eb;
}

.content {
  flex: 1;
  padding: 2rem;
  max-width: 72rem;
  width: 100%;
  margin: 0 auto;
  box-sizing: border-box;
}

.page h1 {
  margin-top: 0;
}

.page p {
  color: #52606d;
}

.footer {
  padding: 0.9rem 2rem;
  border-top: 1px solid #e2e8f0;
  background: #f8fafc;
}

.notice {
  max-width: 72rem;
  margin: 0 auto;
  font-size: 0.8rem;
  line-height: 1.5;
  color: #52606d;
}

@media (max-width: 640px) {
  .topbar {
    column-gap: 1rem;
    padding: 0.75rem 1rem;
  }

  .content {
    padding: 1.25rem 1rem;
  }

  .footer {
    padding: 0.75rem 1rem;
  }
}
</style>
