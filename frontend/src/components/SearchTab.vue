<template>
  <div class="search-tab">
    <div class="search-bar-row">
      <SearchBar @search="handleSearch" />
    </div>

    <!-- Initial state -->
    <div v-if="state === 'initial'" class="search-message">
      <p>Search YouTube and SoundCloud</p>
      <p class="search-hint">for tracks to add to the queue</p>
    </div>

    <!-- Loading state -->
    <div v-else-if="state === 'loading'" class="search-message">
      <p class="search-loading">Searching...</p>
    </div>

    <!-- Error state -->
    <div v-else-if="state === 'error'" class="search-message">
      <p class="search-error">{{ errorMessage }}</p>
      <p class="search-hint">Please try again.</p>
    </div>

    <!-- No results -->
    <div v-else-if="state === 'empty'" class="search-message">
      <p>No results for <em>"{{ lastQuery }}"</em></p>
      <p class="search-hint">Try a different search term.</p>
    </div>

    <!-- Results -->
    <div v-else-if="state === 'results'" class="results-list">
      <TrackInfoSearchVariant
        v-for="result in results"
        :key="`${result.source}:${result.source_id}`"
        :result="result"
        @add="handleAdd"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import type { SearchResult } from '@/types'
import SearchBar from './SearchBar.vue'
import TrackInfoSearchVariant from './TrackInfoSearchVariant.vue'

const emit = defineEmits<{
  add: [result: SearchResult]
}>()

type State = 'initial' | 'loading' | 'results' | 'empty' | 'error'

const state = ref<State>('initial')
const results = ref<SearchResult[]>([])
const lastQuery = ref('')
const errorMessage = ref('')

async function handleSearch(query: string) {
  lastQuery.value = query
  state.value = 'loading'
  results.value = []
  errorMessage.value = ''

  try {
    const res = await fetch(`/api/search?q=${encodeURIComponent(query)}&limit=10`)
    if (!res.ok) throw new Error(`Search failed: ${res.status}`)
    const data = await res.json()
    results.value = (data.results as SearchResult[]) ?? []
    state.value = results.value.length > 0 ? 'results' : 'empty'
  } catch (err) {
    console.error('[Search] Error:', err)
    errorMessage.value = 'Search failed. Please try again.'
    state.value = 'error'
  }
}

function handleAdd(result: SearchResult) {
  emit('add', result)
}
</script>

<style scoped>
.search-tab {
  display: flex;
  flex-direction: column;
  min-height: 100%;
}

.search-bar-row {
  padding: 20px 25px 16px;
  flex-shrink: 0;
}

.search-message {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 50px 24px;
  gap: 8px;
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 18px;
  color: #c084fc;
  text-align: center;
}

.search-hint {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 14px;
  color: #7c5caa;
}

.search-loading {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 16px;
  color: #d0d0d0;
}

.search-error {
  color: #f87171;
}

.results-list {
  display: flex;
  flex-direction: column;
}
</style>
