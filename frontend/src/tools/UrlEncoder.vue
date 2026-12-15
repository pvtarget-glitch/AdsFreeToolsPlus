<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔗 URL Encoder/Decoder</h1>
			<p>Encode or decode URLs and query parameters</p>
		</header>

		<div class="tool-content">
			<div class="mode-switch">
				<button @click="mode = 'encode'" :class="{ active: mode === 'encode' }">
					Encode
				</button>
				<button @click="mode = 'decode'" :class="{ active: mode === 'decode' }">
					Decode
				</button>
			</div>

			<div class="editor-grid">
				<div class="editor-panel">
					<label>{{ mode === 'encode' ? 'Plain URL' : 'Encoded URL' }}</label>
					<textarea
						v-model="input"
						:placeholder="
							mode === 'encode'
								? 'https://example.com/path?query=hello world'
								: 'https://example.com/path?query=hello%20world'
						"
						@input="process"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label>{{ mode === 'encode' ? 'Encoded URL' : 'Plain URL' }}</label>
					<textarea
						:value="output"
						readonly
						:class="{ 'has-error': hasError }"
						spellcheck="false"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="process" class="btn">
					{{ mode === 'encode' ? 'Encode' : 'Decode' }}
				</button>
				<button @click="copyOutput" :disabled="!output" class="btn btn-outline">
					{{ copied ? '✓ Copied' : 'Copy' }}
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="hasError" class="message error">⚠️ {{ errorMessage }}</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="info-box">
				<h3>📚 Common URL encoding</h3>
				<div class="encoding-table">
					<div class="encoding-row">
						<span>Space</span>
						<code>%20</code>
						<span>or</span>
						<code>+</code>
					</div>
					<div class="encoding-row">
						<span>!</span>
						<code>%21</code>
					</div>
					<div class="encoding-row">
						<span>#</span>
						<code>%23</code>
					</div>
					<div class="encoding-row">
						<span>&</span>
						<code>%26</code>
					</div>
					<div class="encoding-row">
						<span>=</span>
						<code>%3D</code>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Encoding/decoding happens locally. URLs are never sent
					anywhere.</span
				>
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
			output.value = encodeURIComponent(input.value)
		} else {
			output.value = decodeURIComponent(input.value)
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

watch(mode, () => {
	if (input.value) process()
})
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
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 1.5rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	padding: 0.25rem;
	max-width: 240px;

	button {
		flex: 1;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		padding: 0.5rem 1rem;
		border-radius: calc(var(--radius-md) - 4px);
		font-weight: 500;

		&.active {
			background: var(--bg-secondary);
			color: var(--accent);
			box-shadow: var(--shadow-sm);
		}

		&:hover:not(.active) {
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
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

	textarea {
		flex: 1;
		min-height: 200px;
		font-family: 'JetBrains Mono', 'Fira Code', monospace;
		font-size: 0.875rem;
		line-height: 1.6;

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

.info-box {
	margin-top: 2rem;
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.encoding-table {
	display: flex;
	flex-direction: column;
	gap: 0.5rem;
}

.encoding-row {
	display: flex;
	align-items: center;
	gap: 0.75rem;
	font-size: 0.875rem;

	span {
		color: var(--text-secondary);

		&:first-child {
			min-width: 50px;
			font-weight: 500;
			color: var(--text-primary);
		}
	}

	code {
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.8125rem;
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
