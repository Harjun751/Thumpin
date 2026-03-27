import { ref } from 'vue'
import type { Track } from '@/types'

const RECONNECT_DELAYS_MS = [1000, 2000, 4000, 8000, 16000, 30000]
const MAX_RECONNECT_ATTEMPTS = 20
const RECONNECT_JITTER_MS = 1000

export function useWebSocket(roomId: string) {
  const connected = ref(false)
  const reconnecting = ref(false)
  const currentTrack = ref<Track | null>(null)
  const queue = ref<Track[]>([])
  const isPlaying = ref(false)
  const positionMs = ref(0)
  const lastSyncAt = ref(Date.now())
  const error = ref<string | null>(null)

  // Callback fired when the server sends a prefetch message
  let onPrefetch: ((trackId: string, streamUrl: string) => void) | null = null

  let ws: WebSocket | null = null
  let reconnectAttempts = 0
  let reconnectTimer: ReturnType<typeof setTimeout> | null = null
  let intentionalClose = false
  let roomNotFound = false

  // Callback for 4004 room-not-found close
  let onRoomNotFound: (() => void) | null = null

  function _clearReconnectTimer() {
    if (reconnectTimer !== null) {
      clearTimeout(reconnectTimer)
      reconnectTimer = null
    }
  }

  function _scheduleReconnect() {
    if (intentionalClose || roomNotFound) return
    if (reconnectAttempts >= MAX_RECONNECT_ATTEMPTS) {
      error.value = 'Unable to reconnect. Please refresh the page.'
      reconnecting.value = false
      console.error('[WS] Max reconnection attempts reached')
      return
    }

    const baseDelay = RECONNECT_DELAYS_MS[Math.min(reconnectAttempts, RECONNECT_DELAYS_MS.length - 1)]
    const jitter = Math.random() * RECONNECT_JITTER_MS
    const delay = baseDelay + jitter

    reconnecting.value = true
    console.log(`[WS] Reconnecting in ${Math.round(delay)}ms (attempt ${reconnectAttempts + 1}/${MAX_RECONNECT_ATTEMPTS})`)

    reconnectTimer = setTimeout(() => {
      reconnectAttempts++
      _openConnection()
    }, delay)
  }

  function _openConnection() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    ws = new WebSocket(`${protocol}//${location.host}/ws/${roomId}`)

    ws.onopen = () => {
      connected.value = true
      reconnecting.value = false
      reconnectAttempts = 0
      if (reconnectAttempts > 0) {
        // Let MusicRoom know we reconnected so it can show a notification
        error.value = '__reconnected__'
      }
      console.log(`[WS] Connected to room ${roomId}`)
    }

    ws.onclose = (event) => {
      connected.value = false
      ws = null
      console.log(`[WS] Disconnected from room ${roomId} (code=${event.code})`)

      if (event.code === 4004) {
        roomNotFound = true
        onRoomNotFound?.()
        return
      }

      if (!intentionalClose) {
        error.value = 'Connection lost. Reconnecting...'
        _scheduleReconnect()
      }
    }

    ws.onerror = (event) => {
      console.error('[WS] Error', event)
    }

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data)
        handleMessage(data)
      } catch (err) {
        console.error('[WS] Failed to parse message', err)
      }
    }
  }

  function connect() {
    intentionalClose = false
    roomNotFound = false
    reconnectAttempts = 0
    _openConnection()
  }

  function handleMessage(data: Record<string, unknown>) {
    const type = data.type as string
    console.log(`[WS] Message: ${type}`, data)

    switch (type) {
      case 'room_state': {
        const playback = data.playback as { is_playing: boolean; position_ms: number }
        currentTrack.value = (data.current_track as Track | null) ?? null
        queue.value = (data.queue as Track[]) ?? []
        isPlaying.value = playback.is_playing
        positionMs.value = playback.position_ms
        lastSyncAt.value = Date.now()
        break
      }
      case 'playback_command': {
        isPlaying.value = (data.action as string) === 'resume'
        positionMs.value = data.position_ms as number
        lastSyncAt.value = Date.now()
        break
      }
      case 'track_changed': {
        currentTrack.value = (data.track as Track | null) ?? null
        positionMs.value = (data.position_ms as number) ?? 0
        lastSyncAt.value = Date.now()
        isPlaying.value = data.track !== null
        break
      }
      case 'queue_updated': {
        queue.value = (data.queue as Track[]) ?? []
        break
      }
      case 'prefetch': {
        const track = data.track as { id: string; stream_url: string }
        onPrefetch?.(track.id, track.stream_url)
        break
      }
      case 'error': {
        error.value = data.message as string
        console.error('[WS] Server error:', data.message)
        break
      }
      default:
        console.warn('[WS] Unknown message type:', type)
    }
  }

  function send(message: object) {
    if (ws && ws.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify(message))
    } else {
      console.warn('[WS] Cannot send — not connected')
    }
  }

  function disconnect() {
    intentionalClose = true
    _clearReconnectTimer()
    ws?.close()
    ws = null
    reconnecting.value = false
  }

  function setPrefetchCallback(cb: (trackId: string, streamUrl: string) => void) {
    onPrefetch = cb
  }

  function setRoomNotFoundCallback(cb: () => void) {
    onRoomNotFound = cb
  }

  // Typed send helpers
  const sendPause = () => send({ type: 'pause' })
  const sendResume = () => send({ type: 'resume' })
  const sendSkip = () => send({ type: 'skip' })
  const sendTrackEnded = () => send({ type: 'track_ended' })

  function sendQueueAdd(track: Track) {
    send({
      type: 'queue_add',
      source: track.source,
      source_id: track.source_id,
      title: track.title,
      artist: track.artist,
      album: track.album,
      duration_ms: track.duration_ms,
      thumbnail_url: track.thumbnail_url,
    })
  }

  function sendQueueRemove(trackId: string) {
    send({ type: 'queue_remove', track_id: trackId })
  }

  function sendQueueReorder(trackId: string, newIndex: number) {
    send({ type: 'queue_reorder', track_id: trackId, new_index: newIndex })
  }

  return {
    connected,
    reconnecting,
    currentTrack,
    queue,
    isPlaying,
    positionMs,
    lastSyncAt,
    error,
    connect,
    disconnect,
    send,
    setPrefetchCallback,
    setRoomNotFoundCallback,
    sendPause,
    sendResume,
    sendSkip,
    sendTrackEnded,
    sendQueueAdd,
    sendQueueRemove,
    sendQueueReorder,
  }
}
