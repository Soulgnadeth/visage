<script setup lang="ts">
withDefaults(
  defineProps<{
    open: boolean
    title: string
    message: string
    confirmLabel?: string
    cancelLabel?: string
  }>(),
  { confirmLabel: 'ຢືນຢັນ', cancelLabel: 'ຍົກເລີກ' },
)

const emit = defineEmits<{
  confirm: []
  cancel: []
}>()
</script>

<template>
  <div
    v-if="open"
    class="backdrop"
    role="presentation"
    @click.self="emit('cancel')"
  >
    <div
      class="dialog"
      role="alertdialog"
      aria-modal="true"
      :aria-label="title"
    >
      <h2>{{ title }}</h2>
      <p>{{ message }}</p>
      <div class="actions">
        <button type="button" class="secondary" @click="emit('cancel')">
          {{ cancelLabel }}
        </button>
        <button type="button" class="danger" @click="emit('confirm')">
          {{ confirmLabel }}
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.backdrop {
  position: fixed;
  inset: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
  background: rgb(15 23 42 / 45%);
  z-index: 20;
}

.dialog {
  width: min(24rem, 100%);
  padding: 1.5rem;
  border-radius: 0.75rem;
  background: #ffffff;
  box-shadow: 0 20px 50px rgb(15 23 42 / 25%);
}

.dialog h2 {
  margin: 0 0 0.5rem;
  font-size: 1.15rem;
}

.dialog p {
  margin: 0 0 1.25rem;
  color: #52606d;
  line-height: 1.5;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
}

button {
  padding: 0.5rem 1rem;
  border-radius: 0.5rem;
  border: 1px solid transparent;
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}

.secondary {
  background: #f1f5f9;
  color: #334155;
}

.danger {
  background: #dc2626;
  color: #ffffff;
}
</style>
