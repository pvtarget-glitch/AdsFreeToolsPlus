<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🔲 Border Radius Generator</h1>
			<p>Visually create CSS border-radius snippets</p>
		</header>

		<div class="tool-content">
			<div class="workspace">
				<div
					class="preview-box"
					:style="{
						borderTopLeftRadius: `${tl}px`,
						borderTopRightRadius: `${tr}px`,
						borderBottomRightRadius: `${br}px`,
						borderBottomLeftRadius: `${bl}px`,
					}"
				></div>

				<div class="controls">
					<div class="slider-group tl">
						<input type="range" v-model="tl" min="0" max="200" />
						<span class="val">{{ tl }}px</span>
					</div>
					<div class="slider-group tr">
						<input type="range" v-model="tr" min="0" max="200" />
						<span class="val">{{ tr }}px</span>
					</div>
					<div class="slider-group br">
						<input type="range" v-model="br" min="0" max="200" />
						<span class="val">{{ br }}px</span>
					</div>
					<div class="slider-group bl">
						<input type="range" v-model="bl" min="0" max="200" />
						<span class="val">{{ bl }}px</span>
					</div>
				</div>
			</div>

			<div class="output-section">
				<div class="code-block">
					<code>border-radius: {{ finalCSS }};</code>
					<button @click="copy" class="btn-copy">
						{{ copied ? 'Copied' : 'Copy' }}
					</button>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const tl = ref(50)
const tr = ref(50)
const br = ref(50)
const bl = ref(50)
const copied = ref(false)

const finalCSS = computed(() => {
	if (tl.value === tr.value && tr.value === br.value && br.value === bl.value) {
		return `${tl.value}px`
	}
	return `${tl.value}px ${tr.value}px ${br.value}px ${bl.value}px`
})

function copy() {
	navigator.clipboard.writeText(`border-radius: ${finalCSS.value};`)
	copied.value = true
	setTimeout(() => (copied.value = false), 2000)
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

.workspace {
	position: relative;
	background: var(--bg-secondary);
	padding: 4rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	display: flex;
	justify-content: center;
	align-items: center;
	margin-bottom: 2rem;
}

.preview-box {
	width: 200px;
	height: 200px;
	background: var(--accent);
	box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
	transition: all 0.2s;
}

.slider-group {
	position: absolute;
	display: flex;
	align-items: center;
	gap: 0.5rem;
	background: var(--bg-tertiary);
	padding: 0.5rem;
	border-radius: 8px;
	border: 1px solid var(--border);
	box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);

	&.tl {
		top: 20px;
		left: 20px;
	}
	&.tr {
		top: 20px;
		right: 20px;
	}
	&.br {
		bottom: 20px;
		right: 20px;
	}
	&.bl {
		bottom: 20px;
		left: 20px;
	}

	input {
		width: 100px;
	}
	.val {
		font-size: 0.8rem;
		font-weight: 600;
		min-width: 40px;
	}

	@media (max-width: 600px) {
		position: static;
		margin-top: 1rem;
		width: 100%;
		justify-content: space-between;
	}
}

.controls {
	@media (max-width: 600px) {
		margin-top: 2rem;
		display: grid;
		gap: 0.5rem;
		width: 100%;
	}
}

.output-section {
	.code-block {
		background: var(--bg-tertiary);
		padding: 1.5rem;
		border-radius: var(--radius-md);
		display: flex;
		justify-content: space-between;
		align-items: center;
		border: 1px solid var(--border);

		code {
			font-family: monospace;
			font-size: 1.1rem;
			color: var(--accent);
		}
		.btn-copy {
			background: var(--bg-secondary);
		color: var(--text-primary);
			border: 1px solid var(--border);
			padding: 0.5rem 1rem;
			border-radius: 4px;
			cursor: pointer;
			&:hover {
				background: var(--accent);
				color: var(--on-accent);
				border-color: var(--accent);
			}
		}
	}
}
</style>
