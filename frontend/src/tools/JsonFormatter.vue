<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📝 JSON Formatter & Validator</h1>
			<p>Paste JSON, get it beautified instantly</p>
		</header>

		<div class="tool-content">
			<div class="editor-grid">
				<div class="editor-panel">
					<label for="input">Input</label>
					<textarea
						id="input"
						v-model="input"
						placeholder='{"key": "value", "array": [1, 2, 3]}'
						@input="autoFormat"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label for="output">Output</label>
					<textarea
						id="output"
						:value="output"
						readonly
						:class="{ 'has-error': hasError }"
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="format" class="btn">Format</button>
				<button @click="minify" class="btn btn-secondary">Minify</button>
				<button @click="copyOutput" :disabled="!output" class="btn btn-outline">
					{{ copied ? '✓ Copied' : 'Copy' }}
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="hasError" class="message error">⚠️ {{ errorMessage }}</div>

			<div v-if="copied && !hasError" class="message success">
				✓ Copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All processing happens in your browser. Your data never leaves your
					device.</span
				>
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
const errorMessage = ref('')
const copied = ref(false)

const hasError = computed(() => errorMessage.value !== '')

function format() {
	try {
		const parsed = JSON.parse(input.value)
		output.value = JSON.stringify(parsed, null, 2)
		errorMessage.value = ''
	} catch (e) {
		errorMessage.value = e.message
		output.value = ''
	}
}

function minify() {
	try {
		const parsed = JSON.parse(input.value)
		output.value = JSON.stringify(parsed)
		errorMessage.value = ''
	} catch (e) {
		errorMessage.value = e.message
	}
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(output.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function clear() {
	input.value = ''
	output.value = ''
	errorMessage.value = ''
}

let timeout
function autoFormat() {
	clearTimeout(timeout)
	timeout = setTimeout(() => {
		if (input.value.trim()) format()
	}, 500)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1100px;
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
	text-decoration: none;
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.editor-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;

	@media (max-width: $tablet) {
		grid-template-columns: 1fr;
	}
}

.editor-panel {
	display: flex;
	flex-direction: column;

	label {
		margin-bottom: 0.5rem;
	}

	textarea {
		flex: 1;
		min-height: 320px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;
		resize: vertical;

		&.has-error {
			border-color: var(--error);

			&:focus {
				box-shadow: 0 0 0 3px var(--error-light);
			}
		}
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-top: 1.25rem;
	flex-wrap: wrap;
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
