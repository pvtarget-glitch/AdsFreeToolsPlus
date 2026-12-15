<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🌍 My IP Address</h1>
			<p>Check your public IP address instantly</p>
		</header>

		<div class="tool-content">
			<div class="ip-card">
				<div class="label">Your Public IPv4</div>
				<!-- Отображаем IP или ошибку -->
				<div
					class="ip-display"
					:class="{ loading: loading, 'text-error': error }"
				>
					{{ error ? 'Error' : ip || (loading ? 'Loading...' : 'Not checked') }}
				</div>

				<!-- Показываем текст ошибки, если есть -->
				<div v-if="error" class="error-text">
					{{ error }}
				</div>

				<div class="actions">
					<button @click="copy" class="btn btn-copy" :disabled="!ip || !!error">
						Copy IP
					</button>
					<button @click="fetchIp" class="btn btn-refresh" :disabled="loading">{{ ip ? 'Refresh' : 'Look up IP' }}</button>
				</div>
			</div>

			<div class="info-grid" v-if="details && !error">
				<div class="info-item">
					<span class="key">ISP</span>
					<span class="value">{{ details.org || 'Unknown' }}</span>
				</div>
				<div class="info-item">
					<span class="key">City</span>
					<span class="value">{{ details.city || 'Unknown' }}</span>
				</div>
				<div class="info-item">
					<span class="key">Country</span>
					<span class="value">{{ details.country || 'Unknown' }}</span>
				</div>
				<div class="info-item">
					<span class="key">Timezone</span>
					<span class="value">{{ details.timezone || 'Unknown' }}</span>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>A lookup contacts ipify and ipapi directly. Both providers receive your IP address.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const ip = ref('')
const loading = ref(false)
const details = ref(null)
const error = ref(null) // ✅ Добавлено объявление переменной error

async function fetchIp() {
	loading.value = true
	error.value = null // Сбрасываем ошибку перед запросом
	ip.value = ''
	details.value = null

	try {
		// 1. Получаем IP
		const res = await fetch('https://api.ipify.org?format=json')
		if (!res.ok) throw new Error('Failed to fetch IP')
		const data = await res.json()
		ip.value = data.ip

		// 2. Получаем детали (если IP получен)
		try {
			const detailRes = await fetch(`https://ipapi.co/${data.ip}/json/`)
			if (detailRes.ok) {
				details.value = await detailRes.json()
			}
		} catch {}
	} catch (e) {
		error.value =
			'Could not determine IP address. Please try again.'
	} finally {
		loading.value = false
	}
}

function copy() {
	if (ip.value) {
		navigator.clipboard.writeText(ip.value)
	}
}

</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 600px;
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

.ip-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 3rem;
	text-align: center;
	margin-bottom: 2rem;

	.label {
		font-size: 0.9rem;
		text-transform: uppercase;
		letter-spacing: 1px;
		color: var(--text-secondary);
		margin-bottom: 1rem;
	}

	.ip-display {
		font-size: 3rem;
		font-weight: 800;
		color: var(--accent);
		margin-bottom: 2rem;
		font-family: monospace;

		&.loading {
			opacity: 0.5;
			font-size: 2rem;
		}
		&.text-error {
			color: var(--error);
			font-size: 1.5rem;
		}

		@media (max-width: 600px) {
			font-size: 2rem;
		}
	}

	.error-text {
		color: var(--text-secondary);
		margin-bottom: 1.5rem;
		font-size: 0.9rem;
	}
}

.actions {
	display: flex;
	justify-content: center;
	gap: 1rem;
}
.btn-copy {
	padding: 0.8rem 2rem;
	font-size: 1.1rem;
	border-radius: 8px;
	background: var(--accent);
	color: var(--on-accent);
	border: none;
	cursor: pointer;
	&:hover {
		background: var(--accent-hover);
	}
	&:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}
}
.btn-refresh {
	padding: 0.8rem;
	border-radius: 8px;
	background: var(--bg-tertiary);
	border: 1px solid var(--border);
	color: var(--text-primary);
	cursor: pointer;
	&:hover {
		background: var(--bg-secondary);
		border-color: var(--accent);
	}
}

.info-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;
	margin-bottom: 2rem;

	.info-item {
		background: var(--bg-tertiary);
		padding: 1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);

		.key {
			display: block;
			font-size: 0.8rem;
			color: var(--text-secondary);
			margin-bottom: 0.25rem;
		}
		.value {
			font-weight: 600;
			color: var(--text-primary);
		}
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.icon {
		flex-shrink: 0;
	}
}
</style>
