<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🌐 Subnet Calculator</h1>
			<p>Calculate IP ranges, masks, and host counts</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<div class="ip-input">
					<label>IP Address</label>
					<input v-model="ip" placeholder="192.168.1.1" />
				</div>
				<div class="slash">/</div>
				<div class="mask-input">
					<label>CIDR</label>
					<input type="number" v-model.number="cidr" min="0" max="32" />
				</div>
			</div>

			<div class="results-grid" v-if="isValid">
				<div class="result-card">
					<span class="label">Subnet Mask</span>
					<span class="value">{{ subnetMask }}</span>
				</div>
				<div class="result-card">
					<span class="label">Network Address</span>
					<span class="value">{{ networkAddress }}</span>
				</div>
				<div class="result-card">
					<span class="label">Broadcast Address</span>
					<span class="value">{{ broadcastAddress }}</span>
				</div>
				<div class="result-card highlight">
					<span class="label">Usable Hosts</span>
					<span class="value">{{ totalHosts }}</span>
				</div>
				<div class="result-card full-width">
					<span class="label">Host Range</span>
					<span class="value">{{ firstHost }} - {{ lastHost }}</span>
				</div>
			</div>

			<div v-else class="error-msg">⚠️ Invalid IP Address</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const ip = ref('192.168.1.1')
const cidr = ref(24)

// Helper to convert IP to Long
const ip2long = ip => {
	let components = ip.match(/^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$/)
	if (!components) return null
	let iplong = 0
	let power = 1
	for (let i = 4; i >= 1; i -= 1) {
		iplong += power * parseInt(components[i])
		power *= 256
	}
	return iplong
}

// Helper to convert Long to IP
const long2ip = long => {
	return [
		(long >>> 24) & 0xff,
		(long >>> 16) & 0xff,
		(long >>> 8) & 0xff,
		long & 0xff,
	].join('.')
}

const isValid = computed(
	() => ip2long(ip.value) !== null && cidr.value >= 0 && cidr.value <= 32,
)

const subnetMask = computed(() => {
	if (!isValid.value) return ''
	return long2ip(~((1 << (32 - cidr.value)) - 1))
})

const networkAddress = computed(() => {
	if (!isValid.value) return ''
	return long2ip(ip2long(ip.value) & ip2long(subnetMask.value))
})

const broadcastAddress = computed(() => {
	if (!isValid.value) return ''
	return long2ip(ip2long(networkAddress.value) | ((1 << (32 - cidr.value)) - 1))
})

const totalHosts = computed(() => {
	if (!isValid.value) return ''
	return Math.pow(2, 32 - cidr.value) - 2
})

const firstHost = computed(() => {
	if (!isValid.value) return ''
	return long2ip(ip2long(networkAddress.value) + 1)
})

const lastHost = computed(() => {
	if (!isValid.value) return ''
	return long2ip(ip2long(broadcastAddress.value) - 1)
})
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

.input-section {
	display: flex;
	align-items: flex-end;
	gap: 1rem;
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	margin-bottom: 2rem;

	.ip-input {
		flex: 3;
	}
	.mask-input {
		flex: 1;
	}
	.slash {
		font-size: 2rem;
		padding-bottom: 0.5rem;
		color: var(--text-tertiary);
	}

	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
		font-size: 0.9rem;
	}
	input {
		width: 100%;
		padding: 1rem;
		font-size: 1.5rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		color: var(--text-primary);
		font-family: monospace;
	}
}

.results-grid {
	display: grid;
	grid-template-columns: repeat(2, 1fr);
	gap: 1rem;

	@media (max-width: 600px) {
		grid-template-columns: 1fr;
	}
}

.result-card {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--border);
	display: flex;
	flex-direction: column;
	gap: 0.5rem;

	.label {
		font-size: 0.85rem;
		color: var(--text-secondary);
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	.value {
		font-size: 1.25rem;
		font-weight: 700;
		color: var(--text-primary);
		font-family: monospace;
	}

	&.highlight .value {
		color: var(--accent);
	}
	&.full-width {
		grid-column: 1 / -1;
	}
}

.error-msg {
	text-align: center;
	color: var(--error);
	padding: 2rem;
	background: rgba(255, 0, 0, 0.05);
	border-radius: var(--radius-lg);
}
</style>
