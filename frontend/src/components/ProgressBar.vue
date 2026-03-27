<template>
  <div class="progress-bar-container">
    <div class="progress-track">
      <div class="progress-fill" :style="{ width: progressPercent + '%' }"></div>
      <div class="progress-thumb" :style="{ left: progressPercent + '%' }"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  positionMs: number
  durationMs: number
}>()

const progressPercent = computed(() => {
  if (!props.durationMs) return 0
  return Math.min(100, (props.positionMs / props.durationMs) * 100)
})
</script>

<style scoped>
.progress-bar-container {
  width: 100%;
  height: 7px;
  background-color: #1a0a3a;
  position: relative;
}

.progress-track {
  position: relative;
  width: 100%;
  height: 100%;
}

.progress-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background-color: #c084fc;
  transition: width 0.25s linear;
}

.progress-thumb {
  position: absolute;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background-color: #c084fc;
  transition: left 0.25s linear;
}
</style>
