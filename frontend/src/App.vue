<script setup lang="ts">
const appName = 'Visage'
</script>

<template>
  <main class="app">
    <section class="card">
      <h1>{{ appName }}</h1>
      <p class="tagline">Local face detection and recognition</p>
      <p class="note">
        Upload a photo, detect every face, and match people from your own gallery.
      </p>
    </section>
  </main>
</template>

<style scoped>
.app {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 2rem;
}

.card {
  max-width: 28rem;
  padding: 2.5rem;
  border-radius: 1rem;
  background: #ffffff;
  box-shadow: 0 10px 30px rgb(15 23 42 / 10%);
  text-align: center;
}

h1 {
  margin: 0;
  font-size: 2.5rem;
  letter-spacing: -0.03em;
}

.tagline {
  margin: 0.5rem 0 1rem;
  font-size: 1.125rem;
  font-weight: 600;
  color: #2563eb;
}

.note {
  margin: 0;
  line-height: 1.6;
  color: #52606d;
}
</style>
