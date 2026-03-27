<template>
  <div class="music-room">
    <AppHeader :room-id="id" />

    <main class="room-content">
      <!-- Left: album art + track info -->
      <div class="left-panel">
        <AlbumArtDisplay :thumbnail-url="currentTrack?.thumbnail_url ?? null" />
        <TrackInfo
          :title="currentTrack?.title ?? ''"
          :artist="currentTrack?.artist ?? ''"
          :album="currentTrack?.album ?? ''"
        />
      </div>

      <!-- Right: tab panel -->
      <div class="tab-panel">
        <div class="tab-header">
          <button
            class="tab-btn"
            :class="{ active: activeTab === 'queue' }"
            @click="activeTab = 'queue'"
          >QUEUE</button>
          <button
            class="tab-btn"
            :class="{ active: activeTab === 'search' }"
            @click="activeTab = 'search'"
          >SEARCH</button>
          <button
            class="tab-btn"
            :class="{ active: activeTab === 'users' }"
            @click="activeTab = 'users'"
          >USERS</button>
        </div>

        <div class="tab-content">
          <QueueTab
            v-if="activeTab === 'queue'"
            :queue="queue"
            @remove="handleQueueRemove"
            @reorder="handleQueueReorder"
          />
          <SearchTab
            v-else-if="activeTab === 'search'"
            @add="handleSearchAdd"
          />
          <UsersTab v-else />
        </div>
      </div>
    </main>

    <NowPlayingControls
      :track="currentTrack"
      :is-playing="isPlaying"
      :position-ms="displayPositionMs"
      @pause="handlePause"
      @resume="handleResume"
      @skip="handleSkip"
    />

    <!-- Autoplay unblock overlay -->
    <div v-if="isAutoplayBlocked" class="autoplay-overlay" @click="audio.unblock()">
      <div class="autoplay-prompt"><p>Click to start listening</p></div>
    </div>

    <!-- Error/status notifications -->
    <ErrorNotification :message="notificationMessage" @dismissed="notificationMessage = null" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import AlbumArtDisplay from '@/components/AlbumArtDisplay.vue'
import TrackInfo from '@/components/TrackInfo.vue'
import NowPlayingControls from '@/components/NowPlayingControls.vue'
import QueueTab from '@/components/QueueTab.vue'
import SearchTab from '@/components/SearchTab.vue'
import UsersTab from '@/components/UsersTab.vue'
import ErrorNotification from '@/components/ErrorNotification.vue'
import { useWebSocket } from '@/composables/useWebSocket'
import { useAudio } from '@/composables/useAudio'
import type { SearchResult } from '@/types'

const props = defineProps<{ id: string }>()
const router = useRouter()

const activeTab = ref<'queue' | 'search' | 'users'>('queue')
const notificationMessage = ref<string | null>(null)

// ---- WebSocket ----

const ws = useWebSocket(props.id)
const { currentTrack, queue, isPlaying, positionMs, error: wsError } = ws

ws.setRoomNotFoundCallback(() => {
  router.replace({ path: '/', query: { error: 'not_found' } })
})

// Forward WS errors and reconnect status to notification system
watch(wsError, (msg) => {
  if (msg) {
    notificationMessage.value = msg
  }
})

// ---- Audio ----

const audio = useAudio(() => {
  ws.sendTrackEnded()
})

const isAutoplayBlocked = computed(() => audio.isAutoplayBlocked.value)

// Use audio element's position for smooth display, fall back to server position
const displayPositionMs = computed(() => {
  if (audio.currentPositionMs.value > 0 && isPlaying.value) {
    return audio.currentPositionMs.value
  }
  return positionMs.value
})

// ---- Wire track changes to audio ----

watch(currentTrack, (track, prevTrack) => {
  if (!track) {
    audio.cleanup()
    return
  }
  if (track.stream_url && track.id !== prevTrack?.id) {
    audio.loadTrack(track.stream_url, 0)
  }
})

// On room_state (join), sync to current position
watch(positionMs, (ms) => {
  if (currentTrack.value?.stream_url && isPlaying.value && audio.currentPositionMs.value === 0) {
    // First sync — load at current position (mid-track join)
    audio.loadTrack(currentTrack.value.stream_url, ms)
  }
}, { once: true })

watch(isPlaying, (playing) => {
  if (!currentTrack.value?.stream_url) return
  if (playing) {
    audio.resume(positionMs.value)
  } else {
    audio.pause()
  }
})

ws.setPrefetchCallback((_trackId, streamUrl) => {
  audio.prefetch(streamUrl)
})

// ---- Controls ----

function handlePause() { ws.sendPause() }
function handleResume() { ws.sendResume() }
function handleSkip() { ws.sendSkip() }
function handleQueueRemove(trackId: string) { ws.sendQueueRemove(trackId) }
function handleQueueReorder(trackId: string, newIndex: number) { ws.sendQueueReorder(trackId, newIndex) }

function handleSearchAdd(result: SearchResult) {
  ws.sendQueueAdd({
    id: '',
    source: result.source,
    source_id: result.source_id,
    title: result.title,
    artist: result.artist,
    album: result.album,
    duration_ms: result.duration_ms,
    thumbnail_url: result.thumbnail_url,
    stream_url: null,
    source_name: result.source_name,
    source_logo_url: result.source_logo_url,
  })
}

// ---- Lifecycle ----

onMounted(() => ws.connect())
onUnmounted(() => {
  ws.disconnect()
  audio.cleanup()
})
</script>

<style scoped>
.music-room {
  min-height: 100vh;
  background-color: #060223;
  display: flex;
  flex-direction: column;
  position: relative;
}

.music-room::before {
  content: '';
  position: fixed;
  inset: 0;
  background-image: url('@/assets/images/background.png');
  background-repeat: repeat;
  background-size: auto;
  opacity: 0.2;
  pointer-events: none;
  z-index: 0;
}

.room-content {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  padding: 40px 85px 127px;
  gap: 60px;
  max-width: 1270px;
  width: 100%;
  margin: 0 auto;
}

/* ---- Left panel ---- */

.left-panel {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex-shrink: 0;
}

/* ---- Tab panel ---- */

.tab-panel {
  width: 550px;
  flex-shrink: 0;
  display: flex;
  flex-direction: column;
  min-height: 600px;
}

.tab-header {
  width: 550px;
  height: 50px;
  display: flex;
  background-color: #000000;
  border: 1px solid #c084fc;
  flex-shrink: 0;
}

.tab-btn {
  flex: 1;
  height: 100%;
  background: transparent;
  border: none;
  font-family: 'Inter', sans-serif;
  font-weight: 900;
  font-size: 20px;
  color: #d0d0d0;
  cursor: pointer;
  text-align: center;
  transition: background-color 0.1s;
}

.tab-btn.active {
  background-color: #c084fc;
  color: #000000;
}

.tab-btn:hover:not(.active) {
  background-color: rgba(192, 132, 252, 0.1);
}

.tab-content {
  flex: 1;
  overflow-y: auto;
}

.coming-soon {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 60px 0;
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 24px;
  color: #c084fc;
}

/* ---- Autoplay overlay ---- */

.autoplay-overlay {
  position: fixed;
  inset: 0;
  background: rgba(6, 2, 35, 0.85);
  z-index: 200;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
}

.autoplay-prompt {
  background: #c084fc;
  color: #000;
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 28px;
  padding: 32px 64px;
  border-radius: 8px;
}
</style>
