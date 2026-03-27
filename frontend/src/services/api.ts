const API_BASE = '/api'

export async function checkRoom(roomId: string): Promise<boolean> {
  const res = await fetch(`${API_BASE}/rooms/${encodeURIComponent(roomId)}`)
  return res.ok
}

export async function createRoom(): Promise<string> {
  const res = await fetch(`${API_BASE}/rooms`, { method: 'POST' })
  if (!res.ok) {
    throw new Error(`Failed to create room: ${res.status}`)
  }
  const data = await res.json()
  return data.room_id as string
}
