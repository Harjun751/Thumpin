<template>
  <div class="music-room">
    <p>Music Room: {{ id }}</p>
  </div>
</template>

<script setup lang="ts">
// Placeholder — implemented in WP06
defineProps<{ id: string }>()
</script>

<style scoped>
.music-room {
  min-height: 100vh;
  background-color: #060223;
  color: white;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
