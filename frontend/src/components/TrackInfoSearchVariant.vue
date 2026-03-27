<template>
  <div class="search-result-item">
    <!-- Thumbnail -->
    <div class="result-thumb">
      <img v-if="result.thumbnail_url" :src="result.thumbnail_url" :alt="result.title" class="result-thumb-img" />
      <div v-else class="result-thumb-placeholder">
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
          <path d="M9 18V5l12-2v13" stroke="#c084fc" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <circle cx="6" cy="18" r="3" stroke="#c084fc" stroke-width="1.5"/>
          <circle cx="18" cy="16" r="3" stroke="#c084fc" stroke-width="1.5"/>
        </svg>
      </div>
    </div>

    <!-- Track info -->
    <div class="result-info">
      <span class="result-title">{{ result.title }}</span>
      <span class="result-sub">{{ result.album }}</span>
      <span class="result-sub">{{ result.artist }}</span>
      <span class="result-source">
        <img v-if="result.source_logo_url" :src="result.source_logo_url" :alt="result.source_name" class="source-logo" />
        <span class="source-name">{{ result.source_name }}</span>
      </span>
    </div>

    <!-- Add button -->
    <button
      class="add-btn"
      :disabled="added"
      @click="handleAdd"
      aria-label="Add to queue"
    >
      <span class="add-label">{{ added ? '✓' : '+' }}</span>
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { SearchResult } from '@/types'

const props = defineProps<{
  result: SearchResult
}>()

const emit = defineEmits<{
  add: [result: SearchResult]
}>()

const added = ref(false)

function handleAdd() {
  if (added.value) return
  added.value = true
  emit('add', props.result)
  // Reset after 2s to allow re-adding if needed
  setTimeout(() => { added.value = false }, 2000)
}
</script>

<style scoped>
.search-result-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 0 25px;
  height: 70px;
  flex-shrink: 0;
  border-bottom: 1px solid rgba(192, 132, 252, 0.1);
}

.search-result-item:last-child {
  border-bottom: none;
}

/* Thumbnail */

.result-thumb {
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

.result-thumb-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.result-thumb-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}

/* Info */

.result-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1px;
  overflow: hidden;
}

.result-title {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 16px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.result-sub {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 12px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.result-source {
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 1px;
}

.source-logo {
  width: 14px;
  height: 14px;
  object-fit: contain;
}

.source-name {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-style: italic;
  font-size: 12px;
  color: #d0d0d0;
}

/* Add button */

.add-btn {
  width: 31px;
  height: 33px;
  background-color: #2d9275;
  border: none;
  border-radius: 5px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: opacity 0.15s, background-color 0.2s;
}

.add-btn:hover:not(:disabled) { opacity: 0.85; }
.add-btn:active:not(:disabled) { opacity: 0.7; }
.add-btn:disabled { background-color: #1a6b55; cursor: default; }

.add-label {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 20px;
  color: #000000;
  line-height: 1;
}
</style>
