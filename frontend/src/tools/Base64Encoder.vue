<template>
	<div class="tool-page">
		<div class="tool-header">
			<router-link to="/" class="back-link">← Back to tools</router-link>
			<h1>🔤 Base64 Encoder/Decoder</h1>
			<p class="text-muted">Convert text to/from Base64 encoding</p>
		</div>

		<div class="tool-content">
			<div class="mode-switch">
				<button @click="mode = 'encode'" :class="{ active: mode === 'encode' }">
					Encode
				</button>
				<button @click="mode = 'decode'" :class="{ active: mode === 'decode' }">
					Decode
				</button>
			</div>

			<div class="grid cols-2">
				<div>
					<label>{{ mode === 'encode' ? 'Plain Text' : 'Base64' }}</label>
					<textarea
						v-model="input"
						:placeholder="
							mode === 'encode'
								? 'Enter text to encode'
								: 'Enter Base64 to decode'
						"
						@input="process"
					></textarea>
				</div>

				<div>
					<label>{{ mode === 'encode' ? 'Base64' : 'Plain Text' }}</label>
					<textarea
						:value="output"
						readonly
						:class="{ error: hasError }"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="process">
					{{ mode === 'encode' ? 'Encode' : 'Decode' }}
				</button>
				<button @click="copyOutput" :disabled="!output">Copy</button>
				<button @click="clear">Clear</button>
			</div>

			<div v-if="hasError" class="error-message">⚠️ {{ errorMessage }}</div>

			<div v-if="copied" class="success-message">✅ Copied to clipboard!</div>

			<div class="privacy-note">
				💡 <strong>Privacy:</strong> All encoding/decoding happens locally. Your
				data never leaves your device.
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref, watch } from 'vue'

const mode = ref('encode')
const input = ref('')
const output = ref('')
const errorMessage = ref('')
const copied = ref(false)
const hasError = ref(false)

function process() {
	hasError.value = false
	errorMessage.value = ''

	try {
		if (mode.value === 'encode') {
			const bytes = new TextEncoder().encode(input.value)
			const binary = Array.from(bytes, byte => String.fromCharCode(byte)).join('')
			output.value = btoa(binary)
		} else {
			const bytes = Uint8Array.from(atob(input.value), char => char.charCodeAt(0))
			output.value = new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(bytes)
		}
	} catch (e) {
		hasError.value = true
		errorMessage.value = 'Invalid input for ' + mode.value + 'ing'
		output.value = ''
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
	hasError.value = false
}

// Reset on mode change
watch(mode, () => {
	clear()
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1200px;
	margin: 0 auto;
}

.tool-header {
	margin-bottom: 2rem;

	.back-link {
		display: inline-block;
		margin-bottom: 1rem;
		color: var(--text-secondary);

		&:hover {
			color: var(--accent);
		}
	}

	h1 {
		margin-bottom: 0.5rem;
	}
}

label {
	display: block;
	margin-bottom: 0.5rem;
	font-weight: 600;
	color: var(--text-primary);
}

textarea {
	min-height: 300px;
	font-family: 'Fira Code', 'Courier New', monospace;

	&.error {
		border-color: var(--error);
	}
}

.actions {
	display: flex;
	gap: 0.75rem;
	margin: 1.5rem 0;
	flex-wrap: wrap;
}

.error-message {
	padding: 1rem;
	background: rgba(255, 68, 68, 0.1);
	border: 1px solid var(--error);
	border-radius: 8px;
	color: var(--error);
	margin: 1rem 0;
}

.success-message {
	padding: 1rem;
	background: rgba(0, 255, 136, 0.1);
	border: 1px solid var(--success);
	border-radius: 8px;
	color: var(--success);
	margin: 1rem 0;
}

.privacy-note {
	padding: 1rem;
	background: var(--bg-tertiary);
	border-radius: 8px;
	margin-top: 2rem;
	font-size: 0.9rem;
}

// Специфичные стили для Base64
.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 1.5rem;
	background: var(--bg-tertiary);
	border-radius: 8px;
	padding: 0.25rem;

	button {
		flex: 1;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		padding: 0.5rem 1rem;
		border-radius: 6px;

		&.active {
			background: var(--accent);
			color: var(--bg-primary);
		}

		&:hover:not(.active) {
			background: var(--bg-secondary);
			transform: none;
		}
	}
}
</style>
