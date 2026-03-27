<template>
  <header class="app-header">
    <div class="logo-group">
      <!-- Boombox icon (simplified SVG matching Figma component) -->
      <svg class="boombox-icon" width="38" height="38" viewBox="0 0 38 38" fill="none" xmlns="http://www.w3.org/2000/svg">
        <rect x="1" y="8" width="36" height="24" rx="3" fill="#1a1640" stroke="#2a2660" stroke-width="1.2"/>
        <!-- Left speaker -->
        <circle cx="9" cy="20" r="6.5" fill="#0a0820" stroke="#1e1a4a" stroke-width="1"/>
        <circle cx="9" cy="20" r="4.5" fill="#12103a" stroke="#28245a" stroke-width="1"/>
        <circle cx="9" cy="20" r="2.5" fill="#4a469a" opacity="0.8"/>
        <!-- Right speaker -->
        <circle cx="29" cy="20" r="6.5" fill="#0a0820" stroke="#1e1a4a" stroke-width="1"/>
        <circle cx="29" cy="20" r="4.5" fill="#12103a" stroke="#28245a" stroke-width="1"/>
        <circle cx="29" cy="20" r="2.5" fill="#4a469a" opacity="0.8"/>
        <!-- Center controls -->
        <rect x="14" y="14" width="10" height="3" rx="1" fill="#12103a" stroke="#1e1a40" stroke-width="0.7"/>
        <rect x="14" y="19" width="10" height="3" rx="1" fill="#12103a" stroke="#1e1a40" stroke-width="0.7"/>
        <!-- Antenna -->
        <line x1="30" y1="8" x2="33" y2="2" stroke="#2a2660" stroke-width="1.5" stroke-linecap="round"/>
        <line x1="8" y1="8" x2="5" y2="2" stroke="#2a2660" stroke-width="1.5" stroke-linecap="round"/>
        <!-- Handle -->
        <rect x="13" y="4" width="12" height="4" rx="2" fill="#1a1640" stroke="#2a2660" stroke-width="1"/>
      </svg>
      <div class="logo-text">
        <span class="logo-name">Thumpin'</span>
        <span class="logo-sub">ONLINE JUKEBOX</span>
      </div>
    </div>
    <div v-if="roomId" class="room-id-display">
      <span class="room-id-label">ROOM ID</span>
      <span class="room-id-value">{{ roomId }}</span>
    </div>
  </header>
</template>

<script setup lang="ts">
defineProps<{
  roomId?: string
}>()
</script>

<style scoped>
.app-header {
  width: 100%;
  height: 76px;
  background-color: #060223;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  flex-shrink: 0;
}

.logo-group {
  display: flex;
  align-items: center;
  gap: 10px;
}

.boombox-icon {
  flex-shrink: 0;
}

.logo-text {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.logo-name {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 30px;
  color: #c084fc;
  line-height: 1;
}

.logo-sub {
  font-family: 'Inter', sans-serif;
  font-weight: 700;
  font-size: 12px;
  color: #7c5caa;
  line-height: 1;
}

.room-id-display {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 2px;
}

.room-id-label {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 16px;
  color: #c084fc;
  line-height: 1;
}

.room-id-value {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 16px;
  color: #c084fc;
  line-height: 1;
}
</style>
