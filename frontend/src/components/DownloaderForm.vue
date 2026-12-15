<template>
  <form class="server-panel" @submit.prevent="inspect">
    <label for="media-url">Video or playlist URL</label>
    <input id="media-url" v-model.trim="url" type="url" required placeholder="https://…" maxlength="8192" />
    <label v-if="settings.proxy_options?.length" for="media-proxy">Network route
      <select id="media-proxy" v-model="proxy">
        <option value="">Direct</option>
        <option v-for="name in settings.proxy_options" :key="name" :value="name">{{ name }}</option>
      </select>
    </label>
    <p class="server-muted">Playlist jobs are limited to {{ settings.playlist_limit || 20 }} entries. Use only material you are allowed to download.</p>
    <div class="server-actions"><button class="btn" :disabled="locked">Fetch Info</button></div>
  </form>
  <section v-if="info" class="server-panel">
    <h2>{{ info.title }}</h2>
    <p v-if="info.playlist">{{ info.entries }} playlist items in scope</p>
    <p v-else-if="info.duration != null">Duration: {{ Math.round(info.duration) }} s</p>
    <button v-if="info.thumbnail && !image" type="button" class="btn btn-outline" @click="image = '/api/media/thumbnail/' + metadataJob">Load thumbnail</button>
    <img v-if="image" class="server-thumb" :src="image" alt="Video thumbnail" @error="image = ''; error = 'Thumbnail is unavailable'" />
  </section>
  <form class="server-panel" @submit.prevent="download">
    <label for="media-preset">Download format</label>
    <select id="media-preset" v-model="preset">
      <option value="video">Best Video (MP4)</option>
      <option value="mp3">Audio Only (MP3 320 kbps)</option>
      <option value="flac">Audio Only (FLAC)</option>
      <option value="m4a">Audio Only (M4A)</option>
      <option v-if="info?.formats.length" value="format">Specific source format</option>
    </select>
    <label v-if="preset === 'format'" for="media-format">Available formats</label>
    <select v-if="preset === 'format'" id="media-format" v-model="format">
      <option value="">Select a format</option>
      <option v-for="f in info.formats" :key="f.id" :value="f.id">
        {{ f.ext }} · {{ f.height ? f.height + 'p' : (f.label || f.id) }} · {{ f.video ? 'video' : '' }}{{ f.audio ? ' audio' : '' }}
      </option>
    </select>
    <button class="btn" :disabled="locked || !url || (preset === 'format' && !format)">Start download</button>
    <small v-if="active && !connected" class="server-muted">Updating job status with HTTP polling.</small>
    <small v-else-if="connected" class="server-muted">Live progress connected.</small>
  </form>
  <p v-if="error" class="server-error" role="alert">{{ error }}</p>
  <p v-if="notice" role="status">{{ notice }}</p>
  <JobProgress :job="active" />
  <div v-if="active?.kind === 'download' && !terminal.includes(active.status)" class="server-actions download-controls">
    <button v-if="active.status === 'paused'" type="button" class="btn"
      :disabled="busy" @click="control('resume')">Resume</button>
    <button v-else-if="['queued', 'starting', 'downloading', 'processing'].includes(active.status)"
      type="button" class="btn btn-outline" :disabled="busy" @click="control('pause')">Pause</button>
    <button v-if="active.status !== 'cancelling'" type="button" class="btn btn-outline"
      :disabled="busy" @click="control('cancel')">Cancel</button>
  </div>
  <section class="server-panel">
    <h2>Download history</h2>
    <p v-if="!history.length" class="server-muted">No files saved yet.</p>
    <ul class="server-list">
      <li v-for="file in history" :key="file.filename">
        <div><strong>{{ file.download_name || file.title }}</strong><br /><span class="server-muted">{{ bytes(file.bytes) }}</span></div>
        <div class="server-actions">
          <a class="btn btn-outline" :href="fileUrl(file)" :download="file.download_name || ''">Download</a>
          <button type="button" class="btn btn-outline" @click="remove(file)">Delete</button>
        </div>
      </li>
    </ul>
  </section>
  <details class="server-panel">
    <summary>Operator options</summary>
    <p class="server-muted">yt-dlp {{ settings.version || '—' }}. Credentials stay on this server and are never returned to the browser.</p>
    <template v-if="settings.protected">
      <label for="media-cookies">Netscape cookies.txt</label>
      <input id="media-cookies" type="file" accept=".txt,text/plain" @change="cookieFile = $event.target.files?.[0]" />
      <div class="server-actions">
        <button type="button" class="btn btn-outline" :disabled="!cookieFile || busy" @click="saveCookies">Save cookies</button>
        <button v-if="settings.cookies_configured" type="button" class="btn btn-outline" @click="clearCookies">Remove cookies</button>
        <span>{{ settings.cookies_configured ? 'Cookies configured' : 'No cookies configured' }}</span>
      </div>
    </template>
    <p v-else class="server-muted">Set APP_PASSWORD before uploading cookies or choosing an approved proxy.</p>
    <button type="button" class="btn btn-outline" @click="updateEngine">Update yt-dlp</button>
    <pre v-if="updateGuide" class="server-result">{{ updateGuide }}</pre>
  </details>
</template>

<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import JobProgress from '@/components/JobProgress.vue'
import { serverApi, useJob, bytes, fileUrl } from '@/composables/useServer'
const settings = ref({}), history = ref([]), info = ref(null), image = ref(''), metadataJob = ref('')
const url = ref(''), proxy = ref(''), preset = ref('video'), format = ref(''), cookieFile = ref(null)
const busy = ref(false), error = ref(''), notice = ref(''), updateGuide = ref('')
const { active, connected, follow, accept } = useJob(job => {
  if (job.kind === 'info') {
    info.value = job.info
    metadataJob.value = job.id
  } else refresh()
})
const terminal = ['complete', 'failed', 'cancelled']
const locked = computed(() => busy.value || (active.value && !terminal.includes(active.value.status)))
watch([url, proxy], () => { info.value = null; image.value = ''; format.value = ''; if (preset.value === 'format') preset.value = 'video' })
async function run(fn) {
  busy.value = true
  error.value = ''
  notice.value = ''
  try { await fn() } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function refresh() {
  try { [settings.value, history.value] = await Promise.all([serverApi('/media/settings'), serverApi('/media/history')]) }
  catch (e) { error.value = e.message }
}
const inspect = () => run(async () => {
  info.value = null; image.value = ''; format.value = ''
  if (preset.value === 'format') preset.value = 'video'
  follow(await serverApi('/media/info', { method: 'POST', json: { url: url.value, proxy: proxy.value || null } }))
})
const download = () => run(async () => {
  follow(await serverApi('/media/download', { method: 'POST', json: { url: url.value, proxy: proxy.value || null,
    preset: preset.value, format_id: preset.value === 'format' ? format.value : null } }))
})
const control = action => run(async () => {
  accept(await serverApi('/jobs/' + encodeURIComponent(active.value.id) + '/' + action, { method: 'POST' }))
})
const remove = file => { if (window.confirm('Delete this file from the server?')) run(async () => {
  await serverApi('/media/file/' + encodeURIComponent(file.filename), { method: 'DELETE' })
  await refresh()
}) }
const saveCookies = () => run(async () => {
  await serverApi('/media/cookies', { method: 'POST', upload: cookieFile.value })
  cookieFile.value = null
  await refresh()
  notice.value = 'Cookies saved.'
})
const clearCookies = () => run(async () => {
  await serverApi('/media/cookies', { method: 'DELETE' })
  await refresh()
  notice.value = 'Cookies removed.'
})
const updateEngine = () => run(async () => {
  const info = await serverApi('/media/update-engine', { method: 'POST' })
  updateGuide.value = info.message + '\n' + info.command
})
onMounted(refresh)
</script>
