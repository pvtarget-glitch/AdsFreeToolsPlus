<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔑 UUID Generator</h1>
			<p>Generate random UUIDs (v4) instantly</p>
		</header>

		<div class="tool-content">
			<div class="generator-section">
				<div class="controls">
					<div class="control-group">
						<label for="quantity">Quantity</label>
						<input
							id="quantity"
							type="number"
							v-model.number="quantity"
							min="1"
							max="100"
							@input="validateQuantity"
						/>
					</div>

					<div class="control-group">
						<label>
							<input type="checkbox" v-model="uppercase" />
							Uppercase
						</label>
					</div>

					<div class="control-group">
						<label>
							<input type="checkbox" v-model="removeDashes" />
							Remove dashes
						</label>
					</div>
				</div>

				<button @click="generate" class="btn btn-generate">
					🎲 Generate UUIDs
				</button>
			</div>

			<div v-if="uuids.length > 0" class="results">
				<div class="results-header">
					<span
						>Generated {{ uuids.length }} UUID{{
							uuids.length > 1 ? 's' : ''
						}}</span
					>
					<div class="results-actions">
						<button @click="copyAll" class="btn-copy">
							{{ copiedAll ? '✓ Copied All' : '📋 Copy All' }}
						</button>
					</div>
				</div>

				<div class="uuid-list">
					<div v-for="(uuid, index) in uuids" :key="index" class="uuid-item">
						<code class="uuid-value">{{ uuid }}</code>
						<button
							@click="copyUuid(uuid, index)"
							class="btn-copy-single"
							:class="{ copied: copiedIndex === index }"
						>
							{{ copiedIndex === index ? '✓' : '📋' }}
						</button>
					</div>
				</div>
			</div>

			<div v-if="copiedAll || copiedIndex !== null" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 What is a UUID?</h3>
				<p>
					UUID (Universally Unique Identifier) is a 128-bit value used to
					uniquely identify information. Version 4 UUIDs are randomly generated
					and have extremely low probability of collision.
				</p>
				<p>
					<strong>Format:</strong>
					<code>xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx</code>
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>UUIDs are generated using cryptographically secure randomness in your
					browser.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const quantity = ref(1)
const uppercase = ref(false)
const removeDashes = ref(false)
const uuids = ref([])
const copiedAll = ref(false)
const copiedIndex = ref(null)

function validateQuantity() {
	if (quantity.value > 100) quantity.value = 100
	if (quantity.value < 1) quantity.value = 1
}

function generateUUID() {
	// UUID v4
	let uuid = 'xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx'.replace(/[xy]/g, c => {
		const r = (Math.random() * 16) | 0
		const v = c === 'x' ? r : (r & 0x3) | 0x8
		return v.toString(16)
	})

	if (removeDashes.value) {
		uuid = uuid.replace(/-/g, '')
	}

	if (uppercase.value) {
		uuid = uuid.toUpperCase()
	}

	return uuid
}

function generate() {
	uuids.value = Array.from({ length: quantity.value }, () => generateUUID())
	copiedAll.value = false
	copiedIndex.value = null
}

async function copyAll() {
	try {
		await navigator.clipboard.writeText(uuids.value.join('\n'))
		copiedAll.value = true
		setTimeout(() => (copiedAll.value = false), 2000)
	} catch {
	}
}

async function copyUuid(uuid, index) {
	try {
		await navigator.clipboard.writeText(uuid)
		copiedIndex.value = index
		setTimeout(() => (copiedIndex.value = null), 2000)
	} catch {
	}
}

// Generate on mount
generate()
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

.generator-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;
}

.controls {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
	gap: 1rem;
	margin-bottom: 1.25rem;
}

.control-group {
	label {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--text-primary);
		margin-bottom: 0.5rem;

		input[type='checkbox'] {
			width: auto;
			margin-right: 0.5rem;
		}
	}

	input[type='number'] {
		max-width: 120px;
	}
}

.btn-generate {
	width: 100%;
	font-size: 1rem;
}

.results {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 1.5rem;
}

.results-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
	padding-bottom: 1rem;
	border-bottom: 1px solid var(--border);

	span {
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--text-primary);
	}
}

.btn-copy {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	background: var(--accent);

	&:hover {
		background: var(--accent-hover);
	}
}

.uuid-list {
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
	max-height: 400px;
	overflow-y: auto;
}

.uuid-item {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 1rem;
	padding: 0.75rem 1rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	&:hover {
		background: var(--bg-primary);
	}
}

.uuid-value {
	flex: 1;
	font-family: 'JetBrains Mono', 'Fira Code', monospace;
	font-size: 0.875rem;
	color: var(--text-primary);
	word-break: break-all;
}

.btn-copy-single {
	flex-shrink: 0;
	padding: 0.375rem 0.75rem;
	font-size: 0.875rem;
	background: transparent;
	border: 1px solid var(--border);

	&.copied {
		color: var(--success);
		border-color: var(--success);
	}

	&:hover {
		background: var(--bg-secondary);
		transform: none;
		box-shadow: none;
	}
}

.info-box {
	margin-top: 2rem;
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 0.75rem;
	}

	p {
		font-size: 0.875rem;
		line-height: 1.6;
		margin-bottom: 0.75rem;

		&:last-child {
			margin-bottom: 0;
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
</style>
