<script setup lang="ts">
import { computed } from 'vue'
import { RouterLink, RouterView, useRoute } from 'vue-router'
import ToastHost from './components/ToastHost.vue'

const route = useRoute()
const analyzeActive = computed(
  () =>
    route.path === '/analyze' ||
    route.path.startsWith('/analyze/') ||
    route.path.startsWith('/analyses/'),
)
const videoActive = computed(
  () => route.path === '/video' || route.path.startsWith('/video/'),
)
const cameraActive = computed(
  () => route.path === '/camera' || route.path.startsWith('/camera/'),
)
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
        <RouterLink
          to="/analyze"
          :class="{ 'router-link-active': analyzeActive }"
        >
          ວິເຄະ
        </RouterLink>
        <RouterLink
          to="/video"
          :class="{ 'router-link-active': videoActive }"
        >
          ວິດີໂອ
        </RouterLink>
        <RouterLink
          to="/camera"
          :class="{ 'router-link-active': cameraActive }"
        >
          ກ້ອງ
        </RouterLink>
        <RouterLink to="/people">ບຸກຄົນ</RouterLink>
        <RouterLink to="/settings">ການຕັ້ງຄ່າ</RouterLink>
        <RouterLink to="/about">ກ່ຽວກັບ</RouterLink>
      </nav>
    </header>
    <main class="content">
      <RouterView />
    </main>
    <footer class="footer">
      <p class="license">
        <a href="/LICENSE" target="_blank" rel="noopener noreferrer">
          MIT License
        </a>
        · © 2026 Visage contributors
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

.license {
  max-width: 72rem;
  margin: 0 auto;
  font-size: 0.8rem;
  line-height: 1.5;
  color: #52606d;
}

.license a {
  color: #2563eb;
  font-weight: 600;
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
