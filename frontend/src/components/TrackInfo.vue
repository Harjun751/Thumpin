<template>
  <div class="track-info">
    <p class="track-title">{{ title || 'No track playing' }}</p>
    <p v-if="title" class="track-sub">{{ artist }}<span v-if="album"> - {{ album }}</span></p>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  artist: string
  album: string
}>()
</script>

<style scoped>
.track-info {
  width: 500px;
  min-height: 86px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 0;
}

.track-title {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 24px;
  color: #d0d0d0;
  text-align: center;
  width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.track-sub {
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 15px;
  color: #d0d0d0;
  text-align: center;
  width: 100%;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
