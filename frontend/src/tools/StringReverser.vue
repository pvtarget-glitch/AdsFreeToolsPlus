<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔀 String Reverser</h1>
			<p>Flip, reverse, and mirror text instantly</p>
		</header>

		<div class="tool-content">
			<textarea
				v-model="input"
				placeholder="Type something to reverse..."
			></textarea>

			<div class="results">
				<div class="result-item">
					<label>Reverse</label>
					<div class="output">{{ reversed }}</div>
					<button @click="copy(reversed)" class="btn-sm">Copy</button>
				</div>

				<div class="result-item">
					<label>Reverse Words</label>
					<div class="output">{{ reverseWords }}</div>
					<button @click="copy(reverseWords)" class="btn-sm">Copy</button>
				</div>

				<div class="result-item">
					<label>Flip Text (Upside Down)</label>
					<div class="output">{{ flipped }}</div>
					<button @click="copy(flipped)" class="btn-sm">Copy</button>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import { graphemes } from '@/utils/unicode.js'
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const input = ref('')

const reversed = computed(() => graphemes(input.value).reverse().join(''))
const reverseWords = computed(() => input.value.split(' ').reverse().join(' '))

const flipped = computed(() => {
	const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
	const flips = Array.from(
		'ɐqɔpǝɟƃɥᴉɾʞlɯuodbɹsʇnʌʍxʎz∀𐐒ƆDƎℲפHIſʞ˥WNOԀÒᴚS⊥∩ΛMX⅄Z0ƖᄅƐㄣϛ9ㄥ86',
	)
	return graphemes(input.value)
		.reverse()
		.map(c => {
			const i = c.length === 1 ? chars.indexOf(c) : -1
			return i !== -1 ? flips[i] : c
		})
		.join('')
})

function copy(text) {
	navigator.clipboard.writeText(text)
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

textarea {
	width: 100%;
	height: 150px;
	padding: 1rem;
	border-radius: var(--radius-md);
	border: 1px solid var(--border);
	background: var(--bg-secondary);
	color: var(--text-primary);
	font-size: 1.1rem;
	margin-bottom: 2rem;
}

.result-item {
	background: var(--bg-secondary);
	padding: 1rem;
	border-radius: var(--radius-md);
	margin-bottom: 1rem;
	display: flex;
	align-items: center;
	gap: 1rem;

	label {
		font-weight: 600;
		font-size: 0.9rem;
		min-width: 100px;
		color: var(--text-secondary);
	}
	.output {
		flex: 1;
		font-family: monospace;
		font-size: 1.1rem;
		word-break: break-all;
	}
	.btn-sm {
		padding: 0.5rem 1rem;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		border-radius: 4px;
		cursor: pointer;
		color: var(--text-secondary);

		&:hover {
			border-color: var(--accent);
		}
	}
}

@media (max-width: $mobile) {
	.result-item {
		flex-direction: column;
		align-items: flex-start;

		label {
			min-width: unset;
		}

		.btn-sm {
			align-self: flex-end;
		}
	}
}
</style>
