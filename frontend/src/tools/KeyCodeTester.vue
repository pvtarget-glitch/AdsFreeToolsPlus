<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>⌨️ Keyboard Event Viewer</h1>
			<p>Press any key to see its Javascript event info</p>
		</header>

		<div class="tool-content">
			<div v-if="!eventInfo" class="placeholder-box">
				Press any key on your keyboard...
			</div>

			<div v-else class="event-display">
				<div class="main-key">
					<div class="key-value">
						{{ eventInfo.key === ' ' ? 'Space' : eventInfo.key }}
					</div>
					<div class="key-code">{{ eventInfo.code }}</div>
				</div>

				<div class="details-grid">
					<div class="detail-item">
						<span class="label">event.key</span>
						<span class="value code">{{ eventInfo.key }}</span>
					</div>
					<div class="detail-item">
						<span class="label">event.code</span>
						<span class="value code">{{ eventInfo.code }}</span>
					</div>
					<div class="detail-item">
						<span class="label">event.which</span>
						<span class="value">{{ eventInfo.which }}</span>
					</div>
					<div class="detail-item">
						<span class="label">event.location</span>
						<span class="value">{{ eventInfo.location }}</span>
					</div>
				</div>

				<div class="modifiers">
					<div class="mod" :class="{ active: eventInfo.ctrlKey }">Ctrl</div>
					<div class="mod" :class="{ active: eventInfo.altKey }">Alt</div>
					<div class="mod" :class="{ active: eventInfo.shiftKey }">Shift</div>
					<div class="mod" :class="{ active: eventInfo.metaKey }">Meta</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>Events are handled strictly in your browser. No logging.</span>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, onUnmounted, ref } from 'vue'

const eventInfo = ref(null)

function handleKey(e) {
	e.preventDefault()
	eventInfo.value = {
		key: e.key,
		code: e.code,
		which: e.which,
		location: e.location,
		ctrlKey: e.ctrlKey,
		altKey: e.altKey,
		shiftKey: e.shiftKey,
		metaKey: e.metaKey,
	}
}

onMounted(() => window.addEventListener('keydown', handleKey))
onUnmounted(() => window.removeEventListener('keydown', handleKey))
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
	margin: 0 auto;
}
.tool-header {
	margin-bottom: 2rem;
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	&:hover {
		color: var(--accent);
	}
}

.placeholder-box {
	padding: 4rem;
	text-align: center;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	font-size: 1.5rem;
	color: var(--text-tertiary);
}

.event-display {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 2rem;
	text-align: center;
}

.main-key {
	margin-bottom: 3rem;
	.key-value {
		font-size: 4rem;
		font-weight: 800;
		color: var(--accent);
		margin-bottom: 0.5rem;
	}
	.key-code {
		font-size: 1.2rem;
		color: var(--text-secondary);
		font-family: monospace;
	}
}

.details-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
	gap: 1rem;
	margin-bottom: 2rem;

	.detail-item {
		background: var(--bg-tertiary);
		padding: 1rem;
		border-radius: 8px;
		display: flex;
		flex-direction: column;
		gap: 0.5rem;

		.label {
			font-size: 0.8rem;
			color: var(--text-secondary);
			text-transform: uppercase;
		}
		.value {
			font-weight: 600;
			font-size: 1.1rem;
		}
		.code {
			font-family: monospace;
			color: var(--accent);
		}
	}
}

.modifiers {
	display: flex;
	justify-content: center;
	gap: 1rem;

	.mod {
		padding: 0.5rem 1rem;
		border-radius: 6px;
		background: var(--bg-tertiary);
		color: var(--text-tertiary);
		font-weight: 600;
		transition: 0.2s;

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			transform: translateY(-2px);
		}
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	margin-top: 2rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.icon {
		flex-shrink: 0;
	}
}

@media (max-width: $mobile) {
	.modifiers {
		flex-wrap: wrap;
	}
}
</style>
