<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📐 Aspect Ratio Calculator</h1>
			<p>Calculate dimensions based on aspect ratio</p>
		</header>

		<div class="tool-content">
			<div class="ratio-selector">
				<label>Common Ratios:</label>
				<div class="btn-group">
					<button @click="setRatio(16, 9)">16:9</button>
					<button @click="setRatio(4, 3)">4:3</button>
					<button @click="setRatio(1, 1)">1:1</button>
					<button @click="setRatio(21, 9)">21:9</button>
					<button @click="setRatio(9, 16)">9:16</button>
				</div>
			</div>

			<div class="calc-box">
				<div class="input-row">
					<div class="input-wrapper">
						<label>Width 1</label>
						<input type="number" v-model.number="w1" @input="calc" />
					</div>
					<span class="divider">:</span>
					<div class="input-wrapper">
						<label>Height 1</label>
						<input type="number" v-model.number="h1" @input="calc" />
					</div>
				</div>

				<div class="equals">=</div>

				<div class="input-row">
					<div class="input-wrapper">
						<label>Width 2</label>
						<input type="number" v-model.number="w2" @input="calcW2" />
					</div>
					<span class="divider">:</span>
					<div class="input-wrapper">
						<label>Height 2</label>
						<input type="number" v-model.number="h2" @input="calcH2" />
					</div>
				</div>
			</div>

			<div class="visual-preview">
				<div class="box" :style="{ aspectRatio: `${w1}/${h1}` }">
					<span>{{ w1 }}:{{ h1 }}</span>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const w1 = ref(1920)
const h1 = ref(1080)
const w2 = ref(1280)
const h2 = ref(720)

function setRatio(w, h) {
	w1.value = w
	h1.value = h
	calcH2()
}

function calc() {
	// Update result based on last edited field (defaulting to update H2)
	calcH2()
}

function calcW2() {
	if (h1.value) w2.value = Math.round((h2.value * w1.value) / h1.value)
}

function calcH2() {
	if (w1.value) h2.value = Math.round((w2.value * h1.value) / w1.value)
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

.ratio-selector {
	margin-bottom: 2rem;
	label {
		font-weight: 600;
		margin-right: 1rem;
	}
	.btn-group {
		display: inline-flex;
		gap: 0.5rem;
		flex-wrap: wrap;
		button {
			padding: 0.5rem 1rem;
			background: var(--bg-tertiary);
			border: 1px solid var(--border);
			border-radius: 20px;
			color: var(--text-secondary);
			cursor: pointer;
			&:hover {
				border-color: var(--accent);
				color: var(--accent);
			}
		}
	}
}

.calc-box {
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 1rem;
	margin-bottom: 2rem;

	@media (max-width: 600px) {
		flex-direction: column;
	}
}

.input-row {
	display: flex;
	align-items: center;
	gap: 0.5rem;
	flex: 1;
	width: 100%;
}
.input-wrapper {
	flex: 1;
	label {
		display: block;
		font-size: 0.8rem;
		color: var(--text-secondary);
		margin-bottom: 0.25rem;
	}
	input {
		width: 100%;
		padding: 0.75rem;
		border-radius: 8px;
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
		font-size: 1.2rem;
		font-weight: 600;
		text-align: center;
	}
}
.divider,
.equals {
	font-size: 1.5rem;
	font-weight: 700;
	color: var(--text-tertiary);
}

.visual-preview {
	display: flex;
	justify-content: center;
	align-items: center;
	height: 300px;
	background: var(--bg-tertiary);
	border-radius: var(--radius-lg);
	padding: 2rem;

	.box {
		max-width: 100%;
		max-height: 100%;
		background: var(--accent);
		display: flex;
		align-items: center;
		justify-content: center;
		color: var(--on-accent);
		font-weight: 700;
		font-size: 1.5rem;
		box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
		transition: all 0.3s;
	}
}
</style>
