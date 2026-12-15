<template>
	<header class="header">
		<div class="container">
			<nav class="nav">
				<router-link to="/" class="logo">
					<span class="logo-icon">🛡️</span>
					<span class="logo-text">AdsFreeToolsPlus</span>
				</router-link>

				<div class="search-trigger" @click="openSearch">
					<span class="icon">🔍</span>
					<span class="placeholder">Search tools...</span>
					<span class="shortcut">{{ isMac ? '⌘K' : 'Ctrl+K' }}</span>
				</div>

				<div class="nav-links">
					<router-link to="/about" class="nav-link hidden-mobile"
						>About</router-link
					>

					<button v-if="deferredPrompt" @click="installApp" class="btn-install">
						📲 Install App
					</button>

					<button
						@click="toggleDark"
						class="theme-toggle"
						:aria-label="
							isDark ? 'Switch to light mode' : 'Switch to dark mode'
						"
					>
						<span class="icon">{{ isDark ? '☀️' : '🌙' }}</span>
					</button>
				</div>
			</nav>
		</div>
	</header>
</template>

<script setup>
import { usePWA } from '@/composables/usePWA'
import { useSearch } from '@/composables/useSearch'
import { inject, onMounted, ref } from 'vue'

const { deferredPrompt, installApp } = usePWA()
const { isDark, toggleDark } = inject('darkMode')
const { openSearch } = useSearch()
const isMac = ref(false)

onMounted(() => {
	isMac.value = navigator.platform.toUpperCase().indexOf('MAC') >= 0
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.header {
	position: sticky;
	top: 0;
	z-index: 100;
	background: var(--bg-secondary);
	border-bottom: 1px solid var(--border);
	backdrop-filter: blur(12px);
}

.nav {
	display: flex;
	justify-content: space-between;
	align-items: center;
	height: 64px;
	gap: 1rem;
	padding: 0 1rem;
}

.logo {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	font-size: 1.25rem;
	font-weight: 700;
	color: var(--text-primary);
	text-decoration: none;
	flex-shrink: 0;
}

.search-trigger {
	flex: 1;
	max-width: 400px;
	display: flex;
	align-items: center;
	gap: 0.5rem;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	padding: 0.5rem 1rem;
	border-radius: 8px;
	cursor: pointer;
	transition: all 0.2s;
	color: var(--text-secondary);

	&:hover {
		border-color: var(--accent);
		background: var(--bg-secondary);
		color: var(--text-primary);

		.shortcut {
			border-color: var(--accent);
			color: var(--accent);
		}
	}

	.icon {
		opacity: 0.6;
	}

	.placeholder {
		flex: 1;
		font-size: 0.9rem;
	}

	.shortcut {
		font-size: 0.75rem;
		padding: 0.1rem 0.4rem;
		border: 1px solid var(--border);
		border-radius: 4px;
		font-family: monospace;
		background: var(--bg-secondary);
	}
}

.nav-links {
	display: flex;
	align-items: center;
	gap: 1rem;
	flex-shrink: 0;
}

.nav-link {
	color: var(--text-secondary);
	font-weight: 500;
	text-decoration: none;

	&:hover {
		color: var(--accent);
	}
}

.theme-toggle {
	background: transparent;
	border: 1px solid var(--border);
	border-radius: 8px;
	width: 36px;
	height: 36px;
	cursor: pointer;
	display: flex;
	align-items: center;
	justify-content: center;

	&:hover {
		background: var(--bg-tertiary);
	}
}

.btn-install {
	background: #1d4ed8;
	color: #ffffff;
	border: none;
	padding: 0.5rem 1rem;
	border-radius: 20px;
	font-size: 0.85rem;
	font-weight: 600;
	cursor: pointer;

	&:hover {
		background: #1e40af;
	}
}

@media (max-width: $tablet) {
	.logo-text {
		display: none;
	}

	.hidden-mobile {
		display: none;
	}

	.search-trigger {
		.placeholder,
		.shortcut {
			display: none;
		}

		padding: 0.5rem;

		&::after {
			content: 'Search';
			font-size: 0.9rem;
		}
	}

	.nav-links {
		gap: 0.5rem;
	}
}
</style>
