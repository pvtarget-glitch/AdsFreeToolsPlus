<template>
	<div class="app-shell" :class="{ 'dark-mode': isDark }">
		<Header />

		<GlobalSearch />

		<main class="main-content">
			<router-view />
		</main>

		<Footer />
	</div>
</template>

<script setup>
import { provide } from 'vue'
import Footer from './components/Footer.vue'
import GlobalSearch from './components/GlobalSearch.vue'
import Header from './components/Header.vue'
import { useDarkMode } from './composables/useDarkMode'

const { isDark, toggleDark } = useDarkMode()

provide('darkMode', { isDark, toggleDark })
</script>

<style lang="scss">
.app-shell {
	min-height: 100vh;
	display: flex;
	flex-direction: column;
	background: var(--bg-primary);
	color: var(--text-primary);
	transition:
		background 0.3s ease,
		color 0.3s ease;
}

.main-content {
	flex: 1;
	width: 100%;
	max-width: 1200px;
	margin: 0 auto;
	padding: 2rem 1.5rem;

	@media (max-width: 640px) {
		padding: 1.25rem 1rem;
	}
}
</style>
