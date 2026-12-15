<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📉 SVG Optimizer (Lite)</h1>
			<p>Clean and minify SVG code</p>
		</header>

		<div class="tool-content">
			<div class="grid-editor">
				<div class="col">
					<label>Input SVG</label>
					<textarea
						v-model="input"
						placeholder="Paste SVG code here..."
					></textarea>
				</div>
				<div class="col">
					<label>Optimized SVG</label>
					<textarea v-model="output" readonly></textarea>
				</div>
			</div>

			<div class="stats" v-if="input && output">
				<span>Original: {{ input.length }} bytes</span>
				<span>Optimized: {{ output.length }} bytes</span>
				<span class="savings">Saved: {{ savings }}%</span>
			</div>

			<div class="actions">
				<button @click="optimize" class="btn">Optimize</button>
				<button @click="copy" :disabled="!output" class="btn btn-outline">
					Copy Result
				</button>
				<button @click="download" :disabled="!output" class="btn btn-outline">
					Download .svg
				</button>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')
const output = ref('')

const savings = computed(() => {
	if (!input.value) return 0
	return Math.round(
		((input.value.length - output.value.length) / input.value.length) * 100,
	)
})

function optimize() {
	if (!input.value) return

	let s = input.value

	// Basic optimization logic
	s = s.replace(/<!--[\s\S]*?-->/g, '') // Remove comments
	s = s.replace(/\n\s*/g, '') // Remove newlines and tabs
	s = s.replace(/>\s+</g, '><') // Remove spaces between tags
	s = s.replace(/\s{2,}/g, ' ') // Collapse spaces
	s = s.replace(/\s(x|y|width|height|viewBox)=/g, '$1=') // Remove space before attrs
	s = s.replace(/(\d)\s+(?=\d)/g, '$1 ') // Keep necessary spaces

	output.value = s.trim()
}

function copy() {
	navigator.clipboard.writeText(output.value)
}

function download() {
	const blob = new Blob([output.value], { type: 'image/svg+xml' })
	const url = URL.createObjectURL(blob)
	const a = document.createElement('a')
	a.href = url
	a.download = 'optimized.svg'
	a.click()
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

.grid-editor {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1.5rem;
	margin-bottom: 1.5rem;
	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
	textarea {
		width: 100%;
		height: 300px;
		padding: 1rem;
		font-family: monospace;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		resize: vertical;
	}
	label {
		font-weight: 600;
		margin-bottom: 0.5rem;
		display: block;
	}
}

.stats {
	display: flex;
	gap: 1.5rem;
	margin-bottom: 1.5rem;
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: 8px;
	font-weight: 500;
	.savings {
		color: var(--success);
	}
}

.actions {
	display: flex;
	gap: 1rem;
	flex-wrap: wrap;
}
</style>
