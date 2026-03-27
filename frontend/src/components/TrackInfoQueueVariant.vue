<template>
  <div class="queue-item">
    <!-- Thumbnail -->
    <div class="queue-thumb">
      <img v-if="track.thumbnail_url" :src="track.thumbnail_url" :alt="track.title" class="queue-thumb-img" />
      <div v-else class="queue-thumb-placeholder">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
          <path d="M9 18V5l12-2v13" stroke="#c084fc" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="6" cy="18" r="3" stroke="#c084fc" stroke-width="1.5"/>
          <circle cx="18" cy="16" r="3" stroke="#c084fc" stroke-width="1.5"/>
        </svg>
      </div>
    </div>

    <!-- Track info -->
    <div class="queue-info">
      <span class="queue-title">{{ track.title }}</span>
      <span class="queue-sub">{{ track.album }}</span>
      <span class="queue-sub">{{ track.artist }}</span>
    </div>

    <!-- Reorder + Remove -->
    <div class="queue-actions">
      <div class="reorder-btns">
        <button class="reorder-btn" :disabled="index === 0" @click="$emit('move', track.id, index - 1)" aria-label="Move up">
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <polygon points="7,2 13,11 1,11" fill="#d0d0d0"/>
          </svg>
        </button>
        <button class="reorder-btn" @click="$emit('move', track.id, index + 1)" aria-label="Move down">
          <svg width="14" height="14" viewBox="0 0 14 14" fill="none">
            <polygon points="7,12 13,3 1,3" fill="#d0d0d0"/>
          </svg>
        </button>
      </div>
      <button class="remove-btn" @click="$emit('remove', track.id)" aria-label="Remove track">
        <span class="remove-x">X</span>
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Track } from '@/types'

defineProps<{
  track: Track
  index: number
}>()

defineEmits<{
  remove: [trackId: string]
  move: [trackId: string, newIndex: number]
}>()
</script>

<style scoped>
.queue-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 25px;
  height: 70px;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(192, 132, 252, 0.1);
}

.queue-item:last-child {
  border-bottom: none;
}

/* Thumbnail */

.queue-thumb {
  width: 70px;
  height: 70px;
  border-radius: 10px;
  background-color: #888888;
  flex-shrink: 0;
  overflow: hidden;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  display: flex;
  align-items: center;
  justify-content: center;
}

.queue-thumb-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.queue-thumb-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

/* Info */

.queue-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 2px;
  overflow: hidden;
}

.queue-title {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 16px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.queue-sub {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 12px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* Actions */

.queue-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
}

.reorder-btns {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.reorder-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 2px;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0.6;
  transition: opacity 0.1s;
}

.reorder-btn:hover:not(:disabled) { opacity: 1; }
.reorder-btn:disabled { opacity: 0.2; cursor: not-allowed; }

.remove-btn {
  width: 31px;
  height: 33px;
  background-color: #830202;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: opacity 0.15s;
}

.remove-btn:hover { opacity: 0.85; }
.remove-btn:active { opacity: 0.7; }

.remove-x {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 700;
  font-size: 20px;
  color: #060223;
  line-height: 1;
}
</style>
