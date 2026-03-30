<template>
  <div class="queue-tab">
    <div v-if="queue.length === 0" class="queue-empty">
      <p>Queue is empty.</p>
      <p class="queue-empty-hint">Search for tracks to add!</p>
    </div>
    <div v-else class="queue-list">
      <TrackInfoQueueVariant
        v-for="(track, index) in queue"
        :key="track.id"
        :track="track"
        :index="index"
        @remove="$emit('remove', $event)"
        @move="(tid, ni) => handleMove(tid, index, ni)"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Track } from '@/types'
import TrackInfoQueueVariant from './TrackInfoQueueVariant.vue'

const props = defineProps<{
  queue: Track[]
}>()

const emit = defineEmits<{
  remove: [trackId: string]
  reorder: [trackId: string, newIndex: number]
}>()

function handleMove(trackId: string, currentIndex: number, newIndex: number) {
  const clamped = Math.max(0, Math.min(props.queue.length - 1, newIndex))
  if (clamped === currentIndex) return
  emit('reorder', trackId, clamped)
}
</script>

<style scoped>
.queue-tab {
  display: flex;
  flex-direction: column;
  min-height: 100%;
}

.queue-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  gap: 8px;
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 20px;
  color: #c084fc;
  text-align: center;
}

.queue-empty-hint {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 14px;
  color: #7c5caa;
}

.queue-list {
  display: flex;
  flex-direction: column;
}
</style>
