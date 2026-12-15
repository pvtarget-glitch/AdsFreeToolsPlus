<template>
  <section class="support">
    <h1>Support AdsFreeTools</h1>
    <p>If this toolkit saves you time, a GitHub star helps others find it.</p>
    <p><a :href="repositoryUrl" target="_blank" rel="noopener noreferrer">Star the repository ↗</a></p>
    <section v-if="usdtAddress">
      <h2>USDT (TRC20)</h2>
      <p>Use only the TRON (TRC20) network. Verify the destination before sending.</p>
      <code>{{ usdtAddress }}</code>
      <button class="btn" type="button" @click="copyAddress">Copy address</button>
      <p role="status">{{ status }}</p>
    </section>
  </section>
</template>

<script setup>
import { ref } from 'vue'
import { repositoryUrl, usdtAddress } from '@/config/project.js'

const status = ref('')
async function copyAddress() {
  if (!usdtAddress) return
  try {
    await navigator.clipboard.writeText(usdtAddress)
    status.value = 'Address copied.'
  } catch {
    status.value = 'Clipboard unavailable. Select and copy the address manually.'
  }
}
</script>

<style scoped>
.support { display: grid; gap: 1rem; }
.support a { color: var(--accent); text-decoration: underline; }
.support code { overflow-wrap: anywhere; }
.support button { margin: 0.5rem; }
</style>
