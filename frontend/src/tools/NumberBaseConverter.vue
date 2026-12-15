<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔢 Number Base Converter</h1>
			<p>Convert numbers between Binary, Octal, Decimal, and Hexadecimal</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<div class="input-row">
					<div class="input-group">
						<label for="inputValue">Input Number</label>
						<input
							type="text"
							id="inputValue"
							v-model="inputValue"
							@input="convert"
							placeholder="Enter a number..."
						/>
					</div>

					<div class="input-group">
						<label for="inputBase">Input Base</label>
						<select id="inputBase" v-model.number="inputBase" @change="convert">
							<option :value="2">Binary (Base 2)</option>
							<option :value="8">Octal (Base 8)</option>
							<option :value="10">Decimal (Base 10)</option>
							<option :value="16">Hexadecimal (Base 16)</option>
						</select>
					</div>
				</div>
			</div>

			<div class="results-section">
				<h3>📊 Conversions</h3>

				<div class="results-grid">
					<div
						v-for="result in results"
						:key="result.base"
						class="result-card"
						:class="{ active: result.base === inputBase }"
					>
						<div class="result-header">
							<span class="result-name">{{ result.name }}</span>
							<span class="result-base">Base {{ result.base }}</span>
						</div>
						<div class="result-value">
							<code>{{ result.prefix }}{{ result.value || '—' }}</code>
							<button
								@click="copyValue(result.value)"
								:disabled="!result.value"
								class="btn-copy"
							>
								{{ copiedValue === result.value ? '✓' : '📋' }}
							</button>
						</div>
						<div class="result-info" v-if="result.value">
							{{ formatWithSeparator(result.value, result.base) }}
						</div>
					</div>
				</div>
			</div>

			<div v-if="inputValue && decimalValue !== null" class="analysis-section">
				<h3>🔍 Number Analysis</h3>
				<div class="analysis-grid">
					<div class="analysis-item">
						<span class="analysis-label">Decimal Value:</span>
						<span class="analysis-value">{{
							decimalValue.toLocaleString()
						}}</span>
					</div>
					<div class="analysis-item">
						<span class="analysis-label">Bits Required:</span>
						<span class="analysis-value">{{ bitsRequired }}</span>
					</div>
					<div class="analysis-item">
						<span class="analysis-label">Is Power of 2:</span>
						<span class="analysis-value">{{ isPowerOf2 ? 'Yes' : 'No' }}</span>
					</div>
					<div class="analysis-item">
						<span class="analysis-label">Is Even:</span>
						<span class="analysis-value">{{
							decimalValue % 2 === 0 ? 'Yes' : 'No'
						}}</span>
					</div>
				</div>
			</div>

			<div v-if="error" class="error-message">⚠️ {{ error }}</div>

			<div v-if="copiedValue" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="quick-reference">
				<h3>📚 Quick Reference</h3>
				<table class="reference-table">
					<thead>
						<tr>
							<th>Decimal</th>
							<th>Binary</th>
							<th>Octal</th>
							<th>Hex</th>
						</tr>
					</thead>
					<tbody>
						<tr v-for="n in 16" :key="n">
							<td>{{ n - 1 }}</td>
							<td>{{ (n - 1).toString(2).padStart(4, '0') }}</td>
							<td>{{ (n - 1).toString(8) }}</td>
							<td>{{ (n - 1).toString(16).toUpperCase() }}</td>
						</tr>
					</tbody>
				</table>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All conversions happen in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const inputValue = ref('')
const inputBase = ref(10)
const error = ref('')
const copiedValue = ref(null)

const decimalValue = computed(() => {
	if (!inputValue.value) return null

	try {
		error.value = ''
		const cleaned = inputValue.value.replace(/\s/g, '').toUpperCase()

		// Validate input based on base
		const validChars = {
			2: /^[01]+$/,
			8: /^[0-7]+$/,
			10: /^[0-9]+$/,
			16: /^[0-9A-F]+$/,
		}

		if (!validChars[inputBase.value].test(cleaned)) {
			error.value = `Invalid characters for base ${inputBase.value}`
			return null
		}

		return parseInt(cleaned, inputBase.value)
	} catch (e) {
		error.value = 'Invalid number'
		return null
	}
})

const results = computed(() => {
	const bases = [
		{ base: 2, name: 'Binary', prefix: '0b' },
		{ base: 8, name: 'Octal', prefix: '0o' },
		{ base: 10, name: 'Decimal', prefix: '' },
		{ base: 16, name: 'Hexadecimal', prefix: '0x' },
	]

	return bases.map(({ base, name, prefix }) => ({
		base,
		name,
		prefix,
		value:
			decimalValue.value !== null
				? decimalValue.value.toString(base).toUpperCase()
				: '',
	}))
})

const bitsRequired = computed(() => {
	if (decimalValue.value === null || decimalValue.value === 0) return 1
	return Math.floor(Math.log2(decimalValue.value)) + 1
})

const isPowerOf2 = computed(() => {
	if (decimalValue.value === null || decimalValue.value <= 0) return false
	return (decimalValue.value & (decimalValue.value - 1)) === 0
})

function convert() {
	// Triggers reactive update
}

function formatWithSeparator(value, base) {
	if (!value) return ''

	const groupSize = base === 2 ? 4 : base === 16 ? 2 : 3
	const reversed = value.split('').reverse()
	const groups = []

	for (let i = 0; i < reversed.length; i += groupSize) {
		groups.push(
			reversed
				.slice(i, i + groupSize)
				.reverse()
				.join(''),
		)
	}

	return groups.reverse().join(' ')
}

async function copyValue(value) {
	if (!value) return

	try {
		await navigator.clipboard.writeText(value)
		copiedValue.value = value
		setTimeout(() => (copiedValue.value = null), 2000)
	} catch {
	}
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1000px;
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
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
}

.input-row {
	display: grid;
	grid-template-columns: 2fr 1fr;
	gap: 1rem;

	@media (max-width: $mobile) {
		grid-template-columns: 1fr;
	}
}

.input-group {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}

	input,
	select {
		width: 100%;
		font-family: 'JetBrains Mono', monospace;
	}
}

.results-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.results-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
	gap: 1rem;
}

.result-card {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	transition: all $transition-base;

	&.active {
		border-color: var(--accent);
		background: var(--accent-light);
	}

	&:hover {
		border-color: var(--accent);
	}
}

.result-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 0.75rem;

	.result-name {
		font-weight: 600;
		color: var(--text-primary);
	}

	.result-base {
		font-size: 0.75rem;
		padding: 0.25rem 0.5rem;
		background: var(--bg-tertiary);
		border-radius: var(--radius-sm);
		color: var(--text-secondary);
	}
}

.result-value {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	margin-bottom: 0.5rem;

	code {
		flex: 1;
		font-size: 1.125rem;
		font-weight: 600;
		word-break: break-all;
	}

	.btn-copy {
		padding: 0.375rem 0.5rem;
		font-size: 0.75rem;
		background: transparent;
		border: 1px solid var(--border);

		&:hover {
			background: var(--bg-tertiary);
			transform: none;
			box-shadow: none;
		}
	}
}

.result-info {
	font-size: 0.8125rem;
	font-family: 'JetBrains Mono', monospace;
	color: var(--text-tertiary);
	letter-spacing: 0.05em;
}

.analysis-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.analysis-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
	gap: 1rem;
}

.analysis-item {
	display: flex;
	justify-content: space-between;
	padding: 0.75rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);

	.analysis-label {
		font-size: 0.875rem;
		color: var(--text-secondary);
	}

	.analysis-value {
		font-weight: 600;
		color: var(--text-primary);
	}
}

.error-message {
	padding: 1rem 1.25rem;
	background: rgba(239, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: var(--radius-md);
	color: var(--error);
	margin-bottom: 2rem;
}

.quick-reference {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.reference-table {
	width: 100%;
	border-collapse: collapse;
	font-size: 0.875rem;

	th,
	td {
		padding: 0.5rem 1rem;
		text-align: center;
		border: 1px solid var(--border);
	}

	th {
		background: var(--bg-tertiary);
		font-weight: 600;
	}

	td {
		font-family: 'JetBrains Mono', monospace;
		background: var(--bg-secondary);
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
