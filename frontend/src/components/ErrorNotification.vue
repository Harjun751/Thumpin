<template>
  <div class="notifications-container">
    <TransitionGroup name="notif">
      <div
        v-for="notif in visible"
        :key="notif.id"
        class="notification"
        :class="notif.type"
      >
        <span class="notif-message">{{ notif.message }}</span>
        <button class="notif-close" @click="dismiss(notif.id)" aria-label="Dismiss">✕</button>
      </div>
    </TransitionGroup>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  message: string | null
}>()

const emit = defineEmits<{
  dismissed: []
}>()

interface Notif {
  id: number
  message: string
  type: 'error' | 'success' | 'info'
  timer: ReturnType<typeof setTimeout>
}

let nextId = 0
const visible = ref<Notif[]>([])
const MAX_VISIBLE = 3

watch(() => props.message, (msg) => {
  if (!msg) return

  // Special sentinel for reconnection success
  const isReconnected = msg === '__reconnected__'
  const displayMsg = isReconnected ? 'Reconnected!' : msg
  const type: Notif['type'] = isReconnected ? 'success' : 'error'

  // Cap at MAX_VISIBLE — drop oldest
  if (visible.value.length >= MAX_VISIBLE) {
    const oldest = visible.value[0]
    clearTimeout(oldest.timer)
    visible.value.splice(0, 1)
  }

  const id = nextId++
  const timer = setTimeout(() => dismiss(id), 5000)
  visible.value.push({ id, message: displayMsg, type, timer })
  emit('dismissed')
})

function dismiss(id: number) {
  const idx = visible.value.findIndex(n => n.id === id)
  if (idx >= 0) {
    clearTimeout(visible.value[idx].timer)
    visible.value.splice(idx, 1)
  }
}
</script>

<style scoped>
.notifications-container {
  position: fixed;
  top: 90px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 150;
  display: flex;
  flex-direction: column;
  gap: 8px;
  pointer-events: none;
}

.notification {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  border-radius: 6px;
  font-family: 'Inter', sans-serif;
  font-size: 14px;
  pointer-events: auto;
  min-width: 280px;
  max-width: 500px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.4);
}

.notification.error {
  background: #1a0a2a;
  color: #f87171;
  border: 1px solid #f87171;
}

.notification.success {
  background: #0a1a0f;
  color: #4ade80;
  border: 1px solid #4ade80;
}

.notification.info {
  background: #1a0a2a;
  color: #d0d0d0;
  border: 1px solid #c084fc;
}

.notif-message {
  flex: 1;
}

.notif-close {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 12px;
  color: inherit;
  opacity: 0.7;
  padding: 0;
  flex-shrink: 0;
  transition: opacity 0.1s;
}

.notif-close:hover { opacity: 1; }

/* Transition */
.notif-enter-active,
.notif-leave-active {
  transition: all 0.25s ease;
}

.notif-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.notif-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
