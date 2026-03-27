import { ref } from 'vue'
import type { Track } from '@/types'

export function useWebSocket(roomId: string) {
  const connected = ref(false)
  const currentTrack = ref<Track | null>(null)
  const queue = ref<Track[]>([])
  const isPlaying = ref(false)
  const positionMs = ref(0)
  const lastSyncAt = ref(Date.now())
  const error = ref<string | null>(null)

  // Callback fired when the server sends a prefetch message
  let onPrefetch: ((trackId: string, streamUrl: string) => void) | null = null

  let ws: WebSocket | null = null

  function connect() {
    const protocol = location.protocol === 'https:' ? 'wss:' : 'ws:'
    ws = new WebSocket(`${protocol}//${location.host}/ws/${roomId}`)

    ws.onopen = () => {
      connected.value = true
      console.log(`[WS] Connected to room ${roomId}`)
    }

    ws.onclose = () => {
      connected.value = false
      console.log(`[WS] Disconnected from room ${roomId}`)
    }

    ws.onerror = (event) => {
      console.error('[WS] Error', event)
      error.value = 'WebSocket connection error'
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
    ws?.close()
    ws = null
  }

  function setPrefetchCallback(cb: (trackId: string, streamUrl: string) => void) {
    onPrefetch = cb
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
    sendPause,
    sendResume,
    sendSkip,
    sendTrackEnded,
    sendQueueAdd,
    sendQueueRemove,
    sendQueueReorder,
  }
}
