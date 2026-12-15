<template>
  <form class="server-panel" @submit.prevent="submit">
    <label for="reader-url">Public web page URL</label>
    <input id="reader-url" v-model.trim="url" type="url" maxlength="8192" required placeholder="https://example.org/article" />
    <p class="server-muted">JavaScript-only content, private addresses and oversized pages are not supported.</p>
    <button class="btn" :disabled="busy">{{ busy ? 'Extracting…' : 'Extract page' }}</button>
    <p v-if="error" class="server-error" role="alert">{{ error }}</p>
  </form>
  <section v-if="result" class="server-panel reader-output">
    <h2>{{ result.title || 'Extracted page' }}</h2>
    <p class="server-muted">{{ result.canonical || result.url }}</p>
    <div class="server-actions reader-tabs">
      <button type="button" :class="['btn', tab === 'markdown' ? '' : 'btn-outline']" @click="tab = 'markdown'">Markdown</button>
      <button type="button" :class="['btn', tab === 'text' ? '' : 'btn-outline']" @click="tab = 'text'">Plain text</button>
      <button type="button" class="btn btn-outline" @click="copy">Copy output</button>
    </div>
    <textarea readonly rows="14" :aria-label="tab === 'markdown' ? 'Markdown output' : 'Plain text output'" :value="result[tab]" />
    <p v-if="notice" role="status">{{ notice }}</p>
    <details>
      <summary>OpenGraph & SEO metadata ({{ result.metadata.length }})</summary>
      <pre class="server-result" tabindex="0">{{ result.metadata.map(t => t.name + ': ' + t.content).join('\n') }}</pre>
    </details>
    <details>
      <summary>Links ({{ result.links.length }})</summary>
      <ul class="server-list"><li v-for="link in result.links" :key="link.url"><a :href="link.url" target="_blank" rel="noopener noreferrer">{{ link.text || link.url }}</a></li></ul>
    </details>
  </section>
</template>
<script setup>
import { ref } from 'vue'
import { serverApi } from '@/composables/useServer'
const url = ref(''), result = ref(null), busy = ref(false), tab = ref('markdown'), error = ref(''), notice = ref('')
async function submit() {
  error.value = ''; notice.value = ''; busy.value = true; result.value = null
  try { result.value = await serverApi('/reader', { method: 'POST', json: { url: url.value } }) }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
async function copy() {
  try { await navigator.clipboard.writeText(result.value[tab]); notice.value = 'Copied.' }
  catch { notice.value = 'Clipboard unavailable. Select the text and copy it manually.' }
}
</script>

<style scoped>
.reader-output {
  grid-template-columns: minmax(0, 1fr);
  overflow-wrap: anywhere;
  word-break: break-word;
}
/* Keep text and background colors paired when changing tabs. */
.reader-tabs .btn {
  transition-property: transform, box-shadow;
}
.reader-output :is(details, ul, li, a, pre, code, textarea) {
  max-width: 100%;
  min-width: 0;
  overflow-wrap: anywhere;
  word-break: break-word;
}
.reader-output :is(pre, code, textarea) {
  white-space: pre-wrap;
}
</style>
