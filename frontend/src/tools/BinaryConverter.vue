<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>0101 Text to Binary</h1>
			<p>Translate UTF-8 text into binary bytes and back</p>
		</header>

		<div class="tool-content">
			<div class="grid-layout">
				<div class="input-col">
					<label>Text Input</label>
					<textarea
						v-model="text"
						placeholder="Hello World"
						@input="toBinary"
					></textarea>
				</div>

				<div class="arrow">⇄</div>

				<div class="input-col">
					<label>Binary Output</label>
					<textarea
						v-model="binary"
						placeholder="01001000..."
						@input="toText"
					></textarea>
				</div>
			</div>

			<div class="actions">
				<button @click="copy(binary)" class="btn">Copy Binary</button>
				<button @click="clear" class="btn btn-outline">Clear</button>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const text = ref('')
const binary = ref('')

function toBinary() {
	binary.value = Array.from(new TextEncoder().encode(text.value))
		.map(char => {
			return char.toString(2).padStart(8, '0')
		})
		.join(' ')
}

function toText() {
	const bin = binary.value.replace(/\s+/g, '')
	if (!/^[01]+$/.test(bin)) return

	if (bin.length % 8) return
	const bytes = []
	for (let i = 0; i < bin.length; i += 8) {
		bytes.push(parseInt(bin.slice(i, i + 8), 2))
	}
	text.value = new TextDecoder('utf-8', { ignoreBOM: true }).decode(new Uint8Array(bytes))
}

function copy(val) {
	navigator.clipboard.writeText(val)
}
function clear() {
	text.value = ''
	binary.value = ''
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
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

.grid-layout {
	display: flex;
	gap: 1rem;
	align-items: center;
	margin-bottom: 2rem;
	@media (max-width: 768px) {
		flex-direction: column;
	}
}

.input-col {
	flex: 1;
	width: 100%;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
	}
	textarea {
		width: 100%;
		height: 200px;
		padding: 1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		font-family: monospace;
		resize: vertical;
	}
}

.arrow {
	font-size: 2rem;
	color: var(--text-tertiary);
}
.actions {
	display: flex;
	gap: 1rem;
	justify-content: center;
}
</style>
