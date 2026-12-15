<template>
  <form class="server-panel" @submit.prevent="submit">
    <label for="network-target">Hostname, public IP, or HTTP(S) URL</label>
    <input id="network-target" v-model.trim="target" placeholder="example.org" required maxlength="8192" />
    <label for="network-ports">Optional TCP ports (up to 4, comma-separated)</label>
    <input id="network-ports" v-model.trim="ports" placeholder="80, 443" maxlength="28" />
    <small class="server-muted">Leave blank to skip TCP checks. Ports 80 and 443 are available on a single public host. Other ports require an exact host entry in TCP_PROBE_HOSTS.</small>
    <button class="btn" :disabled="busy">{{ busy ? 'Checking…' : 'Inspect host' }}</button>
    <p v-if="error" class="server-error" role="alert">{{ error }}</p>
  </form>
  <section v-if="result" class="server-panel">
    <h2>{{ result.host }}</h2>
    <p>{{ result.addresses.join(', ') }}</p>
    <h3>HTTP & TLS</h3>
    <template v-for="entry in result.http" :key="entry.url">
      <div v-if="entry.error">
        <code>{{ entry.url }}</code><p>{{ entry.error }}</p>
      </div>
      <details v-for="hop in entry.chain || []" :key="hop.url">
        <summary>{{ hop.status }} · {{ hop.elapsed_ms }} ms · {{ hop.url }}</summary>
        <p v-if="hop.tls">TLS valid · expires {{ hop.tls.expires }} ({{ hop.tls.days_remaining }} days) · {{ hop.tls.issuer }}</p>
        <pre class="server-result" tabindex="0">{{ printHeaders(hop.headers) }}</pre>
      </details>
    </template>
    <h3>DNS</h3>
    <pre class="server-result" tabindex="0">{{ printHeaders(result.dns) || 'No DNS records for a literal IP.' }}</pre>
    <template v-if="result.tcp.length"><h3>Approved TCP checks</h3>
      <ul class="server-list"><li v-for="p in result.tcp" :key="p.port">{{ p.port }} · {{ p.status }} · {{ p.elapsed_ms }} ms</li></ul>
    </template>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { serverApi } from '@/composables/useServer'
const target = ref(''), ports = ref(''), result = ref(null), error = ref(''), busy = ref(false)
const printHeaders = value => Object.entries(value || {}).map(([k, v]) => k + ': ' + (Array.isArray(v) ? v.join(' · ') || '—' : v)).join('\n')
async function submit() {
  error.value = ''; result.value = null
  const p = ports.value ? ports.value.split(',').map(p => p.trim()) : []
  if (p.length > 4 || p.some(x => !/^\d{1,5}$/.test(x) || Number(x) < 1 || Number(x) > 65535)) {
    error.value = 'Enter up to four ports from 1 to 65535.'
    return
  }
  busy.value = true
  try { result.value = await serverApi('/network/inspect', { method: 'POST', json: { target: target.value, ports: p.map(Number) } }) }
  catch (e) { error.value = e.message }
  finally { busy.value = false }
}
</script>
