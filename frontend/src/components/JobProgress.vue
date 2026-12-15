<template>
  <section v-if="job" class="server-panel" aria-live="polite">
    <h2>{{ labels[job.status] || job.status }}</h2>
    <progress v-if="job.percent != null" :value="job.percent" max="100">{{ job.percent }}%</progress>
    <p v-if="job.percent != null">{{ job.percent }}%</p>
    <p v-if="job.speed || job.eta != null" class="server-muted">
      {{ job.speed ? bytes(job.speed) + '/s' : '—' }} · {{ job.eta != null ? job.eta + ' s remaining' : 'ETA pending' }}
    </p>
    <p v-if="job.error" class="server-error" role="alert">{{ job.error }}</p>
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
import { bytes, fileUrl } from '@/composables/useServer'
defineProps({ job: Object })
const labels = { queued: 'Queued', starting: 'Preparing', downloading: 'Downloading', processing: 'Finishing', converting: 'Converting', complete: 'Complete', failed: 'Job failed' }
</script>
