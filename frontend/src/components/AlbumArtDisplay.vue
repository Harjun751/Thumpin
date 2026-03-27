<template>
  <div class="album-art-wrapper">
    <img
      v-if="thumbnailUrl"
      class="album-art-img"
      :src="thumbnailUrl"
      alt="Album art"
    />
    <div v-else class="album-art-placeholder">
      <!-- Music note placeholder -->
      <svg width="80" height="80" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M9 18V5l12-2v13" stroke="#c084fc" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
        <circle cx="6" cy="18" r="3" stroke="#c084fc" stroke-width="1.5"/>
        <circle cx="18" cy="16" r="3" stroke="#c084fc" stroke-width="1.5"/>
      </svg>
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  thumbnailUrl: string | null
}>()
</script>

<style scoped>
.album-art-wrapper {
  width: 500px;
  height: 500px;
  border-radius: 10px;
  overflow: hidden;
  background-color: #888888;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: center;
}

.album-art-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.album-art-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
}
</style>
