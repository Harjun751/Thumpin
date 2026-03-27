import { ref } from 'vue'

export function useAudio(onEnded: () => void) {
  const currentPositionMs = ref(0)
  const isAutoplayBlocked = ref(false)

  let audioEl: HTMLAudioElement | null = null
  let prefetchEl: HTMLAudioElement | null = null
  let rafId: number | null = null
  let playingStreamUrl: string | null = null

  function _createAudio(): HTMLAudioElement {
    const el = new Audio()
    el.preload = 'auto'
    el.addEventListener('ended', () => {
      console.log('[Audio] Track ended')
      _stopTracking()
      onEnded()
    })
    return el
  }

  function _startTracking() {
    _stopTracking()
    const tick = () => {
      if (audioEl && !audioEl.paused) {
        currentPositionMs.value = Math.floor(audioEl.currentTime * 1000)
      }
      rafId = requestAnimationFrame(tick)
    }
    rafId = requestAnimationFrame(tick)
  }

  function _stopTracking() {
    if (rafId !== null) {
      cancelAnimationFrame(rafId)
      rafId = null
    }
  }

  function loadTrack(streamUrl: string, startPositionMs: number = 0) {
    console.log('[Audio] Loading track', { streamUrl: streamUrl.slice(0, 60), startPositionMs })
    isAutoplayBlocked.value = false

    if (!audioEl) {
      audioEl = _createAudio()
    }

    // If we have a prefetched element for this URL, swap it in
    if (prefetchEl && prefetchEl.src === streamUrl) {
      console.log('[Audio] Swapping to prefetched element')
      audioEl.pause()
      audioEl = prefetchEl
      prefetchEl = null
    } else {
      audioEl.src = streamUrl
    }

    audioEl.currentTime = startPositionMs / 1000
    playingStreamUrl = streamUrl

    audioEl.play().then(() => {
      _startTracking()
    }).catch((err) => {
      console.warn('[Audio] Autoplay blocked:', err)
      isAutoplayBlocked.value = true
    })
  }

  function pause() {
    audioEl?.pause()
    _stopTracking()
    if (audioEl) {
      currentPositionMs.value = Math.floor(audioEl.currentTime * 1000)
    }
    console.log('[Audio] Paused at', currentPositionMs.value)
  }

  function resume(positionMs: number) {
    if (!audioEl) return
    audioEl.currentTime = positionMs / 1000
    audioEl.play().then(() => {
      _startTracking()
    }).catch(console.error)
    console.log('[Audio] Resumed at', positionMs)
  }

  function seekTo(positionMs: number) {
    if (!audioEl) return
    audioEl.currentTime = positionMs / 1000
    currentPositionMs.value = positionMs
  }

  function prefetch(streamUrl: string) {
    if (prefetchEl) {
      prefetchEl.src = ''
    }
    // Use _createAudio() so the ended listener is attached — if this element
    // is later swapped in as audioEl, onEnded() will still fire correctly.
    prefetchEl = _createAudio()
    prefetchEl.preload = 'auto'
    prefetchEl.src = streamUrl
    console.log('[Audio] Pre-fetching next track')
  }

  function unblock() {
    // Called when user clicks to unblock autoplay
    if (!audioEl) return
    audioEl.play().then(() => {
      isAutoplayBlocked.value = false
      _startTracking()
    }).catch(console.error)
  }

  function cleanup() {
    _stopTracking()
    audioEl?.pause()
    audioEl = null
    if (prefetchEl) {
      prefetchEl.src = ''
      prefetchEl = null
    }
    playingStreamUrl = null
    console.log('[Audio] Cleaned up')
  }

  return {
    currentPositionMs,
    isAutoplayBlocked,
    loadTrack,
    pause,
    resume,
    seekTo,
    prefetch,
    unblock,
    cleanup,
  }
}
