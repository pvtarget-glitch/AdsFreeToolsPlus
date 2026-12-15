import { onBeforeUnmount, onMounted, ref } from 'vue'

export async function serverApi(path, { method = 'GET', json, upload } = {}) {
  const options = { method, credentials: 'same-origin', headers: {} }
  if (upload) {
    options.headers['Content-Type'] = 'application/octet-stream'
    options.body = upload
  } else if (method !== 'GET') {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(json || {})
  }
  const response = await fetch('/api' + path, options)
  const data = await response.json().catch(() => null)
  if (!response.ok) throw new Error(typeof data?.detail === 'string' ? data.detail : 'Server unavailable')
  return data
}

export function useJob(onComplete = () => {}) {
  const active = ref(null)
  const connected = ref(false)
  let socket, reconnect, interval, live = false

  function accept(next) {
    if (!active.value || !next || next.id !== active.value.id) return
    if ((next.revision ?? 0) < (active.value.revision ?? 0)) return
    const elapsed = active.value.status !== 'complete' && next.status === 'complete'
    active.value = next
    if (elapsed) onComplete(next)
  }

  async function poll() {
    if (!active.value || ['complete', 'failed', 'cancelled'].includes(active.value.status)) return
    try { accept(await serverApi('/jobs/' + active.value.id)) } catch { /* Retry without discarding the active job. */ }
  }

  function connect() {
    if (!live || socket) return
    socket = new WebSocket((location.protocol === 'https:' ? 'wss:' : 'ws:') + '//' + location.host + '/ws/downloads')
    socket.onopen = () => { connected.value = true }
    socket.onmessage = event => {
      try { accept(JSON.parse(event.data).jobs?.find(job => job.id === active.value?.id)) } catch {}
    }
    socket.onclose = () => {
      socket = null
      connected.value = false
      if (live) reconnect = setTimeout(connect, 3500)
    }
  }

  onMounted(() => {
    live = true
    interval = setInterval(poll, 1700)
  })
  onBeforeUnmount(() => {
    live = false
    clearTimeout(reconnect)
    clearInterval(interval)
    socket?.close()
  })
  function follow(job) {
    active.value = job
    connect()
    poll()
  }
  return { active, connected, follow, accept }
}

export const fileUrl = file => '/api/media/file/' + encodeURIComponent(file.filename)

export function bytes(n) {
  if (n == null) return '—'
  if (n < 1024) return n + ' B'
  if (n < 1024 ** 2) return (n / 1024).toFixed(1) + ' KiB'
  return (n / (1024 ** 2)).toFixed(1) + ' MiB'
}
