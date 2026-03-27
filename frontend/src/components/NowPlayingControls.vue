<template>
  <div class="now-playing-bar">
    <ProgressBar :position-ms="positionMs" :duration-ms="track?.duration_ms ?? 0" />
    <div class="bar-body">
      <!-- Compact track info (left) -->
      <div class="compact-info">
        <span class="compact-title">{{ track?.title ?? '' }}</span>
        <span class="compact-sub">{{ track ? `${track.artist}${track.album ? ' - ' + track.album : ''}` : '' }}</span>
        <span class="compact-time">{{ formatTime(positionMs) }}/{{ formatTime(track?.duration_ms ?? 0) }}</span>
      </div>

      <!-- Playback controls (center) -->
      <div class="controls">
        <!-- Play / Pause button -->
        <button class="play-btn" :disabled="!track" @click="onPlayPause" :aria-label="isPlaying ? 'Pause' : 'Play'">
          <!-- Play triangle -->
          <svg v-if="!isPlaying" width="30" height="30" viewBox="0 0 30 30" fill="none">
            <polygon points="6,3 27,15 6,27" fill="#060223"/>
          </svg>
          <!-- Pause bars -->
          <svg v-else width="30" height="30" viewBox="0 0 30 30" fill="none">
            <rect x="5" y="4" width="8" height="22" rx="1" fill="#060223"/>
            <rect x="17" y="4" width="8" height="22" rx="1" fill="#060223"/>
          </svg>
        </button>

        <!-- Skip button -->
        <button class="skip-btn" :disabled="!track" @click="$emit('skip')" aria-label="Skip">
          <!-- Skip forward icon: triangle + vertical bar -->
          <svg width="46" height="46" viewBox="0 0 46 46" fill="none">
            <polygon points="3,5 30,23 3,41" fill="#c084fc"/>
            <rect x="33" y="5" width="7" height="36" rx="2" fill="#c084fc"/>
          </svg>
        </button>
      </div>

      <!-- Right spacer to balance layout -->
      <div class="right-spacer"></div>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { Track } from '@/types'
import ProgressBar from './ProgressBar.vue'

const props = defineProps<{
  track: Track | null
  isPlaying: boolean
  positionMs: number
}>()

const emit = defineEmits<{
  pause: []
  resume: []
  skip: []
}>()

function onPlayPause() {
  if (props.isPlaying) {
    emit('pause')
  } else {
    emit('resume')
  }
}

function formatTime(ms: number): string {
  const totalSeconds = Math.floor(ms / 1000)
  const minutes = Math.floor(totalSeconds / 60)
  const seconds = totalSeconds % 60
  return `${minutes}:${seconds.toString().padStart(2, '0')}`
}
</script>

<style scoped>
.now-playing-bar {
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  background-color: #060223;
  box-shadow: 0 -6px 4px rgba(0, 0, 0, 0.25);
  z-index: 100;
  display: flex;
  flex-direction: column;
}

.bar-body {
  height: 100px;
  display: flex;
  align-items: center;
  padding: 0 24px;
  gap: 16px;
}

/* ---- Compact info (left, ~506px) ---- */

.compact-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  width: 506px;
  flex-shrink: 0;
  overflow: hidden;
}

.compact-title {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 16px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.compact-sub {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 12px;
  color: #d0d0d0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.compact-time {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 12px;
  color: #d0d0d0;
}

/* ---- Controls (center, 146px wide = 68px play + gap + 46px skip) ---- */

.controls {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
}

.play-btn {
  width: 68px;
  height: 68px;
  border-radius: 50%;
  background-color: #c084fc;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 4px rgba(0, 0, 0, 0.25);
  transition: opacity 0.15s;
}

.play-btn:hover:not(:disabled) { opacity: 0.9; }
.play-btn:active:not(:disabled) { opacity: 0.75; }
.play-btn:disabled { opacity: 0.4; cursor: not-allowed; }

.skip-btn {
  background: none;
  border: none;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 0;
  transition: opacity 0.15s;
}

.skip-btn:hover:not(:disabled) { opacity: 0.8; }
.skip-btn:active:not(:disabled) { opacity: 0.6; }
.skip-btn:disabled { opacity: 0.3; cursor: not-allowed; }

.right-spacer {
  width: 506px;
  flex-shrink: 0;
}
</style>
