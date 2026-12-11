<script setup lang="ts">
import { computed } from 'vue'
import type { Face } from '../types'

const props = withDefaults(
  defineProps<{
    imageUrl: string
    width: number
    height: number
    faces: Face[]
    alt?: string
    activeFaceId?: number | null
    showAll?: boolean
  }>(),
  {
    alt: 'ຮູບທີ່ອັບໂຫຼດ',
    activeFaceId: null,
    showAll: false,
  },
)

const emit = defineEmits<{
  hover: [faceId: number | null]
  select: [faceId: number]
}>()

const viewBox = computed(() => `0 0 ${props.width} ${props.height}`)

function label(face: Face): string {
  const name = face.person?.name ?? 'ບໍ່ຮູ້ຈັກ'
  return face.similarity == null
    ? name
    : `${name} · ${Math.round(face.similarity * 100)}%`
}

function pct(value: number, total: number): string {
  return `${(value / total) * 100}%`
}

function visible(face: Face): boolean {
  return props.showAll || face.id === props.activeFaceId
}
</script>

<template>
  <div class="overlay">
    <img :src="imageUrl" :alt="alt" class="image" />
    <svg
      class="boxes"
      :viewBox="viewBox"
      preserveAspectRatio="xMidYMid meet"
      aria-hidden="true"
    >
      <rect
        v-for="face in faces"
        :key="face.id"
        :x="face.bbox.x"
        :y="face.bbox.y"
        :width="face.bbox.w"
        :height="face.bbox.h"
        class="box"
        :class="{
          unknown: !face.person,
          active: face.id === activeFaceId,
          visible: visible(face),
        }"
        vector-effect="non-scaling-stroke"
        @mouseenter="emit('hover', face.id)"
        @mouseleave="emit('hover', null)"
        @click="emit('select', face.id)"
      />
    </svg>
    <template v-for="face in faces" :key="`label-${face.id}`">
      <span
        v-if="visible(face)"
        class="label"
      :class="{
        unknown: !face.person,
        active: face.id === activeFaceId,
      }"
      :style="{
        left: pct(face.bbox.x, width),
        top: pct(face.bbox.y, height),
      }"
      @mouseenter="emit('hover', face.id)"
      @mouseleave="emit('hover', null)"
      @click="emit('select', face.id)"
    >
      {{ label(face) }}
    </span>
    </template>
  </div>
</template>

<style scoped>
.overlay {
  position: relative;
  display: inline-block;
  max-width: 100%;
}

.image {
  display: block;
  width: 100%;
  height: auto;
  border-radius: 0.5rem;
}

.boxes {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.box {
  fill: transparent;
  stroke: transparent;
  stroke-width: 2;
  pointer-events: all;
  cursor: pointer;
}

.box.visible {
  stroke: #2563eb;
}

.box.visible.unknown {
  stroke: #dc2626;
  stroke-dasharray: 6 3;
}

.box.visible.active {
  stroke-width: 4;
}

.label {
  position: absolute;
  max-width: 90%;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding: 0.1rem 0.4rem;
  border-radius: 0.25rem;
  background: #2563eb;
  color: #ffffff;
  font-size: 0.75rem;
  line-height: 1.4;
  cursor: pointer;
}

.label.unknown {
  background: #dc2626;
}

.label.active {
  background: #0f172a;
}
</style>
