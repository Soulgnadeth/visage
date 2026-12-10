<script setup lang="ts">
import type { Face } from '../types'

withDefaults(defineProps<{ faces: Face[]; activeFaceId?: number | null }>(), {
  activeFaceId: null,
})

const emit = defineEmits<{
  hover: [faceId: number | null]
  select: [faceId: number]
  assign: [faceId: number]
}>()

function nameOf(face: Face): string {
  return face.person?.name ?? 'ບໍ່ຮູ້ຈັກ'
}

function scoreOf(face: Face): string {
  return face.similarity == null
    ? '—'
    : `${Math.round(face.similarity * 100)}%`
}
</script>

<template>
  <ul class="face-list">
    <li v-for="face in faces" :key="face.id" class="item">
      <button
        type="button"
        class="row"
        :class="{
          unknown: !face.person,
          active: face.id === activeFaceId,
        }"
        @mouseenter="emit('hover', face.id)"
        @mouseleave="emit('hover', null)"
        @focus="emit('hover', face.id)"
        @blur="emit('hover', null)"
        @click="emit('select', face.id)"
      >
        <span class="name">{{ nameOf(face) }}</span>
        <span class="score">{{ scoreOf(face) }}</span>
      </button>
      <button
        type="button"
        class="assign"
        :aria-label="`ກຳນົດ ${nameOf(face)}`"
        @click="emit('assign', face.id)"
      >
        ກຳນົດ
      </button>
    </li>
  </ul>
</template>

<style scoped>
.face-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 0.4rem;
}

.item {
  display: flex;
  gap: 0.4rem;
}

.row {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  flex: 1;
  padding: 0.5rem 0.75rem;
  border: 1px solid #e2e8f0;
  border-radius: 0.5rem;
  background: #ffffff;
  font: inherit;
  text-align: left;
  cursor: pointer;
}

.row:hover,
.row.active {
  border-color: #2563eb;
  background: #eff6ff;
}

.row.unknown .name {
  color: #b91c1c;
}

.row.unknown {
  border-style: dashed;
}

.name {
  font-weight: 600;
}

.score {
  color: #52606d;
}

.assign {
  padding: 0.5rem 0.75rem;
  border: 1px solid #cbd5e1;
  border-radius: 0.5rem;
  background: #ffffff;
  color: #2563eb;
  font: inherit;
  font-size: 0.85rem;
  font-weight: 600;
  cursor: pointer;
}

.assign:hover {
  border-color: #2563eb;
}
</style>
