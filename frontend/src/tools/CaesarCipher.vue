<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>🔐 Caesar Cipher / ROT13</h1>
			<p>Encrypt and decrypt text using Caesar cipher</p>
		</header>

		<div class="tool-content">
			<div class="mode-switch">
				<button
					@click="mode = 'encrypt'"
					:class="{ active: mode === 'encrypt' }"
				>
					🔒 Encrypt
				</button>
				<button
					@click="mode = 'decrypt'"
					:class="{ active: mode === 'decrypt' }"
				>
					🔓 Decrypt
				</button>
			</div>

			<div class="shift-section">
				<label>Shift Amount: {{ shift }}</label>
				<input
					type="range"
					v-model.number="shift"
					min="1"
					max="25"
					@input="process"
				/>
				<div class="shift-presets">
					<button
						v-for="preset in shiftPresets"
						:key="preset.value"
						@click="setShift(preset.value)"
						:class="{ active: shift === preset.value }"
					>
						{{ preset.label }}
					</button>
				</div>
			</div>

			<div class="editor-grid">
				<div class="editor-panel">
					<label>{{ mode === 'encrypt' ? 'Plain Text' : 'Cipher Text' }}</label>
					<textarea
						v-model="input"
						:placeholder="
							mode === 'encrypt'
								? 'Enter text to encrypt...'
								: 'Enter text to decrypt...'
						"
						@input="process"
						spellcheck="false"
					></textarea>
				</div>

				<div class="editor-panel">
					<label>{{ mode === 'encrypt' ? 'Cipher Text' : 'Plain Text' }}</label>
					<textarea :value="output" readonly spellcheck="false"></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="copyOutput" :disabled="!output" class="btn">
					{{ copied ? '✓ Copied' : '📋 Copy Result' }}
				</button>
				<button @click="swapInputOutput" class="btn btn-outline">
					🔄 Swap
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="copied" class="message success">✓ Copied to clipboard</div>

			<div class="alphabet-preview">
				<h3>📚 Alphabet Mapping (Shift {{ shift }})</h3>
				<div class="alphabet-row">
					<span>Original:</span>
					<div class="alphabet-letters">
						<span v-for="letter in alphabet" :key="letter">{{ letter }}</span>
					</div>
				</div>
				<div class="alphabet-row shifted">
					<span>Shifted:</span>
					<div class="alphabet-letters">
						<span v-for="(letter, index) in shiftedAlphabet" :key="index">{{
							letter
						}}</span>
					</div>
				</div>
			</div>

			<div class="info-box">
				<h3>📖 About Caesar Cipher</h3>
				<p>
					The Caesar cipher is one of the oldest encryption techniques, named
					after Julius Caesar who used it to protect military messages. Each
					letter is shifted by a fixed number of positions in the alphabet.
				</p>
				<p>
					<strong>ROT13</strong> is a special case with a shift of 13. Since the
					alphabet has 26 letters, applying ROT13 twice returns the original
					text.
				</p>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span>All encryption/decryption happens in your browser.</span>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const mode = ref('encrypt')
const input = ref('')
const output = ref('')
const shift = ref(13)
const copied = ref(false)

const alphabet = Array.from('ABCDEFGHIJKLMNOPQRSTUVWXYZ')

const shiftPresets = [
	{ label: 'ROT1', value: 1 },
	{ label: 'ROT3', value: 3 },
	{ label: 'ROT5', value: 5 },
	{ label: 'ROT13', value: 13 },
	{ label: 'ROT18', value: 18 },
	{ label: 'ROT23', value: 23 },
]

const shiftedAlphabet = computed(() => {
	return alphabet.map((_, i) => {
		const newIndex = (i + shift.value) % 26
		return alphabet[newIndex]
	})
})

function process() {
	if (!input.value) {
		output.value = ''
		return
	}

	const shiftAmount = mode.value === 'encrypt' ? shift.value : 26 - shift.value
	output.value = caesarShift(input.value, shiftAmount)
}

function caesarShift(text, amount) {
	return Array.from(text)
		.map(char => {
			// Check if uppercase letter
			if (char >= 'A' && char <= 'Z') {
				const code = ((char.charCodeAt(0) - 65 + amount) % 26) + 65
				return String.fromCharCode(code)
			}
			// Check if lowercase letter
			if (char >= 'a' && char <= 'z') {
				const code = ((char.charCodeAt(0) - 97 + amount) % 26) + 97
				return String.fromCharCode(code)
			}
			// Return non-alphabetic characters unchanged
			return char
		})
		.join('')
}

function setShift(value) {
	shift.value = value
	process()
}

function swapInputOutput() {
	const temp = input.value
	input.value = output.value
	output.value = temp
	mode.value = mode.value === 'encrypt' ? 'decrypt' : 'encrypt'
}

async function copyOutput() {
	try {
		await navigator.clipboard.writeText(output.value)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {}
}

function clear() {
	input.value = ''
	output.value = ''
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

.mode-switch {
	display: flex;
	gap: 0;
	margin-bottom: 2rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 0.25rem;
	max-width: 300px;

	button {
		flex: 1;
		padding: 0.75rem 1rem;
		font-size: 0.9375rem;
		font-weight: 500;
		background: transparent;
		color: var(--text-secondary);
		border: none;
		border-radius: calc(var(--radius-md) - 4px);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
		}

		&:hover:not(.active) {
			background: var(--bg-tertiary);
			color: var(--text-primary);
			transform: none;
			box-shadow: none;
		}
	}
}

.shift-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	label {
		display: block;
		font-size: 1rem;
		font-weight: 600;
		margin-bottom: 0.75rem;
	}

	input[type='range'] {
		width: 100%;
		height: 8px;
		border-radius: 4px;
		background: var(--bg-tertiary);
		margin-bottom: 1rem;

		&::-webkit-slider-thumb {
			appearance: none;
			width: 24px;
			height: 24px;
			border-radius: 50%;
			background: var(--accent);
			cursor: pointer;
		}
	}
}

.shift-presets {
	display: flex;
	gap: 0.5rem;
	flex-wrap: wrap;

	button {
		padding: 0.5rem 1rem;
		font-size: 0.875rem;
		background: var(--bg-tertiary);
		border: 1px solid var(--border);
		color: var(--text-secondary);

		&.active {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}

		&:hover:not(.active) {
			border-color: var(--accent);
			transform: none;
			box-shadow: none;
		}
	}
}

.editor-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 1rem;
	margin-bottom: 1.5rem;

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
		min-height: 200px;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.9375rem;
		line-height: 1.6;
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
}

.alphabet-preview {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
	overflow-x: auto;

	h3 {
		font-size: 1rem;
		margin-bottom: 1rem;
	}
}

.alphabet-row {
	display: flex;
	align-items: center;
	gap: 1rem;
	margin-bottom: 0.5rem;

	> span {
		min-width: 70px;
		font-size: 0.875rem;
		font-weight: 500;
		color: var(--text-secondary);
	}

	&.shifted .alphabet-letters span {
		color: var(--accent);
	}
}

.alphabet-letters {
	display: flex;
	gap: 0.25rem;

	span {
		width: 24px;
		height: 24px;
		display: flex;
		align-items: center;
		justify-content: center;
		font-family: 'JetBrains Mono', monospace;
		font-size: 0.8125rem;
		font-weight: 600;
		background: var(--bg-tertiary);
		border-radius: 4px;
	}
}

.info-box {
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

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
