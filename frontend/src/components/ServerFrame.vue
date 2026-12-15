<template>
  <div class="server-page">
    <router-link to="/" class="server-back">← All tools</router-link>
    <header class="server-heading">
      <span class="server-badge">Server</span>
      <h1>{{ title }}</h1>
      <p>{{ description }}</p>
    </header>
    <p v-if="loading" role="status">Connecting to the self-hosted server…</p>
    <p v-if="problem" class="server-error" role="alert">{{ problem }}</p>
    <form v-if="!loading && status.required && !status.authenticated" class="server-panel" @submit.prevent="login">
      <h2>Server sign-in</h2>
      <label for="server-password">Server password</label>
      <input id="server-password" v-model="password" type="password" autocomplete="current-password" required maxlength="1024" />
      <button class="btn" :disabled="busy">Sign in</button>
    </form>
    <template v-if="!loading && status.authenticated">
      <div v-if="status.required" class="server-session">
        <span>Signed in to this server</span>
        <button type="button" class="btn btn-outline" @click="logout">Sign out</button>
      </div>
      <slot />
    </template>
    <button v-if="!loading && !status.required && !status.authenticated" class="btn" @click="check">Try again</button>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { serverApi } from '@/composables/useServer'
defineProps({ title: String, description: String })
const status = ref({ authenticated: false, required: false })
const password = ref('')
const loading = ref(true), busy = ref(false), problem = ref('')
async function check() {
  loading.value = true
  problem.value = ''
  try { status.value = await serverApi('/auth/status') }
  catch { problem.value = 'The server tools need a running AdsFreeToolsPlus backend.' }
  finally { loading.value = false }
}
async function login() {
  problem.value = ''
  busy.value = true
  try {
    await serverApi('/auth/login', { method: 'POST', json: { password: password.value } })
    await check()
  } catch (e) { problem.value = e.message }
  finally { password.value = ''; busy.value = false }
}
async function logout() {
  try { await serverApi('/auth/logout', { method: 'POST' }); await check() }
  catch (e) { problem.value = e.message }
}
onMounted(check)
</script>

<style lang="scss">
.server-page { max-width: 860px; margin-inline: auto; display: grid; gap: 1.25rem; }
.server-back { color: var(--accent); }
.server-heading { display: grid; gap: .45rem; }
.server-heading h1 { margin: 0; font-size: clamp(1.7rem, 3.8vw, 2.4rem); }
.server-heading p, .server-muted { color: var(--text-secondary); }
.server-badge { width: fit-content; border: 1px solid var(--accent); color: var(--accent); font-size: .75rem; border-radius: 100px; padding: .18rem .55rem; font-weight: 700; }
.server-panel { display: grid; align-content: start; gap: .8rem; min-width: 0; padding: clamp(1rem, 3vw, 1.5rem); background: var(--bg-secondary); border: 1px solid var(--border); border-radius: var(--radius-lg); }
.server-panel h2 { margin: 0; }
.server-panel label { font-weight: 600; }
.server-panel input:not([type=checkbox]):not([type=radio]), .server-panel textarea, .server-panel select { width: 100%; }
.server-panel .server-choice {
  display: inline-flex;
  justify-self: start;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}
.server-panel input:is([type=checkbox], [type=radio]) {
  width: 18px;
  height: 18px;
  flex-shrink: 0;
  margin: 0;
  padding: 0;
  cursor: pointer;
  accent-color: var(--accent);
}
.server-panel input:is([type=checkbox], [type=radio]):focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}
.server-grid, .server-actions, .server-session { display: flex; flex-wrap: wrap; align-items: center; gap: .65rem; }
.server-grid > div { flex: 1 1 180px; display: grid; gap: .3rem; }
.server-actions { justify-content: flex-start; }
.server-session { justify-content: space-between; color: var(--text-secondary); }
.server-panel progress { width: 100%; accent-color: var(--accent); }
.server-error { padding: .65rem; border-left: 3px solid var(--error); color: var(--error); }
.server-result { margin: 0; padding: .85rem; background: var(--bg-tertiary); border-radius: 6px; white-space: pre-wrap; overflow-wrap: anywhere; max-height: 28rem; overflow: auto; }
.server-list { list-style: none; padding: 0; margin: 0; }
.server-list > li { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: .5rem; border-block-end: 1px solid var(--border); padding-block: .6rem; }
.server-list strong, .server-panel code { overflow-wrap: anywhere; }
.server-thumb { max-width: min(100%, 360px); max-height: 240px; border-radius: 8px; }
</style>
