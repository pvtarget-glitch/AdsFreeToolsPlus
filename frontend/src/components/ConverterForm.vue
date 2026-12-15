<template>
  <form class="server-panel" @submit.prevent="submit">
    <label for="convert-input">Local video or audio</label>
    <input id="convert-input" type="file" accept="video/*,audio/*" required @change="file = $event.target.files?.[0]" />
    <div class="server-grid">
      <div>
        <label for="convert-format">Output format</label>
        <select id="convert-format" v-model="format">
          <option v-for="item in formats" :key="item" :value="item">{{ item.toUpperCase() }}</option>
        </select>
      </div>
      <div>
        <label for="convert-quality">Quality</label>
        <select id="convert-quality" v-model="quality"><option value="high">High</option><option value="medium">Medium</option><option value="web">Web optimized</option></select>
      </div>
      <div v-if="!audioOnly && !audioFormats.includes(format)">
        <label for="convert-height">Max resolution</label>
        <select id="convert-height" v-model="height"><option value="">Keep original</option><option value="1080">1080p</option><option value="720">720p</option><option value="480">480p</option></select>
      </div>
    </div>
    <label class="server-choice">
      <input v-model="audioOnly" type="checkbox" />
      <span>Extract audio only</span>
    </label>
    <p class="server-muted">The file is uploaded to your server, not converted in the browser. Output expires according to the server's cleanup settings.</p>
    <button class="btn" :disabled="!file || busy || (active && !['complete','failed'].includes(active.status))">{{ busy ? 'Uploading…' : 'Convert on server' }}</button>
    <p v-if="error" class="server-error" role="alert">{{ error }}</p>
  </form>
  <JobProgress :job="active" />
</template>
<script setup>
import { computed, ref, watch } from 'vue'
import JobProgress from '@/components/JobProgress.vue'
import { serverApi, useJob } from '@/composables/useServer'
const file = ref(null), format = ref('mp4'), quality = ref('medium'), height = ref('')
const audioOnly = ref(false), busy = ref(false), error = ref('')
const audioFormats = ['mp3', 'wav', 'ogg']
const formats = computed(() => audioOnly.value ? audioFormats : ['mp4', 'webm', 'mkv', ...audioFormats])
watch(audioOnly, yes => { if (yes && !audioFormats.includes(format.value)) format.value = 'mp3' })
const { active, follow } = useJob()
async function submit() {
  busy.value = true; error.value = ''
  try {
    const query = new URLSearchParams({ format: format.value, quality: quality.value, audio_only: String(audioOnly.value) })
    if (height.value && !audioOnly.value) query.set('height', height.value)
    follow(await serverApi('/convert?' + query, { method: 'POST', upload: file.value }))
  } catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>
