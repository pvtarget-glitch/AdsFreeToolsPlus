<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔐 Hash Generator</h1>
			<p>Generate MD5, SHA-1, SHA-256 hashes from text</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="input">Input Text</label>
				<textarea
					id="input"
					v-model="input"
					placeholder="Enter text to hash..."
					@input="generateHashes"
					spellcheck="false"
				></textarea>
			</div>

			<div class="hash-results">
				<div v-for="hash in hashes" :key="hash.type" class="hash-item">
					<div class="hash-header">
						<span class="hash-type">{{ hash.type }}</span>
						<button
							@click="copyHash(hash.value, hash.type)"
							class="btn-copy"
							:class="{ copied: copiedHash === hash.type }"
						>
							{{ copiedHash === hash.type ? '✓' : '📋' }}
						</button>
					</div>
					<div class="hash-value">{{ hash.value || '—' }}</div>
				</div>
			</div>

			<div v-if="copiedHash" class="message success">
				✓ {{ copiedHash }} hash copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Hashing is performed locally. Your data is never sent to any
					server.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import MD5 from 'crypto-js/md5'
import { ref } from 'vue'

const input = ref('')
const copiedHash = ref(null)

const hashes = ref([
	{ type: 'MD5', value: '' },
	{ type: 'SHA-1', value: '' },
	{ type: 'SHA-256', value: '' },
	{ type: 'SHA-512', value: '' },
])

async function generateHashes() {
	if (!input.value) {
		hashes.value.forEach(h => (h.value = ''))
		return
	}

	const encoder = new TextEncoder()
	const data = encoder.encode(input.value)

	// SHA-1
	const sha1 = await crypto.subtle.digest('SHA-1', data)
	hashes.value[1].value = bufferToHex(sha1)

	// SHA-256
	const sha256 = await crypto.subtle.digest('SHA-256', data)
	hashes.value[2].value = bufferToHex(sha256)

	// SHA-512
	const sha512 = await crypto.subtle.digest('SHA-512', data)
	hashes.value[3].value = bufferToHex(sha512)

	// MD5 (простая реализация)
	hashes.value[0].value = simpleMD5(input.value)
}

function bufferToHex(buffer) {
	return Array.from(new Uint8Array(buffer))
		.map(b => b.toString(16).padStart(2, '0'))
		.join('')
}

// Упрощенная реализация MD5 (для production используйте crypto-js)
function simpleMD5(str) {
	return MD5(str).toString()
}

async function copyHash(value, type) {
	if (!value || value.includes('Install')) return

	try {
		await navigator.clipboard.writeText(value)
		copiedHash.value = type
		setTimeout(() => (copiedHash.value = null), 2000)
	} catch {
	}
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
	margin: 0 auto;
}

.tool-header {
	margin-bottom: 2rem;

	h1 {
		font-size: 1.75rem;
		margin-bottom: 0.375rem;
	}

	p {
		color: var(--text-secondary);
		margin: 0;
	}
}

.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.375rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.input-section {
	margin-bottom: 1.5rem;

	textarea {
		min-height: 150px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
	}
}

.hash-results {
	display: flex;
	flex-direction: column;
	gap: 1rem;
}

.hash-item {
	padding: 1rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
}

.hash-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.5rem;
}

.hash-type {
	font-size: 0.875rem;
	font-weight: 600;
	color: var(--text-primary);
}

.btn-copy {
	padding: 0.375rem 0.75rem;
	font-size: 0.875rem;
	background: transparent;
	border: 1px solid var(--border);

	&.copied {
		color: var(--success);
		border-color: var(--success);
	}

	&:hover {
		background: var(--bg-tertiary);
		transform: none;
		box-shadow: none;
	}
}

.hash-value {
	font-family: 'JetBrains Mono', 'Fira Code', monospace;
	font-size: 0.8125rem;
	color: var(--text-secondary);
	word-break: break-all;
	line-height: 1.6;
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
</style>
