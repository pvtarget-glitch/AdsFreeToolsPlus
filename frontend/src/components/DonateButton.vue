<template>
  <aside class="support-tools" aria-label="Support AdsFreeToolsPlus">
    <a :href="repositoryUrl" target="_blank" rel="noopener noreferrer">Star AdsFreeToolsPlus on GitHub ↗</a>
    <router-link v-if="usdtAddress" to="/support">Support via USDT (TRC20)</router-link>
  </aside>
</template>

<script setup>
import { repositoryUrl, usdtAddress } from '@/config/project.js'
</script>

<style scoped>
.support-tools { display: flex; flex-wrap: wrap; gap: 1rem; margin-block: 2rem; }
.support-tools a { color: var(--accent); text-decoration: underline; }
</style>
