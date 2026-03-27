<template>
  <div class="welcome-page">
    <AppHeader />

    <main class="content">

      <!-- Join A Room -->
      <section class="section join-section">
        <h1 class="section-heading">Join A Room</h1>
        <div class="input-wrapper">
          <input
            v-model="roomIdInput"
            class="room-input"
            type="text"
            placeholder="Room ID..."
            maxlength="8"
            @keydown.enter="handleJoin"
          />
        </div>
        <p v-if="joinError" class="error-message">{{ joinError }}</p>
      </section>

      <!-- Create A Room -->
      <section class="section create-section">
        <h2 class="section-heading">Create A Room</h2>
        <div class="buttons-row">
          <button
            class="room-btn"
            :disabled="creating"
            @click="handleCreate"
          >
            {{ creating ? '...' : 'Public' }}
          </button>
        </div>
        <p v-if="createError" class="error-message">{{ createError }}</p>
      </section>

      <!-- What is this? -->
      <section class="section explainer-section">
        <h2 class="explainer-heading">What is this?</h2>
        <p class="explainer-body">
          <span class="brand">Thumpin'</span> is an online media player that allows you to create a unified
          music queue that allows anyone to add to. Great for parties with no DJ,
          hanging out online, or just discovering music with strangers!
        </p>
        <p class="explainer-body">
          If this sounds good to you, what are you waiting for? Grab some friends
          and get <span class="brand shout">THUMPIN'!</span>
        </p>
      </section>

    </main>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import { checkRoom, createRoom } from '@/services/api'

const router = useRouter()
const route = useRoute()

const roomIdInput = ref('')
const joinError = ref('')
const createError = ref('')
const creating = ref(false)

onMounted(() => {
  if (route.query.error === 'not_found') {
    joinError.value = 'Room not found. Check the ID and try again.'
  }
})

async function handleJoin() {
  const id = roomIdInput.value.trim().toUpperCase()
  if (!id) {
    joinError.value = 'Please enter a Room ID.'
    return
  }
  joinError.value = ''

  try {
    const exists = await checkRoom(id)
    if (exists) {
      router.push({ name: 'room', params: { id } })
    } else {
      joinError.value = 'Room not found. Check the ID and try again.'
    }
  } catch {
    joinError.value = 'Could not connect to server. Please try again.'
  }
}

async function handleCreate() {
  creating.value = true
  createError.value = ''
  try {
    const roomId = await createRoom()
    router.push({ name: 'room', params: { id: roomId } })
  } catch {
    createError.value = 'Failed to create room. Please try again.'
    creating.value = false
  }
}
</script>

<style scoped>
.welcome-page {
  min-height: 100vh;
  background-color: #060223;
  background-image: url('@/assets/images/background.png');
  background-repeat: repeat;
  background-size: auto;
  /* 20% opacity texture overlay via pseudo-element isn't possible in scoped styles;
     achieved by mixing bg-color with 20%-opacity image via background-blend-mode */
  background-blend-mode: normal;
  display: flex;
  flex-direction: column;
}

/* Overlay the tiled texture at 20% opacity using a pseudo element on content */
.welcome-page::before {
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

.content {
  position: relative;
  z-index: 1;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 60px 85px 80px;
  gap: 0;
}

/* ---- Sections ---- */

.section {
  width: 100%;
  max-width: 1270px;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.join-section {
  margin-bottom: 56px;
}

.create-section {
  margin-bottom: 56px;
}

.explainer-section {
  align-items: flex-start;
}

/* ---- Headings ---- */

.section-heading {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 70px;
  color: #c084fc;
  line-height: 1.1;
  text-align: center;
  margin-bottom: 24px;
}

.explainer-heading {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 40px;
  color: #c084fc;
  line-height: 1.2;
  margin-bottom: 16px;
}

/* ---- Room ID input ---- */

.input-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.room-input {
  width: 332px;
  height: 60px;
  background-color: #474747;
  border: none;
  border-radius: 10px;
  color: #ffffff;
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 40px;
  padding: 0 16px;
  outline: none;
  caret-color: #c084fc;
}

.room-input::placeholder {
  color: #878787;
}

.room-input:focus {
  box-shadow: 0 0 0 2px #c084fc;
}

/* ---- Buttons ---- */

.buttons-row {
  display: flex;
  gap: 24px;
}

.room-btn {
  width: 234px;
  height: 104px;
  background-color: #c084fc;
  border: none;
  border-radius: 5px;
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  font-size: 40px;
  color: #000000;
  cursor: pointer;
  transition: opacity 0.15s;
}

.room-btn:hover:not(:disabled) {
  opacity: 0.9;
}

.room-btn:active:not(:disabled) {
  opacity: 0.75;
}

.room-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* ---- Error messages ---- */

.error-message {
  margin-top: 12px;
  font-family: 'Inter', sans-serif;
  font-size: 16px;
  color: #f87171;
  text-align: center;
}

/* ---- Explainer text ---- */

.explainer-body {
  font-family: 'Inter', sans-serif;
  font-weight: 400;
  font-size: 32px;
  color: #ffffff;
  line-height: 1.4;
  max-width: 1270px;
  margin-bottom: 24px;
}

.brand {
  font-family: 'Sarpanch', sans-serif;
  font-weight: 900;
  color: #c084fc;
}

.shout {
  font-size: 36px;
}
</style>
