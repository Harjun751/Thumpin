export interface Track {
  id: string
  source: 'youtube' | 'soundcloud'
  source_id: string
  title: string
  artist: string
  album: string
  duration_ms: number
  thumbnail_url: string
  stream_url: string | null
  source_name?: string
  source_logo_url?: string
}

export interface PlaybackState {
  is_playing: boolean
  position_ms: number
}

export interface SearchResult {
  source: 'youtube' | 'soundcloud'
  source_id: string
  title: string
  artist: string
  album: string
  duration_ms: number
  thumbnail_url: string
  source_name: string
  source_logo_url: string
}
