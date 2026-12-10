<script setup lang="ts">
withDefaults(defineProps<{ title: string; message?: string }>(), {
  message: '',
})
</script>

<template>
  <div class="empty">
    <h2>{{ title }}</h2>
    <p v-if="message">{{ message }}</p>
    <slot />
  </div>
</template>

<style scoped>
.empty {
  padding: 2rem;
  border: 1px dashed #cbd5e1;
  border-radius: 0.75rem;
  background: #f8fafc;
  text-align: center;
}

.empty h2 {
  margin: 0 0 0.5rem;
  font-size: 1.1rem;
  color: #334155;
}

.empty p {
  margin: 0;
  color: #52606d;
}
</style>
