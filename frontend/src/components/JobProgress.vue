<template>
  <section v-if="job" class="server-panel" aria-live="polite">
    <h2>
      <span v-if="waiting" class="job-spinner" aria-hidden="true"></span>
      <span :class="{ 'job-neutral': job.status === 'cancelled' }">{{ title }}</span>
    </h2>
    <div v-if="indeterminate" class="job-indeterminate" role="progressbar" :aria-label="title"></div>
    <progress v-else-if="job.percent != null" :value="job.percent" max="100">{{ job.percent }}%</progress>
    <p v-if="job.percent != null">{{ job.percent }}%</p>
    <p v-if="job.status === 'downloading' && (job.speed || job.eta != null)" class="server-muted">
      {{ job.speed ? bytes(job.speed) + '/s' : '—' }} · {{ job.eta != null ? remaining(job.eta) + ' remaining' : 'ETA pending' }}
    </p>
    <p v-if="job.error && job.status !== 'cancelled'" class="server-error" role="alert">{{ job.error }}</p>
    <ul v-if="job.files?.length" class="server-list">
      <li v-for="file in job.files" :key="file.filename">
        <div><strong>{{ file.download_name || file.title }}</strong><br />
          <span class="server-muted">{{ file.before_bytes != null ? bytes(file.before_bytes) + ' → ' : '' }}{{ bytes(file.bytes) }}</span>
        </div>
        <a class="btn btn-outline" :href="fileUrl(file)" :download="file.download_name || ''">Download file</a>
      </li>
    </ul>
  </section>
</template>

<script setup>
import { computed } from 'vue'
import { bytes, fileUrl } from '@/composables/useServer'
const props = defineProps({ job: Object })
const labels = {
  queued: 'Queued', starting: 'Preparing', downloading: 'Downloading',
  processing: 'Finishing', converting: 'Converting', complete: 'Complete',
  failed: 'Job failed', pausing: 'Pausing…', paused: 'Paused',
  cancelling: 'Cancelling…', cancelled: 'Cancelled',
}
const downloadLabels = {
  starting: 'Preparing / Fetching stream info…',
  downloading: 'Downloading video / audio…',
  processing: 'Merging & post-processing (FFmpeg)…',
}
const title = computed(() => (props.job.kind === 'download' ? downloadLabels[props.job.status] : null)
  || labels[props.job.status] || props.job.status)
const indeterminate = computed(() => props.job.kind === 'download'
  && ['queued', 'starting', 'processing'].includes(props.job.status))
const waiting = computed(() => props.job.kind === 'download'
  && ['queued', 'starting', 'downloading', 'processing', 'pausing', 'cancelling'].includes(props.job.status))
function remaining(eta) {
  const total = Math.max(0, Math.round(eta))
  if (total < 60) return total + ' s'
  return Math.floor(total / 60) + ':' + String(total % 60).padStart(2, '0')
}
</script>

<style scoped>
.job-spinner {
  display: inline-block;
  vertical-align: middle;
  width: 1em;
  height: 1em;
  margin-inline-end: .45em;
  border: 2px solid currentColor;
  border-inline-end-color: transparent;
  border-radius: 50%;
  animation: job-spin .8s linear infinite;
}
.job-indeterminate {
  height: .6rem;
  border-radius: 1rem;
  background: repeating-linear-gradient(135deg, currentColor 0 7px, transparent 7px 14px);
  background-size: 40px 100%;
  animation: job-slide .9s linear infinite;
}
.job-neutral {
  border: 1px solid currentColor;
  border-radius: .4rem;
  padding: .12em .4em;
}
@keyframes job-spin { to { transform: rotate(360deg); } }
@keyframes job-slide { to { background-position: 40px 0; } }
@media (prefers-reduced-motion: reduce) {
  .job-spinner, .job-indeterminate { animation: none; }
}
</style>
