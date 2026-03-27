<template>
  <div class="search-bar">
    <input
      ref="inputRef"
      v-model="query"
      class="search-input"
      type="text"
      placeholder="Enter Search Term Here"
      @keydown.enter="submit"
    />
    <button class="search-icon-btn" @click="submit" aria-label="Search">
      <!-- Magnifying glass icon -->
      <svg width="22" height="22" viewBox="0 0 22 22" fill="none">
        <circle cx="9" cy="9" r="7" stroke="#d0d0d0" stroke-width="2"/>
        <line x1="14.5" y1="14.5" x2="20" y2="20" stroke="#d0d0d0" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

const emit = defineEmits<{
  search: [query: string]
}>()

const query = ref('')
const inputRef = ref<HTMLInputElement | null>(null)

function submit() {
  const q = query.value.trim()
  if (q) {
    emit('search', q)
  }
}
</script>

<style scoped>
.search-bar {
  width: 500px;
  height: 60px;
  display: flex;
  align-items: center;
  background-color: #474747;
  border-radius: 10px;
  overflow: hidden;
  flex-shrink: 0;
}

.search-input {
  flex: 1;
  height: 100%;
  background: transparent;
  border: none;
  outline: none;
  padding: 0 16px;
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 20px;
  color: #d0d0d0;
}

.search-input::placeholder {
  color: #878787;
}

.search-icon-btn {
  width: 56px;
  height: 100%;
  background: transparent;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  transition: opacity 0.15s;
}

.search-icon-btn:hover { opacity: 0.75; }
.search-icon-btn:active { opacity: 0.5; }
</style>
